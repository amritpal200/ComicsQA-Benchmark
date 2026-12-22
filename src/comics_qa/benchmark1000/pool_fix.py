"""Corrected versions of old pool questions (pool_fix.1; user decisions 2026-12-02/03: correct, do not tag).

Every output item replaces one verified pool_v1 item (field `replaces`); pool records are never changed and the human
ground truth is used as it is. The release drops each replaced pool item and keeps the corrected one.

- count_apps: same page, same answer. The old wording ("character depictions") did not say what to count; the new one
  does: every drawing of a character, background and crowds included, each panel counted separately.
- count_texts: the old answer counted every annotated text box, including sound effects and background text (signs,
  covers, labels), which the question did not define. The human annotation labels each text box: class 1 = dialogue,
  thoughts and narration, class 0 = sound effects and text drawn as part of the picture (checked on samples
  2026-12-02). The new question asks for class-1 text only and says so; the answer is recounted from the human labels.
- compare_text_count: the same text definition. The page the question is about is kept; the page it is compared with is
  kept when the two counts differ by at least `min_gap`, otherwise it is replaced by the nearest page that does (then
  the other way round). Answers are never 'same' (one missed box would flip them).
- character_constraints ("Which named character is drawn on page N and is a speaker on page M?"): when unnamed people
  (annotated "none") are drawn on a constraint page, a reader cannot know who counts as "named"; the question gets four
  named options (the unnamed-people rule of the story stores). Every wrong option provably fails one condition on a page
  with closed annotation coverage, or is an other-series character (outside_names.1). Without unnamed people the
  question stays open and is not replaced.
Items that cannot be corrected are listed under `removed` with a reason; the release drops them as well.
Every item is re-verified by pool_fix_check (separate implementation) inside the release build.
"""
import copy
import re
from collections import Counter, defaultdict
from pathlib import Path
from .io import digest, publish, read, separate, stable

VERSION = 'pool_fix.1'
STORE = 'comics_qa.benchmark1000.pool_fix_store.1'
FAMILIES = ('count_apps', 'count_texts', 'compare_text_count', 'character_constraints')
DEFAULTS = {'min_gap': 3, 'seed': 0}
LETTERS = 'ABCD'
CLOSED = ('closed_assumed', 'closed_audited', 'closed_verified')
TEXT_RULE = ('This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or '
             'text that is part of the drawing, such as signs, book covers or labels.')
COUNT_APPS = ('How many times are characters drawn on page {n}? Count every character drawn, including people in the '
              'background and in crowds. If the same character appears in several panels, count each drawing separately.')
COUNT_TEXTS = 'How many pieces of dialogue or narration text are on page {n}? ' + TEXT_RULE
COMPARE = ('Compared with page {b}, does page {a} contain more pieces of dialogue or narration text, fewer, or the same '
           'number? ' + TEXT_RULE)
OLD = {'count_apps': re.compile(r'^How many character depictions are shown on page (\d+)\?$'),
       'count_texts': re.compile(r'^How many text regions are shown on page (\d+)\?$'),
       'compare_text_count': re.compile(r'^Compared with page (\d+), does page (\d+) contain more text regions, fewer, or the same number\?$'),
       'character_constraints': re.compile(r'^Which named character (is (?:drawn|a speaker) on page \d+(?: and is (?:drawn|a speaker) on page \d+)*)\?$')}
CONSTRAINT = re.compile(r'is (drawn|a speaker) on page (\d+)')


def family(item):
    return (item.get('legacy') or {}).get('family') or item.get('primary_group')


class Chapter:
    """Per-page counts and character facts of one chapter (H/V answer-eligible facts and human box nodes)."""
    def __init__(self, g, v):
        self.g, self.pages = g, g['page_ids']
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
        self.names = {i: x['display_name'] for i, x in self.vis.items() if x.get('display_name')}
        self.characters = {n['id'] for n in g['nodes'] if n['type'] == 'Character'}

    def closed(self, page, families):
        return all(self.cov.get((page, f)) in CLOSED for f in families)

    def fits(self, c, kind, page):
        return c in (self.drawn[page] if kind == 'drawn' else self.speakers[page])

    def provably_fails(self, c, kind, page):
        need = ('char_boxes', 'names') if kind == 'drawn' else ('text_boxes', 'speaker_links')
        return self.closed(page, need) and not self.fits(c, kind, page)


def _key(cfg, *parts):
    return stable([cfg['seed'], *parts])


def _replace(item, question, answer, answer_format, options, pages, fix):
    out = copy.deepcopy(item)
    out.update({'question': question, 'answer': answer, 'answer_format': answer_format, 'options': options,
                'replaces': item['item_id'], 'fix': {'version': VERSION, **fix}})
    order = {p: i for i, p in enumerate(out['_pages'])}
    out['complexity'] = {**out['complexity'], 'necessary_pages': sorted(pages, key=order.get),
                         'page_span': max(order[p] for p in pages) - min(order[p] for p in pages) + 1}
    out['verification'] = {**out.get('verification', {}), 'wording': 'pool_fix_template', 'fix': VERSION}
    del out['_pages']
    out['item_id'] = 'b1000fix:' + stable({'chapter_id': out['chapter_id'], 'question': question, 'options': options, 'answer': answer})
    return out


