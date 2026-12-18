"""P2 step 1: read-only inventory of deep reasoning paths (docs/notes/question_ideas.md, 'First six families').

No questions are written and no store is changed. For each chapter (one chapter per task, never combined) and each
family, candidates pass through stages and the report counts how many survive each stage:

  anchors -> raw paths -> complete evidence -> unique answer -> necessary steps (shortcut tests)

`distinct_paths` collapses different quotations that lead to the same resolved path (one task, not many).
Independent checking is a later stage (pending here).

Facts: human speaker links and character boxes (origin H/V, answer-eligible) through story_families.World, with one
addition: a page's speaker set uses EVERY speaker link (also texts with two speakers); a link to a character box
without identity makes that page's speaker set unknown. Negative facts (not speaking, not drawn, silent, "first",
"only") are used only on pages whose coverage is closed for that predicate; otherwise the candidate is withheld
(`incomplete_evidence`). Unnamed people count as people: an unnamed speaker or drawing that could satisfy a condition
makes the answer ambiguous. A readable (chapter-written) name is required only for characters whose name is shown
(answers of families 5 and 6); intermediate people only need a known, non-generic identity.

Families (question_ideas.md wording rules apply later, when questions are written):
1 joint_speaker_switch  speakers A, B of two quotes -> first later page s where both speak -> the only other speaker C
                        on s -> first later page where C speaks (answer: page).
2 dynamic_clue          an existing verified clue puzzle's target T -> first page after the last clue page where T
                        speaks -> the only other speaker D there (answer: a line by D, four choices).
3 state_transition      speaker A of a quote -> first later page f where A is drawn but says nothing -> first later
                        page g where A speaks; answer: pages strictly between f and g.
4 derived_interval      A, B of two quotes -> first later page s where both speak -> first later page e where A
                        speaks and B is not drawn; answer: distinct speakers strictly between s and e.
5 temporal_bridge       quotes Q1 (A) before Q2 (B): the unique X (not A, B) who speaks on a page with A and on a
                        later page with B, both strictly between the quote pages.
6 constraint_assignment three named characters, roles A/B/C: A speaks on the page of Q1 (Q1 said by someone else), B is
                        drawn but says nothing on the page of Q2; unique assignment, each clue necessary.
"""
import json
from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
from .io import digest, publish, read, separate, stable
from .story_families import DEFAULTS, World, names_in

VERSION = 'graph_discovery.1'
SPEAK = ('text_boxes', 'speaker_links')
DRAW = ('char_boxes', 'names')
STAGES = ('anchors', 'raw_paths', 'complete_evidence', 'unique_answer', 'necessary_steps')
FAMILIES = ('joint_speaker_switch', 'dynamic_clue', 'state_transition', 'derived_interval', 'temporal_bridge',
            'constraint_assignment', 'state_transition_page', 'temporal_bridge_rare')


GEOMETRY_ONLY = {'box_outside_image'}  # a human box drawn slightly past the image border; not a missing annotation


def _issues(bench_root):
    """(page_id, coverage family) -> set of unresolved CKG-0 issue codes."""
    out = defaultdict(set)
    path = Path(bench_root) / 'reports/ckg0/review_v1/unresolved_issues.jsonl'
    with open(path, encoding='utf-8') as f:
        for line in f:
            r = json.loads(line)
            for fam in r['families']: out[(r['page_id'], fam)].add(r['code'])
    return out


