const $ = (sel, root = document) => root.querySelector(sel);
const SVGNS = "http://www.w3.org/2000/svg";
const C = { lsh: "#257de0", kg: "#f47230", muted: "#c9ced6", track: "#eceef1", grid: "#e7e7e7", axis: "#c2c2c2" };

function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  setAttrs(el, attrs);
  for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : String(kid));
  return el;
}

function fill(el, ...kids) {
  el.replaceChildren(...kids.flat(Infinity).filter((k) => k != null && k !== false));
  return el;
}

function s(tag, attrs = {}, ...kids) {
  const el = document.createElementNS(SVGNS, tag);
  setAttrs(el, attrs);
  for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : String(kid));
  return el;
}

function setAttrs(el, attrs) {
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.setAttribute("class", v);
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
}

async function api(path, options) {
  const r = await fetch(path, options);
  const body = await r.json();
  if (!r.ok) throw new Error(body.error || r.statusText);
  return body;
}

const fmtInt = (n) => Math.round(n).toLocaleString("en-US");
const pct = (v, d = 1) => `${(100 * v).toFixed(d)}%`;
const compact = (n) => n >= 1e6 ? `${(n / 1e6).toFixed(1)}M` : n >= 1e4 ? `${Math.round(n / 1e3)}K` : fmtInt(n);
const debounce = (fn, ms) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };

const state = {
  ready: false, overview: null, results: null, beta: 3,
  target: "paper", filter: "wins", list: [], index: 0, shopperReq: 0,
  picks: [], buildReq: 0,
  res: { dataset: "rees46", target: "paper", metric: "AP@5", table: false },
};

const EVENT_ICON = { viewed: "👁", carted: "🛒", bought: "✅" };
const TARGET_NAMES = { paper: "Regular shoppers", intent: "Buyers", light: "Light shoppers" };
const METHOD_NAMES = { "Popularity": "Popularity", "Paper LSH": "LSH (paper)", "KG only": "KG only", "LSH + KG": "LSH + KG" };
const METHOD_TEXT = {
  "Popularity": "The most used products overall. Same list for every shopper.",
  "Paper LSH": "Products of 10 look-alike shoppers. The paper's method.",
  "KG only": "Products that fit the shopper's knowledge-graph profile.",
  "LSH + KG": "Look-alikes' products plus β × KG score. Our method.",
};
const ICONS = [
  ["smartphone", "📱"], ["telephone", "☎️"], ["headphone", "🎧"], ["microphone", "🎤"], ["clocks", "⌚"], ["tv", "📺"],
  ["projector", "📽️"], ["notebook", "💻"], ["tablet", "📲"], ["desktop", "🖥️"], ["monitor", "🖥️"], ["printer", "🖨️"],
  ["cartrige", "🖨️"], ["mouse", "🖱️"], ["keyboard", "⌨️"], ["camera", "📷"], ["subwoofer", "🔊"], ["acoustic", "🔊"],
  ["piano", "🎹"], ["ebooks", "📖"], ["refrigerators", "🧊"], ["dishwasher", "🍽️"], ["washer", "🧺"], ["vacuum", "🧹"],
  ["kettle", "🫖"], ["coffee", "☕"], ["microwave", "🍽️"], ["oven", "🍽️"], ["hob", "🍳"], ["hood", "🍳"], ["grill", "🍖"],
  ["blender", "🥤"], ["juicer", "🥤"], ["mixer", "🥣"], ["toster", "🍞"], ["steam", "🍲"], ["meat", "🥩"], ["iron", "👔"],
  ["sewing", "🧵"], ["hair", "💇"], ["scales", "⚖️"], ["massager", "💆"], ["heater", "🔥"], ["air_", "🌬️"], ["fan", "🌬️"],
  ["keds", "👟"], ["sandals", "🩴"], ["shoes", "👟"], ["jeans", "👖"], ["trousers", "👖"], ["dress", "👗"], ["skirt", "👗"],
  ["tshirt", "👕"], ["shirt", "👔"], ["jacket", "🧥"], ["jumper", "🧥"], ["costume", "🥋"], ["underwear", "🩲"],
  ["sock", "🧦"], ["scarf", "🧣"], ["shorts", "🩳"], ["belt", "👖"], ["bag", "👜"], ["wallet", "👛"], ["umbrella", "☂️"],
  ["bed", "🛏️"], ["blanket", "🛏️"], ["pillow", "🛏️"], ["sofa", "🛋️"], ["cabinet", "🗄️"], ["chair", "🪑"], ["table", "🪑"],
  ["bench", "🪑"], ["bath", "🛁"], ["toilet", "🚽"], ["light", "💡"], ["drill", "🔩"], ["saw", "🪚"], ["generator", "⚡"],
  ["welding", "🔥"], ["soldering", "🔥"], ["pump", "🔧"], ["faucet", "🚰"], ["painting", "🖌️"], ["carriage", "👶"],
  ["diapers", "👶"], ["toys", "🧸"], ["dolls", "🪆"], ["skates", "⛸️"], ["swing", "🎠"], ["bicycle", "🚲"], ["snowboard", "🏂"],
  ["ski", "⛷️"], ["tennis", "🎾"], ["trainer", "🏋️"], ["tonometer", "🩺"], ["lawn", "🌱"], ["cultivator", "🌱"],
  ["hammok", "🌴"], ["player", "📻"], ["videoregister", "📹"], ["alarm", "🚨"], ["radar", "📡"], ["compressor", "🔧"],
  ["case", "📱"], ["charger", "🔌"], ["cable", "🔌"], ["screen protector", "📱"], ["phone", "📱"], ["controller", "🎮"],
  ["game", "🎮"], ["console", "🎮"], ["makeup", "💄"], ["nail", "💅"], ["skin", "🧴"], ["fragrance", "🌸"], ["shave", "🪒"],
  ["fishing", "🎣"], ["hunting", "🏹"], ["cycling", "🚲"], ["fitness", "🏋️"], ["camping", "🏕️"], ["outdoor", "🏕️"],
  ["beauty", "💄"], ["sports", "🏅"], ["auto", "🚗"], ["computers", "💻"], ["electronics", "🔌"], ["appliances", "🔌"],
  ["furniture", "🛋️"], ["apparel", "👕"], ["kids", "🧸"], ["construction", "🔨"], ["country_yard", "🌳"], ["sport", "🏅"],
];

