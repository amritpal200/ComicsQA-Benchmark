"""Wide versions of existing story families (P2 "bigger questions", STATUS.md plan 2026-12-04). Old families unchanged.

- quote_order_long:      order 6, 8 or 10 lines from as many different pages (sizes rotate, longest first).
- speaker_table_long:    who says each of eight lines (eight pages, four named options).
- script_error_long:     ten lines with speaker names, two swapped.
- relation_check_long:   eight statements linking two quoted lines each; which are false (one to three are).
- event_order_long:      order six moments (AI-written event facts; needs_human_verification; own store, `event-pilot --long-order`).

These add BREADTH (more independent lookups), not dependency depth; story_hops counts the lookups.
Selection logic is reused from the short families; wording, item identity and size are set here. Human annotations only
(except event_order_long). `coverage_relax` as in story_deep (user decision 2026-12-18). Checked by story_wide_check.
A five-clue puzzle (clue_puzzle_line_long) was tried on all 50 chapters and gave no question: five clues that are all
necessary do not occur. Its code and checker are kept, off by default (cfg['long_clues']).
"""
import random
from collections import Counter, defaultdict
from .story_deep import _relaxed, relax_config
from .story_expand import script_error
from .story_families import World, core_of, key, make, names_in
from .story_relational import CLUE_TEXT, STATEMENT_TEXT, Rel, clue_puzzle_line, relation_check
from .io import stable

VERSION = 'story_wide.1'
ADDITION = {'batch': '2026-12-p2', 'kind': 'wide'}
ALPHA = 'ABCDEFGHIJ'
WORD = {6: 'six', 8: 'eight', 10: 'ten'}
WIDE_DEFAULTS = {'order_sizes': (10, 8, 6), 'order_items': 6, 'table_lines': 8, 'script_lines': 10, 'statements': 8,
                 'clues': (5,), 'clue_attempts': 3000, 'puzzles_per_target': 1, 'min_span': 5, 'max_not_drawn': 1, 'min_gap': 3,
                 'per_family': 4, 'event_order_size': 6}


def world(g, v, rich, cfg):
    w = World(g, v, rich)
    ok = _relaxed(cfg.get('coverage_relax'))
    for (page, fam), c in list(w.coverage.items()):
        if c.get('status') == 'open' and (page, fam) in ok: w.coverage[(page, fam)] = dict(c, status='closed_assumed')
    return w


def _rename(item, family, question):
    item['family'], item['question'] = family, question
    item['reasoning_tags'] = ['story', family] + [t for t in item['reasoning_tags'] if t == 'long_relational']
    item['features']['semantic_target'] = stable([family, sorted(l['text_id'] for l in item['evidence']['lines'])])
    return item


def quote_order_long(w, lines, cfg):
    items, used = [], set()
    by_page = defaultdict(list)
    for l in sorted(lines, key=lambda x: key(cfg['seed'], 'qol-line', x['text_id'])): by_page[l['page_id']].append(l)
    rng = random.Random(key(cfg['seed'], 'qol', w.g['chapter_id']))
    for i in range(cfg['order_items'] * 10):
        if len(items) >= cfg['order_items']: break
        free = [p for p in sorted(by_page, key=w.pos.get) if any(l['text_id'] not in used for l in by_page[p])]
        want = cfg['order_sizes'][len(items) % len(cfg['order_sizes'])]
        n = next((s for s in sorted(cfg['order_sizes'], reverse=True) if s <= want and s <= len(free)), None)
        if n is None: break
        pages = sorted(rng.sample(free, n), key=w.pos.get)
        picked = [next(l for l in by_page[p] if l['text_id'] not in used) for p in pages]
        if len({l['speaker'] for l in picked}) < 2: continue
        shown = sorted(picked, key=lambda l: key(cfg['seed'], 'qol-show', l['text_id']))
        if shown == picked: shown = picked[1:] + picked[:1]
        options = [{'letter': ALPHA[k], 'text_id': l['text_id'], 'text': l['quote']} for k, l in enumerate(shown)]
        question = ('Put these ' + WORD[n] + ' lines in the order they appear in the chapter, first to last: '
                    + '; '.join(o['letter'] + ') "' + o['text'] + '"' for o in options) + '. Answer with the ' + WORD[n] + ' letters.')
        items.append(make(w, 'quote_order_long', question, options, {'type': 'sequence', 'value': [ALPHA[shown.index(l)] for l in picked]},
                          'sequence', 'compare', {'lines': picked}, pages, n, None))
        used.update(l['text_id'] for l in picked)
    return items


