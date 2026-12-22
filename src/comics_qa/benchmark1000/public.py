"""Public benchmark package (step 2): everything an outside user needs to evaluate a model on ComicsQA.

From a built release (build-release) it writes:
  <out>/README.md                 benchmark card (generated statistics)
  <out>/data/questions.jsonl      questions with metadata and the ready prompt text, no answers
  <out>/data/answers.jsonl        answers (kept separate so they can be withheld later)
  <out>/data/chapters.jsonl       per chapter: series, title, reading direction, and every page in order with its PopManga
                                  test image path, split and image sha256 (images are not redistributed)
  <out>/prompts.json              prompt templates
  <out>/comicsqa_score.py         official scorer (standard library only)
  <out>/manifest.json             hashes of every file and of the source release
No model is run here; image size/encoding and inference are the evaluator's choice.
"""
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path
from .io import digest, publish, read, separate

KIT = Path(__file__).parent / 'public_kit'


def kind(answer):
    f, v = answer['format'], answer['value']
    if f == 'order': return 'order_letters' if all(isinstance(x, str) for x in v) else 'order_numbers'
    return f


def prompt(templates, n_pages, question, answer_kind):
    return '\n\n'.join([templates['header'].format(n_pages=n_pages), question.strip(),
                        templates['answer_instructions'][answer_kind], templates['final_line']])