function catParts(c) { return String(c || "?").split(String(c).includes(" > ") ? " > " : "."); }
function shortCat(c) { const p = catParts(c); return p[p.length - 1].replace(/_/g, " "); }
function catPath(c) { return catParts(c).map((x) => x.replace(/_/g, " ")).join(" › "); }
function cap(text) { return text.replace(/(^|\s)\S/g, (m) => m.toUpperCase()); }
function titleOf(p) { return p.title || `${p.brand ? cap(p.brand) : "Unbranded"} ${shortCat(p.category)}`; }
function priceOf(p) { return p.price == null ? "no price" : `$${fmtInt(p.price)}`; }
function iconFor(category) {
  const parts = catParts(category).map((x) => x.toLowerCase()).reverse();
  for (const part of parts) for (const [key, icon] of ICONS) if (part.includes(key)) return icon;
  return "📦";
}

const tip = $("#tooltip");
function showTip(x, y, nodes) {
  fill(tip, ...nodes);
  tip.classList.add("show");
  placeTip(x, y);
}
function placeTip(x, y) {
  const r = tip.getBoundingClientRect();
  tip.style.left = `${Math.max(8, Math.min(x + 14, innerWidth - r.width - 8))}px`;
  tip.style.top = `${Math.max(8, Math.min(y + 14, innerHeight - r.height - 8))}px`;
}
function withTip(el, content) {
  el.addEventListener("pointerenter", (e) => showTip(e.clientX, e.clientY, content()));
  el.addEventListener("pointermove", (e) => placeTip(e.clientX, e.clientY));
  el.addEventListener("pointerleave", () => tip.classList.remove("show"));
  el.addEventListener("focus", () => { const r = el.getBoundingClientRect(); showTip(r.right, r.top, content()); });
  el.addEventListener("blur", () => tip.classList.remove("show"));
  if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "0");
  return el;
}
const tipLines = (value, label, ...more) => [h("b", {}, value), h("div", { class: "tt-sub" }, label), ...more.filter(Boolean).map((m) => h("div", {}, m))];

const PAGES = ["how", "demo", "build", "results"];
function route() {
  const page = PAGES.includes(location.hash.slice(1)) ? location.hash.slice(1) : "how";
  for (const p of PAGES) $(`#page-${p}`).classList.toggle("active", p === page);
  for (const a of document.querySelectorAll("nav a")) a.classList.toggle("active", a.getAttribute("href") === `#${page}`);
  if (page === "results") renderResults();
  tip.classList.remove("show");
  scrollTo({ top: 0 });
}

function setStatus(kind, text) {
  const el = $("#status");
  el.className = `status ${kind}`;
  $(".text", el).textContent = text;
}

async function poll() {
  try {
    const st = await api("/api/status");
    renderLoading(st);
    if (st.error) { setStatus("error", "Loading failed"); return; }
    if (st.ready) { await onReady(); return; }
    setStatus("loading", `Loading the model · step ${Math.max(1, st.steps.length)}`);
  } catch (e) {
    setStatus("error", "Server not reachable");
  }
  setTimeout(poll, 800);
}

function renderLoading(st) {
  for (const panel of document.querySelectorAll("[data-loading]")) {
    panel.classList.toggle("show", !st.ready);
    if (st.ready) continue;
    fill(panel, h("div", { class: "card loading-card" },
      h("h3", {}, "Preparing the live model"),
      h("p", { class: "muted" }, "The app loads the data and builds the LSH index once. On all October shoppers this takes about a minute. After that, each recommendation takes milliseconds."),
      h("ul", {}, st.steps.map((step) => h("li", {},
        h("span", { class: "icon" }, step.seconds == null && !st.error ? h("span", { class: "spinner" }) : "✓"),
        step.text, h("span", { class: "s" }, step.seconds == null ? "" : `${step.seconds} s`)))),
      st.error ? h("p", { class: "c-kg" }, st.error) : null));
  }
  $("#demo-toolbar").style.display = st.ready ? "" : "none";
  $("#build-grid").style.display = st.ready ? "" : "none";
}

async function onReady() {
  state.ready = true;
  const o = state.overview = await api("/api/overview");
  state.beta = o.settings.beta;
  setStatus("ready", `Live · ${o.dataset.toUpperCase()} · ${fmtInt(o.indexed)} shoppers indexed`);
  fillHow(o);
  initDemo();
  initBuild();
}

function tile(label, value, note, extra) {
  return h("div", { class: "tile" }, h("div", { class: "label" }, label), h("div", { class: "value" }, value),
    note ? h("div", { class: "note" }, note) : null, extra || null);
}

function fillHow(o) {
  fill($("#data-tiles"),
    tile("Shopper actions", compact(o.rows), Object.entries(o.events).map(([k, v]) => `${compact(v)} ${k}`).join(" · ")),
    tile("Shoppers", compact(o.shoppers)),
    tile("Products", fmtInt(o.products)),
    tile("Categories · brands", `${o.categories} · ${fmtInt(o.brands)}`),
    tile("Shoppers in the LSH index", fmtInt(o.indexed), `${o.settings.min_items}-${o.settings.max_items} products each`));
  for (const el of document.querySelectorAll("[data-set]")) el.textContent = o.settings[el.dataset.set];
  for (const t of Object.keys(o.targets)) { const el = $(`#t-${t}`); if (el) el.textContent = o.targets[t]; }
  if (o.top_links.length) {
    fill($("#top-links"), h("h4", {}, "Categories most often bought together"),
      h("table", { class: "links-table" },
        h("tr", {}, h("th", {}, "Category"), h("th", {}, "with"), h("th", { class: "num-cell" }, "Lift"), h("th", { class: "num-cell" }, "Shoppers")),
        o.top_links.slice(0, 8).map((l) => h("tr", {}, h("td", {}, `${iconFor(l.a)} ${shortCat(l.a)}`), h("td", {}, `${iconFor(l.b)} ${shortCat(l.b)}`),
          h("td", { class: "num-cell" }, `×${l.lift.toFixed(1)}`), h("td", { class: "num-cell" }, fmtInt(l.both))))),
      h("p", { class: "muted" }, "Lift ×5 = shoppers who buy in one category buy in the other 5 times more often than chance."));
  }
}

