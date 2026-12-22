"""Panel-level questions (story_panel.1; P2). Quoted line -> the panel it is in -> who is drawn in that panel.

- panel_partner: 'Look at the panel where someone says "<Q>". Besides the speaker, which other character is drawn in that
  panel?' (one other character, readable name)
- panel_set:     the same with two or more others: name all of them.
- panel_count:   how many characters are drawn in that panel, the speaker included (three or more).
- panel_switch:  'In the panel where someone says "<Q>", exactly one other character is drawn besides the speaker. On which
  later page does that other character speak next?' (answer page; the name is never shown)

Panels are MAGI-3 boxes, taken as correct (user decision 2026-12-04); every item records `uses_model_facts`. Characters,
speakers and lines are human. A box belongs to a panel when at least 90% of its on-page area lies inside it. The line, its
speaker and every character box touching the panel must be clear cases; a box with 10-90% inside the panel rejects it.
The panel must matter: at least one more known character is drawn elsewhere on the page, outside this panel.
Unnamed people count as people: with one in the panel, partner/set/switch questions are not asked (panel_count counts them).
"""
from collections import Counter, defaultdict
from .io import stable
from .story_deep import ADDITION as _P2, Deep, relax_config
from .story_families import core_of, key, make, names_in

VERSION = 'story_panel.1'
ADDITION = {**_P2, 'kind': 'panel'}
PANEL_DEFAULTS = {'inside': 0.9, 'outside': 0.1, 'max_people': 6,  # more people = tiny background figures, not reliably countable
                   'quota': {'panel_partner': 6, 'panel_set': 6, 'panel_count': 6, 'panel_switch': 6}, 'max_same': 2}
Q = {'panel_partner': 'Look at the panel where someone says "{q}". Besides the speaker, which other character is drawn in that panel?',
     'panel_set': 'Look at the panel where someone says "{q}". Besides the speaker, which other characters are drawn in that panel? Name all of them.',
     'panel_count': 'Look at the panel where someone says "{q}". How many characters are drawn in that panel? Count the speaker and people in the background too.',
     'panel_switch': 'In the panel where someone says "{q}", exactly one other character is drawn besides the speaker. On which later page does that other character speak next?'}
HOPS = {'panel_partner': 2, 'panel_set': 2, 'panel_count': 2, 'panel_switch': 3}


def share(box, panel, width, height):
    """Part of a box's on-page area that lies inside the panel (boxes may stick out over the page border)."""
    x0, y0, x1, y1 = max(box[0], 0), max(box[1], 0), min(box[2], width), min(box[3], height)
    if x1 <= x0 or y1 <= y0: return None
    w, h = min(x1, panel[2]) - max(x0, panel[0]), min(y1, panel[3]) - max(y0, panel[1])
    return max(w, 0) * max(h, 0) / ((x1 - x0) * (y1 - y0))


def candidates(d, cfg):
    nodes = {n['id']: n for n in d.w.g['nodes']}
    panels, chars = defaultdict(list), defaultdict(list)
    for n in nodes.values():
        if n['type'] == 'Panel': panels[n['page_id']].append(n)
        if n['type'] == 'Appearance': chars[n['page_id']].append(n)
    for l in d.lines:
        if l['p'] not in d.dclosed: continue
        page = nodes[l['page_id']]; size = (page['width'], page['height'])
        fits = [q for q in panels[l['page_id']] if (share(nodes[l['text_id']]['box'], q['box'], *size) or 0) >= cfg['inside']]
        if len(fits) != 1: continue
        inside, clear = [], True
        for c in chars[l['page_id']]:
            s = share(c['box'], fits[0]['box'], *size)
            if s is None or cfg['outside'] < s < cfg['inside']: clear = False; break
            if s >= cfg['inside']: inside.append(d.w.is_char[c['id']]['args'][1] if c['id'] in d.w.is_char else None)
        if not clear or None in inside or inside.count(l['speaker']) != 1 or len(set(inside)) != len(inside): continue
        if not (d.drawn[l['p']] & d.known) - set(inside): continue  # otherwise the page alone gives the answer
        yield l, fits[0]['id'], sorted(set(inside) - {l['speaker']})


