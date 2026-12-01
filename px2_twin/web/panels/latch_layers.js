// VIS-07: layer view of the latch panel. The trigger-group parts are 2.5D stacks along y; this view shows each
// layer (y band) with its thickness, y range and outline, lets any layer be isolated or hidden, and marks which
// layers carry each contact. Data: /web/data/latch_layers.json, built by `python -m px2_twin.web.latch_layers`
// from the CAD-02 snapshot per-face outlines, the trigger-zone envelope export and the v3 spec. Nothing here is
// drawn by hand: every outline, y range and contact comes from that file.
import { drawGrid, getTheme, makeViewport, observeCanvas, prepCanvas } from "/web/panels/canvas_util.js";

const DATA_URL = "/web/data/latch_layers.json";
const HUE = { nut: 2, sear: 36, trigger: 214, insert: 186, dowel: 285, pin: 0 };

const st = {
  data: null,
  src: "cad",
  mode: "motion",
  hidden: new Set(),
  solo: null,
  sel: null,
  showFaces: false,
  showContacts: true,
  showVoids: true,
  els: {},
};

function view() {
  return st.data ? st.data.views[st.src] : null;
}

function hueKey(l) {
  if (l.kind === "insert" || l.kind === "dowel" || l.kind === "pin") return l.kind;
  return l.group;
}

function colour(l, alpha = 1, dl = 0) {
  const v = view();
  const same = v.layers.filter((m) => hueKey(m) === hueKey(l));
  const k = same.indexOf(l);
  const hue = HUE[hueKey(l)] ?? 120;
  const sat = hueKey(l) === "pin" ? 0 : 62;
  const light = [42, 62, 30, 72, 52, 36, 66][k % 7] + dl;
  return `hsla(${hue}, ${sat}%, ${light}%, ${alpha})`;
}

function isVisible(l) {
  if (st.solo) return l.id === st.solo;
  if (st.hidden.has(l.id)) return false;
  if (l.kind === "void" && !st.showVoids) return false;
  return true;
}

function fmt(v, d = 2) {
  return (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(d);
}

function shortName(id) {
  const v = view();
  const l = v.layers.find((m) => m.id === id);
  return l ? l.label : id;
}

// "TriggerLeft-1 y +0.00..+5.25" for the bands of one part, contiguous bands merged
function compactLayers(ids) {
  const v = view();
  const byPart = new Map();
  for (const id of new Set(ids)) {
    const l = v.layers.find((m) => m.id === id);
    if (!l) continue;
    if (!byPart.has(l.part)) byPart.set(l.part, []);
    byPart.get(l.part).push([l.y_from, l.y_to]);
  }
  return [...byPart.entries()]
    .map(([part, iv]) => {
      iv.sort((a, b) => a[0] - b[0]);
      const m = [];
      for (const [a, b] of iv) {
        if (m.length && a <= m[m.length - 1][1] + 1e-6) m[m.length - 1][1] = Math.max(m[m.length - 1][1], b);
        else m.push([a, b]);
      }
      return `${part} y ${m.map(([a, b]) => `${fmt(a)}..${fmt(b)}`).join(", ")}`;
    })
    .join(" + ");
}

// ------------------------------------------------------------------ side view (x, z)
function tracePath(ctx, vp, ring) {
  ctx.moveTo(vp.toX(ring[0][0]), vp.toY(ring[0][1]));
  for (let i = 1; i < ring.length; i++) ctx.lineTo(vp.toX(ring[i][0]), vp.toY(ring[i][1]));
  ctx.closePath();
}

function hatch(ctx, colourStr) {
  const c = document.createElement("canvas");
  c.width = c.height = 8;
  const g = c.getContext("2d");
  g.strokeStyle = colourStr;
  g.lineWidth = 1.2;
  g.beginPath();
  g.moveTo(0, 8);
  g.lineTo(8, 0);
  g.stroke();
  return ctx.createPattern(c, "repeat");
}

function bounds(layers, key) {
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const l of layers) {
    x0 = Math.min(x0, l.extent.x[0]);
    x1 = Math.max(x1, l.extent.x[1]);
    z0 = Math.min(z0, l.extent.z[0]);
    z1 = Math.max(z1, l.extent.z[1]);
  }
  return key === "y"
    ? [Math.min(...layers.map((l) => l.y_from)), Math.max(...layers.map((l) => l.y_to)), z0, z1]
    : [x0, x1, z0, z1];
}