function minhashExample() {
  const n = 40;
  const agree = Array.from({ length: n }, (_, i) => ((i * 37 + 11) % 100) < 50);
  const strip = (bits) => {
    const svg = s("svg", { width: "100%", height: 16, viewBox: `0 0 ${n * 10} 16`, preserveAspectRatio: "none" });
    bits.forEach((on, i) => svg.append(s("rect", { x: i * 10 + 1, y: 0, width: 8, height: 16, rx: 2, fill: on ? C.lsh : C.track })));
    return svg;
  };
  const count = agree.filter(Boolean).length;
  fill($("#minhash-example"),
    h("div", { class: "mh-row" }, h("b", {}, "Shopper A"), h("div", { class: "chips" }, ["V:phone-1", "B:phone-1", "V:case", "V:charger", "V:headphones"].map((t) => h("span", { class: "chip" }, t)))),
    h("div", { class: "mh-row" }, h("b", {}, "Shopper B"), h("div", { class: "chips" }, ["V:phone-1", "B:phone-1", "V:case", "V:tablet"].map((t) => h("span", { class: "chip" }, t)))),
    h("div", { class: "mh-row" }, h("span", {}, "Same number?"), strip(agree)),
    h("div", { class: "mh-note" }, `${count} of ${n} positions match → similarity ≈ ${pct(count / n, 0)}. The true overlap is 3 shared tokens out of 6 = 50%.`));
}

function actionChips(actions) {
  return h("div", { class: "chips" }, Object.entries(actions || {}).map(([name, n]) =>
    h("span", { class: `chip ${name}`, title: name }, `${EVENT_ICON[name] ? `${EVENT_ICON[name]} ${name}` : name}${n > 1 ? ` ×${n}` : ""}`)));
}

function productCard(p, extra, onclick) {
  return h("div", { class: "pcard", onclick: onclick === null ? null : onclick || (() => openProduct(p.item)) },
    h("div", { class: "picon" }, iconFor(p.category)),
    h("div", { class: "pbody" },
      h("div", { class: "ptitle", title: titleOf(p) }, titleOf(p)),
      h("div", { class: "psub", title: catPath(p.category) }, `${shortCat(p.category)} · ${priceOf(p)}${p.band ? ` · ${p.band}` : ""}`),
      p.actions ? actionChips(p.actions) : null, extra || null));
}

function stepCard(num, kind, title, lead, ...body) {
  return h("section", { class: "card step" },
    h("div", { class: "step-head" }, h("span", { class: `step-num ${kind}` }, num), h("h3", {}, title)),
    lead ? h("p", { class: "step-lead" }, lead) : null,
    h("div", { class: "step-body" }, body));
}

function renderStory(root, data, mode) {
  let n = 1;
  fill(root,
    mode === "demo" ? stepShopper(n++, data) : null,
    stepNeighbours(n++, data, mode),
    stepKG(n++, data),
    stepRecs(n++, data, mode));
  root.classList.remove("dim");
}

function stepShopper(n, data) {
  const hist = data.history;
  const grid = h("div", { class: "pgrid" }, hist.slice(0, 12).map((p) => productCard(p)));
  const more = hist.length > 12 ? h("button", {
    class: "btn small more-btn",
    onclick: (e) => { fill(grid, ...hist.map((p) => productCard(p))); e.currentTarget.remove(); },
  }, `Show all ${hist.length} products`) : null;
  const panel = h("div", { class: "hidden-panel sealed" });
  const reveal = h("button", { class: "btn small" }, "Reveal");
  reveal.addEventListener("click", () => {
    panel.classList.toggle("sealed");
    reveal.textContent = panel.classList.contains("sealed") ? "Reveal" : "Hide";
  });
  panel.append(h("div", { class: "hp-head" }, h("span", {}, `🔒 Hidden for the test (${data.hidden.length})`), reveal),
    h("div", { class: "pgrid" }, data.hidden.map((p) => productCard(p))),
    h("p", { class: "note" }, "The shopper really used these products. No method can see them. A method scores a hit when it recommends one."));
  return stepCard(n, "", `The shopper · ${hist.length} products`,
    [`Test shopper ${data.shopper_id}. ${data.target_text} The methods only see the products below, strongest engagement first.`],
    h("div", { class: "shopper-grid" }, h("div", {}, grid, more), panel));
}

function sigStrip(bits) {
  const w = 2, H = 16, n = bits.length;
  const matches = [...bits].filter((b) => b === "1").length;
  const svg = s("svg", { class: "sigstrip", width: n * w, height: H, viewBox: `0 0 ${n * w} ${H}`, role: "img", "aria-label": `${matches} of ${n} numbers match` },
    s("rect", { x: 0, y: 0, width: n * w, height: H, rx: 3, fill: C.track }));
  [...bits].forEach((b, i) => { if (b === "1") svg.append(s("rect", { x: i * w, y: 0, width: w, height: H, fill: C.lsh })); });
  return svg;
}

