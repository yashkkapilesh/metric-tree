/* metric-tree viewer. Builds every node with textContent / createElementNS (no HTML string parsing),
 * so nothing in a JSON file can inject markup. */
(function () {
  "use strict";
  var SVGNS = "http://www.w3.org/2000/svg";
  var LEAF = "M0 0C5 -6 14 -7.5 22 0C14 7.5 5 6 0 0Z", RIB = "M1.5 0Q11 -0.8 19 0";
  var NAMES = { "saas": "B2B SaaS", "marketplace": "Marketplace", "consumer_subscription": "Consumer subscription",
    "ecommerce": "Ecommerce", "devtool": "Developer tool" };
  var WORDS = { logged: "logged", silent: "in schema, never fired", missing: "not logged", unchecked: "not checked" };
  var state = { report: null, index: 0, filter: "all", mode: "" };
  var $ = function (id) { return document.getElementById(id); };
  var narrowQ = window.matchMedia("(max-width: 720px)");

  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }
  function sv(tag, attrs, text) {
    var n = document.createElementNS(SVGNS, tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }
  function clear(n) { while (n.firstChild) n.removeChild(n.firstChild); }
  function num(v) { var x = Number(v); return isFinite(x) ? x : 0; }

  /* Draws the same primitives as report/common.py plate_svg. */
  function drawPlate(plate, label) {
    var svg = sv("svg", { viewBox: "0 0 " + num(plate.w) + " " + num(plate.h), role: "img", "aria-label": label,
      "font-family": '"Schibsted Grotesk", ui-sans-serif, system-ui, sans-serif' });
    (plate.items || []).forEach(function (it) {
      var cls = String(it.c || "").replace(/[^a-z-]/g, "");
      if (it.t === "path") {
        svg.appendChild(sv("path", { "class": cls, "stroke-width": num(it.w), d: String(it.d).replace(/[^MCQLHV0-9. -]/g, "") }));
      } else if (it.t === "leaf") {
        var s = String(it.s).replace(/[^a-z]/g, "");
        var tr = "translate(" + num(it.x) + " " + num(it.y) + ") rotate(" + num(it.a) + ")" + (num(it.k) !== 1 ? " scale(" + num(it.k) + ")" : "");
        var g = sv("g", { transform: tr });
        g.appendChild(sv("path", { "class": "leaf-" + s, d: LEAF }));
        if (s !== "bud") g.appendChild(sv("path", { "class": s === "logged" ? "rib" : "rib-" + s, d: RIB }));
        svg.appendChild(g);
      } else if (it.t === "node") {
        svg.appendChild(sv("circle", { "class": "node", cx: num(it.x), cy: num(it.y), r: num(it.r) }));
      } else if (it.t === "rect") {
        var a = { "class": cls, x: num(it.x), y: num(it.y), width: num(it.w), height: num(it.h) };
        if (it.a) a.transform = "rotate(" + num(it.a) + " " + (num(it.x) + num(it.w) / 2).toFixed(1) + " " + (num(it.y) + num(it.h) / 2).toFixed(1) + ")";
        svg.appendChild(sv("rect", a));
      } else if (it.t === "text") {
        var ta = { "class": cls + (it.m ? " m" : ""), x: num(it.x), y: num(it.y), "font-size": num(it.z) };
        if (it.a === "middle" || it.a === "end") ta["text-anchor"] = it.a;
        svg.appendChild(sv("text", ta, it.v));
      }
    });
    return svg;
  }

  function figures(r) {
    var s = r.summary, bare = s.unmeasurable_drivers;
    if (s.measurability === null || s.measurability === undefined) {
      return [[s.metrics, "input metrics"], [s.drivers, "drivers"], [s.leaves, "events to log"],
        [s.features - s.unlinked_features, "features linked to a driver"]];
    }
    return [[Math.round(s.measurability * 100) + "%", "of leaves logged"], [s.missing + s.silent, "events missing or silent"],
      [bare + " of " + s.drivers, "drivers with no signal"], [s.orphans, "logged events that feed no metric"]];
  }

  function renderPlate() {
    var r = state.report; if (!r || !r.plate) return;
    var mode = narrowQ.matches ? "narrow" : "wide";
    state.mode = mode;
    var host = $("plate"); clear(host);
    host.appendChild(drawPlate(r.plate[mode], "Metric tree for " + r.product + ": north star " + r.tree.name));
  }

  function renderLeaves() {
    var r = state.report, t = $("leaves"); clear(t);
    var head = el("thead"), hr = el("tr");
    ["Input metric", "Driver", "Event", "Status", "Matched as"].forEach(function (h) { hr.appendChild(el("th", null, h)); });
    head.appendChild(hr); t.appendChild(head);
    var body = el("tbody"), n = 0;
    r.tree.metrics.forEach(function (m) {
      m.drivers.forEach(function (d) {
        d.events.forEach(function (x) {
          if (state.filter !== "all" && x.status !== state.filter) return;
          n++;
          var tr = el("tr");
          tr.appendChild(el("td", null, m.name));
          tr.appendChild(el("td", null, d.name));
          tr.appendChild(el("td", { "class": "evn" }, x.name));
          tr.appendChild(el("td", { "class": "st-" + String(x.status).replace(/[^a-z]/g, "") }, WORDS[x.status] || x.status));
          tr.appendChild(el("td", { "class": "evn" }, x.match || "–"));
          body.appendChild(tr);
        });
      });
    });
    t.appendChild(body);
    t.hidden = n === 0; $("empty").hidden = n !== 0;
  }

  function show(r, note) {
    state.report = r;
    $("status").textContent = note;
    var h1 = $("title"); clear(h1);
    var title = String(r.finding), hero = String(r.hero || ""), i = hero ? title.indexOf(hero) : -1;
    if (i >= 0) {
      h1.appendChild(document.createTextNode(title.slice(0, i)));
      h1.appendChild(el("span", { "class": "hero" }, hero));
      h1.appendChild(document.createTextNode(title.slice(i + hero.length)));
    } else h1.textContent = title;
    $("context").textContent = r.context;
    var figs = $("figs"); clear(figs);
    figures(r).forEach(function (f) { var d = el("div"); d.appendChild(el("dt", null, f[1])); d.appendChild(el("dd", null, f[0])); figs.appendChild(d); });
    $("caption").textContent = r.summary.measurability === null ? "Each branch is an input metric, each twig a driver, each dashed leaf an event to log."
      : "Each branch is an input metric, each twig a driver, each leaf an event. Solid leaves are logged; outline leaves never fired; bare stalks with a red cut are not logged yet.";
    var adv = $("advice"); clear(adv);
    (r.advice || []).forEach(function (a) { var li = el("li"); li.appendChild(el("h3", null, a.title)); li.appendChild(el("p", null, a.detail)); adv.appendChild(li); });
    renderPlate(); renderLeaves();
  }

  function pick(i) {
    state.index = i;
    var r = window.MT_EXAMPLES[i];
    Array.prototype.forEach.call($("examples").children, function (b, j) { b.setAttribute("aria-pressed", j === i ? "true" : "false"); });
    show(r, "Example: " + r.product + ", " + r.model.name + " (" + r.sources.join(" and ") + ")");
  }

  // Validate the nested structures used by the renderer before replacing a valid view.
  function validReport(r) {
    function object(v) { return v !== null && typeof v === "object" && !Array.isArray(v); }
    function items(v) { return Array.isArray(v) && v.every(object); }
    function plate(v) {
      return object(v) && Number.isFinite(v.w) && v.w > 0 && Number.isFinite(v.h) && v.h > 0 && items(v.items);
    }
    return object(r) && r.tool === "metric-tree" && object(r.tree) &&
      items(r.tree.metrics) && r.tree.metrics.every(function (m) {
        return items(m.drivers) && m.drivers.every(function (d) { return items(d.events); });
      }) && object(r.summary) && object(r.plate) && plate(r.plate.wide) && plate(r.plate.narrow) &&
      (r.advice === undefined || items(r.advice));
  }

  function openFile(file) {
    $("error").hidden = true;
    if (!file) return;
    if (file.size > 10 * 1024 * 1024) return fail("That file is larger than 10 MB. A metric-tree JSON is usually under 200 KB.");
    var rd = new FileReader();
    rd.onload = function () {
      var r;
      try { r = JSON.parse(String(rd.result)); } catch (e) { return fail("That file is not valid JSON."); }
      if (!validReport(r)) {
        return fail("This is not a valid metric-tree report. Create one with: metric-tree product.md -f json -o tree.json");
      }
      Array.prototype.forEach.call($("examples").children, function (b) { b.setAttribute("aria-pressed", "false"); });
      show(r, "Your file: " + file.name);
    };
    rd.onerror = function () { fail("The file could not be read."); };
    rd.readAsText(file);
  }
  function fail(msg) { var e = $("error"); e.textContent = msg; e.hidden = false; }

  window.MT_EXAMPLES.forEach(function (r, i) {
    var b = el("button", { type: "button", "aria-pressed": "false" }, NAMES[r.model.id] || r.model.name);
    b.addEventListener("click", function () { pick(i); });
    $("examples").appendChild(b);
  });
  Array.prototype.forEach.call(document.querySelectorAll(".chip"), function (c) {
    c.addEventListener("click", function () {
      state.filter = c.getAttribute("data-f");
      Array.prototype.forEach.call(document.querySelectorAll(".chip"), function (x) { x.setAttribute("aria-pressed", x === c ? "true" : "false"); });
      renderLeaves();
    });
  });
  $("file").addEventListener("change", function (ev) { openFile(ev.target.files[0]); });
  var drop = $("drop");
  drop.addEventListener("dragover", function (ev) { ev.preventDefault(); drop.classList.add("over"); });
  drop.addEventListener("dragleave", function () { drop.classList.remove("over"); });
  drop.addEventListener("drop", function (ev) { ev.preventDefault(); drop.classList.remove("over"); openFile(ev.dataTransfer.files[0]); });
  $("svg").addEventListener("click", function () {
    var svg = $("plate").firstChild; if (!svg) return;
    var copy = svg.cloneNode(true);
    copy.setAttribute("xmlns", SVGNS);
    var style = sv("style", null, getComputedStyle(document.documentElement).cssText ? "" : "");
    var cs = getComputedStyle(document.documentElement), vars = ["paper", "ink", "ink-2", "sepia", "sepia-2", "leaf", "sheet", "red", "tape", "tape-edge"];
    style.textContent = ":root{" + vars.map(function (v) { return "--" + v + ":" + cs.getPropertyValue("--" + v).trim(); }).join(";") + "}" +
      Array.prototype.map.call(document.styleSheets[0].cssRules, function (r) { return /^\.(stem|branch|petiole|root|twig|cut|leaf|rib|node|tape|label|m|mh|lh|dh|ms|nsl|ns|ev)|^text/.test(r.selectorText || "") ? r.cssText : ""; }).join("");
    copy.insertBefore(style, copy.firstChild);
    var bg = sv("rect", { width: "100%", height: "100%", fill: cs.getPropertyValue("--sheet").trim() });
    copy.insertBefore(bg, style.nextSibling);
    var blob = new Blob([new XMLSerializer().serializeToString(copy)], { type: "image/svg+xml" });
    var a = el("a", { href: URL.createObjectURL(blob), download: "metric-tree-plate.svg" });
    document.body.appendChild(a); a.click(); a.remove();
  });
  $("theme").addEventListener("click", function () {
    var root = document.documentElement;
    var dark = root.getAttribute("data-theme") ? root.getAttribute("data-theme") === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
    root.setAttribute("data-theme", dark ? "light" : "dark");
    $("theme").textContent = dark ? "Dark mode" : "Light mode";
  });
  if (window.matchMedia("(prefers-color-scheme: dark)").matches) $("theme").textContent = "Light mode";
  narrowQ.addEventListener("change", renderPlate);
  pick(0);
})();
