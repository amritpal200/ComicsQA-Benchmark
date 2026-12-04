# Story families (improvement plan S3)

Questions about the story that do not name a page. Plan: [benchmark_improvements.md](../../../docs/notes/benchmark_improvements.md) §3.1c.
Additive: new store schema `story_store.1`, item schema `story_item.1`; no existing record, run or policy changes.

## Families (`story_families.4`; earlier items stay loadable)

| Family | Example (real, Blue Exorcist c002) | Answer | Evidence |
|---|---|---|---|
| `quote_speaker_choice` | Who says "class will now begin."? Choose one: A) Rin; B) Yukio; C) Mephisto; D) Fujimoto. | letter (`B`) | verified transcript (V), single human speaker link (H), readable names of all 4 options (CKG-2) |
| `quote_speaker_open` (v2) | Who says "he just needs someone to teach him."? | name (`Osamu`); accepted forms = verified forms | as above; used only where the chapter has fewer than 4 readable names |
| `conversation_partner` (v2) | Someone says "he was always satan's target.". Which other named character is drawn on the same page as this line? | name (`Rin`) | line page (H), presence facts (H), closed `char_boxes` + `names` coverage on that page; exactly one other non-generic identity drawn there |
| `next_speech_partner` (v3, multi-hop) | The character who says "magic is everything in this world, eh?" speaks again later in the chapter. On the next page where this character speaks, which other named character is drawn? | name (`Yuno`) | line → speaker (H) → next speaking page: closed `text_boxes` + `speaker_links` on every page in between, so no earlier unlinked line exists → only other identified character there (closed char/name coverage). 3 story hops |
| `shared_character` (v3, multi-hop) | Which named character is drawn both on the page where someone says "i'm a nun, so..." and on the page where someone says "how unfortunate that i happened to be here."? | name (`Asta`) | two lines ≥3 pages apart, closed char/name coverage on both pages, exactly one identified character on both, and that character speaks neither line. Two branches + intersection |
| contrast pair `choice` (v4) | Who says "...then it got weird!"? / Who says "don't worry, it's just a little explosion..."? — same options A) Kayano; B) Nagisa; C) Muramatsu; D) Terasaka | `B` / `D` | two `quote_speaker_choice` members with identical options and different gold; scored both-correct |
| contrast pair `partner` (v4) | two `conversation_partner` questions about lines of the same speaker on different pages | `Rin` / `Yukio` | members pass the partner checker; same speaker, different partners |
| `quote_order` | Put these lines in the order they appear in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…". Answer with the four letters. | letter sequence | verified transcripts (V), text-on-page facts (H), chapter page order |

Rules:
- **Lines:** human dialogue text (`is_line`), verified OCR consensus, ≥4 words and ≥16 characters.
- **Distinctiveness certificate** (replaces the page number): every other text region of the chapter is compared through all its readings (consensus, MAGI, PaddleOCR), verified or not. A line is rejected if a reading equals it, contains it, is contained in it (≥ half its length), or has similarity ≥ 0.6 (`difflib` ratio on normalized text). The page-scoped CRL `quote` operation can't be used here: it needs every text on the page to have agreeing OCR, which holds for only ~2% of lines.
- **Distractors:** three other named characters of the chapter with readable names. They are ranked by being drawn on the same page as the line, then by speaking in the chapter, then by a seeded hash. Items are skipped if any option's name appears inside the quote. The gold letter rotates A–D within each chapter. At most 3 items share an answer identity per chapter; `features.is_frequent` marks the chapter's top-2 characters for the ≤30% rule at selection.
- **Names in quotes (v3):** the generator now checks every readable form (aliases too), as the checker already did. In v2 this caused the only 2 rejections (e.g. a nickname inside the quote).
- **Contrast pairs (v4):** each member keeps its family and passes that checker. `check_pair` also requires two members with roles 0/1, the same kind and chapter, different questions and different answers, plus identical options (`choice`) or the same speaker on different pages (`partner`). If one member fails, both are dropped. Members carry `contrast` (pair ID, role, kind), which is part of their item ID; `story-profile` counts them as `contrast`. At most 3 pairs per kind per chapter; partner pairs choose lines first.
- **Inner quotes (v4):** lines containing `"` are skipped (generator) and rejected (checker). Rechecking v1–v3 stores with the v4 checker flags their few such items.
- **Frequency (v2):** less frequent speakers are tried first. Where only 2–3 names are readable, frequent characters still dominate, and the ≤30% rule applies at selection. A frequent partner is used at most once per chapter.
- **Order:** four lines on four different pages, at least two different speakers, each line used once per chapter. The shown order is never already sorted. Within-page order is never used.
- **Checking:** `story_check.py` is a separate implementation (it does not import the generator). It rebuilds every claim from raw graph facts, visibility and transcripts, recomputes distinctiveness and the order, checks the exact wording, and rejects any page number outside quoted text. Generation keeps only items that pass. `check-story` repeats this against the current evidence files and also rejects stale snapshots.

