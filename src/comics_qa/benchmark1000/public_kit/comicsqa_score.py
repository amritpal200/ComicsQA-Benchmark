#!/usr/bin/env python3
"""Official ComicsQA scorer. Standard library only.

Usage:
  python comicsqa_score.py --data <package>/data --predictions predictions.jsonl [--out scores.json]

predictions.jsonl: one JSON object per line, {"id": "<question id>", "prediction": "<the model's full reply>"}.
The answer is read from the last line starting with 'Final answer:' (case-insensitive); without one, the whole reply is
used. Missing predictions count as wrong. Scores are accuracy (0-100) per track, category, answer kind, split and tag.
Headline: the official track's average accuracy over content categories (each category weighs the same);
plain official accuracy is reported too.
Character names (v0.4, user decision 2026-12-04). Every name answer carries the name as the chapter writes it (`value`),
the human full name (`full_name`) and the forms written in the chapter (`written_forms`). Three numbers per answer:
- chapter score: share of the chapter-written name given (official: correct = 1);
- ground-truth score: share of the human full name given;
- unwritten name part: the reply gives a correct part of the name that the chapter never writes (memory, or missed OCR).
A part that is not unique to the character in the chapter (a shared surname) identifies nobody and scores 0.
Lists of characters ('Name all of them'): per-name scores summed and divided by (gold names + wrong extra names);
officially correct only with every chapter name complete and no extra name. Orders, one-letter-per-line tables and number
sets are officially exact too; an extra partial score is reported for them (`partial_other`). All of these are reported; `--details`
writes them per question.
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict

LETTERS = re.compile(r'(?<![A-Za-z])([A-D])(?![A-Za-z])')
INTS = re.compile(r'-?\d+')
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'


def norm(text):
    text = unicodedata.normalize('NFKC', str(text)).casefold().replace('’', "'")
    return ' '.join(re.sub(r"[^\w' ]+", ' ', text).split())


def extract(reply):
    reply = str(reply or '')
    found = re.findall(r'final answer\s*[:：]\s*(.+)', reply, flags=re.I)
    return (found[-1] if found else reply).strip().strip('"').strip()


FILLER = {'the', 'a', 'an', 'is', 'it', "it's", 'answer', 'character', 'named', 'name', 'his', 'her', 'mr', 'ms', 'mrs',
          'san', 'kun', 'chan', 'sama', 'senpai', 'sensei'}


def _words(text):
    return [w for w in norm(text).split() if sum(c.isalnum() for c in w) >= 2 or w.isdigit()]


def _chunks(text):
    parts = [re.sub(r'^(it is|it\'s|the answer is|they are|answer)\s+', '', norm(p)) for p in re.split(r',|;|/|\n|&|\band\b', text, flags=re.I)]
    parts = [p for p in parts if p]
    return [] if parts in (['none'], ['nobody'], ['no one']) else parts


def _one(chunk, value, full, accepted, written):
    """(ground-truth score, chapter score, unwritten part) of one reply chunk for one character, or None if the chunk
    does not identify this character (no accepted form inside, or too many other words)."""
    seq = ' ' + chunk + ' '
    if not any(' ' + norm(f) + ' ' in seq for f in accepted + [value, full] if f): return None
    words = set(chunk.split()); fw, cw = _words(full), _words(value)
    extra = [w for w in words - set(fw) if w not in FILLER]
    if len(extra) > 2: return None
    hit = words & set(fw)
    wr = {w for f in written for w in _words(f)} or set(cw)
    return len(hit) / len(fw), len(hit & set(cw)) / len(cw), bool(hit - wr)


def name_scores(kind, answer, reply):
    """{'ground_truth', 'chapter', 'unwritten_part'} for character and character_list answers, else None."""
    if kind not in ('character', 'character_list'): return None
    text = extract(reply)
    if kind == 'character':
        golds = [(answer['value'], answer.get('full_name') or answer['value'], list(answer.get('accepted_forms') or []),
                  list(answer.get('written_forms') or {}))]
    else:
        n = len(answer['value'])
        golds = list(zip(answer['value'], answer.get('full_names') or answer['value'], answer.get('accepted_forms') or [[]] * n,
                         [list(w) for w in answer.get('written_forms') or [{}] * n]))
    chunks = _chunks(text)
    if kind == 'character' and len(chunks) != 1: return {'ground_truth': 0.0, 'chapter': 0.0, 'unwritten_part': False}  # a list is no answer
    best, extra = [None] * len(golds), 0
    for c in chunks:
        hits = [(i, _one(c, *g)) for i, g in enumerate(golds)]
        hits = [(i, h) for i, h in hits if h is not None]
        if not hits: extra += 1; continue
        i, h = max(hits, key=lambda x: (x[1][1], x[1][0]))
        if best[i] is None or h[:2] > best[i][:2]: best[i] = h
    got = [b or (0.0, 0.0, False) for b in best]
    denom = len(golds) + (extra if kind == 'character_list' else 0)
    return {'ground_truth': sum(g[0] for g in got) / denom, 'chapter': sum(g[1] for g in got) / denom,
            'unwritten_part': any(g[2] for g in got)}


def partial(kind, answer, reply):
    """Extra partial score in [0, 1] for list answers (the chapter score); None for other kinds."""
    if kind != 'character_list': return None
    return name_scores(kind, answer, reply)['chapter']


def order_letters(text, n):
    """Letters of an ordering reply; questions with more than four items use letters beyond D."""
    text = text.upper() if len(text) <= 2 * n + 10 else text
    return LETTERS.findall(text) if n <= 4 else re.findall('(?<![A-Za-z])([A-%s])(?![A-Za-z])' % ALPHABET[n - 1], text)


def partial_other(kind, answer, reply):
    """Extra partial score in [0, 1], never official. order_letters: share of item pairs in the right order (a missing or
    repeated letter gets no credit); letters_per_line: share of lines with the right letter; set: shared / all numbers."""
    text, gold = extract(reply), answer['value']
    if kind == 'order_letters':
        got = order_letters(text, len(gold)); at = {x: got.index(x) for x in gold if got.count(x) == 1}
        pairs = [(a, b) for i, a in enumerate(gold) for b in gold[i + 1:]]
        return sum(a in at and b in at and at[a] < at[b] for a, b in pairs) / len(pairs)
    if kind == 'letters_per_line':
        got = LETTERS.findall(text.upper() if len(text) <= 2 * len(gold) + 10 else text)
        return sum(a == b for a, b in zip(got, gold)) / len(gold) if len(got) == len(gold) else 0.0
    if kind == 'set':
        got, want = {int(x) for x in INTS.findall(text)}, set(gold)
        return len(got & want) / len(got | want) if got | want else 1.0
    return None


def correct(kind, answer, reply):
    """True if the extracted reply matches the gold answer of this kind."""
    text = extract(reply); value = answer['value']
    if kind in ('character', 'character_list'):  # the whole name as the chapter writes it (every name, no extra one)
        return name_scores(kind, answer, reply)['chapter'] == 1
    if kind == 'choice':
        found = LETTERS.findall(text.upper() if len(text) <= 3 else text)
        return bool(found) and found[0] == value
    if kind == 'order_letters': return order_letters(text, len(value)) == list(value)
    if kind == 'letters_per_line':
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
    names = defaultdict(lambda: [0.0, 0.0, 0, 0]); details = []; other = defaultdict(lambda: [0.0, 0])
    for q in questions:
        a = gold[q['id']]
        ok = q['id'] in pred and correct(q['answer_kind'], a['answer'], pred[q['id']])
        part = partial(q['answer_kind'], a['answer'], pred.get(q['id'], ''))
        if part is not None:
            for k in ('all', 'track:' + q['track']): extra[k][0] += part; extra[k][1] += 1
        extra_part = partial_other(q['answer_kind'], a['answer'], pred.get(q['id'], ''))
        if extra_part is not None:
            k = q['answer_kind'] + '/' + ('official' if q['track'] == 'official' else q['track']); other[k][0] += extra_part; other[k][1] += 1
        ns = name_scores(q['answer_kind'], a['answer'], pred.get(q['id'], ''))
        if ns is not None:
            for k in ('all', 'track:' + q['track'], 'kind:' + q['answer_kind']):
                names[k][0] += ns['ground_truth']; names[k][1] += ns['chapter']; names[k][2] += ns['unwritten_part']; names[k][3] += 1
        details.append({'id': q['id'], 'answer_kind': q['answer_kind'], 'correct': bool(ok), **({} if ns is None else
                        {'chapter_score': round(ns['chapter'], 4), 'ground_truth_score': round(ns['ground_truth'], 4),
                         'unwritten_name_part': ns['unwritten_part']})})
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
            'extra_partial_character_list': {k: {'partial_score': round(100.0 * s / n, 2), 'total': n} for k, (s, n) in sorted(extra.items())},
            'extra_partial_other': {k: {'partial_score': round(100.0 * s / n, 2), 'total': n} for k, (s, n) in sorted(other.items())},
            'names': {k: {'ground_truth_score': round(100.0 * g / n, 2), 'chapter_score': round(100.0 * c / n, 2),
                          'unwritten_name_part': u, 'total': n} for k, (g, c, u, n) in sorted(names.items())},
            'details': details}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--data', required=True, help='directory with questions.jsonl and answers.jsonl')
    ap.add_argument('--predictions', required=True)
    ap.add_argument('--out')
    ap.add_argument('--details', help='write one line per question: correct, and for names chapter/ground-truth scores and unwritten name part')
    args = ap.parse_args(argv)
    result = score(read_jsonl(args.data.rstrip('/') + '/questions.jsonl'), read_jsonl(args.data.rstrip('/') + '/answers.jsonl'),
                   read_jsonl(args.predictions))
    details = result.pop('details')
    if args.details:
        with open(args.details, 'w', encoding='utf-8') as f: f.write(''.join(json.dumps(d) + '\n' for d in details))
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f: json.dump(result, f, indent=1)
    print('Official score (average over categories): %s' % result['headline_official_category_average'])
    print('Official accuracy (all questions): %s  (missing predictions: %d)' % (result['headline_official_accuracy'], result['missing_predictions']))
    for k, v in result['scores'].items():
        print('%-55s %6.2f  (%d/%d)' % (k, v['accuracy'], v['correct'], v['total']))
    for k, v in result['names'].items():
        print('%-55s chapter %6.2f  ground truth %6.2f  unwritten part %d  (%d)' % ('names / ' + k, v['chapter_score'], v['ground_truth_score'], v['unwritten_name_part'], v['total']))
    for k, v in result['extra_partial_character_list'].items():
        print('%-55s %6.2f  (%d questions; extra, not official)' % ('partial score, lists of names / ' + k, v['partial_score'], v['total']))
    for k, v in result['extra_partial_other'].items():
        print('%-55s %6.2f  (%d questions; extra, not official)' % ('partial score, ' + k, v['partial_score'], v['total']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
