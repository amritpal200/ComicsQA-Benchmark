"""Independent solver/checker for natural_rewrite.1. Reads only the NEW sentence; never the old question, its program or its
proof. Finds each quoted text on its page (one text region whose reading is exactly the quote), its single human speaker, and
recomputes the answer from human speaker links and character boxes. Every page that matters for a "first/next/last/all" claim
must have closed coverage (border-box rule as in story_deep_check)."""
import re
from collections import defaultdict
from comics_qa.evidence.graph.rich.model import normalize
from .story_deep_check import _closed_sets, _index

ORD = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4}
H1 = r'On page (?P<p>\d+), someone says "(?P<q>.*)"\. '
H2 = r'On page (?P<p>\d+), someone says "(?P<q>.*)" \(the first speaker\)\. On page (?P<s>\d+), someone says "(?P<r>.*)" \(the second speaker\)\. '
R = r'page (?P<a>\d+) to page (?P<b>\d+), both included'
FORMS = {'last_drawn_page': H1 + 'On which page from ' + R + r', is this speaker drawn for the last time\?',
         'texts_on_first_page': H1 + 'Find the first page from ' + R + r', where this speaker speaks\. How many separate pieces of text does this speaker say on that page\?',
         'nth_speaking_page': H1 + 'Look at the pages from ' + R + r', where this speaker speaks\. Which page is the (?P<k>\w+) one\?',
         'switch_next_page': H1 + 'Find the first page from ' + R + r', where this speaker speaks\. Exactly one other character is drawn on that page\. On which later page does that other character speak next\?',
         'next_speaking_page': H1 + r'On which later page does this speaker speak next\?',
         'who_speaks_first': H2 + 'Look at the pages from ' + R + r'\. Does the first speaker speak on an earlier page than the second speaker\?',
         'pages_between_first': H2 + 'From ' + R + r', find the first page where the first speaker speaks and the first page where the second speaker speaks\. How many pages lie strictly between those two pages\?',
         'pages_both_drawn': H2 + 'On which pages from ' + R + r', are both of these speakers drawn\? Give all of these page numbers\.',
         'two_nth_pages': H2 + 'Look only at the pages from ' + R + r'\. Find the (?P<k>\w+) page where the first speaker speaks and the (?P<j>\w+) page where the second speaker speaks\. Give these two page numbers in increasing order\.'}
SPEAK, DRAW = ('text_boxes', 'speaker_links'), ('char_boxes', 'names')


class _Fail(Exception): pass


def solve(item, g, rich, cfg):
    """{'value', 'pages' (page ids the answer rests on), 'errors'}"""
    try: return {**_solve(item, g, rich, cfg), 'errors': []}
    except _Fail as e: return {'value': None, 'pages': [], 'errors': [str(e)]}


