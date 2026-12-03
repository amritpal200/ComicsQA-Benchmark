"""Independent checker for story_sets.1 (partner_set, shared_set). Does not import or call the generator.

Rebuilds from raw facts: who is drawn on each line's page, unnamed (generic) people, closed coverage, usable names
(display name of the overlay), the exact answer set, page necessity, the wording and names inside quotes.
"""
import re
from collections import defaultdict

CLOSED = ('closed_assumed', 'closed_audited', 'closed_verified')


def _w(s):
    return ' ' + ' '.join(re.sub(r'[^\w]+', ' ', s.casefold()).split()) + ' '


def check_sets(item, g, v, facts, lines):
    errors = []
    generic = {n['id'] for n in g['nodes'] if n['type'] == 'Character' and n.get('generic')}
    cov = {(c['page_id'], c['family']): c['status'] for c in g['coverage']}
    closed = lambda p: all(cov.get((p, f)) in CLOSED for f in ('char_boxes', 'names'))
    drawn = defaultdict(set)
    for f in facts.values():
        if f['rel'] == 'present': drawn[f['args'][1]].add(f['args'][0])
    vis = {x['identity_id']: x for x in v['visibility']}
    name = lambda c: (vis.get(c) or {}).get('display_name') if not (vis.get(c) or {}).get('generic') else None
    position = {p: i for i, p in enumerate(g['page_ids'])}
    fam = item['family']
    if fam == 'partner_set':
        if len(lines) != 1: return ['lines']
        l = lines[0]; p = l['page_id']; s = l.get('speaker')
        if not closed(p): errors.append('coverage_open')
        if drawn[p] & generic: errors.append('unnamed_on_page')
        if s not in drawn[p]: errors.append('speaker_not_drawn')
        truth = drawn[p] - {s}
        expected = 'Someone says "' + l['quote'] + '". Which other named characters are drawn on the same page as this line? Name all of them.'
    elif fam == 'shared_set':
        if len(lines) != 2: return ['lines']
        a, b = lines[0]['page_id'], lines[1]['page_id']
        if a not in position or b not in position or position[b] - position[a] < 3: errors.append('pages_too_close')
        if not (closed(a) and closed(b)): errors.append('coverage_open')
        if drawn[a] & generic and drawn[b] & generic: errors.append('unnamed_on_both_pages')
        truth = (drawn[a] & drawn[b]) - generic
        if not (drawn[a] - truth - generic) or not (drawn[b] - truth - generic): errors.append('page_not_necessary')
        expected = ('Which named characters are drawn both on the page where someone says "' + lines[0]['quote'] +
                    '" and on the page where someone says "' + lines[1]['quote'] + '"? Name all of them.')
    else:
        return ['family']
    ans = item.get('answer') or {}
    if len(truth) < 2: errors.append('fewer_than_two')
    if any(not name(c) for c in truth): errors.append('name_not_usable')
    elif sorted(ans.get('identity_ids') or []) != sorted(truth) or ans.get('type') != 'character_set' or \
            ans.get('value') != [name(c) for c in ans['identity_ids']] or len(set(ans['value'])) != len(ans['value']):
        errors.append('answer_set')
    else:
        forms = ans.get('accepted_forms') or []
        if len(forms) != len(truth) or any(name(c) not in fs or any(f not in vis[c].get('verified_forms', []) for f in fs)
                                           for c, fs in zip(ans['identity_ids'], forms)):
            errors.append('accepted_forms')
        if any(_w(f) in _w(l['quote']) for l in lines for fs in forms for f in fs): errors.append('name_in_quote')
    if item.get('question') != expected: errors.append('wording')
    if item.get('options'): errors.append('options')
    return errors
