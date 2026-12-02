"""Independent checker for story_relational.1 (X2). Does not import the generator.

story_check.check has already validated every evidence line (verified transcript, page fact, dialogue, distinctiveness,
single speaker link). Here every relation is rebuilt from raw H/V facts and coverage certificates:
clue sets over all named (non-generic) characters of the chapter, uniqueness, necessity of every clue, next speaking pages
with closed coverage in between, "only one other character drawn", same-speaker identity, statement truth values,
exact wording, answers, and the long_relational tag (>= 3 pages, span >= 5).
"""
from collections import defaultdict
from .story_expand_check import _mentions, _name

LETTERS = 'ABCD'
CLOSED = ('closed_assumed', 'closed_audited', 'closed_verified')
CHAR, TEXT = ('char_boxes', 'names'), ('text_boxes', 'speaker_links')
MIN_SPAN = 5
CLUE = {'drawn': 'They are drawn on the page where someone says "{q}".',
        'speaks': 'They speak on the page where someone else says "{q}".',
        'silent': 'They are drawn on the page where someone says "{q}", but they say nothing on that page.',
        'not_drawn': 'They are not drawn on the page where someone says "{q}".'}
STATEMENT = {'drawn': 'The character who says "{a}" is drawn on the page where someone says "{b}".',
             'speaks': 'The character who says "{a}" also speaks on the page where someone says "{b}".'}


class _Graph:
    def __init__(self, g, facts):
        self.pages = list(g['page_ids']); self.pos = {p: i for i, p in enumerate(self.pages)}
        self.generic = {n['id'] for n in g['nodes'] if n['type'] == 'Character' and n.get('generic')}
        self.cert = {(c['page_id'], c['family']): c['status'] for c in g['coverage']}
        page_of = {f['args'][0]: f['args'][1] for f in facts.values() if f['rel'] == 'on_page'}
        ident = {f['args'][0]: f['args'][1] for f in facts.values() if f['rel'] == 'is_char'}
        self.drawn = defaultdict(set)      # page -> every drawn identity (generic included)
        self.present = defaultdict(set)    # identity -> pages
        for f in facts.values():
            if f['rel'] == 'present': self.drawn[f['args'][1]].add(f['args'][0]); self.present[f['args'][0]].add(f['args'][1])
        self.speaks = defaultdict(set)     # identity -> pages with any speaker link
        for f in facts.values():
            if f['rel'] == 'spoken_by' and f['args'][0] in page_of and f['args'][1] in ident:
                self.speaks[ident[f['args'][1]]].add(page_of[f['args'][0]])
        self.universe = (set(self.present) | set(self.speaks)) - self.generic

    def closed(self, page, families):
        return all(self.cert.get((page, f)) in CLOSED for f in families)

    def named_on(self, page):
        return self.drawn[page] - self.generic

    def members(self, kind, page):
        if kind == 'drawn': return self.universe & self.named_on(page)
        if kind == 'speaks': return {c for c in self.universe if page in self.speaks[c]}
        if kind == 'silent': return {c for c in self.universe & self.named_on(page) if page not in self.speaks[c]}
        if kind == 'not_drawn': return self.universe - self.named_on(page)
        return None

    def next_speaking(self, c, after):
        later = sorted((p for p in self.speaks[c] if self.pos[p] > self.pos[after]), key=self.pos.get)
        if not later: return None
        q = later[0]
        return q if all(self.closed(x, TEXT) for x in self.pages if self.pos[after] < self.pos[x] < self.pos[q]) else None


def _open_answer(item, vis, target, lines, errors):
    gold = item.get('answer', {}); x = vis.get(target)
    forms = (x or {}).get('verified_forms', [])
    if gold.get('type') != 'character' or gold.get('identity_id') != target or gold.get('value') is None or gold.get('value') != _name(vis, target):
        errors.append('answer')
    if not gold.get('accepted_forms') or any(f not in forms for f in gold['accepted_forms']): errors.append('accepted_forms')
    if any(_mentions(l['quote'], forms) for l in lines): errors.append('name_in_quote')


def _long_tag(item, pages, G, errors):
    span = max(G.pos[p] for p in pages) - min(G.pos[p] for p in pages) + 1
    want = len(set(pages)) >= 3 and span >= MIN_SPAN
    if want != ('long_relational' in item.get('reasoning_tags', [])): errors.append('long_relational_tag')


