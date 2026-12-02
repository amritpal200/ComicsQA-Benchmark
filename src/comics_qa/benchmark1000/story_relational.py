"""Expansion X2 (expansion_plan.md; 9A of Free_QA_generation.md): relational families over several pages, human facts only.

- clue_puzzle:    "One named character fits all of these clues: (1)...(k). Who is it?" Each clue is anchored on a distinct quoted
                  line's page: drawn there / speaks there (someone else's line) / drawn but silent there / not drawn there.
                  Built target-first (constraint accretion); exactly one character of the chapter fits; every clue is necessary.
- relation_walk:  (disabled after pilot: walks return to the start; see generate) quote -> speaker A -> A's next speaking page P1 (only one other character drawn: B) -> B's next speaking page
                  P2 -> the only other named character drawn on P2. Five dependent steps.
- clue_puzzle_line: the same clues, answered by choosing the hidden character's line among four (opt-in `line_puzzles`).
- same_speaker:   'Which of these lines is said by the same character who says "<q>"?' Four lines from distant pages.
- relation_check: five statements linking two quoted lines ("the character who says A is drawn / also speaks on the page where
                  someone says B"); answer = numbers of the false statements (false ones are near misses).
Items with >= 3 necessary pages and page span >= 5 (clue_puzzle, relation_walk) are tagged long_relational.
Negative claims ("not drawn", "says nothing", "only one other") use pages with closed coverage only. Uniqueness is over every
named (non-generic) character of the chapter, readable or not. Checked by story_relational_check (separate implementation).
"""
import random
from collections import Counter, defaultdict
from .story_families import LETTERS, World, character_answer, key, make, names_in

VERSION = 'story_relational.1'
FAMILIES = ('clue_puzzle', 'relation_walk', 'same_speaker', 'relation_check', 'clue_puzzle_line')
FORMS = {'clue_puzzle': 'clue_puzzle', 'clue_puzzle_line': 'clue_puzzle', 'relation_walk': 'relation_walk', 'same_speaker': 'distant_coreference',
         'relation_check': 'relation_check'}
DEFAULTS = {'per_family': 8, 'clues': (3, 4), 'clue_attempts': 1500, 'puzzles_per_target': 2, 'min_span': 5, 'statements': 5, 'min_gap': 3, 'max_not_drawn': 1}
CHAR, TEXT = ('char_boxes', 'names'), ('text_boxes', 'speaker_links')
CLUE_TEXT = {'drawn': 'They are drawn on the page where someone says "{q}".',
             'speaks': 'They speak on the page where someone else says "{q}".',
             'silent': 'They are drawn on the page where someone says "{q}", but they say nothing on that page.',
             'not_drawn': 'They are not drawn on the page where someone says "{q}".'}
STATEMENT_TEXT = {'drawn': 'The character who says "{a}" is drawn on the page where someone says "{b}".',
                  'speaks': 'The character who says "{a}" also speaks on the page where someone says "{b}".'}


class Rel:
    """Relation indexes on top of World: every speaker link counts for 'speaks' (also multi-speaker lines)."""
    def __init__(self, w):
        self.w = w
        self.speaks_on = defaultdict(set)
        for text, links in w.spoken_by.items():
            if text not in w.on_page: continue
            for f in links:
                if f['args'][1] in w.is_char: self.speaks_on[w.is_char[f['args'][1]]['args'][1]].add(w.on_page[text]['args'][1])
        self.universe = sorted(({c for c in w.presence} | set(self.speaks_on)) - w.generic)
        self.drawn_all = defaultdict(set)  # every drawn character per page, generic included
        for c, pages in w.presence.items():
            for p in pages: self.drawn_all[p].add(c)

    def clue_set(self, kind, page):
        u, w = set(self.universe), self.w
        if kind == 'drawn': return u & w.identified(page)
        if kind == 'speaks': return {c for c in u if page in self.speaks_on[c]}
        if kind == 'silent': return {c for c in u & w.identified(page) if page not in self.speaks_on[c]}
        return u - w.identified(page)

    def closed_for(self, kind, page):
        need = {'drawn': CHAR, 'speaks': TEXT, 'silent': CHAR + TEXT, 'not_drawn': CHAR}[kind]
        return self.w.closed(page, need)


def _cov(w, page, families):
    return [w.coverage[(page, f)]['coverage_id'] for f in families]


