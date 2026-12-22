"""Deep dependent-chain families (P2; docs/notes/question_ideas.md families 1 and 4; user approval 2026-12-18).

- joint_speaker_switch: 'Consider the speakers of "<Q1>" and "<Q2>". Find the first page after both lines where both of
  these speakers speak. Exactly one other character also speaks on that page. On which later page does that character
  speak next?' (answer: page). Contrast member (same quotes): '... is that character next drawn?'.
- derived_interval: 'Consider the speakers of "<Q1>" (the first speaker) and "<Q2>" (the second speaker). Find the first
  page after both lines where both speakers speak. Then find the first later page where the first speaker speaks and
  the second speaker is not drawn. How many different characters speak on the pages strictly between those two pages?
  Count the two speakers too if they speak there.' (answer: count).

Facts: human speaker links (every link, also texts with two speakers) and character boxes. "First", "only" and "not"
claims use only pages with closed coverage for that predicate; with `coverage_relax` (user decision 2026-12-18) a page
whose only unresolved CKG-0 issue is `box_outside_image` counts as closed. Unnamed people count as people: an unnamed
speaker on the switch page or inside the interval makes the question ambiguous, so it is not generated. The switch
character's name is never shown, so it needs a known (non-generic) identity, not a readable name.
Shortcut tests: joint answer must differ from 'follow A' and 'follow B'; the contrast answer likewise for drawings;
derived intervals must not be empty. One question per resolved path (different quotes on the same path are one task);
per chapter at most `per_family` per family, longest span first, the same answer value and the same quote at most
`max_same_answer` times.
Checked by story_deep_check (independent of this module). New questions carry `addition`.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path
from .io import digest, stable
from .story_families import World, key, make, core_of

VERSION = 'story_deep.1'
ADDITION = {'batch': '2026-12-p2', 'kind': 'deep_chain'}
DEEP_DEFAULTS = {'per_family': 12, 'max_same_answer': 2}
SPEAK, DRAW = ('text_boxes', 'speaker_links'), ('char_boxes', 'names')
JOINT = ('Consider the speakers of "{a}" and "{b}". Find the first page after both lines where both of these speakers speak. '
         'Exactly one other character also speaks on that page.')
JOINT_END = {'speaks': ' On which later page does that character speak next?', 'drawn': ' On which later page is that character next drawn?'}
DERIVED = ('Consider the speakers of "{a}" (the first speaker) and "{b}" (the second speaker). Find the first page after both lines '
           'where both speakers speak. Then find the first later page where the first speaker speaks and the second speaker is '
           'not drawn. How many different characters speak on the pages strictly between those two pages? Count the two speakers '
           'too if they speak there.')


def relax_config(bench_root, codes=('box_outside_image',)):
    path = Path(bench_root).resolve() / 'reports/ckg0/review_v1/unresolved_issues.jsonl'
    return {'issues': str(path), 'issues_sha256': digest(path), 'codes': sorted(codes)}


def _relaxed(relax):
    """(page_id, family) pairs that count as closed under the relax policy."""
    if not relax: return set()
    if digest(relax['issues']) != relax['issues_sha256']: raise ValueError('CKG-0 issues file changed')
    codes = defaultdict(set)
    with open(relax['issues'], encoding='utf-8') as f:
        for line in f:
            r = json.loads(line)
            for fam in r['families']: codes[(r['page_id'], fam)].add(r['code'])
    return {k for k, c in codes.items() if c <= set(relax['codes'])}


class Deep:
    def __init__(self, g, v, rich, cfg):
        self.w = w = World(g, v, rich)
        ok = _relaxed(cfg.get('coverage_relax'))
        for (page, fam), c in list(w.coverage.items()):
            if c.get('status') == 'open' and (page, fam) in ok: w.coverage[(page, fam)] = dict(c, status='closed_assumed')
        self.pages, self.n = g['page_ids'], len(g['page_ids'])
        self.spk, self.unknown = defaultdict(set), set()
        for text, links in w.spoken_by.items():
            if text not in w.on_page: continue
            p = w.pos[w.on_page[text]['args'][1]]
            for l in links:
                if l['args'][1] in w.is_char: self.spk[p].add(w.is_char[l['args'][1]]['args'][1])
                else: self.unknown.add(p)
        self.drawn = {w.pos[p]: s for p, s in w.on_page_ids.items()}
        self.sclosed = {i + 1 for i, p in enumerate(self.pages) if w.closed(p, SPEAK) and i + 1 not in self.unknown}
        self.dclosed = {i + 1 for i, p in enumerate(self.pages) if w.closed(p, DRAW)}
        self.known = ({c for c in w.presence} | {c for x in self.spk.values() for c in x}) - w.generic
        self.lines = [dict(l, p=w.pos[l['page_id']]) for l in w.lines(cfg) if l['speaker'] in self.known]
        self.by = defaultdict(list)
        for l in self.lines: self.by[l['speaker']].append(l)

    def first(self, start, test, need):
        for p in range(start + 1, self.n + 1):
            if p not in need: return None
            if test(p): return p
        return None

    def speaks(self, c, p): return c in self.spk.get(p, ())
    def is_drawn(self, c, p): return c in self.drawn.get(p, ())
    def pid(self, p): return self.pages[p - 1]


def _strip(l): return {k: v for k, v in l.items() if k != 'p'}


def joint_candidates(d):
    found = {}
    for a in sorted(d.by):
        for b in sorted(d.by):
            if a >= b: continue
            for la in d.by[a]:
                for lb in d.by[b]:
                    start = max(la['p'], lb['p'])
                    s = d.first(start, lambda p: d.speaks(a, p) and d.speaks(b, p), d.sclosed)
                    if s is None: continue
                    others = d.spk[s] - {a, b}
                    if len(others) != 1 or next(iter(others)) not in d.known: continue
                    c = next(iter(others))
                    e = d.first(s, lambda p: d.speaks(c, p), d.sclosed)
                    if e is None or e in {d.first(s, lambda p, x=x: d.speaks(x, p), d.sclosed) for x in (a, b)}: continue
                    e2 = d.first(s, lambda p: d.is_drawn(c, p), d.dclosed)
                    if e2 is not None and (e2 == e or e2 in {d.first(s, lambda p, x=x: d.is_drawn(x, p), d.dclosed) for x in (a, b)}): e2 = None
                    path = (a, b, s, c, e)
                    span = e - min(la['p'], lb['p'])
                    first_l, second_l = sorted([la, lb], key=lambda l: (l['p'], l['text_id']))
                    cand = (span, first_l, second_l, s, c, e, e2)
                    if path not in found or (span, key(0, first_l['text_id'], second_l['text_id'])) > (found[path][0], key(0, found[path][1]['text_id'], found[path][2]['text_id'])):
                        found[path] = cand
    return list(found.values())


def derived_candidates(d):
    found = {}
    for a in sorted(d.by):
        for b in sorted(d.by):
            if a == b: continue
            for la in d.by[a]:
                for lb in d.by[b]:
                    if la['p'] > lb['p'] or la['text_id'] == lb['text_id']: continue
                    s = d.first(lb['p'], lambda p: d.speaks(a, p) and d.speaks(b, p), d.sclosed)
                    if s is None: continue
                    e = d.first(s, lambda p: d.speaks(a, p) and not d.is_drawn(b, p), d.sclosed & d.dclosed)
                    if e is None or e <= s + 1: continue
                    inner = set().union(*[d.spk[p] for p in range(s + 1, e)])
                    if not inner or inner & d.w.generic: continue
                    span = e - la['p']
                    path = (a, b, s, e)
                    cand = (span, la, lb, s, e, len(inner))
                    if path not in found or (span, key(0, la['text_id'], lb['text_id'])) > (found[path][0], key(0, found[path][1]['text_id'], found[path][2]['text_id'])):
                        found[path] = cand
    return list(found.values())


def _select(cands, answer_of, cfg, salt):
    """Longest span first; the same answer value and the same quote at most max_same_answer times per chapter."""
    out, used, quotes = [], Counter(), Counter()
    for c in sorted(cands, key=lambda c: (-c[0], key(cfg['seed'], salt, c[1]['text_id'], c[2]['text_id']))):
        if len(out) >= cfg['per_family']: break
        ids = (c[1]['text_id'], c[2]['text_id'])
        if used[answer_of(c)] >= cfg['max_same_answer'] or any(quotes[t] >= cfg['max_same_answer'] for t in ids): continue
        used[answer_of(c)] += 1; quotes.update(ids); out.append(c)
    return out


def _item(d, family, question, answer, evidence, pages, identity, hops=5):
    item = make(d.w, family, question, [], answer, 'page' if answer['type'] == 'page' else 'count', 'chain', evidence,
                [d.pid(p) for p in sorted(set(pages))], hops, identity)
    item['version'] = VERSION; item['question_form'] = 'deep_chain'; item['addition'] = dict(ADDITION)
    return item


def chapter(g, v, rich, cfg):
    from .story_check import check, check_pair
    cfg = {**DEEP_DEFAULTS, **cfg}
    d = Deep(g, v, rich, cfg)
    items = []
    for span, l1, l2, s, c, e, e2 in _select(joint_candidates(d), lambda c: c[5], cfg, 'jss'):
        ev = {'lines': [_strip(l1), _strip(l2)], 'next_pages': [d.pid(s), d.pid(e)], 'switch_to': c, 'relation': 'speaks'}
        base = JOINT.format(a=l1['quote'], b=l2['quote'])
        one = _item(d, 'joint_speaker_switch', base + JOINT_END['speaks'], {'type': 'page', 'value': e}, ev, [l1['p'], l2['p'], s, e], c)
        if e2 is None: items.append(one); continue
        two = _item(d, 'joint_speaker_switch', base + JOINT_END['drawn'], {'type': 'page', 'value': e2},
                    dict(ev, next_pages=[d.pid(s), d.pid(e2)], relation='drawn'), [l1['p'], l2['p'], s, e2], c)
        pair = 'pair:' + stable([one['item_id'], two['item_id']])
        for role, it in enumerate((one, two)):
            it['contrast'] = {'kind': 'switch', 'pair_id': pair, 'role': role}
            it['item_id'] = 'story:' + stable(core_of(it))
        items += [one, two]
    for span, la, lb, s, e, n in _select(derived_candidates(d), lambda c: c[5], cfg, 'di'):
        ev = {'lines': [_strip(la), _strip(lb)], 'next_pages': [d.pid(s), d.pid(e)]}
        items.append(_item(d, 'derived_interval', DERIVED.format(a=la['quote'], b=lb['quote']), {'type': 'count', 'value': n}, ev,
                           [la['p'], lb['p'], s, e], None))
    kept, rejected = [], []
    for item in items:
        r = check(item, g, v, rich, cfg)
        if r['verified'] and 'contrast' in item:
            r = {'verified': not check_pair([i for i in items if i.get('contrast', {}).get('pair_id') == item['contrast']['pair_id']]),
                 'errors': check_pair([i for i in items if i.get('contrast', {}).get('pair_id') == item['contrast']['pair_id']])}
        (kept if r['verified'] else rejected).append(item if r['verified'] else {'item_id': item['item_id'], 'errors': r['errors']})
    pairs = Counter(i['contrast']['pair_id'] for i in kept if 'contrast' in i)
    kept = [i for i in kept if 'contrast' not in i or pairs[i['contrast']['pair_id']] == 2]  # keep pairs whole
    return {'chapter_id': g['chapter_id'], 'eligible_lines': len(d.lines), 'items': kept, 'rejected': rejected,
            'counts': dict(Counter(i['family'] for i in kept))}


def run(bench_root, out, chapters=None, overrides=None):
    from .story_families import DEFAULTS, run as story_run
    cfg = {**DEFAULTS, **DEEP_DEFAULTS, 'coverage_relax': relax_config(bench_root), **(overrides or {})}
    return story_run(bench_root, out, chapters, cfg, chapter_fn=chapter, version=VERSION)


# ---- story_deep.2 (redesign approved 2026-12-18): state_transition_page, temporal_bridge_rare ----------------------
# Separate store (story_deep_v1 unchanged). Names are shown only in temporal_bridge_rare answers, so this store uses the
# display_names.2 overlay (names as the chapter writes them).
VERSION2 = 'story_deep.2'
STATE = ('Consider the speaker of "{a}". Find the first page after this line where that speaker is drawn but says nothing. '
         'On which later page does that speaker speak next?')
BRIDGE = ('Consider the speakers of "{a}" (the first speaker) and "{b}" (the second speaker). On the pages strictly between these '
          'two lines, exactly one other character speaks on a page where the first speaker also speaks, and later on a page where '
          'the second speaker also speaks. Who is this character?')


def main_characters(d):
    """The chapter's two most-drawn characters with a readable name (a main-character guess must not solve the item)."""
    return sorted((c for c in d.w.names if c not in d.w.generic and c in d.w.presence), key=lambda c: (-len(d.w.presence[c]), c))[:2]


