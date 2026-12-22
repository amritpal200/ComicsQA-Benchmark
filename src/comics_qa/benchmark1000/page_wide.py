"""Multi-page perception and character questions with page ranges (page_wide.1; P2 "bigger questions"). New items only.

- text_total / apps_total: total dialogue-or-narration texts / character drawings on five consecutive pages.
- most_texts_page / most_apps_page: which of ten consecutive pages has the most (unique, ahead by at least two).
- character_pages: on which of ten consecutive pages a named character is drawn / speaks (two to eight pages).
- all_pages_set: which named characters are drawn on all of four (else three) given pages (at least two; every page is needed).

Page items like page_families.1: same item and store schema, loaded and re-checked through page_families (its checker
dispatches these families to page_wide_check). Every page used has closed coverage for the counted boxes, with the user's
border-box rule (`coverage_relax`, 2026-12-18). Unnamed people are page-local, so they can never be "on all pages".
"""
from collections import Counter
from .page_families import APPS_RULE, CLOSED, DEFAULTS, ITEM, TEXT_RULE, Chapter
from .io import stable
from .story_deep import _relaxed

VERSION = 'page_wide.1'
FAMILIES = ('text_total', 'apps_total', 'most_texts_page', 'most_apps_page', 'character_pages', 'all_pages_set')
WIDE = {'total_pages': 5, 'range_pages': 10, 'max_total': 30, 'min_total': 8, 'lead': 2, 'quota': {
    'text_total': 3, 'apps_total': 3, 'most_texts_page': 3, 'most_apps_page': 3, 'character_pages': 6, 'all_pages_set': 4}}
NEED = {'texts': ('text_boxes',), 'apps': ('char_boxes',), 'drawn': ('char_boxes', 'names'),
        'speaks': ('char_boxes', 'names', 'text_boxes', 'speaker_links')}
Q = {'text_total': 'How many pieces of dialogue or narration text are there in total on pages {a} to {b}, both included? ' + TEXT_RULE,
     'apps_total': 'How many times are characters drawn in total on pages {a} to {b}, both included? ' + APPS_RULE,
     'most_texts_page': 'Which page from page {a} to page {b}, both included, has the most pieces of dialogue or narration text? ' + TEXT_RULE,
     'most_apps_page': 'On which page from page {a} to page {b}, both included, are characters drawn the most times? ' + APPS_RULE,
     'character_pages:drawn': 'On which pages from page {a} to page {b}, both included, is {n} drawn? Give all of these page numbers.',
     'character_pages:speaks': 'On which pages from page {a} to page {b}, both included, does {n} speak? Give all of these page numbers.',
     'all_pages_set': 'Which named characters are drawn on all of pages {p}? Name all of them.'}


def _item(ch, family, question, answer, fmt, pages, evidence):
    core = {'family': family, 'chapter_id': ch.g['chapter_id'], 'question': question, 'answer': answer}
    return {'schema': ITEM, 'version': VERSION, 'item_id': 'page:' + stable(core), **core, 'split': ch.split, 'options': [], 'answer_format': fmt,
            'evidence': evidence, 'addition': {'batch': '2026-12-p2', 'kind': 'wide'}, 'question_form': 'page_reference',
            'reasoning_structure': 'aggregate',
            'complexity': {'necessary_pages': [ch.pages[p] for p in pages], 'meaningful_hops': len(pages), 'story_hops': None},
            'verification': {'proof': 'page_wide_checked', 'human': 'pending', 'release': 'pending'}}


def _spread(cands, quota, pages_of, answer_of, max_same=2):
    """Hardest first; one page range or page set may share at most half of its pages with an already chosen one."""
    out, seen, answers = [], [], Counter()
    for c in sorted(cands, key=lambda c: c[0]):
        if len(out) >= quota: break
        pages = set(pages_of(c))
        if any(len(pages & s) > len(pages) / 2 for s in seen) or answers[answer_of(c)] >= max_same: continue
        out.append(c); seen.append(pages); answers[answer_of(c)] += 1
    return out