function stepNeighbours(n, data, mode) {
  const nbs = data.neighbours;
  const lead = [`The LSH Forest searched ${fmtInt(data.indexed)} shoppers and returned ${data.candidates} candidates in `,
    h("b", {}, `${data.search_ms} ms`), `. The ${nbs.length} whose signatures match best are kept. Their products make the `,
    h("b", { class: "c-lsh" }, "LSH score"), "."];
  if (!nbs.length) {
    return stepCard(n, "lsh", "Look-alike shoppers · MinHash + LSH", lead, h("div", { class: "empty" },
      "No indexed shopper has a similar enough history, so the LSH score is empty and LSH + KG relies on the knowledge graph. Add more products to find look-alikes."));
  }
  const demo = mode === "demo";
  const table = h("table", { class: "nb-table" },
    h("tr", {}, h("th", {}, "#"), h("th", {}, "Shopper"), h("th", {}, "Signature match"), h("th", {}, "Its 200 signature numbers (blue = same as this shopper)"),
      h("th", {}, "Products in common"), demo ? h("th", {}, "Used a hidden product?") : null),
    nbs.map((nb, i) => h("tr", {},
      h("td", { class: "muted" }, i + 1),
      h("td", {}, nb.shopper_id),
      h("td", {}, h("div", { class: "agree" }, h("div", { class: "track" }, h("div", { class: "fill", style: `width:${100 * nb.agreement}%` })), pct(nb.agreement, 0))),
      h("td", {}, sigStrip(nb.bits)),
      h("td", {}, `${nb.shared} of their ${nb.products}`),
      demo ? h("td", {}, nb.hidden_used.length ? withTip(h("span", { class: "hit-badge" }, `✓ ${nb.hidden_used.length} hidden`),
        () => [h("b", {}, "This look-alike used:"), ...nb.hidden_used.map((p) => h("div", {}, titleOf(p)))]) : h("span", { class: "muted" }, "—")) : null)));
  const found = demo ? new Set(nbs.flatMap((nb) => nb.hidden_used.map((p) => p.item))).size : 0;
  return stepCard(n, "lsh", "Look-alike shoppers · MinHash + LSH", lead, table,
    demo ? h("p", { class: "muted" }, `Together, these look-alikes used ${found} of the ${data.hidden.length} hidden products, so LSH can find them.`) : null);
}

function shareRows(items, max = 6) {
  if (!items.length) return h("div", { class: "empty" }, "None");
  return h("div", {}, items.slice(0, max).map((it) => h("div", { class: "share-row" },
    h("span", { class: "name", title: it.name }, it.label || it.name), h("span", { class: "v" }, pct(it.share, 0)),
    h("div", { class: "bar" }, h("i", { style: `width:${100 * it.share}%` })))));
}