def _tag(item, pages, w, cfg):
    span = max(w.pos[p] for p in pages) - min(w.pos[p] for p in pages) + 1
    if len(set(pages)) >= 3 and span >= cfg['min_span']: item['reasoning_tags'].append('long_relational')
    return item


def clue_puzzle(w, r, lines, cfg):
    items, per_identity, used = [], Counter(), set()
    targets = sorted(w.names, key=lambda c: (c in w.frequent, key(cfg['seed'], 'cp-t', c)))
    for t in targets:
        if len(items) >= cfg['per_family']: break
        pool = []
        for l in lines:
            if l['speaker'] == t or names_in(l['quote'], w.forms(t)): continue
            for kind in CLUE_TEXT:
                s = r.clue_set(kind, l['page_id'])
                if t in s and r.closed_for(kind, l['page_id']): pool.append((kind, l, frozenset(s)))
        rng = random.Random(key(cfg['seed'], 'cp', t))
        for _ in range(cfg['clue_attempts']):
            k = rng.choice(cfg['clues']); rng.shuffle(pool)
            chosen, cand, pages = [], set(r.universe), set()
            for kind, l, s in pool:
                if l['page_id'] in pages or sum(c[0] == kind for c in chosen) >= 2: continue
                new = cand & s
                if new == cand: continue
                last = len(chosen) == k - 1
                if (new == {t}) != last: continue
                chosen.append((kind, l, s)); cand = new; pages.add(l['page_id'])
                if len(chosen) == k: break
            if len(chosen) != k or cand != {t} or not any(c[0] in ('drawn', 'speaks', 'silent') for c in chosen): continue
            if any(len(set(r.universe).intersection(*[c[2] for j, c in enumerate(chosen) if j != i])) < 2 for i in range(k)): continue
            span = max(w.pos[p] for p in pages) - min(w.pos[p] for p in pages) + 1
            if span < cfg['min_span']: continue
            clues = [{'kind': kind, 'text_id': l['text_id'], 'page_id': l['page_id']} for kind, l, _ in chosen]
            question = ('One named character fits all of these clues. ' +
                        ' '.join('(%d) %s' % (i + 1, CLUE_TEXT[c[0]].format(q=c[1]['quote'])) for i, c in enumerate(chosen)) + ' Who is it?')
            evidence = {'lines': [c[1] for c in chosen], 'clues': clues, 'target': t, 'universe_size': len(r.universe),
                        'coverage': {c[1]['page_id']: _cov(w, c[1]['page_id'], CHAR + TEXT if c[0] == 'silent' else CHAR if c[0] != 'speaks' else TEXT)
                                     for c in chosen}}
            item = make(w, 'clue_puzzle', question, [], character_answer(w, t), 'character', 'branch_combine', evidence,
                        [c[1]['page_id'] for c in chosen], k, t)
            sig = frozenset(c['text_id'] for c in clues)
            if sig in used or any(len(sig & u) > 1 for u in used): continue  # puzzles share at most one anchor line
            items.append(_tag(item, list(pages), w, cfg)); per_identity[t] += 1; used.add(sig)
            if per_identity[t] >= cfg['puzzles_per_target'] or len(items) >= cfg['per_family']: break
    return items