def chapter(g, v, cfg):
    ch = Chapter(g, v)
    ok = _relaxed(cfg.get('coverage_relax'))
    for k, s in list(ch.cov.items()):
        if s == 'open' and k in ok: ch.cov[k] = 'closed_assumed'
    n, items, tie = len(ch.pages), [], lambda *x: stable([cfg['seed'], *x])
    closed = {k: [ch.closed(p, fams) for p in ch.pages] for k, fams in NEED.items()}
    count = {'texts': [ch.texts[p] for p in ch.pages], 'apps': [ch.apps[p] for p in ch.pages]}
    for kind, total, most in (('texts', 'text_total', 'most_texts_page'), ('apps', 'apps_total', 'most_apps_page')):
        c, k, cands = count[kind], cfg['total_pages'], []
        for a in range(n - k + 1):
            t = sum(c[a:a + k])
            if all(closed[kind][a:a + k]) and max(c[a:a + k]) <= cfg['max_count'] and cfg['min_total'] <= t <= cfg['max_total']:
                cands.append((tie(total, a), a, t))  # random order: 'largest first' would put every answer near the cap
        for _, a, t in _spread(cands, cfg['quota'][total], lambda x: range(x[1], x[1] + k), lambda x: x[2], 1):
            items.append(_item(ch, total, Q[total].format(a=a + 1, b=a + k), {'type': 'int', 'value': t}, 'count', range(a, a + k), {'counts': c[a:a + k]}))
        k, cands = cfg['range_pages'], []
        for a in range(n - k + 1):
            w = c[a:a + k]; top = sorted(w)[::-1]
            if all(closed[kind][a:a + k]) and top[0] <= cfg['max_count'] and top[0] - top[1] >= cfg['lead']:
                cands.append(((top[0] - top[1], -sum(w), tie(most, a)), a, a + w.index(top[0])))
        for _, a, p in _spread(cands, cfg['quota'][most], lambda x: range(x[1], x[1] + k), lambda x: x[2], 1):
            items.append(_item(ch, most, Q[most].format(a=a + 1, b=a + k), {'type': 'page', 'value': p + 1}, 'page', range(a, a + k), {'counts': c[a:a + k]}))
    k, cands = cfg['range_pages'], []
    for kind, who in (('drawn', ch.drawn), ('speaks', ch.speakers)):
        for a in range(n - k + 1):
            if not all(closed[kind][a:a + k]): continue
            for x in ch.names:
                pages = [p for p in range(a, a + k) if x in who[ch.pages[p]]]
                # hardest: many switches between "on" and "off" pages
                flips = sum((p in pages) != (p + 1 in pages) for p in range(a, a + k - 1))
                if 2 <= len(pages) <= 8 and flips >= 2: cands.append(((-flips, kind == 'drawn', tie(kind, a, x)), a, x, kind, pages))
    per = {}
    for c in sorted(cands, key=lambda c: c[0]): per.setdefault((c[2], c[3]), []).append(c)
    first = [c for group in per.values() for c in group[:1]]  # one range per character and condition
    chosen, used = [], Counter()
    for c in sorted(first, key=lambda c: c[0]):
        if len(chosen) < cfg['quota']['character_pages'] and used[c[3]] < (cfg['quota']['character_pages'] + 1) // 2: chosen.append(c); used[c[3]] += 1
    for _, a, x, kind, pages in chosen:
        items.append(_item(ch, 'character_pages', Q['character_pages:' + kind].format(a=a + 1, b=a + k, n=ch.names[x]), {'type': 'set', 'value': [p + 1 for p in pages]},
                           'set', range(a, a + k), {'identity_id': x, 'condition': kind}))
    items += _all_pages(ch, cfg, closed['drawn'], tie)
    return items


def _all_pages(ch, cfg, closed, tie):
    named = [ch.drawn[p] - ch.generic for p in ch.pages]
    n, gap, cands = len(ch.pages), cfg['min_gap_pages'], []
    pages = [p for p in range(n) if closed[p] and len(named[p]) >= 3]
    def grow(chosen, shared, size):
        if len(chosen) == size:
            if any(x not in ch.names for x in shared) or len({ch.names[x] for x in shared}) != len(shared): return
            if any(set.intersection(*(named[q] for q in chosen if q != p)) == shared for p in chosen): return  # every page must matter
            cands.append(((-size, -len(shared), -len(set().union(*(named[p] for p in chosen))), tie('aps', *chosen)), tuple(chosen), frozenset(shared))); return
        for p in pages:
            if chosen and p - chosen[-1] < gap: continue
            s = named[p] if not chosen else shared & named[p]
            if len(s) >= 2: grow(chosen + [p], s, size)
    for size in (4, 3): grow([], set(), size)
    out = []
    for _, chosen, shared in _spread(cands, cfg['quota']['all_pages_set'], lambda c: c[1], lambda c: c[2]):
        ids = sorted(shared, key=lambda c: (ch.names[c], c))
        answer = {'type': 'character_set', 'value': [ch.names[c] for c in ids], 'identity_ids': ids, 'accepted_forms': [sorted(ch.vis[c]['verified_forms']) for c in ids]}
        out.append(_item(ch, 'all_pages_set', Q['all_pages_set'].format(p=', '.join(str(p + 1) for p in chosen[:-1]) + ' and ' + str(chosen[-1] + 1)), answer, 'character_set', chosen, {'pages': [ch.pages[p] for p in chosen]}))
    return out


def run(bench_root, out, chapters=None, overrides=None):
    from pathlib import Path
    from .page_families import run as page_run
    from .story_deep import relax_config
    from .story_names import settings
    names = Path(__file__).resolve().parents[3] / 'configs/benchmark1000/display_names_v2.json'
    cfg = settings({**DEFAULTS, **WIDE, 'coverage_relax': relax_config(bench_root), 'display_names': str(names), **(overrides or {})})
    return page_run(bench_root, out, chapters, cfg, chapter_fn=chapter, version=VERSION)
