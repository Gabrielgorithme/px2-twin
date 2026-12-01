// PX2 3D viewer (VIS-01 skeleton).
// Geometry: CAD meshes from tools/mesh_pipeline.py, frame B, mm, static in the exported pose.
// Timeline: the cycle contract (cycle.js). Overlays: overlays.js. Looks: looks.js.
import * as THREE from "three";
import { OrbitControls } from "three/addons/OrbitControls.js";
import { GLTFLoader } from "three/addons/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { LookManager, REALISTIC, ENGINEERING } from "./looks.js";
import { OverlayRegistry, registerDefaultOverlays, provChip } from "./overlays.js";
import { loadCycle, buildTimeline, frameAt, uOfFrame, auditState, auditBadge, notAuditedSims } from "./cycle.js";

const params = new URLSearchParams(location.search);
const $ = (id) => document.getElementById(id);

const S = {
  manifest: null,
  meshBase: null,
  parts: [], // { node, name, product, assembly, materialClass, mesh, edges, info }
  byNode: {},
  selected: null,
  look: "realistic",
  run: null,
  contract: null,
  bands: null,
  u: 0,
  cur: null,
  playing: false,
  errors: [],
};
window.PX2V = { S, ready: false };

// ---------------------------------------------------------------- renderer, camera, controls
const host = $("view");
const renderer = new THREE.WebGLRenderer({ antialias: params.get("aa") !== "0", preserveDrawingBuffer: true }); // ?aa=0: no MSAA (software WebGL on a loaded PC)
renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
renderer.outputColorSpace = THREE.SRGBColorSpace;
host.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, 1, 1, 10000);
camera.up.set(0, 0, 1); // frame B: +Z up
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = false;
controls.screenSpacePanning = true;

scene.add(new THREE.HemisphereLight(0xffffff, 0x444444, 1.2));
const key = new THREE.DirectionalLight(0xffffff, 1.6);
key.position.set(200, -300, 400);
scene.add(key);
const fill = new THREE.DirectionalLight(0xffffff, 0.6);
fill.position.set(-400, 300, 100);
scene.add(fill);

const pmrem = new THREE.PMREMGenerator(renderer);
const looks = new LookManager(scene, renderer);
looks.setEnvironment(pmrem.fromScene(new RoomEnvironment(), 0.04).texture);

const overlays = new OverlayRegistry(scene, $("labels"));
registerDefaultOverlays(overlays);

const partsRoot = new THREE.Group();
partsRoot.name = "cad";
scene.add(partsRoot);
let bbox = new THREE.Box3(new THREE.Vector3(-380, -95, -205), new THREE.Vector3(5, 95, 65));

function resize() {
  const w = host.clientWidth || 800;
  const h = host.clientHeight || 600;
  renderer.setSize(w, h, false);
  renderer.domElement.style.width = `${w}px`;
  renderer.domElement.style.height = `${h}px`;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  draw();
}
new ResizeObserver(resize).observe(host);

// One render per animation frame at most: an orbit drag fires many pointer moves per frame.
let drawQueued = false;
function drawNow() {
  drawQueued = false;
  renderer.render(scene, camera);
  overlays.positionLabels(camera, host.clientWidth, host.clientHeight);
  S.rendered = (S.rendered || 0) + 1;
}
function draw() {
  if (drawQueued) return;
  drawQueued = true;
  requestAnimationFrame(drawNow);
}
controls.addEventListener("change", draw);

// ---------------------------------------------------------------- views
const VIEWS = {
  iso: [1, -1.2, 0.8],
  top: [-0.002, 0, 1], // looking down -Z: XY plane, +X up on screen
  side: [0, -1, 0], // looking along +Y: XZ plane
  front: [1, 0, 0], // looking rearward along -X: YZ plane
  rear: [-1, 0, 0],
};

function setView(name, target = null) {
  const dir = new THREE.Vector3(...(VIEWS[name] || VIEWS.iso)).normalize();
  const box = target || bbox;
  const c = box.getCenter(new THREE.Vector3());
  const r = box.getSize(new THREE.Vector3()).length() / 2;
  const dist = r / Math.sin(THREE.MathUtils.degToRad(camera.fov / 2)) * 0.9;

  camera.position.copy(c).addScaledVector(dir, dist);
  controls.target.copy(c);
  camera.near = Math.max(0.1, dist / 200);
  camera.far = dist * 20;
  camera.updateProjectionMatrix();
  controls.update();
  S.view = name;
  draw();
}

// ---------------------------------------------------------------- geometry
async function findMeshBase() {
  for (const base of ["/meshes/", "/web/3d/meshes/"]) {
    try {
      const r = await fetch(`${base}index.json`);
      if (!r.ok) continue;
      const idx = await r.json();
      const id = params.get("mesh") || idx.default;
      if (id) return { base: `${base}${id}/`, id };
    } catch (_) {
      /* try next */
    }
  }
  throw new Error("No mesh set served. Run: python -m tools.mesh_pipeline --mirror-only");
}