def clue_puzzle_line(w, r, lines, cfg):
    """Clue puzzle whose answer is one of four lines, so the hidden character needs no readable name (any named, non-role
    character). Wrong options are lines of other characters, near misses (fail exactly one clue) first. At most one
    'not drawn' clue. Uniqueness is over all named characters, role descriptions included."""
    items, per_identity, used = [], Counter(), set()
    spoken = defaultdict(list)
    for l in lines:
        if l['speaker'] is not None: spoken[l['speaker']].append(l)
    def real_name(c):
        x = w.vis.get(c)
        return bool(x) and not x.get('generic') and (x.get('name_overlay') or {}).get('kind', 'name') == 'name'
    targets = sorted((c for c in r.universe if spoken[c] and real_name(c)), key=lambda c: (c in w.frequent, key(cfg['seed'], 'cpl-t', c)))
    for t in targets:
        if len(items) >= cfg['per_family']: break
        forms = w.forms(t)
        pool = []
        for l in lines:
            if l['speaker'] == t or names_in(l['quote'], forms): continue
            for kind in CLUE_TEXT:
                s = r.clue_set(kind, l['page_id'])
                if t in s and r.closed_for(kind, l['page_id']): pool.append((kind, l, frozenset(s)))
        rng = random.Random(key(cfg['seed'], 'cpl', t))
        for _ in range(cfg['clue_attempts']):
            k = rng.choice(cfg['clues']); rng.shuffle(pool)
            chosen, cand, pages = [], set(r.universe), set()
            for kind, l, s in pool:
                if l['page_id'] in pages or sum(c[0] == kind for c in chosen) >= (cfg['max_not_drawn'] if kind == 'not_drawn' else 2): continue
                new = cand & s
                if new == cand: continue
                if (new == {t}) != (len(chosen) == k - 1): continue
                chosen.append((kind, l, s)); cand = new; pages.add(l['page_id'])
                if len(chosen) == k: break
            if len(chosen) != k or cand != {t}: continue
            if any(len(set(r.universe).intersection(*[c[2] for j, c in enumerate(chosen) if j != i])) < 2 for i in range(k)): continue
            if max(w.pos[p] for p in pages) - min(w.pos[p] for p in pages) + 1 < cfg['min_span']: continue
            sig = frozenset(c[1]['text_id'] for c in chosen)
            if sig in used or any(len(sig & u) > 1 for u in used): continue
            golds = sorted((l for l in spoken[t] if l['page_id'] not in pages and not names_in(l['quote'], forms)),
                           key=lambda x: key(cfg['seed'], 'cpl-g', x['text_id']))
            if not golds: continue
            gold = golds[0]
            misses = {c: sum(c not in x[2] for x in chosen) for c in r.universe}
            others = sorted((l for l in lines if l['speaker'] not in (None, t) and l['page_id'] not in pages | {gold['page_id']}
                             and not names_in(l['quote'], forms)),
                            key=lambda x: (misses.get(x['speaker'], 99), key(cfg['seed'], 'cpl-d', t, x['text_id'])))
            picked, seen_pages, seen_speakers = [], {gold['page_id']}, {t}
            for l in others:
                if l['page_id'] in seen_pages or l['speaker'] in seen_speakers: continue
                picked.append(l); seen_pages.add(l['page_id']); seen_speakers.add(l['speaker'])
                if len(picked) == 3: break
            if len(picked) != 3: continue
            shown = sorted([gold] + picked, key=lambda x: key(cfg['seed'], 'cpl-o', x['text_id']))
            options = [{'letter': LETTERS[i], 'text': x['quote'], 'text_id': x['text_id']} for i, x in enumerate(shown)]
            clues = [{'kind': kind, 'text_id': l['text_id'], 'page_id': l['page_id']} for kind, l, _ in chosen]
            question = ('One named character fits all of these clues. ' +
                        ' '.join('(%d) %s' % (i + 1, CLUE_TEXT[c[0]].format(q=c[1]['quote'])) for i, c in enumerate(chosen)) +
                        ' Which of these lines is said by that character? Choose one: ' +
                        '; '.join(o['letter'] + ') "' + o['text'] + '"' for o in options) + '.')
            evidence = {'lines': [c[1] for c in chosen] + shown, 'clues': clues, 'target': t, 'universe_size': len(r.universe),
                        'near_misses': sorted(x['speaker'] for x in picked if misses.get(x['speaker']) == 1),
                        'coverage': {c[1]['page_id']: _cov(w, c[1]['page_id'], CHAR + TEXT if c[0] == 'silent' else CHAR if c[0] != 'speaks' else TEXT)
                                     for c in chosen}}
            item = make(w, 'clue_puzzle_line', question, options, {'type': 'choice', 'value': LETTERS[shown.index(gold)], 'identity_id': t,
                        'text_id': gold['text_id']}, 'multiple_choice', 'branch_combine', evidence,
                        [c[1]['page_id'] for c in chosen] + [x['page_id'] for x in shown], k + 1, t)
            items.append(_tag(item, list(pages), w, cfg)); per_identity[t] += 1; used.add(sig)
            if per_identity[t] >= cfg['puzzles_per_target'] or len(items) >= cfg['per_family']: break
    return items


def _next_speaking(w, r, c, after):
    later = sorted((p for p in r.speaks_on[c] if w.pos[p] > w.pos[after]), key=w.pos.get)
    if not later: return None
    q = later[0]
    between = [x for x in w.g['page_ids'] if w.pos[after] < w.pos[x] < w.pos[q]]
    return q if all(w.closed(x, TEXT) for x in between) else None


