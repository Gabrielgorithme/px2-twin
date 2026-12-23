// Overlay framework. An overlay is a toggle with:
//   key, label, available(ctx) -> { ok, reason }, update(ctx, api)
// `api` gives it a THREE.Group to fill (cleared before every update) and addLabel(pos, text, cls).
// Overlays draw only what the contract frame carries (sim output) or what the CAD mesh gives.
// An overlay with no data source stays in the list, disabled, with the reason as tooltip.
import * as THREE from "three";
import { auditBadge } from "./cycle.js";
import { perf } from "./perf.js";

const PROV_CLASS = { assumed: "prov-assumed", simulated: "prov-simulated", measured: "prov-measured" };

export function forceLabel(f) {
  const b = f.basis && f.basis !== "sim" && f.basis !== "derived" ? ` <span class="muted">${f.basis}</span>` : "";
  return `${f.key}${f.on ? ` <span class="muted">on ${f.on}</span>` : ""}: ${Number(f.N).toFixed(1)} N ${provChip(f.prov)}${b}`;
}

export function provChip(prov) {
  const p = prov || "assumed";
  return `<span class="prov ${PROV_CLASS[p] || "prov-assumed"}">${p}</span>`;
}

// PERF-2: an overlay definition may also carry
//   sync(ctx, api)   updates pooled objects in place at every step (force arrows): api.arrow(i, pool) returns the
//                    i-th pooled arrow (made once), api.place(parent, list) sets a parent's children to exactly `list`
//                    (pooled objects left out are detached, kept for later, never disposed); labels are pooled too.
//   signature(ctx)   a string; `update` runs again only when it changes (grid, axes, scale bar: static).
// A definition with neither is rebuilt at every update, as before PERF-2. `legacy = true` forces that old rebuild
// for every overlay (the same-run parity and timing check in ws_v/a/perf2_check.js).
export class OverlayRegistry {
  constructor(scene, labelLayer) {
    this.scene = scene;
    this.labelLayer = labelLayer;
    this.defs = [];
    this.state = {};
    this.groups = {};
    this.labels = []; // the labels on screen now: { el, pos, key }, read by positionLabels
    this.lastCtx = null;
    this.onChange = () => {};
    this.legacy = false;
    this.builds = {}; // key -> number of `update` (re)builds, for the checks
    this._lpool = {}; // key -> { items: [{ el, pos, html, cls, want }], used, built }
    this._apool = {}; // key -> pool name -> [arrow groups]
    this._mode = {}; // key -> "update" | "sync": what filled the group last
    this._sig = {}; // key -> signature of the last `update` build
    this.asked = {}; // key -> the last state anybody asked for; the page's startup (setEnabled's opts) does not count
    this.held = new Set(); // TWIN-GAB4: keys held off against their followsMode (holdOff)
  }

  register(def) {
    const g = new THREE.Group();
    g.name = `overlay:${def.key}`;
    g.visible = false;
    this.scene.add(g);
    this.groups[def.key] = g;
    this.state[def.key] = { enabled: !!def.defaultOn, ok: false, reason: "" };
    this._lpool[def.key] = { items: [], used: 0, built: 0 };
    this._apool[def.key] = {};
    this.defs.push(def);
  }

  // LIMB-DRAW-OFF: opts.startup: the page applies its saved settings (ws_v/a/va_look.js), nobody asked for this now
  setEnabled(key, on, opts = null) {
    if (!(key in this.state)) return;
    if (!opts?.startup) this.asked[key] = !!on;
    const changed = this.state[key].enabled !== !!on;
    this.state[key].enabled = !!on;
    // TWIN-GAB4 (Gabriel 12-11): an overlay with `followsMode: k` is set to k's new state whenever k changes (a view
    // mode change). A user toggle of the follower itself is kept until k's next change.
    if (changed) for (const d of this.defs) if (d.followsMode === key && !this.held.has(d.key)) this.state[d.key].enabled = !!on;
    this.held.delete(key); // an explicit toggle of a held overlay is the user's choice: the hold ends
    if (this.lastCtx) this.update(this.lastCtx);
    this.onChange();
  }

  // TWIN-GAB4: hold an overlay off whatever its followsMode does (?femesh=0, and the FE / perf self-check pages, whose
  // budgets and pixel probes measure the FE colours alone; the mesh's own cost is VIEW-MESH's check). An explicit
  // setEnabled of the held key ends the hold.
  holdOff(key) {
    if (!(key in this.state)) return;
    this.state[key].enabled = false;
    this.held.add(key);
    if (this.lastCtx) this.update(this.lastCtx);
    this.onChange();
  }