async function loadGeometry() {
  const { base, id } = await findMeshBase();
  S.meshBase = base;
  S.manifest = await (await fetch(`${base}parts.json`)).json();
  const gltf = await new GLTFLoader().loadAsync(`${base}px2.glb`);
  const byName = {};
  gltf.scene.traverse((o) => {
    if (o.isMesh) byName[o.name] = o;
  });
  const meshes = [];
  for (const info of S.manifest.parts) {
    const m = byName[THREE.PropertyBinding.sanitizeNodeName(info.node)];
    if (!m) {
      S.errors.push(`mesh missing in GLB: ${info.node}`);
      continue;
    }
    meshes.push([info, m]);
  }
  gltf.scene.updateMatrixWorld(true);
  for (const [info, m] of meshes) {
    // Bake world transform (identity from the pipeline, kept for safety) and reparent flat.
    m.geometry = m.geometry.clone().applyMatrix4(m.matrixWorld);
    m.position.set(0, 0, 0);
    m.rotation.set(0, 0, 0);
    m.scale.set(1, 1, 1);
    m.updateMatrix();
    m.userData.partNode = info.node;
    partsRoot.add(m);
    m.updateMatrixWorld(true);
    const p = { node: info.node, product: info.product, assembly: info.assembly, materialClass: info.material_class, mesh: m, info };
    S.parts.push(p);
    S.byNode[info.node] = p;
  }
  bbox = new THREE.Box3().setFromObject(partsRoot);
  looks.buildEdges(S.parts);
  $("geom-badge").textContent = `CAD: ${S.manifest.source.file} (${S.manifest.source.step_header_time?.slice(0, 10) ?? "?"}) · ${S.parts.length} parts · frame ${S.manifest.frame} ${S.manifest.frame_check.status}`;
  $("geom-badge").className = `badge ${S.manifest.frame_check.status === "PASS" ? "ok" : "fail"}`;
  $("geom-badge").title = `${S.manifest.frame_check.what}: ${S.manifest.frame_check.distance_mm} mm (tol ${S.manifest.frame_check.tolerance_mm}). Mesh set ${id}.`;
}

// CAD values the contract adapter needs, read from the CAD mesh itself.
function cadFromMesh() {
  const mid = (b, k) => (b[0][k] + b[1][k]) / 2;
  const limbs = S.parts.filter((p) => /Limb$/.test(p.product) && p.info.bbox_B[0][1] > 0);
  const zc = [...new Set(limbs.map((p) => +mid(p.info.bbox_B, 2).toFixed(3)))].sort((a, b) => b - a);
  const str = S.parts.find((p) => /PrimaryString/.test(p.product));
  const axle = S.parts.find((p) => p.product === "6X25");
  return {
    limb: { z_centres_B: zc },
    cam: {
      primary_track_z_B: str ? mid(str.info.bbox_B, 2) : undefined,
      axle_z_B: axle ? mid(axle.info.bbox_B, 2) : undefined,
    },
    limb_width_cad_mm: limbs.length ? limbs[0].info.bbox_B[1][2] - limbs[0].info.bbox_B[0][2] : null,
  };
}

// ---------------------------------------------------------------- part tree, selection
function buildTree() {
  const box = $("tree");
  box.innerHTML = "";
  const groups = {};
  for (const p of S.parts) (groups[p.assembly] ||= []).push(p);
  const order = Object.keys(groups).sort((a, b) => (a === "PX2" ? -1 : b === "PX2" ? 1 : a.localeCompare(b)));
  for (const asm of order) {
    const det = document.createElement("details");
    det.className = "asm";
    det.open = asm !== "PX2" && groups[asm].length < 30;
    const sum = document.createElement("summary");
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.checked = true;
    cb.title = "show / hide this assembly";
    cb.addEventListener("click", (e) => e.stopPropagation());
    cb.addEventListener("change", () => {
      groups[asm].forEach((p) => setPartVisible(p, cb.checked));
      det.querySelectorAll("li input").forEach((i) => (i.checked = cb.checked));
      draw();
    });
    sum.appendChild(cb);
    sum.append(` ${asm === "PX2" ? "PX2 (top level)" : asm} `);
    const n = document.createElement("span");
    n.className = "muted";
    n.textContent = `${groups[asm].length}`;
    sum.appendChild(n);
    det.appendChild(sum);
    const ul = document.createElement("ul");
    for (const p of groups[asm].sort((a, b) => a.node.localeCompare(b.node))) {
      const li = document.createElement("li");
      li.dataset.node = p.node;
      const pc = document.createElement("input");
      pc.type = "checkbox";
      pc.checked = true;
      pc.addEventListener("change", () => {
        setPartVisible(p, pc.checked);
        draw();
      });
      const a = document.createElement("span");
      a.className = `pname mat-${p.materialClass}`;
      a.textContent = p.node;
      a.addEventListener("click", () => select(p.node));
      li.append(pc, a);
      ul.appendChild(li);
    }
    det.appendChild(ul);
    box.appendChild(det);
  }
  $("tree-filter").addEventListener("input", (e) => {
    const q = e.target.value.toLowerCase();
    box.querySelectorAll("li").forEach((li) => (li.hidden = q && !li.dataset.node.toLowerCase().includes(q)));
    if (q) box.querySelectorAll("details").forEach((d) => (d.open = true));
  });
}

