# ComicsQA — report notes

One place for report- and presentation-worthy facts: what was built, why, the decisions with their dates and reasons,
and the key numbers. Working details and the to-do list stay in [STATUS.md](STATUS.md); per-stage results are in
[notes/](notes/). Update this file whenever something report-worthy happens. Numbers were checked against the files on
disk on the date given.

Started 2026-12-03 from STATUS.md, the stage notes and the stores on disk.

---

## 1. Goal

A benchmark that tests whether vision-language models can **read and follow a whole manga chapter**: who says what, who
is where, in which order things happen, and multi-step reasoning across pages. Every answer must be **provably correct**
from human annotations, not from a model's opinion.

Design principles:
- **Proof-carrying questions:** each question is generated from a chapter knowledge graph, together with the facts that
  decide its answer.
- **Independent checkers:** every question type has a checker written separately from its generator, which recomputes
  the answer from the raw facts. Only questions that pass go into the benchmark.
- **Additive versions:** stores are never edited. A change gives a new version, and older versions stay re-checkable.
- **The repository defines the benchmark** (data, prompts, official scorer, documentation). It does not run models and
  does not prescribe image size or context handling (user decision 2026-12-01).

## 2. Data

| | |
|---|---|
| Source | PopManga test set (English translations of Japanese manga) |
| Series / chapters | 25 series, 2 chapters each = **50 chapters** (30 `seen`, 20 `unseen` series split) |
| Pages | **2,022** |
| Character boxes (human) | **18,778**, of which 12,216 have a character name and 6,562 (35%) are unnamed people ("none") |
| Text boxes (human) | **20,843**: 15,603 dialogue / thoughts / narration (class 1), 5,240 sound effects and text drawn into the picture (class 0) |
| Speaker links | human text → character links |
| OCR | three readings per text box: consensus, MAGI, PaddleOCR; a quote is used only if the readings agree |

- Character names come from the PopManga human annotations (18,778 / 18,778 boxes match the original).
- Name visibility (2026-12-04): of 179 usable named characters, 46 have a one-word name, 42 have their full name written
  in the chapter, and 91 have only a part written (e.g. "Kayano" for Kaede Kayano). Each usable character has at least one
  real name form read identically by both OCR models in the chapter.
- The meaning of the text classes was confirmed on samples (2026-12-02). Class 0 examples: "POW", "swish", signs, book
  covers.
- Images are **not redistributed**: the public package lists PopManga paths and sha256 hashes.

## 3. How questions are built

1. **Chapter knowledge graph (CKG):** nodes (pages, panels, text boxes, character boxes, characters) and facts (`on_page`,
   `present`, `spoken_by`, `is_line`, …), each with an origin tier: H = human, V = verified (two models agree),
   A = AI-audited, M = model.
2. **Coverage certificates:** absence ("X is not drawn on this page") is only used where the page's annotation is
   certified complete (policy `closed_assumed`).
3. **Programs (CRL):** pool questions are executable programs over the graph; `the()` enforces that exactly one answer exists.
4. **Story families:** natural-language question types without page numbers (quotes locate the page).
5. **Independent checker** for each family, then a **release build** that re-checks everything with the current code.

**Quote distinctiveness:** a quoted line must differ from every other text in the chapter (all three OCR readings). It is
rejected if equal, contained, containing, or ≥ 0.6 similar.

## 4. Question types (examples)