function kgGraph(profile) {
  const left = profile.categories;
  const right = [...new Map(profile.links.map((l) => [l.to, l])).keys()];
  const W = 600, nodeW = 210, rowH = 38, top = 28;
  const rows = Math.max(left.length, right.length, 1);
  const H = top + rows * rowH;
  const yOf = (i, count) => top + (rows - count) * rowH / 2 + i * rowH;
  const svg = s("svg", { class: "kg-graph", width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Shopper categories and categories bought with them" },
    s("text", { x: 0, y: 14, class: "col-title" }, "Shopper's categories"),
    s("text", { x: W - nodeW, y: 14, class: "col-title" }, "Bought together with them"),
    right.length ? null : s("text", { x: W - nodeW, y: top + 18, class: "note" }, "No strong link found"));
  const maxLift = {};
  for (const l of profile.links) maxLift[l.to] = Math.max(maxLift[l.to] || 0, l.lift);
  for (const l of profile.links) {
    const a = left.findIndex((c) => c.name === l.from), b = right.indexOf(l.to);
    if (a < 0 || b < 0) continue;
    const y1 = yOf(a, left.length) + 14, y2 = yOf(b, right.length) + 14, x1 = nodeW, x2 = W - nodeW, mid = (x1 + x2) / 2;
    const d = `M${x1},${y1} C${mid},${y1} ${mid},${y2} ${x2},${y2}`;
    const edge = s("path", { d, class: "edge", "stroke-width": 1.5 + 5 * l.strength });
    const hit = withTip(s("path", { d, fill: "none", stroke: "transparent", "stroke-width": 14 }),
      () => tipLines(`×${l.lift.toFixed(1)}`, `${shortCat(l.from)} + ${shortCat(l.to)}`, "bought together more often than chance"));
    hit.addEventListener("pointerenter", () => edge.setAttribute("stroke-opacity", 1));
    hit.addEventListener("pointerleave", () => edge.removeAttribute("stroke-opacity"));
    svg.append(edge, hit);
  }
  const clip = (t, n = 22) => t.length > n ? `${t.slice(0, n - 1)}…` : t;
  left.forEach((c, i) => svg.append(s("g", { class: "node mine" },
    s("rect", { x: 0, y: yOf(i, left.length), width: nodeW, height: 28, rx: 14 }),
    s("text", { x: 12, y: yOf(i, left.length) + 18.5 }, `${iconFor(c.name)} ${clip(shortCat(c.name))} · ${pct(c.share, 0)}`))));
  right.forEach((name, i) => svg.append(s("g", { class: "node other" },
    s("rect", { x: W - nodeW, y: yOf(i, right.length), width: nodeW, height: 28, rx: 14 }),
    s("text", { x: W - nodeW + 12, y: yOf(i, right.length) + 18.5 }, `${iconFor(name)} ${clip(shortCat(name), 17)} · ×${maxLift[name].toFixed(1)}`))));
  return svg;
}

function stepKG(n, data) {
  const p = data.profile;
  return stepCard(n, "kg", "What the knowledge graph knows",
    ["The KG turns the history into a profile. Every product in the catalog then gets a ", h("b", { class: "c-kg" }, "KG score"),
      " for how well it fits: same category, a category bought together with it, a liked brand, a usual price band."],
    h("div", { class: "kg-grid" },
      h("div", {}, kgGraph(p)),
      h("div", {}, h("h4", {}, "Brands"), shareRows(p.brands.map((b) => ({ ...b, label: cap(b.name) })), 4),
        h("h4", { style: "margin-top:14px" }, "Price bands"), shareRows(p.bands, 4))));
}

function whyBar(why) {
  const total = why.lsh + why.kg || 1;
  const bar = h("div", { class: "why" },
    why.lsh > 0 ? h("i", { class: "l", style: `width:${100 * why.lsh / total}%` }) : null,
    why.kg > 0 ? h("i", { class: "k", style: `width:${100 * why.kg / total}%` }) : null);
  return withTip(bar, () => tipLines(`${pct(why.lsh / total, 0)} similar shoppers · ${pct(why.kg / total, 0)} KG`,
    `LSH ${why.lsh.toFixed(2)} + β×KG ${why.kg.toFixed(2)}`, `${why.neighbours} of 10 look-alikes used it`));
}

function stepRecs(n, data, mode) {
  const demo = mode === "demo";
  const methods = state.overview.methods;
  const possible = Math.min(data.k, data.hidden.length);
  const banner = demo ? h("div", { class: "score-banner" }, h("span", { class: "muted" }, `Hidden products found in the top ${data.k}:`),
    methods.map((m) => h("span", { class: `score-pill${m === "LSH + KG" ? " ours" : ""}` }, METHOD_NAMES[m], h("b", {}, `${data.methods[m].hits} / ${possible}`)))) : null;
  const legend = h("div", { class: "legend" },
    h("span", {}, h("i", { class: "key key-lsh" }), "Similar shoppers (LSH)"),
    h("span", {}, h("i", { class: "key key-kg" }), `Knowledge graph (β = ${data.beta} × KG)`),
    demo ? h("span", {}, h("span", { class: "hit-badge" }, "✓ hidden"), "a product the shopper really used") : null);
  const cols = h("div", { class: "rec-cols" }, methods.map((m) => {
    const ours = m === "LSH + KG";
    const recs = data.methods[m].recs;
    const rows = [];
    recs.forEach((p, i) => {
      if (i === data.k) rows.push(h("div", { class: "cut" }, demo ? `top ${data.k} · counted in the test` : `top ${data.k}`));
      rows.push(h("div", { class: `rec${p.hit ? " hit" : ""}`, onclick: () => openProduct(p.item, p.why) },
        h("span", { class: "rank" }, i + 1), h("div", { class: "picon" }, iconFor(p.category)),
        h("div", { class: "pbody" }, h("div", { class: "ptitle", title: titleOf(p) }, titleOf(p)),
          h("div", { class: "psub" }, `${priceOf(p)}${p.band ? ` · ${p.band}` : ""}`),
          p.hit ? h("span", { class: "hit-badge" }, "✓ hidden product") : null,
          p.why ? whyBar(p.why) : null)));
    });
    return h("div", { class: `rec-col${ours ? " ours" : ""}` },
      h("div", { class: "rec-col-head" }, h("b", {}, METHOD_NAMES[m]), ours ? h("span", { class: "badge-ours" }, "OURS") : null),
      h("div", { class: "rec-col-sub" }, METHOD_TEXT[m]),
      recs.length ? rows : h("div", { class: "empty" }, "Nothing to recommend"));
  }));
  const lead = demo
    ? `Each method ranks the products the shopper doesn't have yet. Ranking took ${data.score_ms} ms for LSH + KG. Click any product to see why it is there.`
    : `Each method ranks products this shopper doesn't have yet. Ranking took ${data.score_ms} ms for LSH + KG. Click any product to see why it is there.`;
  return stepCard(n, "", "Recommendations", lead, banner, legend, cols);
}

const drawer = $("#drawer");
function closeDrawer() { drawer.classList.remove("open"); drawer.setAttribute("aria-hidden", "true"); }
drawer.addEventListener("click", (e) => { if (e.target === drawer) closeDrawer(); });
$("#drawer-close").addEventListener("click", closeDrawer);

const REASONS = {
  category: "Same category as the shopper's products",
  complement: "Category bought together with the shopper's categories",
  brand: "A brand the shopper uses",
  "price band": "A price band the shopper uses",
};

async function openProduct(item, why) {
  const body = $("#drawer-body");
  fill(body, h("p", { class: "muted" }, "Loading…"));
  drawer.classList.add("open");
  drawer.setAttribute("aria-hidden", "false");
  let p;
  try { p = await api(`/api/product/${item}`); } catch (e) { fill(body, h("p", {}, e.message)); return; }
  const total = why ? why.lsh + why.kg || 1 : 1;
  fill(body,
    h("div", { class: "d-head" }, h("div", { class: "picon" }, iconFor(p.category)),
      h("div", {}, h("h2", {}, titleOf(p)), h("div", { class: "muted" }, catPath(p.category)))),
    h("div", { class: "facts" },
      h("div", {}, h("span", {}, "Product ID"), h("b", {}, p.id)),
      h("div", {}, h("span", {}, "Brand"), h("b", {}, p.brand ? cap(p.brand) : "—")),
      h("div", {}, h("span", {}, "Price"), h("b", {}, priceOf(p))),
      h("div", {}, h("span", {}, "Price band"), h("b", {}, p.band || "—")),
      h("div", {}, h("span", {}, "Shoppers who used it in October"), h("b", {}, fmtInt(p.shoppers))),
      h("div", {}, h("span", {}, "Category"), h("b", {}, shortCat(p.category)))),
    why ? h("div", { class: "d-section" }, h("h4", {}, "Why LSH + KG recommends it"),
      h("div", { class: "legend" },
        h("span", {}, h("i", { class: "key key-lsh" }), `Similar shoppers ${pct(why.lsh / total, 0)}`),
        h("span", {}, h("i", { class: "key key-kg" }), `Knowledge graph ${pct(why.kg / total, 0)}`)),
      h("div", { class: "why-bar" },
        why.lsh > 0 ? h("div", { class: "l", style: `flex:${why.lsh}` }, why.lsh / total >= 0.12 ? pct(why.lsh / total, 0) : "") : null,
        why.kg > 0 ? h("div", { class: "k", style: `flex:${why.kg}` }, why.kg / total >= 0.12 ? pct(why.kg / total, 0) : "") : null),
      h("p", {}, h("b", {}, `${why.neighbours} of 10`), " look-alike shoppers used it."),
      h("p", { class: "muted" }, "The KG part comes from:"),
      Object.entries(why.kg_parts).map(([k, v]) => h("div", { class: "reason" }, h("span", {}, REASONS[k]), h("span", { class: "v" }, pct(v, 0)),
        h("div", { class: "bar" }, h("i", { style: `width:${100 * v}%` }))))) : null,
    h("div", { class: "d-section" }, h("h4", {}, "Categories bought together with it"),
      p.complements.length ? h("div", { class: "chips" }, p.complements.map((c) => h("span", { class: "chip" }, `${iconFor(c.name)} ${shortCat(c.name)} ×${c.lift.toFixed(1)}`)))
        : h("p", { class: "muted" }, "No strong link for this category.")),
    h("div", { class: "d-section" }, h("h4", {}, "Shoppers who used it also used"),
      h("p", { class: "muted" }, p.sampled < p.users ? `Based on ${fmtInt(p.sampled)} of the ${fmtInt(p.users)} indexed shoppers who used it.`
        : `Based on the ${fmtInt(p.users)} indexed shoppers who used it.`),
      p.together.length ? h("div", { class: "pgrid", style: "grid-template-columns:1fr" },
        p.together.map((q) => productCard(q, h("div", { class: "psub" }, `${pct(q.share, 0)} of them`), () => openProduct(q.item))))
        : h("p", { class: "muted" }, "No other shopper used it.")));
}

function seg(root, options, current, onPick) {
  fill(root, ...Object.entries(options).map(([value, label]) => {
    const disabled = typeof label === "object" && label.disabled;
    return h("button", {
      class: value === current ? "on" : "", disabled,
      onclick: () => { if (value !== current) onPick(value); },
    }, typeof label === "object" ? label.text : label);
  }));
}

const FILTERS = {
  wins: { text: "LSH + KG wins", keep: (x) => x.hits["LSH + KG"] > x.hits["Paper LSH"] },
  all: { text: "All shoppers", keep: () => true },
  hard: { text: "Missed by all", keep: (x) => Object.values(x.hits).every((v) => v === 0) },
};

let shopperCache = {};
async function loadShopperList() {
  if (!shopperCache[state.target]) shopperCache[state.target] = await api(`/api/shoppers/${state.target}`);
  let list = shopperCache[state.target].filter(FILTERS[state.filter].keep);
  if (state.filter === "wins") {
    list = [...list].sort((a, b) => (b.hits["LSH + KG"] - b.hits["Paper LSH"]) - (a.hits["LSH + KG"] - a.hits["Paper LSH"])
      || b.hits["LSH + KG"] - a.hits["LSH + KG"]);
  }
  state.list = list;
  state.index = 0;
  const select = $("#shopper-select");
  fill(select, ...list.map((x, i) => h("option", { value: i },
    `Shopper ${x.shopper_id} · ${x.products} products · LSH + KG ${x.hits["LSH + KG"]}, LSH ${x.hits["Paper LSH"]} of ${Math.min(5, x.hidden)}`)));
  if (!list.length) { fill($("#demo-story"), h("div", { class: "card empty" }, "No shopper in this group.")); return; }
  showShopper();
}

async function showShopper() {
  const x = state.list[state.index];
  if (!x) return;
  $("#shopper-select").value = String(state.index);
  const req = ++state.shopperReq;
  const story = $("#demo-story");
  story.classList.add("dim");
  const data = await api(`/api/shopper/${state.target}/${x.u}?beta=${state.beta}`);
  if (req === state.shopperReq) renderStory(story, data, "demo");
}

function renderSegs() {
  seg($("#target-seg"), TARGET_NAMES, state.target, (v) => { state.target = v; renderSegs(); loadShopperList(); });
  seg($("#filter-seg"), Object.fromEntries(Object.entries(FILTERS).map(([k, f]) => [k, f.text])), state.filter,
    (v) => { state.filter = v; renderSegs(); loadShopperList(); });
}

function syncBeta(value) {
  state.beta = Number(value);
  for (const [input, out] of [["#beta", "#beta-out"], ["#beta-build", "#beta-build-out"]]) {
    $(input).value = state.beta;
    $(out).textContent = state.beta;
  }
}

function initDemo() {
  renderSegs();
  syncBeta(state.beta);
  $("#shopper-select").addEventListener("change", (e) => { state.index = Number(e.target.value); showShopper(); });
  $("#next-shopper").addEventListener("click", nextShopper);
  const refresh = debounce(() => { showShopper(); if (state.picks.length) recomputeBuild(); }, 160);
  for (const id of ["#beta", "#beta-build"]) $(id).addEventListener("input", (e) => { syncBeta(e.target.value); refresh(); });
  addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeDrawer();
    if (location.hash === "#demo" && (e.key === "n" || e.key === "N") && !["INPUT", "SELECT"].includes(document.activeElement.tagName)) nextShopper();
  });
  loadShopperList();
}