function setPartVisible(p, on) {
  p.mesh.visible = on;
  if (p.edges) p.edges.visible = on && S.look === "engineering";
}

function select(node) {
  S.selected = node && S.byNode[node] ? node : null;
  looks.apply(S.look, S.parts, S.selected);
  document.querySelectorAll("#tree li").forEach((li) => li.classList.toggle("sel", li.dataset.node === S.selected));
  const el = document.querySelector(`#tree li.sel`);
  if (el) {
    el.closest("details").open = true;
    el.scrollIntoView({ block: "nearest" });
  }
  const info = $("part-info");
  if (!S.selected) {
    info.innerHTML = `<span class="muted">Click a part in the view or the tree.</span>`;
  } else {
    const p = S.byNode[S.selected].info;
    const b = p.bbox_B;
    const sz = [0, 1, 2].map((k) => (b[1][k] - b[0][k]).toFixed(2));
    const r = REALISTIC[p.material_class] || REALISTIC.unassigned;
    info.innerHTML = `
      <div class="pi-name">${p.node}</div>
      <table>
        <tr><th>CAD product</th><td>${p.product} (occurrence ${p.occurrence})</td></tr>
        <tr><th>Assembly</th><td>${p.assembly}</td></tr>
        <tr><th>bbox min B</th><td class="mono">${b[0].map((v) => v.toFixed(2)).join(", ")} mm</td></tr>
        <tr><th>bbox max B</th><td class="mono">${b[1].map((v) => v.toFixed(2)).join(", ")} mm</td></tr>
        <tr><th>size x y z</th><td class="mono">${sz.join(" × ")} mm</td></tr>
        <tr><th>Material</th><td>${p.material_class}${p.sldmat_material ? ` (${p.sldmat_material})` : ""} ${provChip(p.material_provenance)}</td></tr>
        <tr><th>Look</th><td class="muted">${S.look === "engineering"
          ? `engineering: flat #${(ENGINEERING[p.material_class] ?? ENGINEERING.unassigned).toString(16).padStart(6, "0")} by material class (display choice)`
          : r.source}</td></tr>
        <tr><th>Faces</th><td>${p.faces}</td></tr>
      </table>`;
  }
  draw();
}

// click-to-select (a drag is an orbit, not a click)
const ray = new THREE.Raycaster();
let downAt = null;
renderer.domElement.addEventListener("pointerdown", (e) => (downAt = [e.clientX, e.clientY]));
renderer.domElement.addEventListener("pointerup", (e) => {
  if (!downAt) return;
  const moved = Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]);
  downAt = null;
  if (moved > 4) return;
  const hit = pickAt(e.clientX, e.clientY);
  select(hit);
});

function pickAt(clientX, clientY) {
  const r = renderer.domElement.getBoundingClientRect();
  const ndc = new THREE.Vector2(((clientX - r.left) / r.width) * 2 - 1, -((clientY - r.top) / r.height) * 2 + 1);
  camera.updateMatrixWorld(); // rendering is deferred to the next frame; the pick must not be
  ray.setFromCamera(ndc, camera);
  const hits = ray.intersectObjects(S.parts.filter((p) => p.mesh.visible).map((p) => p.mesh), false);
  return hits.length ? hits[0].object.userData.partNode : null;
}

// ---------------------------------------------------------------- looks
function setLook(look) {
  S.look = look === "engineering" ? "engineering" : "realistic";
  looks.apply(S.look, S.parts, S.selected);
  document.querySelectorAll("[data-look]").forEach((b) => b.classList.toggle("on", b.dataset.look === S.look));
  document.body.dataset.look = S.look;
  if (S.contract) {
    overlays.update(overlayCtx()); // overlay colours follow the look (scale bar)
    buildOverlayToggles();
  }
  if (S.selected) select(S.selected); // the info panel's Look row follows the look
  else draw();
}

// ---------------------------------------------------------------- overlays UI
function buildOverlayToggles() {
  const box = $("overlay-toggles");
  box.innerHTML = "";
  for (const d of overlays.defs) {
    const st = overlays.state[d.key];
    const lab = document.createElement("label");
    lab.className = `ovt ${st.ok ? "" : "na"}`;
    lab.title = st.ok ? "" : st.reason;
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.dataset.overlay = d.key;
    cb.checked = st.enabled;
    cb.addEventListener("change", () => {
      overlays.setEnabled(d.key, cb.checked);
      draw();
    });
    lab.append(cb, ` ${d.label}`);
    if (!st.ok) {
      const why = document.createElement("span");
      why.className = "muted why";
      why.textContent = ` — n/a: ${st.reason}`;
      lab.appendChild(why);
    }
    box.appendChild(lab);
  }
}

function overlayCtx() {
  return { contract: S.contract, frame: S.cur?.frame || null, groundZ: bbox.min.z - 2, look: S.look };
}

// ---------------------------------------------------------------- timeline
function buildTimelineUI() {
  const bar = $("tl-bands");
  bar.innerHTML = "";
  for (const b of S.bands) {
    const d = document.createElement("div");
    d.className = `band ${b.n ? "" : "empty"} ${b.assumed ? "assumed" : ""}`;
    d.style.left = `${b.u0 * 100}%`;
    d.style.width = `${(b.u1 - b.u0) * 100}%`;
    d.dataset.phase = b.key;
    d.title = b.n ? `${b.label}: ${b.n} samples from ${b.sims.join(", ")}${b.note ? ` — ${b.note}` : ""}` : `${b.label}: ${b.note || "no simulation"}`;
    d.innerHTML = `<span>${b.label}</span><small>${b.n ? (b.assumed ? `${b.n} assumed` : b.n) : "no sim"}</small>`;
    d.addEventListener("click", () => setU(b.n ? uOfFrame(S.bands, b.key, 0) : (b.u0 + b.u1) / 2));
    bar.appendChild(d);
  }
  // step "any": every sample of every phase is a reachable slider value (a fixed step of 0.0005
  // skipped 102 of 361 stow samples). Arrow keys move by exactly one sample.
  $("tl-slider").step = "any";
  $("tl-slider").addEventListener("input", (e) => setU(Number(e.target.value)));
  $("tl-slider").addEventListener("keydown", (e) => {
    const d = e.key === "ArrowRight" || e.key === "ArrowUp" ? 1 : e.key === "ArrowLeft" || e.key === "ArrowDown" ? -1 : 0;
    if (!d) return;
    e.preventDefault();
    stepFrame(d);
  });
  $("tl-play").addEventListener("click", () => {
    S.playing = !S.playing;
    $("tl-play").textContent = S.playing ? "Pause" : "Play";
    if (S.playing) requestAnimationFrame(tick);
  });
  $("tl-prev").addEventListener("click", () => stepFrame(-1));
  $("tl-next").addEventListener("click", () => stepFrame(1));
}

function stepFrame(d) {
  const cur = S.cur;
  if (!cur || !cur.frame) {
    setU(Math.max(0, Math.min(1, S.u + d * 0.01)));
    return;
  }
  const b = cur.band;
  const k = cur.k + d;
  if (k >= 0 && k < b.n) setU(uOfFrame(S.bands, b.key, k));
  else {
    const i = S.bands.indexOf(b) + d;
    if (i < 0 || i >= S.bands.length) return;
    const nb = S.bands[i];
    setU(nb.n ? uOfFrame(S.bands, nb.key, d > 0 ? 0 : nb.n - 1) : (nb.u0 + nb.u1) / 2);
  }
}

let lastTs = 0;
function tick(ts) {
  if (!S.playing) {
    lastTs = 0;
    return;
  }
  const dt = lastTs ? (ts - lastTs) / 1000 : 0;
  lastTs = ts;
  setU((S.u + dt * 0.04) % 1);
  requestAnimationFrame(tick);
}

function setU(u) {
  S.u = Math.max(0, Math.min(1, u));
  $("tl-slider").value = String(S.u);
  S.cur = frameAt(S.contract, S.bands, S.u);
  const { band, frame } = S.cur;
  document.querySelectorAll("#tl-bands .band").forEach((d) => d.classList.toggle("cur", d.dataset.phase === band.key));
  $("tl-cursor").style.left = `${S.u * 100}%`;
  const ro = $("tl-readout");
  if (!frame) {
    ro.innerHTML = `<b>${band.label}</b> <span class="badge warn">no simulation</span> <span class="muted">${band.note || ""}</span>`;
  } else {
    const nv = auditBadge(S.contract, frame.sim); // fails closed: no audit record = not audited
    const notSim = frame.basis && frame.basis !== "sim"
      ? ` <span class="badge assumed">ASSUMED · not simulated</span> <span class="muted">${frame.basis_note || ""}</span>`
      : "";
    const dn = [];
    if (Object.keys(frame.derived?.polylines || {}).length) dn.push("the −Y limb and string half are the +Y solution mirrored");
    if (Object.keys(frame.derived?.points || {}).length || frame.derived?.contacts) dn.push("XZ results are placed at y = 0");
    if (frame.z_note) dn.push(frame.z_note);
    const drawnBy = dn.length ? `<div class="drawn-by">Drawn by assumption: ${dn.join("; ")}. ${provChip("assumed")}</div>` : "";
    const sc = Object.entries(frame.scalars)
      .filter(([, s]) => s.v !== null && s.v !== undefined)
      .map(([k, s]) => `<span class="sc"><i>${k}</i> ${typeof s.v === "number" ? s.v.toFixed(Math.abs(s.v) < 10 ? 3 : 1) : s.v} ${s.unit} ${provChip(s.prov)}</span>`)
      .join("");
    const lb = Object.entries(frame.labels || {}).map(([k, v]) => `<span class="sc"><i>${k}</i> ${v}</span>`).join("");
    ro.innerHTML = `<b>${band.label}</b> · <span class="mono">${frame.sim}</span> sample ${frame.sample} (${S.cur.k + 1}/${band.n} in phase) ${nv}${notSim}<div class="scs">${sc}${lb}</div>${drawnBy}`;
  }
  overlays.update(overlayCtx());
  buildOverlayToggles();
  draw();
}

// ---------------------------------------------------------------- run + contract
async function loadRun() {
  // Default: the preset that matches the CAD export (PX2.STEP is the 25 mm-limb build; see the
  // pose check below). The 2D app passes its own selected preset.
  const preset = params.get("preset") || "cad_baseline";
  // Parameter overrides (the 2D app's sidebar knobs) arrive as URL-encoded JSON, so both views
  // show the same design. They are named in the bar and listed in the Notes.
  let overrides = {};
  if (params.has("overrides")) {
    try {
      overrides = JSON.parse(params.get("overrides")) || {};
    } catch (_) {
      throw new Error("the overrides URL parameter is not valid JSON");
    }
  }
  S.overrides = overrides;
  const r = await fetch("/api/run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ preset, overrides }),
  });
  if (!r.ok) throw new Error(`/api/run failed: ${r.status}`);
  S.run = await r.json();
  try {
    const sel = $("preset-3d");
    const names = (await (await fetch("/api/presets")).json()).names;
    sel.innerHTML = names.map((n) => `<option ${n === preset ? "selected" : ""}>${n}</option>`).join("");
    sel.addEventListener("change", () => {
      const q = new URLSearchParams(location.search);
      q.set("preset", sel.value);
      q.delete("overrides"); // overrides belong to the preset they were made on
      location.search = q.toString();
    });
  } catch (_) {
    /* preset list is a convenience */
  }
  const cad = cadFromMesh();
  S.contract = await loadCycle(S.run, cad);
  S.bands = buildTimeline(S.contract);
  const ovKeys = Object.keys(overrides);
  $("run-badge").textContent = `Sims: preset ${S.run.preset_name}${ovKeys.length ? ` + ${ovKeys.length} override${ovKeys.length > 1 ? "s" : ""}` : ""} · CAD snapshot ${S.run.cad_version} · contract ${S.contract.version} (${S.contract.source})`;
  if (ovKeys.length) $("run-badge").classList.add("warn");
  const na = notAuditedSims(S.contract);
  $("nv-badge").textContent = na.length ? `${na.length} sims NOT AUDITED · none validated` : "all sims audited · none validated";
  $("nv-badge").className = `badge ${na.length ? "nv" : "aud"}`;
  $("nv-badge").title = na.length
    ? `No audit record for: ${na.join(", ")}. A simulation is shown as audited only when the contract says so; none is physically validated.`
    : "Audited means the simulation passed its audit. Nothing here is physically validated.";
  const notes = [];
  if (ovKeys.length) {
    notes.push(`<span class="badge warn">overrides</span> This is preset ${S.run.preset_name} with ${ovKeys.length} parameter${ovKeys.length > 1 ? "s" : ""} changed: ` +
      ovKeys.map((k) => `<span class="mono">${k} = ${JSON.stringify(overrides[k])}</span>`).join(", ") + ".");
  }
  notes.push(`Geometry is the CAD export, static in its exported pose (Load). The timeline does not move parts yet (VIS-03); overlays are drawn at simulated positions.`);
  const wCad = cad.limb_width_cad_mm;
  const wPre = S.run.design?.limbs_strings?.limb_width_mm;
  if (wCad && wPre && Math.abs(wCad - wPre) > 0.1) {
    notes.push(`CAD limb width ${wCad.toFixed(1)} mm ≠ preset ${wPre.toFixed(1)} mm: this STEP is older than the preset.`);
  }
  // Pose check: simulated full-draw cam axle (last draw_force sample) vs the CAD axle dowel.
  const draw = S.contract.phases.find((p) => p.key === "draw");
  const axle = S.parts.find((p) => p.product === "6X25" && p.info.bbox_B[0][1] > 0);
  if (draw && draw.frames.length && axle) {
    const fr = S.contract.frames[draw.frames[draw.frames.length - 1]];
    const a = fr.points.cam_axle_pY_B;
    const b = axle.info.bbox_B;
    const c = [(b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2];
    const d = Math.hypot(a[0] - c[0], a[1] - c[1]);
    S.poseCheck = { sim_axle_B: [a[0], a[1]], cad_axle_B: c, d_mm: d, preset: S.run.preset_name };
    const cls = d > 1.0 ? "warn" : "ok";
    notes.push(`<span class="badge ${cls}">pose</span> Sim full-draw cam axle (${a[0].toFixed(2)}, ${a[1].toFixed(2)}) vs CAD Load axle (${c[0].toFixed(2)}, ${c[1].toFixed(2)}): <b>${d.toFixed(2)} mm</b> ${provChip(fr.scalars.hook_N.prov)}${d > 1.0 ? " — the simulated design and this CAD export differ; overlays will not sit on the CAD parts." : ""}`);
  }
  $("notes").innerHTML = notes.map((n) => `<div>${n}</div>`).join("") +
    `<details><summary>Contract assumptions (${S.contract.assumptions?.length || 0})</summary><ul>${(S.contract.assumptions || []).map((a) => `<li>${a} ${provChip("assumed")}</li>`).join("")}</ul></details>`;
}

// ---------------------------------------------------------------- self-test (headless checks)
function selftest() {
  const res = {};
  res.parts_loaded = S.parts.length;
  res.parts_in_manifest = S.manifest.n_parts;
  res.missing = S.errors.length;
  res.frame_check = S.manifest.frame_check.status;
  res.bbox_B = [bbox.min.toArray().map((v) => +v.toFixed(2)), bbox.max.toArray().map((v) => +v.toFixed(2))];
  // look switch really swaps materials
  const p0 = S.parts.find((p) => p.materialClass === "aluminium");
  setLook("engineering");
  res.eng_material = p0.mesh.material.type;
  res.eng_edges_visible = looks.edgeGroup.visible;
  setLook("realistic");
  res.real_material = p0.mesh.material.type;
  res.real_env = !!scene.environment;
  // selection by name and by picking the centre of the selected part's bbox on screen
  const target = S.byNode["NutV2#1"] ? "NutV2#1" : S.parts[0].node;
  select(target);
  res.selected = S.selected;
  res.selected_emissive = S.byNode[target].mesh.material.emissive?.getHexString();
  select(null);
  // timeline: phases, frame counts vs the run, nearest-sample lookup returns raw sim values
  res.phases = S.bands.map((b) => `${b.key}:${b.n}`);
  const lcN = S.run.sims.latch_contact.frames.length;
  const dfN = S.run.sims.draw_force.points.length;
  const skN = S.run.sims.stow_kinematics.samples.length;
  res.frames_total = S.contract.frames.length;
  res.frames_expected = lcN + dfN + 2 * skN;
  const u = uOfFrame(S.bands, "draw", 100);
  const fr = frameAt(S.contract, S.bands, u).frame;
  res.draw100_hook_N = fr.scalars.hook_N.v;
  res.draw100_hook_N_run = S.run.sims.draw_force.points[100].hook_N;
  const fl = frameAt(S.contract, S.bands, uOfFrame(S.bands, "trigger_pull", 0)).frame;
  res.trig0_sample = fl.sample;
  res.trig0_N_ns_run = S.run.sims.latch_contact.frames[fl.sample].N_ns_N;
  res.trig0_N_ns = fl.scalars.N_nut_sear_N.v;
  res.overlays = overlays.defs.map((d) => `${d.key}:${overlays.state[d.key].ok ? "ok" : "na"}`);
  res.pose_check = S.poseCheck;
  res.not_audited = notAuditedSims(S.contract).length;
  res.external_scripts = [...document.scripts].filter((s) => s.src && !s.src.startsWith(location.origin)).length;
  res.overrides = S.overrides;
  res.run_badge = $("run-badge").textContent;
  res.design_limb_width_mm = S.run.design?.limbs_strings?.limb_width_mm ?? null;

  // --- audit badge fails closed, and never says "validated" of a sim
  res.audit_no_registry = auditState({}, "x").audited;
  res.audit_missing_entry = auditState({ audit: { y: { audited: true } } }, "x").audited;
  res.audit_truthy_not_true = auditState({ audit: { x: { audited: "yes" } } }, "x").audited;
  res.audit_true = auditState({ audit: { x: { audited: true } } }, "x").audited;
  res.badge_missing_entry = auditBadge({}, "x").replace(/<[^>]+>/g, "");
  const positive = (t) => /validated/i.test(t) && !/(not|none) validated/i.test(t);
  res.ui_validated_claims = 0;

  // --- provenance: nothing outside a sim's own computation is labelled simulated
  res.simulated_in_nonsim_frames = S.contract.frames.filter((f) => f.basis !== "sim" && Object.values(f.scalars).some((s) => s.prov !== "assumed")).length;
  const rb = S.bands.find((b) => b.key === "return");
  if (rb.n) {
    setU(uOfFrame(S.bands, "return", 0));
    res.return_basis = S.cur.frame.basis;
    res.return_readout = $("tl-readout").innerText.slice(0, 160);
    res.return_chips_simulated = $("tl-readout").querySelectorAll(".prov-simulated").length;
    res.return_chips_assumed = $("tl-readout").querySelectorAll(".prov-assumed").length;
    res.return_flagged = /ASSUMED · not simulated/.test($("tl-readout").innerText);
    res.return_band_assumed = rb.assumed === true && document.querySelector("#tl-bands .band[data-phase=return]").classList.contains("assumed");
    res.other_bands_assumed = S.bands.filter((b) => b.assumed && b.key !== "return").length;
    if (positive($("tl-readout").innerText)) res.ui_validated_claims++;
  }

  // --- real UI paths, driven by events through the page's own listeners
  const el = renderer.domElement;
  const rect = el.getBoundingClientRect();
  const pev = (type, x, y, buttons) => new PointerEvent(type, { bubbles: true, cancelable: true, composed: true, clientX: x, clientY: y, pointerId: 1, pointerType: "mouse", isPrimary: true, button: type === "pointermove" ? -1 : 0, buttons });
  // orbit: pointer drag on the canvas -> OrbitControls
  setView("iso");
  const cam0 = camera.position.clone();
  const r0 = camera.position.distanceTo(controls.target);
  const cx = rect.left + rect.width / 2;
  const cy = rect.top + rect.height / 2;
  try {
    el.dispatchEvent(pev("pointerdown", cx, cy, 1));
    for (let k = 1; k <= 12; k++) el.dispatchEvent(pev("pointermove", cx + (260 * k) / 12, cy - (90 * k) / 12, 1));
    el.dispatchEvent(pev("pointerup", cx + 260, cy - 90, 0));
  } catch (e) {
    res.orbit_error = String(e);
  }
  res.orbit_moved_mm = +camera.position.distanceTo(cam0).toFixed(1);
  res.orbit_radius_change_mm = +Math.abs(camera.position.distanceTo(controls.target) - r0).toFixed(3);
  res.orbit_selected_nothing = S.selected === null; // a drag is not a click
  // click-pick: find a pixel the raycaster maps to the target, then click it
  setView("iso");
  const pickTarget = S.byNode["LeftCam#1"] ? "LeftCam#1" : S.parts[0].node;
  let px = null;
  for (const st of [24, 6]) {
    for (let y = rect.top + 10; y < rect.bottom - 10 && !px; y += st) for (let x = rect.left + 10; x < rect.right - 10; x += st) if (pickAt(x, y) === pickTarget) { px = [x, y]; break; }
    if (px) break;
  }
  res.click_px = px;
  if (px) {
    el.dispatchEvent(pev("pointerdown", px[0], px[1], 1));
    el.dispatchEvent(pev("pointerup", px[0], px[1], 0));
  }
  res.click_target = pickTarget;
  res.click_selected = S.selected;
  res.click_tree = document.querySelector("#tree li.sel")?.dataset.node ?? null;
  res.click_info = document.querySelector("#part-info .pi-name")?.innerText ?? null;
  select(null);
  // look switch through its buttons
  document.querySelector("[data-look=engineering]").click();
  res.look_click_engineering = p0.mesh.material.type;
  // scale bar readable in both looks (WCAG contrast ratio against the background; 3.0 = graphics minimum)
  const lum = (c) => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b; // THREE.Color is linear
  const contrast = () => {
    const bar = overlays.groups.frame.getObjectByName("scale-bar");
    if (!bar) return 0;
    const a = lum(bar.material.color), b = lum(scene.background);
    return +((Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)).toFixed(2);
  };
  res.scale_contrast = { engineering: contrast() };
  document.querySelector("[data-look=realistic]").click();
  res.look_click_realistic = p0.mesh.material.type;
  res.scale_contrast.realistic = contrast();
  // overlay toggles through their checkboxes
  setU(uOfFrame(S.bands, "draw", S.bands.find((b) => b.key === "draw").n - 1));
  const tog = (k) => document.querySelector(`#overlay-toggles input[data-overlay=${k}]`);
  const g = overlays.groups.simlines;
  if (overlays.state.simlines.enabled) tog("simlines").click();
  res.toggle_simlines = [g.visible];
  tog("simlines").click();
  res.toggle_simlines.push(g.visible, g.children.length);
  // mirrored (assumed) halves are dashed and labelled; computed ones are solid
  const lines = g.children.filter((c) => c.isLine && c.name.startsWith("simline:"));
  const derivedNames = Object.keys(S.cur.frame.derived.polylines);
  res.mirror_derived = derivedNames.length;
  res.mirror_dashed = lines.filter((l) => l.userData.dashed).map((l) => l.name.slice(8)).sort().join(",") === derivedNames.slice().sort().join(",");
  res.mirror_labels = [...document.querySelectorAll(".ov-label.derived")].filter((e) => /mirror/.test(e.innerText) && e.querySelector(".prov-assumed")).length;
  res.draw_readout_says_mirror = /mirrored/.test($("tl-readout").innerText);
  if (positive($("tl-readout").innerText) || positive($("checks-panel").innerText) || positive($("nv-badge").innerText)) res.ui_validated_claims++;
  tog("simlines").click();
  res.toggle_simlines.push(g.visible);
  const hp0 = document.body.classList.contains("hide-prov");
  tog("provenance").click();
  const hp1 = document.body.classList.contains("hide-prov");
  tog("provenance").click();
  res.toggle_provenance = [hp0, hp1, document.body.classList.contains("hide-prov")];
  // slider: every sample of every phase is a reachable value; input event and arrow keys are wired
  const sl = $("tl-slider");
  res.slider_unreachable = 0;
  for (const b of S.bands) for (let k = 0; k < b.n; k++) {
    sl.value = String(uOfFrame(S.bands, b.key, k));
    const got = frameAt(S.contract, S.bands, Number(sl.value));
    if (got.band.key !== b.key || got.k !== k) {
      res.slider_unreachable++;
      (res.slider_unreachable_list ||= []).push([b.key, k, sl.value, got.band.key, got.k ?? null]);
    }
  }
  const kMid = Math.min(123, S.bands.find((b) => b.key === "stow").n - 2);
  sl.value = String(uOfFrame(S.bands, "stow", kMid));
  sl.dispatchEvent(new Event("input", { bubbles: true }));
  res.slider_input = [S.cur.band.key, S.cur.k, kMid];
  sl.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true, cancelable: true }));
  res.slider_key = [S.cur.band.key, S.cur.k, kMid + 1];
  setU(uOfFrame(S.bands, "draw", S.bands.find((b) => b.key === "draw").n - 1));

  res.pass_inputs =
    res.orbit_moved_mm > 50 && res.orbit_radius_change_mm < 0.01 && res.orbit_selected_nothing &&
    res.click_selected === pickTarget && res.click_tree === pickTarget && res.click_info === pickTarget &&
    res.look_click_engineering === res.eng_material && res.look_click_realistic === res.real_material &&
    res.toggle_simlines[0] === false && res.toggle_simlines[1] === true && res.toggle_simlines[2] > 0 && res.toggle_simlines[3] === false &&
    res.toggle_provenance[1] === !res.toggle_provenance[0] && res.toggle_provenance[2] === res.toggle_provenance[0] &&
    res.slider_unreachable === 0 && res.slider_input[1] === kMid && res.slider_key[1] === kMid + 1 &&
    res.scale_contrast.engineering >= 3 && res.scale_contrast.realistic >= 3;
  res.pass_truth =
    res.audit_no_registry === false && res.audit_missing_entry === false && res.audit_truthy_not_true === false && res.audit_true === true &&
    /not audited/.test(res.badge_missing_entry) && res.ui_validated_claims === 0 &&
    res.simulated_in_nonsim_frames === 0 &&
    (!rb.n || (res.return_basis === "reversed" && res.return_band_assumed && res.other_bands_assumed === 0 && res.return_chips_simulated === 0 && res.return_chips_assumed >= 5 && res.return_flagged)) &&
    res.mirror_derived > 0 && res.mirror_dashed && res.mirror_labels === res.mirror_derived && res.draw_readout_says_mirror;
  res.pass =
    res.pass_inputs &&
    res.pass_truth &&
    res.parts_loaded === res.parts_in_manifest &&
    res.missing === 0 &&
    res.frame_check === "PASS" &&
    res.eng_material !== res.real_material &&
    res.eng_edges_visible &&
    res.selected === target &&
    res.frames_total === res.frames_expected &&
    res.draw100_hook_N === res.draw100_hook_N_run &&
    res.trig0_N_ns === res.trig0_N_ns_run &&
    res.phases.length === 9 &&
    res.external_scripts === 0;
  $("selftest").textContent = JSON.stringify(res);
  return res;
}