def build(release, bench_root, out):
    release, bench_root = Path(release).resolve(), Path(bench_root).resolve()
    out = separate(out, [release, bench_root / 'core'])
    templates = read(KIT / 'prompts.json')
    items = [json.loads(l) for l in (release / 'items.jsonl').read_text().splitlines() if l.strip()]
    report = read(release / 'report.json')
    chapters = {json.loads(l)['chapter_id']: json.loads(l) for l in (bench_root / 'core/v1/chapters.jsonl').read_text().splitlines()}
    pages = {}
    for raw in (bench_root / 'core/v1/pages.jsonl').read_text().splitlines():
        p = json.loads(raw); pages[p['page_id']] = p
    used = sorted({i['chapter_id'] for i in items})
    chapter_rows = []
    for cid in used:
        c = chapters[cid]
        plist = [pages[pid] for pid in c['page_ids']]
        chapter_rows.append({'chapter_id': cid, 'series': c['series'], 'chapter_number': c['chapter_number'], 'chapter_title': c['chapter_title'],
                             'split': c['split'], 'reading_direction': c['reading_direction'], 'n_pages': len(plist),
                             'pages': [{'page': n, 'popmanga_split': p['split'], 'popmanga_image_path': p['relative_path'],
                                        'image_sha256': p['image_sha256'], 'width': p['width'], 'height': p['height'],
                                        'is_spread': p['is_spread']} for n, p in enumerate(plist, 1)]})
    n_pages = {r['chapter_id']: r['n_pages'] for r in chapter_rows}
    questions, answers = [], []
    for i in items:
        k = kind(i['answer'])
        if k not in templates['answer_instructions']: raise ValueError('No prompt for answer kind ' + k)
        questions.append({'id': i['id'], 'chapter_id': i['chapter_id'], 'n_pages': n_pages[i['chapter_id']], 'question': i['question'],
                          'options': i['options'], 'answer_kind': k, 'prompt': prompt(templates, n_pages[i['chapter_id']], i['question'], k),
                          'track': i['track'], 'split': i['split'], 'category': i['category'], 'family': i['family'],
                          'question_form': i.get('question_form'), 'tags': i['tags'], 'necessary_pages': i['complexity']['necessary_pages'],
                          'needs_human_verification': i['needs_human_verification'], 'uses_model_facts': i['uses_model_facts'],
                          'options_removable': i.get('options_removable'), 'options_removable_reason': i.get('options_removable_reason'),
                          **({'wording': {k: v for k, v in i['wording'].items() if k in ('version', 'type', 'number')}} if i.get('wording') else {})})
        # name_pages and the open answer reveal answer names, so they live with the answers.
        answers.append({'id': i['id'], 'answer_kind': k, 'answer': {x: y for x, y in i['answer'].items() if x != 'format'},
                        'open_answer': i.get('open_answer'), 'name_pages': i.get('name_pages', {}), 'names': i.get('names', {}),
                        **({'canonical_question': i['canonical_question']} if i.get('canonical_question') else {})})
    (out / 'data').mkdir(parents=True, exist_ok=True)
    for name, rows in (('questions', questions), ('answers', answers), ('chapters', chapter_rows)):
        (out / 'data' / (name + '.jsonl')).write_text(''.join(json.dumps(r, ensure_ascii=False, sort_keys=True) + '\n' for r in rows))
    shutil.copyfile(KIT / 'prompts.json', out / 'prompts.json')
    shutil.copyfile(KIT / 'comicsqa_score.py', out / 'comicsqa_score.py')
    (out / 'README.md').write_text(card(questions, chapter_rows, report))
    files = sorted(p for p in out.rglob('*') if p.is_file() and p.name != 'manifest.json')
    publish(out / 'manifest.json', {'schema': 'comicsqa.package_manifest.1', 'version': report['version'],
                                    'source_release_items_sha256': digest(release / 'items.jsonl'),
                                    'source_release_manifest_sha256': digest(release / 'manifest.json'),
                                    'files_sha256': {str(p.relative_to(out)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
                                    'release_status': 'internal'})
    return {'questions': len(questions), 'chapters': len(chapter_rows), 'pages': sum(r['n_pages'] for r in chapter_rows),
            'answer_kinds': dict(Counter(q['answer_kind'] for q in questions))}


def _table(counter, total=None):
    total = total or sum(counter.values())
    return '\n'.join('| %s | %d | %.1f%% |' % (k, v, 100.0 * v / total) for k, v in sorted(counter.items(), key=lambda x: -x[1]))


def card(questions, chapters, report):
    off = [q for q in questions if q['track'] == 'official']
    cats = Counter(q['category'] for q in off); kinds = Counter(q['answer_kind'] for q in questions)
    tracks = Counter(q['track'] for q in questions); splits = Counter(q['split'] for q in questions)
    series = sorted({c['series'] for c in chapters})
    long_rel = sum('long_relational' in q['tags'] for q in questions)
    human = sum(q['needs_human_verification'] for q in questions)
    return f"""# ComicsQA ({report['version']})

ComicsQA tests whether a vision-language model can **read a whole manga chapter** and answer questions about it: who
says which line, who appears where, what happens in which order, and how these facts connect across pages. Every answer is
decided by human annotations (or verified OCR) through executable programs and independent checkers, not by a model.

**Status: internal, not yet released.** Human verification of flagged items is pending (see "Verification").

## At a glance

- **{len(questions):,} questions** on **{len(chapters)} chapters** ({sum(c['n_pages'] for c in chapters):,} pages) from {len(series)} manga series
- Tracks: {', '.join(f'{k} {v:,}' for k, v in sorted(tracks.items()))}
- Series split: {', '.join(f'{k} {v:,}' for k, v in sorted(splits.items()))} (PopManga's split: "unseen" series have no chapters in PopManga's training data, "seen" series do)
- {long_rel} long relational questions (at least 3 necessary clues on at least 3 pages, span at least 5 pages)

### Official track by category

| Category | Questions | Share |
|---|---:|---:|
{_table(cats)}

### Answer kinds (all tracks)

| Kind | Questions | Share |
|---|---:|---:|
{_table(kinds)}

## Getting the pages

Images are **not redistributed**. The pages are the PopManga test set (Sachdeva, Shin, Zisserman, "Tails Tell Tales:
Chapter-Wide Manga Transcriptions with Character Names", 2024), available on Hugging Face as `ragavsachdeva/popmanga_test`
(gated; its loader downloads the images). `data/chapters.jsonl` lists, for every chapter, all pages in order with
`popmanga_split`, `popmanga_image_path` (the dataset's image path) and `image_sha256`. Check the hashes to make sure you
evaluate on exactly the same pages.

## Task

For each question, show the model **all pages of its chapter**, in the order given in `chapters.jsonl`, labelled
`Page 1` ... `Page N`, followed by the text in the question's `prompt` field. Page numbers in questions and answers always
refer to this numbering (page 1 = the chapter's first image). Manga pages are read right to left. Image resolution,
encoding and context handling are up to you; please report them.

`prompts.json` holds the templates the `prompt` field is built from: a header, the question, an instruction for the
answer kind, and the rule to end with `Final answer: <answer>`.

## Scoring

```
python comicsqa_score.py --data data --predictions predictions.jsonl --out scores.json
```

`predictions.jsonl`: one line per question, `{{"id": "...", "prediction": "<full model reply>"}}`. The scorer reads the
last `Final answer:` line and scores exact matches per answer kind:

- names: the whole name as the chapter writes it (`value`). Also reported, not official: the share of the chapter name and
  of the human full name that was given, and whether the reply used a name part the chapter never writes;
- letters: exact;
- orders (4 to 10 items) and one-letter-per-line tables: exact; extra partial scores: item pairs in the right order,
  lines with the right letter;
- sets of numbers: exact, order-free; extra partial score: shared numbers divided by all numbers given or expected;
- lists of characters ("Name all of them"): correct only with every name and no extra name; a partial score (names
  found divided by gold names plus wrong extra names) is reported separately as extra information;
- numbers: exact.

Missing predictions count as wrong.

**Headline score: the official track's accuracy averaged over its content categories.** Each category weighs the same, so
the many counting ("perception") questions do not dominate. Plain official accuracy, and breakdowns per category, answer
kind, split and tag, are reported too.

## Files

| File | Content |
|---|---|
| `data/questions.jsonl` | question, options, `answer_kind`, ready `prompt`, track, category, family, tags, necessary pages (pages holding the facts that decide the answer), flags, `options_removable` (whether the question stays valid without its options) |
| `data/answers.jsonl` | gold answer per question (`value`, plus `accepted_forms` for names); `open_answer` (the answer without options, where `options_removable`); `name_pages` (for each character name shown, the pages where that name is written); `names` (per name shown: human `full_name`, `chapter_name` as the chapter writes it, every `written_forms` entry with its pages) |
| `data/chapters.jsonl` | chapters and their pages (PopManga path, hash, size, spread flag) |
| `prompts.json` | prompt templates |
| `comicsqa_score.py` | official scorer (Python 3, standard library only) |
| `manifest.json` | sha256 of every file |

## How the questions were built

1. **Source facts:** human PopManga test annotations (character boxes, identities, names, speakers), OCR verified by two
   models, and MAGI-v3 panel boxes (panel questions) and reading order (experimental track only).
2. **Knowledge graph:** a chapter-level knowledge graph with provenance and trust tiers. Coverage certificates make sure
   "never / not drawn / says nothing" answers are only used where annotation is complete.
3. **Generation:** questions are produced by executable programs or rule-based families. Each has an **independent checker**
   that recomputes the answer from the raw facts: uniqueness of the answer, necessity of each clue, distinct quotes (a
   quoted line matches exactly one bubble in the chapter) and no answer leakage.
4. **Wording:** each question type has several checked wordings, given out evenly and independently of the answer; `wording`
   records which one was used, `canonical_question` (with the answers) the original sentence.
5. **Names:** a character is shown the way the chapter writes the name (full name when all its parts are written somewhere,
   else the written part); a name is only used if it is written somewhere in the chapter. Role descriptions (for example "Orphanage Owner") are not used as names.

## Tracks and flags

- **official:** answers follow from human annotations / verified OCR. Panel questions also use MAGI-v3 panel boxes, taken as
  correct, and event questions use AI-written descriptions of human-identified characters (`uses_model_facts`, flags).
- **experimental:** answers also rely on unaudited model facts (MAGI reading order within a page) or on model-written
  questions; reported separately.
- `needs_human_verification` ({human:,} questions): facts checked by AI only (for example event descriptions); human review
  is pending.
- Tags:
  - `long_relational`;
  - `contrast_pair`: two questions that differ in one condition and have different answers;
  - `shortcut:presence_only`: solvable from character presence alone;
  - `procedural_wording`;
  - `page_number_in_question`;
  - `needs_uniqueness_check`.

## Verification

All questions pass their independent checks. Human verification of AI-checked facts, and a sample review of all
families, is planned before public release.

## Limitations

- **Small source:** 50 chapters, 2 per series. The text is English (translations of Japanese manga).
- **Few nameable characters:** only characters whose name appears in the chapter are used as answers, so the answer
  space per chapter is small.
- **Model facts:** panel boxes and reading order within a page come from a model (MAGI-v3); reading order is used only in
  the experimental track.
- **Main characters:** they speak and appear most, so guessing the main character answers some open name questions; report
  name accuracy next to this baseline.
- **Images:** all images belong to their rights holders and are obtained through PopManga.

## License and citation

To be decided before public release.
"""