function nextShopper() {
  if (!state.list.length) return;
  state.index = (state.index + 1) % state.list.length;
  showShopper();
}

const PRESETS = [
  { name: "📱 Phone shopper", picks: [["apple smartphone", 2], ["samsung smartphone", 0], ["xiaomi smartphone", 0]] },
  { name: "🍳 New kitchen", picks: [["refrigerators", 1], ["microwave", 0], ["kettle", 2], ["blender", 0]] },
  { name: "💻 Home office", picks: [["notebook", 2], ["mouse", 0], ["monitor", 0]] },
  { name: "🚲 Sporty", picks: [["bicycle", 0], ["keds", 2], ["trainer", 0]] },
];

function initBuild() {
  const events = state.overview.event_names;
  const results = $("#search-results");
  const search = debounce(async (q) => {
    const found = q.trim() ? await api(`/api/search?q=${encodeURIComponent(q)}`) : [];
    fill(results, ...found.map((p) => productCard(p, h("div", { class: "add-row" },
      events.map((name, e) => h("button", { onclick: (ev) => { ev.stopPropagation(); addPick(p, e); } }, `+ ${EVENT_ICON[name] || ""} ${name}`))))));
    if (q.trim() && !found.length) fill(results, h("p", { class: "muted" }, "No product found."));
  }, 220);
  $("#search").addEventListener("input", (e) => search(e.target.value));
  if (state.overview.dataset !== "amazon") {
    fill($("#presets"), h("span", {}, "Or start from:"), PRESETS.map((preset) => h("button", {
      class: "btn small", onclick: async () => {
        state.picks = [];
        for (const [q, e] of preset.picks) {
          const found = await api(`/api/search?q=${encodeURIComponent(q)}`);
          if (found.length) state.picks.push({ product: found[0], event: e });
        }
        renderBasket();
      },
    }, preset.name)));
  }
  $("#clear-basket").addEventListener("click", () => { state.picks = []; renderBasket(); });
}

function addPick(p, event) {
  if (!state.picks.some((x) => x.product.item === p.item && x.event === event)) state.picks.push({ product: p, event });
  renderBasket();
}

