"""Natural wording for the older rule-like questions (natural_rewrite.1; plan P3, user condition 2026-12-04: the answers must be
correct and verified). Sources: the search/chain/branch questions of pool_v1, branch_v1_admission and contrast_v1.

Each new record asks what the old program computed, in plain sentences, and names the record it replaces (`replaces`). The
answer is NOT trusted: natural_rewrite_check reads only the new sentence and recomputes the answer from the human annotations.
A question whose recomputed answer differs from the old one is not written; it is listed in `items.json` -> `removed`.
'Does the first person speak before the second?' was 'yes' in every source question, so every other one swaps the two people
(new answer 'no', recomputed like all others; `answer_changed`). Stores are page stores (page_families load / recheck).
"""
import re
from collections import Counter, defaultdict
from pathlib import Path
from .io import digest, publish, read, separate, stable
from .page_families import ITEM, STORE

VERSION = 'natural_rewrite.1'
ORD = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth'}
RNG = r'(?:Use only pages (?P<a>\d+) through (?P<b>\d+), inclusive, for the following search|Search only the inclusive range from page (?P<a2>\d+) to page (?P<b2>\d+))\. '
ONE = r'Identify the speaker of the text "(?P<q>.*)" on page (?P<p>\d+)\. ' + RNG
TWO = r'Identify the speakers of the texts "(?P<q>.*)" on page (?P<p>\d+) and "(?P<r>.*)" on page (?P<s>\d+), respectively\. ' + RNG
OLD = [('last_drawn_page', ONE + r'On which page in this range is this person drawn for the last time\?'),
       ('texts_on_first_page', ONE + r'Find this person.s first speaking page in this range\. How many dialogue text regions belong to this person on that page\?'),
       ('nth_speaking_page', ONE + r'Start immediately before this range and follow the current person to their next speaking page (?P<k>two|three) times\. Keep following the same person\. .*'),
       ('switch_next_page', ONE + r'Start immediately before this range and follow the current person to their next speaking page two times\. After each step except the last, switch to the only different character drawn on the page just found\. .*'),
       ('next_speaking_page', r'After page (?P<p>\d+), on which page does the speaker of the text "(?P<q>.*)" on that page next speak\?'),
       ('who_speaks_first', TWO + r'Does the first person.s first speaking page in this range precede the second person.s first speaking page\?'),
       ('pages_between_first', TWO + r'Find each person.s first speaking page in this range\. How many pages lie strictly between those two pages\?'),
       ('pages_both_drawn', TWO + r'List all pages in this range on which both people are drawn\.'),
       ('two_nth_pages', TWO + r'Keep the first and second person.s searches separate\. (?P<c>Condition one: .*) After both searches finish, give the two distinct final page positions in increasing chapter order\.')]
HEAD1 = 'On page {p}, someone says "{q}". '
HEAD2 = 'On page {p}, someone says "{q}" (the first speaker). On page {s}, someone says "{r}" (the second speaker). '
NEW = {'last_drawn_page': HEAD1 + 'On which page from page {a} to page {b}, both included, is this speaker drawn for the last time?',
       'texts_on_first_page': HEAD1 + 'Find the first page from page {a} to page {b}, both included, where this speaker speaks. How many separate pieces of text does this speaker say on that page?',
       'nth_speaking_page': HEAD1 + 'Look at the pages from page {a} to page {b}, both included, where this speaker speaks. Which page is the {k} one?',
       'switch_next_page': HEAD1 + 'Find the first page from page {a} to page {b}, both included, where this speaker speaks. Exactly one other character is drawn on that page. On which later page does that other character speak next?',
       'next_speaking_page': HEAD1 + 'On which later page does this speaker speak next?',
       'who_speaks_first': HEAD2 + 'Look at the pages from page {a} to page {b}, both included. Does the first speaker speak on an earlier page than the second speaker?',
       'pages_between_first': HEAD2 + 'From page {a} to page {b}, both included, find the first page where the first speaker speaks and the first page where the second speaker speaks. How many pages lie strictly between those two pages?',
       'pages_both_drawn': HEAD2 + 'On which pages from page {a} to page {b}, both included, are both of these speakers drawn? Give all of these page numbers.',
       'two_nth_pages': HEAD2 + 'Look only at the pages from page {a} to page {b}, both included. Find the {k} page where the first speaker speaks and the {j} page where the second speaker speaks. Give these two page numbers in increasing order.'}
