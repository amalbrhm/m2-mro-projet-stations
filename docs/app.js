/* Interface du projet d'attribution de fréquences radio.
   Aucune dépendance : SVG + canvas en JavaScript natif. */
"use strict";

const $ = (s) => document.querySelector(s);
const svgNS = "http://www.w3.org/2000/svg";
const el = (tag, attrs = {}, parent) => {
  const n = document.createElementNS(svgNS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (parent) parent.appendChild(n);
  return n;
};
const REGION_COLORS = ["#38d1c5", "#ffb547", "#7c8cff", "#c38bff", "#3ddc84", "#ff8fa3", "#5ec8ff",
  "#f5e663", "#ff9b5e", "#9be15d", "#e58cff", "#6ef0d0", "#ffd28f", "#a3b1ff", "#ff6fd8"];
const regionColor = (k) => REGION_COLORS[k % REGION_COLORS.length];
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.remove("show"), 2600);
}

/* ------------------------------------------------------------------ */
/* Hero : ondes radio animées                                          */
/* ------------------------------------------------------------------ */
(function waves() {
  const c = $("#waves");
  const ctx = c.getContext("2d");
  let w, h, towers;
  function resize() {
    w = c.width = c.offsetWidth * devicePixelRatio;
    h = c.height = c.offsetHeight * devicePixelRatio;
    towers = Array.from({ length: 9 }, (_, i) => ({
      x: w * (0.45 + 0.55 * ((i * 0.618) % 1)),
      y: h * (0.12 + 0.8 * ((i * 0.377 + 0.2) % 1)),
      color: REGION_COLORS[i % 5],
      phase: i * 37,
    }));
  }
  resize();
  addEventListener("resize", resize);
  let t = 0;
  function frame() {
    ctx.clearRect(0, 0, w, h);
    for (const tw of towers) {
      for (let k = 0; k < 4; k++) {
        const r = ((t + tw.phase + k * 60) % 240) * devicePixelRatio * 0.9;
        ctx.beginPath();
        ctx.arc(tw.x, tw.y, r, 0, Math.PI * 2);
        ctx.strokeStyle = tw.color;
        ctx.globalAlpha = Math.max(0, 0.35 * (1 - r / (240 * devicePixelRatio * 0.9)));
        ctx.lineWidth = 1.5 * devicePixelRatio;
        ctx.stroke();
      }
      ctx.globalAlpha = 0.9;
      ctx.fillStyle = tw.color;
      ctx.beginPath();
      ctx.arc(tw.x, tw.y, 3.5 * devicePixelRatio, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    t += 0.6;
    if (!reduceMotion) requestAnimationFrame(frame);
  }
  frame();
})();

/* ------------------------------------------------------------------ */
/* Bac à sable : deux stations voisines                                */
/* ------------------------------------------------------------------ */
(function playground() {
  const svg = $("#pg-svg");
  const DA = 120, DB = 150, DELTA = 40, MAX = 860;
  const X = (f) => 30 + (f / MAX) * 580;
  $("#pg-delta-label").textContent = DELTA;
  function pair(e, d) { return [e, e + d <= MAX ? e + d : e - d]; }
  function draw() {
    const ea = +$("#pg-a").value, eb = +$("#pg-b").value;
    const [, ra] = pair(ea, DA), [, rb] = pair(eb, DB);
    const A = [["e", ea], ["r", ra]], B = [["e", eb], ["r", rb]];
    const conflicts = [];
    for (const [ta, fa] of A) for (const [tb, fb] of B) if (Math.abs(fa - fb) < DELTA) conflicts.push([fa, fb, ta, tb]);
    svg.innerHTML = "";
    el("line", { x1: 30, x2: 610, y1: 150, y2: 150, stroke: "#26305a", "stroke-width": 2 }, svg);
    for (let f = 0; f <= MAX; f += 100) {
      el("line", { x1: X(f), x2: X(f), y1: 146, y2: 154, stroke: "#26305a" }, svg);
      el("text", { x: X(f), y: 167, fill: "#9aa3c7", "font-size": 10, "text-anchor": "middle" }, svg).textContent = f;
    }
    const drawStation = (list, y, name, color, d) => {
      el("text", { x: 4, y: y + 4, fill: color, "font-size": 13, "font-weight": 700 }, svg).textContent = name;
      el("line", { x1: X(list[0][1]), x2: X(list[1][1]), y1: y, y2: y, stroke: color, "stroke-width": 2, "stroke-dasharray": "4 3", opacity: 0.6 }, svg);
      el("text", { x: (X(list[0][1]) + X(list[1][1])) / 2, y: y - 8, fill: "#9aa3c7", "font-size": 10, "text-anchor": "middle" }, svg).textContent = `δ = ${d}`;
      for (const [t, f] of list) {
        el("rect", { x: X(f - DELTA / 2), y: y - 14, width: (DELTA / MAX) * 580, height: 28, rx: 4, fill: t === "e" ? "#38d1c5" : "#ffb547", opacity: 0.12 }, svg);
        el("circle", { cx: X(f), cy: y, r: 7, fill: t === "e" ? "#38d1c5" : "#ffb547" }, svg);
        el("text", { x: X(f), y: y + 24, fill: "#e8ecff", "font-size": 10, "text-anchor": "middle" }, svg).textContent = `${t}=${f}`;
      }
    };
    for (const [fa, fb] of conflicts) {
      el("line", { x1: X(fa), x2: X(fb), y1: 40, y2: 105, stroke: "#ff5c7a", "stroke-width": 3 }, svg);
    }
    drawStation(A, 40, "A", "#e8ecff", DA);
    drawStation(B, 105, "B", "#e8ecff", DB);
    const st = $("#pg-status");
    st.textContent = conflicts.length ? `✗ ${conflicts.length} interférence${conflicts.length > 1 ? "s" : ""} : écart < ${DELTA}` : "✓ Aucune interférence";
    st.style.color = conflicts.length ? "var(--bad)" : "var(--ok)";
  }
  $("#pg-a").addEventListener("input", draw);
  $("#pg-b").addEventListener("input", draw);
  draw();
})();

/* ------------------------------------------------------------------ */
/* Mini-spectres des objectifs                                         */
/* ------------------------------------------------------------------ */
(function objectives() {
  const boxes = document.querySelectorAll(".mini-spectrum");
  const N = 14;
  const states = [...boxes].map((box) => {
    const bars = Array.from({ length: N }, () => { const i = document.createElement("i"); box.appendChild(i); return i; });
    const band = document.createElement("div"); band.className = "band"; box.appendChild(band);
    return { box, bars, band, kind: +box.dataset.kind };
  });
  let optimized = false;
  function layout() {
    for (const s of states) {
      let pos;
      if (!optimized) pos = Array.from({ length: N }, (_, i) => 4 + ((i * 53) % 92));
      else if (s.kind === 1) pos = Array.from({ length: N }, (_, i) => [12, 40, 68, 90][i % 4]);
      else if (s.kind === 2) pos = Array.from({ length: N }, (_, i) => 3 + i * 3.4);
      else pos = Array.from({ length: N }, (_, i) => 40 + i * 2.2);
      s.bars.forEach((b, i) => {
        b.style.left = pos[i] + "%";
        b.style.height = (s.kind === 1 && optimized ? 34 : 18 + ((i * 7) % 12)) + "px";
        b.style.background = i % 2 ? "var(--r)" : "var(--e)";
      });
      const mn = Math.min(...pos), mx = Math.max(...pos);
      s.band.style.left = mn - 1 + "%";
      s.band.style.width = mx - mn + 3 + "%";
      s.band.style.opacity = s.kind === 1 ? 0 : 1;
    }
    optimized = !optimized;
  }
  layout();
  if (!reduceMotion) setInterval(layout, 2600);
})();

/* ------------------------------------------------------------------ */
/* Laboratoire                                                         */
/* ------------------------------------------------------------------ */
const lab = {
  inst: null, e: [], r: [], sel: null, pos: [], units: [], unitOf: [],
  nbrs: [], regionStations: [], running: false,
};

async function loadIndex() {
  const idx = await (await fetch("data/index.json")).json();
  const sel = $("#inst");
  const counts = {};
  for (const it of idx) {
    counts[it.n] = (counts[it.n] || 0) + 1;
    const o = document.createElement("option");
    o.value = it.name;
    o.textContent = `${it.n} stations · instance ${counts[it.n]}`;
    sel.appendChild(o);
  }
  sel.addEventListener("change", () => loadInstance(sel.value));
  $("#fo").addEventListener("change", () => { refresh(); });
  $("#btn-opt").addEventListener("click", loadOptimal);
  $("#btn-random").addEventListener("click", () => { stopSolver(); randomAssign(); refresh(); toast("Affectation aléatoire : beaucoup de conflits !"); });
  $("#btn-solve").addEventListener("click", runSolver);
  await loadInstance(idx[0].name);
}

async function loadInstance(name) {
  stopSolver();
  const inst = await (await fetch(`data/${name}.json`)).json();
  lab.inst = inst;
  const n = inst.stations.length;
  lab.nbrs = Array.from({ length: n }, () => []);
  for (const it of inst.interferences) {
    lab.nbrs[it.i].push([it.j, it.delta]);
    lab.nbrs[it.j].push([it.i, it.delta]);
  }
  lab.linkNbrs = Array.from({ length: n }, () => []);
  for (const [i, j] of inst.links) { lab.linkNbrs[i].push(j); lab.linkNbrs[j].push(i); }
  lab.regionStations = inst.regions.map(() => []);
  inst.stations.forEach((s) => lab.regionStations[s.region].push(s.id));
  buildUnits();
  layoutGraph();
  lab.sel = null;
  randomAssign();
  drawGraph();
  loadOptimal(true);
}

/* Les stations reliées par des liaisons forment des composantes bipartites :
   un côté utilise le couple (a, b), l'autre (b, a). On les déplace ensemble. */
function buildUnits() {
  const { stations } = lab.inst;
  const n = stations.length;
  const side = new Array(n).fill(-1);
  lab.units = [];
  lab.unitOf = new Array(n);
  for (let s = 0; s < n; s++) {
    if (side[s] !== -1) continue;
    const members = [];
    side[s] = 0;
    const queue = [s];
    let bipartite = true;
    while (queue.length) {
      const u = queue.shift();
      members.push(u);
      for (const v of lab.linkNbrs[u]) {
        if (side[v] === -1) { side[v] = 1 - side[u]; queue.push(v); }
        else if (side[v] === side[u]) bipartite = false;
      }
    }
    const ref = stations[s];
    const cands = [];
    for (const a of ref.e_dom) {
      for (const b of [a - ref.delta, a + ref.delta]) {
        const ok = members.every((m) => {
          const st = stations[m];
          const [x, y] = side[m] === side[s] ? [a, b] : [b, a];
          return st.e_dom.includes(x) && st.r_dom.includes(y) && Math.abs(x - y) === st.delta;
        });
        if (ok) cands.push([a, b]);
      }
    }
    const unit = { id: lab.units.length, members, side: members.map((m) => side[m] === side[s] ? 0 : 1), cands, bipartite };
    members.forEach((m) => (lab.unitOf[m] = unit));
    lab.units.push(unit);
  }
}

function applyUnit(unit, [a, b]) {
  unit.members.forEach((m, k) => {
    if (unit.side[k] === 0) { lab.e[m] = a; lab.r[m] = b; } else { lab.e[m] = b; lab.r[m] = a; }
  });
}

function stationPairs(st) {
  const out = [];
  for (const a of st.e_dom) for (const b of [a - st.delta, a + st.delta]) if (st.r_dom.includes(b)) out.push([a, b]);
  return out;
}

function randomAssign() {
  for (const u of lab.units) {
    if (u.cands.length) applyUnit(u, u.cands[Math.floor(Math.random() * u.cands.length)]);
    else u.members.forEach((m) => {
      const p = stationPairs(lab.inst.stations[m]);
      const [a, b] = p.length ? p[Math.floor(Math.random() * p.length)] : [lab.inst.stations[m].e_dom[0], lab.inst.stations[m].r_dom[0]];
      lab.e[m] = a; lab.r[m] = b;
    });
  }
}

function loadOptimal(silent) {
  stopSolver();
  const fo = $("#fo").value;
  const sol = lab.inst.solutions[fo];
  if (!sol) { toast("Pas de solution enregistrée pour cet objectif."); return; }
  lab.e = sol.e.slice();
  lab.r = sol.r.slice();
  refresh();
  if (silent !== true) toast(`Solution ACE chargée (${sol.status === "OPTIMUM" ? "optimum prouvé" : "meilleure trouvée"} en ${sol.time_sec} s)`);
}

/* ---------- Vérification des contraintes ---------- */
function interfViol(i, j, d, e = lab.e, r = lab.r) {
  let c = 0;
  if (Math.abs(e[i] - e[j]) < d) c++;
  if (Math.abs(e[i] - r[j]) < d) c++;
  if (Math.abs(r[i] - e[j]) < d) c++;
  if (Math.abs(r[i] - r[j]) < d) c++;
  return c;
}
function regionExcess(k) {
  const set = new Set();
  for (const s of lab.regionStations[k]) { set.add(lab.e[s]); set.add(lab.r[s]); }
  return { used: set.size, excess: Math.max(0, set.size - lab.inst.regions[k]) };
}
function evaluate() {
  const { stations, interferences, links, regions } = lab.inst;
  const res = { internal: 0, domain: 0, interf: 0, link: 0, region: 0, badNodes: new Set(), solverBad: new Set(), badEdges: new Set(), badLinks: new Set(), badRegions: new Set() };
  stations.forEach((s, i) => {
    if (!s.e_dom.includes(lab.e[i]) || !s.r_dom.includes(lab.r[i])) { res.domain++; res.badNodes.add(i); }
    if (Math.abs(lab.e[i] - lab.r[i]) !== s.delta) { res.internal++; res.badNodes.add(i); }
  });
  interferences.forEach((it, k) => {
    const v = interfViol(it.i, it.j, it.delta);
    if (v) { res.interf += v; res.badEdges.add(k); res.badNodes.add(it.i); res.badNodes.add(it.j); }
  });
  links.forEach(([i, j], k) => {
    if (lab.e[i] !== lab.r[j] || lab.e[j] !== lab.r[i]) { res.link++; res.badLinks.add(k); res.badNodes.add(i); res.badNodes.add(j); }
  });
  regions.forEach((_, k) => {
    const { excess } = regionExcess(k);
    if (excess) { res.region += excess; res.badRegions.add(k); lab.regionStations[k].forEach((s) => res.solverBad.add(s)); }
  });
  res.badNodes.forEach((i) => res.solverBad.add(i));
  res.total = res.internal + res.domain + res.interf + res.link + res.region;
  const all = lab.e.concat(lab.r);
  res.fo1 = new Set(all).size;
  res.fo2 = Math.max(...all);
  res.fo3 = res.fo2 - Math.min(...all);
  return res;
}
const objectiveValue = (fo, all) => {
  if (fo === "FO1") return new Set(all).size;
  const mx = Math.max(...all);
  return fo === "FO2" ? mx : mx - Math.min(...all);
};

/* ---------- Mise en page du réseau (force dirigée) ---------- */
/* ---------- Mise en page du réseau (force dirigée) ---------- */
function layoutGraph() {
  const { stations, interferences, links } = lab.inst;
  const n = stations.length, W = 800, H = 560;
  const R = lab.inst.regions.length;
  const centers = Array.from({ length: R }, (_, k) => {
    const a = (k / R) * Math.PI * 2;
    return [W / 2 + Math.cos(a) * W * 0.3, H / 2 + Math.sin(a) * H * 0.3];
  });
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const p = stations.map((s) => [centers[s.region][0] + (rnd() - 0.5) * 80, centers[s.region][1] + (rnd() - 0.5) * 80]);
  const edges = interferences.map((it) => [it.i, it.j, 60]).concat(links.map(([i, j]) => [i, j, 120]));
  const k = Math.sqrt((W * H) / n) * 0.6;
  const ITER = 300;
  for (let iter = 0; iter < ITER; iter++) {
    const f = p.map(() => [0, 0]);
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
      const dx = p[i][0] - p[j][0], dy = p[i][1] - p[j][1];
      const d = Math.hypot(dx, dy) + 0.01, rep = (k * k) / d / d;
      f[i][0] += dx * rep; f[i][1] += dy * rep; f[j][0] -= dx * rep; f[j][1] -= dy * rep;
    }
    for (const [i, j, w] of edges) {
      const dx = p[i][0] - p[j][0], dy = p[i][1] - p[j][1], d = Math.hypot(dx, dy) + 0.01;
      const att = (d / k) * (w / 60);
      f[i][0] -= dx * att; f[i][1] -= dy * att; f[j][0] += dx * att; f[j][1] += dy * att;
    }
    stations.forEach((s, i) => {
      f[i][0] += (centers[s.region][0] - p[i][0]) * 0.6;
      f[i][1] += (centers[s.region][1] - p[i][1]) * 0.6;
    });
    const temp = 25 * (1 - iter / ITER) + 0.3;
    for (let i = 0; i < n; i++) {
      const m = Math.hypot(f[i][0], f[i][1]) + 0.01, step = Math.min(m, temp);
      p[i][0] += (f[i][0] / m) * step;
      p[i][1] += (f[i][1] / m) * step;
    }
  }
  // recadrage : on étire le nuage pour occuper tout le cadre
  const xs = p.map((q) => q[0]), ys = p.map((q) => q[1]);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  p.forEach((q) => { q[0] = 24 + ((q[0] - x0) / (x1 - x0 || 1)) * (W - 48); q[1] = 24 + ((q[1] - y0) / (y1 - y0 || 1)) * (H - 48); });
  lab.pos = p;
}

function convexHull(pts) {
  const P = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  if (P.length < 3) return P;
  const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lower = [], upper = [];
  for (const p of P) { while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop(); lower.push(p); }
  for (const p of P.slice().reverse()) { while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop(); upper.push(p); }
  return lower.slice(0, -1).concat(upper.slice(0, -1));
}

function drawGraph() {
  const svg = $("#graph");
  svg.innerHTML = "";
  const { stations, interferences, links } = lab.inst;
  const gH = el("g", {}, svg), gE = el("g", {}, svg), gL = el("g", {}, svg), gN = el("g", {}, svg);
  lab.labelLayer = el("g", {}, svg);
  const bg = el("rect", { x: 0, y: 0, width: 800, height: 560, fill: "transparent" }, gH);
  bg.addEventListener("click", () => { if (lab.sel !== null) selectStation(lab.sel); });
  lab.edgeEls = interferences.map((it) => el("line", { class: "edge", x1: lab.pos[it.i][0], y1: lab.pos[it.i][1], x2: lab.pos[it.j][0], y2: lab.pos[it.j][1] }, gE));
  lab.linkEls = links.map(([i, j]) => el("line", { class: "link", x1: lab.pos[i][0], y1: lab.pos[i][1], x2: lab.pos[j][0], y2: lab.pos[j][1] }, gL));
  const rad = stations.length > 100 ? 8 : 11;
  const tip = $("#tooltip");
  tip.hidden = true;
  lab.nodeEls = stations.map((s, i) => {
    const g = el("g", { class: "node", transform: `translate(${lab.pos[i][0]},${lab.pos[i][1]})`, tabindex: 0, role: "button", "aria-label": `Station ${i}` }, gN);
    el("circle", { class: "halo", r: rad + 4 }, g);
    el("circle", { class: "core", r: rad, fill: regionColor(s.region) }, g);
    if (rad > 9) el("text", {}, g).textContent = i;
    g.addEventListener("click", (ev) => { ev.stopPropagation(); selectStation(i); });
    g.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") selectStation(i); });
    g.addEventListener("mouseenter", () => {
      const res = lab.lastEval;
      const conflicts = lab.nbrs[i].filter(([j, d]) => interfViol(i, j, d)).length;
      const linkBad = lab.linkNbrs[i].filter((j) => lab.e[i] !== lab.r[j] || lab.e[j] !== lab.r[i]).length;
      tip.innerHTML = `<b>Station ${i}</b> · région ${s.region}<br>émetteur <b class="e">${lab.e[i]}</b> · récepteur <b class="r">${lab.r[i]}</b><br>` +
        `${lab.nbrs[i].length} voisine${lab.nbrs[i].length > 1 ? "s" : ""}, ${lab.linkNbrs[i].length} liaison${lab.linkNbrs[i].length > 1 ? "s" : ""}<br>` +
        (res && res.badNodes.has(i) ? `<span class="bad">✗ ${conflicts ? conflicts + " brouillage" + (conflicts > 1 ? "s" : "") : ""}${conflicts && linkBad ? ", " : ""}${linkBad ? "liaison non respectée" : ""}</span>` : `<span class="ok">✓ aucun conflit</span>`);
      const wrap = $("#graph").getBoundingClientRect(), sc = wrap.width / 800;
      let x = lab.pos[i][0] * sc + 16, y = lab.pos[i][1] * sc + 12;
      if (x > wrap.width - 200) x -= 220;
      if (y > wrap.height - 100) y -= 110;
      tip.style.left = x + "px"; tip.style.top = y + "px"; tip.hidden = false;
    });
    g.addEventListener("mouseleave", () => (tip.hidden = true));
    return g;
  });
}

/* ---------- Rafraîchissement de l'affichage ---------- */
function refresh() {
  const res = evaluate();
  lab.lastEval = res;
  lab.edgeEls.forEach((l, k) => l.classList.toggle("bad", res.badEdges.has(k)));
  lab.linkEls.forEach((l, k) => l.classList.toggle("bad", res.badLinks.has(k)));
  lab.nodeEls.forEach((g, i) => { g.classList.toggle("bad", res.badNodes.has(i)); g.classList.toggle("sel", lab.sel === i); });
  $("#regions").innerHTML = lab.inst.regions.map((cap, k) => {
    const { used } = regionExcess(k);
    const bad = used > cap;
    const sel = lab.sel !== null && lab.inst.stations[lab.sel].region === k;
    return `<div class="reg${bad ? " bad" : ""}${sel ? " sel" : ""}" title="Région ${k} : ${used} fréquences distinctes utilisées sur ${cap} autorisées">
      <span class="chip" style="background:${regionColor(k)}"></span><span class="rname">R${k}</span>
      <span class="gauge"><i style="width:${Math.min(100, (used / cap) * 100)}%;background:${bad ? "var(--bad)" : regionColor(k)}"></i></span>
      <span class="rval">${used}/${cap}</span></div>`;
  }).join("");
  drawFocus(res);
  const gs = $("#graph-status");
  if (res.total === 0) { gs.textContent = "✓ Aucun conflit"; gs.className = "graph-status ok"; }
  else {
    const parts = [];
    if (res.badEdges.size) parts.push(`${res.badEdges.size} brouillage${res.badEdges.size > 1 ? "s" : ""}`);
    if (res.badLinks.size) parts.push(`${res.badLinks.size} liaison${res.badLinks.size > 1 ? "s" : ""} rompue${res.badLinks.size > 1 ? "s" : ""}`);
    if (res.badRegions.size) parts.push(`${res.badRegions.size} région${res.badRegions.size > 1 ? "s" : ""} saturée${res.badRegions.size > 1 ? "s" : ""}`);
    gs.textContent = "✗ " + parts.join(" · "); gs.className = "graph-status bad";
  }

  const v = $("#verdict");
  if (res.total === 0) { v.textContent = "✓ Solution valide : toutes les contraintes sont respectées"; v.className = "verdict ok"; }
  else { v.textContent = `✗ ${res.badNodes.size} station${res.badNodes.size > 1 ? "s" : ""} en conflit`; v.className = "verdict bad"; }
  $("#m-viol").textContent = res.total;
  $("#m-fo1").textContent = res.fo1;
  $("#m-fo2").textContent = res.fo2;
  $("#m-fo3").textContent = res.fo3;
  const fo = $("#fo").value;
  ["m-fo1", "m-fo2", "m-fo3"].forEach((id, k) => $("#" + id).parentElement.classList.toggle("focus", fo === `FO${k + 1}`));

  const sol = lab.inst.solutions[fo];
  if (sol) {
    const opt = objectiveValue(fo, sol.e.concat(sol.r));
    const cur = res[fo.toLowerCase()];
    const tag = sol.status === "OPTIMUM" ? "optimum prouvé par ACE" : "meilleure valeur trouvée par ACE";
    let txt = `Objectif ${fo} : ${cur} · ${tag} : <b>${opt}</b>`;
    if (res.total === 0 && cur === opt) txt += " 🎯";
    $("#optref").innerHTML = txt;
  }
  const rows = [
    ["Écart interne |e−r| = δ", res.internal], ["Domaines autorisés", res.domain],
    ["Interférences", res.interf], ["Liaisons", res.link], ["Capacités régionales (excès)", res.region],
  ];
  $("#viol-breakdown").innerHTML = rows.map(([l, c]) => `<li class="${c ? "has" : ""}"><span>${l}</span><b>${c}</b></li>`).join("");
  drawSpectrum();
  if (lab.sel !== null) showStation(lab.sel);
}

function drawSpectrum() {
  const svg = $("#spectrum");
  svg.innerHTML = "";
  const MAX = 740, X = (f) => 20 + (f / MAX) * 960;
  for (let f = 0; f <= 700; f += 100) {
    el("line", { class: "tick", x1: X(f), x2: X(f), y1: 10, y2: 125 }, svg);
    el("text", { x: X(f), y: 142, "text-anchor": "middle" }, svg).textContent = f;
  }
  const all = lab.e.concat(lab.r);
  const mn = Math.min(...all), mx = Math.max(...all);
  el("rect", { x: X(mn) - 3, y: 6, width: X(mx) - X(mn) + 6, height: 122, fill: "#7c8cff14", stroke: "#7c8cff", "stroke-dasharray": "4 4", rx: 6 }, svg);
  const ce = {}, cr = {};
  lab.e.forEach((f) => (ce[f] = (ce[f] || 0) + 1));
  lab.r.forEach((f) => (cr[f] = (cr[f] || 0) + 1));
  const peak = Math.max(1, ...Object.values(ce), ...Object.values(cr));
  const sel = lab.sel;
  for (const [f, c] of Object.entries(ce)) {
    const h = (c / peak) * 54;
    el("rect", { x: X(+f) - 3, y: 66 - h, width: 6, height: h, rx: 2, fill: "#38d1c5", opacity: sel !== null && lab.e[sel] !== +f ? 0.35 : 0.95 }, svg);
  }
  for (const [f, c] of Object.entries(cr)) {
    const h = (c / peak) * 54;
    el("rect", { x: X(+f) - 3, y: 68, width: 6, height: h, rx: 2, fill: "#ffb547", opacity: sel !== null && lab.r[sel] !== +f ? 0.35 : 0.95 }, svg);
  }
  el("text", { x: X(mn), y: 20, "text-anchor": "start", style: "fill:#a3b1ff" }, svg).textContent = `bande ${mn} → ${mx}`;
}

/* Mise en avant de la station sélectionnée : voisines, liaisons et écarts. */
function drawFocus(res) {
  const svg = $("#graph");
  const layer = lab.labelLayer;
  layer.innerHTML = "";
  const i = lab.sel;
  svg.classList.toggle("focus", i !== null);
  lab.nodeEls.forEach((g) => g.classList.remove("nb"));
  lab.edgeEls.forEach((l) => l.classList.remove("nb"));
  lab.linkEls.forEach((l) => l.classList.remove("nb"));
  if (i === null) return;
  lab.inst.interferences.forEach((it, k) => {
    if (it.i !== i && it.j !== i) return;
    const j = it.i === i ? it.j : it.i;
    lab.edgeEls[k].classList.add("nb");
    lab.nodeEls[j].classList.add("nb");
    const gap = Math.min(...[[lab.e[i], lab.e[j]], [lab.e[i], lab.r[j]], [lab.r[i], lab.e[j]], [lab.r[i], lab.r[j]]].map(([a, b]) => Math.abs(a - b)));
    const ok = gap >= it.delta;
    const [x, y] = [lab.pos[i][0] * 0.3 + lab.pos[j][0] * 0.7, lab.pos[i][1] * 0.3 + lab.pos[j][1] * 0.7];
    el("text", { class: "gap-label", x, y: y - 14, fill: ok ? "#3ddc84" : "#ff5c7a" }, layer).textContent = `${ok ? "✓" : "✗"} ${gap} ${ok ? "≥" : "<"} ${it.delta}`;
  });
  lab.inst.links.forEach(([a, b], k) => {
    if (a !== i && b !== i) return;
    lab.linkEls[k].classList.add("nb");
    lab.nodeEls[a === i ? b : a].classList.add("nb");
  });
}

/* ---------- Panneau station ---------- */
function selectStation(i) {
  lab.sel = lab.sel === i ? null : i;
  refresh();
  if (lab.sel === null) { $("#st-id").textContent = "–"; $("#st-info").textContent = "Cliquez sur une station du réseau."; $("#st-edit").hidden = true; }
}
function showStation(i) {
  const s = lab.inst.stations[i];
  const unit = lab.unitOf[i];
  $("#st-id").textContent = i;
  const linked = unit.members.length > 1 ? ` · liée à ${unit.members.length - 1} station${unit.members.length > 2 ? "s" : ""} (modifiées ensemble)` : "";
  $("#st-info").innerHTML = `Région <b style="color:${regionColor(s.region)}">${s.region}</b> · δ = ${s.delta} · émetteur <b style="color:var(--e)">${lab.e[i]}</b> · récepteur <b style="color:var(--r)">${lab.r[i]}</b>${linked}`;
  $("#st-edit").hidden = false;
  const select = $("#st-pair");
  const myIdx = unit.members.indexOf(i);
  const pairs = (unit.cands.length ? unit.cands : stationPairs(s)).map((p) => (unit.cands.length && unit.side[myIdx] === 1 ? [p[1], p[0]] : p));
  const key = `${i}:${pairs.length}`;
  if (select.dataset.key !== key) {
    select.innerHTML = pairs.map((p, k) => `<option value="${k}">e = ${p[0]}, r = ${p[1]}</option>`).join("");
    select.dataset.key = key;
    select.onchange = () => {
      stopSolver();
      const p = pairs[+select.value];
      if (unit.cands.length) applyUnit(unit, unit.side[myIdx] === 1 ? [p[1], p[0]] : p);
      else { lab.e[i] = p[0]; lab.r[i] = p[1]; }
      refresh();
    };
  }
  const cur = pairs.findIndex((p) => p[0] === lab.e[i] && p[1] === lab.r[i]);
  if (cur >= 0) select.value = cur;
  const items = [];
  items.push([`|e − r| = ${Math.abs(lab.e[i] - lab.r[i])} (attendu ${s.delta})`, Math.abs(lab.e[i] - lab.r[i]) === s.delta]);
  for (const [j, d] of lab.nbrs[i]) { const v = interfViol(i, j, d); items.push([`Interférence avec ${j} (Δ = ${d})${v ? ` : ${v} écart${v > 1 ? "s" : ""} trop faible${v > 1 ? "s" : ""}` : ""}`, !v]); }
  for (const j of lab.linkNbrs[i]) items.push([`Liaison avec ${j} : e${i} = r${j}, e${j} = r${i}`, lab.e[i] === lab.r[j] && lab.e[j] === lab.r[i]]);
  const { used } = regionExcess(s.region);
  items.push([`Région ${s.region} : ${used} fréquences distinctes / ${lab.inst.regions[s.region]} max`, used <= lab.inst.regions[s.region]]);
  $("#st-constraints").innerHTML = items.map(([t, ok]) => `<li class="${ok ? "" : "bad"}">${t}</li>`).join("");
}

/* ------------------------------------------------------------------ */
/* Solveur dans le navigateur : recherche locale min-conflicts.         */
/* 1) trouver une affectation valide ;                                  */
/* 2) FO2/FO3 : resserrer une borne sur l'objectif et réparer, tant que */
/*    c'est possible ; FO1 : favoriser la réutilisation des fréquences. */
/* ------------------------------------------------------------------ */
const solver = { bound: null, lo: 0, fo: "FO1" };

function freqPenalty(m) {
  if (solver.bound === null) return 0;
  const f = [lab.e[m], lab.r[m]];
  if (solver.fo === "FO2") return f.filter((x) => x > solver.bound).length;
  return f.filter((x) => x < solver.lo || x > solver.lo + solver.bound).length;
}
function unitCost(unit) {
  let c = 0;
  const regs = new Set();
  for (const m of unit.members) {
    for (const [j, d] of lab.nbrs[m]) c += interfViol(m, j, d) * (lab.unitOf[j] === unit && j < m ? 0 : 1);
    regs.add(lab.inst.stations[m].region);
    c += freqPenalty(m) * 3;
  }
  for (const k of regs) c += regionExcess(k).excess * 2;
  return c;
}
function usageCounts() {
  const cnt = new Map();
  for (const f of lab.e.concat(lab.r)) cnt.set(f, (cnt.get(f) || 0) + 1);
  return cnt;
}
function stopSolver() {
  lab.running = false;
  $("#btn-solve").textContent = "Résoudre dans le navigateur";
}
function badUnits(movable) {
  const res = evaluate();
  return movable.filter((u) => u.members.some((m) => res.solverBad.has(m) || freqPenalty(m) > 0));
}
/* Un pas de min-conflicts sur une unité en conflit. Retourne false si plus aucun conflit. */
function repairStep(movable) {
  const bad = badUnits(movable);
  if (!bad.length) return false;
  const u = bad[Math.floor(Math.random() * bad.length)];
  const save = u.members.map((m) => [lab.e[m], lab.r[m]]);
  let best = [], bestC = Infinity;
  if (Math.random() < 0.08) best = [u.cands[Math.floor(Math.random() * u.cands.length)]];
  else for (const p of u.cands) {
    applyUnit(u, p);
    const c = unitCost(u);
    if (c < bestC) { bestC = c; best = [p]; } else if (c === bestC) best.push(p);
  }
  u.members.forEach((m, k) => { lab.e[m] = save[k][0]; lab.r[m] = save[k][1]; });
  applyUnit(u, best[Math.floor(Math.random() * best.length)]);
  return true;
}
/* FO1 : déplacer une unité vers des fréquences déjà très utilisées, sans créer de conflit. */
function reuseStep(movable) {
  const u = movable[Math.floor(Math.random() * movable.length)];
  const save = u.members.map((m) => [lab.e[m], lab.r[m]]);
  const cnt = usageCounts();
  for (const m of u.members) { cnt.set(lab.e[m], cnt.get(lab.e[m]) - 1); cnt.set(lab.r[m], cnt.get(lab.r[m]) - 1); }
  let best = [], bestS = -Infinity;
  for (const p of u.cands) {
    applyUnit(u, p);
    if (unitCost(u) !== 0) continue;
    const s = (cnt.get(p[0]) > 0 ? 10 : 0) + (cnt.get(p[1]) > 0 ? 10 : 0) + Math.min(cnt.get(p[0]) || 0, 6) + Math.min(cnt.get(p[1]) || 0, 6);
    if (s > bestS) { bestS = s; best = [p]; } else if (s === bestS) best.push(p);
  }
  u.members.forEach((m, k) => { lab.e[m] = save[k][0]; lab.r[m] = save[k][1]; });
  if (best.length) applyUnit(u, best[Math.floor(Math.random() * best.length)]);
}

function runSolver() {
  if (lab.running) { stopSolver(); return; }
  lab.running = true;
  $("#btn-solve").textContent = "Arrêter";
  const fo = $("#fo").value;
  solver.fo = fo; solver.bound = null;
  const movable = lab.units.filter((u) => u.cands.length);
  const big = lab.inst.stations.length > 100;
  const t0 = performance.now();
  let phase = "feas", steps = 0, roundSteps = 0, optSteps = 0, best = null;
  const snapshot = () => ({ e: lab.e.slice(), r: lab.r.slice() });
  const restore = (s) => { lab.e = s.e.slice(); lab.r = s.r.slice(); };
  const ev0 = evaluate();
  if (ev0.internal + ev0.domain + ev0.link > 0) randomAssign();

  function tighten() {
    const all = lab.e.concat(lab.r);
    if (fo === "FO2") solver.bound = Math.max(...all) - 1;
    else { solver.lo = Math.min(...all); solver.bound = Math.max(...all) - solver.lo - 1; }
    roundSteps = 0;
  }
  function finish(msg) {
    solver.bound = null;
    stopSolver();
    refresh();
    toast(msg);
  }

  function step() {
    if (!lab.running) return;
    const per = big ? 40 : 25;
    for (let s = 0; s < per && lab.running; s++) {
      steps++;
      if (phase === "feas") {
        if (!repairStep(movable)) {
          best = snapshot();
          phase = "opt";
          if (fo !== "FO1") tighten();
        }
      } else if (fo === "FO1") {
        reuseStep(movable);
        optSteps++;
      } else {
        roundSteps++;
        if (!repairStep(movable)) { best = snapshot(); tighten(); }
        else if (roundSteps > (big ? 2500 : 1500)) { restore(best); phase = "done"; break; }
      }
    }
    lab.lastEval = evaluate();
    refresh();
    const secs = ((performance.now() - t0) / 1000).toFixed(1);
    const res = lab.lastEval;
    if (phase === "feas" && steps > 30000) return finish(`Arrêt après ${secs} s : ${res.total} violations restantes. Relancez pour une autre tentative.`);
    if ((phase === "opt" && fo === "FO1" && optSteps > (big ? 6000 : 3000)) || phase === "done") {
      if (fo === "FO1") best = snapshot();
      restore(best);
      const r2 = evaluate();
      const sol = lab.inst.solutions[fo];
      const opt = sol ? objectiveValue(fo, sol.e.concat(sol.r)) : null;
      return finish(`Recherche locale : solution valide en ${secs} s, ${fo} = ${r2[fo.toLowerCase()]}${opt !== null ? ` (ACE : ${opt})` : ""}`);
    }
    requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

/* ------------------------------------------------------------------ */
/* Graphiques des résultats (stats_means.csv)                          */
/* ------------------------------------------------------------------ */
(function results() {
  const data = {
    FO1: { choco: [4, 524.5], ace: [20, 101.3] },
    FO2: { choco: [18, 167.0], ace: [20, 1.5] },
    FO3: { choco: [15, 294.2], ace: [20, 8.6] },
  };
  const build = (id, idx, max, fmt) => {
    const root = $(id);
    root.innerHTML = `<div class="chart-legend"><span><i class="sw e"></i>ACE</span><span><i class="sw r"></i>Choco</span></div>` +
      Object.entries(data).map(([fo, d]) => `<div class="bar-row"><span class="fo-label">${fo}</span><div class="bars">
        <div class="bar ace" data-w="${(d.ace[idx] / max) * 100}">${fmt(d.ace[idx])}</div>
        <div class="bar choco" data-w="${(d.choco[idx] / max) * 100}">${fmt(d.choco[idx])}</div></div></div>`).join("");
  };
  build("#chart-opt", 0, 20, (v) => `${v} / 20`);
  build("#chart-time", 1, 530, (v) => `${String(v).replace(".", ",")} s`);
  const grow = () => document.querySelectorAll(".bar").forEach((b) => (b.style.width = `max(${b.dataset.w}%, 64px)`));
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { grow(); io.disconnect(); } }, { threshold: 0.3 });
    io.observe($("#resultats"));
  } else grow();
})();

loadIndex().catch((err) => {
  $("#verdict").textContent = "Impossible de charger les instances (ouvrir la page via un serveur web).";
  console.error(err);
});