| Family | Example | Answer |
|---|---|---|
| quote_speaker_choice | Who says "…"? Choose one: A) … D) … | letter |
| quote_order | Put these four lines in chapter order | letters |
| conversation_partner | Someone says "…". Which other named character is drawn on the same page? | name |
| next_speech_partner | The character who says "…" speaks again later; on that page, which other named character is drawn? | name (3 dependent steps) |
| shared_character | Which named character is drawn on both the page of line X and the page of line Y? | name |
| clue_puzzle | One named character fits all clues (drawn / not drawn / speaks on pages of given lines) | name or letter (long relational) |
| same_speaker, relation_check | Which line is said by the same character…? / Which of five statements are false? | letter / set |
| event_order, event_actor_choice | order of story moments; who does an event | letters / letter (AI-audited events) |
| pool: count_apps | How many times are characters drawn on page N? (definition included) | number |
| pool: count_texts | How many pieces of dialogue or narration text are on page N? (sound effects excluded) | number |
| pool: compare_text_count | Compared with page B, does page A have more dialogue/narration text, fewer, or the same? | more / fewer |
| pool: character_constraints | Which named character is drawn on page N and is a speaker on page M? | name, or letter if unnamed people are on the pages |
| partner_set *(added 2026-12)* | Someone says "…". Which other named characters are drawn on the same page as this line? Name all of them. | list of names |
| shared_set *(added 2026-12)* | Which named characters are drawn both on the page where someone says "…" and on the page where someone says "…"? Name all of them. | list of names |
| constraint_set *(added 2026-12)* | Which named characters are drawn on page 10 and are speakers on page 36? Name all of them. | list of names |
| text_difference *(added 2026-12)* | How many more pieces of dialogue or narration text are on page A than on page B? | number |
| apps_difference *(added 2026-12)* | How many more times are characters drawn on page A than on page B? | number |
| joint_speaker_switch *(P2)* | first page after two quoted lines where both speakers speak; the only other speaker there: on which later page does that person speak next? | page |
| derived_interval *(P2)* | how many different characters speak strictly between two pages that must first be found | number |
| state_transition_page, temporal_bridge_rare *(P2)* | next speaking page after a silent appearance / who links two speakers over time (never a main character) | page / name |
| quote_order_long, event_order_long *(P2)* | put 6, 8 or 10 lines (6 moments) in chapter order | letters |
| speaker_table_long, script_error_long, relation_check_long *(P2)* | 8 lines and 4 speakers / 10 lines, two swapped names / 8 statements | letters / set |
| text_total, apps_total, most_texts_page, most_apps_page *(P2)* | totals over 5 pages / which of 10 pages has the most | number / page |
| character_pages, all_pages_set *(P2)* | on which of 10 pages is X drawn (does X speak) / who is drawn on all of 3 or 4 pages | set / names |
| panel_partner, panel_set, panel_count, panel_switch *(P2)* | who else (how many) is in the panel with this line / when does that other person speak next | name(s) / number / page |

Lists of names are scored exactly (all names, no extra) for the official score. A partial score (names found divided
by gold names plus wrong extra names) is reported next to it as extra information.

Long relational = a dependent chain over ≥3 necessary pages and a span of at least 5 pages (`story_complexity.1`
certificate, checked independently).

## 5. Decisions (dated, with reason)