class Chapter:
    """Per-chapter indexes over World (pages as 1-based positions). With `issues`, a coverage family that is open only
    because of geometry warnings (GEOMETRY_ONLY) counts as closed (option `relax_geometry`)."""
    def __init__(self, g, v, rich, issues=None):
        self.w = w = World(g, v, rich)
        if issues is not None:
            for (page, fam), c in list(w.coverage.items()):
                codes = issues.get((page, fam), set())
                if c.get('status') == 'open' and codes and codes <= GEOMETRY_ONLY:
                    w.coverage[(page, fam)] = dict(c, status='closed_assumed', relaxed='geometry_only')
        self.id, self.pages = g['chapter_id'], g['page_ids']
        self.n = len(self.pages)
        self.split = next(n['split'] for n in g['nodes'] if n['type'] == 'Chapter')
        self.spk, self.unknown = defaultdict(set), set()
        for text, links in w.spoken_by.items():
            if text not in w.on_page: continue
            p = w.pos[w.on_page[text]['args'][1]]
            for l in links:
                if l['args'][1] in w.is_char: self.spk[p].add(w.is_char[l['args'][1]]['args'][1])
                else: self.unknown.add(p)
        self.drawn = {w.pos[p]: s for p, s in w.on_page_ids.items()}
        self.sclosed = {i + 1 for i, p in enumerate(self.pages) if w.closed(p, SPEAK) and i + 1 not in self.unknown}
        self.dclosed = {i + 1 for i, p in enumerate(self.pages) if w.closed(p, DRAW)}
        self.named = set(w.names) - w.generic  # readable name: needed only where a name is shown
        self.known = {c for c in w.presence if c not in w.generic} | {c for x in self.spk.values() for c in x if c not in w.generic}
        # anchors: quoted lines whose speaker is a known person (the name never needs to be shown)
        self.lines = [dict(l, p=w.pos[l['page_id']]) for l in w.lines(DEFAULTS) if l['speaker'] in self.known]
        self.by_speaker = defaultdict(list)
        for l in self.lines: self.by_speaker[l['speaker']].append(l)

    def speaks(self, c, p): return c in self.spk.get(p, ())
    def is_drawn(self, c, p): return c in self.drawn.get(p, ())
    def silent(self, c, p): return self.is_drawn(c, p) and not self.speaks(c, p)

    def first(self, start, test, need):
        """First page > start with test(p); every page checked must have closed coverage for `need` (a set of
        pages). Returns (page or None, complete)."""
        for p in range(start + 1, self.n + 1):
            if p not in need: return None, False
            if test(p): return p, True
        return None, True

    def name_leak(self, quotes, c):
        return any(names_in(q, self.w.forms(c)) for q in quotes)


class Tally:
    def __init__(self):
        self.stages, self.rejects, self.paths = Counter(), Counter(), {}
        self.chapters, self.splits, self.near = Counter(), Counter(), None

    def stage(self, s): self.stages[s] += 1

    def reject(self, why, example=None):
        self.rejects[why] += 1
        if example is not None and (self.near is None or example.get('depth', 0) >= self.near.get('depth', 0)): self.near = dict(example, rejected=why)

    def keep(self, ch, path_key, example):
        self.stage('necessary_steps')
        if path_key in self.paths: return
        self.paths[path_key] = example; self.chapters[ch.id] += 1; self.splits[ch.split] += 1

    def summary(self):
        hardest = sorted(self.paths.values(), key=lambda e: (-e.get('depth', 0), -e.get('span', 0), stable(e)))[:3]
        answers = Counter(json.dumps(e.get('answer')) for e in self.paths.values())
        top = answers.most_common(1)[0][1] / len(self.paths) if self.paths else None
        return {'stages': {s: self.stages[s] for s in STAGES}, 'distinct_paths': len(self.paths),
                'rejections': dict(self.rejects.most_common()), 'chapters_with_paths': len(self.chapters),
                'top_chapters': self.chapters.most_common(5), 'splits': dict(self.splits),
                'hardest_examples': hardest, 'near_miss': self.near, 'distinct_answers': len(answers),
                'top_answer_share': round(top, 3) if top is not None else None,
                'easy_share': round(sum('easy' in e for e in self.paths.values()) / len(self.paths), 3) if self.paths else None}


def _name(ch, c): return ch.w.names.get(c, c)


