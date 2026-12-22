"""Independent checker for appearance_fix.1: name -> identity, drawn pages and coverage from raw facts; reads the question text."""
import re
from .story_deep_check import _closed_sets


def check(item, g, v, rich, cfg):
    m = re.fullmatch(r'After (.+) appears on page (\d+), on which later page is this character next drawn\?', item.get('question', ''))
    if not m or item.get('chapter_id') != g['chapter_id'] or item.get('options') or not item.get('replaces'): return {'verified': False, 'errors': ['wording']}
    who = [x['identity_id'] for x in v['visibility'] if x.get('display_name') == m[1] and not x.get('generic')]
    if len(who) != 1 or item['evidence'].get('identity_id') != who[0]: return {'verified': False, 'errors': ['name']}
    ids, start, errors = g['page_ids'], int(m[2]), []
    drawn = {ids.index(f['args'][1]) + 1 for f in g['facts'] if f['rel'] == 'present' and f['args'][0] == who[0] and f['origin'] in ('H', 'V') and f['answer_eligible']}
    later = sorted(p for p in drawn if p > start); closed = _closed_sets(g, cfg.get('coverage_relax'))
    if start not in drawn: errors.append('not_drawn_on_start_page')
    if not later or item['answer'] != {'type': 'page', 'value': later[0]}: return {'verified': False, 'errors': errors + ['answer']}
    if later[0] == start + 1: errors.append('still_next_page')
    if any(not closed(ids[p - 1], ('char_boxes', 'names')) for p in range(start + 1, later[0])): errors.append('coverage_open')
    if item['complexity']['necessary_pages'] != ids[start - 1:later[0]]: errors.append('necessary_pages')
    return {'verified': not errors, 'errors': errors}
