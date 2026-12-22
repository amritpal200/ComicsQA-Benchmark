# Question wordings wordings.2: review page

Generated from real checked benchmark items (`wording.review`); config `configs/benchmark1000/wordings_v2.json` sha256 `21510baa1ebfaa03`.

For each type, one real question is shown with every wording. Only the question sentence changes; the options, the
counting rule and the answer hint after it are identical for every wording and are printed once. Wording numbers
are those stored on released questions.

## Rules

- Applied at release time to verified items. Stores, proofs and checks keep the canonical question; the release keeps it in `canonical_question`.
- `canonical` reproduces the current question stem exactly. A question gets a new wording only if its text parses with the canonical template and re-renders to the identical text; otherwise it keeps the canonical text (reported).
- Display = wording + the matched fixed tail (options block, counting rule, answer hint), unchanged, + `display_tail` if given.
- Wordings are assigned per type in a balanced deterministic rotation over a seeded hash of the source item ID (never the answer). Both members of a contrast pair get the same wording.
- Clue and statement sentences inside puzzles are rotated the same way, per sentence kind.
- Release IDs and duplicate detection use the canonical question, so IDs stay stable across wording versions.

## count_texts (12 wordings; used for: count_texts)

**Example** `cqa:ac416540a49177c6dcbc46d4` (hell-s-paradise-jigokuraku__c002), answer: `8`

- Canonical (current): How many pieces of dialogue or narration text are on page 5? This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.
- Fixed text after every wording: This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.

1. How many pieces of dialogue or narration text are on page 5?
2. How many pieces of dialogue or narration text does page 5 contain?
3. Count the pieces of dialogue or narration text on page 5. How many are there?
4. On page 5, how many separate pieces of dialogue or narration text are there?
5. Look at page 5. How many pieces of dialogue or narration text does it have?
6. What is the total number of pieces of dialogue or narration text on page 5?
7. Page 5 may contain dialogue or narration text. How many separate pieces of it are there?
8. Counting only dialogue and narration, how many pieces of text are on page 5?
9. Find every piece of dialogue or narration text on page 5. How many are there?
10. Give the number of pieces of dialogue or narration text on page 5.
11. If you count the pieces of dialogue or narration text on page 5, what number do you get?
12. How many separate dialogue or narration texts can be found on page 5?

## count_apps (12 wordings; used for: count_apps)

**Example** `cqa:2cc092282c0e4571a9e8d198` (hell-s-paradise-jigokuraku__c002), answer: `6`

- Canonical (current): How many times are characters drawn on page 50? Count every character drawn, including people in the background and in crowds. If the same character appears in several panels, count each drawing separately.
- Fixed text after every wording: Count every character drawn, including people in the background and in crowds. If the same character appears in several panels, count each drawing separately.

1. How many times are characters drawn on page 50?
2. How many individual character drawings are there on page 50?
3. Counting every appearance separately, how many times are characters drawn on page 50?
4. How many character appearances can you count across all panels on page 50?
5. Look at page 50. How many character drawings does it contain in total?
6. On page 50, count every drawing of a character. What is the total?
7. What is the total number of character drawings on page 50?
8. Across all panels of page 50, how many times is a character drawn?
9. Give the number of character drawings on page 50, counting each drawing separately.
10. If you count each drawing of a character on page 50 once, how many drawings are there?
11. How many separate drawings of characters appear on page 50?
12. Page 50 shows characters in its panels. How many character drawings are there in total?

## line_count (12 wordings; used for: line_count)

**Example** `cqa:b74805300ab90d156ca297d5` (hell-s-paradise-jigokuraku__c001), answer: `6`

- Canonical (current): How many text regions on page 20 have Yamada Asaemon Sagiri as their speaker?
- Fixed text after every wording: (none) + clarification: Count each separate piece of text once, however many sentences or printed lines it contains.

1. How many separate pieces of text on page 20 have Yamada Asaemon Sagiri as their speaker?
2. How many separate pieces of text on page 20 are spoken by Yamada Asaemon Sagiri?
3. In how many individual pieces of text does Yamada Asaemon Sagiri speak on page 20?
4. On page 20, how many separate pieces of text have Yamada Asaemon Sagiri as the speaker?
5. Count the pieces of text on page 20 whose speaker is Yamada Asaemon Sagiri. How many are there?
6. Look at page 20. How many of its separate pieces of text are spoken by Yamada Asaemon Sagiri?
7. What is the number of separate pieces of text on page 20 that Yamada Asaemon Sagiri speaks?
8. Of the pieces of text on page 20, how many have Yamada Asaemon Sagiri as their speaker?
9. Give the number of separate pieces of text on page 20 spoken by Yamada Asaemon Sagiri.
10. How many pieces of text on page 20 belong to Yamada Asaemon Sagiri as the speaker?
11. Yamada Asaemon Sagiri may speak on page 20. In how many separate pieces of text does Yamada Asaemon Sagiri speak there?
12. Find every piece of text on page 20 whose speaker is Yamada Asaemon Sagiri. How many are there?

## compare_text_count (10 wordings; used for: compare_text_count)

**Example** `cqa:d33e028fb9a31403614307ee` (dragon-ball__c002), answer: `"fewer"`

- Canonical (current): Compared with page 11, does page 4 contain more pieces of dialogue or narration text, fewer, or the same number? This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.
- Fixed text after every wording: This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.

1. Compared with page 11, does page 4 contain more pieces of dialogue or narration text, fewer, or the same number?
2. Does page 4 have more, fewer, or the same number of pieces of dialogue or narration text as page 11?
3. Compared to page 11, does page 4 have more, fewer, or the same number of pieces of dialogue or narration text?
4. Relative to page 11, does page 4 contain more, fewer, or the same number of pieces of dialogue or narration text?
5. Is the number of pieces of dialogue or narration text on page 4 more than, fewer than, or the same as on page 11?
6. Look at pages 4 and 11. Does page 4 have more, fewer, or the same number of pieces of dialogue or narration text?
7. With page 11 as the reference, does page 4 contain more, fewer, or the same number of pieces of dialogue or narration text?
8. Are there more, fewer, or the same number of pieces of dialogue or narration text on page 4 as on page 11?
9. Page 4 compared with page 11: more pieces of dialogue or narration text, fewer, or the same number?
10. Compare page 4 with page 11. Does page 4 have more, fewer, or the same number of pieces of dialogue or narration text?

## text_difference (10 wordings; used for: text_difference)

**Example** `cqa:8d2e2255c049cacb1c9d1250` (dragon-ball__c002), answer: `2`

- Canonical (current): How many more pieces of dialogue or narration text are on page 11 than on page 6? This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.
- Fixed text after every wording: This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.

1. How many more pieces of dialogue or narration text are on page 11 than on page 6?
2. Page 11 has more pieces of dialogue or narration text than page 6. How many more?
3. By how many pieces of dialogue or narration text does page 11 exceed page 6?
4. How many fewer pieces of dialogue or narration text are on page 6 than on page 11?
5. Subtract the number of pieces of dialogue or narration text on page 6 from the number on page 11. What is the result?
6. Compared with page 6, how many extra pieces of dialogue or narration text does page 11 contain?
7. Count the pieces of dialogue or narration text on page 11 and on page 6. By how many is page 11 ahead?
8. Page 6 has fewer pieces of dialogue or narration text than page 11. How many fewer?
9. What is the number of pieces of dialogue or narration text on page 11 minus the number on page 6?
10. Taking page 6 as the reference, how many more pieces of dialogue or narration text does page 11 have?

## apps_difference (10 wordings; used for: apps_difference)

**Example** `cqa:8f13a5fcf4420877233b6371` (assassination-classroom__c002), answer: `2`

- Canonical (current): How many more times are characters drawn on page 16 than on page 6? Count every character drawn, including people in the background and in crowds. If the same character appears in several panels, count each drawing separately.
- Fixed text after every wording: Count every character drawn, including people in the background and in crowds. If the same character appears in several panels, count each drawing separately.

1. How many more times are characters drawn on page 16 than on page 6?
2. Page 16 has more character drawings than page 6. How many more?
3. By how many character drawings does page 16 exceed page 6?
4. How many fewer character drawings are on page 6 than on page 16?
5. Subtract the number of character drawings on page 6 from the number on page 16. What is the result?
6. Compared with page 6, how many extra character drawings does page 16 contain?
7. Count the character drawings on page 16 and on page 6. By how many is page 16 ahead?
8. Page 6 has fewer character drawings than page 16. How many fewer?
9. What is the number of character drawings on page 16 minus the number on page 6?
10. Taking page 6 as the reference, how many more character drawings does page 16 have?

## quote_speaker_depictions (8 wordings; used for: quote_speaker_depictions)

**Example** `cqa:2fb673a7ba8c65d6d903bc1e` (naruto__c001), answer: `3`

- Canonical (current): How many depictions of the speaker of the text region reading "...driving naruto over the edge..." on page 39 appear on that same page?
- Fixed text after every wording: (none)

1. How many depictions of the speaker of the text region reading "...driving naruto over the edge..." on page 39 appear on that same page?
2. On page 39, someone says "...driving naruto over the edge..." How many times is that speaker drawn on page 39?
3. How many times is the character who says "...driving naruto over the edge..." on page 39 drawn on that same page?
4. The line "...driving naruto over the edge..." is on page 39. How many drawings of its speaker does page 39 contain?
5. How many drawings on page 39 show the character who says "...driving naruto over the edge..." there?
6. Count the drawings of the speaker of "...driving naruto over the edge..." on page 39, the page of that line. How many are there?
7. Someone on page 39 says "...driving naruto over the edge..." How many times is this speaker pictured on page 39?
8. Page 39 contains the line "...driving naruto over the edge..." How many times is its speaker drawn on that page?

## who_says (12 wordings; used for: quote_speaker_choice, quote_speaker_open, name_trap)

**Example** `cqa:864bf0bf99eb244b0e26d8b3` (hell-s-paradise-jigokuraku__c002), answer: `"B"` = Eizen

- Canonical (current): Who says "what an atrocious way to end lives..."? Choose one: A) Gabimaru; B) Eizen; C) Adachi Matagoro; D) Sagiri.
- Fixed text after every wording: Choose one: A) Gabimaru; B) Eizen; C) Adachi Matagoro; D) Sagiri.

1. Who says "what an atrocious way to end lives..."?
2. Identify the speaker of "what an atrocious way to end lives..."
3. The line "what an atrocious way to end lives..." appears in this chapter. Who delivers it?
4. Which character is speaking when we read "what an atrocious way to end lives..."?
5. Find the dialogue "what an atrocious way to end lives..." and name its speaker.
6. Someone in this chapter says "what an atrocious way to end lives..." Who is it?
7. "what an atrocious way to end lives...": whose line is this?
8. Name the character who says "what an atrocious way to end lives..."
9. Who is the speaker of the line "what an atrocious way to end lives..."?
10. When a character says "what an atrocious way to end lives...", which character is it?
11. In this chapter, the words "what an atrocious way to end lives..." are spoken by whom?
12. Look for the line "what an atrocious way to end lives..." in the chapter. Which character says it?

## quote_speaker (8 wordings; used for: quote_speaker)

**Example** `cqa:509153445ec594082dc6131f` (oshi-no-ko__c002), answer: `"Ichigo"`

- Canonical (current): Who is the speaker of the text region reading "...is the liar to end all idols." on page 19?
- Fixed text after every wording: (none)

1. Who is the speaker of the text region reading "...is the liar to end all idols." on page 19?
2. On page 19, who says "...is the liar to end all idols."?
3. Identify the speaker of "...is the liar to end all idols." on page 19.
4. Page 19 contains the line "...is the liar to end all idols." Who says it?
5. Look at page 19. Which character is speaking when we read "...is the liar to end all idols."?
6. Name the character who says "...is the liar to end all idols." on page 19.
7. "...is the liar to end all idols." appears on page 19. Whose line is it?
8. Find the line "...is the liar to end all idols." on page 19 and name its speaker.

## single_speaker (5 wordings; used for: single_speaker)

**Example** `cqa:33f5e8aa5798bbe301d7c2b5` (black-clover__c002), answer: `"William"`

- Canonical (current): Who is the speaker of the only dialogue text region on page 11?
- Fixed text after every wording: (none)

1. Who is the speaker of the only dialogue text region on page 11?
2. Page 11 has only one piece of dialogue. Who says it?
3. There is a single piece of dialogue on page 11. Which character speaks it?
4. Identify the speaker of the only piece of dialogue on page 11.
5. Look at page 11, which has just one piece of dialogue. Whose line is it?

## name_speaker (3 wordings; used for: name_speaker)

**Example** `cqa:4824bee2280ca2de994783f1` (blue-exorcist__c002), answer: `"Yukio"`

- Canonical (current): Who is the speaker of the only text region containing the name form "Fujimoto" on page 46?
- Fixed text after every wording: (none)

1. Who is the speaker of the only text region containing the name form "Fujimoto" on page 46?
2. On page 46, exactly one piece of text contains the name "Fujimoto". Who says it?
3. Only one piece of text on page 46 contains the name "Fujimoto". Identify its speaker.

## script_error (8 wordings; used for: script_error)

**Example** `cqa:9022628c15c59f22d18f5860` (kuroko-s-basketball__c001), answer: `[1, 4]`

- Canonical (current): Here are six lines from this chapter, each shown with a speaker name. Exactly two of the names are wrong (they were swapped with each other). Which two lines have the wrong speaker? (1) Taiga Kagami: "then there's that other one, back from america" (2) Riko Aida: "hey... take off your shirt!!" (3) Taiga Kagami: "the best players have a unique scent to them." (4) Riko Aida: "like i care. crap..." (5) Riko Aida: "during games, it's not so much that he's reducing his own presence..." (6) Tetsuya Kuroko: "i'll be the shadow to your light..." Answer with the two line numbers.
- Fixed text after every wording: Answer with the two line numbers.

