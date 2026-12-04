# Question wordings v1 — for review

Draft written 2026-12-04 (plan P1). Source file: `configs/benchmark1000/wordings_v1.json` (this page is generated from it).

How it works:

- Each question type has a list of wordings. Wording 1 is the current text, so every existing question is wording 1.
- All wordings of a type ask exactly the same thing: same answer, same conditions (named, other, drawn, same page, direction of a comparison).
- Questions of a type get wordings in rotation 1, 2, ..., N, 1, ... in a fixed order; the wording number is stored on the question.
- Only the question sentence changes. Fixed parts stay identical for every wording and are added by the code: the options block (' Choose one: A) ...; B) ...'), the counting rules (TEXT_RULE, APPS_RULE) and the answer hint (`suffix`). The general answer instruction in prompts.json is unchanged.
- The two questions of a contrast pair always use the same wording number (they must differ only in the line).
- Types not listed: free_generation (written by a model) and the older rule-like types (short, chain, unassigned, branch_combine, aggregate_compare, paired); those are rewritten in P3.

Below, every wording is filled with example values so it reads like a real question. Wording 1 is the current text.
Fixed text added after the question (the same for every wording) is shown once per type.

## count_texts (perception) — 25 wordings
Fixed text after every wording: *This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.*

1. How many pieces of dialogue or narration text are on page 12?  ← current
2. How many pieces of dialogue or narration text does page 12 contain?
3. Count the pieces of dialogue or narration text on page 12. How many are there?
4. On page 12, how many pieces of dialogue or narration text are there?
5. What is the number of pieces of dialogue or narration text on page 12?
6. Page 12 contains some dialogue and narration text. How many pieces of it are there?
7. How many separate pieces of dialogue or narration text can be found on page 12?
8. Look at page 12. How many pieces of dialogue or narration text does it have?
9. How many dialogue or narration texts appear on page 12?
10. Count all dialogue and narration texts on page 12. What is the total?
11. How many pieces of text, dialogue or narration, are on page 12?
12. Give the number of dialogue or narration texts on page 12.
13. On page 12, count the pieces of dialogue or narration text. How many do you find?
14. How many dialogue or narration text pieces are there in total on page 12?
15. What is the total number of dialogue or narration texts on page 12?
16. Page 12: how many pieces of dialogue or narration text are there?
17. How many pieces of dialogue or narration text are written on page 12?
18. How many texts of dialogue or narration does page 12 have?
19. Counting only dialogue and narration, how many pieces of text are on page 12?
20. How much dialogue or narration text is on page 12? Give the number of pieces.
21. Find every piece of dialogue or narration text on page 12. How many are there?
22. In total, how many pieces of dialogue or narration text are on page 12?
23. How many pieces of dialogue or narration text are there on page 12 altogether?
24. Tell me how many pieces of dialogue or narration text are on page 12.
25. What number of dialogue or narration text pieces does page 12 contain?

## count_apps (perception) — 25 wordings
Fixed text after every wording: *Count every character drawn, including people in the background and in crowds. If the same character appears in several panels, count each drawing separately.*

1. How many times are characters drawn on page 12?  ← current
2. How many character drawings are on page 12?
3. On page 12, how many times are characters drawn?
4. Count the drawings of characters on page 12. How many are there?
5. What is the number of character drawings on page 12?
6. How many times does a character appear in a drawing on page 12?
7. How many drawn characters are there on page 12?
8. Look at page 12. How many times are characters drawn on it?
9. How many character drawings does page 12 contain?
10. Give the number of times characters are drawn on page 12.
11. What is the total number of character drawings on page 12?
12. Page 12: how many times are characters drawn?
13. In total, how many times are characters drawn on page 12?
14. How many drawings of people or characters are there on page 12?
15. Count every drawing of a character on page 12. What is the total?
16. How often are characters drawn on page 12?
17. How many character drawings can be found on page 12?
18. On page 12, count the character drawings. How many are there?
19. How many times is a character pictured on page 12?
20. What number of character drawings does page 12 have?
21. How many characters are drawn on page 12, counting every drawing?
22. Tell me how many times characters are drawn on page 12.
23. How many drawings of characters are there altogether on page 12?
24. Count how many times characters are shown in drawings on page 12.
25. How many character drawings are there in total on page 12?

## line_count (perception) — 25 wordings
Note: counts every text box whose human speaker link is this character

1. How many text regions on page 12 have Nagisa as their speaker?  ← current
2. How many pieces of text on page 12 are spoken by Nagisa?
3. On page 12, how many pieces of text does Nagisa say?
4. How many lines does Nagisa say on page 12?
5. Count the pieces of text on page 12 that Nagisa says. How many are there?
6. How many text regions on page 12 belong to Nagisa as the speaker?
7. On page 12, how many pieces of text are said by Nagisa?
8. How many times does Nagisa speak on page 12, counting each piece of text?
9. What is the number of pieces of text spoken by Nagisa on page 12?
10. Look at page 12. How many pieces of text there are spoken by Nagisa?
11. How many of the texts on page 12 are Nagisa's lines?
12. Page 12: how many pieces of text have Nagisa as the speaker?
13. How many separate pieces of text does Nagisa speak on page 12?
14. Count Nagisa's lines on page 12, one per piece of text. How many are there?
15. How many text regions on page 12 are spoken by Nagisa?
16. On page 12, how many pieces of text is Nagisa the speaker of?
17. How many lines on page 12 come from Nagisa?
18. What is the total number of texts Nagisa says on page 12?
19. How many pieces of text on page 12 does Nagisa speak?
20. In total, how many pieces of text on page 12 are said by Nagisa?
21. How many speech texts on page 12 belong to Nagisa?
22. Give the number of pieces of text on page 12 whose speaker is Nagisa.
23. How many of the text pieces on page 12 are said by Nagisa?
24. On page 12, count every piece of text spoken by Nagisa. What is the total?
25. How many texts on page 12 have Nagisa as the speaker?

## compare_text_count (perception) — 25 wordings
Note: {page_a} is compared against {page_b}; the answer word (more/fewer/same) is about {page_a}
Fixed text after every wording: *This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.*

1. Compared with page 25, does page 15 contain more pieces of dialogue or narration text, fewer, or the same number?  ← current
2. Does page 15 have more, fewer, or the same number of pieces of dialogue or narration text as page 25?
3. Page 15 versus page 25: does page 15 have more pieces of dialogue or narration text, fewer, or the same number?
4. Compared to page 25, does page 15 have more, fewer, or the same number of pieces of dialogue or narration text?
5. Is the number of pieces of dialogue or narration text on page 15 more than, fewer than, or the same as on page 25?
6. Count the pieces of dialogue or narration text on pages 15 and 25. Does page 15 have more, fewer, or the same number?
7. Relative to page 25, does page 15 contain more, fewer, or the same number of pieces of dialogue or narration text?
8. Does page 15 contain more pieces of dialogue or narration text than page 25, fewer, or the same number?
9. How does page 15 compare with page 25 in pieces of dialogue or narration text: more, fewer, or the same number?
10. Looking at pages 15 and 25, does page 15 have more, fewer, or the same number of pieces of dialogue or narration text?
11. When compared with page 25, does page 15 hold more, fewer, or the same number of pieces of dialogue or narration text?
12. Has page 15 more, fewer, or the same number of dialogue or narration texts compared with page 25?
13. Does page 15 show more, fewer, or the same number of pieces of dialogue or narration text as page 25 does?
14. In pieces of dialogue or narration text, is page 15 higher than page 25, lower, or equal? Answer with more, fewer, or same.
15. Compare page 15 with page 25. Does page 15 have more, fewer, or the same number of pieces of dialogue or narration text?
16. Against page 25, does page 15 have more pieces of dialogue or narration text, fewer, or the same number?
17. Does page 15 include more, fewer, or the same number of pieces of dialogue or narration text than page 25?
18. Think of the dialogue and narration texts on pages 15 and 25. Does page 15 have more, fewer, or the same number?
19. Are there more, fewer, or the same number of pieces of dialogue or narration text on page 15 as on page 25?
20. Compared with page 25, how many pieces of dialogue or narration text does page 15 have: more, fewer, or the same number?
21. Does page 15 carry more, fewer, or the same number of pieces of dialogue or narration text as page 25?
22. With page 25 as reference, does page 15 contain more, fewer, or the same number of pieces of dialogue or narration text?
23. Is page 15 richer, poorer, or equal in pieces of dialogue or narration text compared with page 25? Answer with more, fewer, or same.
24. Comparing the two pages, does page 15 have more, fewer, or the same number of pieces of dialogue or narration text as page 25?
25. Count dialogue and narration texts on page 15 and on page 25. Compared with page 25, does page 15 have more, fewer, or the same number?

