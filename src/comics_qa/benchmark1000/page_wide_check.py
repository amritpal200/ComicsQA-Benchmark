"""Independent checker for page_wide.1. Does not import the generator. Recomputes counts, page sets, uniqueness, necessity
and coverage from raw nodes and facts, reading the page numbers and the name from the question text itself."""
import re
from collections import defaultdict
from .page_families_check import APPS_RULE, TEXT_RULE
from .story_deep_check import _closed_sets

CH, TX = ('char_boxes', 'names'), ('text_boxes', 'speaker_links')
RANGE = r'page (\d+) to page (\d+), both included, '
WORDING = {
    'text_total': r'How many pieces of dialogue or narration text are there in total on pages (\d+) to (\d+), both included\? ' + re.escape(TEXT_RULE),
    'apps_total': r'How many times are characters drawn in total on pages (\d+) to (\d+), both included\? ' + re.escape(APPS_RULE),
    'most_texts_page': 'Which page from ' + RANGE + r'has the most pieces of dialogue or narration text\? ' + re.escape(TEXT_RULE),
    'most_apps_page': 'On which page from ' + RANGE + r'are characters drawn the most times\? ' + re.escape(APPS_RULE),
    'character_pages': 'On which pages from ' + RANGE + r'(?:is (?P<d>.+) drawn|does (?P<s>.+) speak)\? Give all of these page numbers\.',
    'all_pages_set': r'Which named characters are drawn on all of pages (\d+), (\d+)(?:, (\d+))? and (\d+)\? Name all of them\.'}


def check(item, g, v, rich, cfg):
    fam, ans, errors = item.get('family'), item.get('answer') or {}, []
    m = re.fullmatch(WORDING.get(fam, '$^'), item.get('question', ''))
    if not m or item.get('chapter_id') != g['chapter_id']: return {'verified': False, 'errors': ['wording']}
    ids = g['page_ids']; closed = _closed_sets(g, cfg.get('coverage_relax'))
    nums = [int(x) for x in m.groups()[:4 if fam == 'all_pages_set' else 2] if x]
    if nums != sorted(set(nums)) or nums[0] < 1 or nums[-1] > len(ids): return {'verified': False, 'errors': ['page']}
    span = nums if fam == 'all_pages_set' else list(range(nums[0], nums[1] + 1))
    pages = [ids[p - 1] for p in span]
    if len(pages) != {'text_total': 5, 'apps_total': 5, 'all_pages_set': len(nums)}.get(fam, 10): errors.append('range_size')
    boxes = lambda t, p: sum(n['type'] == t and n['page_id'] == p and (t != 'Text' or n.get('raw_text_class') == 1) for n in g['nodes'])
    if fam in ('text_total', 'apps_total', 'most_texts_page', 'most_apps_page'):
        text = 'text' in fam; need = ('text_boxes',) if text else ('char_boxes',)
        c = [boxes('Text' if text else 'Appearance', p) for p in pages]
        if max(c) > cfg['max_count']: errors.append('too_many_to_count')
        if fam.endswith('total'):
            if ans != {'type': 'int', 'value': sum(c)}: errors.append('answer')
        else:
            best = [i for i, x in enumerate(c) if x == max(c)]
            if len(best) != 1 or max(c) - sorted(c)[-2] < 2: errors.append('not_unique')
            elif ans != {'type': 'page', 'value': span[best[0]]}: errors.append('answer')
    else:
        facts = [f for f in g['facts'] if f['origin'] in ('H', 'V') and f['answer_eligible']]
        drawn, spoke = defaultdict(set), defaultdict(set)
        who = {f['args'][0]: f['args'][1] for f in facts if f['rel'] == 'is_char'}; where = {f['args'][0]: f['args'][1] for f in facts if f['rel'] == 'on_page'}
        dialogue = {f['args'][0] for f in facts if f['rel'] == 'is_line'}
        for f in facts:
            if f['rel'] == 'present': drawn[f['args'][1]].add(f['args'][0])
            if f['rel'] == 'spoken_by' and f['args'][0] in dialogue & set(where) and f['args'][1] in who: spoke[where[f['args'][0]]].add(who[f['args'][1]])
        generic = {n['id'] for n in g['nodes'] if n['type'] == 'Character' and n.get('generic')}
        vis = {x['identity_id']: x for x in v['visibility']}; name = lambda c: (vis.get(c) or {}).get('display_name')
        if fam == 'character_pages':
            kind = 'drawn' if m['d'] else 'speaks'; need = CH if kind == 'drawn' else CH + TX
            x = item['evidence'].get('identity_id'); shown = m['d'] or m['s']
            if x in generic or name(x) != shown or sum(name(c) == shown for c in vis) != 1: errors.append('name')
            truth = [p for p, pid in zip(span, pages) if x in (drawn if kind == 'drawn' else spoke)[pid]]
            if not 2 <= len(truth) <= 8 or ans != {'type': 'set', 'value': truth}: errors.append('answer')
        else:
            need = CH; sets = [drawn[p] - generic for p in pages]; truth = set.intersection(*sets)
            if any(b - a < cfg['min_gap_pages'] for a, b in zip(nums, nums[1:])): errors.append('pages_too_close')
            if any(set.intersection(*(s for j, s in enumerate(sets) if j != i)) == truth for i in range(len(sets))): errors.append('page_not_necessary')
            if len(truth) < 2 or any(not name(c) for c in truth): errors.append('names')
            elif ans.get('type') != 'character_set' or sorted(ans.get('identity_ids', [])) != sorted(truth) or ans['value'] != [name(c) for c in ans['identity_ids']] or \
                    len(set(ans['value'])) != len(truth) or ans.get('accepted_forms') != [sorted(vis[c]['verified_forms']) for c in ans['identity_ids']]: errors.append('answer')
    if not all(closed(p, need) for p in pages): errors.append('coverage_open')
    if item['complexity'].get('necessary_pages') != pages: errors.append('necessary_pages')
    if item.get('options') or (item.get('addition') or {}) != {'batch': '2026-12-p2', 'kind': 'wide'}: errors.append('shape')
    return {'verified': not errors, 'errors': errors}