1. Here are six lines from this chapter, each shown with a speaker name. Exactly two of the names are wrong (they were swapped with each other). Which two lines have the wrong speaker? (1) Taiga Kagami: "then there's that other one, back from america" (2) Riko Aida: "hey... take off your shirt!!" (3) Taiga Kagami: "the best players have a unique scent to them." (4) Riko Aida: "like i care. crap..." (5) Riko Aida: "during games, it's not so much that he's reducing his own presence..." (6) Tetsuya Kuroko: "i'll be the shadow to your light..."
2. Someone wrote down who says these six lines from the chapter, but swapped the speaker names of exactly two lines. Which two lines have the wrong speaker? (1) Taiga Kagami: "then there's that other one, back from america" (2) Riko Aida: "hey... take off your shirt!!" (3) Taiga Kagami: "the best players have a unique scent to them." (4) Riko Aida: "like i care. crap..." (5) Riko Aida: "during games, it's not so much that he's reducing his own presence..." (6) Tetsuya Kuroko: "i'll be the shadow to your light..."
3. Check this script against the chapter. Two of the six speaker names were exchanged with each other, so exactly two lines are wrongly attributed. Which two? (1) Taiga Kagami: "then there's that other one, back from america" (2) Riko Aida: "hey... take off your shirt!!" (3) Taiga Kagami: "the best players have a unique scent to them." (4) Riko Aida: "like i care. crap..." (5) Riko Aida: "during games, it's not so much that he's reducing his own presence..." (6) Tetsuya Kuroko: "i'll be the shadow to your light..."
4. The six lines below come from this chapter. In exactly two of them the speaker names were swapped with each other. Find those two lines. (1) Taiga Kagami: "then there's that other one, back from america" (2) Riko Aida: "hey... take off your shirt!!" (3) Taiga Kagami: "the best players have a unique scent to them." (4) Riko Aida: "like i care. crap..." (5) Riko Aida: "during games, it's not so much that he's reducing his own presence..." (6) Tetsuya Kuroko: "i'll be the shadow to your light..."
5. (1) Taiga Kagami: "then there's that other one, back from america" (2) Riko Aida: "hey... take off your shirt!!" (3) Taiga Kagami: "the best players have a unique scent to them." (4) Riko Aida: "like i care. crap..." (5) Riko Aida: "during games, it's not so much that he's reducing his own presence..." (6) Tetsuya Kuroko: "i'll be the shadow to your light..." These six lines from the chapter are shown with speaker names. Exactly two names were swapped with each other. Which two lines have the wrong speaker?
6. A speaker list for six lines of this chapter contains exactly two errors: two names were swapped. Which two lines have the wrong speaker? (1) Taiga Kagami: "then there's that other one, back from america" (2) Riko Aida: "hey... take off your shirt!!" (3) Taiga Kagami: "the best players have a unique scent to them." (4) Riko Aida: "like i care. crap..." (5) Riko Aida: "during games, it's not so much that he's reducing his own presence..." (6) Tetsuya Kuroko: "i'll be the shadow to your light..."
7. Each of these six lines from the chapter is given with a speaker, but exactly two speakers were swapped with each other. Which lines are they? (1) Taiga Kagami: "then there's that other one, back from america" (2) Riko Aida: "hey... take off your shirt!!" (3) Taiga Kagami: "the best players have a unique scent to them." (4) Riko Aida: "like i care. crap..." (5) Riko Aida: "during games, it's not so much that he's reducing his own presence..." (6) Tetsuya Kuroko: "i'll be the shadow to your light..."
8. Find the two swapped speaker names. Six lines from this chapter follow, and exactly two of them show the wrong speaker. (1) Taiga Kagami: "then there's that other one, back from america" (2) Riko Aida: "hey... take off your shirt!!" (3) Taiga Kagami: "the best players have a unique scent to them." (4) Riko Aida: "like i care. crap..." (5) Riko Aida: "during games, it's not so much that he's reducing his own presence..." (6) Tetsuya Kuroko: "i'll be the shadow to your light..."

## line_of_character (10 wordings; used for: line_of_character)
Note: never presupposes that the character speaks; the option '<name> says nothing on that page' is part of {choices}

**Example** `cqa:33c04cf5e08ac22f9d38a773` (hell-s-paradise-jigokuraku__c002), answer: `"A"` = Aza Chobe says nothing on that page

- Canonical (current): On the page where someone says "i would've chosen that life, if i could.", which of these does Aza Chobe say? Choose one: A) Aza Chobe says nothing on that page; B) "so even without wielding a sword..."; C) "...those born into the yamada clan inherently subsist on the dead."; D) "...and makes medicine from the corpses of those executed.".
- Fixed text after every wording: Choose one: A) Aza Chobe says nothing on that page; B) "so even without wielding a sword..."; C) "...those born into the yamada clan inherently subsist on the dead."; D) "...and makes medicine from the corpses of those executed.".

1. On the page where someone says "i would've chosen that life, if i could.", what, if anything, does Aza Chobe say?
2. What, if anything, does Aza Chobe say on the page where someone says "i would've chosen that life, if i could."?
3. Find the page containing "i would've chosen that life, if i could." Which option correctly describes what Aza Chobe says on that page?
4. On the page where someone says "i would've chosen that life, if i could.", which option is true about Aza Chobe's dialogue?
5. Look at the page where someone says "i would've chosen that life, if i could." Which of these describes what Aza Chobe says there, if anything?
6. Which option matches Aza Chobe's dialogue on the page where someone says "i would've chosen that life, if i could."?
7. Someone says "i would've chosen that life, if i could." Which option correctly describes Aza Chobe's speech on that same page?
8. On the page with the line "i would've chosen that life, if i could.", does Aza Chobe say one of these lines or nothing at all?
9. Consider the page where someone says "i would've chosen that life, if i could." Which statement about Aza Chobe's dialogue on that page is correct?
10. Which option correctly gives what Aza Chobe says, if anything, on the page where someone says "i would've chosen that life, if i could."?

**Example** `cqa:cdb85e8c76599660ac89c693` (my-hero-academia__c001), answer: `"B"` = "i can't breathe! my body... getting weak..."

- Canonical (current): On the page where someone says "i'm just hijacking your body. calm down.", which of these does Izuku say? Choose one: A) Izuku says nothing on that page; B) "i can't breathe! my body... getting weak..."; C) "it'll only hurt for about 45 seconds... then it'll all be over."; D) "no point in trying that. i'm fluid, you see!!".
- Fixed text after every wording: Choose one: A) Izuku says nothing on that page; B) "i can't breathe! my body... getting weak..."; C) "it'll only hurt for about 45 seconds... then it'll all be over."; D) "no point in trying that. i'm fluid, you see!!".

1. On the page where someone says "i'm just hijacking your body. calm down.", what, if anything, does Izuku say?
2. What, if anything, does Izuku say on the page where someone says "i'm just hijacking your body. calm down."?
3. Find the page containing "i'm just hijacking your body. calm down." Which option correctly describes what Izuku says on that page?
4. On the page where someone says "i'm just hijacking your body. calm down.", which option is true about Izuku's dialogue?
5. Look at the page where someone says "i'm just hijacking your body. calm down." Which of these describes what Izuku says there, if anything?
6. Which option matches Izuku's dialogue on the page where someone says "i'm just hijacking your body. calm down."?
7. Someone says "i'm just hijacking your body. calm down." Which option correctly describes Izuku's speech on that same page?
8. On the page with the line "i'm just hijacking your body. calm down.", does Izuku say one of these lines or nothing at all?
9. Consider the page where someone says "i'm just hijacking your body. calm down." Which statement about Izuku's dialogue on that page is correct?
10. Which option correctly gives what Izuku says, if anything, on the page where someone says "i'm just hijacking your body. calm down."?

## speaker_table (8 wordings; used for: speaker_table, speaker_table_long)

**Example** `cqa:751bfbb3fbfbe8c3fbc0fde4` (black-clover__c002), answer: `["D", "D", "A", "C", "B", "C", "B", "A"]`

- Canonical (current): Who says each of these lines? Options: A) William; B) Sekke; C) Yami Sukehiro; D) Asta. Lines: (1) "his neck is thick!" (2) "i need to fight someone who looks strong and impress the captains!" (3) "it's the most basic method of moving about for a mage." (4) "...his physical ability is that good." (5) "don't hold back. i'm ready for ya!" (6) "you better appreciate your saved life." (7) "this is easy! just relax and go." (8) "the match is over when a competitor gives up or can't fight anymore." Answer with one letter per line, in order.
- Fixed text after every wording: Answer with one letter per line, in order.

1. Who says each of these lines? Options: A) William; B) Sekke; C) Yami Sukehiro; D) Asta. Lines: (1) "his neck is thick!" (2) "i need to fight someone who looks strong and impress the captains!" (3) "it's the most basic method of moving about for a mage." (4) "...his physical ability is that good." (5) "don't hold back. i'm ready for ya!" (6) "you better appreciate your saved life." (7) "this is easy! just relax and go." (8) "the match is over when a competitor gives up or can't fight anymore."
2. Match each line to its speaker. Speakers: A) William; B) Sekke; C) Yami Sukehiro; D) Asta. Lines: (1) "his neck is thick!" (2) "i need to fight someone who looks strong and impress the captains!" (3) "it's the most basic method of moving about for a mage." (4) "...his physical ability is that good." (5) "don't hold back. i'm ready for ya!" (6) "you better appreciate your saved life." (7) "this is easy! just relax and go." (8) "the match is over when a competitor gives up or can't fight anymore."
3. Each of these lines is said by one of these characters: A) William; B) Sekke; C) Yami Sukehiro; D) Asta. Give the speaker of each line. Lines: (1) "his neck is thick!" (2) "i need to fight someone who looks strong and impress the captains!" (3) "it's the most basic method of moving about for a mage." (4) "...his physical ability is that good." (5) "don't hold back. i'm ready for ya!" (6) "you better appreciate your saved life." (7) "this is easy! just relax and go." (8) "the match is over when a competitor gives up or can't fight anymore."
4. Lines: (1) "his neck is thick!" (2) "i need to fight someone who looks strong and impress the captains!" (3) "it's the most basic method of moving about for a mage." (4) "...his physical ability is that good." (5) "don't hold back. i'm ready for ya!" (6) "you better appreciate your saved life." (7) "this is easy! just relax and go." (8) "the match is over when a competitor gives up or can't fight anymore." For each line, which of these characters says it? Options: A) William; B) Sekke; C) Yami Sukehiro; D) Asta.
5. Assign a speaker to every line below. Possible speakers: A) William; B) Sekke; C) Yami Sukehiro; D) Asta. Lines: (1) "his neck is thick!" (2) "i need to fight someone who looks strong and impress the captains!" (3) "it's the most basic method of moving about for a mage." (4) "...his physical ability is that good." (5) "don't hold back. i'm ready for ya!" (6) "you better appreciate your saved life." (7) "this is easy! just relax and go." (8) "the match is over when a competitor gives up or can't fight anymore."
6. Here are some lines from this chapter and some characters (A) William; B) Sekke; C) Yami Sukehiro; D) Asta). Identify who says each line. Lines: (1) "his neck is thick!" (2) "i need to fight someone who looks strong and impress the captains!" (3) "it's the most basic method of moving about for a mage." (4) "...his physical ability is that good." (5) "don't hold back. i'm ready for ya!" (6) "you better appreciate your saved life." (7) "this is easy! just relax and go." (8) "the match is over when a competitor gives up or can't fight anymore."
7. Read these lines: (1) "his neck is thick!" (2) "i need to fight someone who looks strong and impress the captains!" (3) "it's the most basic method of moving about for a mage." (4) "...his physical ability is that good." (5) "don't hold back. i'm ready for ya!" (6) "you better appreciate your saved life." (7) "this is easy! just relax and go." (8) "the match is over when a competitor gives up or can't fight anymore." Which of these characters says each one? Options: A) William; B) Sekke; C) Yami Sukehiro; D) Asta.
8. For every line, pick its speaker from these options: A) William; B) Sekke; C) Yami Sukehiro; D) Asta. Lines: (1) "his neck is thick!" (2) "i need to fight someone who looks strong and impress the captains!" (3) "it's the most basic method of moving about for a mage." (4) "...his physical ability is that good." (5) "don't hold back. i'm ready for ya!" (6) "you better appreciate your saved life." (7) "this is easy! just relax and go." (8) "the match is over when a competitor gives up or can't fight anymore."

## next_appearance (10 wordings; used for: next_appearance)

**Example** `cqa:03375d4366eb924cdcfe6a1f` (spy-x-family__c001), answer: `51`

- Canonical (current): After Loid Forger appears on page 46, on which later page is this character next drawn?
- Fixed text after every wording: (none)

1. After Loid Forger appears on page 46, on which later page is this character next drawn?
2. Loid Forger is drawn on page 46. What is the first later page on which Loid Forger is drawn again?
3. On which page after page 46 is Loid Forger drawn next?
4. Starting from page 46, where Loid Forger is drawn, find the first later page that shows Loid Forger again. Which page is it?
5. What is the first page after page 46 that contains a drawing of Loid Forger?
6. Loid Forger appears in a drawing on page 46. Give the next page on which Loid Forger is drawn.
7. Looking forward from page 46, on which page is Loid Forger drawn for the first time again?
8. After page 46, on which page does Loid Forger next appear in a drawing?
9. Find the first later page after page 46 on which Loid Forger is drawn. Which page is it?
10. Page 46 shows Loid Forger. Which is the next page that shows Loid Forger?