// ---------------------------------------------------------------- boot
async function boot() {
  try {
    await loadGeometry();
    buildTree();
    setView(params.get("view") || "iso");
    await loadRun();
    buildTimelineUI();
    document.querySelectorAll("[data-look]").forEach((b) => b.addEventListener("click", () => setLook(b.dataset.look)));
    document.querySelectorAll("[data-view]").forEach((b) => b.addEventListener("click", () => setView(b.dataset.view)));
    $("btn-fit-sel").addEventListener("click", () => {
      if (S.selected) setView(S.view || "iso", new THREE.Box3().setFromObject(S.byNode[S.selected].mesh));
    });
    // URL state, so a headless browser can reproduce any screen
    if (params.has("ov")) {
      const on = new Set(params.get("ov").split(",").filter(Boolean));
      for (const d of overlays.defs) overlays.state[d.key].enabled = on.has(d.key);
    }
    if (params.has("hide")) {
      const hide = params.get("hide").split(",");
      S.parts.filter((p) => hide.includes(p.assembly) || hide.includes(p.product)).forEach((p) => setPartVisible(p, false));
    }
    setLook(params.get("look") || "realistic");
    let u = 0;
    if (params.has("phase")) u = uOfFrame(S.bands, params.get("phase"), Number(params.get("k") || 0));
    else if (params.has("u")) u = Number(params.get("u"));
    else u = uOfFrame(S.bands, "draw", S.bands.find((b) => b.key === "draw").n - 1);
    setU(u);
    if (params.has("sel")) select(params.get("sel"));
    else select(null);
    if (params.has("zoom")) setView(params.get("view") || "iso", new THREE.Box3().setFromObject(S.byNode[params.get("zoom")].mesh).expandByScalar(Number(params.get("pad") || 20)));
    if (params.has("selftest")) selftest();
    drawNow();
    window.PX2V = { S, ready: true, select, setLook, setU, setView, pickAt, selftest, overlays, camera, controls, draw: drawNow, requestDraw: draw, uOfFrame, auditState };
    document.body.dataset.ready = "1";
  } catch (err) {
    console.error(err);
    $("notes").innerHTML = `<div class="err">${err.message}</div>`;
    document.body.dataset.ready = "error";
    window.PX2V = { S, ready: false, error: String(err) };
  }
}
if (params.has("embed")) document.body.classList.add("embed");
boot();