function renderSide() {
  const cv = st.els.side;
  const th = getTheme();
  const { ctx, w, h } = prepCanvas(cv);
  const v = view();
  const vis = v.layers.filter(isVisible);
  st.drawnSide = vis.map((l) => l.id);
  if (!vis.length) return;
  let [x0, x1, z0, z1] = bounds(vis, "x");
  const pad = 2;
  x0 -= pad; x1 += pad; z0 -= pad; z1 += pad;
  const vp = makeViewport(w, h, x0, x1, z0, z1, 20);
  drawGrid(ctx, vp, w, h, x0, x1, z0, z1, 5, th.line);
  // +y layers drawn last, so they sit on top (view from +y toward -y, x forward to the right, z up)
  const order = [...vis].sort((a, b) => a.y_from + a.y_to - (b.y_from + b.y_to) || b.area_mm2 - a.area_mm2);
  for (const l of order) {
    ctx.save();
    ctx.beginPath();
    for (const r of l.rings) {
      tracePath(ctx, vp, r.outer);
      for (const hRing of r.holes) tracePath(ctx, vp, hRing);
    }
    if (l.kind === "void") {
      ctx.fillStyle = hatch(ctx, colour(l, 0.9));
      ctx.fill("evenodd");
      ctx.setLineDash([4, 3]);
    } else {
      ctx.fillStyle = colour(l, l.kind === "plate" ? 0.22 : 0.55);
      ctx.fill("evenodd");
    }
    ctx.strokeStyle = l.id === st.sel ? th.ink : colour(l, 0.95, -8);
    ctx.lineWidth = l.id === st.sel ? 2.6 : 1.2;
    ctx.stroke();
    ctx.restore();
  }
  // outline pass: every visible layer stays readable under the ones stacked above it; the selection last
  for (const l of [...order.filter((m) => m.id !== st.sel), ...order.filter((m) => m.id === st.sel)]) {
    ctx.save();
    ctx.beginPath();
    for (const r of l.rings) {
      tracePath(ctx, vp, r.outer);
      for (const hRing of r.holes) tracePath(ctx, vp, hRing);
    }
    if (l.kind === "void") ctx.setLineDash([4, 3]);
    ctx.strokeStyle = l.id === st.sel ? th.ink : colour(l, 0.95, 6);
    ctx.lineWidth = l.id === st.sel ? 2.6 : 1.0;
    ctx.stroke();
    ctx.restore();
  }
  if (st.showFaces && v.faces.length) {
    const parts = new Set(vis.map((l) => l.part));
    ctx.save();
    ctx.setLineDash([2, 3]);
    ctx.lineWidth = 0.9;
    for (const f of v.faces) {
      if (!parts.has(f.part)) continue;
      ctx.strokeStyle = th.muted;
      ctx.beginPath();
      for (const r of f.rings) {
        tracePath(ctx, vp, r.outer);
        for (const hRing of r.holes) tracePath(ctx, vp, hRing);
      }
      ctx.stroke();
    }
    ctx.restore();
  }
  const visIds = new Set(vis.map((l) => l.id));
  st.drawnContacts = [];
  if (st.showContacts) {
    ctx.save();
    ctx.font = "11px ui-monospace, monospace";
    for (const c of v.contact_summary) {
      const carried = c.carried_by.filter(([a, b]) => visIds.has(a) && visIds.has(b));
      if (!carried.length) continue;
      st.drawnContacts.push(c.groups.join("-"));
      const [px, pz] = c.point_B;
      const sx = vp.toX(px), sy = vp.toY(pz);
      ctx.strokeStyle = th.ink;
      ctx.fillStyle = c.contact ? th.bad : th.muted;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.arc(sx, sy, 5, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      const ys = c.y_intervals.map(([a, b]) => `${fmt(a)}..${fmt(b)}`).join(", ");
      const txt = `${c.groups.join("–")}: y ${ys} (${c.y_width_mm.toFixed(2)} mm), gap ${c.least_gap_mm.toFixed(3)}`;
      ctx.fillStyle = th.ink;
      ctx.textBaseline = "middle";
      const tx = sx + 9 + ctx.measureText(txt).width > w ? sx - 9 - ctx.measureText(txt).width : sx + 9;
      ctx.fillText(txt, tx, sy - 10);
      const sideA = compactLayers(carried.map(([a]) => a));
      const sideB = compactLayers(carried.map(([, b]) => b));
      ctx.save();
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillStyle = th.muted;
      let txt2 = `${sideA}  ×  ${sideB}`;
      while (txt2.length > 20 && ctx.measureText(txt2).width > w - 16) txt2 = txt2.slice(0, -2);
      const tx2 = Math.max(6, Math.min(tx, w - 8 - ctx.measureText(txt2).width));
      ctx.fillStyle = th.bg;
      ctx.globalAlpha = 0.85;
      ctx.fillRect(tx2 - 2, sy + 6, ctx.measureText(txt2).width + 4, 13);
      ctx.globalAlpha = 1;
      ctx.fillStyle = th.ink;
      ctx.fillText(txt2, tx2, sy + 4 + 10);
      ctx.restore();
    }
    // pivot bearings: a cross at each pin centre that bears in a visible layer
    for (const b of v.contacts.filter((c) => c.kind === "pivot bearing")) {
      if (!visIds.has(b.a) || !visIds.has(b.b)) continue;
      const sx = vp.toX(b.centre_B[0]), sy = vp.toY(b.centre_B[1]);
      ctx.strokeStyle = th.ink;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(sx - 4, sy); ctx.lineTo(sx + 4, sy);
      ctx.moveTo(sx, sy - 4); ctx.lineTo(sx, sy + 4);
      ctx.stroke();
    }
    ctx.restore();
  }
  // 5 mm scale bar
  ctx.save();
  ctx.strokeStyle = th.ink;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(14, h - 12);
  ctx.lineTo(14 + 5 * vp.scale, h - 12);
  ctx.stroke();
  ctx.fillStyle = th.ink;
  ctx.font = "10.5px ui-monospace, monospace";
  ctx.fillText("5 mm", 18 + 5 * vp.scale, h - 8);
  ctx.restore();
}

// ------------------------------------------------------------------ stack view (y, z)
function renderStack() {
  const cv = st.els.stack;
  const th = getTheme();
  const { ctx, w, h } = prepCanvas(cv);
  const v = view();
  const vis = v.layers.filter(isVisible);
  st.drawnStack = vis.map((l) => l.id);
  if (!vis.length) return;
  let [y0, y1, z0, z1] = bounds(vis, "y");
  y0 -= 1; y1 += 1; z0 -= 3; z1 += 3;
  // y is stretched: the stack is 10-26 mm wide and 50-70 mm tall, so y gets its own scale
  const padL = 34, padR = 10, padT = 22, padB = 64;
  const sy = (w - padL - padR) / (y1 - y0);
  const sz = (h - padT - padB) / (z1 - z0);
  const X = (y) => padL + (y - y0) * sy;
  const Z = (z) => h - padB - (z - z0) * sz;
  ctx.save();
  ctx.strokeStyle = th.line;
  ctx.lineWidth = 0.6;
  ctx.font = "10px ui-monospace, monospace";
  ctx.fillStyle = th.muted;
  for (let z = Math.ceil(z0 / 10) * 10; z <= z1; z += 10) {
    ctx.beginPath(); ctx.moveTo(padL, Z(z)); ctx.lineTo(w - padR, Z(z)); ctx.stroke();
    ctx.fillText(`z${z}`, 2, Z(z) + 3);
  }
  ctx.restore();
  const order = [...vis].sort((a, b) => (b.extent.z[1] - b.extent.z[0]) * b.thickness - (a.extent.z[1] - a.extent.z[0]) * a.thickness);
  for (const l of order) {
    const rx = X(l.y_from), rw = Math.max(1, (l.y_to - l.y_from) * sy);
    const ry = Z(l.extent.z[1]), rh = (l.extent.z[1] - l.extent.z[0]) * sz;
    ctx.save();
    ctx.fillStyle = l.kind === "void" ? hatch(ctx, colour(l, 0.9)) : colour(l, l.kind === "plate" ? 0.28 : 0.6);
    ctx.fillRect(rx, ry, rw, rh);
    if (l.kind === "void") ctx.setLineDash([4, 3]);
    ctx.strokeStyle = l.id === st.sel ? th.ink : colour(l, 1, -8);
    ctx.lineWidth = l.id === st.sel ? 2.4 : 1;
    ctx.strokeRect(rx, ry, rw, rh);
    if (rw > 26 && l.kind !== "void") {
      ctx.fillStyle = th.ink;
      ctx.font = "10px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText(l.thickness.toFixed(2), rx + rw / 2, Math.min(ry + rh - 3, ry + 11));
    }
    ctx.restore();
  }
  // y ruler: every layer boundary, labels staggered on two rows
  const ys = [...new Set(vis.flatMap((l) => [l.y_from, l.y_to]))].sort((a, b) => a - b);
  ctx.save();
  ctx.strokeStyle = th.muted;
  ctx.fillStyle = th.ink;
  ctx.font = "10px ui-monospace, monospace";
  ctx.textAlign = "center";
  const rowEnd = [-1e9, -1e9, -1e9, -1e9];
  for (const y of ys) {
    const t = y.toFixed(2), tw = ctx.measureText(t).width, x = X(y);
    let row = rowEnd.findIndex((e) => e < x - tw / 2 - 3);
    if (row < 0) row = rowEnd.indexOf(Math.min(...rowEnd));
    rowEnd[row] = x + tw / 2;
    ctx.beginPath(); ctx.moveTo(x, h - padB + 2); ctx.lineTo(x, h - padB + 6 + row * 11); ctx.stroke();
    ctx.fillText(t, x, h - padB + 15 + row * 11);
  }
  ctx.fillStyle = th.muted;
  ctx.textAlign = "right";
  ctx.fillText("y (mm) →  +y = LeftCam side", w - padR, h - 4);
  ctx.restore();
  // contacts: bracket over the y width that carries each one, at the contact's z
  if (st.showContacts) {
    const visIds = new Set(vis.map((l) => l.id));
    ctx.save();
    for (const c of v.contact_summary) {
      if (!c.carried_by.some(([a, b]) => visIds.has(a) && visIds.has(b))) continue;
      const zc = Z(c.point_B[1]);
      ctx.strokeStyle = c.contact ? th.bad : th.muted;
      ctx.lineWidth = 3;
      for (const [a, b] of c.y_intervals) {
        ctx.beginPath(); ctx.moveTo(X(a), zc); ctx.lineTo(X(b), zc); ctx.stroke();
      }
      ctx.font = "10.5px ui-monospace, monospace";
      const lab = `${c.groups.join("–")} ${c.y_width_mm.toFixed(2)} mm`;
      const lx = X(c.y_intervals[0][0]);
      ctx.fillStyle = th.bg;
      ctx.fillRect(lx - 2, zc - 17, ctx.measureText(lab).width + 4, 13);
      ctx.fillStyle = th.ink;
      ctx.fillText(lab, lx, zc - 6);
    }
    ctx.restore();
  }
}

// ------------------------------------------------------------------ table, contacts, toolbar
function renderTable() {
  const v = view();
  const rows = v.layers
    .map((l) => {
      const cls = [l.id === st.sel ? "sel" : "", isVisible(l) ? "" : "off"].join(" ");
      const tip = `${l.outline}\nsource: ${l.source}\nprovenance: ${l.provenance}${l.note ? "\n" + l.note : ""}${l.exception ? "\n" + l.exception : ""}`;
      return `<tr class="${cls}" data-id="${l.id}" title="${tip.replace(/"/g, "&quot;")}">
        <td><input type="checkbox" data-act="vis" ${st.hidden.has(l.id) ? "" : "checked"}></td>
        <td><button type="button" data-act="solo">${st.solo === l.id ? "all" : "solo"}</button></td>
        <td><span class="ll-sw" style="background:${colour(l, 0.8)}"></span> ${l.label}${l.note ? " ⚠" : ""}</td>
        <td>${l.kind}</td>
        <td class="num">${fmt(l.y_from)}</td><td class="num">${fmt(l.y_to)}</td><td class="num">${l.thickness.toFixed(2)}</td>
        <td class="num">${l.extent.z[0].toFixed(2)}</td><td class="num">${l.extent.z[1].toFixed(2)}</td>
        <td class="num">${l.area_mm2.toFixed(1)}</td><td>${l.provenance}</td></tr>`;
    })
    .join("");
  st.els.table.innerHTML = `<table class="ll-table"><thead><tr><th>show</th><th></th><th>layer</th><th>kind</th>
    <th>y from</th><th>y to</th><th>t mm</th><th>z min</th><th>z max</th><th>area mm²</th><th>provenance</th></tr></thead>
    <tbody>${rows}</tbody></table>`;
}

function renderContacts() {
  const v = view();
  const parts = v.contact_summary
    .map((c) => {
      const by = c.carried_by.map(([a, b]) => `${shortName(a)} × ${shortName(b)}`).join("; ");
      const ys = c.y_intervals.map(([a, b]) => `${fmt(a)}..${fmt(b)}`).join(", ");
      const ov = c.overlap_area_mm2 > 0 ? `, outlines overlap ${c.overlap_area_mm2} mm² (${c.penetration_mm} mm deep)` : "";
      return `<li><b>${c.groups.join(" – ")}</b> at B(${c.point_B[0].toFixed(2)}, ${c.point_B[1].toFixed(2)}): carried by ${by};
        y ${ys} = <b>${c.y_width_mm.toFixed(2)} mm</b>; least gap ${c.least_gap_mm.toFixed(3)} mm${ov} <span class="muted">(${c.provenance})</span></li>`;
    })
    .join("");
  const bearings = v.contacts
    .filter((c) => c.kind === "pivot bearing")
    .map((b) => {
      const ys = b.y_intervals.map(([a, c]) => `${fmt(a)}..${fmt(c)}`).join(", ");
      const cut = b.voids_cut.length ? ` (minus ${b.voids_cut.join(", ")})` : "";
      return `<li>${b.pin_role}: ${shortName(b.b)} in ${shortName(b.a)}: y ${ys} = ${b.y_width_mm.toFixed(2)} mm${cut}, radial clearance ${b.radial_clearance_mm.toFixed(3)} mm${b.note ? " — " + b.note : ""}</li>`;
    })
    .join("");
  const cuts = v.local_cuts
    .map((c) => `<li>${c.part}: ${c.what}, y ${c.y_band.map((y) => fmt(y)).join("..")} at B(${c.at_B.map((x) => x.toFixed(2)).join(", ")})</li>`)
    .join("");
  const notes = [v.missing_vs_spec, v.not_in_spec].filter(Boolean).map((t) => `<li>${t}</li>`).join("");
  const warn = v.layers.filter((l) => l.note).map((l) => `<li>⚠ ${l.label}: ${l.note}</li>`).join("");
  st.els.contacts.innerHTML = `<h4>Which layer carries which contact</h4><ul>${parts}</ul>
    <h4>Pivot and screw bearings (y length in each layer)</h4><ul>${bearings}</ul>
    ${cuts ? `<h4>Local cuts without a y face</h4><ul>${cuts}</ul>` : ""}
    <h4>Notes</h4><ul>${notes}${warn}<li>${st.data.provenance_note}</li></ul>`;
}

function renderBar() {
  const v = view();
  const badge = st.src === "cad" ? `<span class="ll-badge cad">CAD geometry · nominal</span>` : `<span class="ll-badge">spec · NOT BUILT · not validated</span>`;
  st.els.status.innerHTML = `${badge} <span class="muted">${v.label}. Pose: ${v.pose}</span>`;
}

function renderAllLayers() {
  if (!st.data || st.mode !== "layers") return;
  renderBar();
  renderSide();
  renderStack();
  renderTable();
  renderContacts();
  window.__latchLayers.state = {
    src: st.src, solo: st.solo, hidden: [...st.hidden], sel: st.sel,
    drawnSide: st.drawnSide, drawnStack: st.drawnStack, drawnContacts: st.drawnContacts,
  };
}

function setMode(m) {
  st.mode = m;
  const card = st.els.card;
  card.classList.toggle("ll-zoom", m === "layers");
  card.parentElement.classList.toggle("ll-host", m === "layers");
  st.els.btnMotion.classList.toggle("on", m === "motion");
  st.els.btnLayers.classList.toggle("on", m === "layers");
  if (m === "layers") requestAnimationFrame(renderAllLayers);
  else window.dispatchEvent(new Event("resize"));
}

function build(card) {
  const head = card.querySelector(".card-head");
  const tog = document.createElement("div");
  tog.className = "ll-toggle";
  tog.innerHTML = `<button type="button" data-m="motion" class="on" title="latch simulation over the cycle">Motion</button><button type="button" data-m="layers" title="the parts as y-layers (2.5D stacks)">Layers</button>`;
  head.insertBefore(tog, head.querySelector(".muted"));
  const root = document.createElement("div");
  root.className = "ll-root";
  root.innerHTML = `
    <div class="ll-bar">
      <label>Source <select data-ctl="src"><option value="cad">CAD as built</option><option value="spec">v3 spec (not built)</option></select></label>
      <label><input type="checkbox" data-ctl="contacts" checked> contacts</label>
      <label><input type="checkbox" data-ctl="voids" checked> voids (slots, counterbores)</label>
      <label><input type="checkbox" data-ctl="faces"> every y face (dashed)</label>
      <button type="button" data-ctl="all">show all</button>
      <span data-ctl="status"></span>
    </div>
    <div class="ll-view"><canvas data-cv="side"></canvas><span class="ll-cap">Side view (x, z), frame B, from +y. Visible layers, +y on top.</span></div>
    <div class="ll-view"><canvas data-cv="stack"></canvas><span class="ll-cap">Stack along y (y, z extent of each layer; y scale stretched)</span></div>
    <div class="ll-tablewrap" data-ctl="table"></div>
    <div class="ll-contacts" data-ctl="contacts-list"></div>`;
  card.appendChild(root);
  st.els = {
    card, root,
    btnMotion: tog.querySelector('[data-m="motion"]'),
    btnLayers: tog.querySelector('[data-m="layers"]'),
    side: root.querySelector('[data-cv="side"]'),
    stack: root.querySelector('[data-cv="stack"]'),
    table: root.querySelector('[data-ctl="table"]'),
    contacts: root.querySelector('[data-ctl="contacts-list"]'),
    status: root.querySelector('[data-ctl="status"]'),
    src: root.querySelector('[data-ctl="src"]'),
  };
  tog.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (b) setMode(b.dataset.m);
  });
  st.els.src.addEventListener("change", () => api.setSource(st.els.src.value));
  root.querySelector('[data-ctl="contacts"]').addEventListener("change", (e) => { st.showContacts = e.target.checked; renderAllLayers(); });
  root.querySelector('[data-ctl="voids"]').addEventListener("change", (e) => { st.showVoids = e.target.checked; renderAllLayers(); });
  root.querySelector('[data-ctl="faces"]').addEventListener("change", (e) => { st.showFaces = e.target.checked; renderAllLayers(); });
  root.querySelector('[data-ctl="all"]').addEventListener("click", () => api.showAll());
  st.els.table.addEventListener("click", (e) => {
    const tr = e.target.closest("tr[data-id]");
    if (!tr) return;
    const id = tr.dataset.id;
    const act = e.target.dataset.act;
    if (act === "vis") (e.target.checked ? api.show(id) : api.hide(id));
    else if (act === "solo") api.solo(st.solo === id ? null : id);
    else api.select(st.sel === id ? null : id);
  });
  observeCanvas(st.els.side, renderAllLayers);
  observeCanvas(st.els.stack, renderAllLayers);
}