## quote_speaker_next_page (5 wordings; used for: quote_speaker_next_page)

**Example** `cqa:cc4e70bfc37f49c273b676e6` (oshi-no-ko__c002), answer: `20`

- Canonical (current): After page 19, on which page is the speaker of the text region reading "...is the liar to end all idols." on page 19 next drawn?
- Fixed text after every wording: (none)

1. After page 19, on which page is the speaker of the text region reading "...is the liar to end all idols." on page 19 next drawn?
2. On page 19, someone says "...is the liar to end all idols." What is the first later page on which that character is drawn?
3. Someone says "...is the liar to end all idols." on page 19. On which page after page 19 is this speaker drawn next?
4. Find the speaker of "...is the liar to end all idols." on page 19. Which is the first page after page 19 that shows this character?
5. The line "...is the liar to end all idols." is on page 19. On which later page is its speaker drawn for the first time after that?

## character_constraints (8 wordings; used for: character_constraints)

**Example** `cqa:0949473df1a2d5c028ad6c5e` (assassination-classroom__c002), answer: `"Sugino"`

- Canonical (current): Which named character is drawn on page 22 and is a speaker on page 12?
- Fixed text after every wording: (none)

1. Which named character is drawn on page 22 and is a speaker on page 12?
2. Who is the named character that is drawn on page 22 and is a speaker on page 12?
3. Give the name of the named character who is drawn on page 22 and is a speaker on page 12.
4. Find the named character who is drawn on page 22 and is a speaker on page 12. Who is it?
5. Among the named characters, which one is drawn on page 22 and is a speaker on page 12?
6. Identify the named character who is drawn on page 22 and is a speaker on page 12.
7. Which of the chapter's named characters is drawn on page 22 and is a speaker on page 12?
8. Look for a named character who is drawn on page 22 and is a speaker on page 12. Which character is it?

## constraint_set (10 wordings; used for: constraint_set)

**Example** `cqa:29893ef5a511e6d362f07f3b` (one-piece__c001), answer: `["Higuma", "Makino"]`

- Canonical (current): Which named characters are speakers on page 25 and are speakers on page 39? Name all of them.
- Fixed text after every wording: (none)

1. Which named characters are speakers on page 25 and are speakers on page 39? Name all of them.
2. Name every named character who is a speaker on page 25 and is a speaker on page 39.
3. List all named characters that are speakers on page 25 and are speakers on page 39.
4. Find every named character who is a speaker on page 25 and is a speaker on page 39, and name them all.
5. Who are all the named characters that are speakers on page 25 and are speakers on page 39?
6. Give the names of all named characters who are speakers on page 25 and are speakers on page 39.
7. Identify each named character who is a speaker on page 25 and is a speaker on page 39.
8. Several named characters may fit. Name all named characters who are speakers on page 25 and are speakers on page 39.
9. Which of the chapter's named characters are speakers on page 25 and are speakers on page 39? Give a complete list.
10. Name each named character that is a speaker on page 25 and is a speaker on page 39.

## conversation_partner (10 wordings; used for: conversation_partner)

**Example** `cqa:fa7fd8d0fc57a1f5dc98bfdc` (hell-s-paradise-jigokuraku__c002), answer: `"B"` = Sagiri

- Canonical (current): Someone says "nope. not one bit...". Which other named character is drawn on the same page as this line? Choose one: A) Nurugai; B) Sagiri; C) Aza Chobe; D) Eizen.
- Fixed text after every wording: Choose one: A) Nurugai; B) Sagiri; C) Aza Chobe; D) Eizen.

1. Someone says "nope. not one bit..." Which other named character is drawn on the same page as this line?
2. On the page where someone says "nope. not one bit...", which named character other than the speaker is drawn?
3. Besides the speaker of "nope. not one bit...", which named character is drawn on the same page?
4. Find the page where someone says "nope. not one bit..." Which other named character is drawn there?
5. Which named character, apart from whoever says "nope. not one bit...", is drawn on that line's page?
6. The line "nope. not one bit..." is spoken on one page. Name the other named character drawn on that page.
7. Look at the page with the line "nope. not one bit..." Apart from its speaker, which named character is drawn?
8. Other than the character who says "nope. not one bit...", which named character is drawn on the same page?
9. Someone says "nope. not one bit..." Identify the other named character drawn on that same page.
10. Which other named character shares a page with the line "nope. not one bit..."?

## partner_set (10 wordings; used for: partner_set)

**Example** `cqa:8d9b340295ab63fdfedfb68a` (jojo-s-bizarre-adventure-part-1-phantom-blood__c002), answer: `["Dio Brando", "Jonathan Joestar"]`

- Canonical (current): Someone says "what are you two doing? hurry now.". Which other named characters are drawn on the same page as this line? Name all of them.
- Fixed text after every wording: (none)

1. Someone says "what are you two doing? hurry now." Which other named characters are drawn on the same page as this line? Name all of them.
2. On the page where someone says "what are you two doing? hurry now.", which named characters other than the speaker are drawn? Name all of them.
3. Besides the speaker of "what are you two doing? hurry now.", name every named character drawn on the same page.
4. Find the page where someone says "what are you two doing? hurry now." List all other named characters drawn there.
5. Apart from whoever says "what are you two doing? hurry now.", which named characters are drawn on that line's page? Give a complete list.
6. Look at the page with the line "what are you two doing? hurry now." Name all the named characters drawn there except its speaker.
7. Other than the character who says "what are you two doing? hurry now.", which named characters are drawn on the same page? Name each one.
8. Someone says "what are you two doing? hurry now." Give the names of all other named characters drawn on that same page.
9. List every named character, other than the speaker, drawn on the page where someone says "what are you two doing? hurry now."
10. Which other named characters share a page with the line "what are you two doing? hurry now."? Name all of them.

## same_speaker (10 wordings; used for: same_speaker)

**Example** `cqa:8120196376e23f21c3502726` (kagurabachi__c001), answer: `"C"` = get ready to freak out! look what i got!

- Canonical (current): Which of these lines is said by the same character who says "mostly katana i made before you were born, chihiro."? Choose one: A) "normally people do the talking."; B) "you're a hard worker, aren't you, chihiro?"; C) "get ready to freak out! look what i got!"; D) "have you ever seen sorcery?".
- Fixed text after every wording: Choose one: A) "normally people do the talking."; B) "you're a hard worker, aren't you, chihiro?"; C) "get ready to freak out! look what i got!"; D) "have you ever seen sorcery?".

1. Which of these lines is said by the same character who says "mostly katana i made before you were born, chihiro."?
2. The character who says "mostly katana i made before you were born, chihiro." also says one of these lines. Which one?
3. Which of these lines has the same speaker as "mostly katana i made before you were born, chihiro."?
4. Find another line by whoever says "mostly katana i made before you were born, chihiro." Which of these is it?
5. One of these lines comes from the same character who says "mostly katana i made before you were born, chihiro." Which one?
6. Which line below shares its speaker with "mostly katana i made before you were born, chihiro."?
7. Of these lines, which one is spoken by the speaker of "mostly katana i made before you were born, chihiro."?
8. Think of the character who says "mostly katana i made before you were born, chihiro." Which of these lines does this character say as well?
9. Which of these is another line of the character who says "mostly katana i made before you were born, chihiro."?
10. The speaker of "mostly katana i made before you were born, chihiro." says one more of these lines. Which?

## relation_check (8 wordings; used for: relation_check)

**Example** `cqa:a4f48d4252877c4ca65b2600` (assassination-classroom__c001), answer: `[3, 4]`

- Canonical (current): Read these five statements about the chapter. (1) The character who says "i never thought of myself as an assassin before..." also speaks on the page where someone says "but we're still class e.". (2) The character who says "of course, i can regenerate lost limbs and such in a few seconds." is drawn on the page where someone says "i'd kill for that chance!". (3) The character who says "please bring them to me when you're done." also speaks on the page where someone says "...is extremely confidential. this is a top secret operation, and i need your help.". (4) The character who says "i bet he wasn't expecting that!!" also speaks on the page where someone says "he doesn't get what it's like...". (5) The character who says "...if he really tried to escape us..." also speaks on the page where someone says "why did you polish it for them?!". Which statements are false? Answer with their numbers.
- Fixed text after every wording: Answer with their numbers.

1. Read these five statements about the chapter. (1) The character who says "i never thought of myself as an assassin before..." also speaks on the page where someone says "but we're still class e." (2) The character who says "of course, i can regenerate lost limbs and such in a few seconds." is drawn on the page where someone says "i'd kill for that chance!" (3) The character who says "please bring them to me when you're done." also speaks on the page where someone says "...is extremely confidential. this is a top secret operation, and i need your help." (4) The character who says "i bet he wasn't expecting that!!" also speaks on the page where someone says "he doesn't get what it's like..." (5) The character who says "...if he really tried to escape us..." also speaks on the page where someone says "why did you polish it for them?!" Which statements are false?
2. Here are five statements about this chapter, and at least one of them is false. (1) The character who says "i never thought of myself as an assassin before..." also speaks on the page where someone says "but we're still class e." (2) The character who says "of course, i can regenerate lost limbs and such in a few seconds." is drawn on the page where someone says "i'd kill for that chance!" (3) The character who says "please bring them to me when you're done." also speaks on the page where someone says "...is extremely confidential. this is a top secret operation, and i need your help." (4) The character who says "i bet he wasn't expecting that!!" also speaks on the page where someone says "he doesn't get what it's like..." (5) The character who says "...if he really tried to escape us..." also speaks on the page where someone says "why did you polish it for them?!" Which ones are false?
3. Check these five statements against the chapter. (1) The character who says "i never thought of myself as an assassin before..." also speaks on the page where someone says "but we're still class e." (2) The character who says "of course, i can regenerate lost limbs and such in a few seconds." is drawn on the page where someone says "i'd kill for that chance!" (3) The character who says "please bring them to me when you're done." also speaks on the page where someone says "...is extremely confidential. this is a top secret operation, and i need your help." (4) The character who says "i bet he wasn't expecting that!!" also speaks on the page where someone says "he doesn't get what it's like..." (5) The character who says "...if he really tried to escape us..." also speaks on the page where someone says "why did you polish it for them?!" Which of them are false?
4. (1) The character who says "i never thought of myself as an assassin before..." also speaks on the page where someone says "but we're still class e." (2) The character who says "of course, i can regenerate lost limbs and such in a few seconds." is drawn on the page where someone says "i'd kill for that chance!" (3) The character who says "please bring them to me when you're done." also speaks on the page where someone says "...is extremely confidential. this is a top secret operation, and i need your help." (4) The character who says "i bet he wasn't expecting that!!" also speaks on the page where someone says "he doesn't get what it's like..." (5) The character who says "...if he really tried to escape us..." also speaks on the page where someone says "why did you polish it for them?!" Some of these five statements about the chapter are false. Which ones?
5. Five statements about this chapter follow. (1) The character who says "i never thought of myself as an assassin before..." also speaks on the page where someone says "but we're still class e." (2) The character who says "of course, i can regenerate lost limbs and such in a few seconds." is drawn on the page where someone says "i'd kill for that chance!" (3) The character who says "please bring them to me when you're done." also speaks on the page where someone says "...is extremely confidential. this is a top secret operation, and i need your help." (4) The character who says "i bet he wasn't expecting that!!" also speaks on the page where someone says "he doesn't get what it's like..." (5) The character who says "...if he really tried to escape us..." also speaks on the page where someone says "why did you polish it for them?!" Find every false statement.
6. Below are five claims about the chapter. (1) The character who says "i never thought of myself as an assassin before..." also speaks on the page where someone says "but we're still class e." (2) The character who says "of course, i can regenerate lost limbs and such in a few seconds." is drawn on the page where someone says "i'd kill for that chance!" (3) The character who says "please bring them to me when you're done." also speaks on the page where someone says "...is extremely confidential. this is a top secret operation, and i need your help." (4) The character who says "i bet he wasn't expecting that!!" also speaks on the page where someone says "he doesn't get what it's like..." (5) The character who says "...if he really tried to escape us..." also speaks on the page where someone says "why did you polish it for them?!" Which claims are false?
7. Some of these statements about the chapter are true and some are false. (1) The character who says "i never thought of myself as an assassin before..." also speaks on the page where someone says "but we're still class e." (2) The character who says "of course, i can regenerate lost limbs and such in a few seconds." is drawn on the page where someone says "i'd kill for that chance!" (3) The character who says "please bring them to me when you're done." also speaks on the page where someone says "...is extremely confidential. this is a top secret operation, and i need your help." (4) The character who says "i bet he wasn't expecting that!!" also speaks on the page where someone says "he doesn't get what it's like..." (5) The character who says "...if he really tried to escape us..." also speaks on the page where someone says "why did you polish it for them?!" Which statements are false?
8. Verify these five statements using the chapter. (1) The character who says "i never thought of myself as an assassin before..." also speaks on the page where someone says "but we're still class e." (2) The character who says "of course, i can regenerate lost limbs and such in a few seconds." is drawn on the page where someone says "i'd kill for that chance!" (3) The character who says "please bring them to me when you're done." also speaks on the page where someone says "...is extremely confidential. this is a top secret operation, and i need your help." (4) The character who says "i bet he wasn't expecting that!!" also speaks on the page where someone says "he doesn't get what it's like..." (5) The character who says "...if he really tried to escape us..." also speaks on the page where someone says "why did you polish it for them?!" Which statements do not hold?

## clue_puzzle (8 wordings; used for: clue_puzzle)

**Example** `cqa:c9bf114de3ae1ce04bda3b6d` (blue-exorcist__c002), answer: `"A"` = Yukio

