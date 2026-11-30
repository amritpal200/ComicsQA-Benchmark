"use strict";

const GRAPH_PRESETS = {
  overview: {types: ["Character", "Page"], relations: ["present", "co_present", "next_page"], unnamed: false},
  dialogue: {types: ["Character", "Page", "Appearance", "Text"], relations: ["spoken_by", "is_char", "speaks_on", "on_page"], unnamed: true},
  regions: {types: ["Page", "Appearance", "Text", "Panel", "Tail"], relations: ["on_page", "has_tail"], unnamed: true},
  pages: {types: ["Chapter", "Page"], relations: ["page_in", "next_page"], unnamed: false}
};
const GRAPH_TYPES = ["Chapter", "Character", "Appearance", "Text", "Tail", "Panel", "Page"];
const EDGE_COLORS = {
  present: "#43835c", co_present: "#a76724", next_page: "#596b96", speaks_on: "#8260ac",
  spoken_by: "#8363a5", on_page: "#647786", is_char: "#3d805d", has_tail: "#986035", page_in: "#647786"
};
const RELATION_LABELS = {
  present: "Appears on", co_present: "Shares page", next_page: "Next page", speaks_on: "Speaks on",
  spoken_by: "Speaker", is_char: "Identity", on_page: "On page", has_tail: "Has tail", page_in: "In chapter"
};
function graphPreset(key, page = "") {
  const preset = GRAPH_PRESETS[key];
  return {preset: key, types: new Set(preset.types), relations: new Set(preset.relations),
    unnamed: preset.unnamed, page, focus: "", hops: 2, limit: 180};
}

function edgeEndpoints(fact) {
  // co_present stores two identities and their shared page. Its edge joins the
  // identities, with the full three-argument fact available in the inspector.
  return fact[1] === "co_present" ? fact[2].slice(0, 2) : fact[2];
}

function isGraphEdge(nodes, fact) {
  const endpoints = edgeEndpoints(fact);
  return endpoints.length === 2 && endpoints.every(id => nodes.has(id));
}

function selectGraph(nodes, facts, filters) {
  const visibleNode = node => filters.types.has(node.type) &&
    (filters.unnamed || !(node.type === "Character" && node.generic));
  const candidates = facts.filter(f => {
    const relation = f[1];
    return filters.relations.has(relation) && isGraphEdge(nodes, f) &&
      edgeEndpoints(f).every(id => visibleNode(nodes.get(id))) &&
      (!filters.page || f[4].includes(filters.page));
  });
  let matching = candidates;
  const focus = filters.focus && nodes.get(filters.focus);
  if (focus && visibleNode(focus)) {
    const adjacent = new Map();
    candidates.forEach(f => edgeEndpoints(f).forEach(id => {
      if (!adjacent.has(id)) adjacent.set(id, []);
      adjacent.get(id).push(f);
    }));
    const visited = new Set([focus.id]);
    let frontier = [focus.id];
    const near = new Map();
    for (let depth = 0; depth < filters.hops && frontier.length; depth++) {
      const next = [];
      for (const id of frontier) {
        for (const f of adjacent.get(id) || []) {
          near.set(f[0], f);
          for (const peer of edgeEndpoints(f)) {
            if (!visited.has(peer)) { visited.add(peer); next.push(peer); }
          }
        }
      }
      frontier = next;
    }
    matching = [...near.values()];
  }
  const edges = matching.slice(0, filters.limit);
  const ids = new Set(edges.flatMap(edgeEndpoints));
  if (focus && visibleNode(focus)) ids.add(focus.id);
  return {edges, ids, matching: matching.length};
}