def _solve(item, g, rich, cfg):
    fam = item.get('family'); m = re.fullmatch(FORMS.get(fam, '$^'), item.get('question', ''), re.S)
    if not m: raise _Fail('wording')
    d = m.groupdict(); ids = g['page_ids']; n = len(ids)
    facts = {f['fact_id']: f for f in g['facts'] if f['origin'] in ('H', 'V') and f['answer_eligible']}
    pos, spk, unknown, drawn = _index(g, facts); closed = _closed_sets(g, cfg.get('coverage_relax'))
    generic = {x['id'] for x in g['nodes'] if x['type'] == 'Character' and x.get('generic')}
    who = {f['args'][0]: f['args'][1] for f in facts.values() if f['rel'] == 'is_char'}; where = {f['args'][0]: f['args'][1] for f in facts.values() if f['rel'] == 'on_page'}
    links = defaultdict(list)
    for f in facts.values():
        if f['rel'] == 'spoken_by': links[f['args'][0]].append(f['args'][1])

    def speaker(quote, page):
        if not 1 <= page <= n: raise _Fail('page')
        hits = {t['text_id'] for t in rich['transcripts'] if where.get(t.get('text_id')) == ids[page - 1] and t.get('consensus')
                and normalize(t['consensus']) == normalize(quote)}
        if len(hits) != 1: raise _Fail('quote_not_unique_on_page' if hits else 'quote_not_found')
        people = {who.get(c) for c in links[hits.pop()]}
        if len(people) != 1 or None in people or people & generic: raise _Fail('quote_speaker')
        return people.pop()

    def speaking(c, start, stop, k):
        """First k pages in [start, stop] where c speaks. A page where c has a human speaker link is a hit as it stands; a page
        where c has none may be skipped only if its speaker annotation is complete."""
        out = []
        for p in range(start, stop + 1):
            if c in spk[p]: out.append(p)
            elif p in unknown or not closed(ids[p - 1], SPEAK): raise _Fail('coverage_open')
            if len(out) == k: return out
        raise _Fail('no_such_page')

    p = int(d['p']); x = speaker(d['q'], p); a, b = (int(d['a']), int(d['b'])) if d.get('a') else (p + 1, n)
    if not 1 <= a <= b <= n: raise _Fail('range')
    pages = {p}
    if d.get('r') is not None:
        s = int(d['s']); y = speaker(d['r'], s); pages.add(s)
        if x == y: raise _Fail('same_speaker')
    if fam in ('last_drawn_page', 'pages_both_drawn'):
        hits = [i for i in range(a, b + 1) if x in drawn[i] and (fam == 'last_drawn_page' or y in drawn[i])]
        if not hits: raise _Fail('no_such_page')
        for i in range(a, b + 1):  # pages that must NOT qualify: all misses, or only those after the last hit
            if i not in hits and (fam == 'pages_both_drawn' or i > hits[-1]) and not closed(ids[i - 1], DRAW): raise _Fail('coverage_open')
        value = hits[-1] if fam == 'last_drawn_page' else hits
        pages |= {value} if fam == 'last_drawn_page' else set(hits)
    elif fam == 'texts_on_first_page':
        f = speaking(x, a, b, 1)[0]; pages.add(f)
        if f in unknown or not closed(ids[f - 1], SPEAK): raise _Fail('coverage_open')
        value = sum(where.get(t) == ids[f - 1] and x in {who.get(c) for c in cs} for t, cs in links.items())
    elif fam in ('nth_speaking_page', 'next_speaking_page'):
        hits = speaking(x, a, b, ORD[d['k']] if d.get('k') else 1); value = hits[-1]; pages |= set(hits)
    elif fam == 'switch_next_page':
        f = speaking(x, a, b, 1)[0]
        if not closed(ids[f - 1], DRAW): raise _Fail('coverage_open')
        others = drawn[f] - {x}
        if len(others) != 1 or others & generic: raise _Fail('other_not_unique')
        value = speaking(others.pop(), f + 1, n, 1)[0]; pages |= {f, value}
    else:
        k, j = ORD[d.get('k') or 'first'], ORD[d.get('j') or 'first']
        u, w = speaking(x, a, b, k), speaking(y, a, b, j); pages |= set(u) | set(w); u, w = u[-1], w[-1]
        if u == w: raise _Fail('same_page')
        value = u < w if fam == 'who_speaks_first' else abs(u - w) - 1 if fam == 'pages_between_first' else sorted((u, w))
    return {'value': value, 'pages': [ids[i - 1] for i in sorted(pages)]}


def check(item, g, v, rich, cfg):
    r = solve(item, g, rich, cfg); errors = list(r['errors'])
    if item.get('chapter_id') != g['chapter_id']: errors.append('chapter')
    if not errors and (item['answer'].get('value') != r['value'] or type(item['answer'].get('value')) is not type(r['value'])): errors.append('answer')
    if not errors and item['complexity'].get('necessary_pages') != r['pages']: errors.append('necessary_pages')
    if item.get('options') or not item.get('replaces'): errors.append('shape')
    return {'verified': not errors, 'errors': errors}