- Canonical (current): One named character fits all of these clues. (1) They speak on the page where someone else says "and he hasn't spoken to me.". (2) They are drawn on the page where someone says "...and protect people- including your big brother?". (3) They are drawn on the page where someone says "in ten years, rin will see much worse things.". Who is it? Choose one: A) Yukio; B) Mephisto; C) Fujimoto; D) Ichigo.
- Fixed text after every wording: Choose one: A) Yukio; B) Mephisto; C) Fujimoto; D) Ichigo.

1. One named character fits all of these clues. (1) They speak on the page where someone else says "and he hasn't spoken to me." (2) They are drawn on the page where someone says "...and protect people- including your big brother?" (3) They are drawn on the page where someone says "in ten years, rin will see much worse things." Who is it?
2. Exactly one named character fits every clue below. (1) They speak on the page where someone else says "and he hasn't spoken to me." (2) They are drawn on the page where someone says "...and protect people- including your big brother?" (3) They are drawn on the page where someone says "in ten years, rin will see much worse things." Who is it?
3. (1) They speak on the page where someone else says "and he hasn't spoken to me." (2) They are drawn on the page where someone says "...and protect people- including your big brother?" (3) They are drawn on the page where someone says "in ten years, rin will see much worse things." Exactly one named character fits all of these clues. Which character is it?
4. Use these clues to find a named character; only one fits them all. (1) They speak on the page where someone else says "and he hasn't spoken to me." (2) They are drawn on the page where someone says "...and protect people- including your big brother?" (3) They are drawn on the page where someone says "in ten years, rin will see much worse things." Who is it?
5. These clues describe exactly one named character. (1) They speak on the page where someone else says "and he hasn't spoken to me." (2) They are drawn on the page where someone says "...and protect people- including your big brother?" (3) They are drawn on the page where someone says "in ten years, rin will see much worse things." Identify that character.
6. Work out which named character matches every one of these clues. (1) They speak on the page where someone else says "and he hasn't spoken to me." (2) They are drawn on the page where someone says "...and protect people- including your big brother?" (3) They are drawn on the page where someone says "in ten years, rin will see much worse things." Who is it? (Exactly one named character fits.)
7. Clues to one named character: (1) They speak on the page where someone else says "and he hasn't spoken to me." (2) They are drawn on the page where someone says "...and protect people- including your big brother?" (3) They are drawn on the page where someone says "in ten years, rin will see much worse things." Who is it?
8. Each clue below is true for the same named character, and for no other. (1) They speak on the page where someone else says "and he hasn't spoken to me." (2) They are drawn on the page where someone says "...and protect people- including your big brother?" (3) They are drawn on the page where someone says "in ten years, rin will see much worse things." Name that character.

## clue_puzzle_line (8 wordings; used for: clue_puzzle_line)

**Example** `cqa:2da9f8ce1b0281d7d7d40aae` (jojo-s-bizarre-adventure-part-1-phantom-blood__c002), answer: `"D"` = and no one will mourn for me when they find my body...

- Canonical (current): One named character fits all of these clues. (1) They are not drawn on the page where someone says "i also have these.". (2) They are drawn on the page where someone says "shall we see his skill at boxing in an effort to get to know him?!". (3) They are drawn on the page where someone says "since dio arrived, i realized that i have been too lenient on you all these years! it is an embarrassment to me as your father! learn from dio! dio's manners are perfect!". Which of these lines is said by that character? Choose one: A) "i cannot find the words to express my thanks for your good will."; B) "i work in trade and there are times when i must leave the house."; C) "you'll have to place a bet."; D) "and no one will mourn for me when they find my body...".
- Fixed text after every wording: Choose one: A) "i cannot find the words to express my thanks for your good will."; B) "i work in trade and there are times when i must leave the house."; C) "you'll have to place a bet."; D) "and no one will mourn for me when they find my body...".

1. One named character fits all of these clues. (1) They are not drawn on the page where someone says "i also have these." (2) They are drawn on the page where someone says "shall we see his skill at boxing in an effort to get to know him?!" (3) They are drawn on the page where someone says "since dio arrived, i realized that i have been too lenient on you all these years! it is an embarrassment to me as your father! learn from dio! dio's manners are perfect!" Which of these lines is said by that character?
2. Exactly one named character fits every clue below. (1) They are not drawn on the page where someone says "i also have these." (2) They are drawn on the page where someone says "shall we see his skill at boxing in an effort to get to know him?!" (3) They are drawn on the page where someone says "since dio arrived, i realized that i have been too lenient on you all these years! it is an embarrassment to me as your father! learn from dio! dio's manners are perfect!" Which of these lines does that character say?
3. (1) They are not drawn on the page where someone says "i also have these." (2) They are drawn on the page where someone says "shall we see his skill at boxing in an effort to get to know him?!" (3) They are drawn on the page where someone says "since dio arrived, i realized that i have been too lenient on you all these years! it is an embarrassment to me as your father! learn from dio! dio's manners are perfect!" Exactly one named character fits all of these clues. Which of these lines belongs to that character?
4. Use these clues to find a named character; only one fits them all. (1) They are not drawn on the page where someone says "i also have these." (2) They are drawn on the page where someone says "shall we see his skill at boxing in an effort to get to know him?!" (3) They are drawn on the page where someone says "since dio arrived, i realized that i have been too lenient on you all these years! it is an embarrassment to me as your father! learn from dio! dio's manners are perfect!" Which of these lines does that character speak?
5. These clues describe exactly one named character. (1) They are not drawn on the page where someone says "i also have these." (2) They are drawn on the page where someone says "shall we see his skill at boxing in an effort to get to know him?!" (3) They are drawn on the page where someone says "since dio arrived, i realized that i have been too lenient on you all these years! it is an embarrassment to me as your father! learn from dio! dio's manners are perfect!" Which of these is a line by that character?
6. Clues to one named character: (1) They are not drawn on the page where someone says "i also have these." (2) They are drawn on the page where someone says "shall we see his skill at boxing in an effort to get to know him?!" (3) They are drawn on the page where someone says "since dio arrived, i realized that i have been too lenient on you all these years! it is an embarrassment to me as your father! learn from dio! dio's manners are perfect!" Which of these lines is said by that character?
7. Each clue below is true for the same named character, and for no other. (1) They are not drawn on the page where someone says "i also have these." (2) They are drawn on the page where someone says "shall we see his skill at boxing in an effort to get to know him?!" (3) They are drawn on the page where someone says "since dio arrived, i realized that i have been too lenient on you all these years! it is an embarrassment to me as your father! learn from dio! dio's manners are perfect!" Which of these lines comes from that character?
8. Work out which named character matches every clue. (1) They are not drawn on the page where someone says "i also have these." (2) They are drawn on the page where someone says "shall we see his skill at boxing in an effort to get to know him?!" (3) They are drawn on the page where someone says "since dio arrived, i realized that i have been too lenient on you all these years! it is an embarrassment to me as your father! learn from dio! dio's manners are perfect!" Which of these lines does that character say?

## next_speech_partner (10 wordings; used for: next_speech_partner)

**Example** `cqa:ba8f74eeb6a8ab14d8f4f8b9` (dr-stone__c001), answer: `"Yuzuriha"`

- Canonical (current): The character who says "i'm sorry i couldn't protect you myself!" speaks again later in the chapter. On the next page where this character speaks, which other named character is drawn?
- Fixed text after every wording: (none)

1. The character who says "i'm sorry i couldn't protect you myself!" speaks again later in the chapter. On the next page where this character speaks, which other named character is drawn?
2. Find the first later page where the speaker of "i'm sorry i couldn't protect you myself!" speaks again. Which other named character is drawn on that page?
3. After the line "i'm sorry i couldn't protect you myself!", its speaker speaks again later. On the first such later page, which other named character is drawn?
4. Follow the character who says "i'm sorry i couldn't protect you myself!" to the next page on which they speak. Which other named character is drawn there?
5. Someone says "i'm sorry i couldn't protect you myself!" Go to the first later page where the same character speaks again. Which other named character is drawn on it?
6. On the next page after the line "i'm sorry i couldn't protect you myself!" where its speaker speaks again, which other named character is drawn?
7. The speaker of "i'm sorry i couldn't protect you myself!" next speaks on a later page. On that first later speaking page, which other named character is drawn?
8. Starting from the line "i'm sorry i couldn't protect you myself!", find the next page where its speaker has a line. Apart from that speaker, which named character is drawn on that page?
9. Track whoever says "i'm sorry i couldn't protect you myself!" to their next speaking page. Which other named character is drawn there?
10. Take the character who says "i'm sorry i couldn't protect you myself!" On the first later page where this character speaks, which other named character is drawn?

## shared_set (10 wordings; used for: shared_set)

**Example** `cqa:224f148c39676c4d21928800` (jojo-s-bizarre-adventure-part-1-phantom-blood__c002), answer: `["Dio Brando", "Jonathan Joestar"]`

- Canonical (current): Which named characters are drawn both on the page where someone says "what are you two doing? hurry now." and on the page where someone says "we know his name and face, but what of his personality?!"? Name all of them.
- Fixed text after every wording: (none)

1. Which named characters are drawn both on the page where someone says "what are you two doing? hurry now." and on the page where someone says "we know his name and face, but what of his personality?!"? Name all of them.
2. Someone says "what are you two doing? hurry now." on one page and someone says "we know his name and face, but what of his personality?!" on another. Name every named character drawn on both pages.
3. Find the page with "what are you two doing? hurry now." and the page with "we know his name and face, but what of his personality?!" List all named characters drawn on both of them.
4. Name all named characters who are drawn on the page where someone says "what are you two doing? hurry now." and also on the page where someone says "we know his name and face, but what of his personality?!"
5. Compare the page where someone says "what are you two doing? hurry now." with the page where someone says "we know his name and face, but what of his personality?!" Which named characters are drawn on both? Give a complete list.
6. Which named characters do the pages of the lines "what are you two doing? hurry now." and "we know his name and face, but what of his personality?!" have in common? Name all of them.
7. Give the names of all named characters drawn on both pages: the one where someone says "what are you two doing? hurry now." and the one where someone says "we know his name and face, but what of his personality?!"
8. Two pages: one where someone says "what are you two doing? hurry now.", one where someone says "we know his name and face, but what of his personality?!" Who are all the named characters drawn on both?
9. List every named character that is drawn on the page with the line "what are you two doing? hurry now." as well as on the page with the line "we know his name and face, but what of his personality?!"
10. Identify all named characters drawn on both the page of "what are you two doing? hurry now." and the page of "we know his name and face, but what of his personality?!"

## shared_character (8 wordings; used for: shared_character)

**Example** `cqa:6b4de3ee96d9a3a5bd88a117` (hunter-x-hunter__c001), answer: `"B"` = Mito

- Canonical (current): Which named character is drawn both on the page where someone says "a parting gift, gon." and on the page where someone says "one look at the gleam in his eyes and you know..."? Choose one: A) Kon; B) Mito; C) Kite; D) Izuku.
- Fixed text after every wording: Choose one: A) Kon; B) Mito; C) Kite; D) Izuku.

1. Which named character is drawn both on the page where someone says "a parting gift, gon." and on the page where someone says "one look at the gleam in his eyes and you know..."?
2. Someone says "a parting gift, gon." on one page and someone says "one look at the gleam in his eyes and you know..." on another. Which named character is drawn on both pages?
3. Find the page with "a parting gift, gon." and the page with "one look at the gleam in his eyes and you know..." Which named character is drawn on both of them?
4. Give the name of the named character who is drawn on the page where someone says "a parting gift, gon." and also on the page where someone says "one look at the gleam in his eyes and you know..."
5. Compare the page where someone says "a parting gift, gon." with the page where someone says "one look at the gleam in his eyes and you know..." Which named character is drawn on both?
6. Which named character do the pages of the lines "a parting gift, gon." and "one look at the gleam in his eyes and you know..." have in common?
7. Two pages: one where someone says "a parting gift, gon.", one where someone says "one look at the gleam in his eyes and you know..." Who is the named character drawn on both?
8. Identify the named character drawn on both the page of "a parting gift, gon." and the page of "one look at the gleam in his eyes and you know..."

## quote_order (8 wordings; used for: quote_order)
Note: order of appearance in the chapter (presentation order), not story time

**Example** `cqa:7db55e19b540e0177f1edbb5` (dr-stone__c002), answer: `["A", "C", "D", "B"]`

- Canonical (current): Put these lines in the order they appear in the chapter, first to last: A) "people can eat just about anything if it's salted."; B) "nothing left to do but to do it!"; C) "explaining in detail would be a pain, so i won't."; D) "you mean there are some things...". Answer with the four letters.
- Fixed text after every wording: Answer with the four letters.

1. Put these lines in the order they appear in the chapter, first to last: A) "people can eat just about anything if it's salted."; B) "nothing left to do but to do it!"; C) "explaining in detail would be a pain, so i won't."; D) "you mean there are some things...".
2. Arrange these lines in the order in which they appear in the chapter, earliest first: A) "people can eat just about anything if it's salted."; B) "nothing left to do but to do it!"; C) "explaining in detail would be a pain, so i won't."; D) "you mean there are some things...".
3. These lines come from different pages of the chapter. Order them by where they appear, first to last: A) "people can eat just about anything if it's salted."; B) "nothing left to do but to do it!"; C) "explaining in detail would be a pain, so i won't."; D) "you mean there are some things...".
4. A) "people can eat just about anything if it's salted."; B) "nothing left to do but to do it!"; C) "explaining in detail would be a pain, so i won't."; D) "you mean there are some things...". In what order do these lines appear in the chapter, from first to last?
5. Reading the chapter from the start, in which order do you meet these lines? A) "people can eat just about anything if it's salted."; B) "nothing left to do but to do it!"; C) "explaining in detail would be a pain, so i won't."; D) "you mean there are some things...".
6. Sort these lines by their position in the chapter, from the first to appear to the last: A) "people can eat just about anything if it's salted."; B) "nothing left to do but to do it!"; C) "explaining in detail would be a pain, so i won't."; D) "you mean there are some things...".
7. These lines are shuffled. Restore the order in which they appear in the chapter: A) "people can eat just about anything if it's salted."; B) "nothing left to do but to do it!"; C) "explaining in detail would be a pain, so i won't."; D) "you mean there are some things...".
8. Which of these lines appears first in the chapter, which next, and so on? A) "people can eat just about anything if it's salted."; B) "nothing left to do but to do it!"; C) "explaining in detail would be a pain, so i won't."; D) "you mean there are some things...".