## Commands (from `Code/`)

```bash
export BENCHMARK1000_PYTHON=/tmp/benchmark1000-dev-env/bin/python   # or any Python 3.12 with the repo deps
B=/data/151-3/comics/ComicsQA_Benchmark/reports/benchmark1000

bash scripts/benchmark1000.sh story-pilot --out $B/story_v4            # all 50 chapters, ~15 min CPU; resumable
bash scripts/benchmark1000.sh check-story --store $B/story_v4 --out $B/story_v4.check.json
bash scripts/benchmark1000.sh story-profile --store $B/pool_v1 --store $B/branch_v1_admission \
  --store $B/contrast_v1 --store $B/story_v4 --out $B/story_profile_v5
```

`--per-family N` (default 12) caps items per family per chapter; `--chapter ID` (repeatable) restricts scope.
Outputs are create-only; a changed code/config needs a new `--out`.

## Bounded verification (2026-11-01)

Blue Exorcist c002 + Chainsaw Man c001: 45 items (21 attribution, 24 order), 0 rejected; identical resume;
fresh `check-story` 45/45. 7 synthetic tests (tampered answers/order/wording, unreadable names, similar or
contained quotes, names inside quotes) plus 232 benchmark1000 and 276 graph tests pass.

## Full run v1 (user-run, reviewed 2026-11-02)

`story_v1`: 890 items (308 attribution, 582 order) from 50 chapters, 0 rejected; fresh `check-story` 890/890.
19 chapters had no attribution item (<4 readable names) → v2 open-answer fallback. Attribution answers were
56% frequent characters → v2 ordering. Keep `story_v1`; `story_v2` supersedes it for selection (same lines can recur).

## Bounded verification v2 (2026-11-02)

Blue Exorcist c002, One Piece c001, Dragon Ball c002, World Trigger c002: 84 items (22 choice, 9 open, 44 order,
9 partner), 0 rejected; fresh check 84/84. 234 benchmark1000 + 276 graph tests pass.

## Full run v2 (user-run, reviewed 2026-11-02)

`story_v2`: 1,153 items (308 choice, 116 open, 582 order, 147 partner), every chapter has attribution items;
2 generation-time rejections (`name_in_quote` via an alias; fixed in v3); fresh check 1,153/1,153.
`story_profile_v3`: dialogue, character and story-order targets met; remaining shortfall 435 (multi-hop 205, event 160, contrast 70).

## Bounded verification v3 (2026-11-02)

Blue Exorcist c002, Assassination Classroom c001, Black Clover c001, JoJo c001: 118 items (14 next-speech partner,
8 shared character), 0 rejected; fresh check 118/118. Estimated full yield ~250 multi-hop items (67 in 13 sampled chapters).
236 benchmark1000 + 276 graph tests pass.

## Full run v3 (user-run, reviewed 2026-11-02)

`story_v3`: 1,364 items (126 next-speech partner, 87 shared character), 0 rejected, fresh check 1,364/1,364.
`story_profile_v4`: multi-hop target met (228 natural; 243 with ≥3 certified hops, was 30). Remaining shortfall 230 (event 160, contrast 70).

## Bounded verification v4 (2026-11-02)

Blue Exorcist c002, Assassination Classroom c001, Black Clover c001, One Piece c001: 157 items incl. 19 pairs (12 choice,
7 partner), 0 rejected, fresh check 157/157. After the inner-quote fix: Blue Exorcist c002 + One Piece c001, 95 items, check 95/95.
237 benchmark1000 + 276 graph tests pass.

## Limits
- The quote is shown as the normalized OCR consensus (lowercase). Qwen wording later (S10) may restore casing.
- Distinctiveness relies on the text boxes being complete. Pages with open text-box coverage can hide an unboxed duplicate. This uses the same `closed_assumed` acceptance as the rest of the graph.
- Human review is still pending for all items (agreed post-Qwen stage).

## Display names (`--display-names`, display_names.1, 2026-11-30)