function graphView() {
  const settings = state.graph;
  const allFacts = state.d.facts;
  const relationNames = Object.keys(state.d.relations).filter(rel => allFacts.some(f =>
    f[1] === rel && isGraphEdge(state.nodes, f))).sort();
  const focusNodes = state.d.nodes.filter(n => settings.types.has(n.type) &&
    (settings.unnamed || !(n.type === "Character" && n.generic)) &&
    (!settings.page || !n.page_id || n.page_id === settings.page));
  if (settings.focus && !focusNodes.some(n => n.id === settings.focus)) settings.focus = "";
  const {edges, ids, matching} = selectGraph(state.nodes, allFacts, settings);
  const panel = element("aside", undefined, {className: "graph-sidebar"});
  const presets = group(...Object.entries({
    overview: "Chapter overview", dialogue: "Dialogue & speakers", regions: "Page regions", pages: "Page sequence"
  }).map(([key, name]) => {
    const b = button(name, () => {
      state.graph = graphPreset(key, ["dialogue", "regions"].includes(key) ? state.d.meta.page_ids[state.page] : "");
      state.selected = "";
      render();
    });
    b.setAttribute("aria-pressed", String(settings.preset === key));
    return b;
  }));

  function update(callback, custom = false) {
    callback();
    if (custom) settings.preset = "";
    render();
  }

  function toggles(title, options, selected) {
    const detail = element("details", undefined, {className: "graph-filters", open: state.openFilters.has(title)});
    detail.ontoggle = () => detail.open ? state.openFilters.add(title) : state.openFilters.delete(title);
    const fields = element("div", undefined, {className: "filter-grid"});
    options.forEach(([value, text]) => {
      const input = element("input", undefined, {type: "checkbox", checked: selected.has(value)});
      input.onchange = () => update(() => input.checked ? selected.add(value) : selected.delete(value), true);
      const item = element("label");
      item.append(input, document.createTextNode(text));
      fields.append(item);
    });
    detail.append(element("summary", title + " · " + selected.size + " selected"), fields);
    return detail;
  }

  const unnamed = element("input", undefined, {type: "checkbox", checked: settings.unnamed});
  unnamed.onchange = () => update(() => { settings.unnamed = unnamed.checked; }, true);
  const unnamedLabel = element("label", undefined, {className: "check-label"});
  unnamedLabel.append(unnamed, " Include unnamed identities");
  const pageSelector = select([["", "All " + state.d.meta.page_ids.length + " pages"], ...state.d.meta.page_ids.map(id => [id, label(id)])],
    settings.page, value => update(() => {
      settings.page = value;
      if (value) state.page = state.pageIndex.get(value);
    }), "Filter by supporting page");
  const focusSelector = select([["", "No focus"], ...focusNodes.slice().sort((a,b) => GRAPH_TYPES.indexOf(a.type) - GRAPH_TYPES.indexOf(b.type) ||
    (a.type === "Page" ? state.pageIndex.get(a.id) - state.pageIndex.get(b.id) : label(a.id).localeCompare(label(b.id))))
    .map(n => [n.id, label(n.id)])], settings.focus,
    value => update(() => { settings.focus = value; state.selected = value; }), "Focus node");
  const hopSelector = select([[1, "1 hop"], [2, "2 hops"], [3, "3 hops"]], settings.hops,
    value => update(() => { settings.hops = Number(value); }), "Neighborhood depth");
  hopSelector.disabled = !settings.focus;
  panel.append(section("Filters", element("label", "Supporting page", {className:"filter-label"}), pageSelector,
    element("label", "Focus node", {className:"filter-label"}), focusSelector, hopSelector, unnamedLabel,
    toggles("Node types", GRAPH_TYPES.filter(t => state.d.nodes.some(n => n.type === t)).map(t => [t, t]), settings.types),
    toggles("Relation types", relationNames.map(r => [r, RELATION_LABELS[r] || r]), settings.relations)));

  const selected = ids.has(state.selected) ? state.nodes.get(state.selected) : null;
  const details = section("Inspect");
  if (selected) {
    details.append(element("h3", label(selected.id)), element("p", selected.type + " · " + selected.origin, {className:"muted"}));
    const visible = state.d.visibility.find(v => v.identity_id === selected.id);
    if (visible) details.append(element("p", "Verified readable forms: " + (visible.verified_forms.join(", ") || "none recorded")));
    details.append(group(button("Open record", () => inspect(selected.id)),
      button(settings.focus === selected.id ? "Clear focus" : "Focus here", () =>
        update(() => { settings.focus = settings.focus === selected.id ? "" : selected.id; }))));
    const page = selected.type === "Page" ? selected.id : selected.page_id;
    if (page) details.append(pageLink(page, "Open comic page"));
    const incident = edges.filter(f => edgeEndpoints(f).includes(selected.id));
    const records = element("div", undefined, {className:"list small"});
    incident.forEach(f => records.append(button((RELATION_LABELS[f[1]] || f[1]) + " · " +
      label(edgeEndpoints(f).find(arg => arg !== selected.id)), () => inspect(f[0]))));
    if (records.children.length) details.append(records);
  } else {
    details.append(element("p", "Select a node for its record or an edge for the original fact and its supporting evidence."));
  }
  panel.append(details);

  const canvas = graphCanvas(ids, edges, settings.focus, state.selected, id => {
    const viewBox = canvas.querySelector("svg").getAttribute("viewBox");
    state.selected = id;
    render();
    const refreshed = document.querySelector(".graph-viewport");
    if (refreshed) refreshed.querySelector("svg").setAttribute("viewBox", viewBox);
    const target = [...document.querySelectorAll(".network-node")].find(node => node.dataset.nodeId === id);
    target?.focus({preventScroll: true});
  });
  const legend = element("div", undefined, {className:"graph-key"});
  for (const relation of [...new Set(edges.map(f => f[1]))]) {
    const chip = element("span", RELATION_LABELS[relation] || relation);
    chip.style.setProperty("--edge-color", EDGE_COLORS[relation] || "#555");
    legend.append(chip);
  }
  const cap = matching > edges.length ? button("Show 180 more edges", () => update(() => { settings.limit += 180; })) : null;
  const card = section("Chapter network",
    element("p", "Select a node to highlight its links. Select an edge to see the saved fact.", {className:"muted"}),
    presets, canvas, legend,
    group(element("span", ids.size + " nodes · " + edges.length + " of " + matching + " matching edges", {className:"muted"}), ...(cap ? [cap] : [])));
  const layout = element("div", undefined, {className:"network-layout"});
  layout.append(card, panel);
  return layout;
}