## event_order (8 wordings; used for: event_order)
Note: order in which moments are SHOWN in the chapter; the canonical 'happen' could be read as story time (flashbacks), so it is not used for display

**Example** `cqa:7f6e8151494980d05a9a70dc` (bleach__c002), answer: `["B", "A", "D", "C"]`

- Canonical (current): Put these moments in the order they happen in the chapter, first to last: A) On the left, someone with spiky blond hair, wearing a school uniform, is seen from the back and side, leaning slightly forward with a closed-eye, smug expression. B) On the left, someone with shoulder-length dark hair and a school uniform smiles broadly, eyes closed in amusement. C) Someone with spiky blond hair, wearing a long black robe with a white sash, stands in the center foreground, facing forward with an angry expression, mouth open as if shouting. D) To the right, someone with dark, messy hair and a sleeveless top is recoiling, head tilted back, mouth open in a scream, hands raised defensively near the face. Answer with the four letters.
- Fixed text after every wording: Answer with the four letters.

1. Put these moments in the order they are shown in the chapter, first to last: A) On the left, someone with spiky blond hair, wearing a school uniform, is seen from the back and side, leaning slightly forward with a closed-eye, smug expression. B) On the left, someone with shoulder-length dark hair and a school uniform smiles broadly, eyes closed in amusement. C) Someone with spiky blond hair, wearing a long black robe with a white sash, stands in the center foreground, facing forward with an angry expression, mouth open as if shouting. D) To the right, someone with dark, messy hair and a sleeveless top is recoiling, head tilted back, mouth open in a scream, hands raised defensively near the face.
2. In what order are these moments presented in the chapter, from first to last? A) On the left, someone with spiky blond hair, wearing a school uniform, is seen from the back and side, leaning slightly forward with a closed-eye, smug expression. B) On the left, someone with shoulder-length dark hair and a school uniform smiles broadly, eyes closed in amusement. C) Someone with spiky blond hair, wearing a long black robe with a white sash, stands in the center foreground, facing forward with an angry expression, mouth open as if shouting. D) To the right, someone with dark, messy hair and a sleeveless top is recoiling, head tilted back, mouth open in a scream, hands raised defensively near the face.
3. Arrange these moments in the order in which they appear in the chapter, earliest first: A) On the left, someone with spiky blond hair, wearing a school uniform, is seen from the back and side, leaning slightly forward with a closed-eye, smug expression. B) On the left, someone with shoulder-length dark hair and a school uniform smiles broadly, eyes closed in amusement. C) Someone with spiky blond hair, wearing a long black robe with a white sash, stands in the center foreground, facing forward with an angry expression, mouth open as if shouting. D) To the right, someone with dark, messy hair and a sleeveless top is recoiling, head tilted back, mouth open in a scream, hands raised defensively near the face.
4. These moments are drawn on different pages. Order them by where they appear in the chapter, first to last: A) On the left, someone with spiky blond hair, wearing a school uniform, is seen from the back and side, leaning slightly forward with a closed-eye, smug expression. B) On the left, someone with shoulder-length dark hair and a school uniform smiles broadly, eyes closed in amusement. C) Someone with spiky blond hair, wearing a long black robe with a white sash, stands in the center foreground, facing forward with an angry expression, mouth open as if shouting. D) To the right, someone with dark, messy hair and a sleeveless top is recoiling, head tilted back, mouth open in a scream, hands raised defensively near the face.
5. A) On the left, someone with spiky blond hair, wearing a school uniform, is seen from the back and side, leaning slightly forward with a closed-eye, smug expression. B) On the left, someone with shoulder-length dark hair and a school uniform smiles broadly, eyes closed in amusement. C) Someone with spiky blond hair, wearing a long black robe with a white sash, stands in the center foreground, facing forward with an angry expression, mouth open as if shouting. D) To the right, someone with dark, messy hair and a sleeveless top is recoiling, head tilted back, mouth open in a scream, hands raised defensively near the face. In which order are these moments shown in the chapter, from first to last?
6. Reading the chapter from the start, in which order do you see these moments? A) On the left, someone with spiky blond hair, wearing a school uniform, is seen from the back and side, leaning slightly forward with a closed-eye, smug expression. B) On the left, someone with shoulder-length dark hair and a school uniform smiles broadly, eyes closed in amusement. C) Someone with spiky blond hair, wearing a long black robe with a white sash, stands in the center foreground, facing forward with an angry expression, mouth open as if shouting. D) To the right, someone with dark, messy hair and a sleeveless top is recoiling, head tilted back, mouth open in a scream, hands raised defensively near the face.
7. Sort these moments by their position in the chapter, from the first shown to the last: A) On the left, someone with spiky blond hair, wearing a school uniform, is seen from the back and side, leaning slightly forward with a closed-eye, smug expression. B) On the left, someone with shoulder-length dark hair and a school uniform smiles broadly, eyes closed in amusement. C) Someone with spiky blond hair, wearing a long black robe with a white sash, stands in the center foreground, facing forward with an angry expression, mouth open as if shouting. D) To the right, someone with dark, messy hair and a sleeveless top is recoiling, head tilted back, mouth open in a scream, hands raised defensively near the face.
8. These moments are shuffled. Restore the order in which the chapter shows them: A) On the left, someone with spiky blond hair, wearing a school uniform, is seen from the back and side, leaning slightly forward with a closed-eye, smug expression. B) On the left, someone with shoulder-length dark hair and a school uniform smiles broadly, eyes closed in amusement. C) Someone with spiky blond hair, wearing a long black robe with a white sash, stands in the center foreground, facing forward with an angry expression, mouth open as if shouting. D) To the right, someone with dark, messy hair and a sleeveless top is recoiling, head tilted back, mouth open in a scream, hands raised defensively near the face.

## event_actor_choice (6 wordings; used for: event_actor_choice)

**Example** `cqa:aaf544aafdffdf8c035edb5a` (spy-x-family__c001), answer: `"B"` = Nguyen

- Canonical (current): On the page where someone says "the mistake was endan- gering that child in the first place.", in the foreground on the left, which named character with short dark hair, wearing a dark long-sleeved top and a face mask, raises their right arm, pointing upward with an extended index finger? Choose one: A) Loid Forger; B) Nguyen; C) Karen; D) Edgar.
- Fixed text after every wording: Choose one: A) Loid Forger; B) Nguyen; C) Karen; D) Edgar.

1. On the page where someone says "the mistake was endan- gering that child in the first place.", in the foreground on the left, which named character with short dark hair, wearing a dark long-sleeved top and a face mask, raises their right arm, pointing upward with an extended index finger?
2. Look at the page with the line "the mistake was endan- gering that child in the first place." On that page, in the foreground on the left, which named character with short dark hair, wearing a dark long-sleeved top and a face mask, raises their right arm, pointing upward with an extended index finger?
3. Someone says "the mistake was endan- gering that child in the first place." On that same page, in the foreground on the left, which named character with short dark hair, wearing a dark long-sleeved top and a face mask, raises their right arm, pointing upward with an extended index finger?
4. Find the page where someone says "the mistake was endan- gering that child in the first place." There, in the foreground on the left, which named character with short dark hair, wearing a dark long-sleeved top and a face mask, raises their right arm, pointing upward with an extended index finger?
5. On the page containing the line "the mistake was endan- gering that child in the first place.", in the foreground on the left, which named character with short dark hair, wearing a dark long-sleeved top and a face mask, raises their right arm, pointing upward with an extended index finger?
6. Go to the page where "the mistake was endan- gering that child in the first place." is said. On it, in the foreground on the left, which named character with short dark hair, wearing a dark long-sleeved top and a face mask, raises their right arm, pointing upward with an extended index finger?

## joint_speaker_switch (6 wordings; used for: joint_speaker_switch)
Note: the ending (speaks next / next drawn) is the fixed tail, so both members of a contrast pair keep their own question with the same wording

**Example** `cqa:9bb288a3b900759a42efeab8` (kuroko-s-basketball__c001), answer: `19`

- Canonical (current): Consider the speakers of "one, two... we're up to ten." and "basketball in japan's pretty much the same...". Find the first page after both lines where both of these speakers speak. Exactly one other character also speaks on that page. On which later page does that character speak next?
- Fixed text after every wording: On which later page does that character speak next?

1. Consider the speakers of "one, two... we're up to ten." and "basketball in japan's pretty much the same..." Find the first page after both lines where both of these speakers speak. Exactly one other character also speaks on that page.
2. Two characters say "one, two... we're up to ten." and "basketball in japan's pretty much the same..." After both lines, find the first page where both of them speak. On that page exactly one other character also speaks.
3. Think of the characters who say "one, two... we're up to ten." and "basketball in japan's pretty much the same..." Go to the first page, after both lines, on which both of these characters speak. Exactly one other character speaks on that page as well.
4. Start from the lines "one, two... we're up to ten." and "basketball in japan's pretty much the same..." Their two speakers both speak again on a later page; take the first such page after both lines. Exactly one other character also speaks there.
5. Find the first page after the lines "one, two... we're up to ten." and "basketball in japan's pretty much the same..." where the speakers of both lines speak. Besides those two, exactly one other character speaks on that page.
6. The lines "one, two... we're up to ten." and "basketball in japan's pretty much the same..." have two different speakers. Look for the first page after both lines where both speakers have dialogue. One other character, and only one, also speaks on that page.

## derived_interval (6 wordings; used for: derived_interval)

**Example** `cqa:c7ed8e263ec1bf4e83982354` (bakuman__c002), answer: `2`

- Canonical (current): Consider the speakers of "and when that situation continues for seven years, it's no surprise that he'd want to hang himself." (the first speaker) and "huh? what, even you get jealous, saiko?" (the second speaker). Find the first page after both lines where both speakers speak. Then find the first later page where the first speaker speaks and the second speaker is not drawn. How many different characters speak on the pages strictly between those two pages? Count the two speakers too if they speak there.
- Fixed text after every wording: (none)

1. Consider the speakers of "and when that situation continues for seven years, it's no surprise that he'd want to hang himself." (the first speaker) and "huh? what, even you get jealous, saiko?" (the second speaker). Find the first page after both lines where both speakers speak. Then find the first later page where the first speaker speaks and the second speaker is not drawn. How many different characters speak on the pages strictly between those two pages? Count the two speakers too if they speak there.
2. Call the speaker of "and when that situation continues for seven years, it's no surprise that he'd want to hang himself." the first speaker and the speaker of "huh? what, even you get jealous, saiko?" the second speaker. After both lines, find the first page where both of them speak. From there, find the first later page where the first speaker speaks and the second speaker is not drawn. How many different characters speak on the pages strictly between these two pages, counting the two speakers if they speak there?
3. The first speaker says "and when that situation continues for seven years, it's no surprise that he'd want to hang himself."; the second speaker says "huh? what, even you get jealous, saiko?" Page one: the first page after both lines where both speakers speak. Page two: the first later page where the first speaker speaks and the second speaker is not drawn. Strictly between page one and page two, how many different characters speak? Include the two speakers if they speak there.
4. Let the first speaker be whoever says "and when that situation continues for seven years, it's no surprise that he'd want to hang himself." and the second speaker whoever says "huh? what, even you get jealous, saiko?" Find the first page after both lines on which both speak, and then the first later page on which the first speaker speaks while the second speaker is not drawn. Count the different characters who speak on the pages strictly between those two pages, the two speakers included if they speak there.
5. Find the first page after the lines "and when that situation continues for seven years, it's no surprise that he'd want to hang himself." (first speaker) and "huh? what, even you get jealous, saiko?" (second speaker) where both speakers speak. Then find the first later page where the first speaker speaks but the second speaker is not drawn. How many different characters speak strictly between those two pages? Count the two speakers as well if they speak there.
6. Two pages mark an interval. The start is the first page after the lines "and when that situation continues for seven years, it's no surprise that he'd want to hang himself." and "huh? what, even you get jealous, saiko?" where both of their speakers speak. The end is the first later page where the speaker of "and when that situation continues for seven years, it's no surprise that he'd want to hang himself." speaks and the speaker of "huh? what, even you get jealous, saiko?" is not drawn. How many different characters speak on the pages strictly between the start and the end, including those two speakers if they speak there?

## state_transition_page (6 wordings; used for: state_transition_page)

**Example** `cqa:06a21dcd0676c2f83d8c29fe` (assassination-classroom__c002), answer: `15`

- Canonical (current): Consider the speaker of "a coconut i bought in hawaii.". Find the first page after this line where that speaker is drawn but says nothing. On which later page does that speaker speak next?
- Fixed text after every wording: (none)

