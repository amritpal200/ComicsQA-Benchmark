#!/usr/bin/env python3
"""Official ComicsQA scorer. Standard library only.

Usage:
  python comicsqa_score.py --data <package>/data --predictions predictions.jsonl [--out scores.json]

predictions.jsonl: one JSON object per line, {"id": "<question id>", "prediction": "<the model's full reply>"}.
The answer is read from the last line starting with 'Final answer:' (case-insensitive); without one, the whole reply is
used. Missing predictions count as wrong. Scores are accuracy (0-100) per track, category, answer kind, split and tag.
Headline: the official track's average accuracy over content categories (each category weighs the same);
plain official accuracy is reported too.
Lists of characters ('Name all of them'): officially correct only with every name and no extra name. A partial score
(names found / (gold names + wrong extra names), i.e. the overlap of the two sets) is reported next to it as extra
information; it never enters the official numbers.
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict

LETTERS = re.compile(r'(?<![A-Za-z])([A-D])(?![A-Za-z])')
INTS = re.compile(r'-?\d+')


def norm(text):
    text = unicodedata.normalize('NFKC', str(text)).casefold().replace('’', "'")
    return ' '.join(re.sub(r"[^\w' ]+", ' ', text).split())


def extract(reply):
    reply = str(reply or '')
    found = re.findall(r'final answer\s*[:：]\s*(.+)', reply, flags=re.I)
    return (found[-1] if found else reply).strip().strip('"').strip()


def _name_hits(answer, text):
    """(gold names matched, wrong extra names) for a list-of-characters reply."""
    parts = [norm(p) for p in re.split(r',|;|/|\n|&|\band\b', text, flags=re.I)]
    parts = [re.sub(r'^(it is|it\'s|the answer is|they are)\s+', '', p) for p in parts if p]
    if not parts or parts in (['none'], ['nobody'], ['no one']): return set(), 0
    forms = [({norm(f) for f in fs} | {norm(v)}, norm(v)) for v, fs in zip(answer['value'], answer.get('accepted_forms') or [[]] * len(answer['value']))]
    found, wrong = set(), 0
    for p in parts:
        hit = [i for i, (fs, full) in enumerate(forms) if p in fs or ((' ' + full + ' ') in (' ' + p + ' ') and len(p.split()) <= len(full.split()) + 2)]
        if hit: found.add(hit[0])
        else: wrong += 1
    return found, wrong


def partial(kind, answer, reply):
    """Extra (non-official) partial score in [0, 1] for list answers; None for other kinds."""
    if kind != 'character_list': return None
    found, wrong = _name_hits(answer, extract(reply))
    return len(found) / (len(answer['value']) + wrong)


def correct(kind, answer, reply):
    """True if the extracted reply matches the gold answer of this kind."""
    text = extract(reply); value = answer['value']
    if kind == 'character':
        pred = norm(re.sub(r'^(it is|it\'s|the answer is)\s+', '', text, flags=re.I))
        forms = {norm(f) for f in answer.get('accepted_forms') or [value]}
        # exact accepted form, or the full name inside a short reply ("Rin Okumura." / "the boy Rin Okumura"); a list of names fails
        full = norm(value)
        return pred in forms or ((' ' + full + ' ') in (' ' + pred + ' ') and len(pred.split()) <= len(full.split()) + 2)
    if kind == 'character_list':
        found, wrong = _name_hits(answer, text)
        return wrong == 0 and len(found) == len(value)
    if kind == 'choice':
        found = LETTERS.findall(text.upper() if len(text) <= 3 else text)
        return bool(found) and found[0] == value
    if kind in ('order_letters', 'letters_per_line'):
        return LETTERS.findall(text.upper() if len(text) <= 2 * len(value) + 10 else text) == list(value)
    if kind == 'order_numbers':
        return [int(x) for x in INTS.findall(text)] == list(value)
    if kind == 'set':
        nums = [int(x) for x in INTS.findall(text)]
        return sorted(set(nums)) == sorted(set(value)) and (bool(nums) or norm(text) in ('none', 'no', '0'))
    if kind in ('count', 'page'):
        nums = INTS.findall(text)
        return bool(nums) and int(nums[0]) == value
    if kind == 'comparison':
        words = norm(text).split()
        alias = {'more': 'more', 'greater': 'more', 'fewer': 'fewer', 'less': 'fewer', 'same': 'same', 'equal': 'same'}
        hits = [alias[w] for w in words if w in alias]
        return bool(hits) and hits[0] == value
    if kind == 'yes_no':
        hits = [w for w in norm(text).split() if w in ('yes', 'no')]
        return bool(hits) and hits[0] == value
    if kind == 'line':
        p, g = norm(text), norm(value)
        return p == g or (bool(p) and (p in g or g in p) and min(len(p), len(g)) >= 0.8 * max(len(p), len(g)))
    raise ValueError('Unknown answer kind: ' + kind)


def read_jsonl(path):
    with open(path, encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


def score(questions, answers, predictions):
    gold = {a['id']: a for a in answers}
    pred = {}
    for p in predictions:
        if p.get('id') in pred: raise ValueError('Duplicate prediction for ' + str(p.get('id')))
        pred[p.get('id')] = p.get('prediction')
    unknown = set(pred) - set(gold)
    groups = defaultdict(lambda: [0, 0]); extra = defaultdict(lambda: [0.0, 0])
    for q in questions:
        a = gold[q['id']]
        ok = q['id'] in pred and correct(q['answer_kind'], a['answer'], pred[q['id']])
        part = partial(q['answer_kind'], a['answer'], pred.get(q['id'], ''))
        if part is not None:
            for k in ('all', 'track:' + q['track']): extra[k][0] += part; extra[k][1] += 1
        keys = ['all', 'track:' + q['track']]
        if q['track'] == 'official':
            keys += ['official/category:' + q['category'], 'official/kind:' + q['answer_kind'], 'official/split:' + q['split']]
            keys += ['official/tag:' + t for t in q.get('tags', [])]
            if q.get('needs_human_verification'): keys.append('official/needs_human_verification')
        for k in keys:
            groups[k][0] += ok; groups[k][1] += 1
    table = {k: {'accuracy': round(100.0 * c / n, 2), 'correct': c, 'total': n} for k, (c, n) in sorted(groups.items())}
    cats = [v['accuracy'] for k, v in table.items() if k.startswith('official/category:')]
    return {'headline_official_category_average': round(sum(cats) / len(cats), 2) if cats else None,
            'headline_official_accuracy': table.get('track:official', {}).get('accuracy'),
            'missing_predictions': sum(q['id'] not in pred for q in questions),
            'unknown_prediction_ids': len(unknown), 'scores': table,
            'extra_partial_character_list': {k: {'partial_score': round(100.0 * s / n, 2), 'total': n} for k, (s, n) in sorted(extra.items())}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--data', required=True, help='directory with questions.jsonl and answers.jsonl')
    ap.add_argument('--predictions', required=True)
    ap.add_argument('--out')
    args = ap.parse_args(argv)
    result = score(read_jsonl(args.data.rstrip('/') + '/questions.jsonl'), read_jsonl(args.data.rstrip('/') + '/answers.jsonl'),
                   read_jsonl(args.predictions))
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f: json.dump(result, f, indent=1)
    print('Official score (average over categories): %s' % result['headline_official_category_average'])
    print('Official accuracy (all questions): %s  (missing predictions: %d)' % (result['headline_official_accuracy'], result['missing_predictions']))
    for k, v in result['scores'].items():
        print('%-55s %6.2f  (%d/%d)' % (k, v['accuracy'], v['correct'], v['total']))
    for k, v in result['extra_partial_character_list'].items():
        print('%-55s %6.2f  (%d questions; extra, not official)' % ('partial score, lists of names / ' + k, v['partial_score'], v['total']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