## text_difference (perception) — 25 wordings
Note: {page_a} always has more; the answer is the positive difference
Fixed text after every wording: *This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that is part of the drawing, such as signs, book covers or labels.*

1. How many more pieces of dialogue or narration text are on page 15 than on page 25?  ← current
2. Page 15 has more pieces of dialogue or narration text than page 25. How many more?
3. By how many pieces of dialogue or narration text does page 15 exceed page 25?
4. What is the difference between the number of pieces of dialogue or narration text on page 15 and on page 25?
5. How many more dialogue or narration texts does page 15 have than page 25?
6. Count the pieces of dialogue or narration text on pages 15 and 25. How many more does page 15 have?
7. Compared with page 25, how many extra pieces of dialogue or narration text does page 15 contain?
8. How many pieces of dialogue or narration text does page 15 have beyond those on page 25?
9. Subtract the number of pieces of dialogue or narration text on page 25 from the number on page 15. What do you get?
10. Page 15 contains more pieces of dialogue or narration text than page 25. What is the difference?
11. How much larger is the number of dialogue or narration texts on page 15 than on page 25?
12. By how many does the count of dialogue or narration texts on page 15 exceed that on page 25?
13. Page 15 versus page 25: how many more pieces of dialogue or narration text are on page 15?
14. How many additional pieces of dialogue or narration text are on page 15 compared with page 25?
15. What is the number of pieces of dialogue or narration text on page 15 minus the number on page 25?
16. Page 25 has fewer pieces of dialogue or narration text than page 15. How many fewer?
17. How many fewer pieces of dialogue or narration text are on page 25 than on page 15?
18. Find the difference in pieces of dialogue or narration text between page 15 and page 25 (page 15 has more).
19. How many more dialogue or narration text pieces does page 15 contain than page 25?
20. Count dialogue and narration texts on page 15 and on page 25. By how many is page 15 ahead?
21. Page 15 has a higher number of dialogue or narration texts than page 25. By how much?
22. Taking page 25 as reference, how many more pieces of dialogue or narration text does page 15 have?
23. What is the gap between the number of pieces of dialogue or narration text on page 15 and on page 25?
24. How many more pieces of dialogue or narration text can be found on page 15 than on page 25?
25. Compared to page 25, page 15 has more pieces of dialogue or narration text. How many more exactly?

## apps_difference (perception) — 25 wordings
Note: {page_a} always has more; the answer is the positive difference
Fixed text after every wording: *Count every character drawn, including people in the background and in crowds. If the same character appears in several panels, count each drawing separately.*

1. How many more times are characters drawn on page 15 than on page 25?  ← current
2. Page 15 has more character drawings than page 25. How many more?
3. By how many character drawings does page 15 exceed page 25?
4. What is the difference between the number of character drawings on page 15 and on page 25?
5. How many more character drawings does page 15 have than page 25?
6. Count the character drawings on pages 15 and 25. How many more does page 15 have?
7. Compared with page 25, how many extra times are characters drawn on page 15?
8. How many character drawings does page 15 have beyond those on page 25?
9. Subtract the number of character drawings on page 25 from the number on page 15. What do you get?
10. Characters are drawn more often on page 15 than on page 25. How many more times?
11. How much larger is the number of character drawings on page 15 than on page 25?
12. By how many does the count of character drawings on page 15 exceed that on page 25?
13. Page 15 versus page 25: how many more times are characters drawn on page 15?
14. How many additional character drawings are on page 15 compared with page 25?
15. What is the number of character drawings on page 15 minus the number on page 25?
16. Page 25 has fewer character drawings than page 15. How many fewer?
17. How many fewer times are characters drawn on page 25 than on page 15?
18. Find the difference in character drawings between page 15 and page 25 (page 15 has more).
19. How many more drawings of characters does page 15 contain than page 25?
20. Count the character drawings on page 15 and on page 25. By how many is page 15 ahead?
21. Page 15 has a higher number of character drawings than page 25. By how much?
22. Taking page 25 as reference, how many more character drawings does page 15 have?
23. What is the gap between the number of character drawings on page 15 and on page 25?
24. How many more times can characters be seen drawn on page 15 than on page 25?
25. Compared to page 25, page 15 has more character drawings. How many more exactly?

## quote_speaker_depictions (perception) — 20 wordings
Note: counts the drawings of the speaker of the line on the line's own page

1. How many depictions of the speaker of the text region reading "i can hear his voice." on page 12 appear on that same page?  ← current
2. On page 12, someone says "i can hear his voice.". How many times is that speaker drawn on page 12?
3. How many times is the character who says "i can hear his voice." on page 12 drawn on that page?
4. Someone says "i can hear his voice." on page 12. How many drawings of this speaker are on page 12?
5. Find who says "i can hear his voice." on page 12. How many times is that character drawn on the same page?
6. How many drawings of the speaker of "i can hear his voice." are on page 12, where the line is?
7. On page 12, count the drawings of the character who says "i can hear his voice.". How many are there?
8. The line "i can hear his voice." is on page 12. How many times does its speaker appear in a drawing on that page?
9. How many times does the speaker of "i can hear his voice." appear drawn on page 12, the page of this line?
10. Page 12 contains the line "i can hear his voice.". How many drawings of whoever says it are on this page?
11. How often is the speaker of the line "i can hear his voice." drawn on page 12?
12. Count how many times the character who says "i can hear his voice." is drawn on page 12.
13. What is the number of drawings of the speaker of "i can hear his voice." on page 12?
14. On the page of the line "i can hear his voice." (page 12), how many times is its speaker drawn?
15. How many drawings on page 12 show the character who says "i can hear his voice."?
16. Someone on page 12 says "i can hear his voice.". How many times is this person drawn on page 12?
17. Who says "i can hear his voice." on page 12? Count that character's drawings on page 12. How many are there?
18. How many times is the speaker of "i can hear his voice." pictured on page 12?
19. On page 12, how many drawings are there of the character speaking the line "i can hear his voice."?
20. How many depictions of the character who says "i can hear his voice." are on page 12?

## who_says (dialogue) — 25 wordings
Used for: quote_speaker_choice, quote_speaker_open, name_trap, contrast pairs of quote_speaker_choice
Note: with options the code appends ' Choose one: ...'; without options the question is open

1. Who says "i can hear his voice."?  ← current
2. Which character says "i can hear his voice."?
3. Who is the speaker of the line "i can hear his voice."?
4. Who speaks the line "i can hear his voice."?
5. The line "i can hear his voice." appears in this chapter. Who says it?
6. Which character speaks the line "i can hear his voice."?
7. Whose line is "i can hear his voice."?
8. Someone in this chapter says "i can hear his voice.". Who is it?
9. Who says the words "i can hear his voice."?
10. Which character is the speaker of "i can hear his voice."?
11. In this chapter, who says "i can hear his voice."?
12. Who is speaking when the line "i can hear his voice." is said?
13. Which character does the line "i can hear his voice." belong to?
14. Who utters the line "i can hear his voice."?
15. Identify the character who says "i can hear his voice.".
16. Which character delivers the line "i can hear his voice."?
17. By whom is the line "i can hear his voice." spoken?
18. Who is the one saying "i can hear his voice."?
19. Which character in this chapter says "i can hear his voice."?
20. Who says this line: "i can hear his voice."?
21. Find the speaker of the line "i can hear his voice.". Who is it?
22. Which character is heard saying "i can hear his voice."?
23. To which character does the line "i can hear his voice." belong?
24. Who is the character that says "i can hear his voice."?
25. Name the speaker of the line "i can hear his voice.".