1. Consider the speaker of "a coconut i bought in hawaii." Find the first page after this line where that speaker is drawn but says nothing. On which later page does that speaker speak next?
2. Someone says "a coconut i bought in hawaii." After this line, find the first page where that speaker is drawn but says nothing. On which later page does that speaker speak next?
3. Follow the speaker of "a coconut i bought in hawaii." First find the first page after this line where they are drawn but say nothing. Then find the first later page where they speak. Which page is that?
4. Find the first page after "a coconut i bought in hawaii." where the speaker of that line is drawn but says nothing. What is the first later page where that speaker speaks?
5. After the line "a coconut i bought in hawaii.", its speaker is drawn but says nothing on some later page. Starting from the first such page, on which later page does that speaker speak next?
6. Take the speaker of "a coconut i bought in hawaii." and the first page after this line where that speaker is drawn but says nothing. On which page after that does the speaker next speak?

## temporal_bridge_rare (6 wordings; used for: temporal_bridge_rare)

**Example** `cqa:77cbb6ca33bf0a60950623f5` (jujutsu-kaisen__c002), answer: `"Sukuna"`

- Canonical (current): Consider the speakers of "this guy went to buy souvenirs!" (the first speaker) and "let me explain from the top." (the second speaker). On the pages strictly between these two lines, exactly one other character speaks on a page where the first speaker also speaks, and later on a page where the second speaker also speaks. Who is this character?
- Fixed text after every wording: (none)

1. Consider the speakers of "this guy went to buy souvenirs!" (the first speaker) and "let me explain from the top." (the second speaker). On the pages strictly between these two lines, exactly one other character speaks on a page where the first speaker also speaks, and later on a page where the second speaker also speaks. Who is this character?
2. Look at the pages strictly between the lines "this guy went to buy souvenirs!" (first speaker) and "let me explain from the top." (second speaker). Exactly one other character speaks on a page where the first speaker also speaks and, on a later page, where the second speaker also speaks. Name this character.
3. Consider the pages strictly between the lines "this guy went to buy souvenirs!" and "let me explain from the top." Which character, other than the speakers of these two lines, speaks on a page where the speaker of "this guy went to buy souvenirs!" also speaks and then on a later page where the speaker of "let me explain from the top." also speaks? Exactly one character fits.
4. Exactly one character links the speakers of "this guy went to buy souvenirs!" and "let me explain from the top.": on the pages strictly between these two lines, this character (not one of those two speakers) speaks on a page where the speaker of "this guy went to buy souvenirs!" also speaks, and later on a page where the speaker of "let me explain from the top." also speaks. Who is it?
5. The first speaker says "this guy went to buy souvenirs!"; the second speaker says "let me explain from the top." Strictly between these two lines, one other character speaks on a page where the first speaker also speaks and afterwards on a page where the second speaker also speaks. Only one character fits. Who?
6. On the pages strictly between "this guy went to buy souvenirs!" and "let me explain from the top.", find the one character other than their two speakers who speaks on a page where the speaker of "this guy went to buy souvenirs!" also speaks, and later on a page where the speaker of "let me explain from the top." also speaks. Who is it?

## next_line_speaker (8 wordings; used for: next_line_speaker)

**Example** `cqa:0a86db2321f5a60f9614f8c4` (kuroko-s-basketball__c001), answer: `"C"` = Taiga Kagami

- Canonical (current): Right after someone says "having a growth spurt?", who says the next line on the same page? Choose one: A) Takeda; B) Tetsuya Kuroko; C) Taiga Kagami; D) Riko Aida.
- Fixed text after every wording: Choose one: A) Takeda; B) Tetsuya Kuroko; C) Taiga Kagami; D) Riko Aida.

1. Right after someone says "having a growth spurt?", who says the next line on the same page?
2. Someone says "having a growth spurt?" In reading order, who says the very next line on that page?
3. On the same page, who speaks the line that comes immediately after "having a growth spurt?"?
4. Find the line "having a growth spurt?" Which character says the line right after it on the same page?
5. In reading order on that page, whose line directly follows "having a growth spurt?"?
6. The line "having a growth spurt?" is followed on the same page by another line. Who says that next line?
7. Identify the speaker of the line that comes immediately after "having a growth spurt?" on the same page.
8. After the line "having a growth spurt?", which character has the next line on that page?

## page_line_order (6 wordings; used for: page_line_order)

**Example** `cqa:40a4f71eef8b9697b21e4da5` (demon-slayer-kimetsu-no-yaiba__c002), answer: `["D", "C", "B", "A"]`

- Canonical (current): These four lines are on the same page. Put them in reading order, first to last: A) "...so don't get lost!"; B) "people really do disappear up there..."; C) "i'll be plenty careful."; D) "to get to mount sagiri, you first have to cross that mountain.". Answer with the four letters.
- Fixed text after every wording: Answer with the four letters.

1. These four lines are on the same page. Put them in reading order, first to last: A) "...so don't get lost!"; B) "people really do disappear up there..."; C) "i'll be plenty careful."; D) "to get to mount sagiri, you first have to cross that mountain.".
2. All four lines come from one page. In what order are they read, first to last? A) "...so don't get lost!"; B) "people really do disappear up there..."; C) "i'll be plenty careful."; D) "to get to mount sagiri, you first have to cross that mountain.".
3. A) "...so don't get lost!"; B) "people really do disappear up there..."; C) "i'll be plenty careful."; D) "to get to mount sagiri, you first have to cross that mountain.". These four lines share one page. Arrange them in reading order.
4. Here are four lines from the same page in mixed order. Restore their reading order: A) "...so don't get lost!"; B) "people really do disappear up there..."; C) "i'll be plenty careful."; D) "to get to mount sagiri, you first have to cross that mountain.".
5. Reading the page in the usual order, which of these four lines comes first, which next, and so on? A) "...so don't get lost!"; B) "people really do disappear up there..."; C) "i'll be plenty careful."; D) "to get to mount sagiri, you first have to cross that mountain.".
6. Order these four lines from a single page as a reader reads them, first to last: A) "...so don't get lost!"; B) "people really do disappear up there..."; C) "i'll be plenty careful."; D) "to get to mount sagiri, you first have to cross that mountain.".

## name_speaker_depictions (2 wordings; used for: name_speaker_depictions)

**Example** `cqa:264aaba81891e435208c171a` (blue-exorcist__c002), answer: `3`

- Canonical (current): How many depictions of the speaker of the only text region containing the name form "Fujimoto" on page 46 appear on that same page?
- Fixed text after every wording: (none)

1. On page 46, exactly one piece of text contains the name "Fujimoto". How many times is its speaker drawn on that page?
2. Only one piece of text on page 46 contains the name "Fujimoto". How many drawings of its speaker are on the same page?

## quote_order_long (5 wordings; used for: quote_order_long)

**Example** `cqa:0b929988a7ffda597c230f04` (spy-x-family__c002), answer: `["A", "F", "H", "C", "D", "E", "B", "G"]`

- Canonical (current): Put these eight lines in the order they appear in the chapter, first to last: A) "you're 27 years old now, aren't you?"; B) "may i ask you to help me do that, just this once?"; C) "where is she learning these words?"; D) "both parents deceased. one brother, several years younger."; E) "i know it's a lot to ask, but... i'd like to take you to a party."; F) "may i have the honor of taking your life?"; G) "instead of parting ways after the interview..."; H) "if we can find dirt on them, we can use it for leverage.". Answer with the eight letters.
- Fixed text after every wording: Answer with the eight letters.

1. Put these eight lines in the order they appear in the chapter, first to last: A) "you're 27 years old now, aren't you?"; B) "may i ask you to help me do that, just this once?"; C) "where is she learning these words?"; D) "both parents deceased. one brother, several years younger."; E) "i know it's a lot to ask, but... i'd like to take you to a party."; F) "may i have the honor of taking your life?"; G) "instead of parting ways after the interview..."; H) "if we can find dirt on them, we can use it for leverage.".
2. These eight lines come from different pages of the chapter. Order them by where they appear, first to last: A) "you're 27 years old now, aren't you?"; B) "may i ask you to help me do that, just this once?"; C) "where is she learning these words?"; D) "both parents deceased. one brother, several years younger."; E) "i know it's a lot to ask, but... i'd like to take you to a party."; F) "may i have the honor of taking your life?"; G) "instead of parting ways after the interview..."; H) "if we can find dirt on them, we can use it for leverage.".
3. A) "you're 27 years old now, aren't you?"; B) "may i ask you to help me do that, just this once?"; C) "where is she learning these words?"; D) "both parents deceased. one brother, several years younger."; E) "i know it's a lot to ask, but... i'd like to take you to a party."; F) "may i have the honor of taking your life?"; G) "instead of parting ways after the interview..."; H) "if we can find dirt on them, we can use it for leverage.". In what order do these eight lines appear in the chapter, from first to last?
4. Reading the chapter from the start, in which order do you meet these eight lines? A) "you're 27 years old now, aren't you?"; B) "may i ask you to help me do that, just this once?"; C) "where is she learning these words?"; D) "both parents deceased. one brother, several years younger."; E) "i know it's a lot to ask, but... i'd like to take you to a party."; F) "may i have the honor of taking your life?"; G) "instead of parting ways after the interview..."; H) "if we can find dirt on them, we can use it for leverage.".
5. These eight lines are shuffled. Restore the order in which they appear in the chapter: A) "you're 27 years old now, aren't you?"; B) "may i ask you to help me do that, just this once?"; C) "where is she learning these words?"; D) "both parents deceased. one brother, several years younger."; E) "i know it's a lot to ask, but... i'd like to take you to a party."; F) "may i have the honor of taking your life?"; G) "instead of parting ways after the interview..."; H) "if we can find dirt on them, we can use it for leverage.".

## event_order_long (4 wordings; used for: event_order_long)

**Example** `cqa:885194908f0ef8ab655ad782` (tokyo-ghoul__c001), answer: `["A", "C", "D", "F", "B", "E"]`

- Canonical (current): Put these six moments in the order they are shown in the chapter, first to last: A) On the left, someone with short dark hair, wearing a dark jacket over a striped shirt, sits slumped with a distressed expression, his face flushed and eyes wide. B) To her right, someone with short dark hair and a school uniform—dark jacket over a collared shirt—stands slightly hunched, holding a wrapped object close to his chest with both hands. C) On the left, someone with short, dark hair, wearing a dark vest over a light collared shirt, stands with their back mostly to the viewer, facing right. D) On the left, someone with short, dark hair and wide, circular eyes is shown in a state of shock or surprise, mouth open in a wide, jagged grin. E) In the background on the left, someone with long dark hair stands, wearing a light-colored dress with puffed sleeves and dark stockings. F) On the left, someone with shoulder-length dark hair and bangs sits in a chair, leaning forward with her hands clasped near her chest. Answer with the six letters.
- Fixed text after every wording: Answer with the six letters.

1. Put these six moments in the order they are shown in the chapter, first to last: A) On the left, someone with short dark hair, wearing a dark jacket over a striped shirt, sits slumped with a distressed expression, his face flushed and eyes wide. B) To her right, someone with short dark hair and a school uniform—dark jacket over a collared shirt—stands slightly hunched, holding a wrapped object close to his chest with both hands. C) On the left, someone with short, dark hair, wearing a dark vest over a light collared shirt, stands with their back mostly to the viewer, facing right. D) On the left, someone with short, dark hair and wide, circular eyes is shown in a state of shock or surprise, mouth open in a wide, jagged grin. E) In the background on the left, someone with long dark hair stands, wearing a light-colored dress with puffed sleeves and dark stockings. F) On the left, someone with shoulder-length dark hair and bangs sits in a chair, leaning forward with her hands clasped near her chest.
2. In what order are these six moments presented in the chapter, from first to last? A) On the left, someone with short dark hair, wearing a dark jacket over a striped shirt, sits slumped with a distressed expression, his face flushed and eyes wide. B) To her right, someone with short dark hair and a school uniform—dark jacket over a collared shirt—stands slightly hunched, holding a wrapped object close to his chest with both hands. C) On the left, someone with short, dark hair, wearing a dark vest over a light collared shirt, stands with their back mostly to the viewer, facing right. D) On the left, someone with short, dark hair and wide, circular eyes is shown in a state of shock or surprise, mouth open in a wide, jagged grin. E) In the background on the left, someone with long dark hair stands, wearing a light-colored dress with puffed sleeves and dark stockings. F) On the left, someone with shoulder-length dark hair and bangs sits in a chair, leaning forward with her hands clasped near her chest.
3. These six moments are drawn on different pages. Order them by where they appear in the chapter, first to last: A) On the left, someone with short dark hair, wearing a dark jacket over a striped shirt, sits slumped with a distressed expression, his face flushed and eyes wide. B) To her right, someone with short dark hair and a school uniform—dark jacket over a collared shirt—stands slightly hunched, holding a wrapped object close to his chest with both hands. C) On the left, someone with short, dark hair, wearing a dark vest over a light collared shirt, stands with their back mostly to the viewer, facing right. D) On the left, someone with short, dark hair and wide, circular eyes is shown in a state of shock or surprise, mouth open in a wide, jagged grin. E) In the background on the left, someone with long dark hair stands, wearing a light-colored dress with puffed sleeves and dark stockings. F) On the left, someone with shoulder-length dark hair and bangs sits in a chair, leaning forward with her hands clasped near her chest.
4. These six moments are shuffled. Restore the order in which the chapter shows them: A) On the left, someone with short dark hair, wearing a dark jacket over a striped shirt, sits slumped with a distressed expression, his face flushed and eyes wide. B) To her right, someone with short dark hair and a school uniform—dark jacket over a collared shirt—stands slightly hunched, holding a wrapped object close to his chest with both hands. C) On the left, someone with short, dark hair, wearing a dark vest over a light collared shirt, stands with their back mostly to the viewer, facing right. D) On the left, someone with short, dark hair and wide, circular eyes is shown in a state of shock or surprise, mouth open in a wide, jagged grin. E) In the background on the left, someone with long dark hair stands, wearing a light-colored dress with puffed sleeves and dark stockings. F) On the left, someone with shoulder-length dark hair and bangs sits in a chair, leaning forward with her hands clasped near her chest.

