"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const {graphPreset, selectGraph} = require("./graph.js");

const chapter = JSON.parse(fs.readFileSync(0, "utf8"));
const nodes = new Map(chapter.nodes.map(n => [n.id, n]));
const page = chapter.meta.page_ids[0];
const bulma = "dragon-ball__bulma";
const goku = "dragon-ball__son-goku";
const result = selectGraph(nodes, chapter.facts, graphPreset("overview"));
assert.equal(result.ids.size, 16);
assert(result.edges.some(f => f[1] === "next_page"));
assert(result.edges.some(f => f[1] === "co_present" && f[2].includes(bulma) && f[2].includes(goku)));
assert(result.edges.every(f => f[2].every(id => result.ids.has(id))));

const settings = graphPreset("dialogue", page);
const regional = selectGraph(nodes, chapter.facts, settings);
assert(regional.edges.some(f => f[1] === "spoken_by"));
assert(regional.edges.every(f => f[4].includes(page)));
settings.focus = bulma;
settings.hops = 1;
const one = selectGraph(nodes, chapter.facts, settings);
assert(one.edges.length > 0 && one.edges.every(f => f[2].includes(bulma)));
settings.hops = 3;
const three = selectGraph(nodes, chapter.facts, settings);
assert(three.edges.length > one.edges.length);
assert(three.edges.some(f => f[1] === "spoken_by"));
settings.relations.delete("spoken_by");
assert(selectGraph(nodes, chapter.facts, settings).edges.every(f => f[1] !== "spoken_by"));
settings.limit = 1;
const limited = selectGraph(nodes, chapter.facts, settings);
assert.equal(limited.edges.length, 1);
assert(limited.matching > limited.edges.length);
console.log("Real chapter graph filter checks passed");