function renderBasket() {
  const events = state.overview.event_names;
  const basket = $("#basket");
  $("#basket-count").textContent = state.picks.length ? `· ${state.picks.length}` : "";
  if (!state.picks.length) {
    fill(basket, h("p", { class: "muted" }, "No products yet. Add some from the left."));
    fill($("#build-story"));
    return;
  }
  fill(basket, ...state.picks.map((x, i) => {
    const card = productCard({ ...x.product, actions: { [events[x.event]]: 1 } }, null, null);
    card.append(h("button", { class: "remove", title: "Remove", onclick: () => { state.picks.splice(i, 1); renderBasket(); } }, "×"));
    return card;
  }));
  recomputeBuild();
}

async function recomputeBuild() {
  const req = ++state.buildReq;
  const story = $("#build-story");
  story.classList.add("dim");
  const data = await api("/api/custom", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ beta: state.beta, picks: state.picks.map((x) => ({ item: x.product.item, event: x.event })) }),
  });
  if (req === state.buildReq) renderStory(story, { ...data, hidden: [] }, "build");
}

const DATASETS = { rees46: "REES46", enriched: "REES46 + LLM labels", amazon: "Amazon Reviews" };
const METRICS = ["AP@5", "Recall@10", "NDCG@10", "coverage"];
const RESULT_NAMES = {
  "Popularity": "Popularity",
  "Paper LSH": "LSH (paper)",
  "LSH, our action use": "LSH, better action weights",
  "KG only": "KG only",
  "LSH + KG tokens (A)": "LSH + KG tokens",
  "LSH + KG scoring (B)": "LSH + KG scoring (ours)",
  "LSH + KG (A+B)": "LSH + KG tokens + scoring",
};
const OURS = "LSH + KG scoring (B)";
const baseMethod = (m) => m.split(" β=")[0];

function niceScale(v) {
  if (!(v > 0)) return { max: 1, step: 0.25 };
  const raw = v / 4, e = 10 ** Math.floor(Math.log10(raw)), f = raw / e;
  const step = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * e;
  return { max: Math.ceil(v / step - 1e-9) * step, step };
}

function hbar(root, rows, format, tipFor) {
  const W = Math.max(520, root.clientWidth || 900), labelW = 230, valueW = 70, rowH = 34, barH = 20, top = 6, bottom = 26;
  const { max, step } = niceScale(Math.max(...rows.map((r) => r.value)));
  const plotW = W - labelW - valueW, H = top + rows.length * rowH + bottom;
  const svg = s("svg", { class: "chart", width: W, height: H, viewBox: `0 0 ${W} ${H}` });
  for (let t = 0; t <= Math.round(max / step); t++) {
    const x = labelW + plotW * t * step / max;
    svg.append(s("line", { x1: x, x2: x, y1: top, y2: H - bottom, class: t ? "grid" : "base" }),
      s("text", { x, y: H - 8, "text-anchor": "middle" }, format(t * step)));
  }
  rows.forEach((r, i) => {
    const y = top + i * rowH, yb = y + (rowH - barH) / 2, w = Math.max(0, plotW * r.value / max), x0 = labelW;
    const d = w > 4 ? `M${x0},${yb} h${w - 4} a4,4 0 0 1 4,4 v${barH - 8} a4,4 0 0 1 -4,4 h${-(w - 4)} z` : `M${x0},${yb} h${w} v${barH} h${-w} z`;
    const g = s("g", { class: "row" },
      s("text", { x: labelW - 10, y: y + rowH / 2 + 4.5, "text-anchor": "end", class: "lbl", "font-weight": r.highlight ? 700 : 400 }, r.label),
      s("path", { d, class: "bar", fill: r.highlight ? C.lsh : C.muted }),
      s("text", { x: x0 + w + 6, y: y + rowH / 2 + 4.5, class: "val" }, format(r.value)),
      s("rect", { x: 0, y, width: W, height: rowH, class: "hit-area" }));
    withTip(g, () => tipFor(r));
    svg.append(g);
  });
  fill(root, svg);
}

function columns(root, rows, format, tipFor) {
  const W = Math.max(320, root.clientWidth || 500), H = 250, left = 46, bottom = 40, top = 22, barW = 24;
  const { max, step } = niceScale(Math.max(...rows.map((r) => r.value)));
  const plotH = H - top - bottom, plotW = W - left - 10;
  const svg = s("svg", { class: "chart", width: W, height: H, viewBox: `0 0 ${W} ${H}` });
  for (let t = 0; t <= Math.round(max / step); t++) {
    const y = top + plotH * (1 - t * step / max);
    svg.append(s("line", { x1: left, x2: W - 10, y1: y, y2: y, class: t ? "grid" : "base" }),
      s("text", { x: left - 8, y: y + 4, "text-anchor": "end" }, format(t * step)));
  }
  const slot = plotW / rows.length;
  rows.forEach((r, i) => {
    const cx = left + slot * (i + 0.5), hgt = plotH * r.value / max, y = top + plotH - hgt;
    const d = hgt > 4 ? `M${cx - barW / 2},${top + plotH} v${-(hgt - 4)} a4,4 0 0 1 4,-4 h${barW - 8} a4,4 0 0 1 4,4 v${hgt - 4} z` : `M${cx - barW / 2},${top + plotH} v${-hgt} h${barW} v${hgt} z`;
    const g = s("g", { class: "row" },
      s("path", { d, class: "bar", fill: C.lsh }),
      s("text", { x: cx, y: y - 6, "text-anchor": "middle", class: "val" }, r.top),
      s("text", { x: cx, y: H - bottom + 18, "text-anchor": "middle" }, r.label),
      r.sub ? s("text", { x: cx, y: y - 22, "text-anchor": "middle" }, r.sub) : null,
      s("rect", { x: cx - slot / 2, y: top, width: slot, height: plotH + bottom, class: "hit-area" }));
    withTip(g, () => tipFor(r));
    svg.append(g);
  });
  svg.append(s("text", { x: left + plotW / 2, y: H - 4, "text-anchor": "middle" }, "CPU cores"));
  fill(root, svg);
}