## script_error_long (4 wordings; used for: script_error_long)

**Example** `cqa:3f230488287dc0342bae225d` (kuroko-s-basketball__c001), answer: `[2, 9]`

- Canonical (current): Here are ten lines from this chapter, each shown with a speaker name. Exactly two of the names are wrong (they were swapped with each other). Which two lines have the wrong speaker? (1) Riko Aida: "and i can't even tell how much potential he's got..." (2) Riko Aida: "i'm not playing basketball just to have fun." (3) Taiga Kagami: "yours should be the scent of a real weakling, but..." (4) Taiga Kagami: "i'm pretty good at sizing up opponents too." (5) Tetsuya Kuroko: "i also wanted to face you." (6) Tetsuya Kuroko: "as well as your dunk." (7) Taiga Kagami: "strong opponents're better than weak ones!" (8) Riko Aida: "he was teiko middle school's invisible passing specialist!" (9) Taiga Kagami: "by employing misdirection, one can draw attention away from oneself and get the opponent to focus on the ball and other players." (10) Tetsuya Kuroko: "yeah. i'll do my best." Answer with the two line numbers.
- Fixed text after every wording: Answer with the two line numbers.

1. Here are ten lines from this chapter, each shown with a speaker name. Exactly two of the names are wrong (they were swapped with each other). Which two lines have the wrong speaker? (1) Riko Aida: "and i can't even tell how much potential he's got..." (2) Riko Aida: "i'm not playing basketball just to have fun." (3) Taiga Kagami: "yours should be the scent of a real weakling, but..." (4) Taiga Kagami: "i'm pretty good at sizing up opponents too." (5) Tetsuya Kuroko: "i also wanted to face you." (6) Tetsuya Kuroko: "as well as your dunk." (7) Taiga Kagami: "strong opponents're better than weak ones!" (8) Riko Aida: "he was teiko middle school's invisible passing specialist!" (9) Taiga Kagami: "by employing misdirection, one can draw attention away from oneself and get the opponent to focus on the ball and other players." (10) Tetsuya Kuroko: "yeah. i'll do my best."
2. Someone wrote down who says these ten lines from the chapter, but swapped the speaker names of exactly two lines. Which two lines have the wrong speaker? (1) Riko Aida: "and i can't even tell how much potential he's got..." (2) Riko Aida: "i'm not playing basketball just to have fun." (3) Taiga Kagami: "yours should be the scent of a real weakling, but..." (4) Taiga Kagami: "i'm pretty good at sizing up opponents too." (5) Tetsuya Kuroko: "i also wanted to face you." (6) Tetsuya Kuroko: "as well as your dunk." (7) Taiga Kagami: "strong opponents're better than weak ones!" (8) Riko Aida: "he was teiko middle school's invisible passing specialist!" (9) Taiga Kagami: "by employing misdirection, one can draw attention away from oneself and get the opponent to focus on the ball and other players." (10) Tetsuya Kuroko: "yeah. i'll do my best."
3. Check this script against the chapter. Two of the ten speaker names were exchanged with each other, so exactly two lines are wrongly attributed. Which two? (1) Riko Aida: "and i can't even tell how much potential he's got..." (2) Riko Aida: "i'm not playing basketball just to have fun." (3) Taiga Kagami: "yours should be the scent of a real weakling, but..." (4) Taiga Kagami: "i'm pretty good at sizing up opponents too." (5) Tetsuya Kuroko: "i also wanted to face you." (6) Tetsuya Kuroko: "as well as your dunk." (7) Taiga Kagami: "strong opponents're better than weak ones!" (8) Riko Aida: "he was teiko middle school's invisible passing specialist!" (9) Taiga Kagami: "by employing misdirection, one can draw attention away from oneself and get the opponent to focus on the ball and other players." (10) Tetsuya Kuroko: "yeah. i'll do my best."
4. The ten lines below come from this chapter. In exactly two of them the speaker names were swapped with each other. Find those two lines. (1) Riko Aida: "and i can't even tell how much potential he's got..." (2) Riko Aida: "i'm not playing basketball just to have fun." (3) Taiga Kagami: "yours should be the scent of a real weakling, but..." (4) Taiga Kagami: "i'm pretty good at sizing up opponents too." (5) Tetsuya Kuroko: "i also wanted to face you." (6) Tetsuya Kuroko: "as well as your dunk." (7) Taiga Kagami: "strong opponents're better than weak ones!" (8) Riko Aida: "he was teiko middle school's invisible passing specialist!" (9) Taiga Kagami: "by employing misdirection, one can draw attention away from oneself and get the opponent to focus on the ball and other players." (10) Tetsuya Kuroko: "yeah. i'll do my best."

## relation_check_long (4 wordings; used for: relation_check_long)

**Example** `cqa:f5e6cdfb9c3aa27eb4fa5288` (food-wars-shokugeki-no-soma__c002), answer: `[7, 8]`

- Canonical (current): Read these eight statements about the chapter. (1) The character who says "miss erina tastes a variety of high-class egg dishes every day. what on earth could he present, in the face of that?" also speaks on the page where someone says "heh heh... what an eager girl you are.". (2) The character who says "it's not what i thought at all!" is drawn on the page where someone says "you are free to make anything, as long as it features eggs.". (3) The character who says "get your hands off her!" is drawn on the page where someone says "i will go once i change.". (4) The character who says "and, oh god, do i really feel out of place." is drawn on the page where someone says "she also has the most refined palate known to man...". (5) The character who says "do you honestly think that will excuse you..." is drawn on the page where someone says "all i've gotta do is make you say it's good, right?". (6) The character who says "god! every last one of you." also speaks on the page where someone says "those who pass this stage will then-". (7) The character who says "top restaurants in japan have begged erina nakiri ever since she was little to taste test for them!" is drawn on the page where someone says "i have been given the duty of overseeing today's transfer exam.". (8) The character who says "there's the pot where he's steaming rice, but what's next to it?" is drawn on the page where someone says "we're just a little low-end family restaurant in-". Which statements are false? Answer with their numbers.
- Fixed text after every wording: Answer with their numbers.

1. Read these eight statements about the chapter. (1) The character who says "miss erina tastes a variety of high-class egg dishes every day. what on earth could he present, in the face of that?" also speaks on the page where someone says "heh heh... what an eager girl you are." (2) The character who says "it's not what i thought at all!" is drawn on the page where someone says "you are free to make anything, as long as it features eggs." (3) The character who says "get your hands off her!" is drawn on the page where someone says "i will go once i change." (4) The character who says "and, oh god, do i really feel out of place." is drawn on the page where someone says "she also has the most refined palate known to man..." (5) The character who says "do you honestly think that will excuse you..." is drawn on the page where someone says "all i've gotta do is make you say it's good, right?" (6) The character who says "god! every last one of you." also speaks on the page where someone says "those who pass this stage will then-". (7) The character who says "top restaurants in japan have begged erina nakiri ever since she was little to taste test for them!" is drawn on the page where someone says "i have been given the duty of overseeing today's transfer exam." (8) The character who says "there's the pot where he's steaming rice, but what's next to it?" is drawn on the page where someone says "we're just a little low-end family restaurant in-". Which statements are false?
2. Here are eight statements about this chapter, and at least one of them is false. (1) The character who says "miss erina tastes a variety of high-class egg dishes every day. what on earth could he present, in the face of that?" also speaks on the page where someone says "heh heh... what an eager girl you are." (2) The character who says "it's not what i thought at all!" is drawn on the page where someone says "you are free to make anything, as long as it features eggs." (3) The character who says "get your hands off her!" is drawn on the page where someone says "i will go once i change." (4) The character who says "and, oh god, do i really feel out of place." is drawn on the page where someone says "she also has the most refined palate known to man..." (5) The character who says "do you honestly think that will excuse you..." is drawn on the page where someone says "all i've gotta do is make you say it's good, right?" (6) The character who says "god! every last one of you." also speaks on the page where someone says "those who pass this stage will then-". (7) The character who says "top restaurants in japan have begged erina nakiri ever since she was little to taste test for them!" is drawn on the page where someone says "i have been given the duty of overseeing today's transfer exam." (8) The character who says "there's the pot where he's steaming rice, but what's next to it?" is drawn on the page where someone says "we're just a little low-end family restaurant in-". Which ones are false?
3. Check these eight statements against the chapter. (1) The character who says "miss erina tastes a variety of high-class egg dishes every day. what on earth could he present, in the face of that?" also speaks on the page where someone says "heh heh... what an eager girl you are." (2) The character who says "it's not what i thought at all!" is drawn on the page where someone says "you are free to make anything, as long as it features eggs." (3) The character who says "get your hands off her!" is drawn on the page where someone says "i will go once i change." (4) The character who says "and, oh god, do i really feel out of place." is drawn on the page where someone says "she also has the most refined palate known to man..." (5) The character who says "do you honestly think that will excuse you..." is drawn on the page where someone says "all i've gotta do is make you say it's good, right?" (6) The character who says "god! every last one of you." also speaks on the page where someone says "those who pass this stage will then-". (7) The character who says "top restaurants in japan have begged erina nakiri ever since she was little to taste test for them!" is drawn on the page where someone says "i have been given the duty of overseeing today's transfer exam." (8) The character who says "there's the pot where he's steaming rice, but what's next to it?" is drawn on the page where someone says "we're just a little low-end family restaurant in-". Which of them are false?
4. Eight statements about this chapter follow. (1) The character who says "miss erina tastes a variety of high-class egg dishes every day. what on earth could he present, in the face of that?" also speaks on the page where someone says "heh heh... what an eager girl you are." (2) The character who says "it's not what i thought at all!" is drawn on the page where someone says "you are free to make anything, as long as it features eggs." (3) The character who says "get your hands off her!" is drawn on the page where someone says "i will go once i change." (4) The character who says "and, oh god, do i really feel out of place." is drawn on the page where someone says "she also has the most refined palate known to man..." (5) The character who says "do you honestly think that will excuse you..." is drawn on the page where someone says "all i've gotta do is make you say it's good, right?" (6) The character who says "god! every last one of you." also speaks on the page where someone says "those who pass this stage will then-". (7) The character who says "top restaurants in japan have begged erina nakiri ever since she was little to taste test for them!" is drawn on the page where someone says "i have been given the duty of overseeing today's transfer exam." (8) The character who says "there's the pot where he's steaming rice, but what's next to it?" is drawn on the page where someone says "we're just a little low-end family restaurant in-". Find every false statement.

## text_total (4 wordings; used for: text_total)

**Example** `cqa:00cdb178fc6714f982d3c056` (tokyo-ghoul__c001), answer: `20`

- Canonical (current): How many pieces of dialogue or narration text are there in total on pages 32 to 36, both included? This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.
- Fixed text after every wording: This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.

1. How many pieces of dialogue or narration text are there in total on pages 32 to 36, both included?
2. Count the pieces of dialogue or narration text on every page from page 32 to page 36, both included. What is the total?
3. Taken together, how many pieces of dialogue or narration text do pages 32 to 36, both included, contain?
4. Add up the pieces of dialogue or narration text on pages 32 to 36, both included. What is the sum?

## apps_total (4 wordings; used for: apps_total)

**Example** `cqa:1eb0b951f5576f952db8b5be` (blue-exorcist__c002), answer: `29`

- Canonical (current): How many times are characters drawn in total on pages 50 to 54, both included? Count every character drawn, including people in the background and in crowds. If the same character appears in several panels, count each drawing separately.
- Fixed text after every wording: Count every character drawn, including people in the background and in crowds. If the same character appears in several panels, count each drawing separately.

1. How many times are characters drawn in total on pages 50 to 54, both included?
2. Count the character drawings on every page from page 50 to page 54, both included. What is the total?
3. Taken together, how many character drawings do pages 50 to 54, both included, contain?
4. Add up the character drawings on pages 50 to 54, both included. What is the sum?

## most_texts_page (4 wordings; used for: most_texts_page)

**Example** `cqa:79fa3520257f52e7afc903ee` (black-clover__c001), answer: `35`

- Canonical (current): Which page from page 26 to page 35, both included, has the most pieces of dialogue or narration text? This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.
- Fixed text after every wording: This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.

1. Which page from page 26 to page 35, both included, has the most pieces of dialogue or narration text?
2. Compare all pages from page 26 to page 35, both included. Which one has the most pieces of dialogue or narration text?
3. Between page 26 and page 35, both included, one page has more pieces of dialogue or narration text than any other. Which page is it?
4. Look at pages 26 to 35, both included. On which of them is the number of pieces of dialogue or narration text highest?

## most_apps_page (4 wordings; used for: most_apps_page)

**Example** `cqa:78c55fc7f638d846ee1fa54f` (oshi-no-ko__c001), answer: `22`

- Canonical (current): On which page from page 13 to page 22, both included, are characters drawn the most times? Count every character drawn, including people in the background and in crowds. If the same character appears in several panels, count each drawing separately.
- Fixed text after every wording: Count every character drawn, including people in the background and in crowds. If the same character appears in several panels, count each drawing separately.

1. On which page from page 13 to page 22, both included, are characters drawn the most times?
2. Compare all pages from page 13 to page 22, both included. Which one has the most character drawings?
3. Between page 13 and page 22, both included, one page has more character drawings than any other. Which page is it?
4. Look at pages 13 to 22, both included. On which of them is the number of character drawings highest?

## character_pages (3 wordings; used for: character_pages)
Note: {does} ... {what} is 'is ... drawn' or 'does ... speak'

**Example** `cqa:ed2cad264840d8ffdafe9eaa` (chainsaw-man__c002), answer: `[8, 12]`