def fix_count(item, ch, fam):
    n = int(OLD[fam].match(item['question']).group(1)); page = ch.pages[n - 1]
    if fam == 'count_apps':
        if ch.apps[page] != item['answer']['value']: return None, 'recount_differs'
        return _replace(item, COUNT_APPS.format(n=n), {**item['answer'], 'value': ch.apps[page]}, 'count', [], [page],
                        {'kind': 'wording', 'page': page}), None
    if not ch.closed(page, ('text_boxes',)): return None, 'text_coverage_open'
    return _replace(item, COUNT_TEXTS.format(n=n), {**item['answer'], 'value': ch.texts[page]}, 'count', [], [page],
                    {'kind': 'dialogue_text_only', 'page': page, 'old_answer_all_text_boxes': item['answer']['value']}), None


def fix_compare(item, ch, cfg, used):
    b, a = (int(x) for x in OLD['compare_text_count'].match(item['question']).groups())
    pa, pb = ch.pages[a - 1], ch.pages[b - 1]
    ok = lambda p: ch.closed(p, ('text_boxes',))
    gap = lambda x, y: abs(ch.texts[x] - ch.texts[y]) >= cfg['min_gap']

    def nearest(fixed, old):
        pos = {p: i for i, p in enumerate(ch.pages)}
        cands = [p for p in ch.pages if p != fixed and ok(p) and gap(fixed, p)]
        return sorted(cands, key=lambda p: (abs(pos[p] - pos[old]), pos[p]))
    tries = ([(pa, pb)] if ok(pa) and ok(pb) and gap(pa, pb) else []) + [(pa, q) for q in (nearest(pa, pb) if ok(pa) else [])] + \
            [(q, pb) for q in (nearest(pb, pa) if ok(pb) else [])]
    for x, y in tries:
        k = (item['chapter_id'], x, y)
        if k in used: continue
        used.add(k)
        na, nb = ch.pages.index(x) + 1, ch.pages.index(y) + 1
        value = 'more' if ch.texts[x] > ch.texts[y] else 'fewer'
        how = 'kept' if (x, y) == (pa, pb) else 'other_page_replaced' if x == pa else 'subject_page_replaced'
        return _replace(item, COMPARE.format(a=na, b=nb), {**item['answer'], 'value': value}, item['answer_format'], [], [x, y],
                        {'kind': 'dialogue_text_only_min_gap', 'pages': how, 'counts': [ch.texts[x], ch.texts[y]],
                         'old_pages': [pa, pb], 'old_answer': item['answer']['value']}), None
    return None, 'no_page_pair_with_gap'


def fix_constraints(item, ch, cfg, outside):
    base = item['question'][:-1]
    conds = [(k if k == 'drawn' else 'speaker', ch.pages[int(n) - 1]) for k, n in CONSTRAINT.findall(item['question'])]
    gold = item['answer']['identity_id']
    unnamed = sorted({p for _, p in conds if ch.drawn[p] & ch.generic}, key=ch.pages.index)
    if not unnamed: return None, None  # no ambiguity: the open question stays
    fit = {c for c in ch.characters - ch.generic if all(ch.fits(c, k, p) for k, p in conds)}
    if gold not in ch.names: return None, 'answer_name_not_usable'  # role description / unreadable name: excluded from releases already
    if fit != {gold}: return None, 'answer_not_unique'
    wrong = [c for c in ch.names if c != gold and ch.names[c] != ch.names[gold] and any(ch.provably_fails(c, k, p) for k, p in conds)]
    wrong.sort(key=lambda c: (-sum(ch.fits(c, k, p) for k, p in conds), _key(cfg, 'cc', item['item_id'], c)))
    picked, shown = [], {ch.names[gold]}
    for c in wrong:
        if ch.names[c] in shown: continue
        picked.append(c); shown.add(ch.names[c])
        if len(picked) == 3: break
    for c in sorted(outside, key=lambda c: _key(cfg, 'cc-out', item['item_id'], c)):
        if len(picked) == 3: break
        if outside[c] in shown or c.split('__')[0] in {x.split('__')[0] for x in picked if x in outside}: continue
        picked.append(c); shown.add(outside[c])
    if len(picked) != 3: return None, 'too_few_wrong_options'
    order = sorted([gold] + picked, key=lambda c: _key(cfg, 'cc-o', item['item_id'], c))
    options = [{'letter': LETTERS[i], 'text': ch.names.get(c) or outside[c], 'identity_id': c, **({'other_series': True} if c not in ch.names else {})}
               for i, c in enumerate(order)]
    question = base + '? Choose one: ' + '; '.join(o['letter'] + ') ' + o['text'] for o in options) + '.'
    answer = {'type': 'choice', 'value': LETTERS[order.index(gold)], 'identity_id': gold, 'display': ch.names[gold]}
    return _replace(item, question, answer, 'multiple_choice', options, [p for _, p in conds],
                    {'kind': 'choice_when_unnamed', 'unnamed_pages': unnamed, 'conditions': conds}), None