## quote_speaker (dialogue) — 20 wordings

1. Who is the speaker of the text region reading "i can hear his voice." on page 12?  ← current
2. On page 12, who says "i can hear his voice."?
3. Who says "i can hear his voice." on page 12?
4. Which character says the line "i can hear his voice." on page 12?
5. Page 12 contains the line "i can hear his voice.". Who says it?
6. Who speaks the line "i can hear his voice." on page 12?
7. On page 12, which character is the speaker of "i can hear his voice."?
8. Whose line is "i can hear his voice." on page 12?
9. Look at page 12. Who says "i can hear his voice."?
10. Who is the speaker of "i can hear his voice." on page 12?
11. Identify the character who says "i can hear his voice." on page 12.
12. The line "i can hear his voice." is on page 12. Which character says it?
13. On page 12, who is speaking the line "i can hear his voice."?
14. Which character does the line "i can hear his voice." on page 12 belong to?
15. Who utters "i can hear his voice." on page 12?
16. Find the speaker of "i can hear his voice." on page 12. Who is it?
17. By whom is the line "i can hear his voice." on page 12 spoken?
18. Who says the words "i can hear his voice." on page 12?
19. Which character speaks "i can hear his voice." on page 12?
20. Name the speaker of the line "i can hear his voice." on page 12.

## single_speaker (dialogue) — 10 wordings

1. Who is the speaker of the only dialogue text region on page 12?  ← current
2. Page 12 has only one piece of dialogue. Who says it?
3. Who says the only line of dialogue on page 12?
4. There is a single piece of dialogue on page 12. Which character speaks it?
5. Which character says the one line of dialogue on page 12?
6. Who speaks the only dialogue on page 12?
7. On page 12, only one line of dialogue appears. Who is its speaker?
8. Whose is the only line of dialogue on page 12?
9. Identify the speaker of the single dialogue text on page 12.
10. Who is speaking in the only piece of dialogue on page 12?

## name_speaker (dialogue) — 5 wordings

1. Who is the speaker of the only text region containing the name form "i can hear his voice." on page 12?  ← current
2. On page 12, only one piece of text contains the name "i can hear his voice.". Who says it?
3. Who says the only line on page 12 that contains the name "i can hear his voice."?
4. Which character speaks the one line on page 12 with the name "i can hear his voice." in it?
5. On page 12, who says the line that mentions "i can hear his voice."? (Only one line there contains this name.)

## script_error (dialogue) — 25 wordings
Fixed text after every wording: *Answer with the two line numbers.*

1. Here are six lines from this chapter, each shown with a speaker name. Exactly two of the names are wrong (they were swapped with each other). Which two lines have the wrong speaker? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"  ← current
2. Below are six lines from this chapter with a speaker name for each. Two of the speaker names were swapped with each other, so exactly two are wrong. Which two lines have the wrong speaker? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
3. Six lines from this chapter are listed with their speakers. Someone swapped the speaker names of exactly two lines. Which two lines are they? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
4. Each of these six lines from the chapter has a speaker name, but two of the names were swapped. Find the two lines whose speaker is wrong. (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
5. This script of six lines from the chapter has two mistakes: the speaker names of two lines were exchanged. Which two lines have the wrong speaker? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
6. Check these six lines and their speaker names against the chapter. Exactly two names are wrong because they were swapped with each other. Which two lines are wrong? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
7. In the list below, six lines from this chapter are given with speaker names. Two speaker names were switched with each other. Which two lines carry the wrong name? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
8. Here is a short script of six lines from this chapter. Exactly two speaker names are incorrect; they were swapped. Which two lines have the wrong speaker? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
9. Six lines are shown, each with the name of who says it. Two of these names were swapped, so two lines are attributed to the wrong character. Which two? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
10. The following six lines from the chapter each have a speaker name. In exactly two lines the names were swapped with each other. Which two lines are wrongly attributed? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
11. Someone wrote down who says these six lines from the chapter, but swapped two of the speaker names. Which two lines have the wrong speaker? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
12. Look at these six lines and the speaker names given for them. Exactly two of the speakers are wrong (swapped with each other). Find those two lines. (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
13. Six lines of this chapter are listed below with a speaker each. Two of the speakers were exchanged with one another. Which two lines are affected? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
14. These six lines from the chapter are labelled with speakers. Exactly two labels were swapped with each other. Which two lines have the wrong label? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
15. Exactly two of the speaker names below were swapped with each other. Using the chapter, find the two lines with the wrong speaker. (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
16. Here are six lines from this chapter. The speaker names of two lines were swapped. Which two lines have the wrong speaker? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
17. Below, six lines from this chapter are attributed to speakers. Two attributions are wrong because their names were swapped. Which two lines are they? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
18. The six lines below come from this chapter, each with a speaker. Exactly two speaker names were swapped with each other. Which two lines should have their names exchanged back? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
19. Find the error in this script: six lines from the chapter with speaker names, where exactly two names were swapped with each other. Which two lines have the wrong speaker? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
20. Six lines from the chapter are shown with who says them. Exactly two of these are wrong, because the two names were swapped. Which lines are they? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
21. Each line below is given with a speaker name. In exactly two lines the speaker names were swapped. Which two lines have the wrong speaker? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
22. Read these six lines from this chapter and their speakers. Two speaker names were swapped with each other. Which two lines are wrongly assigned? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
23. A speaker list for six lines of this chapter contains exactly two errors: two names were swapped. Which two lines have the wrong speaker? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
24. These are six lines from the chapter with speaker names. Two of the names do not match the chapter because they were swapped with each other. Which two lines? (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"
25. Here are six lines from the chapter, each with a speaker. Exactly two speakers were swapped with each other. Give the two lines that have the wrong speaker. (1) Yuzu: "…" (2) Rukia: "…" … (6) Ichigo: "…"

## line_of_character (dialogue) — 25 wordings
Note: one option is always '{name} says nothing on that page' (added by the code)

1. On the page where someone says "i can hear his voice.", which of these does Nagisa say?  ← current
2. On the page with the line "i can hear his voice.", which of these lines does Nagisa say?
3. Look at the page where someone says "i can hear his voice.". Which of these does Nagisa say there?
4. Someone says "i can hear his voice.". On that same page, which of these does Nagisa say?
5. On the page where the line "i can hear his voice." appears, what does Nagisa say?
6. Which of these does Nagisa say on the page where someone says "i can hear his voice."?
7. Go to the page where someone says "i can hear his voice.". Which of these is Nagisa's line on that page?
8. On the page of the line "i can hear his voice.", which of the following does Nagisa say?
9. Find the page where someone says "i can hear his voice.". Which of these lines does Nagisa speak on it?
10. What does Nagisa say on the page where someone says "i can hear his voice."?
11. On the same page as the line "i can hear his voice.", which of these is said by Nagisa?
12. Someone says "i can hear his voice." on one page. Which of these does Nagisa say on that page?
13. Which of the following is said by Nagisa on the page where someone says "i can hear his voice."?
14. On the page where "i can hear his voice." is said, which of these lines belongs to Nagisa?
15. Consider the page where someone says "i can hear his voice.". Which of these does Nagisa say on it?
16. Which line does Nagisa say on the page where someone says "i can hear his voice."?
17. On the page containing the line "i can hear his voice.", which of these does Nagisa say?
18. What is Nagisa's line on the page where someone says "i can hear his voice."?
19. On the page where someone says "i can hear his voice.", which of the following lines is spoken by Nagisa?
20. Someone says "i can hear his voice.". Which of these does Nagisa say on the same page?
21. Turn to the page where someone says "i can hear his voice.". Which of these does Nagisa say?
22. Which of these lines is Nagisa's on the page where someone says "i can hear his voice."?
23. On the page where someone says "i can hear his voice.", what does Nagisa say: which of these?
24. Find what Nagisa says on the page where someone says "i can hear his voice.". Which of these is it?
25. On the page with "i can hear his voice.", which of these is a line by Nagisa?

## speaker_table (dialogue) — 25 wordings
Fixed text after every wording: *Answer with one letter per line, in order.*

1. Who says each of these lines? Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"  ← current
2. For each of these lines, who says it? Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
3. Match each line to its speaker. Speakers: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
4. Who is the speaker of each line below? Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
5. Give the speaker of each of these lines. Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
6. Each of these lines is said by one of these characters: A) "…"; B) "…"; C) "…"; D) "…". Who says each line? Lines: (1) "…" (2) "…" (3) "…" (4) "…"
7. Assign a speaker to each line. Characters: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
8. Which character says each of the following lines? Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
9. Decide who says each line. Possible speakers: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
10. For every line below, pick its speaker. Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
11. Here are some lines and some characters. Who says each line? Characters: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
12. Identify the speaker of each line. Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
13. Who speaks each of these lines? Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
14. Match these lines with the characters who say them. Characters: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
15. Say who speaks each line below. Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
16. Each line was said by one of these characters: A) "…"; B) "…"; C) "…"; D) "…". Give the speaker of each. Lines: (1) "…" (2) "…" (3) "…" (4) "…"
17. For each line, which of these characters says it? Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
18. Which of these characters says each line? Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
19. Find the speaker for each of these lines from the chapter. Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
20. Who says what? Characters: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
21. Attribute each of these lines to its speaker. Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
22. Tell who says each of these lines. Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
23. Pick the speaker of every line below. Speakers: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
24. These lines come from the chapter. Who says each one? Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"
25. Link each line to the character who says it. Options: A) "…"; B) "…"; C) "…"; D) "…". Lines: (1) "…" (2) "…" (3) "…" (4) "…"