| Date | Decision | Reason |
|---|---|---|
| 2026-11-30 | **Display names:** always the full dataset name; a name part written anywhere in the chapter is enough; stopwords never count; role descriptions ("Orphanage Owner", Chainsaw Man devils, 36 in total) are not names and are excluded | about 440 items showed meaningless words such as "the" or "mom" as a character's name |
| 2026-11-30 | Complexity labels are recomputed by the checker (`story_complexity.1`) | the independent review found declared hop counts were not checked |
| 2026-12-01 | **No fixed 1,000:** keep every question that passes its checks | broader capability testing; a subset may be made at the end, or not |
| 2026-12-01 | The repo defines only the benchmark; no model-running code; images not redistributed; public vs hidden answers decided at the end | a clean public benchmark definition |
| 2026-12-01 | Headline score = official accuracy averaged over categories | counting questions are 46% of the official track and would dominate a plain average |
| 2026-12-01 | `name_pages` and `options_removable` / `open_answer` per question | possible future filters (user request) |
| 2026-12-02 | **Unnamed-people rule (option C):** "which named character is drawn" questions get 4 named options only when unnamed people are drawn on the answer pages; otherwise they stay open | a reader cannot know who counts as "named" when unnamed people are drawn too |
| 2026-12-03 | **Correct, don't tag:** a flawed question is corrected, or removed only if a fix is impossible; no filter tags per problem | a clean benchmark, without losing questions |
| 2026-12-03 | **Other-series wrong options:** when a chapter has fewer than 3 usable wrong names, well-known characters of other series fill the gap (none of their name's words may be written in the chapter) | keeps questions that were dropped for lack of options; such options are provably wrong |
| 2026-12-03 | **Count questions say what to count;** text counts use dialogue/narration only; comparisons need a difference of ≥3 | "text regions" and "depictions" were undefined; differences of 0–1 flip with one missed box |
| 2026-12-03 | Ground truth is trusted as annotated (e.g. two joined bubbles annotated as two text boxes count as two) | the benchmark follows the human annotation |
| 2026-12-03 | **New questions are added, not substituted;** each new batch is tagged (`added:2026-12` + `multi_answer` / `difference`) | old questions stay; new ones can be separated later |
| 2026-12-03 | **Multi-answer open questions** only where every candidate is named and no unnamed people make it ambiguous | harder questions (find all, add none) without ambiguity |
| 2026-12-03 | **Difference questions** ("how many more") | more/fewer can be guessed; a difference needs both exact counts |
| 2026-12-03 | At most 12 per chapter and type, **hardest first** (more names/boxes, more distractors, pages further apart); the same answer at most 3× (differences) / 2× (name lists) per chapter | difficulty first; hardest-first alone made 75% of differences "1", a guessable shortcut |
| 2026-12-03 | Scoring rules belong to the benchmark (official scorer); running models does not | two teams must score the same reply the same way |
| 2026-12-04 | **Names are shown as the chapter writes them** (full name if all its parts are written somewhere, else the written part, e.g. "Kayano") | showing a full name the chapter never writes can confuse a model |
| 2026-12-04 | **Three name scores:** chapter score (official; share of the chapter-written name), ground-truth score (share of the human full name), unwritten-name-part flag | a part of a name is neither fully right nor fully wrong; answers using unwritten parts reveal memory or missed OCR |
| 2026-12-04 | Every name in a question/answer stores its full name, chapter name and the pages of each written form (public or hidden decided later) | analysis and transparency |
| 2026-12-23 | Panel questions use MAGI-3 panel boxes as correct; a box counts as inside at 90% or more, unclear boxes reject the question | 8 of 8 sampled panels were right on the page |
| 2026-12-23 | Older rule-like questions rewritten in natural sentences; the answer is recomputed from the new sentence only | 137 of 137 old answers confirmed; 134 questions after removing 3 repeats |
| 2026-12-23 | Questions that a picture-free cheat could solve are corrected, not filtered | next_appearance: "the next page" fell from 72% to 25% |
| 2026-12-18 | A page whose only audit warning is `box_outside_image` (a human box drawn a few pixels past the image border) counts as completely annotated (P2) | geometry warning, not a missing annotation; 590 of 1,003 'incomplete' speaker pages were blocked only by it |
| 2026-12-18 | **Deep dependent-chain questions** (P2): joint_speaker_switch (two speakers -> first page both speak -> the only other speaker -> that person's next speaking page) and derived_interval (page interval found from earlier answers; count distinct speakers inside); every step independently recomputed, shortcut answers ('follow A or B') excluded | test reasoning where each step depends on the previous result; discovery showed other planned families are dominated by main-character answers or too rare |
| 2026-12-18 | **Several wordings per question type** (wordings.2: 269 question wordings for 32 types + 30 clue/statement sentences), assigned in a balanced seeded rotation; canonical question, proof, answer and ID unchanged; contrast pairs share a wording | models may overfit to one fixed sentence; the stored wording number allows measuring sensitivity to wording |
| ongoing | Human verification happens at the end; AI-checked items carry `needs_human_verification` | |

## 6. Key numbers (timeline)

| Date | Milestone | Numbers |
|---|---|---|
| 2026-11-05 | Free-generation pilot (Qwen3-VL-32B-Instruct-FP8) | 217 proposed, 75 accepted (35%); rejections: claim false 69, answer not cited 28, unknown ID 19. The Thinking model ran out of tokens |
| 2026-11-30 | Display-name fix, stores regenerated | story_v5 1,522 · events_v2 393 · expand_v2 434 · experimental_v2 416; 0 bad names shown |
| 2026-11-30 | Relational families (X2) | story_relational_v1 793 (clue puzzles 147) |
| 2026-12-01 | Line puzzles | story_relational_v2 948; **long relational 302 (target 200)**; multi-hop natural 1,162; all category targets met |
| 2026-12-01 | First release file (v0) | **7,434 questions** (official 6,943, experimental 491), 50 chapters; pool proofs 3,762/3,762 |
| 2026-12-01 | v0.1 / v0.2 + public package | 7,430 questions; gold-as-prediction scorer check 100%; stdlib scorer |
| 2026-12-02 | Unnamed-people rule | story_v6 1,374 and story_relational_v3 908, re-check 100% |
| 2026-12-03 | Other-series options + pool corrections (test runs) | 6-chapter pilot: story 186→205, relational 116→122; pool_fix 2,441 corrected, 20 removed (answer is a role description), check 100% |
| 2026-12-03 | New question types (test runs, all 50 chapters) | partner_set 67 · shared_set 72 · constraint_set 100 · text_difference 597 · apps_difference 534 = **1,370 new**; re-check 100%; gold-as-prediction 100% |
| 2026-12-04 | Names v2 (test runs on 6 chapters, every generator) | 92 full names / 87 chapter forms; all re-checks 100%; gold answers: official 100, chapter 100, ground truth ~82 |
| 2026-12-04 | Final stores of these changes (user-run, commit 6a0e040) | story_v7 1,508 · story_relational_v4 948 · story_sets_v1 139 · pool_fix_v1 2,441 · page_families_v1 1,231; every independent re-check 100% |
| 2026-12-04 | Names v2 stores (user-run, commit 29cb677) | story_v8 1,508 · relational_v5 948 · sets_v2 139 · page_v2 1,231 · pool_fix_v2 2,441 · events_v3 393 · expand_v3 434 · experimental_v3 416; counts unchanged, every re-check 100%; only the shown names changed |
| 2026-12-23 | P2 and P3 stores (all re-checks 100%) | deep 146 + 114 · longer versions 577 · six-moment order 165 · page ranges 465 · panels 379 · natural rewrites 134 |
| 2026-12-23 | Local candidate v0.5 | **10,662 questions** (10,175 official, 487 experimental), 50 chapters; official: perception 4,734 · multi-hop 1,825 · dialogue 1,024 · character 943 · story order 869 · event 558 · contrast 222; correct answers score 100% |
| 2026-12-23 | Text-only model (Qwen3-VL-32B-Instruct-FP8, question without pages) | **17.5%** of official questions (category average 19.3%); P2 questions 7.9%, older questions 19.6%; deep chains 0 to 4% except derived_interval 28% |
| 2026-12-23 | Picture-free cheats (best one per question type) | 23.2% of the official questions; only the types added in P2/P3: 15.2%; before the corrections, older build: 26.4% |

Release v0 categories: perception 3,203 · multi_hop 1,260 · dialogue 1,047 · story_order 882 · character 427 ·
event 394 · contrast 221.

### Pool corrections (pool_fix.1, test run 2026-12-03)

| Type | Correction | Questions |
|---|---|---:|
| count_apps | wording defines what to count; answers unchanged | 813 |
| count_texts | dialogue/narration only; answers recounted from human labels (603 changed, 33 now 0) | 880 |
| compare_text_count | same text definition; difference ≥3 (355 kept their pages, 281 got the compared page replaced by the nearest page with a clear difference); no "same" answers | 636 |
| character_constraints | 4 options where unnamed people are on the pages (28 use an other-series name); 30 without unnamed people stay open | 112 |

Example: "How many text regions are shown on page 32?" (10) → "How many pieces of dialogue or narration text are on
page 32? …" (6).

## 7. Quality checks and findings worth reporting

- **Independent review (2026-11-05)** found: unchecked complexity labels, event questions without coverage closure, a
  presence-only shortcut in event actor questions, and missing P11/S9 bridges. All checker-side findings were fixed
  2026-11-30. The stricter checker rejected 12 story_v5 items.
- **Shortcut found and removed:** `relation_walk` always returned to the start character (conversations alternate
  between two people), so it is disabled.
- **Ambiguity audit (2026-12-02):**
  - speaker questions are safe: in 2,446 "who says" / same-speaker questions the speaker is always drawn on the line's
    page, and no two characters share an accepted name form;
  - counting questions did not define their unit, which led to the 2026-12-03 corrections.
- **Shortcut caught in new questions:** picking the hardest difference questions first made 75% of answers "1"; answer
  caps per chapter fixed it (most common answer now 25%).
- **Bug caught:** the v0.3 release builder used a variable before setting it and would have crashed; fixed in v0.4.
- **Tests:** 277 CPU tests pass. One test needs the optional OR-Tools package, which is not installed in our
  environment; it belongs to the deferred subset selector.

## 8. Known limitations / human-check queue

- Text-class meaning (class 1 vs 0) was confirmed on samples only.
- Whether crowds are fully boxed (count_apps) cannot be checked from the data.
- Event facts are AI-checked only: descriptions by Qwen-32B, confirmed by InternVL3-14B (outlined character yes, control no;
  1,790 of 2,761 kept), then a 60-fact audit by Claude (visual check, 57 correct / 3 wrong). **No human has checked them yet**
  (all `needs_human_verification`); the character identity itself is human-annotated.
- The experimental track uses MAGI reading order and model-written questions.
- Line-puzzle gold letters are skewed (A 30 / B 39 / C 51 / D 35).
- 17 chapters have no clue puzzle (too few readable names).

## 9. Still to do

- User approval of the wordings (`docs/notes/wordings_v2_review.md`).
- Human verification of flagged questions (AI-written event descriptions first), then the final public build.
- Open choices: X4 (more model-written questions), X5 (image edits, harder variants), public vs hidden answers, license, citation.