def relation_walk(w, r, lines, cfg):
    items, per_identity, returns = [], Counter(), 0
    for l in sorted(lines, key=lambda x: key(cfg['seed'], 'rw', x['text_id'])):
        if len(items) >= cfg['per_family']: break
        a = l['speaker']
        if a is None or a in w.generic: continue
        p1 = _next_speaking(w, r, a, l['page_id'])
        if p1 is None or not w.closed(p1, CHAR) or len(w.identified(p1) - {a}) != 1 or p1 not in w.presence.get(a, set()): continue
        b = next(iter(w.identified(p1) - {a}))
        p2 = _next_speaking(w, r, b, p1)
        if p2 is None or not w.closed(p2, CHAR): continue
        others = sorted(w.identified(p2) - {b})
        if len(others) != 1 or others[0] not in w.names: continue
        c = others[0]
        # Walks that end on the start character are valid but allow a 'speaker of the quote' guess: at most half.
        if c == a and 2 * (returns + 1) > cfg['per_family']: continue
        if per_identity[c] >= (1 if c in w.frequent else cfg['per_answer_identity']) or names_in(l['quote'], w.forms(c)): continue
        question = ('Start with the character who says "' + l['quote'] + '". Go to the next page where this character speaks again; '
                    'only one other named character is drawn on that page. Then go to the next page where that second character speaks. '
                    'Which other named character is drawn there?')
        evidence = {'lines': [l], 'next_pages': [p1, p2], 'walk': [a, b, c], 'returns_to_start': c == a,
                    'coverage': {p1: _cov(w, p1, CHAR), p2: _cov(w, p2, CHAR)}}
        item = make(w, 'relation_walk', question, [], character_answer(w, c), 'character', 'chain', evidence, [l['page_id'], p1, p2], 5, c)
        items.append(_tag(item, [l['page_id'], p1, p2], w, cfg)); per_identity[c] += 1; returns += c == a
    return items


def same_speaker(w, r, lines, cfg):
    items, used = [], set()
    known = [l for l in lines if l['speaker'] is not None]
    for anchor in sorted(known, key=lambda x: key(cfg['seed'], 'ss', x['text_id'])):
        if len(items) >= cfg['per_family']: break
        s = anchor['speaker']
        if s in w.generic or anchor['text_id'] in used: continue
        far = [l for l in known if abs(w.pos[l['page_id']] - w.pos[anchor['page_id']]) >= cfg['min_gap'] and l['text_id'] not in used
               and not names_in(l['quote'], w.forms(s))]
        gold = [l for l in far if l['speaker'] == s]
        if not gold: continue
        g = sorted(gold, key=lambda x: key(cfg['seed'], 'ss-g', x['text_id']))[0]
        pool = sorted((l for l in far if l['speaker'] != s and l['page_id'] != g['page_id']),
                      key=lambda x: (x['speaker'] in w.generic, key(cfg['seed'], 'ss-d', anchor['text_id'], x['text_id'])))
        picked, pages = [], {anchor['page_id'], g['page_id']}
        for l in pool:
            if l['page_id'] in pages: continue
            picked.append(l); pages.add(l['page_id'])
            if len(picked) == 3: break
        if len(picked) != 3: continue
        shown = sorted([g] + picked, key=lambda x: key(cfg['seed'], 'ss-o', x['text_id']))
        options = [{'letter': LETTERS[i], 'text': x['quote'], 'text_id': x['text_id']} for i, x in enumerate(shown)]
        question = ('Which of these lines is said by the same character who says "' + anchor['quote'] + '"? Choose one: ' +
                    '; '.join(o['letter'] + ') "' + o['text'] + '"' for o in options) + '.')
        evidence = {'lines': [anchor] + shown}
        items.append(make(w, 'same_speaker', question, options, {'type': 'choice', 'value': LETTERS[shown.index(g)], 'text_id': g['text_id']},
                          'multiple_choice', 'compare', evidence, [anchor['page_id']] + [x['page_id'] for x in shown], 5, s))
        used.update(x['text_id'] for x in [anchor] + shown)
    return items