## next_appearance (character) — 25 wordings

1. After Nagisa appears on page 12, on which later page is this character next drawn?  ← current
2. Nagisa is drawn on page 12. On which page is Nagisa drawn next?
3. After page 12, where Nagisa is drawn, on which page is Nagisa drawn again for the first time?
4. On which page after page 12 is Nagisa next drawn?
5. Nagisa appears on page 12. What is the next page on which Nagisa is drawn?
6. What is the first page after page 12 on which Nagisa is drawn?
7. After being drawn on page 12, on which page does Nagisa next appear in a drawing?
8. Starting after page 12, on which page is Nagisa drawn next?
9. Nagisa is shown on page 12. When is Nagisa next drawn? Give the page.
10. Which page is the next one after page 12 to show Nagisa?
11. After page 12, which page is the first to show Nagisa again?
12. Where is Nagisa drawn next after page 12? Give the page number.
13. Nagisa is drawn on page 12. Which later page is the next to show this character?
14. On which page does Nagisa next appear in a drawing after page 12?
15. Following page 12, on which page is Nagisa drawn for the next time?
16. After Nagisa's drawing on page 12, what is the next page that shows Nagisa?
17. Find the next page after page 12 on which Nagisa is drawn.
18. Nagisa appears on page 12. On which later page is Nagisa next shown?
19. After page 12, on which page can Nagisa next be seen?
20. What is the next page after page 12 with a drawing of Nagisa?
21. Page 12 shows Nagisa. Which is the next page that shows Nagisa?
22. After Nagisa is drawn on page 12, on which page is Nagisa drawn again next?
23. Which page after page 12 is the next to include a drawing of Nagisa?
24. Nagisa is drawn on page 12. On what page is Nagisa next drawn?
25. Looking forward from page 12, on which page is Nagisa drawn next?

## quote_speaker_next_page (character) — 10 wordings

1. After page 12, on which page is the speaker of the text region reading "i can hear his voice." on page 12 next drawn?  ← current
2. Someone says "i can hear his voice." on page 12. On which later page is this speaker next drawn?
3. The character who says "i can hear his voice." on page 12: on which page after page 12 is this character drawn next?
4. On page 12, someone says "i can hear his voice.". What is the next page after page 12 on which that speaker is drawn?
5. After page 12, where someone says "i can hear his voice.", on which page is the speaker of that line drawn next?
6. Find who says "i can hear his voice." on page 12. On which later page is that character next drawn?
7. What is the first page after page 12 that shows the character who says "i can hear his voice." there?
8. The speaker of "i can hear his voice." (page 12) is drawn again later. On which page is the next drawing?
9. On which page after page 12 is the character who says "i can hear his voice." on page 12 next drawn?
10. Someone says "i can hear his voice." on page 12. Which later page is the next to show this character?

## character_constraints (character) — 20 wordings
Note: {conditions} singular, e.g. 'is drawn on page 35 and is a speaker on page 13'; options added by the code when unnamed people are on these pages

1. Which named character is drawn on page 22 and is a speaker on page 34?  ← current
2. Which named character is it that is drawn on page 22 and is a speaker on page 34?
3. Give the name of the named character who is drawn on page 22 and is a speaker on page 34.
4. Who is the named character that is drawn on page 22 and is a speaker on page 34?
5. Find the named character who is drawn on page 22 and is a speaker on page 34. Who is it?
6. One named character is drawn on page 22 and is a speaker on page 34. Who?
7. Which of the named characters is drawn on page 22 and is a speaker on page 34?
8. Who among the named characters is drawn on page 22 and is a speaker on page 34?
9. Identify the named character who is drawn on page 22 and is a speaker on page 34.
10. Which named character in this chapter is drawn on page 22 and is a speaker on page 34?
11. There is one named character who is drawn on page 22 and is a speaker on page 34. Which one?
12. Who is the one named character that is drawn on page 22 and is a speaker on page 34?
13. Which named character, if any, is drawn on page 22 and is a speaker on page 34? Exactly one does.
14. Look for the named character who is drawn on page 22 and is a speaker on page 34. Which character is it?
15. Exactly one named character is drawn on page 22 and is a speaker on page 34. Who is it?
16. Can you find the named character who is drawn on page 22 and is a speaker on page 34? Who is it?
17. Which named character is there who is drawn on page 22 and is a speaker on page 34?
18. Who is the named character who is drawn on page 22 and is a speaker on page 34?
19. Of all named characters, which one is drawn on page 22 and is a speaker on page 34?
20. Which named character is the one who is drawn on page 22 and is a speaker on page 34?

## constraint_set (character) — 25 wordings
Note: {conditions} plural, e.g. 'are drawn on page 22 and are speakers on page 34'