Opt-in for `story-pilot`, `event-pilot`, `expand-pilot`, `experimental-pilot` and `prepare-freegen`:
`--display-names configs/benchmark1000/display_names_v1.json`. Code: `story_names.py`; the config is pinned by hash in
the store settings, and `check-story` re-applies it.

- **Shown name:** always the full dataset name ("Rin Okumura", "Monkey D. Luffy"). Name parts are never shown.
- **Usable character:** the full name or a real name part was read by both OCR models (CKG-2 v1) anywhere in the
  chapter.
- **Parts that never count:**
  - stopwords;
  - blocked ordinary words ("lord", "death", "clover");
  - parts shared with another character of the chapter ("Okumura", "Kamado").
- **Role descriptions** (36 reviewed dataset labels, incl. the Chainsaw Man devils, written only as "a ___ devil" such as "Lord of the Coast", "Orphanage Owner", "Moritaka's mom")
  are not names. They are filtered out of name options and answers.
- **Evaluation:** `answer.accepted_forms` holds the full name plus the parts unique to that character in the chapter.
- **Result:** 182 usable chapter-characters. 37 role-description entries and 7 names whose only visible word is blocked
  are excluded.
- **Old stores:** without the flag, behaviour is unchanged, and old stores re-check as before.
- **Why:** v1 split every name into words, so "the" in ordinary text made "Lord of the Coast" display as "the". About
  440 items showed such words.

## Complexity certificate and event coverage (story_complexity.1, 2026-11-30)

Fixes for findings 1–3 of the 2026-11-05 review. All changes are in the checker, so existing stores are re-checked,
not rebuilt.