def relation_check(w, r, lines, cfg):
    items, used = [], set()
    rng = random.Random(key(cfg['seed'], 'rc', w.g['chapter_id']))
    subjects = [l for l in lines if l['speaker'] is not None and l['speaker'] not in w.generic]
    for _ in range(cfg['per_family'] * 30):
        if len(items) >= cfg['per_family']: break
        n_false = rng.choice((1, 2, 2, 3)); rows, pages_used = [], set()
        for a in rng.sample(subjects, len(subjects)):
            if len(rows) == cfg['statements']: break
            if a['text_id'] in used or a['page_id'] in pages_used: continue
            want_false = sum(not x['truth'] for x in rows) < n_false and (len(rows) >= cfg['statements'] - n_false or rng.random() < 0.5)
            kind = rng.choice(('drawn', 'speaks'))
            fam = CHAR if kind == 'drawn' else TEXT
            mine = w.presence.get(a['speaker'], set()) if kind == 'drawn' else r.speaks_on[a['speaker']]
            options = []
            for b in lines:
                p = b['page_id']
                if b['text_id'] in used or p in pages_used or p == a['page_id'] or b['speaker'] == a['speaker'] or b['speaker'] is None: continue
                if abs(w.pos[p] - w.pos[a['page_id']]) < 2 or not w.closed(p, fam): continue
                truth = p in mine
                if truth == (not want_false):
                    # near miss for false statements: the subject is drawn/speaks within two pages of B's page
                    near = min((abs(w.pos[p] - w.pos[x]) for x in mine), default=99)
                    if want_false and near > 2: continue
                    options.append(b)
            if not options: continue
            b = sorted(options, key=lambda x: key(cfg['seed'], 'rc-b', a['text_id'], x['text_id']))[0]
            rows.append({'kind': kind, 'a': a, 'b': b, 'truth': b['page_id'] in mine})
            pages_used.update((a['page_id'], b['page_id']))
        if len(rows) != cfg['statements'] or not 1 <= sum(not x['truth'] for x in rows) <= 3: continue
        question = ('Read these five statements about the chapter. ' +
                    ' '.join('(%d) %s' % (i + 1, STATEMENT_TEXT[x['kind']].format(a=x['a']['quote'], b=x['b']['quote'])) for i, x in enumerate(rows)) +
                    ' Which statements are false? Answer with their numbers.')
        evidence = {'lines': [y for x in rows for y in (x['a'], x['b'])],
                    'statements': [{'kind': x['kind'], 'a': x['a']['text_id'], 'b': x['b']['text_id'], 'truth': x['truth']} for x in rows]}
        items.append(make(w, 'relation_check', question, [], {'type': 'set', 'value': [i + 1 for i, x in enumerate(rows) if not x['truth']]},
                          'set', 'aggregate', evidence, [y['page_id'] for x in rows for y in (x['a'], x['b'])], cfg['statements'], None))
        used.update(y['text_id'] for x in rows for y in (x['a'], x['b']))
    return items


def generate(g, v, rich, cfg):
    w = World(g, v, rich); r = Rel(w); lines = w.lines(cfg)
    # relation_walk is not generated: on the 6-chapter pilot every walk returned to the start character (conversations
    # alternate between two people), so 'answer the speaker of the quote' would solve all of them (shortcut). Code kept.
    items = clue_puzzle(w, r, lines, cfg) + same_speaker(w, r, lines, cfg) + relation_check(w, r, lines, cfg)
    if cfg.get('line_puzzles'): items += clue_puzzle_line(w, r, lines, cfg)  # opt-in (story_relational_v2+); v1 unchanged
    if cfg.get('choice_when_unnamed'):  # opt-in unnamed-people rule for open clue puzzles (story_families.apply_choice_rule)
        from .story_families import apply_choice_rule
        items = apply_choice_rule(w, items, cfg)
    for item in items:
        item['version'] = VERSION
        item['question_form'] = FORMS[item['family']]
    return items, len(lines)


def chapter(g, v, rich, cfg):
    from .story_check import check
    items, eligible = generate(g, v, rich, cfg)
    kept, rejected = [], []
    for item in items:
        res = check(item, g, v, rich, cfg)
        (kept if res['verified'] else rejected).append(item if res['verified'] else {'item_id': item['item_id'], 'errors': res['errors']})
    return {'chapter_id': g['chapter_id'], 'eligible_lines': eligible, 'items': kept, 'rejected': rejected,
            'counts': dict(Counter(i['family'] for i in kept))}


def run(bench_root, out, chapters=None, overrides=None):
    from .story_families import DEFAULTS as STORY_DEFAULTS, run as story_run
    return story_run(bench_root, out, chapters, {**STORY_DEFAULTS, **DEFAULTS, **(overrides or {})}, chapter_fn=chapter, version=VERSION)