1. Which named characters is drawn on page 22 and is a speaker on page 34? Name all of them.  ← current
2. Name all named characters who is drawn on page 22 and is a speaker on page 34.
3. Which named characters is drawn on page 22 and is a speaker on page 34? List every one of them.
4. List all the named characters that is drawn on page 22 and is a speaker on page 34.
5. Who are all the named characters that is drawn on page 22 and is a speaker on page 34?
6. Find every named character who is drawn on page 22 and is a speaker on page 34. Name them all.
7. Give the names of all named characters who is drawn on page 22 and is a speaker on page 34.
8. Which named characters is drawn on page 22 and is a speaker on page 34? Give all of their names.
9. Name every named character that is drawn on page 22 and is a speaker on page 34.
10. Which of the named characters is drawn on page 22 and is a speaker on page 34? Name all of them.
11. All named characters who is drawn on page 22 and is a speaker on page 34: who are they? Name each one.
12. Who are the named characters that is drawn on page 22 and is a speaker on page 34? Give every name.
13. List each named character who is drawn on page 22 and is a speaker on page 34.
14. Several named characters is drawn on page 22 and is a speaker on page 34. Name all of them.
15. Which named characters in this chapter is drawn on page 22 and is a speaker on page 34? List them all.
16. Name all of the named characters who is drawn on page 22 and is a speaker on page 34.
17. Find all named characters that is drawn on page 22 and is a speaker on page 34 and name them.
18. Who, among the named characters, is drawn on page 22 and is a speaker on page 34? Name all of them.
19. Write the names of every named character who is drawn on page 22 and is a speaker on page 34.
20. Which named characters is drawn on page 22 and is a speaker on page 34? Give a complete list.
21. Identify all named characters who is drawn on page 22 and is a speaker on page 34.
22. Tell me all the named characters who is drawn on page 22 and is a speaker on page 34.
23. Which named characters are the ones that is drawn on page 22 and is a speaker on page 34? Name all of them.
24. Give a full list of the named characters who is drawn on page 22 and is a speaker on page 34.
25. Name each of the named characters that is drawn on page 22 and is a speaker on page 34.

## conversation_partner (character) — 25 wordings
Used for: conversation_partner, contrast pairs of conversation_partner

1. Someone says "i can hear his voice.". Which other named character is drawn on the same page as this line?  ← current
2. Someone says "i can hear his voice.". Which other named character is drawn on that page?
3. On the page where someone says "i can hear his voice.", which other named character is drawn?
4. Which other named character is drawn on the same page as the line "i can hear his voice."?
5. The line "i can hear his voice." is said on one page. Apart from the speaker, which named character is drawn on that page?
6. Besides the speaker of "i can hear his voice.", which named character is drawn on the same page?
7. Someone says "i can hear his voice.". Who is the other named character drawn on that page?
8. On the page with the line "i can hear his voice.", which named character other than the speaker is drawn?
9. Look at the page where someone says "i can hear his voice.". Which other named character is drawn there?
10. Which named character, other than the one who says "i can hear his voice.", is drawn on that page?
11. Someone says "i can hear his voice.". Which named character besides the speaker appears drawn on the same page?
12. On the same page as the line "i can hear his voice.", which other named character is drawn?
13. The line "i can hear his voice.": which other named character is drawn on its page?
14. Find the page where someone says "i can hear his voice.". Which other named character is drawn on it?
15. Other than the speaker of "i can hear his voice.", which named character is drawn on that page?
16. Someone says "i can hear his voice.". Which other named character can be seen drawn on the same page?
17. Which other named character is shown on the page where someone says "i can hear his voice."?
18. On the page where "i can hear his voice." is said, who is the other named character drawn?
19. Someone says "i can hear his voice.". Name the other named character drawn on that same page.
20. Which named character is drawn on the page of the line "i can hear his voice.", apart from its speaker?
21. Go to the page where someone says "i can hear his voice.". Who is the other named character drawn there?
22. Someone says "i can hear his voice.". On that page, which other named character is drawn?
23. Which other named character shares the page with the line "i can hear his voice."?
24. Apart from whoever says "i can hear his voice.", which named character is drawn on that page?
25. On the page containing the line "i can hear his voice.", which other named character is drawn?

## partner_set (character) — 25 wordings

1. Someone says "i can hear his voice.". Which other named characters are drawn on the same page as this line? Name all of them.  ← current
2. Someone says "i can hear his voice.". Name all the other named characters drawn on that page.
3. On the page where someone says "i can hear his voice.", which other named characters are drawn? Name all of them.
4. Which other named characters are drawn on the same page as the line "i can hear his voice."? List every one of them.
5. Besides the speaker of "i can hear his voice.", which named characters are drawn on the same page? Name them all.
6. Someone says "i can hear his voice.". Who are the other named characters drawn on that page? Give all of their names.
7. On the page with the line "i can hear his voice.", which named characters other than the speaker are drawn? Name all of them.
8. Look at the page where someone says "i can hear his voice.". Name every other named character drawn there.
9. List all named characters, other than the speaker, drawn on the page where someone says "i can hear his voice.".
10. Someone says "i can hear his voice.". Which named characters besides the speaker are drawn on the same page? Name all of them.
11. On the same page as the line "i can hear his voice.", which other named characters are drawn? Give every name.
12. Find the page where someone says "i can hear his voice.". Name all other named characters drawn on it.
13. Other than the speaker of "i can hear his voice.", which named characters are drawn on that page? List them all.
14. Which other named characters are shown on the page where someone says "i can hear his voice."? Name all of them.
15. On the page where "i can hear his voice." is said, who are all the other named characters drawn? Name each one.
16. Someone says "i can hear his voice.". Name every other named character drawn on that same page.
17. Which named characters, apart from its speaker, are drawn on the page of the line "i can hear his voice."? Name all of them.
18. Go to the page where someone says "i can hear his voice.". Which other named characters are drawn there? Give a complete list.
19. Someone says "i can hear his voice.". On that page, which other named characters are drawn? Name all of them.
20. Apart from whoever says "i can hear his voice.", name all named characters drawn on that page.
21. On the page containing the line "i can hear his voice.", which other named characters are drawn? Name every one.
22. Name all the named characters drawn on the page where someone says "i can hear his voice.", except the speaker.
23. Which other named characters share the page with the line "i can hear his voice."? Name all of them.
24. Someone says "i can hear his voice.". Give the names of all other named characters drawn on that page.
25. Who else is drawn on the page where someone says "i can hear his voice."? Name all the other named characters.

## same_speaker (multi_hop) — 25 wordings

1. Which of these lines is said by the same character who says "i can hear his voice."?  ← current
2. The character who says "i can hear his voice." also says one of these lines. Which one?
3. Which of these lines has the same speaker as "i can hear his voice."?
4. Someone says "i can hear his voice.". Which of these lines does the same character say?
5. Find the character who says "i can hear his voice.". Which of these lines is also said by that character?
6. Which of the following lines comes from the same character who says "i can hear his voice."?
7. One of these lines is said by whoever says "i can hear his voice.". Which one?
8. Which line below is spoken by the same character as "i can hear his voice."?
9. The speaker of "i can hear his voice." says one of these lines too. Which?
10. Which of these lines is also said by the character who says "i can hear his voice."?
11. Which of these lines shares its speaker with the line "i can hear his voice."?
12. Who says "i can hear his voice."? Which of these lines does that same character say?
13. Which of these lines was said by the same person who says "i can hear his voice."?
14. Of these lines, which one is spoken by the speaker of "i can hear his voice."?
15. Which of the following is another line by the character who says "i can hear his voice."?
16. The same character says "i can hear his voice." and one of these lines. Which line?
17. Which of these lines belongs to the same speaker as "i can hear his voice."?
18. Think of the character who says "i can hear his voice.". Which of these lines does this character say as well?
19. Which line here is said by the character who also says "i can hear his voice."?
20. Find another line by the speaker of "i can hear his voice.". Which of these is it?
21. Which of these lines has the same speaker as the line "i can hear his voice."?
22. One of the lines below is by the same character who says "i can hear his voice.". Which one?
23. Which of these lines is spoken by whoever says "i can hear his voice."?
24. The speaker of "i can hear his voice." also says which of these lines?
25. Which of these is a line of the same character who says "i can hear his voice."?

## relation_check (multi_hop) — 25 wordings
Note: always asks for the FALSE statements (259/259); the statement sentences themselves stay as now
Fixed text after every wording: *Answer with their numbers.*