  enabledKeys() {
    return this.defs.filter((d) => this.state[d.key].enabled && this.state[d.key].ok).map((d) => d.key);
  }

  materialsCreated() {
    return arrowMaterialsCreated();
  }

  // Empties a group. Objects built by an `update` are disposed as before; pooled ones (userData.pooled) are kept.
  _clear(g) {
    const keep = [];
    while (g.children.length) {
      const c = g.children.pop();
      c.parent = null;
      c.traverse?.((o) => {
        if (o.userData?.pooled) return;
        o.geometry?.dispose?.();
        if (o.userData?.ownMaterial) o.material?.dispose?.();
      });
      if (c.userData?.pooled) keep.push(c);
    }
    return keep;
  }

  update(ctx) {
    this.lastCtx = ctx;
    const shown = [];
    for (const d of this.defs) {
      const st = this.state[d.key];
      const av = d.available(ctx);
      st.ok = av.ok;
      st.reason = av.reason || "";
      const g = this.groups[d.key];
      const lp = this._lpool[d.key];
      const on = st.enabled && st.ok;
      const mode = d.sync && !this.legacy ? "sync" : "update";
      const sig = d.signature && !this.legacy ? d.signature(ctx) : null;
      if (this._mode[d.key] && this._mode[d.key] !== mode) {
        this._clear(g); // switching between the old rebuild and the pool: start from an empty group
        this._sig[d.key] = undefined;
      }
      g.visible = on;
      let changed = false;
      if (!on) {
        if (mode === "update" && sig === null) {
          this._clear(g); // as before PERF-2: an overlay that is off holds nothing
          this._sig[d.key] = undefined;
        }
        lp.used = 0;
      } else if (mode === "sync") {
        lp.used = 0;
        const g0 = UNIT_GEOMS_MADE;
        const m0 = ARROW_MATS.size;
        d.sync(ctx, this._api(d.key, g));
        this._mode[d.key] = "sync";
        changed = true;
        if (perf.on) {
          // pooled: count what this step created (0 after warm-up), not what the group holds
          perf.count("overlay:geometries", UNIT_GEOMS_MADE - g0);
          perf.count("overlay:materials", ARROW_MATS.size - m0);
        }
      } else if (sig === null || sig !== this._sig[d.key] || this._mode[d.key] !== "update") {
        this._clear(g);
        lp.used = 0;
        if (this.legacy) this._dropLabels(d.key); // the old code made new label elements at every update
        d.update(ctx, this._api(d.key, g));
        this.builds[d.key] = (this.builds[d.key] || 0) + 1;
        this._sig[d.key] = sig;
        this._mode[d.key] = "update";
        changed = true;
      }
      else {
        // static and unchanged: its objects stay as they are, its labels are shown again as built
        lp.used = lp.built;
        for (let i = 0; i < lp.used; i++) this._showLabel(lp.items[i]);
      }
      if (on && mode === "update") lp.built = lp.used;
      this._hideUnusedLabels(d.key);
      for (let i = 0; i < lp.used; i++) shown.push(lp.items[i]);
      if (changed) {
        // TWIN-11: world matrices of the new objects now, not at the next render, so a pick, a hover or a
        // localToWorld between two frames sees the arrows where they are drawn
        g.updateMatrixWorld(true);
        if (perf.on && mode === "update") {
          const geoms = new Set();
          const mats = new Set();
          g.traverse((o) => {
            if (o.geometry) geoms.add(o.geometry);
            if (o.material) {
              if (Array.isArray(o.material)) o.material.forEach((m) => mats.add(m));
              else mats.add(o.material);
            }
          });
          perf.count("overlay:geometries", geoms.size);
          perf.count("overlay:materials", mats.size);
        }
      }
      if (d.onToggle) d.onToggle(on, ctx);
    }
    this.labels = shown;
  }

  _api(key, g) {
    const pools = this._apool[key];
    return {
      group: g,
      addLabel: (pos, html, cls = "") => this.addLabel(key, pos, html, cls),
      // the i-th pooled arrow of pool `name`, made on first use (shared unit geometries, cached materials)
      arrow: (i, name = "main") => {
        const p = (pools[name] ||= []);
        while (p.length <= i) p.push(pooledArrow());
        return p[i];
      },
      // a pooled plain object (e.g. a sub-group), made once by `make`
      keep: (name, make) => {
        const p = (pools[`keep:${name}`] ||= []);
        if (!p.length) {
          const o = make();
          o.userData.pooled = true;
          p.push(o);
        }
        return p[0];
      },
      place: setChildren,
    };
  }