def state_candidates(d):
    found = {}
    for a in sorted(d.by):
        for l in d.by[a]:
            f = d.first(l['p'], lambda p: d.is_drawn(a, p) and not d.speaks(a, p), d.sclosed & d.dclosed)
            if f is None: continue
            g = d.first(f, lambda p: d.speaks(a, p), d.sclosed)
            if g is None or g == d.first(l['p'], lambda p: d.speaks(a, p), d.sclosed): continue  # the silence must matter
            cand = (g - l['p'], l, l, f, g)
            if (a, f, g) not in found or cand[0] > found[(a, f, g)][0]: found[(a, f, g)] = cand
    return list(found.values())


def bridge_candidates(d):
    main, found = set(main_characters(d)), {}
    for la in d.lines:
        for lb in d.lines:
            a, b = la['speaker'], lb['speaker']
            if a == b or lb['p'] - la['p'] < 3: continue
            inside = range(la['p'] + 1, lb['p'])
            if any(p not in d.sclosed for p in inside): continue
            cands = {x for p1 in inside if d.speaks(a, p1) for x in d.spk[p1] - {a, b}
                     if any(d.speaks(x, p2) and d.speaks(b, p2) for p2 in range(p1 + 1, lb['p']))}
            if len(cands) != 1: continue
            x = next(iter(cands))
            if x in d.w.generic or x not in d.w.names or x in main: continue
            from .story_families import names_in
            if names_in(la['quote'] + ' ' + lb['quote'], d.w.forms(x)): continue
            cand = (lb['p'] - la['p'], la, lb, x)
            if (a, b, x) not in found or cand[0] > found[(a, b, x)][0]: found[(a, b, x)] = cand
    return list(found.values())