def joint_speaker_switch(ch, t):
    for a, b in combinations(sorted(ch.by_speaker), 2):
        for la in ch.by_speaker[a]:
            for lb in ch.by_speaker[b]:
                t.stage('anchors')
                start = max(la['p'], lb['p'])
                s, ok = ch.first(start, lambda p: ch.speaks(a, p) and ch.speaks(b, p), ch.sclosed)
                if s is None:
                    t.reject('no_joint_speech' if ok else 'incomplete_evidence'); continue
                t.stage('raw_paths')
                others = ch.spk[s] - {a, b}
                e = None
                if len(others) == 1:
                    c = next(iter(others))
                    e, ok = ch.first(s, lambda p: ch.speaks(c, p), ch.sclosed)
                    if e is None: t.reject('third_never_speaks_again' if ok else 'incomplete_evidence'); continue
                t.stage('complete_evidence')
                ex = {'chapter': ch.id, 'quotes': [la['quote'], lb['quote']], 'quote_pages': [la['p'], lb['p']],
                      'A': _name(ch, a), 'B': _name(ch, b), 'joint_page': s, 'depth': 5}
                if len(others) != 1 or c not in ch.known:
                    t.reject('third_speaker_not_unique', dict(ex, others=sorted(_name(ch, x) for x in others))); continue
                t.stage('unique_answer')
                ex.update(C=_name(ch, c), answer=e, span=e - min(la['p'], lb['p']))
                follow = {ch.first(s, lambda p: ch.speaks(x, p), ch.sclosed)[0] for x in (a, b)}
                if e in follow: t.reject('shortcut_follow_A_or_B', ex); continue
                if ch.name_leak([la['quote'], lb['quote']], c): t.reject('answer_name_in_quote', ex); continue
                drawn_next = ch.first(s, lambda p: ch.is_drawn(c, p), ch.dclosed)[0]
                ex['contrast_next_drawn'] = drawn_next if drawn_next != e else None
                t.keep(ch, (frozenset((a, b)), s, c, e), ex)


def dynamic_clue(ch, t, puzzles):
    for item in puzzles:
        t.stage('anchors')
        target = item['evidence']['target']; last = max(ch.w.pos[c['page_id']] for c in item['evidence']['clues'])
        q, ok = ch.first(last, lambda p: ch.speaks(target, p), ch.sclosed)
        if q is None: t.reject('target_never_speaks_after_clues' if ok else 'incomplete_evidence'); continue
        t.stage('raw_paths')
        others = ch.spk[q] - {target}
        t.stage('complete_evidence')
        ex = {'chapter': ch.id, 'source_item': item['item_id'], 'target': _name(ch, target), 'next_speaking_page': q,
              'clues': len(item['evidence']['clues']), 'depth': len(item['evidence']['clues']) + 3}
        if len(others) != 1 or next(iter(others)) not in ch.known:
            t.reject('other_speaker_not_unique', dict(ex, others=sorted(_name(ch, x) for x in others))); continue
        d = next(iter(others))
        t.stage('unique_answer')
        ex.update(D=_name(ch, d), span=q - min(ch.w.pos[c['page_id']] for c in item['evidence']['clues']))
        clue_speakers = {l['speaker'] for l in item['evidence']['lines']}
        if d in clue_speakers: t.reject('D_speaks_a_clue_line', ex); continue
        if not ch.by_speaker.get(d): t.reject('D_has_no_eligible_line', ex); continue
        t.keep(ch, (target, q, d), ex)