  // A label of overlay `key`: the next pooled element, written only where its text or class changed.
  addLabel(key, pos, html, cls) {
    const lp = this._lpool[key];
    const fullCls = `ov-label ${cls}`;
    let it = lp.items[lp.used];
    if (!it) {
      if (perf.on) perf.count("overlay:labels");
      const el = document.createElement("div");
      el.dataset.overlay = key;
      this.labelLayer.appendChild(el);
      it = { el, pos: new THREE.Vector3(), html: null, cls: null, want: null, key };
      lp.items.push(it);
    }
    lp.used++;
    it.want = fullCls;
    this._showLabel(it);
    if (it.html !== html) {
      it.el.innerHTML = html;
      it.html = html;
    }
    it.pos.set(pos[0], pos[1], pos[2]);
  }

  _showLabel(it) {
    if (it.cls === it.want) return;
    it.el.className = it.want;
    it.cls = it.want;
    it.el.style.display = ""; // positionLabels hides it again if it is behind the camera
  }

  // Pooled labels beyond the ones used: hidden, and out of every `.ov-label` query (class ov-pool), not removed.
  _hideUnusedLabels(key) {
    const lp = this._lpool[key];
    for (let i = lp.used; i < lp.items.length; i++) {
      const it = lp.items[i];
      if (it.cls === "ov-pool") continue;
      it.el.className = "ov-pool";
      it.cls = "ov-pool";
      it.el.style.display = "none";
    }
  }

  _dropLabels(key) {
    const lp = this._lpool[key];
    lp.items.forEach((it) => it.el.remove());
    lp.items = [];
    lp.used = 0;
  }

  positionLabels(camera, width, height) {
    const v = new THREE.Vector3();
    for (const l of this.labels) {
      v.copy(l.pos).project(camera);
      const vis = v.z < 1 && v.z > -1;
      l.el.style.display = vis ? "" : "none";
      l.el.style.transform = `translate(${((v.x + 1) / 2) * width}px, ${((1 - v.y) / 2) * height}px)`;
    }
  }
}

// Sets `parent`'s children to exactly `list`, in that order. Objects left out are detached, not disposed.
function setChildren(parent, list) {
  const ch = parent.children;
  let same = ch.length === list.length;
  for (let i = 0; same && i < list.length; i++) same = ch[i] === list[i];
  if (same) return;
  const keep = new Set(list);
  for (const c of ch) if (!keep.has(c)) c.parent = null;
  ch.length = 0;
  for (const o of list) {
    if (o.parent && o.parent !== parent) o.parent.remove(o);
    o.parent = parent;
    ch.push(o);
  }
}

function lineFrom(pts, color, width = 1, dashed = false) {
  const g = new THREE.BufferGeometry().setFromPoints(pts.map((p) => new THREE.Vector3(...p)));
  if (!dashed) return new THREE.Line(g, new THREE.LineBasicMaterial({ color, linewidth: width, depthTest: false }));
  const l = new THREE.Line(g, new THREE.LineDashedMaterial({ color, dashSize: 3, gapSize: 2.5, depthTest: false }));
  l.computeLineDistances();
  l.userData.dashed = true;
  return l;
}

// The scale bar must be readable on both backgrounds (looks.js: 0x15181c and 0xf4f5f7).
export const SCALE_BAR_COLOR = { realistic: 0xffffff };

function dot(pos, color, r = 1.2) {
  const m = new THREE.Mesh(
    new THREE.SphereGeometry(r, 16, 12),
    new THREE.MeshBasicMaterial({ color, depthTest: false })
  );
  m.position.set(...pos);
  m.renderOrder = 10;
  return m;
}

// Force arrows (TWIN-2). One global scale in mm per N for every arrow and the legend arrow.
export const FORCE_SCALES = [0.005, 0.01, 0.02, 0.05, 0.1]; // mm/N
// cad_baseline: 2827 N slot normal at the end of draw -> 57 mm; 6184 N peak in latch.close -> 124 mm
export const DEFAULT_FORCE_SCALE = 0.02;
export const MIN_ARROW_MM = 0.05; // shorter arrows are not drawn (a 0 N friction, say)
// Colour by the body the force acts on (`on` in contract v1). Not-sim values: amber, see below.
export const FORCE_COLOURS = {
  carriage: 0xff453a, cam_left: 0x0a84ff, cam_right: 0x0a84ff, nut: 0xffd60a, sear: 0xff9f0a,
  trigger: 0xbf5af2, lever: 0x30d158, midarm: 0x64d2ff, limb_tip_left: 0x5ac8fa, limb_tip_right: 0x5ac8fa,
};
export const FORCE_COLOUR_OTHER = 0xff2d55;
export const NOT_SIM_COLOUR = 0xf5a524; // amber: mirrored / held / adapter (assumed), as the dashed lines