def speaker_table_long(w, lines, cfg):
    """Eight lines from eight pages said by three or four readable characters (at most four lines each), four options."""
    items, used = [], set()
    pool = sorted((l for l in lines if l['speaker'] in w.names), key=lambda l: key(cfg['seed'], 'stl', l['text_id']))
    n = cfg['table_lines']
    for start in range(len(pool)):
        if len(items) >= cfg['per_family']: break
        picked, count, pages = [], Counter(), set()
        for l in pool[start:] + pool[:start]:
            s = l['speaker']
            if len(picked) == n or l['text_id'] in used or l['page_id'] in pages or count[s] >= 4: continue
            if s not in count and (len(count) == 4 or w.names[s] in {w.names[c] for c in count}): continue
            picked.append(l); count[s] += 1; pages.add(l['page_id'])
        if len(picked) < n or len(count) < 3: continue
        extra = sorted((c for c in w.names if c not in count and w.names[c] not in {w.names[s] for s in count}),
                       key=lambda c: (c not in w.speaks, key(cfg['seed'], 'stl-x', picked[0]['text_id'], c)))
        order = (list(count) + extra)[:4]
        if len(order) < 4 or names_in(' '.join(l['quote'] for l in picked), [f for c in order for f in w.forms(c)]): continue
        order = sorted(order, key=lambda c: key(cfg['seed'], 'stl-letter', picked[0]['text_id'], c))
        options = [{'letter': ALPHA[i], 'identity_id': c, 'text': w.names[c]} for i, c in enumerate(order)]
        question = ('Who says each of these lines? Options: ' + '; '.join(o['letter'] + ') ' + o['text'] for o in options) + '. Lines: '
                    + ' '.join(f'({k + 1}) "{l["quote"]}"' for k, l in enumerate(picked)) + ' Answer with one letter per line, in order.')
        items.append(make(w, 'speaker_table_long', question, options, {'type': 'sequence', 'value': [ALPHA[order.index(l['speaker'])] for l in picked]},
                          'multi_part', 'aggregate', {'lines': picked, 'option_visibility': {c: w.vis[c]['verified_evidence_ids'] for c in order}},
                          sorted(pages, key=w.pos.get), n, None))
        used.update(l['text_id'] for l in picked)
    return items


def generate(g, v, rich, cfg):
    w = world(g, v, rich, cfg); lines = w.lines(cfg)
    items = quote_order_long(w, lines, cfg) + speaker_table_long(w, lines, cfg)
    for it in script_error(w, lines, cfg):
        items.append(_rename(it, 'script_error_long', it['question'].replace('Here are six lines', 'Here are ten lines', 1)))
    r = Rel(w)
    for it in relation_check(w, r, lines, cfg):
        q = it['question'].replace('Read these five statements', 'Read these eight statements', 1)
        items.append(_rename(it, 'relation_check_long', q))
    if cfg.get('long_clues'):
        for it in clue_puzzle_line(w, r, lines, cfg): items.append(_rename(it, 'clue_puzzle_line_long', it['question']))
    return items, len(lines)


def _finish(item):
    item['version'] = VERSION; item['question_form'] = 'wide'; item['addition'] = dict(ADDITION)
    item['item_id'] = 'story:' + stable(core_of(item))
    return item


def _checked(items, g, v, rich, cfg, events=None):
    from .story_check import check
    kept, rejected = [], []
    for item in items:
        r = check(item, g, v, rich, cfg, events=events)
        (kept if r['verified'] else rejected).append(item if r['verified'] else {'item_id': item['item_id'], 'family': item['family'], 'errors': r['errors']})
    return kept, rejected


def chapter(g, v, rich, cfg):
    items, eligible = generate(g, v, rich, cfg)
    kept, rejected = _checked([_finish(i) for i in items], g, v, rich, cfg)
    return {'chapter_id': g['chapter_id'], 'eligible_lines': eligible, 'items': kept, 'rejected': rejected,
            'counts': dict(Counter(i['family'] for i in kept))}


def event_order_long(w, facts, cfg):
    """Six moments on six pages. Called by story_events.chapter when cfg['long_order'] is set (same facts and audit gate)."""
    from .story_events import moment
    n, items, used = cfg.get('event_order_size', 6), [], set()
    rng = random.Random(key(cfg['seed'], 'eol', w.g['chapter_id']))
    by_page = defaultdict(list)
    for f in sorted(facts, key=lambda x: key(cfg['seed'], 'eol-fact', x['fact_id'])): by_page[f['page_id']].append(f)
    for _ in range(cfg['per_family'] * 20):
        if len(items) >= cfg['per_family']: break
        free = [p for p in sorted(by_page, key=w.pos.get) if any(f['fact_id'] not in used for f in by_page[p])]
        if len(free) < n: break
        picked = [next(f for f in by_page[p] if f['fact_id'] not in used) for p in sorted(rng.sample(free, n), key=w.pos.get)]
        if len({f['identity_id'] for f in picked}) < 2: continue
        shown = sorted(picked, key=lambda f: key(cfg['seed'], 'eol-show', f['fact_id']))
        if shown == picked: shown = picked[1:] + picked[:1]
        options = [{'letter': ALPHA[i], 'fact_id': f['fact_id'], 'text': moment(f['statement'])} for i, f in enumerate(shown)]
        if len({o['text'] for o in options}) != n: continue
        question = ('Put these ' + WORD[n] + ' moments in the order they are shown in the chapter, first to last: '
                    + ' '.join(o['letter'] + ') ' + o['text'] for o in options) + ' Answer with the ' + WORD[n] + ' letters.')
        items.append(_finish(make(w, 'event_order_long', question, options, {'type': 'sequence', 'value': [ALPHA[shown.index(f)] for f in picked]},
                                  'sequence', 'compare', {'lines': [], 'events': picked}, [f['page_id'] for f in picked], n, None)))
        used.update(f['fact_id'] for f in picked)
    return items


def run(bench_root, out, chapters=None, overrides=None):
    from pathlib import Path
    from .story_families import DEFAULTS, run as story_run
    from .story_names import settings
    names = Path(__file__).resolve().parents[3] / 'configs/benchmark1000/display_names_v2.json'
    cfg = settings({**DEFAULTS, **WIDE_DEFAULTS, 'coverage_relax': relax_config(bench_root), 'display_names': str(names), **(overrides or {})})
    return story_run(bench_root, out, chapters, cfg, chapter_fn=chapter, version=VERSION)