def state_transition(ch, t):
    for a, ls in sorted(ch.by_speaker.items()):
        for l in ls:
            t.stage('anchors')
            # the first later page where A is drawn but silent: every earlier page must provably fail the condition
            need = ch.sclosed & ch.dclosed
            f, ok = ch.first(l['p'], lambda p: ch.silent(a, p), need)
            if f is None: t.reject('never_silent_later' if ok else 'incomplete_evidence'); continue
            t.stage('raw_paths')
            g, ok = ch.first(f, lambda p: ch.speaks(a, p), ch.sclosed)
            if g is None: t.reject('never_speaks_after_silence' if ok else 'incomplete_evidence'); continue
            t.stage('complete_evidence'); t.stage('unique_answer')
            ex = {'chapter': ch.id, 'quote': l['quote'], 'quote_page': l['p'], 'A': _name(ch, a), 'silent_page': f,
                  'next_speaking_page': g, 'answer': g - f - 1, 'span': g - l['p'], 'depth': 4}
            h = ch.first(l['p'], lambda p: ch.speaks(a, p), ch.sclosed)[0]
            if h == g: t.reject('silence_adds_nothing', ex); continue
            if g - f - 1 == 0: ex['easy'] = 'answer_zero'
            t.keep(ch, (a, f, g), ex)


def derived_interval(ch, t):
    for a in sorted(ch.by_speaker):
        for b in sorted(ch.by_speaker):
            if a == b: continue
            for la in ch.by_speaker[a]:
                for lb in ch.by_speaker[b]:
                    if la['p'] > lb['p'] or la['text_id'] == lb['text_id']: continue  # A and B follow quotation order
                    t.stage('anchors')
                    s, ok = ch.first(lb['p'], lambda p: ch.speaks(a, p) and ch.speaks(b, p), ch.sclosed)
                    if s is None: t.reject('no_joint_speech' if ok else 'incomplete_evidence'); continue
                    t.stage('raw_paths')
                    e, ok = ch.first(s, lambda p: ch.speaks(a, p) and not ch.is_drawn(b, p), ch.sclosed & ch.dclosed)
                    if e is None: t.reject('no_end_page' if ok else 'incomplete_evidence'); continue
                    t.stage('complete_evidence')
                    inner = set().union(*[ch.spk[p] for p in range(s + 1, e)]) if e > s + 1 else set()
                    ex = {'chapter': ch.id, 'quotes': [la['quote'], lb['quote']], 'A': _name(ch, a), 'B': _name(ch, b),
                          'start': s, 'end': e, 'answer': len(inner), 'span': e - la['p'], 'depth': 5}
                    if inner & ch.w.generic: t.reject('unnamed_speaker_inside', ex); continue
                    t.stage('unique_answer')
                    wrong_end = ch.first(s, lambda p: ch.speaks(a, p) and not ch.speaks(b, p), ch.sclosed)[0]
                    if not inner: t.reject('empty_interval', ex); continue
                    if wrong_end == e: ex['note'] = 'not-speaking reading gives the same end page'
                    t.keep(ch, (a, b, s, e), ex)


def temporal_bridge(ch, t):
    for la in ch.lines:
        for lb in ch.lines:
            a, b = la['speaker'], lb['speaker']
            if a == b or lb['p'] - la['p'] < 3: continue
            t.stage('anchors')
            inside = range(la['p'] + 1, lb['p'])
            if any(p not in ch.sclosed for p in inside): t.reject('incomplete_evidence'); continue
            cands = set()
            for p1 in inside:
                if not ch.speaks(a, p1): continue
                for x in ch.spk[p1] - {a, b}:
                    if any(ch.speaks(x, p2) and ch.speaks(b, p2) for p2 in range(p1 + 1, lb['p'])): cands.add(x)
            if not cands: t.reject('no_bridge'); continue
            t.stage('raw_paths'); t.stage('complete_evidence')
            ex = {'chapter': ch.id, 'quotes': [la['quote'], lb['quote']], 'quote_pages': [la['p'], lb['p']], 'A': _name(ch, a),
                  'B': _name(ch, b), 'candidates': sorted(_name(ch, x) for x in cands), 'span': lb['p'] - la['p'], 'depth': 4}
            if len(cands) != 1 or cands & ch.w.generic or not cands <= ch.named: t.reject('bridge_not_unique_named', ex); continue
            x = next(iter(cands)); t.stage('unique_answer'); ex['answer'] = _name(ch, x)
            if ch.name_leak([la['quote'], lb['quote']], x): t.reject('answer_name_in_quote', ex); continue
            t.keep(ch, (a, b, x, la['p'], lb['p']), ex)