const api = {
  ready: false,
  state: null,
  setMode,
  setSource(s) { st.src = s; st.hidden.clear(); st.solo = null; st.sel = null; st.els.src.value = s; renderAllLayers(); },
  solo(id) { st.solo = id; renderAllLayers(); },
  hide(id) { st.hidden.add(id); renderAllLayers(); },
  show(id) { st.hidden.delete(id); renderAllLayers(); },
  showAll() { st.hidden.clear(); st.solo = null; renderAllLayers(); },
  select(id) { st.sel = id; renderAllLayers(); },
  layers() { return view().layers.map((l) => ({ id: l.id, label: l.label, y_from: l.y_from, y_to: l.y_to, z: l.extent.z, kind: l.kind })); },
};

export async function initLatchLayers() {
  window.__latchLayers = api;
  const card = document.getElementById("cv-latch-xz")?.closest(".card");
  if (!card) return;
  if (!document.querySelector('link[href="/web/panels/latch_layers.css"]')) {
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = "/web/panels/latch_layers.css";
    document.head.appendChild(link);
  }
  build(card);
  try {
    const r = await fetch(DATA_URL);
    st.data = await r.json();
  } catch (err) {
    st.els.status.textContent = `layer data missing (${DATA_URL}): run python -m px2_twin.web.latch_layers`;
    return;
  }
  const q = new URLSearchParams(location.search);
  if (q.get("src")) st.src = q.get("src");
  st.els.src.value = st.src;
  if (q.get("solo")) st.solo = q.get("solo");
  api.ready = true;
  if (q.get("latch") === "layers") setMode("layers");
}
