// Overlay framework. An overlay is a toggle with:
//   key, label, available(ctx) -> { ok, reason }, update(ctx, api)
// `api` gives it a THREE.Group to fill (cleared before every update) and addLabel(pos, text, cls).
// Overlays draw only what the contract frame carries (sim output) or what the CAD mesh gives.
// An overlay with no data source stays in the list, disabled, with the reason as tooltip.
import * as THREE from "three";
import { auditBadge } from "./cycle.js";

const PROV_CLASS = { assumed: "prov-assumed", simulated: "prov-simulated", measured: "prov-measured" };

export function provChip(prov) {
  const p = prov || "assumed";
  return `<span class="prov ${PROV_CLASS[p] || "prov-assumed"}">${p}</span>`;
}

export class OverlayRegistry {
  constructor(scene, labelLayer) {
    this.scene = scene;
    this.labelLayer = labelLayer;
    this.defs = [];
    this.state = {};
    this.groups = {};
    this.labels = [];
    this.lastCtx = null;
    this.onChange = () => {};
  }

  register(def) {
    const g = new THREE.Group();
    g.name = `overlay:${def.key}`;
    g.visible = false;
    this.scene.add(g);
    this.groups[def.key] = g;
    this.state[def.key] = { enabled: !!def.defaultOn, ok: false, reason: "" };
    this.defs.push(def);
  }

  setEnabled(key, on) {
    if (!(key in this.state)) return;
    this.state[key].enabled = !!on;
    if (this.lastCtx) this.update(this.lastCtx);
    this.onChange();
  }

  enabledKeys() {
    return this.defs.filter((d) => this.state[d.key].enabled && this.state[d.key].ok).map((d) => d.key);
  }

  update(ctx) {
    this.lastCtx = ctx;
    this.labels.forEach((l) => l.el.remove());
    this.labels = [];
    for (const d of this.defs) {
      const st = this.state[d.key];
      const av = d.available(ctx);
      st.ok = av.ok;
      st.reason = av.reason || "";
      const g = this.groups[d.key];
      while (g.children.length) {
        const c = g.children.pop();
        c.geometry?.dispose?.();
      }
      g.visible = st.enabled && st.ok;
      if (g.visible) {
        d.update(ctx, {
          group: g,
          addLabel: (pos, html, cls = "") => this.addLabel(d.key, pos, html, cls),
        });
      }
      if (d.onToggle) d.onToggle(st.enabled && st.ok, ctx);
    }
  }

  addLabel(key, pos, html, cls) {
    const el = document.createElement("div");
    el.className = `ov-label ${cls}`;
    el.dataset.overlay = key;
    el.innerHTML = html;
    this.labelLayer.appendChild(el);
    this.labels.push({ el, pos: new THREE.Vector3(...pos) });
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

function lineFrom(pts, color, width = 1, dashed = false) {
  const g = new THREE.BufferGeometry().setFromPoints(pts.map((p) => new THREE.Vector3(...p)));
  if (!dashed) return new THREE.Line(g, new THREE.LineBasicMaterial({ color, linewidth: width, depthTest: false }));
  const l = new THREE.Line(g, new THREE.LineDashedMaterial({ color, dashSize: 3, gapSize: 2.5, depthTest: false }));
  l.computeLineDistances();
  l.userData.dashed = true;
  return l;
}

// The scale bar must be readable on both backgrounds (looks.js: 0x15181c and 0xf4f5f7).
export const SCALE_BAR_COLOR = { realistic: 0xffffff, engineering: 0x111827 };

function dot(pos, color, r = 1.2) {
  const m = new THREE.Mesh(
    new THREE.SphereGeometry(r, 16, 12),
    new THREE.MeshBasicMaterial({ color, depthTest: false })
  );
  m.position.set(...pos);
  m.renderOrder = 10;
  return m;
}

const N_TO_MM = 0.05; // force arrows: 0.05 mm per N (1000 N -> 50 mm)

export function registerDefaultOverlays(reg) {
  reg.register({
    key: "frame",
    label: "Frame B axes, 10 mm grid, 50 mm scale",
    defaultOn: true,
    available: () => ({ ok: true }),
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
      for (const c of ctx.frame.contacts) {
        api.group.add(dot(c.at_B, 0xffd400, 1.0));
        api.addLabel(c.at_B, `${c.key} ${c.N.toFixed(0)} N ${provChip(c.prov)}`, "contact");
      }
    },
  });

  reg.register({
    key: "forces",
    label: "Force vectors (0.05 mm/N)",
    available: (ctx) =>
      !ctx.frame
        ? { ok: false, reason: "no simulation frame at this time" }
        : ctx.frame.forces?.length
          ? { ok: true }
          : { ok: false, reason: `no force in ${ctx.frame.sim} sample ${ctx.frame.sample}` },
    update: (ctx, api) => {
      for (const f of ctx.frame.forces) {
        const len = Math.abs(f.N) * N_TO_MM;
        if (len < 0.05) continue;
        const dir = new THREE.Vector3(...f.dir_B).normalize();
        if (f.N < 0) dir.negate();
        const a = new THREE.ArrowHelper(dir, new THREE.Vector3(...f.at_B), len, 0xff3b30, Math.min(6, len * 0.3), Math.min(3, len * 0.15));
        a.line.material.depthTest = false;
        a.cone.material.depthTest = false;
        a.renderOrder = 11;
        api.group.add(a);
        const tip = new THREE.Vector3(...f.at_B).addScaledVector(dir, len);
        api.addLabel(tip.toArray(), `${f.key}: ${f.N.toFixed(1)} N ${provChip(f.prov)}`, "force");
      }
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
      for (const [k, pl] of Object.entries(ctx.frame.polylines || {})) {
        if (pl.length < 2) continue;
        const why = der.polylines?.[k];
        const l = lineFrom(pl, k.startsWith("limb") ? 0x00d1ff : 0xffa500, 1, !!why || whole);
        l.name = `simline:${k}`;
        api.group.add(l);
        if (why) api.addLabel(pl[Math.floor(pl.length / 2)], `${k}: ${why} ${provChip("assumed")}`, "pt derived");
      }
      for (const [k, p] of Object.entries(ctx.frame.points || {})) {
        if (!p) continue;
        const why = der.points?.[k];
        api.group.add(dot(p, whole ? 0xf5a524 : 0x00ffa2, 0.8));
        api.addLabel(p, why ? `${k} <small title="${why}">· y = 0 ${provChip("assumed")}</small>` : k, why ? "pt derived" : "pt");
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

  reg.register({
    key: "stress",
    label: "Stress / pressure colouring",
    available: () => ({
      ok: false,
      reason: "no per-part stress or pressure field in the cycle contract yet (VIS-04, needs CORE-04 fields)",
    }),
    update: () => {},
  });
}
