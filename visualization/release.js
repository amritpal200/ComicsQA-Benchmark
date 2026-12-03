"use strict";

const PAGE_SIZE = 24;
const $ = id => document.getElementById(id);
const app = {view: "questions", offset: 0, filters: {}, labels: {}, matching: []};
const imageUrl = id => "/api/image?" + new URLSearchParams({page: id});
const title = value => String(value).replaceAll("_", " ");
const format = value => value === null ? "—" : Array.isArray(value) ? value.map(format).join(", ") :
  typeof value === "object" ? JSON.stringify(value) : String(value);

function el(tag, text, props = {}) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  Object.assign(node, props);
  return node;
}

function button(text, click) {
  return el("button", text, {type:"button", onclick:click});
}

function bubble(text) {
  return el("span", title(text), {className:"pill"});
}

function group(className, ...children) {
  const node = el("div", undefined, {className});
  node.append(...children);
  return node;
}

function answerText(item) {
  const value = item.answer.value;
  const option = item.answer.format === "choice" && item.options.find(o => o.letter === value);
  return option ? value + " · " + option.text : format(value);
}

function matchQuestions(items, filters, chapters) {
  const terms = (filters.search || "").toLowerCase().trim().split(/\s+/).filter(Boolean);
  return items.filter(item => {
    for (const key of ["chapter_id", "track", "split", "category", "family", "question_form"]) {
      if (filters[key] && item[key] !== filters[key]) return false;
    }
    if (filters.series && chapters[item.chapter_id].series !== filters.series) return false;
    if (filters.answer_format && item.answer.format !== filters.answer_format) return false;
    if (filters.tag && !item.tags.includes(filters.tag)) return false;
    if (filters.review && (filters.review === "required") !== item.needs_human_verification) return false;
    if (filters.page_count === "single" && item.complexity.necessary_pages.length !== 1) return false;
    if (filters.page_count === "multiple" && item.complexity.necessary_pages.length < 2) return false;
    if (terms.length) {
      const field = [item.id, item.question, answerText(item), chapters[item.chapter_id].title].join(" ").toLowerCase();
      if (!terms.every(term => field.includes(term))) return false;
    }
    return true;
  });
}

function collectPages(items, chapters) {
  const refs = new Map();
  for (const item of items) {
    const chapter = chapters[item.chapter_id];
    for (const pos of new Set(item.complexity.necessary_pages)) {
      const id = chapter.pages[pos - 1];
      if (!refs.has(id)) refs.set(id, {id, pos, chapter: item.chapter_id, items: [], categories: new Set()});
      const page = refs.get(id);
      page.items.push(item);
      page.categories.add(item.category);
    }
  }
  return [...refs.values()].sort((a,b) => a.chapter.localeCompare(b.chapter) || a.pos - b.pos);
}

function resetPosition() {
  app.offset = 0;
  render();
}

function buildFilters() {
  const root = $("filters");
  const search = el("input", undefined, {type:"search", id:"search", placeholder:"Question, answer or ID"});
  search.oninput = () => { app.filters.search = search.value; resetPosition(); };
  root.append(group("", el("label", "Search", {htmlFor:"search"}), search));
  const distinct = get => [...new Set(app.catalog.items.flatMap(get).filter(v => v != null))].sort();
  const options = (values, label = title) => values.map(value => [value, label(value)]);
  const chapters = app.catalog.chapters;
  const specs = [
    ["category", "Category", options(distinct(i => i.category))],
    ["family", "Question family", options(distinct(i => i.family))],
    ["answer_format", "Answer format", options(distinct(i => i.answer.format))],
    ["question_form", "Question form", options(distinct(i => i.question_form))],
    ["series", "Series", options(distinct(i => chapters[i.chapter_id].series), x => x)],
    ["chapter_id", "Chapter", options(Object.keys(chapters).sort(), x => chapters[x].title)],
    ["track", "Track", options(distinct(i => i.track))],
    ["split", "Split", options(distinct(i => i.split))],
    ["tag", "Benchmark tag", options(distinct(i => i.tags))],
    ["page_count", "Saved evidence pages", [["single","One page"], ["multiple","Multiple pages"]]],
    ["review", "Human review", [["required","Flagged for review"], ["unflagged","No review flag"]]]
  ];
  for (const [key, name, values] of specs) {
    const select = el("select", undefined, {id:key});
    select.add(new Option("All", ""));
    for (const [value, label] of values) select.add(new Option(label, value));
    select.onchange = () => { app.filters[key] = select.value; resetPosition(); };
    root.append(group("", el("label", name, {htmlFor:key}), select));
  }
  const labels = el("select", undefined, {id:"custom-label"});
  labels.onchange = () => { app.filters.custom = labels.value; resetPosition(); };
  root.append(group("", el("label", "My page label", {htmlFor:"custom-label"}), labels));
  updateLabelsControl();
}