- Canonical (current): On which pages from page 4 to page 13, both included, is POCHITA drawn? Give all of these page numbers.
- Fixed text after every wording: Give all of these page numbers.

1. On which pages from page 4 to page 13, both included, is POCHITA drawn?
2. Go through every page from page 4 to page 13, both included. On which of them is POCHITA drawn?
3. Look only at pages 4 to 13, both included. On which pages is POCHITA drawn?

## all_pages_set (4 wordings; used for: all_pages_set)

**Example** `cqa:a7fc385e386a847b66c5445b` (blue-exorcist__c002), answer: `["Mephisto", "Rin"]`

- Canonical (current): Which named characters are drawn on all of pages 19, 23 and 26? Name all of them.
- Fixed text after every wording: (none)

1. Which named characters are drawn on all of pages 19, 23 and 26? Name all of them.
2. Name every named character who is drawn on each of these pages: 19, 23 and 26.
3. Look at pages 19, 23 and 26. Which named characters are drawn on every one of them? Give a complete list.
4. List all named characters that pages 19, 23 and 26 have in common, that is, those drawn on every one of these pages.

## panel_partner (4 wordings; used for: panel_partner)

**Example** `cqa:b2d1874ef46cde6a85fe2eb6` (hunter-x-hunter__c001), answer: `"Kite"`

- Canonical (current): Look at the panel where someone says "...so i live with my aunt.". Besides the speaker, which other character is drawn in that panel?
- Fixed text after every wording: (none)

1. Look at the panel where someone says "...so i live with my aunt." Besides the speaker, which other character is drawn in that panel?
2. In the panel with the line "...so i live with my aunt.", one character is drawn besides the speaker. Who is it?
3. Someone says "...so i live with my aunt." Which character other than the speaker is drawn in the same panel?
4. Find the panel that contains the line "...so i live with my aunt." Who is drawn in it, apart from the speaker?

## panel_set (3 wordings; used for: panel_set)

**Example** `cqa:9797c1a80f478df739406bec` (assassination-classroom__c001), answer: `["Kayano", "Nagisa"]`

- Canonical (current): Look at the panel where someone says "don't worry, it's just a little explosion...". Besides the speaker, which other characters are drawn in that panel? Name all of them.
- Fixed text after every wording: (none)

1. Look at the panel where someone says "don't worry, it's just a little explosion..." Besides the speaker, which other characters are drawn in that panel? Name all of them.
2. Someone says "don't worry, it's just a little explosion..." Name every character other than the speaker who is drawn in the same panel.
3. Find the panel that contains the line "don't worry, it's just a little explosion..." List all characters drawn in it, apart from the speaker.

## panel_count (3 wordings; used for: panel_count)

**Example** `cqa:4db9bc0507d8d06e161fc386` (jujutsu-kaisen__c001), answer: `6`

- Canonical (current): Look at the panel where someone says "he threw it like a baseball pitch.". How many characters are drawn in that panel? Count the speaker and people in the background too.
- Fixed text after every wording: Count the speaker and people in the background too.

1. Look at the panel where someone says "he threw it like a baseball pitch." How many characters are drawn in that panel?
2. Someone says "he threw it like a baseball pitch." How many characters are drawn in the panel with this line?
3. Find the panel that contains the line "he threw it like a baseball pitch." Count the characters drawn in it. How many are there?

## panel_switch (3 wordings; used for: panel_switch)

**Example** `cqa:960645d42f671f52dea0c254` (jujutsu-kaisen__c001), answer: `14`

- Canonical (current): In the panel where someone says "sorry for using a battle of strength against a sprinter.", exactly one other character is drawn besides the speaker. On which later page does that other character speak next?
- Fixed text after every wording: (none)

1. In the panel where someone says "sorry for using a battle of strength against a sprinter.", exactly one other character is drawn besides the speaker. On which later page does that other character speak next?
2. Find the panel with the line "sorry for using a battle of strength against a sprinter." Exactly one character other than the speaker is drawn in it. What is the first later page where that other character speaks?
3. Someone says "sorry for using a battle of strength against a sprinter." The same panel shows exactly one other character. On which later page does that other character speak next?

## last_drawn_page (3 wordings; used for: last_drawn_page)

**Example** `cqa:00e998dba0947c29e10dce86` (jujutsu-kaisen__c001), answer: `49`

- Canonical (current): On page 37, someone says "i think you died properly, grandpa.". On which page from page 42 to page 51, both included, is this speaker drawn for the last time?
- Fixed text after every wording: (none)

1. On page 37, someone says "i think you died properly, grandpa." On which page from page 42 to page 51, both included, is this speaker drawn for the last time?
2. Someone says "i think you died properly, grandpa." on page 37. Look at the pages from page 42 to page 51, both included. Which is the last of them that shows this speaker?
3. Take the character who says "i think you died properly, grandpa." on page 37. What is the last page from page 42 to page 51, both included, on which this character is drawn?

## texts_on_first_page (2 wordings; used for: texts_on_first_page)

**Example** `cqa:7858e5743592400d5191474b` (hell-s-paradise-jigokuraku__c001), answer: `3`

- Canonical (current): On page 15, someone says "i'm losing my edge, even.". Find the first page from page 16 to page 25, both included, where this speaker speaks. How many separate pieces of text does this speaker say on that page?
- Fixed text after every wording: (none)

1. On page 15, someone says "i'm losing my edge, even." Find the first page from page 16 to page 25, both included, where this speaker speaks. How many separate pieces of text does this speaker say on that page?
2. Take the character who says "i'm losing my edge, even." on page 15. Go to the first page from page 16 to page 25, both included, where this character speaks. How many separate pieces of text does the character say there?

## nth_speaking_page (3 wordings; used for: nth_speaking_page)

**Example** `cqa:c6c2f201ac3093f0143583cd` (food-wars-shokugeki-no-soma__c002), answer: `20`

- Canonical (current): On page 18, someone says "so we can make anything we want, right?". Look at the pages from page 19 to page 22, both included, where this speaker speaks. Which page is the second one?
- Fixed text after every wording: (none)

1. On page 18, someone says "so we can make anything we want, right?" Look at the pages from page 19 to page 22, both included, where this speaker speaks. Which page is the second one?
2. Someone says "so we can make anything we want, right?" on page 18. Among the pages from page 19 to page 22, both included, what is the second page on which this speaker speaks?
3. Take the character who says "so we can make anything we want, right?" on page 18. Going through the pages from page 19 to page 22, both included, which is the second page where this character speaks?

## switch_next_page (1 wordings; used for: switch_next_page)

**Example** `cqa:93a2110f2a601f81359abc8e` (blue-exorcist__c002), answer: `18`

- Canonical (current): On page 6, someone says "welcome to true cross academy.". Find the first page from page 17 to page 26, both included, where this speaker speaks. Exactly one other character is drawn on that page. On which later page does that other character speak next?
- Fixed text after every wording: (none)

1. On page 6, someone says "welcome to true cross academy." Find the first page from page 17 to page 26, both included, where this speaker speaks. Exactly one other character is drawn on that page. On which later page does that other character speak next?

## next_speaking_page (3 wordings; used for: next_speaking_page)

**Example** `cqa:93b79090765c96629b40f50b` (hell-s-paradise-jigokuraku__c001), answer: `60`

- Canonical (current): On page 59, someone says "...and compete for your pardon?". On which later page does this speaker speak next?
- Fixed text after every wording: (none)

1. On page 59, someone says "...and compete for your pardon?" On which later page does this speaker speak next?
2. Someone says "...and compete for your pardon?" on page 59. What is the first later page where the same character speaks again?
3. Take the character who says "...and compete for your pardon?" on page 59. Which is the next page where this character speaks?

## who_speaks_first (1 wordings; used for: who_speaks_first)

**Example** `cqa:a95dc521c38aa8af049c569a` (chainsaw-man__c001), answer: `"no"`

- Canonical (current): On page 16, someone says "this is what i'll dream of when i fall asleep tonight..." (the first speaker). On page 50, someone says "looks like someone beat us to the punch." (the second speaker). Look at the pages from page 51 to page 55, both included. Does the first speaker speak on an earlier page than the second speaker?
- Fixed text after every wording: (none)

1. On page 16, someone says "this is what i'll dream of when i fall asleep tonight..." (the first speaker). On page 50, someone says "looks like someone beat us to the punch." (the second speaker). Look at the pages from page 51 to page 55, both included. Does the first speaker speak on an earlier page than the second speaker?

## pages_between_first (1 wordings; used for: pages_between_first)

**Example** `cqa:441efea3abeda16e0d1146c4` (blue-exorcist__c002), answer: `1`

- Canonical (current): On page 47, someone says "i don't ever want anyone to die for me again!!" (the first speaker). On page 46, someone says "what was father fujimoto like..." (the second speaker). From page 53 to page 56, both included, find the first page where the first speaker speaks and the first page where the second speaker speaks. How many pages lie strictly between those two pages?
- Fixed text after every wording: (none)

1. On page 47, someone says "i don't ever want anyone to die for me again!!" (the first speaker). On page 46, someone says "what was father fujimoto like..." (the second speaker). From page 53 to page 56, both included, find the first page where the first speaker speaks and the first page where the second speaker speaks. How many pages lie strictly between those two pages?

## pages_both_drawn (2 wordings; used for: pages_both_drawn)

**Example** `cqa:9d07708ea0b0375c1c87bbf2` (hell-s-paradise-jigokuraku__c001), answer: `[51, 53, 57, 58, 59, 60]`

- Canonical (current): On page 15, someone says "i'm losing my edge, even." (the first speaker). On page 50, someone says "you must first travel to the other side." (the second speaker). On which pages from page 51 to page 60, both included, are both of these speakers drawn? Give all of these page numbers.
- Fixed text after every wording: Give all of these page numbers.

1. On page 15, someone says "i'm losing my edge, even." (the first speaker). On page 50, someone says "you must first travel to the other side." (the second speaker). On which pages from page 51 to page 60, both included, are both of these speakers drawn?
2. On page 15, someone says "i'm losing my edge, even." (the first speaker). On page 50, someone says "you must first travel to the other side." (the second speaker). Go through the pages from page 51 to page 60, both included. Which of them show both speakers?

## two_nth_pages (2 wordings; used for: two_nth_pages)

**Example** `cqa:4e056cf355e83c05baba01ce` (blue-exorcist__c002), answer: `[49, 50]`

- Canonical (current): On page 47, someone says "...want to be strong." (the first speaker). On page 46, someone says "what was father fujimoto like..." (the second speaker). Look only at the pages from page 48 to page 57, both included. Find the second page where the first speaker speaks and the third page where the second speaker speaks. Give these two page numbers in increasing order.
- Fixed text after every wording: Give these two page numbers in increasing order.

1. On page 47, someone says "...want to be strong." (the first speaker). On page 46, someone says "what was father fujimoto like..." (the second speaker). Look only at the pages from page 48 to page 57, both included. Find the second page where the first speaker speaks and the third page where the second speaker speaks.
2. On page 47, someone says "...want to be strong." (the first speaker). On page 46, someone says "what was father fujimoto like..." (the second speaker). Within the pages from page 48 to page 57, both included, what is the second page where the first speaker speaks, and what is the third page where the second speaker speaks?

## clues sentences (rotated separately inside puzzles)

**drawn**
1. They are drawn on the page where someone says "i can hear his voice."
2. On the page where someone says "i can hear his voice.", they are drawn.
3. They appear in a drawing on the page with the line "i can hear his voice."
4. The page where someone says "i can hear his voice." shows them.
5. They can be seen drawn on the page where someone says "i can hear his voice."

**speaks**
1. They speak on the page where someone else says "i can hear his voice."
2. On the page where someone else says "i can hear his voice.", they also have a line.
3. They say something on the page where someone else says "i can hear his voice."
4. Someone else says "i can hear his voice."; on that same page, they speak too.
5. They have a line of their own on the page where someone else says "i can hear his voice."

**silent**
1. They are drawn on the page where someone says "i can hear his voice.", but they say nothing on that page.
2. On the page where someone says "i can hear his voice.", they are drawn but say nothing.
3. They are drawn, without speaking, on the page where someone says "i can hear his voice."
4. The page where someone says "i can hear his voice." shows them, but they have no line there.
5. They appear in a drawing on the page with the line "i can hear his voice.", yet they do not speak on that page.

**not_drawn**
1. They are not drawn on the page where someone says "i can hear his voice."
2. On the page where someone says "i can hear his voice.", they are not drawn.
3. They do not appear in any drawing on the page where someone says "i can hear his voice."
4. The page where someone says "i can hear his voice." does not show them.
5. No drawing on the page with the line "i can hear his voice." shows them.

## statements sentences (rotated separately inside puzzles)

**drawn**
1. The character who says "you gonna lecture me too?!" is drawn on the page where someone says "my prayer has been answered."
2. The speaker of "you gonna lecture me too?!" is drawn on the page where someone says "my prayer has been answered."
3. On the page where someone says "my prayer has been answered.", the character who says "you gonna lecture me too?!" is drawn.
4. Whoever says "you gonna lecture me too?!" appears in a drawing on the page where someone says "my prayer has been answered."
5. The page where someone says "my prayer has been answered." shows the character who says "you gonna lecture me too?!"

**speaks**
1. The character who says "you gonna lecture me too?!" also speaks on the page where someone says "my prayer has been answered."
2. The speaker of "you gonna lecture me too?!" also has a line on the page where someone says "my prayer has been answered."
3. On the page where someone says "my prayer has been answered.", the character who says "you gonna lecture me too?!" speaks too.
4. Whoever says "you gonna lecture me too?!" also says something on the page where someone says "my prayer has been answered."
5. The character who says "you gonna lecture me too?!" has a line on the page where someone says "my prayer has been answered." as well.