// TWIN-10: force families, each with its own toggle (one scale for all). First match on the force id wins.
export const FORCE_FAMILIES = [
  { key: "string", label: "String and cable tensions", re: /^(string|cable)_tension_/ },
  { key: "tip", label: "Limb-tip loads (tip on limb)", re: /^tip_on_limb_/ },
  { key: "axle", label: "Axle loads (cam on its pin, strings on the axle)", re: /^(pin_load|strings_on_axle)_/ },
  { key: "hook_nut", label: "Hook and nut loads (string on hooks, string on nut)", re: /^string_on_(hooks|nut)$|^string on hook/ },
  { key: "latch", label: "Latch contacts (nut-sear, sear-trigger)", re: /^(nut_sear|sear_trigger)$|^N (nut-sear|sear-trigger)/ },
  { key: "slot", label: "Slot normals and friction (carriage pins)", re: /_pin_slot_(normal|friction)$/ },
  { key: "midarm", label: "Midarm force", re: /^midarm_on_carriage$/ },
  { key: "hand", label: "Hand on the lever", re: /^hand_on_lever$/ },
  { key: "finger", label: "Trigger finger", re: /^trigger_finger$/ },
];
export const OTHER_FAMILY = { key: "other", label: "Other forces" };
const _fdir = new THREE.Vector3();
function nearForces(frame) {
  const m = {};
  for (const f of frame.forces) m[f.key] = f;
  return m;
}
export function familyOf(key) {
  return (FORCE_FAMILIES.find((f) => f.re.test(key)) || OTHER_FAMILY).key;
}

// Legend value: the 1-2-5 round force whose arrow is closest to 40 mm at this scale.
export function legendFor(scale) {
  let best = null;
  for (let e = 0; e <= 5; e++) for (const m of [1, 2, 5]) {
    const N = m * 10 ** e;
    const d = Math.abs(Math.log(N * scale / 40));
    if (!best || d < best.d) best = { N, d };
  }
  return { N: best.N, length_mm: best.N * scale };
}

// A 3D arrow: cylinder shaft + cone head along `dir`, total length `len` mm from `origin`.
// Before PERF-2 every step built these with their own geometries and material; the force overlay now uses
// pooledArrow() + setArrow() below (same shape, same material parameters). forceArrow stays for the legacy path.
export function forceArrow(origin, dir, len, color, opacity = 1) {
  const g = new THREE.Group();
  const head = Math.min(len, Math.min(8, Math.max(1.5, len * 0.25)));
  const shaft = len - head;
  const mat = new THREE.MeshStandardMaterial({
    color, emissive: color, emissiveIntensity: 0.35, roughness: 0.5, metalness: 0,
    depthTest: false, transparent: opacity < 1, opacity,
  });
  const parts = [];
  if (shaft > 1e-6) {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, shaft, 20), mat);
    m.position.y = shaft / 2;
    parts.push(m);
  }
  const c = new THREE.Mesh(new THREE.ConeGeometry(1.8, head, 28), mat);
  c.position.y = shaft + head / 2;
  parts.push(c);
  parts.forEach((m) => {
    m.renderOrder = 11;
    m.userData.ownMaterial = m === parts[0];
    g.add(m);
  });
  g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...dir).normalize());
  g.position.set(...origin);
  g.userData.length_mm = shaft + head;
  return g;
}

// PERF-2: two unit geometries shared by every pooled arrow (same segment counts as forceArrow), scaled per arrow:
// shaft radius 0.7, head radius 1.8, heights from the same head-length rule.
let UNIT_SHAFT = null;
let UNIT_HEAD = null;
let UNIT_GEOMS_MADE = 0;
const ARROW_MATS = new Map(); // `${colour}|${opacity}` -> MeshStandardMaterial, made once
const Y_UP = new THREE.Vector3(0, 1, 0);
const _dir = new THREE.Vector3();

export function arrowMaterialsCreated() {
  return ARROW_MATS.size;
}

function arrowMaterial(color, opacity) {
  const k = `${color}|${opacity}`;
  let m = ARROW_MATS.get(k);
  if (!m) {
    m = new THREE.MeshStandardMaterial({
      color, emissive: color, emissiveIntensity: 0.35, roughness: 0.5, metalness: 0,
      depthTest: false, transparent: opacity < 1, opacity,
    });
    m.userData.shared = true;
    ARROW_MATS.set(k, m);
  }
  return m;
}

