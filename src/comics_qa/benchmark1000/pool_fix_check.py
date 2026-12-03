"""Independent checker for pool_fix.1 items. Does not import or call pool_fix.

Recounts from raw graph nodes/facts: page of every page number in the wording, human text class 1 boxes, character
boxes, closed coverage, the comparison gap and direction; for character questions with options: the conditions, the
unique named character fitting them, unnamed people on a condition page, and that every wrong option fails a condition
on a closed page (or is an other-series character allowed in this chapter, story_check._outside).
"""
import re
from collections import defaultdict
from .story_check import _outside, _visible

LETTERS = 'ABCD'
CLOSED = ('closed_assumed', 'closed_audited', 'closed_verified')
RULE = ('This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or '
        'text that is part of the drawing, such as signs, book covers or labels.')
WORDING = {
    'count_apps': re.compile(r'^How many times are characters drawn on page (\d+)\? Count every character drawn, including people '
                             r'in the background and in crowds\. If the same character appears in several panels, count each drawing separately\.$'),
    'count_texts': re.compile(r'^How many pieces of dialogue or narration text are on page (\d+)\? ' + re.escape(RULE) + '$'),
    'compare_text_count': re.compile(r'^Compared with page (\d+), does page (\d+) contain more pieces of dialogue or narration text, '
                                     r'fewer, or the same number\? ' + re.escape(RULE) + '$'),
}
CHOICE = re.compile(r'^Which named character ((?:is (?:drawn|a speaker) on page \d+)(?: and is (?:drawn|a speaker) on page \d+)*)\? Choose one: (.*)\.$')


def check(item, g, v, rich, cfg):
    errors = []
    fam = (item.get('legacy') or {}).get('family') or item.get('primary_group')
    pages = g['page_ids']; cov = {(c['page_id'], c['family']): c['status'] for c in g['coverage']}
    closed = lambda p, fs: all(cov.get((p, f)) in CLOSED for f in fs)
    page = lambda n: pages[int(n) - 1] if 1 <= int(n) <= len(pages) else None
    if item.get('chapter_id') != g['chapter_id']: errors.append('chapter')
    if not item.get('replaces') or (item.get('fix') or {}).get('version') != 'pool_fix.1': errors.append('fix_record')
    nodes = [n for n in g['nodes'] if n['type'] in ('Appearance', 'Text')]
    ans = item.get('answer') or {}
    if fam in ('count_apps', 'count_texts'):
        m = WORDING[fam].match(item.get('question', ''))
        if not m or page(m.group(1)) is None: return {'verified': False, 'errors': errors + ['wording']}
        p = page(m.group(1))
        if fam == 'count_apps':
            truth = sum(n['type'] == 'Appearance' and n['page_id'] == p for n in nodes)
            if not closed(p, ('char_boxes',)): errors.append('coverage_open')
        else:
            truth = sum(n['type'] == 'Text' and n['page_id'] == p and n.get('raw_text_class') == 1 for n in nodes)
            if not closed(p, ('text_boxes',)): errors.append('coverage_open')
        if ans.get('value') != truth or ans.get('type') not in ('int', 'count'): errors.append('count')
        need = [p]
    elif fam == 'compare_text_count':
        m = WORDING[fam].match(item.get('question', ''))
        if not m or None in (page(m.group(1)), page(m.group(2))): return {'verified': False, 'errors': errors + ['wording']}
        b, a = page(m.group(1)), page(m.group(2))
        cnt = lambda p: sum(n['type'] == 'Text' and n['page_id'] == p and n.get('raw_text_class') == 1 for n in nodes)
        if a == b: errors.append('same_page')
        if not (closed(a, ('text_boxes',)) and closed(b, ('text_boxes',))): errors.append('coverage_open')
        if abs(cnt(a) - cnt(b)) < cfg['min_gap']: errors.append('gap_too_small')
        if ans.get('type') != 'cmp' or ans.get('value') != ('more' if cnt(a) > cnt(b) else 'fewer'): errors.append('comparison')
        need = [a, b]
    elif fam == 'character_constraints':
        m = CHOICE.match(item.get('question', ''))
        if not m: return {'verified': False, 'errors': errors + ['wording']}
        conds = [(k, page(n)) for k, n in re.findall(r'is (drawn|a speaker) on page (\d+)', m.group(1))]
        if any(p is None for _, p in conds): return {'verified': False, 'errors': errors + ['page']}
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
        named = {n['id'] for n in g['nodes'] if n['type'] == 'Character'} - generic
        ok = lambda c, k, p: c in (drawn[p] if k == 'drawn' else spoke[p])
        need_cov = lambda k: ('char_boxes', 'names') if k == 'drawn' else ('text_boxes', 'speaker_links')
        target = ans.get('identity_id')
        if {c for c in named if all(ok(c, k, p) for k, p in conds)} != {target}: errors.append('answer_not_unique')
        if not any(drawn[p] & generic for _, p in conds): errors.append('no_unnamed_people')
        options = item.get('options') or []
        ids = [o.get('identity_id') for o in options]
        vis = {x['identity_id']: x for x in v['visibility']}
        outside = _outside(cfg, g, v, rich)
        if [o.get('letter') for o in options] != list(LETTERS) or len(set(ids)) != 4 or len({o.get('text') for o in options}) != 4: errors.append('options')
        if ids.count(target) != 1 or ans.get('type') != 'choice' or ans.get('value') != LETTERS[ids.index(target)]: errors.append('gold')
        for o in options:
            c = o.get('identity_id')
            if c in outside and c not in vis:
                if c == target or o.get('text') != outside[c] or not o.get('other_series'): errors.append('outside_option')
                continue
            if o.get('other_series') or not _visible(vis.get(c), o.get('text')) or o.get('text') != vis[c].get('display_name', o.get('text')):
                errors.append('name_not_readable:' + str(o.get('text')))
            if c != target and not any(closed(p, need_cov(k)) and not ok(c, k, p) for k, p in conds): errors.append('wrong_option_fits')
        expected = 'Which named character ' + m.group(1) + '? Choose one: ' + '; '.join(o['letter'] + ') ' + o['text'] for o in options) + '.'
        if item.get('question') != expected: errors.append('option_list')
        need = [p for _, p in conds]
    else:
        return {'verified': False, 'errors': errors + ['family']}
    if sorted(set((item.get('complexity') or {}).get('necessary_pages') or [])) != sorted(set(need)): errors.append('necessary_pages')
    return {'verified': not errors, 'errors': errors}
