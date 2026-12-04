# ComicsQA release format (`build-release`, comicsqa.v0)

Decision 2026-12-01 (user): no fixed 1,000. Every question that passes its checks stays in the benchmark. One release
file holds them all. Code: `release.py`. Source list: `configs/benchmark1000/release_sources_v0.json`.

## Build (from `Code/`)

```bash
B=/data/151-3/comics/ComicsQA_Benchmark/reports/benchmark1000
bash scripts/benchmark1000.sh check-proofs --store $B/pool_v1 --out $B/pool_v1.proofs.json   # ~25 min, once per pool version
bash scripts/benchmark1000.sh build-release --out /data/151-3/comics/ComicsQA_Benchmark/release/comicsqa_v0   # ~15 min
```

**Which items are kept:**
- Story stores are re-checked inside the build, so the current checker always applies.
- `pool_fix` stores (v0.4) are re-checked inside the build too. Each item replaces one pool item (`source.replaces`);
  pool items the fix store lists as `removed` are dropped. Corrections, not tags (user decision 2026-12-03):
  count wording, dialogue-only text counts, comparison gap ≥3, 4 options for pool character questions with unnamed
  people (see `pool_fix.py`).
- `page` stores (page_families.1, v0.4) are re-checked inside the build.
- Pool, branch and contrast use `check-proofs` reports bound to their store's manifest hash.
- Only items that pass are kept.

**Display names:** the rules in `display_names_v1.json` apply to every item, including old pool questions.
- Answers show the full dataset name.
- Role descriptions and meaningless name forms are excluded.

**Duplicates:** an exact duplicate has the same chapter, question and answer. Contrast-pair members win over standalone
copies.

## Files

- `items.jsonl`: one question per line.
- `report.json`: counts per track, category, family, answer format and split; tags; exclusions by reason; sources not
  included and why.
- `manifest.json`: hashes of every source store, check report, source list, name config, code and output.
  `release_status` is `not_approved` until human review.

## Item (`comics_qa.benchmark.item.1`)

| Field | Meaning |
|---|---|
| `id` | stable ID (`cqa:` + hash of chapter, question, options, answer) |
| `chapter_id`, `split` | chapter; `seen` / `unseen` series |
| `question`, `options` | text shown to the model; `options` = `[{letter, text}]` for choice/order questions, else `[]` |
| `answer` | `{format, value, ...}`, see below |
| `track` | `official` (answers decided by human annotations / verified OCR) or `experimental` (MAGI reading order or model-written questions; see `uses_model_facts`) |
| `category`, `family`, `question_form` | content category (dialogue, character, event, story_order, multi_hop, contrast, perception), generator family, form |
| `tags` | `long_relational`, `contrast_pair`, `shortcut:presence_only`, `procedural_wording`, `page_number_in_question`, `needs_uniqueness_check`; questions added later: `added:<batch>` plus their kind (`multi_answer`, `difference`), so they can be separated (v0.4) |
| `complexity` | `necessary_pages`: pages holding the facts that decide the answer (quote pages, clue pages, option-line pages, searched ranges). Pages where names are written and pages checked only to prove absence are not included. Also `story_hops` and `depth` |
| `needs_human_verification` | true for AI-checked facts (events, experimental, free generation); see the STATUS human queue |
| `source` | store name and original item ID (full evidence and proofs stay in the source store) |
| `name_pages` | for each character name shown (question, options, answer): pages where that name, or a real part of it, is written anywhere in the chapter, read the same by both OCR models; may be unrelated to the question (v0.2). Other-series wrong options have `[]` (v0.4) |
| `names` | v0.4: for every name shown (question, options, answer): `full_name` (human), `chapter_name` (shown), `written_forms` (each form read by both OCR models -> pages), `pages`; other-series options are marked |
| `options_removable`, `options_removable_reason`, `open_answer` | whether the question stays valid without its options; if yes, the answer without options (full name + accepted forms, or one name per line for speaker tables); `null` for questions without options (v0.2) |

## Answer formats (for the evaluation protocol)

| `format` | `value` | Scoring hint |
|---|---|---|
| `character` | the name as the chapter writes it (v0.4, `display_names_v2`); `full_name` = human ground truth; `written_forms` = form -> pages | official: the whole chapter name given. Also per question: chapter score, ground-truth score (share of the full name) and `unwritten_name_part` (a correct part the chapter never writes); `--details` |
| `character_list` | names as the chapter writes them ("Name all of them", v0.4) | official: every name and no extra name; extra partial score = names found / (gold names + wrong extra names) |
| `choice` | one letter | exact letter |
| `order` | letters (or page numbers) in order | exact sequence |
| `letters_per_line` | one letter per line | exact list; per-line partial credit optional |
| `set` | numbers | exact set (order free) |
| `count` | integer | exact |
| `page` | page number | exact |
| `comparison` | `more` / `fewer` / `same` | exact |
| `yes_no` | `yes` / `no` | exact |
| `line` | quoted line text | normalized text match (free-generation items only) |

**Page numbers** in questions and answers are 1-based positions in the full chapter: page 1 is the chapter's first image
(`p000`). The evaluation must show pages numbered the same way.

## Not included in v0

- **visual_pilot_v1:** 45 items, waiting for the distractor fairness review and image options.
- **sentences_v1:** 11 sentence-answer plans, to be added with the evaluation protocol.
- **Superseded versions:** older versions of each store.

## Public package (`export-public`, step 2)

Decision 2026-12-01 (user): this repo defines the benchmark (data, prompts, scoring, documentation). It does **not** run
models, and it does not fix image size or context handling: those are the evaluator's choices.

```bash
bash scripts/benchmark1000.sh export-public --release <release dir> --out <package dir>
```

The package (code: `public.py`, kit: `public_kit/`) contains:
- **`data/questions.jsonl`:** no answers; each question has its ready `prompt` text.
- **`data/answers.jsonl`:** kept separate, so answers can be withheld later. Public vs hidden answers is decided at the
  end.
- **`data/chapters.jsonl`:** every page in order, with its PopManga path and sha256. Images are not redistributed.
- **`prompts.json`:** the prompt templates.
- **`comicsqa_score.py`:** the official scorer, standard library only.
- **`README.md`:** the benchmark card, generated with statistics.
- **`manifest.json`:** hashes of every file.

**Headline score:** official-track accuracy averaged over content categories. Plain accuracy is reported too.

**Check:** feeding the gold answers as predictions gives 100.00% on all 7,430 questions, and empty predictions give 0%.

**Removing options (v0.2):**
- **Can be removed:** who-says choice (336), speaker table (117), next-line speaker (115), name trap (53).
- **Must stay:** ordering questions, same speaker, line-answer clue puzzles, "which of these lines does X say", and event
  "who does it". For the event questions, the description alone was never checked to single out one character on the
  page.

In the public package, `name_pages` and `open_answer` are in `answers.jsonl`, because they reveal answer names.