// An arrow group (shaft, head) on the shared geometries; shown and shaped by setArrow.
export function pooledArrow() {
  if (!UNIT_SHAFT) {
    UNIT_SHAFT = new THREE.CylinderGeometry(1, 1, 1, 20);
    UNIT_HEAD = new THREE.ConeGeometry(1, 1, 28);
    UNIT_GEOMS_MADE += 2;
  }
  const g = new THREE.Group();
  const mat = arrowMaterial(0xffffff, 1);
  const shaft = new THREE.Mesh(UNIT_SHAFT, mat);
  const head = new THREE.Mesh(UNIT_HEAD, mat);
  for (const m of [shaft, head]) {
    m.renderOrder = 11;
    m.userData.pooled = true;
  }
  g.userData.pooled = true;
  g.add(shaft, head);
  g._px2parts = { shaft, head };
  return g;
}

// Gives a pooled arrow the shape forceArrow(origin, dir, len, color, opacity) has. dir: array or Vector3.
// userData is reset to { pooled, length_mm } (callers add their keys after), as a fresh forceArrow's.
export function setArrow(g, origin, dir, len, color, opacity = 1) {
  const { shaft, head } = g._px2parts;
  const hl = Math.min(len, Math.min(8, Math.max(1.5, len * 0.25)));
  const sl = len - hl;
  const mat = arrowMaterial(color, opacity);
  if (sl > 1e-6) {
    shaft.scale.set(0.7, sl, 0.7);
    shaft.position.y = sl / 2;
    shaft.material = mat;
    setChildren(g, [shaft, head]);
  } else setChildren(g, [head]); // no shaft drawn, as forceArrow (a zero-height mesh would not invert for picking)
  head.scale.set(1.8, hl, 1.8);
  head.position.y = sl + hl / 2;
  head.material = mat;
  if (Array.isArray(dir)) _dir.set(dir[0], dir[1], dir[2]);
  else _dir.copy(dir);
  g.quaternion.setFromUnitVectors(Y_UP, _dir.normalize());
  g.position.set(origin[0], origin[1], origin[2]);
  g.userData = { pooled: true, length_mm: sl + hl };
  return g;
}

// Length of an arrow built above, read back from its meshes (shaft height + head height, scale included).
export function arrowLength(g) {
  return g.children.reduce((a, m) => a + (m.geometry?.parameters?.height || 0) * (m.scale?.y ?? 1), 0);
}