def chapter(g, v, rich, cfg):
    from .story_check import check
    d = Deep(g, v, rich, cfg); w = d.w
    pools = defaultdict(list)
    for l, panel, others in candidates(d, cfg):
        ev = {'lines': [{k: x for k, x in l.items() if k != 'p'}], 'panel_id': panel, 'others': others}
        tie = key(cfg['seed'], 'panel', l['text_id'])
        if 3 <= len(others) + 1 <= cfg['max_people']: pools['panel_count'].append(((-len(others), tie), l, ev, {'type': 'count', 'value': len(others) + 1}, None, len(others)))
        if not others or set(others) & w.generic: continue
        if all(c in w.names for c in others) and len({w.names[c] for c in others}) == len(others) and not names_in(l['quote'], [f for c in others for f in w.forms(c)]):
            if len(others) == 1:
                c = others[0]
                pools['panel_partner'].append(((c in w.frequent, tie), l, ev, {'type': 'character', 'value': w.names[c], 'identity_id': c, 'accepted_forms': w.forms(c)}, c, c))
            else:
                ids = sorted(others, key=lambda c: (w.names[c], c))
                pools['panel_set'].append(((-len(ids), tie), l, ev, {'type': 'character_set', 'value': [w.names[c] for c in ids], 'identity_ids': ids,
                                           'accepted_forms': [w.forms(c) for c in ids]}, None, tuple(ids)))
        if len(others) == 1:
            nxt = d.first(l['p'], lambda p: d.speaks(others[0], p), d.sclosed)
            if nxt is not None and nxt != d.first(l['p'], lambda p: d.speaks(l['speaker'], p), d.sclosed):
                pools['panel_switch'].append(((-(nxt - l['p']), tie), l, {**ev, 'next_pages': [d.pid(nxt)]}, {'type': 'page', 'value': nxt}, others[0], nxt))
    items, used = [], Counter()
    for fam in ('panel_switch', 'panel_set', 'panel_partner', 'panel_count'):  # scarcest and deepest first; a line is used once
        same, n = Counter(), 0
        for _, l, ev, ans, ident, akey in sorted(pools[fam], key=lambda c: c[0]):
            if n >= cfg['quota'][fam]: break
            if used[l['text_id']] or same[akey] >= cfg['max_same']: continue
            used[l['text_id']] += 1; same[akey] += 1; n += 1
            fmt = {'panel_partner': 'character', 'panel_set': 'character_set', 'panel_count': 'count', 'panel_switch': 'page'}[fam]
            it = make(w, fam, Q[fam].format(q=l['quote']), [], ans, fmt, 'chain', ev, [l['page_id']] + ev.get('next_pages', []), HOPS[fam], ident)
            it.update(version=VERSION, question_form='panel', addition=dict(ADDITION), uses_model_facts=['magi3_panels']); items.append(it)
    kept, rejected = [], []
    for it in items:
        r = check(it, g, v, rich, cfg)
        (kept if r['verified'] else rejected).append(it if r['verified'] else {'item_id': it['item_id'], 'family': it['family'], 'errors': r['errors']})
    return {'chapter_id': g['chapter_id'], 'eligible_lines': len(d.lines), 'items': kept, 'rejected': rejected, 'counts': dict(Counter(i['family'] for i in kept))}


def run(bench_root, out, chapters=None, overrides=None):
    from pathlib import Path
    from .story_families import DEFAULTS, run as story_run
    from .story_names import settings
    names = Path(__file__).resolve().parents[3] / 'configs/benchmark1000/display_names_v2.json'
    cfg = settings({**DEFAULTS, **PANEL_DEFAULTS, 'coverage_relax': relax_config(bench_root), 'display_names': str(names), **(overrides or {})})
    return story_run(bench_root, out, chapters, cfg, chapter_fn=chapter, version=VERSION)
