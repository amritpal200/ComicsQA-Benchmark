"""Independent checker for story_panel.1. Does not import the generator: geometry, panel membership, who is in the panel, the
next speaking page, the need for the panel, wording and answer are recomputed from raw boxes and facts."""
from .story_deep_check import _closed_sets, _index, _norm_words, _readable

Q = {'panel_partner': 'Look at the panel where someone says "{q}". Besides the speaker, which other character is drawn in that panel?',
     'panel_set': 'Look at the panel where someone says "{q}". Besides the speaker, which other characters are drawn in that panel? Name all of them.',
     'panel_count': 'Look at the panel where someone says "{q}". How many characters are drawn in that panel? Count the speaker and people in the background too.',
     'panel_switch': 'In the panel where someone says "{q}", exactly one other character is drawn besides the speaker. On which later page does that other character speak next?'}


def _part(box, panel, page):
    left, right = sorted((min(max(box[0], 0), page['width']), min(max(box[2], 0), page['width'])))
    top, bottom = sorted((min(max(box[1], 0), page['height']), min(max(box[3], 0), page['height'])))
    area = (right - left) * (bottom - top)
    if area <= 0: return None
    return max(0, min(right, panel[2]) - max(left, panel[0])) * max(0, min(bottom, panel[3]) - max(top, panel[1])) / area


def check_panel(item, g, v, facts, lines, cfg):
    fam, ev, ans, errors = item['family'], item['evidence'], item['answer'], []
    if len(lines) != 1 or item.get('options'): return ['shape']
    line = lines[0]; pid = line['page_id']; s = line.get('speaker')
    if item['question'] != Q[fam].format(q=line['quote']): errors.append('question')
    if item.get('uses_model_facts') != ['magi3_panels']: errors.append('model_fact_flag')
    closed = _closed_sets(g, cfg.get('coverage_relax')); pos, spk, unknown, drawn = _index(g, facts)
    node = {n['id']: n for n in g['nodes']}; page = node[pid]
    if not closed(pid, ('char_boxes', 'names')): errors.append('coverage_open')
    hits = [n['id'] for n in g['nodes'] if n['type'] == 'Panel' and n['page_id'] == pid and (_part(node[line['text_id']]['box'], n['box'], page) or 0) >= 0.9]
    if hits != [ev.get('panel_id')]: return errors + ['panel']
    who = {f['args'][0]: f['args'][1] for f in facts.values() if f['rel'] == 'is_char'}
    inside = []
    for n in g['nodes']:
        if n['type'] != 'Appearance' or n['page_id'] != pid: continue
        r = _part(n['box'], node[hits[0]]['box'], page)
        if r is None or 0.1 < r < 0.9: return errors + ['unclear_box']
        if r >= 0.9: inside.append(who.get(n['id']))
    generic = {n['id'] for n in g['nodes'] if n['type'] == 'Character' and n.get('generic')}
    if s is None or s in generic or None in inside or inside.count(s) != 1 or len(set(inside)) != len(inside): return errors + ['people']
    others = sorted(set(inside) - {s})
    if ev.get('others') != others: errors.append('others')
    if not drawn[pos[pid]] - generic - set(inside): errors.append('panel_not_needed')
    if fam == 'panel_count':
        if not 3 <= len(inside) <= 6 or ans != {'type': 'count', 'value': len(inside)}: errors.append('answer')
        return errors
    if not others or set(others) & generic: return errors + ['unnamed_in_panel']
    if fam == 'panel_switch':
        n = len(g['page_ids']); start = pos[pid]
        def nxt(c):
            for p in range(start + 1, n + 1):
                if p in unknown or not closed(g['page_ids'][p - 1], ('text_boxes', 'speaker_links')): return None
                if c in spk[p]: return p
        want = nxt(others[0]) if len(others) == 1 else None
        if want is None or want == nxt(s): errors.append('no_answer_page')
        elif ans != {'type': 'page', 'value': want} or ev.get('next_pages') != [g['page_ids'][want - 1]]: errors.append('answer')
        return errors
    vis = {x['identity_id']: x for x in v['visibility']}; names = {c: _readable(vis.get(c, {'generic': True})) for c in others}
    if None in names.values() or len(set(names.values())) != len(others): return errors + ['names']
    forms = {c: sorted(vis[c]['verified_forms']) for c in others}
    if any(_norm_words(f) in _norm_words(line['quote']) for fs in forms.values() for f in fs): errors.append('name_in_quote')
    if fam == 'panel_partner':
        if len(others) != 1 or ans != {'type': 'character', 'value': names[others[0]], 'identity_id': others[0], 'accepted_forms': forms[others[0]]}: errors.append('answer')
    elif len(others) < 2 or ans.get('type') != 'character_set' or sorted(ans.get('identity_ids', [])) != others or \
            ans['value'] != [names[c] for c in ans['identity_ids']] or ans.get('accepted_forms') != [forms[c] for c in ans['identity_ids']]: errors.append('answer')
    return errors