def run(bench_root, pool_store, proofs, out, overrides=None):
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from comics_qa.tasks.graph.crl.rich_contract import load_optional
    from .outside_names import allowed, chapter_words
    from .release import _proof_items
    from .story_names import overlay
    cfg = {**DEFAULTS, **(overrides or {})}
    if not cfg.get('display_names'): raise ValueError('pool-fix needs --display-names (options show full dataset names)')
    root = Path(bench_root).resolve(); roots = [root / p for p in ('evidence/ckg/v1', 'evidence/name_visibility/v1', 'evidence/ckg3/v1')]
    pool_store, proofs = Path(pool_store).resolve(), Path(proofs).resolve()
    out = separate(out, roots + [root / 'core', pool_store])
    items, ok, _ = _proof_items(pool_store, proofs, 'pool')
    config = {'schema': STORE, 'version': VERSION, 'settings': cfg, 'pool_store': str(pool_store),
              'pool_manifest_sha256': digest(pool_store / 'manifest.json'), 'proofs': str(proofs), 'proofs_sha256': digest(proofs),
              'source_manifests_sha256': {str(p): digest(p / 'manifest.json') for p in roots},
              'code_sha256': {p.name: digest(p) for p in Path(__file__).parent.glob('pool_fix*.py')}}
    by_chapter = defaultdict(list)
    for i in items:
        if family(i) in FAMILIES and i['item_id'] in ok: by_chapter[i['chapter_id']].append(i)
    fixed, removed, counts = [], [], Counter()
    for cid in sorted(by_chapter):
        g, v, pins = load_world(roots[0], roots[1], cid); rich = load_optional(*roots, cid, pins); v = overlay(v, cfg)
        ch = Chapter(g, v); used = set()
        outside = allowed(cfg, cid, chapter_words(rich['transcripts'], v['visibility'])) if cfg.get('outside_names') else {}
        for item in sorted(by_chapter[cid], key=lambda i: i['item_id']):
            fam = family(item)
            if not OLD[fam].match(item['question']): removed.append({'item_id': item['item_id'], 'reason': 'unknown_wording'}); continue
            item = {**item, '_pages': ch.pages}
            if fam in ('count_apps', 'count_texts'): new, why = fix_count(item, ch, fam)
            elif fam == 'compare_text_count': new, why = fix_compare(item, ch, cfg, used)
            else: new, why = fix_constraints(item, ch, cfg, outside)
            if new is not None: fixed.append(new); counts[fam + ':' + new['fix']['kind']] += 1
            elif why: removed.append({'item_id': item['item_id'], 'family': fam, 'reason': why}); counts[fam + ':removed:' + why] += 1
            else: counts[fam + ':unchanged'] += 1
    out.mkdir(parents=True, exist_ok=True)
    publish(out / 'config.json', config)
    publish(out / 'items.json', {'schema': STORE, 'items': fixed, 'removed': removed})
    report = {'schema': STORE, 'version': VERSION, 'items': len(fixed), 'removed': len(removed), 'counts': dict(sorted(counts.items()))}
    publish(out / 'report.json', report)
    publish(out / 'manifest.json', {'schema': STORE, 'config_sha256': stable(config),
                                    'outputs_sha256': {n: digest(out / n) for n in ('config.json', 'items.json', 'report.json')},
                                    'release_status': 'not_approved'})
    return report


def load(root):
    root = Path(root)
    m = read(root / 'manifest.json')
    for n, sha in m['outputs_sha256'].items():
        if digest(root / n) != sha: raise ValueError('pool_fix store changed: ' + n)
    doc = read(root / 'items.json')
    return doc['items'], doc['removed']


def _recheck_chapter(task):
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from comics_qa.tasks.graph.crl.rich_contract import load_optional
    from .pool_fix_check import check
    from .story_names import overlay
    roots, cid, cfg, group = task
    g, v, pins = load_world(roots[0], roots[1], cid); rich = load_optional(*roots, cid, pins); v = overlay(v, cfg)
    return [{'item_id': i['item_id'], 'family': family(i), **check(i, g, v, rich, cfg)} for i in group]


def recheck(bench_root, store):
    """Fresh independent check of every saved item (pool_fix_check); COMICSQA_JOBS worker processes, same result order."""
    from .story_families import _map
    config = read(Path(store) / 'config.json'); cfg = config['settings']; items, _ = load(store)
    root = Path(bench_root).resolve(); roots = [root / p for p in ('evidence/ckg/v1', 'evidence/name_visibility/v1', 'evidence/ckg3/v1')]
    by_chapter = defaultdict(list)
    for item in items: by_chapter[item['chapter_id']].append(item)
    results = [r for part in _map(_recheck_chapter, [(roots, cid, cfg, by_chapter[cid]) for cid in sorted(by_chapter)]) for r in part]
    return {'schema': 'comics_qa.benchmark1000.pool_fix_check.1', 'store_manifest_sha256': digest(Path(store) / 'manifest.json'),
            'verified': sum(r['verified'] for r in results), 'rejected': sum(not r['verified'] for r in results),
            'errors': dict(Counter(e.split(':')[0] for r in results for e in r['errors'])), 'items': results}