function updateLabelsControl() {
  const control = $("custom-label");
  const values = [...new Set(Object.values(app.labels).flat())].sort();
  control.replaceChildren(new Option("All pages", ""));
  values.forEach(label => control.add(new Option(label, label)));
  control.value = values.includes(app.filters.custom) ? app.filters.custom : "";
  app.filters.custom = control.value;
}

function questionCard(item) {
  const chapter = app.catalog.chapters[item.chapter_id];
  const article = el("article", undefined, {className:"card question-card"});
  const pills = [item.category, item.family, item.answer.format, item.track, item.split];
  if (item.needs_human_verification) pills.push("human review required");
  article.append(el("p", chapter.title, {className:"muted"}), group("pills", ...pills.map(bubble)),
    el("h3", item.question));
  if (item.options.length) {
    const options = el("details");
    const list = el("ul", undefined, {className:"option-list"});
    for (const option of item.options) list.append(el("li", option.letter + " · " + option.text));
    options.append(el("summary", "Answer options"), list);
    article.append(options);
  }
  const answer = group("answer-box", el("strong", "Answer"), el("div", answerText(item)));
  if (item.answer.format === "character" && item.answer.accepted_forms?.length) {
    answer.append(el("div", "Accepted forms: " + format(item.answer.accepted_forms), {className:"muted"}));
  }
  article.append(answer);
  const positions = item.complexity.necessary_pages;
  article.append(el("p", "Saved evidence pages", {className:"muted"}),
    group("controls", ...positions.map(pos => button("Page " + pos, () => openPage(item.chapter_id, pos, [item])))),
    el("p", item.id + (item.tags.length ? " · " + item.tags.join(", ") : ""), {className:"muted"}));
  return article;
}

function galleryCard(page) {
  const chapter = app.catalog.chapters[page.chapter];
  const figure = el("figure", undefined, {className:"gallery-card"});
  const open = button("", () => openPage(page.chapter, page.pos, page.items));
  const description = chapter.title + " · Page " + page.pos;
  open.setAttribute("aria-label", "Open " + description);
  open.append(el("img", undefined, {src:imageUrl(page.id), alt:description, loading:"lazy"}));
  const caption = el("figcaption");
  caption.append(el("strong", description), el("span", page.items.length + " matching QA" + (page.items.length === 1 ? "" : "s")),
    group("pills", ...[...page.categories, ...(app.labels[page.id] || [])].map(bubble)));
  figure.append(open, caption);
  return figure;
}

function openPage(chapterId, pos, linked = null, focusImage = false) {
  const chapter = app.catalog.chapters[chapterId];
  const id = chapter.pages[pos - 1];
  if (linked === null) {
    linked = app.matching.filter(item => item.chapter_id === chapterId && item.complexity.necessary_pages.includes(pos));
  }
  $("page-title").textContent = chapter.title + " · Page " + pos;
  const img = el("img", undefined, {src:imageUrl(id), alt:$("page-title").textContent, className:"release-page-img"});
  const error = el("p", "Image unavailable. Check the server’s image root.", {className:"error", hidden:true});
  img.onerror = () => { error.hidden = false; };
  const nav = group("controls",
    button("← Previous page", () => openPage(chapterId, pos - 1, null, true)),
    button("Next page →", () => openPage(chapterId, pos + 1, null, true)));
  nav.children[0].disabled = pos <= 1;
  nav.children[1].disabled = pos >= chapter.pages.length;
  const labelField = el("input", undefined, {id:"page-label-input", value:(app.labels[id] || []).join(", "),
    placeholder:"For example: dialogue, action", maxLength:240});
  const feedback = el("p", "", {className:"muted"});
  feedback.setAttribute("role", "status");
  const editor = el("form", undefined, {className:"page-labels"});
  editor.append(el("label", "My page labels (comma-separated)", {htmlFor:labelField.id}), labelField,
    el("button", "Save labels", {type:"submit"}), feedback);
  editor.onsubmit = event => {
    event.preventDefault();
    const values = [...new Set(labelField.value.split(",").map(x => x.trim().toLowerCase()).filter(Boolean))];
    const next = {...app.labels};
    if (values.length) next[id] = values; else delete next[id];
    try {
      localStorage.setItem(app.labelKey, JSON.stringify(next));
    } catch (error) {
      feedback.textContent = "Could not save labels in this browser.";
      return;
    }
    app.labels = next;
    updateLabelsControl();
    feedback.textContent = "Saved in this browser.";
    render();
  };
  const related = el("details", undefined, {className:"page-questions"});
  const items = el("ul");
  for (const item of linked.slice(0, 100)) items.append(el("li", item.question + " → " + answerText(item)));
  related.append(el("summary", linked.length + " matching questions citing this page"), items);
  if (linked.length > 100) related.append(el("p", "First 100 shown. Narrow the question filters to inspect fewer items."));
  $("page-body").replaceChildren(nav, img, error, editor, ...(linked.length ? [related] : []));
  if (!$("page-dialog").open) $("page-dialog").showModal();
  else if (focusImage) $("page-dialog").scrollTop = 0;
}