1. Read these five statements about the chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements are false?  ← current
2. Here are five statements about this chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which of them are false?
3. Some of these five statements about the chapter are false. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which ones?
4. Check these five statements against the chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements are false?
5. Five statements about the chapter follow. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which of these statements are not true?
6. Consider these statements about this chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which are false?
7. Are these statements about the chapter true or false? (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements are false?
8. Read the five statements below. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Find every false statement.
9. These five statements describe the chapter, but some are wrong. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements are false?
10. Decide for each statement whether it is true for this chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements are false?
11. Here are five claims about the chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which claims are false?
12. Look at these five statements. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which of them are false for this chapter?
13. Some statements below are true and some are false. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements are false?
14. Verify these five statements using the chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which ones are false?
15. Five statements about this chapter: (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements do not hold?
16. Read these statements about the chapter and find the false ones. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which are false?
17. Below are five statements about the chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which of the five are false?
18. Which of these five statements about the chapter are false? (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) …
19. Test each of these statements against the chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements are false?
20. Here are five statements; at least one is false. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements are false?
21. Judge these five statements about the chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which are false?
22. These statements are about this chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which of them are false?
23. Go through these five statements. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements are false?
24. Read each statement and check it in the chapter. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Which statements are false?
25. Five statements about the chapter are given. (1) The character who says "…" is drawn on the page where someone says "…". (2) … (5) … Identify all the false ones.

## clue_puzzle (multi_hop) — 25 wordings
Note: the clue sentences themselves stay as now

1. One named character fits all of these clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?  ← current
2. Exactly one named character fits every clue below. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
3. Find the named character who matches all of these clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
4. Only one named character satisfies all these clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Which character is it?
5. Solve this puzzle: one named character fits all of these clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Who?
6. Which named character fits all of these clues? (1) They are drawn on the page where someone says "…". (2) … (3) …
7. Read these clues about one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
8. These clues describe exactly one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
9. Use the clues to find the named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
10. All of these clues are true for exactly one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Which one?
11. One named character matches every clue. (1) They are drawn on the page where someone says "…". (2) … (3) … Name the character.
12. Which named character is described by all of these clues? (1) They are drawn on the page where someone says "…". (2) … (3) …
13. Identify the named character who fits all of these clues. (1) They are drawn on the page where someone says "…". (2) … (3) …
14. Here are some clues about a named character. Only one fits them all. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
15. A named character fits each of these clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it? (Only one character fits.)
16. Who is the one named character that fits all of these clues? (1) They are drawn on the page where someone says "…". (2) … (3) …
17. Find who fits all of these clues; it is exactly one named character. (1) They are drawn on the page where someone says "…". (2) … (3) …
18. Clues to a named character: (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
19. Exactly one named character meets all of these conditions. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
20. Work out which named character fits every one of these clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
21. These clues point to one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Who?
22. Which named character fits every clue below? (1) They are drawn on the page where someone says "…". (2) … (3) …
23. Guess the named character from these clues; only one fits them all. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
24. Each clue below is true for the same named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?
25. Following all of these clues leads to one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Who is it?

## clue_puzzle_line (multi_hop) — 20 wordings
Note: the clue sentences themselves stay as now

1. One named character fits all of these clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines is said by that character?  ← current
2. Exactly one named character fits every clue below. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines does that character say?
3. Find the named character who matches all of these clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines is theirs?
4. Only one named character satisfies all these clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines does this character say?
5. Read these clues about one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines is said by that character?
6. These clues describe exactly one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines belongs to them?
7. Use the clues to find a named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines does that character say?
8. All of these clues are true for exactly one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines is spoken by that character?
9. One named character matches every clue. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these is a line by that character?
10. Identify the named character who fits all of these clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Then, which of these lines does that character say?
11. Here are some clues about a named character; only one fits them all. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines is theirs?
12. Exactly one named character meets all of these conditions. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines does that character say?
13. Work out which named character fits every clue. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines is said by that character?
14. These clues point to one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines does this character speak?
15. Each clue below is true for the same named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines is said by that character?
16. Who fits all of these clues? It is exactly one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines does that character say?
17. Clues to a named character: (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines is spoken by that character?
18. Find the one named character who fits all clues. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines comes from that character?
19. Solve the clues to find a named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines did that character say?
20. Following all of these clues leads to one named character. (1) They are drawn on the page where someone says "…". (2) … (3) … Which of these lines does that character say?

## next_speech_partner (multi_hop) — 25 wordings

1. The character who says "i can hear his voice." speaks again later in the chapter. On the next page where this character speaks, which other named character is drawn?  ← current
2. Someone says "i can hear his voice." and speaks again later. On the next page where this character speaks, which other named character is drawn?
3. Find who says "i can hear his voice.". Go to the next page where that character speaks again. Which other named character is drawn on that page?
4. After saying "i can hear his voice.", this character speaks again on a later page. Which other named character is drawn on that next page?
5. The speaker of "i can hear his voice." next speaks on a later page. Which other named character is drawn there?
6. Someone says "i can hear his voice.". On the next page where the same character speaks, who is the other named character drawn?
7. Follow the character who says "i can hear his voice." to the next page where they speak. Which other named character is drawn on that page?
8. The character who says "i can hear his voice." talks again later. On that next speaking page, which other named character is drawn?
9. On the next page where the speaker of "i can hear his voice." speaks again, which other named character is drawn?
10. Who says "i can hear his voice."? On the next page where this character speaks, which other named character is drawn?
11. Someone says "i can hear his voice.". Later, this character speaks again. On the first such later page, which other named character is drawn?
12. Take the character who says "i can hear his voice.". On the next page on which they speak, which other named character is drawn?
13. The character who says "i can hear his voice." speaks again on a later page. Apart from this character, which named character is drawn on that page?
14. Go from the line "i can hear his voice." to the next page where its speaker speaks again. Which other named character is drawn there?
15. After the line "i can hear his voice.", its speaker next speaks on some later page. Which other named character is drawn on that page?
16. Someone says "i can hear his voice.". Find the next page where this character speaks. Who is the other named character drawn on it?
17. The speaker of the line "i can hear his voice." speaks again later in the chapter. On that next page, which other named character is drawn?
18. When the character who says "i can hear his voice." speaks next, on a later page, which other named character is drawn on that page?
19. Track the character who says "i can hear his voice." to their next speaking page. Which other named character is drawn there?
20. Someone says "i can hear his voice.". On the next page with a line by this character, which other named character is drawn?
21. The character who says "i can hear his voice." speaks again later. Name the other named character drawn on the next page where they speak.
22. Find the next page after the line "i can hear his voice." where the same character speaks. Which other named character is drawn on that page?
23. Starting from the line "i can hear his voice.", go to the next page where its speaker speaks. Which other named character is drawn there?
24. The character behind the line "i can hear his voice." speaks again later. On the next such page, which other named character is drawn?
25. Someone says "i can hear his voice.". On the next page where that same character has a line, which other named character is drawn?

## shared_set (multi_hop) — 25 wordings

1. Which named characters are drawn both on the page where someone says "don't let me down, nagisa!" and on the page where someone says "i promised i would never harm any of you..."? Name all of them.  ← current
2. Name all named characters drawn both on the page where someone says "don't let me down, nagisa!" and on the page where someone says "i promised i would never harm any of you...".
3. Someone says "don't let me down, nagisa!" on one page and someone says "i promised i would never harm any of you..." on another. Which named characters are drawn on both pages? Name all of them.
4. Which named characters appear drawn on both pages: the page with "don't let me down, nagisa!" and the page with "i promised i would never harm any of you..."? List every one of them.
5. Find the page where someone says "don't let me down, nagisa!" and the page where someone says "i promised i would never harm any of you...". Name every named character drawn on both.
6. Which named characters are drawn on the page of the line "don't let me down, nagisa!" and also on the page of the line "i promised i would never harm any of you..."? Name all of them.
7. List all named characters drawn on both the page where someone says "don't let me down, nagisa!" and the page where someone says "i promised i would never harm any of you...".
8. Who are all the named characters drawn on both the page with the line "don't let me down, nagisa!" and the page with the line "i promised i would never harm any of you..."?
9. Look at the page where someone says "don't let me down, nagisa!" and the page where someone says "i promised i would never harm any of you...". Which named characters are drawn on both? Give all of their names.
10. Which named characters do the page with "don't let me down, nagisa!" and the page with "i promised i would never harm any of you..." have in common? Name all of them.
11. Name every named character who is drawn on the page where someone says "don't let me down, nagisa!" and also on the page where someone says "i promised i would never harm any of you...".
12. Which named characters are drawn on both of these pages: where someone says "don't let me down, nagisa!", and where someone says "i promised i would never harm any of you..."? Name them all.
13. Two pages: one where someone says "don't let me down, nagisa!", one where someone says "i promised i would never harm any of you...". Which named characters are drawn on both? List them all.
14. Give the names of all named characters drawn on both the page of "don't let me down, nagisa!" and the page of "i promised i would never harm any of you...".
15. Which named characters are drawn on the page where someone says "don't let me down, nagisa!" as well as on the page where someone says "i promised i would never harm any of you..."? Name all of them.
16. Find every named character drawn on both the page with the line "don't let me down, nagisa!" and the page with the line "i promised i would never harm any of you...". Who are they?
17. Which named characters are shown on both the page where someone says "don't let me down, nagisa!" and the page where someone says "i promised i would never harm any of you..."? Give a complete list.
18. Name all named characters that the page where someone says "don't let me down, nagisa!" and the page where someone says "i promised i would never harm any of you..." share.
19. On both the page where someone says "don't let me down, nagisa!" and the page where someone says "i promised i would never harm any of you...", which named characters are drawn? Name all of them.
20. Which named characters are drawn on each of the two pages where someone says "don't let me down, nagisa!" and "i promised i would never harm any of you..."? Name all of them.
21. Who is drawn on both the page with "don't let me down, nagisa!" and the page with "i promised i would never harm any of you..."? Name all such named characters.
22. Identify all named characters drawn both where someone says "don't let me down, nagisa!" and where someone says "i promised i would never harm any of you...".
23. Which named characters can be seen drawn on the page of "don't let me down, nagisa!" and also on the page of "i promised i would never harm any of you..."? Name every one.
24. Compare the page where someone says "don't let me down, nagisa!" with the page where someone says "i promised i would never harm any of you...". Name all named characters drawn on both.
25. Which named characters are on both pages, the one where someone says "don't let me down, nagisa!" and the one where someone says "i promised i would never harm any of you..."? Name all of them.

## shared_character (multi_hop) — 20 wordings

1. Which named character is drawn both on the page where someone says "don't let me down, nagisa!" and on the page where someone says "i promised i would never harm any of you..."?  ← current
2. Someone says "don't let me down, nagisa!" on one page and someone says "i promised i would never harm any of you..." on another. Which named character is drawn on both pages?
3. Which named character is drawn on the page of the line "don't let me down, nagisa!" and also on the page of the line "i promised i would never harm any of you..."?
4. Find the page where someone says "don't let me down, nagisa!" and the page where someone says "i promised i would never harm any of you...". Which named character is drawn on both?
5. Who is the named character drawn on both the page with "don't let me down, nagisa!" and the page with "i promised i would never harm any of you..."?
6. Which named character appears drawn on both pages: the page with "don't let me down, nagisa!" and the page with "i promised i would never harm any of you..."?
7. Look at the page where someone says "don't let me down, nagisa!" and the page where someone says "i promised i would never harm any of you...". Which named character is drawn on both?
8. Which named character do the page with "don't let me down, nagisa!" and the page with "i promised i would never harm any of you..." have in common?
9. Which named character is drawn on the page where someone says "don't let me down, nagisa!" as well as on the page where someone says "i promised i would never harm any of you..."?
10. Two pages: one where someone says "don't let me down, nagisa!", one where someone says "i promised i would never harm any of you...". Which named character is drawn on both?
11. Name the named character drawn on both the page of "don't let me down, nagisa!" and the page of "i promised i would never harm any of you...".
12. Which named character is shown on both the page where someone says "don't let me down, nagisa!" and the page where someone says "i promised i would never harm any of you..."?
13. Which named character is drawn on each of the two pages where someone says "don't let me down, nagisa!" and "i promised i would never harm any of you..."?
14. On both the page where someone says "don't let me down, nagisa!" and the page where someone says "i promised i would never harm any of you...", which named character is drawn?
15. Who is drawn on both the page with the line "don't let me down, nagisa!" and the page with the line "i promised i would never harm any of you..."? Give the named character.
16. Identify the named character drawn both where someone says "don't let me down, nagisa!" and where someone says "i promised i would never harm any of you...".
17. Which named character can be seen drawn on the page of "don't let me down, nagisa!" and also on the page of "i promised i would never harm any of you..."?
18. Compare the page where someone says "don't let me down, nagisa!" with the page where someone says "i promised i would never harm any of you...". Which named character is drawn on both?
19. Which named character is on both pages, the one where someone says "don't let me down, nagisa!" and the one where someone says "i promised i would never harm any of you..."?
20. Which named character is drawn on the same pages as the lines "don't let me down, nagisa!" and "i promised i would never harm any of you...", that is, on both of those pages?

## quote_order (story_order) — 25 wordings
Fixed text after every wording: *Answer with the four letters.*

1. Put these lines in the order they appear in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…".  ← current
2. In what order do these lines appear in the chapter, from first to last? A) "…"; B) "…"; C) "…"; D) "…".
3. Arrange these lines in the order they occur in the chapter, earliest first: A) "…"; B) "…"; C) "…"; D) "…".
4. Order these lines from first to last as they appear in the chapter: A) "…"; B) "…"; C) "…"; D) "…".
5. Sort these lines by when they appear in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…".
6. These lines come from different pages of the chapter. Put them in chapter order, first to last: A) "…"; B) "…"; C) "…"; D) "…".
7. Which order do these lines come in, from the start of the chapter to the end? A) "…"; B) "…"; C) "…"; D) "…".
8. Put these lines into the order in which they are said in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…".
9. Rank these lines from earliest to latest in the chapter: A) "…"; B) "…"; C) "…"; D) "…".
10. List these lines in the order a reader meets them in the chapter: A) "…"; B) "…"; C) "…"; D) "…".
11. From first to last, in what order are these lines said in the chapter? A) "…"; B) "…"; C) "…"; D) "…".
12. Arrange the following lines in chapter order, from first to last: A) "…"; B) "…"; C) "…"; D) "…".
13. Order the following lines as they appear in the chapter, starting with the earliest: A) "…"; B) "…"; C) "…"; D) "…".
14. Reading the chapter from the start, in which order do these lines appear? A) "…"; B) "…"; C) "…"; D) "…".
15. Sort the lines below into the order they occur in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…".
16. Place these lines in the order in which they appear in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…".
17. In which order are these lines found in the chapter, first to last? A) "…"; B) "…"; C) "…"; D) "…".
18. Put the following lines in order of appearance in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…".
19. Here are some lines from the chapter in mixed order. Put them in the right order, first to last: A) "…"; B) "…"; C) "…"; D) "…".
20. These lines are shuffled. Order them as they appear in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…".
21. What is the chapter order of these lines, from first to last? A) "…"; B) "…"; C) "…"; D) "…".
22. Arrange these lines from the one that appears first in the chapter to the one that appears last: A) "…"; B) "…"; C) "…"; D) "…".
23. Order these lines by their position in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…".
24. Restore the chapter order of these lines, first to last: A) "…"; B) "…"; C) "…"; D) "…".
25. Which line comes first in the chapter, which next, and so on? Order them: A) "…"; B) "…"; C) "…"; D) "…".