export function registerDefaultOverlays(reg) {
  reg.register({
    key: "frame",
    label: "Frame B axes, 10 mm grid, 50 mm scale",
    defaultOn: true,
    available: () => ({ ok: true }),
    // PERF-2: static; rebuilt only when what it reads changes (ground height, look: scale bar colour)
    signature: (ctx) => `${ctx.groundZ ?? -210}|${ctx.look}`,
    update: (ctx, api) => {
      const L = 50;
      const axes = [
        [[L, 0, 0], 0xe5484d, "+X fwd"],
        [[0, L, 0], 0x30a46c, "+Y"],
        [[0, 0, L], 0x3e63dd, "+Z up"],
      ];
      for (const [v, c, t] of axes) {
        const a = new THREE.ArrowHelper(new THREE.Vector3(...v).normalize(), new THREE.Vector3(0, 0, 0), L, c, 6, 3);
        a.renderOrder = 5;
        api.group.add(a);
        api.addLabel(v, t, "axis");
      }
      const grid = new THREE.GridHelper(400, 40, 0x6b7280, 0x9ca3af);
      grid.rotation.x = Math.PI / 2; // GridHelper is XZ; frame B ground is XY
      grid.position.set(-190, 0, ctx.groundZ ?? -210);
      grid.material.transparent = true;
      grid.material.opacity = 0.35;
      api.group.add(grid);
      const z = ctx.groundZ ?? -210;
      const col = SCALE_BAR_COLOR[ctx.look] ?? SCALE_BAR_COLOR.realistic;
      const bar = lineFrom([[-350, -110, z], [-300, -110, z]], col);
      bar.name = "scale-bar";
      api.group.add(bar);
      for (const x of [-350, -300]) api.group.add(lineFrom([[x, -113, z], [x, -107, z]], col)); // end ticks
      api.addLabel([-325, -110, z], "50 mm", "scale");
    },
  });

  reg.register({
    key: "contacts",
    label: "Contact points",
    available: (ctx) =>
      !ctx.frame
        ? { ok: false, reason: "no simulation frame at this time" }
        : ctx.frame.contacts?.length
          ? { ok: true }
          : { ok: false, reason: `no contact in ${ctx.frame.sim} sample ${ctx.frame.sample}` },
    update: (ctx, api) => {
      for (const c of (ctx.drawFrame || ctx.frame).contacts) {
        api.group.add(dot(c.at_B, 0xffd400, 1.0));
        const v = typeof c.N === "number" ? ` ${c.N.toFixed(0)} N` : "";
        api.addLabel(c.at_B, `${c.key}${v} ${provChip(c.prov)}`, "contact");
      }
    },
  });

  reg.register({
    key: "forces",
    label: "Force arrows (one scale, legend)",
    defaultOn: true,
    available: (ctx) =>
      !ctx.frame
        ? { ok: false, reason: "no simulation frame at this time" }
        : ctx.frame.forces?.length || ctx.extraForces?.length
          ? { ok: true }
          : { ok: false, reason: `no force with a point and a direction in ${ctx.frame.note || `${ctx.frame.sim} sample ${ctx.frame.sample}`}` },
    // Geometry from ctx.drawFrame (blended between samples while playing); values from
    // ctx.frame (the nearest payload sample). Labels only for the pinned or hovered arrow.
    update: (ctx, api) => {
      const scale = ctx.forceScale || DEFAULT_FORCE_SCALE;
      const df = ctx.drawFrame || ctx.frame;
      const near = Object.fromEntries(ctx.frame.forces.map((f) => [f.key, f]));
      const off = ctx.forceFamiliesOff || new Set();
      for (const f of df.forces) {
        if (off.has(familyOf(f.key))) continue;
        const n = near[f.key] || f;
        const drawN = f.drawN ?? f.N;
        const len = Math.abs(drawN) * scale;
        if (len < MIN_ARROW_MM) continue;
        const dir = new THREE.Vector3(...f.dir_B).normalize();
        if (drawN < 0) dir.negate();
        const simBasis = !n.basis || n.basis === "sim" || n.basis === "derived";
        const col = simBasis ? FORCE_COLOURS[n.on] ?? FORCE_COLOUR_OTHER : NOT_SIM_COLOUR;
        const a = forceArrow(f.at_B, dir.toArray(), len, col, simBasis ? 1 : 0.55);
        a.name = `force:${f.key}`;
        a.userData.forceKey = f.key;
        a.userData.N = drawN;
        a.userData.basis = n.basis || "sim";
        a.userData.colour = col;
        api.group.add(a);
        if (ctx.pinnedForce === f.key) {
          const tip = new THREE.Vector3(...f.at_B).addScaledVector(dir, len);
          api.addLabel(tip.toArray(), forceLabel(n), `force${simBasis ? "" : " derived"}`);
        }
      }
      // TWIN-10: arrows the frame's forces do not carry, same scale: the latch contact normals (contacts with a
      // point and a normal) and the arrows the viewer places for value-only forces (hand, finger: ctx.extraForces,
      // marked "placed by the viewer"). In their own sub-group so the frame-force count stays the frame's.
      const extra = new THREE.Group();
      extra.name = "force-extra";
      for (const x of ctx.extraForces || []) {
        if (off.has(x.family)) continue;
        const len = Math.abs(x.N) * scale;
        if (len < MIN_ARROW_MM) continue;
        const simBasis = !x.basis || x.basis === "sim" || x.basis === "derived";
        const col = x.placed ? NOT_SIM_COLOUR : simBasis ? FORCE_COLOURS[x.on] ?? FORCE_COLOUR_OTHER : NOT_SIM_COLOUR;
        const a = forceArrow(x.at_B, x.dir_B, len, col, simBasis && !x.placed ? 1 : 0.7);
        a.name = `force:${x.key}`;
        a.userData = { ...a.userData, extraKey: x.key, family: x.family, N: x.N, basis: x.basis || "sim", colour: col, placed: !!x.placed, label: x.label };
        extra.add(a);
        if (ctx.pinnedForce === x.key) {
          const tip = new THREE.Vector3(...x.at_B).addScaledVector(new THREE.Vector3(...x.dir_B).normalize(), len);
          api.addLabel(tip.toArray(), x.label, "force derived");
        }
      }
      api.group.add(extra);
      // legend arrow next to the 50 mm scale bar, same scale
      const lg = legendFor(scale);
      const z = ctx.groundZ ?? -210;
      // below and beside the scale bar (y -110, z ground) so the two labels never overlap in any view
      const at = [-350, -135, z - 15];
      const la = forceArrow(at, [1, 0, 0], lg.length_mm, 0xffffff);
      la.name = "force-legend";
      la.userData.N = lg.N;
      api.group.add(la);
      api.addLabel([at[0] + lg.length_mm + 3, at[1], at[2]], `${lg.N} N`, "scale");
      if (ctx.onLegend) ctx.onLegend({ scale, ...lg });
    },
    // PERF-2: the same arrows and labels as `update` above (kept for the legacy path and the parity check), on
    // pooled arrows: shared unit geometries, cached materials, nothing made or disposed at a step.
    sync: (ctx, api) => {
      const scale = ctx.forceScale || DEFAULT_FORCE_SCALE;
      const df = ctx.drawFrame || ctx.frame;
      const near = nearForces(ctx.frame);
      const off = ctx.forceFamiliesOff || new Set();
      const main = [];
      for (const f of df.forces) {
        if (off.has(familyOf(f.key))) continue;
        const n = near[f.key] || f;
        const drawN = f.drawN ?? f.N;
        const len = Math.abs(drawN) * scale;
        if (len < MIN_ARROW_MM) continue;
        const dir = _fdir.set(f.dir_B[0], f.dir_B[1], f.dir_B[2]).normalize();
        if (drawN < 0) dir.negate();
        const simBasis = !n.basis || n.basis === "sim" || n.basis === "derived";
        const col = simBasis ? FORCE_COLOURS[n.on] ?? FORCE_COLOUR_OTHER : NOT_SIM_COLOUR;
        const a = setArrow(api.arrow(main.length), f.at_B, dir, len, col, simBasis ? 1 : 0.55);
        a.name = `force:${f.key}`;
        a.userData.forceKey = f.key;
        a.userData.N = drawN;
        a.userData.basis = n.basis || "sim";
        a.userData.colour = col;
        main.push(a);
        if (ctx.pinnedForce === f.key) {
          const tip = new THREE.Vector3(...f.at_B).addScaledVector(dir, len);
          api.addLabel(tip.toArray(), forceLabel(n), `force${simBasis ? "" : " derived"}`);
        }
      }
      const extra = api.keep("force-extra", () => {
        const e = new THREE.Group();
        e.name = "force-extra";
        return e;
      });
      const ex = [];
      for (const x of ctx.extraForces || []) {
        if (off.has(x.family)) continue;
        const len = Math.abs(x.N) * scale;
        if (len < MIN_ARROW_MM) continue;
        const simBasis = !x.basis || x.basis === "sim" || x.basis === "derived";
        const col = x.placed ? NOT_SIM_COLOUR : simBasis ? FORCE_COLOURS[x.on] ?? FORCE_COLOUR_OTHER : NOT_SIM_COLOUR;
        const a = setArrow(api.arrow(ex.length, "extra"), x.at_B, x.dir_B, len, col, simBasis && !x.placed ? 1 : 0.7);
        a.name = `force:${x.key}`;
        Object.assign(a.userData, { extraKey: x.key, family: x.family, N: x.N, basis: x.basis || "sim", colour: col, placed: !!x.placed, label: x.label });
        ex.push(a);
        if (ctx.pinnedForce === x.key) {
          const tip = new THREE.Vector3(...x.at_B).addScaledVector(new THREE.Vector3(...x.dir_B).normalize(), len);
          api.addLabel(tip.toArray(), x.label, "force derived");
        }
      }
      api.place(extra, ex);
      const lg = legendFor(scale);
      const z = ctx.groundZ ?? -210;
      const at = [-350, -135, z - 15];
      const la = setArrow(api.arrow(0, "legend"), at, [1, 0, 0], lg.length_mm, 0xffffff);
      la.name = "force-legend";
      la.userData.N = lg.N;
      api.addLabel([at[0] + lg.length_mm + 3, at[1], at[2]], `${lg.N} N`, "scale");
      main.push(extra, la);
      api.place(api.group, main);
      if (ctx.onLegend) ctx.onLegend({ scale, ...lg });
    },
  });

  reg.register({
    key: "simlines",
    label: "Sim lines and points (solid = computed, dashed = assumed)",
    available: (ctx) =>
      !ctx.frame
        ? { ok: false, reason: "no simulation frame at this time" }
        : Object.keys(ctx.frame.polylines || {}).length || Object.keys(ctx.frame.points || {}).length
          ? { ok: true }
          : { ok: false, reason: "frame carries no points" },
    update: (ctx, api) => {
      const der = ctx.frame.derived || {};
      const whole = !!ctx.frame.basis && ctx.frame.basis !== "sim"; // e.g. Return: nothing in it is simulated
      const df = ctx.drawFrame || ctx.frame; // geometry: blended between samples while playing
      for (const [k, pl] of Object.entries(df.polylines || {})) {
        if (pl.length < 2) continue;
        const why = der.polylines?.[k];
        const col = k.startsWith("limb") ? 0x00d1ff : k.startsWith("carriage_bushing") ? 0xc8d0da : 0xffa500;
        const l = lineFrom(pl, col, 1, !!why || whole);
        l.name = `simline:${k}`;
        api.group.add(l);
        if (why) api.addLabel(pl[Math.floor(pl.length / 2)], `${k}: ${why} ${provChip("assumed")}`, "pt derived");
      }
      for (const [k, p] of Object.entries(df.points || {})) {
        if (!p) continue;
        const why = der.points?.[k];
        api.group.add(dot(p, whole || ctx.frame.pointShort?.[k] ? 0xf5a524 : 0x00ffa2, 0.8));
        const short = ctx.frame.pointShort?.[k] ?? "y = 0"; // draft: XZ results placed at y = 0
        api.addLabel(p, why ? `${k} <small title="${why}">· ${short} ${provChip("assumed")}</small>` : k, why ? "pt derived" : "pt");
      }
    },
  });

  reg.register({
    key: "checks",
    label: "Check badges",
    defaultOn: true,
    available: (ctx) => (ctx.contract?.checks?.length ? { ok: true } : { ok: false, reason: "run has no checks" }),
    update: () => {},
    onToggle: (on, ctx) => {
      const el = document.getElementById("checks-panel");
      if (!el) return;
      el.hidden = !on;
      if (!on || !ctx.contract) return;
      // PERF-2: the panel reads only the contract's checks, its audit records and the active sim; rebuilt only when one of them changed
      // (was at every step: ~0.8 ms, the largest part of the overlay stage after the arrows were pooled)
      const sig = `${ctx.frame?.sim}|${ctx.contract.checks.length}|${JSON.stringify(ctx.contract.audit || null)}`;
      if (el._px2Contract === ctx.contract && el._px2Sig === sig && el.childElementCount) return;
      el._px2Contract = ctx.contract;
      el._px2Sig = sig;
      const bySim = {};
      for (const c of ctx.contract.checks) {
        const s = (bySim[c.sim] ||= { PASS: 0, WARN: 0, FAIL: 0, list: [] });
        s[c.status] = (s[c.status] || 0) + 1;
        s.list.push(c);
      }
      const active = ctx.frame?.sim;
      el.innerHTML = Object.entries(bySim)
        .map(([sim, s]) => {
          const nv = auditBadge(ctx.contract, sim); // fails closed: no record = not audited
          const worst = s.FAIL ? "fail" : s.WARN ? "warn" : "ok";
          const items = s.list
            .map((c) => `<li class="${c.status.toLowerCase()}">${c.status} ${c.name}: ${c.value} ${c.unit} (limit ${c.limit}) ${provChip(c.validation_level)}</li>`)
            .join("");
          return `<details class="simchk ${sim === active ? "active" : ""}"><summary><span class="badge ${worst}">${sim}</span> ${s.PASS}P ${s.WARN}W ${s.FAIL}F ${nv}</summary><ul>${items}</ul></details>`;
        })
        .join("");
    },
  });

  reg.register({
    key: "provenance",
    label: "Provenance labels",
    defaultOn: true,
    available: () => ({ ok: true }),
    update: () => {},
    onToggle: (on) => document.body.classList.toggle("hide-prov", !on),
  });

  // TWIN-10: effort colours. The page paints the CAD parts (effort.js) from the twin answer's effort block; the
  // overlay is available only where the answer carries one (a twin build, ?build=...).
  reg.register({
    key: "stress",
    label: "Effort colours (stress / allowable)",
    defaultOn: true,
    available: (ctx) =>
      ctx.effort
        ? { ok: true }
        : { ok: false, reason: "no effort in this answer: effort colours need a twin build (open with ?build=p2_pick); the preset contract carries no stress field" },
    update: () => {},
    onToggle: (on, ctx) => ctx.onEffort?.(on),
  });

  // FE-TEX: per-vertex 3D FE stress colour mode (data/fe_fields). Parts without a field keep their effort or material colour.
  reg.register({
    key: "fe_stress",
    label: "FE stress (3D per-vertex)",
    defaultOn: false,
    available: (ctx) =>
      ctx.feAvailable
        ? { ok: true }
        : { ok: false, reason: ctx.feWhy || "no FE fields discovered under data/fe_fields/" },
    update: () => {},
    onToggle: (on, ctx) => ctx.onFeStress?.(on),
  });

  // VIEW-MESH: the solved FE mesh's outer element edges on every part with an FE field (fe_mesh.js). Off by default;
  // nothing is fetched until it is turned on.
  // TWIN-GAB4 (Gabriel 12-11): on when the FE stress view is entered, off when it is left; a toggle inside a mode stays.
  reg.register({
    key: "fe_mesh",
    label: "FE mesh (solved element edges)",
    defaultOn: false,
    followsMode: "fe_stress",
    available: (ctx) =>
      ctx.feAvailable
        ? { ok: true }
        : { ok: false, reason: ctx.feWhy || "no FE fields discovered under data/fe_fields/" },
    update: () => {},
    onToggle: (on, ctx) => ctx.onFeMesh?.(on),
  });
}
