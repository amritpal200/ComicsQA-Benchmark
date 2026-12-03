"""Multi-answer story families (story_sets.1; user decision 2026-12-03): "name all of them", open answers.

- partner_set: 'Someone says "<quote>". Which other named characters are drawn on the same page as this line? Name all
  of them.' One question per page. The page must have closed character/name coverage, no unnamed people, every drawn
  character with a usable name, the speaker drawn, and at least two other characters.
- shared_set: 'Which named characters are drawn both on the page where someone says "<a>" and on the page where someone
  says "<b>"? Name all of them.' Pages at least 3 apart, closed coverage on both, unnamed people on at most one of the
  two pages (two unnamed people cannot be told apart as the same person), at least two shared characters, all with
  usable names, and each page alone must not give the answer (each has another named character that is not shared).
No answer name may be written inside a quoted line. Answers are scored exactly (all names, no extra) officially; a
partial score is reported next to it (official scorer).

At most `per_family` questions per chapter, hardest first: more names to find, more other characters drawn on the pages
(distractors), and pages further apart; the same answer set at most twice per chapter (otherwise the same group of
characters repeats). New questions carry `addition` = {batch, kind} so they can be selected later.
Old families and stores are unchanged.
"""
from collections import Counter, defaultdict
from .story_families import World, key, make, names_in

VERSION = 'story_sets.1'
ADDITION = {'batch': '2026-12', 'kind': 'multi_answer'}
FORMS = {'partner_set': 'open_list', 'shared_set': 'open_list'}
CLOSED_PRESENCE = ('char_boxes', 'names')


def _answer(w, ids):
    ids = sorted(ids, key=lambda c: (w.names[c], c))
    return {'type': 'character_set', 'value': [w.names[c] for c in ids], 'identity_ids': ids,
            'accepted_forms': [sorted(w.vis[c]['verified_forms']) for c in ids]}


def _forms(w, ids):
    return [f for c in ids for f in w.forms(c)]


def partner_set(w, lines, cfg):
    candidates = []
    by_page = defaultdict(list)
    for l in sorted(lines, key=lambda l: key(cfg['seed'], 'ps', l['text_id'])): by_page[l['page_id']].append(l)
    for page, ls in by_page.items():
        drawn = w.on_page_ids[page]
        if not w.closed(page, CLOSED_PRESENCE) or drawn & w.generic: continue
        for l in ls:
            s = l['speaker']
            others = drawn - {s}
            if s is None or s not in drawn or len(others) < 2 or any(c not in w.names for c in others): continue
            if len({w.names[c] for c in others}) != len(others) or names_in(l['quote'], _forms(w, others)): continue
            candidates.append((l, others)); break
    candidates.sort(key=lambda x: (-len(x[1]), key(cfg['seed'], 'ps-order', x[0]['text_id'])))
    items, answers = [], Counter()
    for l, others in candidates:
        if len(items) >= cfg['per_family']: break
        if answers[frozenset(others)] >= 2: continue  # the same answer set at most twice per chapter
        answers[frozenset(others)] += 1
        question = ('Someone says "' + l['quote'] + '". Which other named characters are drawn on the same page as this '
                    'line? Name all of them.')
        evidence = {'lines': [l], 'answer_pages': [l['page_id']]}
        items.append(make(w, 'partner_set', question, [], _answer(w, others), 'character_set', 'direct', evidence,
                          [l['page_id']], 2, None))
    return items


def shared_set(w, lines, cfg):
    by_page = defaultdict(list)
    for l in sorted(lines, key=lambda l: key(cfg['seed'], 'ss', l['text_id'])): by_page[l['page_id']].append(l)
    pages = sorted((p for p in by_page if w.closed(p, CLOSED_PRESENCE)), key=w.pos.get)
    candidates = []
    for i, a in enumerate(pages):
        for b in pages[i + 1:]:
            if w.pos[b] - w.pos[a] < 3: continue
            A, B = w.on_page_ids[a], w.on_page_ids[b]
            if A & w.generic and B & w.generic: continue
            shared = (A & B) - w.generic
            if len(shared) < 2 or any(c not in w.names for c in shared) or len({w.names[c] for c in shared}) != len(shared): continue
            if not (A - shared - w.generic) or not (B - shared - w.generic): continue
            la = next((l for l in by_page[a] if not names_in(l['quote'], _forms(w, shared))), None)
            lb = next((l for l in by_page[b] if not names_in(l['quote'], _forms(w, shared))), None)
            if la is None or lb is None: continue
            distractors = len((A | B) - shared - w.generic)
            candidates.append(((-len(shared), -distractors, -(w.pos[b] - w.pos[a]), key(cfg['seed'], 'ss-o', a, b)), la, lb, shared))
    candidates.sort(key=lambda x: x[0])
    items, used, answers = [], Counter(), Counter()
    for _, la, lb, shared in candidates:
        if len(items) >= cfg['per_family']: break
        # spread over the chapter: each page at most twice, the same answer set at most twice
        if used[la['page_id']] >= 2 or used[lb['page_id']] >= 2 or answers[frozenset(shared)] >= 2: continue
        used[la['page_id']] += 1; used[lb['page_id']] += 1; answers[frozenset(shared)] += 1
        question = ('Which named characters are drawn both on the page where someone says "' + la['quote'] +
                    '" and on the page where someone says "' + lb['quote'] + '"? Name all of them.')
        evidence = {'lines': [la, lb], 'answer_pages': [la['page_id'], lb['page_id']]}
        items.append(make(w, 'shared_set', question, [], _answer(w, shared), 'character_set', 'compare', evidence,
                          [la['page_id'], lb['page_id']], 3, None))
    return items


def chapter(g, v, rich, cfg):
    from .story_check import check
    w = World(g, v, rich); lines = [l for l in w.lines(cfg) if l['speaker']]
    items = partner_set(w, lines, cfg) + shared_set(w, lines, cfg)
    kept, rejected = [], []
    for item in items:
        item['version'] = VERSION; item['question_form'] = FORMS[item['family']]; item['addition'] = dict(ADDITION)
        r = check(item, g, v, rich, cfg)
        (kept if r['verified'] else rejected).append(item if r['verified'] else {'item_id': item['item_id'], 'errors': r['errors']})
    return {'chapter_id': g['chapter_id'], 'eligible_lines': len(lines), 'items': kept, 'rejected': rejected,
            'counts': dict(Counter(i['family'] for i in kept))}


def run(bench_root, out, chapters=None, overrides=None):
    from .story_families import DEFAULTS, run as story_run
    return story_run(bench_root, out, chapters, {**DEFAULTS, **(overrides or {})}, chapter_fn=chapter, version=VERSION)