## event_order (event) — 20 wordings
Fixed text after every wording: *Answer with the four letters.*

1. Put these moments in the order they happen in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…"  ← current
2. In what order do these moments happen in the chapter, from first to last? A) "…"; B) "…"; C) "…"; D) "…"
3. Arrange these moments in the order they occur in the chapter, earliest first: A) "…"; B) "…"; C) "…"; D) "…"
4. Order these moments from first to last as they happen in the chapter: A) "…"; B) "…"; C) "…"; D) "…"
5. Sort these moments by when they happen in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…"
6. These moments come from different pages of the chapter. Put them in chapter order, first to last: A) "…"; B) "…"; C) "…"; D) "…"
7. Which order do these moments come in, from the start of the chapter to the end? A) "…"; B) "…"; C) "…"; D) "…"
8. Rank these moments from earliest to latest in the chapter: A) "…"; B) "…"; C) "…"; D) "…"
9. List these moments in the order a reader sees them in the chapter: A) "…"; B) "…"; C) "…"; D) "…"
10. Arrange the following moments in chapter order, from first to last: A) "…"; B) "…"; C) "…"; D) "…"
11. Order the following moments as they happen in the chapter, starting with the earliest: A) "…"; B) "…"; C) "…"; D) "…"
12. Reading the chapter from the start, in which order do these moments happen? A) "…"; B) "…"; C) "…"; D) "…"
13. Place these moments in the order in which they happen in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…"
14. Here are some moments from the chapter in mixed order. Put them in the right order, first to last: A) "…"; B) "…"; C) "…"; D) "…"
15. These moments are shuffled. Order them as they happen in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…"
16. What is the chapter order of these moments, from first to last? A) "…"; B) "…"; C) "…"; D) "…"
17. Arrange these moments from the one that happens first in the chapter to the one that happens last: A) "…"; B) "…"; C) "…"; D) "…"
18. Order these moments by their position in the chapter, first to last: A) "…"; B) "…"; C) "…"; D) "…"
19. Restore the chapter order of these moments, first to last: A) "…"; B) "…"; C) "…"; D) "…"
20. Which moment comes first in the chapter, which next, and so on? Order them: A) "…"; B) "…"; C) "…"; D) "…"

