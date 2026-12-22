"""Page-number families added 2026-12-03 (page_families.1; user decision). New questions only; old ones are unchanged.

- constraint_set: 'Which named characters are drawn on page N and are speakers on page M? Name all of them.' The
  multi-answer form of the pool's character_constraints. Two pages at least 3 apart, each with a condition (drawn or
  speaker), closed coverage for that condition (speaker: text, speaker links and character boxes), unnamed people
  meeting the condition on at most one of the two pages, at least two named characters meeting both conditions, all with
  usable names, and each condition alone must not give the answer.
- text_difference: 'How many more pieces of dialogue or narration text are on page A than on page B? <definition>'.
  Human text class 1 only (dialogue, thoughts, narration); A is the page with more; both pages have closed text coverage.
- apps_difference: 'How many more times are characters drawn on page A than on page B? <definition>'. Character boxes;
  closed character coverage on both pages.
At most `per_family` questions per chapter, hardest first:
  constraint_set: more names, more speaker conditions, more distractors (characters meeting only one condition), pages
  further apart; differences: more boxes to count on the two pages, then pages further apart. Each page is used at most
  twice per family and chapter, and the same answer at most `max_same_answer` times per family and chapter (hardest-first
  alone made 75% of differences '1', so answering '1' would have scored well; the same three names also repeated). Counts per page are capped at `max_count` (crowded pages are hard to count reliably).
Every item carries `addition` = {batch, kind}. Re-verified by page_families_check (separate implementation).
"""
from collections import Counter, defaultdict
from pathlib import Path
from .io import digest, publish, read, separate, stable

VERSION = 'page_families.1'
STORE = 'comics_qa.benchmark1000.page_store.1'
ITEM = 'comics_qa.benchmark1000.page_item.1'
FAMILIES = ('constraint_set', 'text_difference', 'apps_difference')
DEFAULTS = {'per_family': 12, 'min_gap_pages': 3, 'max_count': 15, 'max_same_answer': {'difference': 3, 'set': 2}, 'seed': 0}
CLOSED = ('closed_assumed', 'closed_audited', 'closed_verified')
TEXT_RULE = ('This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or '
             'text that is part of the drawing, such as signs, book covers or labels.')
APPS_RULE = ('Count every character drawn, including people in the background and in crowds. If the same character '
             'appears in several panels, count each drawing separately.')
KIND = {'constraint_set': 'multi_answer', 'text_difference': 'difference', 'apps_difference': 'difference'}
NEED = {'drawn': ('char_boxes', 'names'), 'speaker': ('char_boxes', 'names', 'text_boxes', 'speaker_links')}
PHRASE = {'drawn': 'are drawn on page {n}', 'speaker': 'are speakers on page {n}'}


class Chapter:
    def __init__(self, g, v):
        self.g, self.pages = g, g['page_ids']
        self.pos = {p: i for i, p in enumerate(self.pages)}
        self.split = next(n['split'] for n in g['nodes'] if n['type'] == 'Chapter')
        self.apps, self.texts = Counter(), Counter()
        for n in g['nodes']:
            if n['type'] == 'Appearance': self.apps[n['page_id']] += 1
            if n['type'] == 'Text' and n.get('raw_text_class') == 1: self.texts[n['page_id']] += 1
        facts = [f for f in g['facts'] if f['origin'] in ('H', 'V') and f['answer_eligible']]
        self.cov = {(c['page_id'], c['family']): c['status'] for c in g['coverage']}
        self.generic = {n['id'] for n in g['nodes'] if n['type'] == 'Character' and n.get('generic')}
        self.drawn = defaultdict(set)
        for f in facts:
            if f['rel'] == 'present': self.drawn[f['args'][1]].add(f['args'][0])
        char_of = {f['args'][0]: f['args'][1] for f in facts if f['rel'] == 'is_char'}
        page_of = {f['args'][0]: f['args'][1] for f in facts if f['rel'] == 'on_page'}
        lines = {f['args'][0] for f in facts if f['rel'] == 'is_line'}
        self.speakers = defaultdict(set)
        for f in facts:
            if f['rel'] == 'spoken_by' and f['args'][0] in lines and f['args'][0] in page_of and f['args'][1] in char_of:
                self.speakers[page_of[f['args'][0]]].add(char_of[f['args'][1]])
        self.vis = {x['identity_id']: x for x in v['visibility']}
        self.names = {i: x['display_name'] for i, x in self.vis.items() if x.get('display_name') and not x.get('generic')}

    def closed(self, page, families):
        return all(self.cov.get((page, f)) in CLOSED for f in families)

    def meets(self, kind, page):
        return self.drawn[page] if kind == 'drawn' else self.speakers[page]