FMT = {'last_drawn_page': ('page', 'page'), 'texts_on_first_page': ('int', 'count'), 'nth_speaking_page': ('page', 'page'), 'switch_next_page': ('page', 'page'),
       'next_speaking_page': ('page', 'page'), 'who_speaks_first': ('bool', 'yes_no'), 'pages_between_first': ('int', 'count'), 'pages_both_drawn': ('set', 'set'),
       'two_nth_pages': ('sequence', 'sequence')}


def parse(question):
    for fam, rx in OLD:
        m = re.fullmatch(rx, question, re.S)
        if not m: continue
        d = {k: v for k, v in m.groupdict().items() if v is not None}
        d['a'], d['b'] = d.pop('a2', d.get('a')), d.pop('b2', d.get('b'))
        if fam == 'nth_speaking_page': d['k'] = {'two': 'second', 'three': 'third'}[d['k']]
        if fam == 'two_nth_pages':
            steps = re.findall(r'for the (first|second) person, start', d.pop('c'))
            if steps != sorted(steps): return None, None
            d['k'], d['j'] = ORD.get(steps.count('first')), ORD.get(steps.count('second'))
            if None in (d['k'], d['j']): return None, None
        return fam, d
    return None, None


def rewrite(item, g, swap):
    fam, d = parse(item['question'])
    if fam is None: return None
    value = item['answer']['value']; changed = False
    if fam == 'who_speaks_first' and swap: d['q'], d['r'], d['p'], d['s'], value, changed = d['r'], d['q'], d['s'], d['p'], not value, True
    question = NEW[fam].format(**d); kind, fmt = FMT[fam]
    core = {'family': fam, 'chapter_id': item['chapter_id'], 'question': question, 'answer': {'type': kind, 'value': value}}
    return {'schema': ITEM, 'version': VERSION, 'item_id': 'page:' + stable(core), **core, 'split': item['split'], 'options': [], 'answer_format': fmt,
            'evidence': {}, 'addition': {'batch': '2026-12-p3', 'kind': 'natural_rewrite'}, 'question_form': 'page_reference', 'replaces': item['item_id'],
            'fix': {'version': VERSION, 'old_question': item['question'], 'answer_changed': changed}, 'reasoning_structure': item['reasoning_structure'],
            'complexity': {'necessary_pages': [], 'meaningful_hops': (item.get('complexity') or {}).get('meaningful_hops'), 'story_hops': None},
            'verification': {'proof': 'natural_rewrite_checked', 'human': 'pending', 'release': 'pending'}}


def deeper(new, g, rich, cfg, solve):
    """Bias check 2026-12-23: 'on which later page does this speaker speak next?' was the very next page in 14 of 15 cases. Ask
    for the second or third such page of the following ten pages instead, when that page is not simply p + 2 or p + 3."""
    m = re.fullmatch(r'On page (\d+), someone says "(.*)"\. On which later page does this speaker speak next\?', new['question'], re.S)
    p = int(m[1]); last = min(p + 10, len(g['page_ids'])); best = None
    for k in (3, 2):
        q = NEW['nth_speaking_page'].format(p=p, q=m[2], a=p + 1, b=last, k=ORD[k])
        r = solve({'family': 'nth_speaking_page', 'question': q}, g, rich, cfg)
        if not r['errors'] and r['value'] != p + k: best = (q, r['value']); break
    if best is None: return new
    core = {'family': 'nth_speaking_page', 'chapter_id': new['chapter_id'], 'question': best[0], 'answer': {'type': 'page', 'value': best[1]}}
    return {**new, **core, 'item_id': 'page:' + stable(core), 'fix': {**new['fix'], 'answer_changed': True, 'reason': 'answer_was_next_page'}}


