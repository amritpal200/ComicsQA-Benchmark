"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const {answerText, collectPages, matchQuestions} = require("./release.js");
const {items, chapters} = JSON.parse(fs.readFileSync(0, "utf8"));

assert.equal(items.length, 7434);
assert.equal(Object.keys(chapters).length, 50);
assert.equal(collectPages(items, chapters).length, 1864);
const filters = {series:"Dragon Ball", track:"official", category:"dialogue"};
const matching = matchQuestions(items, filters, chapters);
assert(matching.length > 0);
assert(matching.every(i => chapters[i.chapter_id].series === filters.series &&
  i.track === filters.track && i.category === filters.category));
assert.equal(matchQuestions(items, {track:"experimental"}, chapters).length, 491);
assert.equal(matchQuestions(items, {answer_format:"count"}, chapters).length, 2570);
assert.equal(matchQuestions(items, {review:"required"}, chapters).length, 884);
assert.deepEqual(matchQuestions(items, {search:matching[0].id}, chapters), [matching[0]]);
const pages = collectPages(matching, chapters);
assert(pages.every(p => p.items.every(i => matching.includes(i) &&
  i.complexity.necessary_pages.includes(p.pos))));
assert.equal(new Set(pages.map(p => p.id)).size, pages.length);
const choice = items.find(i => i.answer.format === "choice");
assert(answerText(choice).includes(choice.options.find(o => o.letter === choice.answer.value).text));
console.log("Release filter and page grouping checks passed");