def _item(ch, family, question, answer, fmt, pages, evidence, hops):
    core = {'family': family, 'chapter_id': ch.g['chapter_id'], 'question': question, 'answer': answer}
    return {'schema': ITEM, 'version': VERSION, 'item_id': 'page:' + stable(core), 'family': family, 'chapter_id': ch.g['chapter_id'],
            'split': ch.split, 'question': question, 'options': [], 'answer': answer, 'answer_format': fmt,
            'evidence': evidence, 'addition': {'batch': '2026-12', 'kind': KIND[family]}, 'question_form': 'page_reference',
            'reasoning_structure': 'compare' if len(pages) > 1 else 'direct',
            'complexity': {'necessary_pages': sorted(pages, key=ch.pos.get), 'meaningful_hops': hops, 'story_hops': None},
            'verification': {'proof': 'page_families_checked', 'human': 'pending', 'release': 'pending'}}


def _pick(cands, cfg, answer_of, cap):
    """Hardest first (candidates are (sort key, page a, page b, payload)); each page at most twice, each answer at most cap."""
    out, used, answers = [], Counter(), Counter()
    for c in sorted(cands, key=lambda x: x[0]):
        if len(out) >= cfg['per_family']: break
        if used[c[1]] >= 2 or used[c[2]] >= 2 or answers[answer_of(c)] >= cap: continue
        used[c[1]] += 1; used[c[2]] += 1; answers[answer_of(c)] += 1; out.append(c)
    return out


def constraint_set(ch, cfg):
    cands = []
    for i, a in enumerate(ch.pages):
        for b in ch.pages[i + cfg['min_gap_pages']:]:
            best = None
            for ka in ('drawn', 'speaker'):
                for kb in ('drawn', 'speaker'):
                    if not (ch.closed(a, NEED[ka]) and ch.closed(b, NEED[kb])): continue
                    A, B = ch.meets(ka, a), ch.meets(kb, b)
                    if A & ch.generic and B & ch.generic: continue
                    shared = (A & B) - ch.generic
                    if len(shared) < 2 or any(c not in ch.names for c in shared) or len({ch.names[c] for c in shared}) != len(shared): continue
                    if not (A - shared - ch.generic) or not (B - shared - ch.generic): continue
                    k = (-len(shared), -[ka, kb].count('speaker'), -len((A | B) - shared - ch.generic), -(ch.pos[b] - ch.pos[a]),
                         stable([cfg['seed'], 'cs', a, b, ka, kb]))
                    if best is None or k < best[0]: best = (k, a, b, (ka, kb, shared))
            if best: cands.append(best)
    items = []
    for _, a, b, (ka, kb, shared) in _pick(cands, cfg, lambda c: frozenset(c[3][2]), cfg['max_same_answer']['set']):
        na, nb = ch.pos[a] + 1, ch.pos[b] + 1
        question = ('Which named characters ' + PHRASE[ka].format(n=na) + ' and ' + PHRASE[kb].format(n=nb) + '? Name all of them.')
        ids = sorted(shared, key=lambda c: (ch.names[c], c))
        answer = {'type': 'character_set', 'value': [ch.names[c] for c in ids], 'identity_ids': ids,
                  'accepted_forms': [sorted(ch.vis[c]['verified_forms']) for c in ids]}
        items.append(_item(ch, 'constraint_set', question, answer, 'character_set', [a, b],
                           {'conditions': [[ka, a], [kb, b]]}, 3))
    return items


def difference(ch, cfg, family):
    counts, need = (ch.texts, ('text_boxes',)) if family == 'text_difference' else (ch.apps, ('char_boxes',))
    ok = [p for p in ch.pages if ch.closed(p, need) and counts[p] <= cfg['max_count']]
    cands = []
    for i, x in enumerate(ok):
        for y in ok[i + 1:]:
            if counts[x] == counts[y]: continue
            a, b = (x, y) if counts[x] > counts[y] else (y, x)
            cands.append(((-(counts[a] + counts[b]), -abs(ch.pos[a] - ch.pos[b]), stable([cfg['seed'], family, a, b])), a, b, counts[a] - counts[b]))
    items = []
    for _, a, b, _ in _pick(cands, cfg, lambda c: c[3], cfg['max_same_answer']['difference']):
        na, nb = ch.pos[a] + 1, ch.pos[b] + 1
        if family == 'text_difference':
            question = 'How many more pieces of dialogue or narration text are on page {} than on page {}? '.format(na, nb) + TEXT_RULE
        else:
            question = 'How many more times are characters drawn on page {} than on page {}? '.format(na, nb) + APPS_RULE
        items.append(_item(ch, family, question, {'type': 'int', 'value': counts[a] - counts[b]}, 'count', [a, b],
                           {'counts': [counts[a], counts[b]]}, 3))
    return items