async function renderResults() {
  if (!state.results) state.results = await api("/api/results");
  const R = state.results, opt = state.res;
  const available = Object.fromEntries(Object.entries(DATASETS).map(([k, v]) => [k, { text: v, disabled: !R.main[k].length }]));
  seg($("#res-dataset"), available, opt.dataset, (v) => { opt.dataset = v; renderResults(); });
  seg($("#res-target"), TARGET_NAMES, opt.target, (v) => { opt.target = v; renderResults(); });
  const all = R.main[opt.dataset] || [];
  const metrics = Object.fromEntries(METRICS.map((m) => [m, { text: m, disabled: !all.length || all[0][m] == null }]));
  if (metrics[opt.metric].disabled) opt.metric = "AP@5";
  seg($("#res-metric"), metrics, opt.metric, (v) => { opt.metric = v; renderResults(); });

  const rows = all.filter((r) => r.target === opt.target).map((r) => ({ ...r, base: baseMethod(r.method) }));
  if (!rows.length) { fill($("#res-chart"), h("div", { class: "empty" }, "No results for this dataset.")); return; }
  const ours = rows.find((r) => r.base === OURS), paper = rows.find((r) => r.base === "Paper LSH");
  const best = rows.reduce((a, b) => (b[opt.metric] > a[opt.metric] ? b : a));
  const m = opt.metric;
  fill($("#res-tiles"),
    tile(`LSH + KG vs LSH (paper), ${m}`, ours && paper ? `${ours[m] >= paper[m] ? "+" : ""}${((ours[m] / paper[m] - 1) * 100).toFixed(0)}%` : "—",
      ours && paper ? `${pct(ours[m], 2)} vs ${pct(paper[m], 2)}` : ""),
    tile(`Best method on ${m}`, RESULT_NAMES[best.base] || best.base, pct(best[m], 2)),
    tile("Test shoppers", "3,000 × 5", `${TARGET_NAMES[opt.target]} · ${DATASETS[opt.dataset]}`));
  $("#res-title").textContent = `${m} by method · ${TARGET_NAMES[opt.target]} · ${DATASETS[opt.dataset]} (ours in blue)`;
  hbar($("#res-chart"), rows.map((r) => ({ label: RESULT_NAMES[r.base] || r.base, value: r[m] || 0, highlight: r.base === OURS, row: r })),
    (v) => pct(v, m === "coverage" ? 1 : 1), (r) => tipLines(pct(r.value, 2), r.row.method,
      r.row["AP@5 std"] != null && m === "AP@5" ? `± ${pct(r.row["AP@5 std"], 2)} across repetitions` : null,
      r.row.scoring_ms != null ? `${r.row.scoring_ms.toFixed(2)} ms per shopper` : null));

  const cols = ["AP@5", "P@5", "Recall@5", "Recall@10", "Recall@20", "NDCG@10", "coverage", "long_tail", "scoring_ms"].filter((c) => rows[0][c] != null);
  fill($("#res-table"), h("table", { class: "data-table" },
    h("tr", {}, h("th", {}, "Method"), cols.map((c) => h("th", {}, c))),
    rows.map((r) => h("tr", { class: r.base === OURS ? "ours" : "" }, h("td", {}, r.method),
      cols.map((c) => h("td", {}, c === "scoring_ms" ? r[c].toFixed(2) : pct(r[c], 2)))))));
  $("#res-table").hidden = !opt.table;
  $("#res-chart").hidden = opt.table;
  $("#res-table-toggle").textContent = opt.table ? "Show chart" : "Show table";

  const step = (prefix) => R.timing.find((r) => r.step.startsWith(prefix));
  const total = step("TOTAL"), search = step("neighbour search"), build = step("LSH Forest build"), mh = step("MinHash, all");
  fill($("#speed-tiles"),
    total ? tile("Per shopper, all steps", `${total.ms_per_shopper.toFixed(1)} ms`, "MinHash + LSH search + scoring") : null,
    search ? tile("LSH search", `${search.ms_per_shopper.toFixed(1)} ms`, "50 candidates, best 10 kept") : null,
    mh ? tile("MinHash, all shoppers", `${mh.seconds.toFixed(0)} s`, "done once") : null,
    build ? tile("Build the LSH Forest", `${build.seconds.toFixed(0)} s`, "done once") : null);

  const cores = R.scaling.filter((r) => r.study === "cores");
  if (cores.length) {
    columns($("#scaling-chart"), cores.map((r) => ({ label: String(r.cores), value: r.total_s, top: `${r.total_s.toFixed(0)} s`, sub: `×${r.speed_up.toFixed(1)}`, row: r })),
      (v) => `${Math.round(v)} s`, (r) => tipLines(`${r.row.total_s.toFixed(0)} s`, `${r.row.cores} core${r.row.cores > 1 ? "s" : ""} · ×${r.row.speed_up.toFixed(1)} faster than 1 core`,
        `MinHash ${r.row.minhash_s.toFixed(0)} s · index ${r.row.index_s.toFixed(0)} s · search ${r.row.search_s.toFixed(0)} s`,
        `${fmtInt(r.row.indexed_shoppers)} shoppers indexed`));
  }

  const cold = R.cold_start.filter((r) => r.target === "paper");
  if (cold.length) {
    const ccols = Object.keys(cold[0]).filter((c) => !["target", "method"].includes(c));
    fill($("#cold-table"), h("table", { class: "data-table" },
      h("tr", {}, h("th", {}, "Method"), ccols.map((c) => h("th", {}, c))),
      cold.map((r) => h("tr", { class: r.method.startsWith("B, 1 slot") ? "ours" : "" }, h("td", {}, r.method.replace(/^B,/, "LSH + KG,")),
        ccols.map((c) => h("td", {}, c.includes("(%)") ? `${r[c].toFixed(1)}%` : pct(r[c], 2)))))));
  }
}

$("#res-table-toggle").addEventListener("click", () => { state.res.table = !state.res.table; renderResults(); });
addEventListener("resize", debounce(() => { if (location.hash === "#results") renderResults(); }, 200));
addEventListener("hashchange", route);

minhashExample();
route();
poll();