- **Complexity labels** (`story_check.RULES` / `certify`):
  - Each family has one fixed rule: `operations` (lookups), `depth` (longest chain of dependent lookups) and `pages`
    (taken from the item's own evidence lines, events and next page).
  - `story_hops` must equal operations, and `necessary_pages` must equal pages (`complexity_hops`, `complexity_pages`).
  - A label set to 99 is now rejected.
  - `shared_character` also needs both pages to be necessary: each page alone must show at least 2 named characters
    (`page_not_necessary`).
- **Event actor choice:**
  - "Not drawn on the event page" needs closed `char_boxes` and `names` coverage on that page (`coverage_open`).
  - The event's character must be drawn there (`event_actor_not_drawn`).
- **Profile fields:**
  - `depth` and `necessary_pages`;
  - `shortcut: presence_only` for `event_actor_choice` (all 3 distractors are absent from the page, so presence alone
    solves it).
- **Re-check of every store:**
  - story_v5 1,510/1,522 and story_v4 1,636/1,648: the 12 failures are `page_not_necessary`;
  - events v1/v2, expand_v2, experimental_v2 and freegen_pilot_full: all pass;
  - every declared label matched its certificate.

## Relational families X2 (`relational-pilot`, story_relational.1, 2026-11-30)

Code: `story_relational.py`. Independent checker: `story_relational_check.py`, which rebuilds every relation from raw
H/V facts. Human facts only; no page numbers. Every negative claim needs closed coverage.

| Family | Form | Category / tag |
|---|---|---|
| `clue_puzzle` | "One named character fits all of these clues. (1) They are drawn on the page where someone says "…". (2) They speak on the page where someone else says "…". (3) They are not drawn on the page where someone says "…". Who is it?" | multi_hop, `long_relational` |
| `same_speaker` | "Which of these lines is said by the same character who says "…"?" with four lines from distant pages | multi_hop (distant co-reference) |
| `relation_check` | five statements ("the character who says A is drawn / also speaks on the page where someone says B"); answer = numbers of the false ones; false ones are near misses (within 2 pages) | multi_hop |
| `relation_walk` | quote → speaker → next speaking page → only other named character → their next speaking page → answer | **not generated** (see below) |

**Clue puzzles:**
- Built target-first.
- Clue kinds: drawn / speaks (someone else's line) / drawn but silent / not drawn. Each clue sits on a distinct page,
  and the page span is at least 5.
- Exactly one of all named (non-generic) characters of the chapter fits. Readability doesn't matter here, so a
  character whose name is never written can't also fit.
- Every clue is necessary: dropping any clue leaves at least 2 candidates.
- At least one clue is positive, and the target never says an anchor line.
- At most 2 puzzles per target, and two puzzles share at most one anchor line.

**Relation walk:** disabled after the 6-chapter pilot. Every walk returned to the start character, because
conversations alternate between two people, so "the speaker of the quote" would solve them all.

**Pilot, 6 chapters:**

| Family | Items | Re-check |
|---|---:|---|
| clue_puzzle | 28 (all `long_relational`) | pass |
| same_speaker | 48 | pass |
| relation_check | 42 | pass |
| **Total** | **130** | **130/130** |

The supply limit is that only 3–6 characters per chapter have a readable name.

**Line-answer clue puzzles** (`clue_puzzle_line`, opt-in with `--line-puzzles`, 2026-11-30): the same clues, but the
answer is one of four lines: "Which of these lines is said by that character?"

- **Target:** any named character that has a quotable line, so a readable name is not required. Role descriptions are
  never targets, but uniqueness still counts them.
- **Clues:** at most one "not drawn" clue.
- **Wrong options:** lines by three other characters on distinct pages, near misses (fail exactly one clue) first.
- **Pilot, 6 chapters:** 25 puzzles, all `long_relational`, 143/143 re-check; 16 of them use 3 near-miss distractors.
- **Effect:** more chapters get long relational questions.

## Unnamed-people rule (`--choice-when-unnamed`, 2026-12-02)

User decision: a question asking for a named character drawn on a page is ambiguous when unnamed people (annotated
"none") are also drawn on the page(s) the answer depends on. A reader cannot always tell which figures the story names.

**Which pages count:**
- conversation partner: the line's page;
- next speech partner: the next speaking page;
- shared character: both pages;
- clue puzzle: the pages of its positive clues (drawn / speaks / silent).

**What happens:**
- **Unnamed people on those pages:** the question gets four named options. The wrong options provably fail:
  - not drawn on that page, and not the speaker (partner questions);
  - not drawn on both pages (shared character);
  - not the target (clue puzzle).
- **Otherwise:** the question stays open.
- **No 3 readable wrong options:** the question is dropped.
- **Partner contrast pairs:** if either member is ambiguous, both members get the same four options (both answers plus
  two characters on neither page), so the pair keeps one form.
- `evidence.form_rule` / `unnamed_pages` / `pair_choice` record the decision. The checker (`story_check._choice_rule`,
  `check_pair`) recomputes it from raw facts.

**Pilot on 6 chapters:** 216 + 146 items, re-check 100%.

**Other-series wrong options (outside_names.1, 2026-12-03; `--outside-names`):** when a chapter has fewer than three
readable wrong names, the missing ones come from `configs/benchmark1000/outside_names_v1.json` (well-known characters
of other series). Same-series characters are never used (an unnamed person could be one of them). A name is allowed only
if none of its words is written in any OCR reading of the chapter or in its characters' names. Options carry
`other_series: true`; the checker re-derives the allowed set from the pinned list.

**Old pool:** character questions with unnamed people are corrected by `pool-fix` (4 options), not tagged (2026-12-03).

## Display names v2 (2026-12-04, `configs/benchmark1000/display_names_v2.json`)

User decision: show each name the way the chapter writes it. If the full name is written (together, or its parts on
different pages), the full name is shown; otherwise only the written parts unique to the character (e.g. "Kayano" for
Kaede Kayano). Of 179 usable characters: 92 full name, 87 chapter form. Every shown word is written in the chapter.
Blocked words (e.g. "Monkey") never count as evidence but are still name words. The overlay records `full_name`,
`chapter_name` and `written_forms` (form -> pages). The other-series list is rebuilt with these names
(`outside_names_v2.json`). The scorer reports chapter score, ground-truth score and unwritten name parts.

## Added 2026-12-03: multi-answer and difference questions (new questions; old ones unchanged)

User decisions: open "name all of them" questions where every candidate is named; difference questions instead of only
more/fewer; at most 12 per chapter and family, hardest first; tagged `added:2026-12` + kind for later separation;
official score exact, partial score extra.
- `sets-pilot` (story_sets.1, `story_sets.py` / `story_sets_check.py`): `partner_set`, `shared_set` (rules in the module
  docstring). Full test run: 67 + 72, re-check 100%.
- `page-pilot` (page_families.1, `page_families.py` / `page_families_check.py`): `constraint_set` (100),
  `text_difference` (597), `apps_difference` (534), re-check 100%.
- Hardest-first alone made 75% of differences equal to 1 and repeated the same group of names; so the same answer is
  allowed at most 3 times (differences) / 2 times (name sets) per chapter. After that the most common difference is 25%.