def chapter(g, v, cfg):
    ch = Chapter(g, v)
    return constraint_set(ch, cfg) + difference(ch, cfg, 'text_difference') + difference(ch, cfg, 'apps_difference')


def run(bench_root, out, chapters=None, overrides=None, chapter_fn=None, version=VERSION):
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from comics_qa.tasks.graph.crl.rich_contract import load_optional
    from .page_families_check import check
    from .story_names import overlay
    cfg = {**DEFAULTS, **(overrides or {})}
    if not cfg.get('display_names'): raise ValueError('page-pilot needs --display-names (answers show full dataset names)')
    root = Path(bench_root).resolve(); roots = [root / p for p in ('evidence/ckg/v1', 'evidence/name_visibility/v1', 'evidence/ckg3/v1')]
    out = separate(out, roots + [root / 'core'])
    available = read(roots[0] / 'manifest.json')['config']['chapters']; chosen = sorted(chapters or available)
    if not set(chosen) <= set(available): raise ValueError('Unknown chapter scope')
    config = {'schema': STORE, 'version': version, 'chapters': chosen, 'settings': cfg,
              'source_manifests_sha256': {str(p): digest(p / 'manifest.json') for p in roots},
              'code_sha256': {p.name: digest(p) for p in Path(__file__).parent.glob('page_*.py')}}
    items, rejected = [], []
    for cid in chosen:
        g, v, pins = load_world(roots[0], roots[1], cid); rich = load_optional(*roots, cid, pins); v = overlay(v, cfg)
        for item in (chapter_fn or chapter)(g, v, cfg):
            r = check(item, g, v, rich, cfg)
            if r['verified']: items.append(item)
            else: rejected.append({'item_id': item['item_id'], 'errors': r['errors']})
    out.mkdir(parents=True, exist_ok=True)
    publish(out / 'config.json', config)
    publish(out / 'items.json', {'schema': STORE, 'items': items, 'rejected': rejected})
    report = {'schema': STORE, 'version': version, 'items': len(items), 'rejected': len(rejected),
              'families': dict(sorted(Counter(i['family'] for i in items).items())),
              'answer_sizes': dict(sorted(Counter(len(i['answer']['value']) for i in items if i['family'] == 'constraint_set').items()))}
    publish(out / 'report.json', report)
    publish(out / 'manifest.json', {'schema': STORE, 'config_sha256': stable(config),
                                    'outputs_sha256': {n: digest(out / n) for n in ('config.json', 'items.json', 'report.json')},
                                    'release_status': 'not_approved'})
    return report


def load(root):
    root = Path(root); m = read(root / 'manifest.json')
    for n, sha in m['outputs_sha256'].items():
        if digest(root / n) != sha: raise ValueError('page store changed: ' + n)
    return read(root / 'items.json')['items']


def _recheck_chapter(task):
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from comics_qa.tasks.graph.crl.rich_contract import load_optional
    from .page_families_check import check
    from .story_names import overlay
    roots, cid, cfg, group = task
    g, v, pins = load_world(roots[0], roots[1], cid); rich = load_optional(*roots, cid, pins); v = overlay(v, cfg)
    return [{'item_id': i['item_id'], 'family': i['family'], **check(i, g, v, rich, cfg)} for i in group]


def recheck(bench_root, store):
    from .story_families import _map  # COMICSQA_JOBS worker processes
    cfg = read(Path(store) / 'config.json')['settings']; items = load(store)
    root = Path(bench_root).resolve(); roots = [root / p for p in ('evidence/ckg/v1', 'evidence/name_visibility/v1', 'evidence/ckg3/v1')]
    by_chapter = defaultdict(list)
    for i in items: by_chapter[i['chapter_id']].append(i)
    results = [r for part in _map(_recheck_chapter, [(roots, cid, cfg, by_chapter[cid]) for cid in sorted(by_chapter)]) for r in part]
    return {'schema': 'comics_qa.benchmark1000.page_check.1', 'store_manifest_sha256': digest(Path(store) / 'manifest.json'),
            'verified': sum(r['verified'] for r in results), 'rejected': sum(not r['verified'] for r in results),
            'errors': dict(Counter(e.split(':')[0] for r in results for e in r['errors'])), 'items': results}
