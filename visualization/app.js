"use strict";

const $ = id => document.getElementById(id);
const state = {tab: "graph", chapter: null, page: 0, layers: new Set(["Appearance", "Text"]), request: 0, openFilters: new Set()};
const imageUrl = id => "/api/image?" + new URLSearchParams({page: id});
const descriptions = {
  present: "An identity is present on a page when one of its appearances is linked to that page.",
  speaks_on: "A text region links to a speaker appearance. That appearance links to a character identity.",
  co_present: "Two distinct identities are recorded on the same supplied page. This relation does not imply an interaction.",
  is_char: "A drawn appearance links to the chapter graph’s character identity.",
  spoken_by: "A human speaker link connects a text region to the appearance of its speaker.",
  on_page: "This relation anchors a region to a supplied image.",
  next_page: "Sequence order follows the supplied chapter images, including unannotated pages.",
  named: "A graph identity has an annotation name. Readability is checked independently against chapter text."
};
function element(tag, text, props = {}) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  Object.assign(node, props);
  return node;
}
function button(text, action, title = "") {
  return element("button", text, {type: "button", onclick: action, title});
}
function select(options, current, change, label) {
  const node = element("select");
  node.setAttribute("aria-label", label);
  options.forEach(([id, text]) => node.add(new Option(text, id)));
  node.value = current;
  node.onchange = () => change(node.value);
  return node;
}
function section(title, ...children) {
  const card = element("section", undefined, {className: "card"});
  card.append(element("h2", title), ...children);
  return card;
}
function group(...children) {
  const node = element("div", undefined, {className: "controls"});
  node.append(...children);
  return node;
}
function sideBySide(left, right) {
  const node = element("div", undefined, {className: "layout"});
  node.append(left, right);
  return node;
}
function status(value, error = false) {
  $("status").textContent = value;
  $("status").className = error ? "error" : "";
}
async function api(path, query, options) {
  const res = await fetch(path + (query ? "?" + new URLSearchParams(query) : ""), options);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || res.statusText);
  return data;
}
function label(id) {
  const n = state.nodes.get(id);
  if (!n) return String(id);
  if (n.type === "Page") return "Page " + (state.pageIndex.get(id) + 1);
  if (n.type === "Character") return n.canonical_name || "Unnamed · " + id.split("__").slice(-2).join(" / ");
  if (n.type === "Appearance") return (state.nodes.get(n.identity_id)?.canonical_name || "Unnamed") + " · " + id.split("__").pop();
  return n.type + " · " + id.split("__").pop();
}
function pageLink(id, name = label(id)) {
  return button(name, () => {
    if (!state.pageIndex.has(id)) return;
    state.page = state.pageIndex.get(id);
    if ($("inspector").open) $("inspector").close();
    switchView("dataset");
  });
}
function jsonDetails(title, data) {
  const details = element("details");
  details.append(element("summary", title), element("pre", JSON.stringify(data, null, 2)));
  return details;
}
let inspection = 0;
async function inspect(id) {
  const token = ++inspection;
  const chapter = state.chapter;
  $("detail-title").textContent = state.nodes.has(id) ? label(id) : "Evidence record";
  $("detail").textContent = "Loading evidence…";
  if (!$("inspector").open) $("inspector").showModal();
  try {
    const data = await api("/api/detail", {chapter, id});
    if (token !== inspection || chapter !== state.chapter) return;
    const detail = $("detail");
    detail.replaceChildren();
    if (data.rel) {
      detail.append(element("h3", data.rel + "(" + data.args.map(label).join(", ") + ")"),
        element("p", descriptions[data.rel] || "A relation stored in the graph."),
        element("p", "Origin " + data.origin + " · " + (data.answer_eligible ? "Eligible as an input to CRL" : "Context only")));
      if (data.premises?.length) {
        detail.append(element("h3", "Derived from"));
        data.premises.forEach(premise => detail.append(button(state.facts.get(premise)?.[1] || "Premise", () => inspect(premise), premise)));
      }
    }
    const transcript = state.transcripts.get(id);
    if (transcript) detail.append(transcriptCard(transcript));
    const pages = data.page_ids || [data.page_id, data.type === "Page" ? data.id : null].filter(Boolean);
    if (pages.length) detail.append(group(...pages.map(p => pageLink(p))));
    if (data.type === "Appearance" && state.nodes.has(data.identity_id)) {
      detail.append(button("Follow identity to the graph", () => {
        state.graph = graphPreset("overview");
        state.graph.unnamed = true;
        state.graph.focus = data.identity_id;
        state.selected = data.identity_id;
        $("inspector").close();
        switchView("graph");
      }));
    }
    if (data.rel) {
      const members = data.args.filter(arg => state.nodes.has(arg));
      if (members.length) detail.append(group(...members.map(arg => button(label(arg), () => inspect(arg)))));
    }
    if (Array.isArray(data.sources)) {
      const sources = data.sources.slice(0, 12).map(s => ({file: s.file, pointer: s.pointer, sha256: s.sha256}));
      detail.append(jsonDetails("Source references" + (sources.length < data.sources.length ? " (first 12)" : ""), sources));
    }
    detail.append(jsonDetails("Record JSON", data));
  } catch (err) {
    if (token === inspection) $("detail").textContent = err.message;
  }
}
function transcriptCard(t) {
  const box = element("div", undefined, {className: "insight"});
  box.append(element("strong", t.quote_eligible ? "Verified transcript" : "OCR evidence · " + t.status));
  if (t.consensus) box.append(element("p", t.consensus));
  box.append(jsonDetails("Compare OCR reads", {MAGI: t.magi_text, PaddleOCR: t.paddle_text}));
  return box;
}
async function loadChapter(chapter) {
  const turn = ++state.request;
  status("Loading chapter graph and OCR evidence…");
  $("view").replaceChildren();
  $("stats").textContent = "";
  try {
    const d = await api("/api/chapter", {chapter});
    if (turn !== state.request) return;
    state.chapter = chapter;
    state.d = d;
    state.page = 0;
    state.nodes = new Map(d.nodes.map(n => [n.id, n]));
    state.facts = new Map(d.facts.map(f => [f[0], f]));
    state.transcripts = new Map(d.transcripts.map(t => [t.text_id, t]));
    state.pageIndex = new Map(d.meta.page_ids.map((p, i) => [p, i]));
    state.graph = graphPreset("overview");
    state.selected = "";
    $("chapter-name").textContent = d.meta.series + " · Chapter " + d.meta.chapter_number;
    $("cover").src = imageUrl(d.meta.page_ids[0]);
    $("stats").textContent = d.meta.split + " · " + d.meta.page_ids.length + " pages · " + d.nodes.length.toLocaleString() +
      " nodes · " + d.facts.length.toLocaleString() + " facts";
    status("");
    render();
  } catch (err) {
    if (turn === state.request) status(err.message, true);
  }
}
function switchView(tab) {
  state.tab = tab;
  render();
}
function render() {
  document.querySelectorAll("#tabs button").forEach(b => b.setAttribute("aria-current", String(b.dataset.tab === state.tab)));
  if (!state.d) return;
  const builders = {dataset: datasetView, graph: graphView, crl: crlView};
  $("view").replaceChildren(builders[state.tab]());
}
function svg(tag, attrs, text) {
  const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
  Object.entries(attrs).forEach(([k, v]) => n.setAttribute(k, v));
  if (text !== undefined) n.textContent = text;
  return n;
}
function keyboardClick(node, action) {
  node.setAttribute("tabindex", "0");
  node.setAttribute("role", "button");
  node.addEventListener("click", action);
  node.addEventListener("keydown", e => {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); action(); }
  });
}
function datasetView() {
  const ids = state.d.meta.page_ids;
  const id = ids[state.page];
  const page = state.nodes.get(id);
  const regions = state.d.nodes.filter(n => n.page_id === id && n.box);
  const setPage = i => { state.page = i; render(); };
  const previous = button("← Previous", () => setPage(state.page - 1));
  const next = button("Next →", () => setPage(state.page + 1));
  previous.disabled = state.page === 0;
  next.disabled = state.page === ids.length - 1;
  const layers = group(...["Appearance", "Text", "Panel", "Tail"].map(type => {
    const b = button({Appearance: "Characters", Text: "Text", Panel: "Panels", Tail: "Tails"}[type], () => {
      if (state.layers.has(type)) state.layers.delete(type); else state.layers.add(type);
      render();
    });
    b.setAttribute("aria-current", state.layers.has(type));
    return b;
  }));
  const canvas = element("div", undefined, {className: "page"});
  const pageImg = element("img", undefined, {src: imageUrl(id), alt: label(id) + " of " + state.d.meta.series,
    width: page.width, height: page.height});
  pageImg.style.height = "auto";
  pageImg.onerror = () => status("Page image unavailable. Check the configured image root.", true);
  const overlay = svg("svg", {viewBox: "0 0 " + page.width + " " + page.height, "aria-label": "Annotation boxes"});
  regions.filter(n => state.layers.has(n.type)).sort((a,b) => (b.area || 0) - (a.area || 0)).forEach(n => {
    const [x, y, right, bottom] = n.box;
    const rect = svg("rect", {x, y, width: right - x, height: bottom - y, class: "box " + n.type, "aria-label": label(n.id)});
    rect.append(svg("title", {}, label(n.id)));
    keyboardClick(rect, () => inspect(n.id));
    overlay.append(rect);
  });
  canvas.append(pageImg, overlay);
  const pageNav = group(previous, select(ids.map((p, i) => [i, label(p)]), state.page, i => setPage(Number(i)), "Page"), next);
  const left = section("01 / Source pages", pageNav, layers, canvas);
  const info = element("div");
  const explanation = element("p", "PopManga supplies chapter images and human labels. MAGI-3 adds estimated panel regions. OCR reads text boxes, and CKG-3 tracks whether those reads are eligible as quotes.");
  const original = page.is_spread ? page.page_start + "–" + page.page_end : page.page_start;
  const coverage = element("div", undefined, {className: "pills"});
  state.d.coverage.filter(c => c.page_id === id).forEach(c => {
    const b = button(c.family + " · " + c.status, () => inspect(c.coverage_id), c.basis);
    b.className = "pill" + (c.status.startsWith("closed") ? "" : " open");
    coverage.append(b);
  });
  const regionList = element("div", undefined, {className: "list"});
  regions.filter(n => state.layers.has(n.type)).forEach(n => {
    const t = state.transcripts.get(n.id);
    const txt = t?.consensus ? " — " + t.consensus.slice(0, 95) : "";
    regionList.append(button(label(n.id) + " · " + n.origin + txt, () => inspect(n.id)));
  });
  if (!regionList.children.length) regionList.textContent = "No regions in the enabled layers.";
  info.append(section(state.d.meta.chapter_title || state.d.meta.series, explanation,
    element("p", label(id) + " · source page " + original + " · " + (page.annotated ? "human annotations available" : "no human annotations")),
    button("Explore this page in the graph", () => {
      state.graph = graphPreset("regions", id);
      state.graph.focus = id;
      state.selected = id;
      switchView("graph");
    })),
    section("Coverage", element("p", "Coverage records tell CRL when a search may claim an exact count or absence."), coverage),
    section("Regions on this page", regionList));
  return sideBySide(left, info);
}
function crlView() {
  const chapter = state.chapter;
  const visible = state.d.visibility.find(v => v.verified_forms?.length && !v.generic);
  const form = visible ? JSON.stringify(visible.verified_forms[0]) : null;
  const presets = [
    ["Count text regions in the chapter", "count(texts(ctx()))"],
    ["List characters drawn on the selected page", "chars_on(page(" + (state.page + 1) + "))"]
  ];
  if (form) presets.unshift(
    ["Can we prove " + visible.verified_forms[0] + " appears at least once?", "at_least(pages_with(char(" + form + ")),1)"],
    ["Find pages where " + visible.verified_forms[0] + " appears", "pages_with(char(" + form + "))"],
    ["Count pages where " + visible.verified_forms[0] + " speaks", "count(pages_speaking(char(" + form + ")))"]);
  const code = element("textarea", undefined, {value: state.program || presets[0][1], spellcheck: false});
  code.setAttribute("aria-label", "CRL program");
  const choice = select(presets.map(([title], i) => [i, title]), 0, i => { code.value = presets[i][1]; }, "Example CRL programs");
  const strict = element("input", undefined, {type: "checkbox"});
  const checkLabel = element("label");
  checkLabel.append(strict, " Require verified coverage");
  const result = section("Execution & proof", element("p", "Run a query to see its intermediate values and supporting facts."));
  const run = button("Run program", async () => {
    const program = code.value;
    state.program = program;
    run.disabled = true;
    result.replaceChildren(element("h2", "Execution & proof"), element("p", "Executing CRL and replaying the proof…"));
    try {
      const data = await api("/api/crl", null, {method: "POST", headers: {"Content-Type":"application/json"},
        body: JSON.stringify({chapter, program, strict: strict.checked})});
      if (!result.isConnected) return;
      result.replaceChildren(element("h2", "Execution & proof"), proofView(data));
    } catch (err) {
      if (result.isConnected) result.replaceChildren(element("h2", "Execution & proof"), element("p", err.message, {className:"error"}));
    } finally { run.disabled = false; }
  });
  run.className = "primary";
  return sideBySide(section("03 / Comic Reasoning Language",
    element("p", "CRL evaluates typed operations against the chapter graph. For example, char resolves a readable name, pages_with follows appearance evidence, and count requires complete coverage."),
    choice, code, group(run, checkLabel),
    element("p", "Page indices start at 1 in the supplied chapter order. Strict coverage excludes assumed completeness.", {className:"muted"})), result);
}
function display(value) {
  if (Array.isArray(value)) {
    const lines = value.slice(0, 30).map(display);
    if (value.length > 30) lines.push("… +" + (value.length - 30) + " more");
    return lines.join(", ") || "Empty set";
  }
  if (typeof value === "string") return label(value);
  return value == null ? "—" : JSON.stringify(value);
}
function proofView({execution, check}) {
  const r = execution.result;
  const wrap = element("div");
  wrap.append(element("div", r.status === "OK" ? display(r.value) : r.status, {className: "answer"}),
    element("p", r.type + " · " + (r.exact ? "exact" : "incomplete or uncertain") +
      " · " + (check?.proof_valid ? "independent proof verified" : "proof verification unavailable")));
  if (r.reason) wrap.append(element("p", r.reason, {className:"insight"}));
  if (check?.proof_valid) wrap.append(element("p", check.accepted_for_generation ?
    "This result meets the CRL proof gate for question generation." :
    "This result does not meet the CRL proof gate for question generation.", {className: "muted"}));
  const matched = Array.isArray(r.value) ? r.value.filter(v => state.pageIndex.has(v)) : [];
  const supportPages = execution.proof?.key_support_pages || [];
  if (!matched.length && supportPages.length) wrap.append(
    element("h3", "Supporting pages"),
    group(...supportPages.slice(0, 12).map(id => pageLink(id))),
    ...(supportPages.length > 12 ? [element("p", supportPages.length + " support pages · first 12 shown", {className:"muted"})] : []));
  if (matched.length) wrap.append(group(...matched.map(id => pageLink(id))));
  const steps = execution.proof?.steps || [];
  steps.forEach(step => {
    const row = element("details", undefined, {className:"step"});
    const refs = [
      ...(step.facts || []).map(id => [id, state.facts.get(id)?.[1] || "Fact"]),
      ...(step.visibility_evidence || []).map(id => [id, "Name evidence"]),
      ...(step.certificates || []).map(id => [id, "Coverage"])
    ];
    row.append(element("summary", "#" + (step.nid + 1) + " " + step.op + " · " + step.status + " · " + step.type),
      element("p", display(step.value)));
    if (step.reason) row.append(element("p", step.reason));
    if (step.children?.length) row.append(element("p", "Uses steps " + step.children.map(i => i + 1).join(", ")));
    if (refs.length) row.append(group(...refs.slice(0, 15).map(([id, name]) => button(name, () => inspect(id), id))),
      element("p", refs.length + " support references" + (refs.length > 15 ? " · first 15 shown" : ""), {className:"muted"}));
    row.append(jsonDetails("Step JSON", step));
    wrap.append(row);
  });
  wrap.append(jsonDetails("Full result and checker report", {execution, check}));
  return wrap;
}
async function start() {
  $("tabs").addEventListener("click", e => { if (e.target.dataset.tab) switchView(e.target.dataset.tab); });
  try {
    await loadChapter("dragon-ball__c002");
  } catch (err) { status(err.message, true); }
}
start();