## event_actor_choice (event) — 12 wordings
Note: {clause} is the checked description turned into a question; only the frame around it changes

1. On the page where someone says "i can hear his voice.", in the foreground, which named character with spiky blond hair is crouched low, shouting?  ← current
2. On the page with the line "i can hear his voice.", in the foreground, which named character with spiky blond hair is crouched low, shouting?
3. Look at the page where someone says "i can hear his voice.": in the foreground, which named character with spiky blond hair is crouched low, shouting?
4. Someone says "i can hear his voice.". On that page, in the foreground, which named character with spiky blond hair is crouched low, shouting?
5. Go to the page where someone says "i can hear his voice.". There, in the foreground, which named character with spiky blond hair is crouched low, shouting?
6. On the same page as the line "i can hear his voice.", in the foreground, which named character with spiky blond hair is crouched low, shouting?
7. Find the page where someone says "i can hear his voice.". On it, in the foreground, which named character with spiky blond hair is crouched low, shouting?
8. On the page where the line "i can hear his voice." appears, in the foreground, which named character with spiky blond hair is crouched low, shouting?
9. Turn to the page where someone says "i can hear his voice.". On that page, in the foreground, which named character with spiky blond hair is crouched low, shouting?
10. Consider the page where someone says "i can hear his voice.". Here, in the foreground, which named character with spiky blond hair is crouched low, shouting?
11. On the page containing the line "i can hear his voice.", in the foreground, which named character with spiky blond hair is crouched low, shouting?
12. Someone says "i can hear his voice.". Looking at that page, in the foreground, which named character with spiky blond hair is crouched low, shouting?

## next_line_speaker (dialogue, experimental) — 20 wordings

1. Right after someone says "i can hear his voice.", who says the next line on the same page?  ← current
2. Someone says "i can hear his voice.". Who says the next line on that page?
3. On the same page, who says the line that comes right after "i can hear his voice."?
4. Who speaks next on the page, right after someone says "i can hear his voice."?
5. After the line "i can hear his voice.", who says the following line on the same page?
6. Someone says "i can hear his voice.". Who has the next line on this page?
7. Which character says the line directly after "i can hear his voice." on the same page?
8. On the page where someone says "i can hear his voice.", who says the very next line?
9. Who answers or speaks next on the same page after the line "i can hear his voice."?
10. The line "i can hear his voice." is followed by another line on the same page. Who says it?
11. Who says the next line after "i can hear his voice.", on the same page?
12. Right after the line "i can hear his voice.", which character speaks next on that page?
13. In reading order on that page, who says the line after "i can hear his voice."?
14. Someone says "i can hear his voice.". Which character says the next line on the page?
15. Who is the speaker of the line that comes right after "i can hear his voice." on the same page?
16. On that same page, who speaks immediately after someone says "i can hear his voice."?
17. After someone says "i can hear his voice.", who says the next line on the page?
18. Which character has the line right after "i can hear his voice." on the same page?
19. Following the line "i can hear his voice." on the same page, who speaks next?
20. Who says the line that follows "i can hear his voice." on the same page?

## page_line_order (story_order, experimental) — 20 wordings
Fixed text after every wording: *Answer with the four letters.*

1. These four lines are on the same page. Put them in reading order, first to last: A) "…"; B) "…"; C) "…"; D) "…".  ← current
2. These four lines come from one page. In what order are they read, first to last? A) "…"; B) "…"; C) "…"; D) "…".
3. All four lines are on the same page. Arrange them in reading order: A) "…"; B) "…"; C) "…"; D) "…".
4. Order these four lines from the same page as a reader reads them, first to last: A) "…"; B) "…"; C) "…"; D) "…".
5. These lines share one page. Put them in the order they are read, first to last: A) "…"; B) "…"; C) "…"; D) "…".
6. Four lines from a single page: in which order are they read, first to last? A) "…"; B) "…"; C) "…"; D) "…".
7. On one page there are these four lines. Sort them into reading order: A) "…"; B) "…"; C) "…"; D) "…".
8. Put these four lines from the same page into reading order, first to last: A) "…"; B) "…"; C) "…"; D) "…".
9. These four lines appear on one page. Which order are they read in, first to last? A) "…"; B) "…"; C) "…"; D) "…".
10. Arrange these four lines from the same page from first read to last read: A) "…"; B) "…"; C) "…"; D) "…".
11. Reading the page in the normal way, in what order do these four lines come? A) "…"; B) "…"; C) "…"; D) "…".
12. These four lines are all on one page. Restore their reading order, first to last: A) "…"; B) "…"; C) "…"; D) "…".
13. Here are four lines from the same page in mixed order. Put them in reading order: A) "…"; B) "…"; C) "…"; D) "…".
14. In what order would a reader read these four lines from the same page? A) "…"; B) "…"; C) "…"; D) "…".
15. Sort these four lines, all from one page, into the order they are read, first to last: A) "…"; B) "…"; C) "…"; D) "…".
16. These four lines are on a single page. Order them as they are read, first to last: A) "…"; B) "…"; C) "…"; D) "…".
17. Four lines on the same page are listed below. Put them in reading order, first to last: A) "…"; B) "…"; C) "…"; D) "…".
18. Which line on this page is read first, which next, and so on? Order these four lines: A) "…"; B) "…"; C) "…"; D) "…".
19. These four lines come from the same page. Arrange them in the order they are read: A) "…"; B) "…"; C) "…"; D) "…".
20. Order these four lines from one page by reading order, first to last: A) "…"; B) "…"; C) "…"; D) "…".