def constraint_assignment(ch, t, cap=2000):
    anchors = sorted({(l['p'], l['speaker']): l for l in ch.lines}.values(), key=lambda l: (l['p'], l['text_id']))
    names = sorted(ch.named)
    tried = 0
    for l1 in anchors:
        for l2 in anchors:
            if l1['p'] == l2['p']: continue
            p1, p2 = l1['p'], l2['p']
            if p1 not in ch.sclosed or p2 not in ch.sclosed or p2 not in ch.dclosed: continue
            sa = {c for c in ch.spk[p1] if c in ch.named} - {l1['speaker']}
            sb = {c for c in ch.drawn.get(p2, ()) if c in ch.named and ch.silent(c, p2)}
            if not sa or not sb: continue
            for a in sorted(sa):
                for b in sorted(sb - {a}):
                    for c in names:
                        if c in (a, b) or tried >= cap: continue
                        tried += 1; t.stage('anchors'); t.stage('raw_paths'); t.stage('complete_evidence')
                        trio = (a, b, c)
                        sols = [x for x in permutations(trio) if x[0] in sa and x[1] in sb]
                        ex = {'chapter': ch.id, 'quotes': [l1['quote'], l2['quote']], 'quote_pages': [p1, p2],
                              'names': sorted(_name(ch, x) for x in trio), 'span': abs(p2 - p1), 'depth': 4}
                        if len(sols) != 1: t.reject('assignment_not_unique', ex); continue
                        t.stage('unique_answer'); ex['answer'] = [_name(ch, x) for x in sols[0]]
                        drop1 = sum(1 for x in permutations(trio) if x[1] in sb)
                        drop2 = sum(1 for x in permutations(trio) if x[0] in sa)
                        if drop1 < 2 or drop2 < 2: t.reject('a_clue_is_unnecessary', ex); continue
                        if ch.name_leak([l1['quote'], l2['quote']], a) or ch.name_leak([l1['quote'], l2['quote']], b):
                            t.reject('answer_name_in_quote', ex); continue
                        t.keep(ch, (a, b, p1, p2), ex)  # the free third name multiplies one puzzle; count the clue core once


def state_transition_page(ch, t):
    """Redesign 2026-12-18: same chain as state_transition, answer = the page where A speaks again (not the gap)."""
    for a, ls in sorted(ch.by_speaker.items()):
        for l in ls:
            t.stage('anchors')
            f, ok = ch.first(l['p'], lambda p: ch.silent(a, p), ch.sclosed & ch.dclosed)
            if f is None: t.reject('never_silent_later' if ok else 'incomplete_evidence'); continue
            t.stage('raw_paths')
            g, ok = ch.first(f, lambda p: ch.speaks(a, p), ch.sclosed)
            if g is None: t.reject('never_speaks_after_silence' if ok else 'incomplete_evidence'); continue
            t.stage('complete_evidence'); t.stage('unique_answer')
            ex = {'chapter': ch.id, 'quote': l['quote'], 'quote_page': l['p'], 'A': _name(ch, a), 'silent_page': f,
                  'answer': g, 'span': g - l['p'], 'depth': 4}
            if ch.first(l['p'], lambda p: ch.speaks(a, p), ch.sclosed)[0] == g: t.reject('silence_adds_nothing', ex); continue
            if g == f + 1: ex['easy'] = 'answer_is_page_after_silence'
            t.keep(ch, (a, f, g), ex)