def chapter2(g, v, rich, cfg):
    from .story_check import check
    cfg = {**DEEP_DEFAULTS, **cfg}
    d = Deep(g, v, rich, cfg)
    items = []
    for span, l, _, f, gp in _select_one(state_candidates(d), lambda c: c[4], cfg, 'stp'):
        ev = {'lines': [_strip(l)], 'next_pages': [d.pid(f), d.pid(gp)]}
        it = _item(d, 'state_transition_page', STATE.format(a=l['quote']), {'type': 'page', 'value': gp}, ev, [l['p'], f, gp], l['speaker'], hops=3)
        it['version'] = VERSION2; items.append(it)
    for span, la, lb, x in _select(bridge_candidates(d), lambda c: c[3], cfg, 'tbr'):
        ev = {'lines': [_strip(la), _strip(lb)], 'bridge': x, 'main_characters': main_characters(d)}
        it = make(d.w, 'temporal_bridge_rare', BRIDGE.format(a=la['quote'], b=lb['quote']), [],
                  {'type': 'character', 'value': d.w.names[x], 'identity_id': x, 'accepted_forms': d.w.forms(x)},
                  'character', 'chain', ev, [la['page_id'], lb['page_id']], 4, x)
        it.update(version=VERSION2, question_form='deep_chain', addition=dict(ADDITION)); items.append(it)
    kept, rejected = [], []
    for item in items:
        r = check(item, g, v, rich, cfg)
        (kept if r['verified'] else rejected).append(item if r['verified'] else {'item_id': item['item_id'], 'errors': r['errors']})
    return {'chapter_id': g['chapter_id'], 'eligible_lines': len(d.lines), 'items': kept, 'rejected': rejected,
            'counts': dict(Counter(i['family'] for i in kept))}


def _select_one(cands, answer_of, cfg, salt):
    """_select for one-quote candidates (the quote is used once in the cap)."""
    out, used, quotes = [], Counter(), Counter()
    for c in sorted(cands, key=lambda c: (-c[0], key(cfg['seed'], salt, c[1]['text_id']))):
        if len(out) >= cfg['per_family']: break
        if used[answer_of(c)] >= cfg['max_same_answer'] or quotes[c[1]['text_id']] >= cfg['max_same_answer']: continue
        used[answer_of(c)] += 1; quotes[c[1]['text_id']] += 1; out.append(c)
    return out


def run2(bench_root, out, chapters=None, overrides=None):
    from .story_families import DEFAULTS, run as story_run
    from .story_names import settings
    names = Path(__file__).resolve().parents[3] / 'configs/benchmark1000/display_names_v2.json'
    cfg = settings({**DEFAULTS, **DEEP_DEFAULTS, 'coverage_relax': relax_config(bench_root), 'display_names': str(names), **(overrides or {})})
    return story_run(bench_root, out, chapters, cfg, chapter_fn=chapter2, version=VERSION2)