def run(bench_root, out, sources):
    """sources: [(store, proofs report, kind)] as in the release plan (kinds 'pool' and 'proof')."""
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from comics_qa.tasks.graph.crl.rich_contract import load_optional
    from .natural_rewrite_check import solve
    from .release import _proof_items
    from .story_deep import relax_config
    cfg = {'coverage_relax': relax_config(bench_root)}
    root = Path(bench_root).resolve(); roots = [root / p for p in ('evidence/ckg/v1', 'evidence/name_visibility/v1', 'evidence/ckg3/v1')]
    out = separate(out, roots + [root / 'core'] + [Path(s[0]) for s in sources])
    todo, pins_src = defaultdict(list), []
    for store, proofs, kind in sources:
        items, ok, _ = _proof_items(store, proofs, kind)
        pins_src.append({'store': str(store), 'manifest_sha256': digest(Path(store) / 'manifest.json'), 'proofs_sha256': digest(proofs)})
        for i in items:
            if i['item_id'] in ok and parse(i['question'])[0]: todo[i['chapter_id']].append(i)
    items, removed, seen, n_first = [], [], {}, 0
    for cid in sorted(todo):
        g, v, pins = load_world(roots[0], roots[1], cid); rich = load_optional(*roots, cid, pins)
        for old in sorted(todo[cid], key=lambda i: i['item_id']):
            swap = False
            if parse(old['question'])[0] == 'who_speaks_first': swap = n_first % 2 == 1; n_first += 1
            new = rewrite(old, g, swap)
            r = solve(new, g, rich, cfg)
            if new['family'] == 'next_speaking_page' and not r['errors'] and r['value'] == new['answer']['value'] == int(re.match(r'On page (\d+)', new['question'])[1]) + 1:
                new = deeper(new, g, rich, cfg, solve); r = solve(new, g, rich, cfg)
            if r['errors'] or r['value'] != new['answer']['value']:
                removed.append({'item_id': old['item_id'], 'family': new['family'], 'old_question': old['question'], 'old_answer': old['answer']['value'],
                                'new_question': new['question'], 'recomputed': r['value'], 'errors': r['errors'], 'reason': 'not_reproduced'}); continue
            new['complexity']['necessary_pages'] = r['pages']
            if new['question'] in seen: removed.append({'item_id': old['item_id'], 'family': new['family'], 'reason': 'same_question_as:' + seen[new['question']]}); continue
            seen[new['question']] = new['item_id']; items.append(new)
    config = {'schema': STORE, 'version': VERSION, 'settings': cfg, 'sources': pins_src,
              'source_manifests_sha256': {str(p): digest(p / 'manifest.json') for p in roots},
              'code_sha256': {p.name: digest(p) for p in Path(__file__).parent.glob('natural_rewrite*.py')}}
    out.mkdir(parents=True, exist_ok=True)
    publish(out / 'config.json', config); publish(out / 'items.json', {'schema': STORE, 'items': items, 'removed': removed})
    report = {'schema': STORE, 'version': VERSION, 'items': len(items), 'rejected': len(removed), 'families': dict(sorted(Counter(i['family'] for i in items).items())),
              'removed': dict(Counter(r['reason'].split(':')[0] for r in removed)), 'answers_changed': sum(i['fix']['answer_changed'] for i in items)}
    publish(out / 'report.json', report)
    publish(out / 'manifest.json', {'schema': STORE, 'config_sha256': stable(config), 'release_status': 'not_approved',
                                    'outputs_sha256': {n: digest(out / n) for n in ('config.json', 'items.json', 'report.json')}})
    return report