def temporal_bridge_rare(ch, t):
    """Redesign 2026-12-18: temporal_bridge without answers that are one of the chapter's two most-drawn named
    characters (a main-character guess solved almost all of them); one path per (A, B, X)."""
    freq = sorted((c for c in ch.named if c in ch.w.presence), key=lambda c: (-len(ch.w.presence[c]), c))[:2]
    sub = Tally()
    temporal_bridge(ch, sub)
    for s, n in sub.stages.items(): t.stages[s] += n
    for why, n in sub.rejects.items(): t.rejects[why] += n
    for (a, b, x, pa, pb), ex in sorted(sub.paths.items(), key=lambda kv: (-kv[1]['span'], stable(kv[1]))):
        if x in freq: t.reject('answer_is_main_character', ex); t.stages['necessary_steps'] -= 1; continue
        if (a, b, x) in t.paths: continue
        t.paths[(a, b, x)] = ex; t.chapters[ch.id] += 1; t.splits[ch.split] += 1


def run(bench_root, out, chapters=None, relational_store=None, relax_geometry=False):
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from comics_qa.tasks.graph.crl.rich_contract import load_optional
    from .story_names import overlay
    root = Path(bench_root).resolve()
    roots = [root / p for p in ('evidence/ckg/v1', 'evidence/name_visibility/v1', 'evidence/ckg3/v1')]
    rel = Path(relational_store or root / 'reports/benchmark1000/story_relational_v5').resolve()
    out = separate(out, roots + [root / 'core', rel])
    available = read(roots[0] / 'manifest.json')['config']['chapters']
    chosen = sorted(chapters or available)
    names_cfg = Path(__file__).resolve().parents[3] / 'configs/benchmark1000/display_names_v2.json'
    cfg = {**DEFAULTS, 'display_names': str(names_cfg)}
    tallies = {f: Tally() for f in FAMILIES}
    issues = _issues(root) if relax_geometry else None
    per_chapter = {}
    for cid in chosen:
        g, v, pins = load_world(roots[0], roots[1], cid); rich = load_optional(*roots, cid, pins); v = overlay(v, cfg)
        ch = Chapter(g, v, rich, issues)
        puzzles = []
        f = rel / 'chapters' / (cid + '.json')
        if f.exists(): puzzles = [i for i in json.loads(f.read_text())['payload']['items'] if i['family'] in ('clue_puzzle', 'clue_puzzle_line')]
        before = {k: len(t.paths) for k, t in tallies.items()}
        joint_speaker_switch(ch, tallies['joint_speaker_switch']); dynamic_clue(ch, tallies['dynamic_clue'], puzzles)
        state_transition(ch, tallies['state_transition']); derived_interval(ch, tallies['derived_interval'])
        temporal_bridge(ch, tallies['temporal_bridge']); constraint_assignment(ch, tallies['constraint_assignment'])
        state_transition_page(ch, tallies['state_transition_page']); temporal_bridge_rare(ch, tallies['temporal_bridge_rare'])
        per_chapter[cid] = {'split': ch.split, 'pages': ch.n, 'eligible_quotes': len(ch.lines),
                            'speaker_closed_pages': len(ch.sclosed), 'drawing_closed_pages': len(ch.dclosed),
                            'paths': {k: len(t.paths) - before[k] for k, t in tallies.items()}}
    report = {'schema': 'comics_qa.benchmark1000.graph_discovery.1', 'version': VERSION, 'chapters': len(chosen),
              'note': 'read-only inventory; no questions written; independent checking pending',
              'coverage_mode': 'relax_geometry (box_outside_image alone does not open a page)' if relax_geometry else 'strict (ckg1.1 policy)',
              'families': {k: t.summary() for k, t in tallies.items()}, 'per_chapter': per_chapter,
              'inputs': {'manifests_sha256': {str(p): digest(p / 'manifest.json') for p in roots + [rel]},
                         'display_names_sha256': digest(names_cfg), 'code_sha256': digest(Path(__file__))}}
    out.mkdir(parents=True, exist_ok=True)
    publish(out / 'report.json', json.loads(json.dumps(report, default=list)))
    return report