function pageResult() {
  const pages = collectPages(app.matching, app.catalog.chapters);
  return app.filters.custom ? pages.filter(p => (app.labels[p.id] || []).includes(app.filters.custom)) : pages;
}

function render() {
  app.matching = matchQuestions(app.catalog.items, app.filters, app.catalog.chapters);
  const gallery = app.view === "pages";
  $("questions-view").setAttribute("aria-pressed", String(!gallery));
  $("pages-view").setAttribute("aria-pressed", String(gallery));
  $("export").hidden = !gallery;
  $("custom-label").parentElement.hidden = !gallery;
  const results = gallery ? pageResult() : app.matching;
  const total = results.length;
  const questionCount = gallery && app.filters.custom ?
    new Set(results.flatMap(p => p.items.map(i => i.id))).size : app.matching.length;
  app.offset = Math.min(app.offset, Math.max(0, (Math.ceil(total / PAGE_SIZE) - 1) * PAGE_SIZE));
  const groupName = gallery ? "comic pages" : "questions";
  const listing = results.slice(app.offset, app.offset + PAGE_SIZE);
  $("result-count").textContent = total ?
    (app.offset + 1) + "–" + (app.offset + listing.length) + " of " + total.toLocaleString() + " " + groupName +
    (gallery ? " · cited by " + questionCount.toLocaleString() + " matching questions" : "") :
    "No " + groupName + " match these filters.";
  const cards = listing.map(gallery ? galleryCard : questionCard);
  $("items").replaceChildren(...(gallery ? [group("page-gallery", ...cards)] : cards));
  const move = delta => {
    app.offset += delta;
    render();
    $("result-count").scrollIntoView({block:"start"});
  };
  const before = button("← Previous results", () => move(-PAGE_SIZE));
  const after = button("Next results →", () => move(PAGE_SIZE));
  before.disabled = app.offset === 0;
  after.disabled = app.offset + PAGE_SIZE >= total;
  $("pagination").replaceChildren(...(total > PAGE_SIZE ? [before, after] : []));
}

function exportLabels() {
  const body = JSON.stringify({version: app.catalog.version, labels_by_page_id: app.labels}, null, 2);
  const url = URL.createObjectURL(new Blob([body], {type:"application/json"}));
  const link = el("a", undefined, {href:url, download:"comicsqa-v0-page-labels.json"});
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function start() {
  try {
    const response = await fetch("/api/release");
    const catalog = await response.json();
    if (!response.ok) throw new Error(catalog.error || response.statusText);
    app.catalog = catalog;
    app.labelKey = "comicsqa.page-labels:" + catalog.version;
    try {
      const saved = JSON.parse(localStorage.getItem(app.labelKey) || "{}");
      app.labels = Object.fromEntries(Object.entries(saved).filter(([, labels]) =>
        Array.isArray(labels) && labels.every(label => typeof label === "string")));
    } catch (error) { app.labels = {}; }
    const chapters = Object.values(catalog.chapters);
    const cover = chapters.find(c => c.series === "Dragon Ball") || chapters[0];
    if (cover) {
      $("banner-image").src = imageUrl(cover.pages[0]);
      $("banner-image").hidden = false;
    }
    const experimental = catalog.items.filter(i => i.track === "experimental").length;
    $("release-summary").textContent = catalog.items.length.toLocaleString() + " questions · " + chapters.length +
      " chapters · " + experimental.toLocaleString() + " experimental · " + title(catalog.status);
    buildFilters();
    $("questions-view").onclick = () => { app.view = "questions"; resetPosition(); };
    $("pages-view").onclick = () => { app.view = "pages"; resetPosition(); };
    $("reset").onclick = () => {
      app.filters = {};
      $("search").value = "";
      $("filters").querySelectorAll("select").forEach(select => { select.value = ""; });
      resetPosition();
    };
    $("export").onclick = exportLabels;
    $("workspace").hidden = false;
    render();
  } catch (error) { $("release-summary").textContent = "Could not load release. " + error.message; }
}

if (typeof module !== "undefined") module.exports = {matchQuestions, collectPages, answerText};
else start();