function graphCanvas(ids, edges, focus, selected, pick) {
  const wrap = element("div", undefined, {className:"graph-viewport"});
  const byType = new Map();
  for (const id of ids) {
    const type = state.nodes.get(id).type;
    if (!byType.has(type)) byType.set(type, []);
    byType.get(type).push(id);
  }
  const types = GRAPH_TYPES.filter(type => byType.has(type));
  const width = Math.max(690, types.length * 235);
  const height = Math.max(420, ...types.map(type => byType.get(type).length * 36 + 70));
  const diagram = svg("svg", {class:"network", "aria-label":"Interactive chapter graph"});
  const initial = {x:0, y:0, w:width, h:height};
  let viewport = {...initial};
  const frame = () => {
    const values = diagram.getAttribute("viewBox")?.split(" ").map(Number);
    if (values?.length === 4) viewport = {x:values[0], y:values[1], w:values[2], h:values[3]};
    return viewport;
  };
  const draw = () => diagram.setAttribute("viewBox", [viewport.x, viewport.y, viewport.w, viewport.h].join(" "));
  const points = new Map();
  const headings = svg("g", {"aria-hidden":"true"});
  const nodes = svg("g", {});
  const links = svg("g", {class:"network-links"});
  const defs = svg("defs", {});
  Object.entries(EDGE_COLORS).forEach(([rel, color]) => {
    const marker = svg("marker", {id:"arrow-" + rel, viewBox:"0 0 8 8", refX:7, refY:4,
      markerWidth:6, markerHeight:6, orient:"auto"});
    marker.append(svg("path", {d:"M 0 0 L 8 4 L 0 8 z", fill:color}));
    defs.append(marker);
  });
  diagram.append(defs, headings, links, nodes);
  types.forEach((type, index) => {
    const stack = byType.get(type).sort((a,b) => {
      if (type === "Page") return state.pageIndex.get(a) - state.pageIndex.get(b);
      return label(a).localeCompare(label(b), undefined, {numeric:true});
    });
    const x = types.length === 1 ? width / 2 : 130 + index * (width - 260) / (types.length - 1);
    headings.append(svg("text", {x, y:28, class:"network-heading", "text-anchor":"middle"}, type));
    const stride = Math.min(62, (height - 82) / Math.max(1, stack.length - 1));
    const startY = (height - (stack.length - 1) * stride) / 2 + 16;
    stack.forEach((id, i) => {
      const y = startY + i * stride;
      points.set(id, {x,y});
      const name = label(id);
      const g = svg("g", {transform:"translate(" + x + " " + y + ")", "data-node-id":id,
        class:"network-node type-" + type + (id === focus || id === selected ? " selected" : ""), "aria-label":name});
      g.append(svg("rect", {x:-83, y:-13, width:166, height:26, rx:6}),
        svg("text", {x:0,y:4,"text-anchor":"middle"}, name.length > 23 ? name.slice(0,22) + "…" : name),
        svg("title", {}, name));
      keyboardClick(g, () => pick(id));
      nodes.append(g);
    });
  });
  const pairs = new Map();
  edges.forEach(f => {
    const key = edgeEndpoints(f).slice().sort().join("|");
    if (!pairs.has(key)) pairs.set(key, []);
    pairs.get(key).push(f);
  });
  for (const same of pairs.values()) {
    same.forEach((f, i) => {
      const rel = f[1];
      const [a,b] = edgeEndpoints(f);
      const source = points.get(a);
      const target = points.get(b);
      const sign = Math.sign(target.x - source.x);
      let d;
      if (sign === 0) {
        const bend = source.x + 104 + i * 11 + Math.min(30, Math.abs(source.y - target.y) / 6);
        d = "M " + (source.x+83) + " " + source.y + " C " + bend + " " + source.y +
          ", " + bend + " " + target.y + ", " + (target.x+84) + " " + target.y;
      } else {
        const x1 = source.x + sign*83, x2 = target.x - sign*84;
        const shift = (i - (same.length-1)/2) * 19;
        const mid = (x1+x2)/2;
        d = "M " + x1 + " " + (source.y + shift/3) + " C " + mid + " " + (source.y+shift) +
          ", " + mid + " " + (target.y+shift) + ", " + x2 + " " + (target.y+shift/3);
      }
      const color = EDGE_COLORS[rel] || "#596a66";
      const title = label(a) + " · " + (RELATION_LABELS[rel] || rel) + " · " + label(b) + (rel === "co_present" ? " · " + label(f[2][2]) : "");
      const g = svg("g", {class:"network-edge" + (selected && !edgeEndpoints(f).includes(selected) ? " subdued" : ""), "aria-label":title});
      const visible = svg("path", {d, stroke:color, class:"edge-line"});
      if (rel !== "co_present" && EDGE_COLORS[rel]) visible.setAttribute("marker-end", "url(#arrow-" + rel + ")");
      g.append(visible, svg("path", {d,class:"edge-hit"}), svg("title", {}, title));
      keyboardClick(g, () => inspect(f[0]));
      links.append(g);
    });
  }

  const zoom = (factor, position) => {
    frame();
    if (viewport.w * factor < width / 5 || viewport.w * factor > width * 3) return;
    const {x,y} = position || {x:viewport.x + viewport.w/2, y:viewport.y + viewport.h/2};
    viewport = {x:x + (viewport.x-x)*factor, y:y + (viewport.y-y)*factor, w:viewport.w*factor, h:viewport.h*factor};
    draw();
  };
  const clientPoint = event => {
    const pt = diagram.createSVGPoint();
    pt.x = event.clientX; pt.y = event.clientY;
    return pt.matrixTransform(diagram.getScreenCTM().inverse());
  };
  diagram.addEventListener("wheel", event => {
    if (!event.ctrlKey && !event.metaKey) return;
    event.preventDefault();
    zoom(event.deltaY > 0 ? 1.17 : .85, clientPoint(event));
  }, {passive:false});
  let drag;
  diagram.addEventListener("pointerdown", event => {
    if (event.button !== 0 || event.target.closest("[role=button]")) return;
    frame();
    drag = {id:event.pointerId, inverse:diagram.getScreenCTM().inverse(), origin:clientPoint(event), base:{...viewport}};
    diagram.setPointerCapture(event.pointerId);
    diagram.classList.add("dragging");
  });
  diagram.addEventListener("pointermove", event => {
    if (!drag || event.pointerId !== drag.id) return;
    const pt = diagram.createSVGPoint();
    pt.x = event.clientX; pt.y = event.clientY;
    const moved = pt.matrixTransform(drag.inverse);
    viewport.x = drag.base.x + drag.origin.x - moved.x;
    viewport.y = drag.base.y + drag.origin.y - moved.y;
    draw();
  });
  ["pointerup", "pointercancel", "lostpointercapture"].forEach(name => diagram.addEventListener(name, () => {
    drag = null;
    diagram.classList.remove("dragging");
  }));
  draw();
  const controls = group(button("Zoom in", () => zoom(.8)), button("Zoom out", () => zoom(1.25)),
    button("Fit graph", () => { viewport = {...initial}; draw(); }));
  if (!ids.size) wrap.append(element("p", "No graph connections match these filters.", {className:"network-empty"}));
  wrap.append(diagram, controls);
  return wrap;
}

if (typeof module !== "undefined") module.exports = {graphPreset, selectGraph};
