"""Shortcut and bias checks of a built release (plan P4). Read-only, CPU, no model.

Each baseline answers from the question text and simple statistics, never from the pages, and is scored with the official
scorer. A type is flagged when a baseline scores clearly above guessing (`margin` points above chance, at least `min_n`
questions). Baselines:
- common_answer:   the most frequent answer of this type in all OTHER chapters (so it is never fitted on the question itself);
- main_character:  the chapter's most-drawn character (for options: the option drawn on most pages);
- longest_option / shortest_option / option_in_question (an option's text is already in the question);
- next_page:       the page right after the last single page named in the question;
- first_in_range / last_in_range: first / last page of the page range in the question;
- as_shown:        keep the shown order (orders, one letter per line: all 'A').
Chance is 1/4 for four options, 1/2 for yes/no and more/fewer, 1/n! for orders, and for other kinds the share of the most common answer over the whole type
(a constant guess), so only structure beyond a constant is flagged there; `constant` is reported separately for every type.
"""
import importlib.util
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from .io import digest, publish
from .public import kind

RANGE = re.compile(r'pages? (\d+) (?:to|through) (?:page )?(\d+)')


def _scorer():
    spec = importlib.util.spec_from_file_location('comicsqa_score', Path(__file__).parent / 'public_kit/comicsqa_score.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def _reply(k, value):
    return 'Final answer: ' + (', '.join(str(x) for x in value) if isinstance(value, list) else str(value))


def drawn_pages(bench_root, chapter_id, names_path):
    """Displayed name -> number of pages the character is drawn on."""
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from .release import _names
    root = Path(bench_root)
    g, _, _ = load_world(root / 'evidence/ckg/v1', root / 'evidence/name_visibility/v1', chapter_id)
    pages = defaultdict(set)
    for f in g['facts']:
        if f['rel'] == 'present' and f['answer_eligible'] and f['origin'] in ('H', 'V'): pages[f['args'][0]].add(f['args'][1])
    return {m[0]: len(pages[i]) for i, m in _names(str(bench_root), chapter_id, str(names_path)).items() if m[0]}


def guesses(row, k, common, drawn):
    q, opts = row['question'], row['options']
    stem = q.split(' Choose one: ')[0]; bare = re.sub(r'"[^"]*"', '""', stem)
    out = {'common_answer': common} if common is not None else {}
    if k == 'choice':
        out['longest_option'] = max(opts, key=lambda o: len(o['text']))['letter']; out['shortest_option'] = min(opts, key=lambda o: len(o['text']))['letter']
        inside = [o['letter'] for o in opts if o['text'].strip('"').lower() in stem.lower()]
        if len(inside) == 1: out['option_in_question'] = inside[0]
        if any(o['text'] in drawn for o in opts): out['main_character'] = max(opts, key=lambda o: drawn.get(o['text'], -1))['letter']
    if k == 'character' and drawn: out['main_character'] = max(sorted(drawn), key=drawn.get)
    if k == 'character_list' and drawn: out['main_character'] = sorted(drawn, key=lambda n: (-drawn[n], n))[:2]
    if k == 'order_letters': out['as_shown'] = sorted(row['answer']['value'])
    if k == 'letters_per_line': out['as_shown'] = ['A'] * len(row['answer']['value'])
    if k == 'page':
        single = re.findall(r'page (\d+)', RANGE.sub('', bare)); rng = RANGE.search(bare)
        if single: out['next_page'] = int(single[-1]) + 1
        if rng: out['first_in_range'], out['last_in_range'] = int(rng.group(1)), int(rng.group(2))
    return out


def build(release, bench_root, names_path, out, margin=15.0, min_n=20):
    S = _scorer(); release = Path(release)
    rows = [json.loads(l) for l in (release / 'items.jsonl').read_text().splitlines()]
    drawn = {c: drawn_pages(bench_root, c, names_path) for c in sorted({r['chapter_id'] for r in rows})}
    groups = defaultdict(list)
    for r in rows: groups[(r['track'], r['family'], kind(r['answer']))].append(r)
    table = []
    for (track, fam, k), rs in sorted(groups.items()):
        key = lambda r: json.dumps(r['answer']['value'], ensure_ascii=False)
        total, per = Counter(map(key, rs)), defaultdict(Counter)
        for r in rs: per[r['chapter_id']][key(r)] += 1
        hits, tried = Counter(), Counter()
        for r in rs:
            rest = total - per[r['chapter_id']]
            common = json.loads(max(sorted(rest), key=rest.get)) if rest else None
            for name, value in guesses(r, k, common, drawn[r['chapter_id']]).items():
                tried[name] += 1; hits[name] += bool(S.correct(k, r['answer'], _reply(k, value)))
        n = len(rs); constant = 100.0 * total.most_common(1)[0][1] / n
        chance = 25.0 if k == 'choice' else 50.0 if k in ('comparison', 'yes_no') else 100.0 / math.factorial(len(rs[0]['answer']['value'])) if k == 'order_letters' else constant
        scores = {b: round(100.0 * hits[b] / n, 1) for b in tried}
        best = max(sorted(scores), key=scores.get) if scores else None
        table.append({'track': track, 'family': fam, 'kind': k, 'n': n, 'constant': round(constant, 1), 'top_answer': json.loads(total.most_common(1)[0][0]),
                      'distinct_answers': len(total), 'chance': round(chance, 1), 'baselines': scores, 'best': best,
                      'flag': bool(best and n >= min_n and scores[best] - chance >= margin) or bool(n >= min_n and k != 'choice' and constant >= (65 if k in ('comparison', 'yes_no') else 50))})
    letters = Counter(r['answer']['value'] for r in rows if kind(r['answer']) == 'choice')
    def overall(name):
        num = sum(t['baselines'].get(name, 0) * t['n'] for t in table if t['track'] == 'official'); den = sum(t['n'] for t in table if t['track'] == 'official')
        return round(num / den, 2)
    best_all = sum(max([t['constant']] + list(t['baselines'].values())) * t['n'] for t in table if t['track'] == 'official') / sum(t['n'] for t in table if t['track'] == 'official')
    report = {'schema': 'comics_qa.benchmark.bias_report.1', 'release_items_sha256': digest(release / 'items.jsonl'), 'items': len(rows), 'margin': margin, 'min_n': min_n,
              'choice_letters': dict(sorted(letters.items())), 'official_accuracy_of': {b: overall(b) for b in ('common_answer', 'main_character', 'longest_option', 'next_page')},
              'official_accuracy_best_baseline_per_type': round(best_all, 2), 'flagged': [t['family'] for t in table if t['flag']], 'types': table}
    out = Path(out); out.mkdir(parents=True, exist_ok=True); publish(out / 'report.json', report); (out / 'report.md').write_text(markdown(report))
    return report


def markdown(r):
    L = ['# Shortcut and bias report', '', f"{r['items']} questions. Every number is an accuracy in percent, scored with the official scorer, for a cheat that never looks at the comic.", '',
         f"- Best cheat chosen separately for every question type: **{r['official_accuracy_best_baseline_per_type']}** on the official questions.",
         *(f'- `{k}` on all official questions: {v}' for k, v in r['official_accuracy_of'].items()),
         f"- Correct letters of multiple-choice questions: {r['choice_letters']}", '',
         f"Flagged = a cheat is at least {r['margin']:.0f} points above guessing, or one fixed answer is right in half of the questions (types with {r['min_n']}+ questions).", '',
         '| Type | Track | Answer | n | Different answers | Always the same answer | Guessing | Best cheat | Its score | Flag |', '|---|---|---|---:|---:|---:|---:|---|---:|---|']
    for t in sorted(r['types'], key=lambda t: (not t['flag'], t['track'] != 'official', t['family'])):
        L.append(f"| {t['family']} | {t['track']} | {t['kind']} | {t['n']} | {t['distinct_answers']} | {t['constant']} | {t['chance']} | {t['best'] or '-'} | {t['baselines'].get(t['best'], '-')} | {'**yes**' if t['flag'] else ''} |")
    return '\n'.join(L) + '\n'