def check_relational(item, g, v, facts, lines):
    errors = []
    G = _Graph(g, facts); vis = {x['identity_id']: x for x in v['visibility']}
    ev = item.get('evidence', {}); fam = item['family']
    if any(l['page_id'] not in G.pos for l in lines): return ['unknown_page']
    if fam == 'clue_puzzle':
        clues, t = ev.get('clues', []), ev.get('target')
        choice = ev.get('form_rule') == 'choice_when_unnamed' and bool(item.get('options'))  # options verified in story_check._choice_rule
        if len(clues) not in (3, 4) or len(clues) != len(lines) or (item.get('options') and not choice): return ['clue_shape']
        if [c.get('text_id') for c in clues] != [l['text_id'] for l in lines] or any(c['page_id'] != l['page_id'] for c, l in zip(clues, lines)):
            errors.append('clue_lines')
        if len({l['page_id'] for l in lines}) != len(lines): errors.append('pages_not_distinct')
        sets = []
        for c, l in zip(clues, lines):
            s = G.members(c.get('kind'), l['page_id'])
            if s is None: errors.append('clue_kind'); continue
            need = {'drawn': CHAR, 'speaks': TEXT, 'silent': CHAR + TEXT, 'not_drawn': CHAR}[c['kind']]
            if not G.closed(l['page_id'], need): errors.append('coverage_open')
            if l.get('speaker') == t: errors.append('target_is_anchor_speaker')
            sets.append(s)
        if errors: return errors
        if set(G.universe).intersection(*sets) != {t}: errors.append('not_unique')
        for i in range(len(sets)):
            if len(set(G.universe).intersection(*[s for j, s in enumerate(sets) if j != i])) < 2: errors.append('clue_not_necessary:%d' % (i + 1))
        if not any(c['kind'] in ('drawn', 'speaks', 'silent') for c in clues): errors.append('no_positive_clue')
        if not choice: _open_answer(item, vis, t, lines, errors)
        elif item.get('answer', {}).get('identity_id') != t: errors.append('answer')
        expected = ('One named character fits all of these clues. ' +
                    ' '.join('(%d) %s' % (i + 1, CLUE[c['kind']].format(q=l['quote'])) for i, (c, l) in enumerate(zip(clues, lines))) + ' Who is it?')
        if (item.get('question', '').split(' Choose one: ')[0] if choice else item.get('question')) != expected: errors.append('wording')
        _long_tag(item, [l['page_id'] for l in lines], G, errors)
    elif fam == 'clue_puzzle_line':
        clues, t = ev.get('clues', []), ev.get('target')
        k = len(clues); options = item.get('options', [])
        if k not in (3, 4) or len(lines) != k + 4 or [o.get('letter') for o in options] != list(LETTERS): return ['clue_shape']
        anchors, shown = lines[:k], lines[k:]
        if [c.get('text_id') for c in clues] != [l['text_id'] for l in anchors] or any(c['page_id'] != l['page_id'] for c, l in zip(clues, anchors)):
            errors.append('clue_lines')
        x = vis.get(t)
        if t not in G.universe or not x or (x.get('name_overlay') or {}).get('kind', 'name') != 'name': errors.append('target_not_a_name')
        clue_pages = [l['page_id'] for l in anchors]
        if len(set(clue_pages)) != k: errors.append('pages_not_distinct')
        sets = []
        for c, l in zip(clues, anchors):
            s = G.members(c.get('kind'), l['page_id'])
            if s is None: errors.append('clue_kind'); continue
            need = {'drawn': CHAR, 'speaks': TEXT, 'silent': CHAR + TEXT, 'not_drawn': CHAR}[c['kind']]
            if not G.closed(l['page_id'], need): errors.append('coverage_open')
            if l.get('speaker') == t: errors.append('target_is_anchor_speaker')
            sets.append(s)
        if errors: return errors
        if set(G.universe).intersection(*sets) != {t}: errors.append('not_unique')
        for i in range(k):
            if len(set(G.universe).intersection(*[s for j, s in enumerate(sets) if j != i])) < 2: errors.append('clue_not_necessary:%d' % (i + 1))
        if sum(c['kind'] == 'not_drawn' for c in clues) > 1: errors.append('too_many_negative_clues')
        if [o.get('text_id') for o in options] != [l['text_id'] for l in shown] or any(o.get('text') != l['quote'] for o, l in zip(options, shown)):
            errors.append('options_lines')
        speakers = [l.get('speaker') for l in shown]
        if speakers.count(t) != 1 or None in speakers or len(set(speakers)) != 4: errors.append('option_speakers')
        elif item.get('answer', {}).get('value') != LETTERS[speakers.index(t)] or item['answer'].get('identity_id') != t: errors.append('gold')
        if len({l['page_id'] for l in shown} | set(clue_pages)) != k + 4: errors.append('option_pages')
        forms = (x or {}).get('verified_forms', [])
        if any(_mentions(l['quote'], forms) for l in lines): errors.append('name_in_quote')
        expected = ('One named character fits all of these clues. ' +
                    ' '.join('(%d) %s' % (i + 1, CLUE[c['kind']].format(q=l['quote'])) for i, (c, l) in enumerate(zip(clues, anchors))) +
                    ' Which of these lines is said by that character? Choose one: ' +
                    '; '.join(o['letter'] + ') "' + o['text'] + '"' for o in options) + '.')
        if item.get('question') != expected: errors.append('wording')
        _long_tag(item, clue_pages, G, errors)
    elif fam == 'relation_walk':
        if len(lines) != 1 or len(ev.get('next_pages', [])) != 2: return ['walk_shape']
        l = lines[0]; a = l.get('speaker')
        if a is None or a in G.generic: return ['walk_start']
        p1 = G.next_speaking(a, l['page_id'])
        if p1 is None or p1 != ev['next_pages'][0]: return ['walk_step1']
        if not G.closed(p1, CHAR) or a not in G.drawn[p1] or len(G.named_on(p1) - {a}) != 1: return ['walk_only_one_other']
        b = next(iter(G.named_on(p1) - {a}))
        p2 = G.next_speaking(b, p1)
        if p2 is None or p2 != ev['next_pages'][1]: return ['walk_step2']
        if not G.closed(p2, CHAR): errors.append('coverage_open')
        others = sorted(G.named_on(p2) - {b})
        if len(others) != 1: return errors + ['walk_answer_not_unique']
        if ev.get('returns_to_start') != (others[0] == a): errors.append('returns_to_start_tag')
        _open_answer(item, vis, others[0], lines, errors)
        expected = ('Start with the character who says "' + l['quote'] + '". Go to the next page where this character speaks again; '
                    'only one other named character is drawn on that page. Then go to the next page where that second character speaks. '
                    'Which other named character is drawn there?')
        if item.get('question') != expected: errors.append('wording')
        _long_tag(item, [l['page_id'], p1, p2], G, errors)
    elif fam == 'same_speaker':
        options = item.get('options', [])
        if len(lines) != 5 or [o.get('letter') for o in options] != list(LETTERS): return ['same_shape']
        anchor, shown = lines[0], lines[1:]
        if [o.get('text_id') for o in options] != [l['text_id'] for l in shown] or any(o.get('text') != l['quote'] for o, l in zip(options, shown)):
            errors.append('options_lines')
        s = anchor.get('speaker')
        if s is None or s in G.generic: return errors + ['anchor_speaker']
        if len({l['page_id'] for l in lines}) != 5: errors.append('pages_not_distinct')
        same = [i for i, l in enumerate(shown) if l.get('speaker') == s]
        if len(same) != 1 or any(l.get('speaker') is None for l in shown): return errors + ['not_unique']
        gold = item.get('answer', {})
        if gold.get('value') != LETTERS[same[0]] or gold.get('text_id') != shown[same[0]]['text_id']: errors.append('gold')
        if abs(G.pos[shown[same[0]]['page_id']] - G.pos[anchor['page_id']]) < 3: errors.append('gold_too_close')
        if any(_mentions(l['quote'], (vis.get(s) or {}).get('verified_forms', [])) for l in shown): errors.append('name_in_option')
        expected = ('Which of these lines is said by the same character who says "' + anchor['quote'] + '"? Choose one: ' +
                    '; '.join(o['letter'] + ') "' + o['text'] + '"' for o in options) + '.')
        if item.get('question') != expected: errors.append('wording')
    elif fam == 'relation_check':
        rows = ev.get('statements', [])
        if len(rows) != 5 or len(lines) != 10: return ['check_shape']
        if len({l['page_id'] for l in lines}) != 10: errors.append('pages_not_distinct')
        false = []
        for i, row in enumerate(rows):
            a, b = lines[2 * i], lines[2 * i + 1]
            if [row.get('a'), row.get('b')] != [a['text_id'], b['text_id']] or row.get('kind') not in STATEMENT: errors.append('statement_lines'); continue
            s = a.get('speaker')
            if s is None or s in G.generic or b.get('speaker') is None or b.get('speaker') == s: errors.append('statement_subject'); continue
            if not G.closed(b['page_id'], CHAR if row['kind'] == 'drawn' else TEXT): errors.append('coverage_open')
            truth = b['page_id'] in (G.present[s] if row['kind'] == 'drawn' else G.speaks[s])
            if truth != row.get('truth'): errors.append('statement_truth:%d' % (i + 1))
            if not truth: false.append(i + 1)
        if not 1 <= len(false) <= 3: errors.append('false_count')
        if item.get('answer', {}).get('type') != 'set' or item['answer'].get('value') != false: errors.append('answer')
        expected = ('Read these five statements about the chapter. ' +
                    ' '.join('(%d) %s' % (i + 1, STATEMENT[r['kind']].format(a=lines[2 * i]['quote'], b=lines[2 * i + 1]['quote']))
                             for i, r in enumerate(rows) if r.get('kind') in STATEMENT) +
                    ' Which statements are false? Answer with their numbers.')
        if item.get('question') != expected: errors.append('wording')
    else:
        errors.append('family')
    return errors
