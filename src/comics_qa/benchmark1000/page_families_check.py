"""Independent checker for page_families.1 items. Does not import or call page_families.

Recomputes from raw nodes/facts: the page of each page number in the wording, closed coverage, human text class 1 and
character box counts, the difference and its sign; for constraint_set the characters meeting each condition, unnamed
people, the exact answer set with usable names, and that neither condition alone gives the answer.
"""
import re
from collections import defaultdict

CLOSED = ('closed_assumed', 'closed_audited', 'closed_verified')
TEXT_RULE = ('This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or '
             'text that is part of the drawing, such as signs, book covers or labels.')
APPS_RULE = ('Count every character drawn, including people in the background and in crowds. If the same character '
             'appears in several panels, count each drawing separately.')
WORDING = {
    'text_difference': re.compile(r'^How many more pieces of dialogue or narration text are on page (\d+) than on page (\d+)\? ' + re.escape(TEXT_RULE) + '$'),
    'apps_difference': re.compile(r'^How many more times are characters drawn on page (\d+) than on page (\d+)\? ' + re.escape(APPS_RULE) + '$'),
    'constraint_set': re.compile(r'^Which named characters are (drawn|speakers) on page (\d+) and are (drawn|speakers) on page (\d+)\? Name all of them\.$'),
}


def check(item, g, v, rich, cfg):
    if item.get('version') == 'natural_rewrite.1':
        from .natural_rewrite_check import check as check_rewrite  # P3 rewrites of the older rule-like questions
        return check_rewrite(item, g, v, rich, cfg)
    if item.get('version') == 'appearance_fix.1':
        from .appearance_fix_check import check as check_appearance  # corrected next_appearance questions
        return check_appearance(item, g, v, rich, cfg)
    if item.get('version') == 'page_wide.1':
        from .page_wide_check import check as check_wide  # multi-page families; page_families.1 unchanged
        return check_wide(item, g, v, rich, cfg)
    errors = []
    pages = g['page_ids']; cov = {(c['page_id'], c['family']): c['status'] for c in g['coverage']}
    closed = lambda p, fs: all(cov.get((p, f)) in CLOSED for f in fs)
    fam = item.get('family'); m = WORDING.get(fam, re.compile('$^')).match(item.get('question', ''))
    if item.get('chapter_id') != g['chapter_id']: errors.append('chapter')
    if not m: return {'verified': False, 'errors': errors + ['wording']}
    if (item.get('addition') or {}).get('batch') != '2026-12': errors.append('addition')
    ans = item.get('answer') or {}
    if fam in ('text_difference', 'apps_difference'):
        na, nb = int(m.group(1)), int(m.group(2))
        if not (1 <= na <= len(pages) and 1 <= nb <= len(pages)) or na == nb: return {'verified': False, 'errors': errors + ['page']}
        a, b = pages[na - 1], pages[nb - 1]
        if fam == 'text_difference':
            cnt = lambda p: sum(n['type'] == 'Text' and n['page_id'] == p and n.get('raw_text_class') == 1 for n in g['nodes'])
            need = ('text_boxes',)
        else:
            cnt = lambda p: sum(n['type'] == 'Appearance' and n['page_id'] == p for n in g['nodes'])
            need = ('char_boxes',)
        if not (closed(a, need) and closed(b, need)): errors.append('coverage_open')
        if cnt(a) <= cnt(b) or ans.get('value') != cnt(a) - cnt(b) or ans.get('type') not in ('int', 'count'): errors.append('difference')
        if max(cnt(a), cnt(b)) > cfg['max_count']: errors.append('too_many_to_count')
        used = [a, b]
    else:
        conds = [('drawn' if m.group(1) == 'drawn' else 'speaker', int(m.group(2))), ('drawn' if m.group(3) == 'drawn' else 'speaker', int(m.group(4)))]
        if any(not 1 <= n <= len(pages) for _, n in conds): return {'verified': False, 'errors': errors + ['page']}
        if conds[1][1] - conds[0][1] < cfg['min_gap_pages']: errors.append('pages_too_close')
        facts = [f for f in g['facts'] if f['origin'] in ('H', 'V') and f['answer_eligible']]
        drawn, spoke = defaultdict(set), defaultdict(set)
        char_of = {f['args'][0]: f['args'][1] for f in facts if f['rel'] == 'is_char'}
        page_of = {f['args'][0]: f['args'][1] for f in facts if f['rel'] == 'on_page'}
        is_line = {f['args'][0] for f in facts if f['rel'] == 'is_line'}
        for f in facts:
            if f['rel'] == 'present': drawn[f['args'][1]].add(f['args'][0])
            if f['rel'] == 'spoken_by' and f['args'][0] in is_line and f['args'][0] in page_of and f['args'][1] in char_of:
                spoke[page_of[f['args'][0]]].add(char_of[f['args'][1]])
        generic = {n['id'] for n in g['nodes'] if n['type'] == 'Character' and n.get('generic')}
        sets = []
        for k, n in conds:
            p = pages[n - 1]
            if not closed(p, ('char_boxes', 'names') + (('text_boxes', 'speaker_links') if k == 'speaker' else ())): errors.append('coverage_open')
            sets.append(drawn[p] if k == 'drawn' else spoke[p])
        A, B = sets
        if A & generic and B & generic: errors.append('unnamed_on_both')
        truth = (A & B) - generic
        if not (A - truth - generic) or not (B - truth - generic): errors.append('condition_not_necessary')
        vis = {x['identity_id']: x for x in v['visibility']}
        name = lambda c: (vis.get(c) or {}).get('display_name')
        if len(truth) < 2: errors.append('fewer_than_two')
        if any(not name(c) for c in truth): errors.append('name_not_usable')
        elif ans.get('type') != 'character_set' or sorted(ans.get('identity_ids') or []) != sorted(truth) or \
                ans.get('value') != [name(c) for c in ans['identity_ids']] or len(set(ans['value'])) != len(truth):
            errors.append('answer_set')
        elif len(ans.get('accepted_forms') or []) != len(truth) or any(name(c) not in fs or any(f not in vis[c].get('verified_forms', []) for f in fs)
                 for c, fs in zip(ans['identity_ids'], ans.get('accepted_forms') or [[]] * len(truth))):
            errors.append('accepted_forms')
        used = [pages[n - 1] for _, n in conds]
    if sorted((item.get('complexity') or {}).get('necessary_pages') or []) != sorted(used): errors.append('necessary_pages')
    if item.get('options'): errors.append('options')
    return {'verified': not errors, 'errors': errors}
