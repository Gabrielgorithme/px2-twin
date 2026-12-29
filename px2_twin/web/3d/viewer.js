// PX2 3D viewer (VIS-01 skeleton; TWIN-2: reads cycle contract v1, playback, 3D force arrows;
// TWIN-7: the CAD parts move with the contract, animate.js).
// Geometry: CAD meshes from tools/mesh_pipeline.py, frame B, mm, baked in the exported (Load) pose
// and moved per sample by the part map (twin/partmap_<mesh>.json).
// Timeline: the cycle contract (cycle.js), played by playback.js. Overlays: overlays.js. Looks: looks.js.
// Every number on screen is the value of one payload sample (the nearest); only drawing is blended.
import * as THREE from "three";
import { OrbitControls } from "three/addons/OrbitControls.js";
import { GLTFLoader } from "three/addons/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { LookManager, realAppearance } from "./looks.js";
import { OverlayRegistry, registerDefaultOverlays, provChip, forceLabel, arrowLength, FORCE_SCALES, DEFAULT_FORCE_SCALE, MIN_ARROW_MM, NOT_SIM_COLOUR, FORCE_FAMILIES, OTHER_FAMILY, familyOf } from "./overlays.js";
import { EffortView, effortColour, effortBands, fmtU, EFFORT_STOPS, LEGEND_TICKS, OVER_LIMIT, NO_MODEL, NO_VALUE, NO_SIM_CSS, setHatchPixelRatio, tagText } from "./effort.js";
import { FEStressView, NOT_CONVERGED_COLOUR } from "./fe_stress.js";
import { FEMeshView } from "./fe_mesh.js"; // VIEW-MESH
import { LimbRootView } from "./fe_limb_root.js"; // LIMB-ROOT-TWIN
import { partAccuracy, syncMark, decorateLegend } from "./fe_accuracy.js"; // VIEW-BLACK: quiet accuracy tags
import { loadCycle, adaptRunToDraft, buildTimeline, frameAt, uOfFrame, auditState, auditBadge, notAuditedSims, V1_READS, readV1, TWIN_REQUEST, TWIN_RINGDOWN, TWIN_SMOOTH, v1Frame, kinematicOnly } from "./cycle.js";
import { Playback, SPEEDS, blendFrame, bindKeys } from "./playback.js";
import { SLIDE_MM, placeSafetyBolt, stowStep } from "./safety_bolt.js"; // TOY-SAFE
import { answerJSON, withRetry, pageNotice } from "./retry.js";
import { Animator } from "./animate.js";
import { limbCrownOffset } from "./animate.js"; // MAINRED-ANIM: the limb check follows CAD-TOUCH's drawn offset
import { ShotMode, SHOT_PHASES, REF_BOLTS_GR } from "./shot.js";
import { hudData, renderHud, shotPoint, HUD_ROWS, DISPLAY, fmtHud } from "./hud.js";
import { ViewCube } from "./viewcube.js"; // TWIN-CLEAN-UI
import { CameraRig, MOVE_MS, CAM_PRESETS, cutawayNodes, stageLights, LoadCard, plainError, wirePanels, measureFrameTime, isSmallScreen, isSoftwareRenderer, PIXEL_RATIO_CAP } from "./polish.js";
import { perf } from "./perf.js";
import { outlineGroups } from "./outline_merge.js"; // TOY-OUTLINE
import { loadRanges, wireRanges } from "./ranges.js"; // TWIN-RANGES: a number's likely range, on click

const params = new URLSearchParams(location.search);
const $ = (id) => document.getElementById(id);
// TWIN-9: ?build=<name> opens a twin build (default p2_sized since TWIN-FIX3, was p2_pick) in shot mode, through /api/twin/*. Without it the
// page is the preset view as before (?preset=, default cad_baseline; the 2D app and the existing tests use it).
const BUILD = params.has("build") ? params.get("build") || "p2_sized" : null;

// Console errors and uncaught exceptions of the page, kept for the self-test (TWIN-7: the whole
// loading sequence must play with none).
const consoleErrors = [];
{
  const ce = console.error.bind(console);
  console.error = (...a) => {
    consoleErrors.push(a.map(String).join(" ").slice(0, 300));
    ce(...a);
  };
  window.addEventListener("error", (e) => consoleErrors.push(`error: ${e.message}`));
  window.addEventListener("unhandledrejection", (e) => consoleErrors.push(`unhandled rejection: ${e.reason}`));
}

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
  payload: null, // contract v1 payload as received (null on the draft fallback)
  request: null, // the POST /api/cycle body
  draft: null, // VIS-01 draft adapter (fallback reader), built on demand
  drawFrame: null, // geometry for drawing: the nearest sample, blended toward its neighbour
  shown: null, // what the read-out shows, as data (readouts())
  lastIdx: null,
  forceScale: DEFAULT_FORCE_SCALE, // mm per N, every arrow and the legend
  pinnedForce: null,
  legend: null,
  meshId: null,
  partmap: null, // TWIN-3 part map of the mesh set (null: parts stay static)
  anim: null, // Animator (animate.js)
  mode: BUILD ? "build" : "preset",
  shot: null, // ShotMode (shot.js), build mode only
  hud: null, // HUD data of the sample shown (hud.js), build mode only
  effort: new EffortView(), // TWIN-10: effort colours (effort.js), from the twin answer's effort block
  effortOn: false, // the "stress" overlay is on and the answer has an effort block
  feStress: null, // FE-TEX: per-vertex FE stress colours (fe_stress.js)
  feStressOn: false, // the "fe_stress" overlay is on and fields exist
  forceFamiliesOff: new Set(), // TWIN-10: force families switched off (overlays.js FORCE_FAMILIES)
  extraForces: [], // TWIN-10: latch-contact arrows and the arrows placed for value-only forces, this sample
  consoleErrors,
  // TWIN-UI: listeners of the workstation windows (ws/): payload(p) after a twin answer is applied, frame(S) after
  // every cursor move. They draw only; they never change S.
  // TOY-2D: live(payload) after every Play frame applyLive draws (Play's one-sample payload), live(null) when Play ends
  hooks: { payload: [], frame: [], live: [] },
};
window.PX2V = { S, ready: false };
const runHooks = (kind, arg) => {
  perf.count(`hook:${kind}`);
  for (let i = 0; i < S.hooks[kind].length; i++) {
    const f = S.hooks[kind][i];
    perf.time(`hook:${kind}:${i}`, () => {
      try {
        f(arg);
      } catch (err) {
        console.error(`TWIN-UI ${kind} hook: ${err && err.stack ? err.stack : err}`);
      }
    });
  }
};

// ---------------------------------------------------------------- renderer, camera, controls
const host = $("view");
// TWIN-11: first-load progress and errors in plain words (polish.js)
const loadCard = new LoadCard($("load-card"));
loadCard.step("start", "Starting 3D drawing");
// ?aa=0: no MSAA (software WebGL on a loaded PC). TWIN-11: no MSAA on a small screen (under 768 px), pixel
// ratio capped at 2 (a phone's 3x screen draws at 2x).
// PERF-3: preserveDrawingBuffer only when a check, still or record URL flag asks to read pixels/frames asynchronously.
const SMALL = isSmallScreen();
const PRESERVE_BUFFER_FLAGS = [
  "selftest", "vacheck", "lookcheck", "themecheck", "edgecheck", "fecheck", "w2dcheck", "perfcheck",
  "still", "record", "grab",
];
const PRESERVE_BUFFER = PRESERVE_BUFFER_FLAGS.some((k) => {
  if (!params.has(k)) return false;
  const v = params.get(k);
  return v !== "0" && v !== "false";
});
let renderer;
try {
  renderer = new THREE.WebGLRenderer({ antialias: params.get("aa") !== "0" && !SMALL, preserveDrawingBuffer: PRESERVE_BUFFER });
} catch (err) {
  loadCard.error(new Error(`WebGL: ${err.message || err}`), "starting 3D drawing");
  document.body.dataset.ready = "error";
  throw err;
}
renderer.setPixelRatio(Math.min(PIXEL_RATIO_CAP, window.devicePixelRatio || 1));
setHatchPixelRatio(renderer.getPixelRatio()); // TWIN-UI4-B: the no-value hatch is ~2 css px stripes at any ratio
renderer.outputColorSpace = THREE.SRGBColorSpace;
host.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, 1, 1, 10000);
camera.up.set(0, 0, 1); // frame B: +Z up
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = false;
controls.screenSpacePanning = true;

// TWIN-11: key light with a soft shadow on the ground, fill, rim (polish.js stageLights). No shadow on a
// software rasteriser (SwiftShader: every frame would cost a second pass on the CPU) or with ?shadows=0.
const stage = stageLights(scene, renderer, { shadows: params.get("shadows") !== "0" && !isSoftwareRenderer(renderer), small: SMALL });
const SHADOW_MIN_RADIUS_MM = 4;
function shadowDirty() {
  renderer.shadowMap.needsUpdate = true;
}

const pmrem = new THREE.PMREMGenerator(renderer);
const looks = new LookManager(scene, renderer);
looks.setOutlines(params.get("outlines") !== "0"); // TWIN-EDGE
looks.setOutlineMerge(params.get("outlines") !== "parts"); // TOY-OUTLINE: ?outlines=parts draws one outline per part
// TOY-OUTLINE: the parts static over this payload (computed, outline_merge.js) get their outlines from one merged draw,
// each moving rigid body's parts from one draw per body (?outlines=static: the static merge only)
function mergeOutlines() {
  const g = outlineGroups(S.parts, S.anim, params.get("outlines") !== "static");
  looks.mergeOutlines(S.parts, g);
  S.outlineMerge = { static: g.static.size, bodies: g.bodies.map((b) => ({ key: b.key, n: b.nodes.size })), moving: g.moving, samples: g.samples };
}
looks.setEnvironment(pmrem.fromScene(new RoomEnvironment(), 0.04).texture);
S.looks = looks; // TWIN-UI: the workstation page sets its own viewport background through LookManager.bg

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
let drawRaf = 0;
function drawNow() {
  // TOY-PERF: a render called directly (PX2V.frameTime, Play's own frame) takes the place of one already queued
  if (drawQueued) cancelAnimationFrame(drawRaf);
  drawQueued = false;
  // PERF-3: detect geometry swaps (e.g. FE-DMESH in fe_stress.js) without editing fe_stress.js.
  let geomChanged = false;
  for (let k = 0; k < S.parts.length; k++) {
    const p = S.parts[k];
    const g = p.mesh.geometry;
    if (p._shadowGeom !== g) {
      p._shadowGeom = g;
      geomChanged = true;
    }
  }
  if (geomChanged) shadowDirty();
  perf.time("draw.syncOutlines", () => looks.syncOutlines(S.parts)); // TWIN-EDGE
  if (S.feMesh?.on) perf.time("draw.syncFeMesh", syncFeMesh); // VIEW-MESH: nothing at all while the overlay is off
  // LIMB-ROOT-TWIN: the limbs' root / tip fields (FE stress) and elements (mesh view); nothing while both are off
  if (S.limbRoot && (S.feStressOn || S.feMesh?.on || S.limbRoot.group.visible || S.limbRoot.meshGroup.visible)) perf.time("draw.syncLimbRoot", syncLimbRoot);
  perf.time("draw.render", () => renderer.render(scene, camera));
  if (S.cube) S.cube.update(); // TWIN-CLEAN-UI: the cube turns with the camera (redrawn only when it turned)
  perf.time("draw.positionLabels", () => overlays.positionLabels(camera, host.clientWidth, host.clientHeight));
  S.rendered = (S.rendered || 0) + 1;
}
function draw() {
  if (drawQueued) return;
  drawQueued = true;
  drawRaf = requestAnimationFrame(drawNow);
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
  // TWIN-11: on a screen taller than wide the horizontal angle is the smaller one (unchanged on a desktop)
  const vfov = THREE.MathUtils.degToRad(camera.fov / 2);
  const dist = r / Math.sin(Math.min(vfov, Math.atan(Math.tan(vfov) * Math.min(1, camera.aspect)))) * 0.9;

  camera.position.copy(c).addScaledVector(dir, dist);
  controls.target.copy(c);
  camera.near = Math.max(0.1, dist / 200);
  camera.far = dist * 20;
  camera.updateProjectionMatrix();
  controls.update();
  camera.updateMatrixWorld(); // TWIN-11: the camera's matrices now, not at the next render (project / pick between frames)
  S.view = name;
  if (rig) rig.preset = null;
  draw();
}

// TWIN-11: camera presets with eased moves, and follow the bolt (polish.js CameraRig)
const boxOfNodes = (nodes) => {
  const b = new THREE.Box3();
  for (const n of nodes) if (S.byNode[n]?.mesh.visible) b.expandByObject(S.byNode[n].mesh);
  return b;
};
const rig = new CameraRig({ camera, controls, draw, getBox: () => bbox, boxOf: boxOfNodes });
function camPreset(name, ms) {
  document.querySelectorAll("[data-cam]").forEach((b) => b.classList.toggle("on", b.dataset.cam === name));
  S.view = name;
  setCutaway(name);
  return rig.fly(name, ms);
}
// TWIN-CLEAN-UI: a view cube click: an eased move to the whole assembly seen from `dir` (frame B, target -> camera)
function cubeView(dir, key, ms = MOVE_MS) {
  document.querySelectorAll("[data-cam]").forEach((b) => b.classList.remove("on"));
  setCutaway(null);
  S.view = `cube:${key}`;
  rig.preset = null;
  return rig.flyTo(rig.frameBox(bbox.clone(), dir, 0.9), `cube:${key}`, ms);
}
// A close-up with `cutaway` hides the parts between the camera and its focus (named in a chip over the view); any
// other preset, or "show all", puts back exactly the parts it hid.
function setCutaway(name) {
  for (const n of S.cutaway?.nodes || []) if (S.byNode[n]) setPartVisible(S.byNode[n], true);
  S.cutaway = null;
  const P = CAM_PRESETS[name];
  if (P?.cutaway) {
    const focus = boxOfNodes(P.nodes).expandByScalar(P.pad || 0);
    const boxes = S.parts.filter((p) => p.mesh.visible && !P.nodes.includes(p.node)).map((p) => ({ node: p.node, box: new THREE.Box3().setFromObject(p.mesh) }));
    const nodes = cutawayNodes(focus, boxes, P.cutaway);
    for (const n of nodes) setPartVisible(S.byNode[n], false);
    S.cutaway = { preset: name, side: P.cutaway, nodes };
  }
  const chip = $("cutaway");
  if (chip) {
    chip.hidden = !S.cutaway;
    if (S.cutaway) {
      chip.innerHTML = `Cut-away: ${S.cutaway.nodes.length} parts on the ${S.cutaway.side === "-y" ? "right (−Y)" : S.cutaway.side} side hidden <button type="button">show all</button>`;
      chip.title = S.cutaway.nodes.join(", ");
      chip.querySelector("button").addEventListener("click", () => {
        setCutaway(null);
        draw();
      });
    }
  }
  document.querySelectorAll("#tree li[data-node]").forEach((li) => {
    const cb = li.querySelector("input");
    if (cb && S.byNode[li.dataset.node]) cb.checked = S.byNode[li.dataset.node].mesh.visible;
  });
}
// the bolt's middle, as drawn now (null: no bolt in this sample)
function boltPoint() {
  const b = S.shot?.bolt;
  if (!b || !S.shot.boltVisible) return null;
  return new THREE.Vector3(b.design.length_mm / 2, 0, 0).applyMatrix4(b.drawn ? b.drawn.matrix : new THREE.Matrix4()).applyMatrix4(b.group.matrix).toArray(); // FIX-TWIN11: the drawn bolt (display pose)
}

// ---------------------------------------------------------------- geometry
async function findMeshBase() {
  for (const base of ["/meshes/", "/web/3d/meshes/"]) {
    try {
      const r = await fetch(`${base}index.json`);
      if (!r.ok) continue;
      const idx = await r.json();
      // TWIN-13: a twin build with its own CAD export (index "builds") loads that mesh set
      const id = params.get("mesh") || (BUILD && idx.builds?.[BUILD]) || idx.default;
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
  S.meshId = id;
  S.manifest = await (await fetch(`${base}parts.json`)).json();
  loadCard.step("mesh", `Loading the CAD parts (${S.manifest.n_parts} parts, mesh set ${id})`);
  const gltf = await new GLTFLoader().loadAsync(`${base}px2.glb`, (e) => {
    // the server gzips the glb: e.total is the compressed size, e.loaded counts unpacked bytes (read "8.7 of 4.1 MB")
    if (e.total && e.loaded <= e.total) {
      loadCard.step("mesh", `Loading the CAD parts: ${(e.loaded / 1e6).toFixed(1)} of ${(e.total / 1e6).toFixed(1)} MB`);
      loadCard.bar(e.loaded / e.total);
    } else if (e.loaded) {
      loadCard.step("mesh", `Loading the CAD parts: ${(e.loaded / 1e6).toFixed(1)} MB`);
    }
  });
  loadCard.bar(null);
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
  for (const p of S.parts) {
    const g = p.mesh.geometry;
    if (!g.boundingSphere) g.computeBoundingSphere();
    p.mesh.castShadow = (g.boundingSphere?.radius ?? Infinity) >= SHADOW_MIN_RADIUS_MM;
  }
  stage.fit(bbox, bbox.min.z - 2);
  shadowDirty();
  looks.buildEdges(S.parts);
  S.feStress = new FEStressView({ onReady: onFeReady });
  await loadFeCatalogue(id);
  S.feMesh = new FEMeshView(scene, { onReady: () => draw() }); // VIEW-MESH: fetches nothing until the overlay is on
  S.limbRoot = new LimbRootView(scene, { onReady: () => draw() }); // LIMB-ROOT-TWIN: fetches nothing until FE or mesh is on
  // TWIN-GAB5 Weak point: a limb's maximum includes its root / tip patches (null: not loaded yet, asked again later)
  S.feStress.weakExtra = (node, payload) => (!S.feStress.byPart[node]?.some((f) => f.load_case === "brace_E35" || f.load_case === "latched_E35") ? 0
    : S.limbRoot?.data ? S.limbRoot.cycleMaxU(node, payload, S.feStress) : null);
  await loadPartMap(id);
  mergeOutlines(); // TOY-OUTLINE: no part map: every part is static; with one, nothing until a payload
  shadowDirty();
  $("geom-badge").textContent = `CAD: ${S.manifest.source.file} (${S.manifest.source.step_header_time?.slice(0, 10) ?? "?"}) · ${S.parts.length} parts · frame ${S.manifest.frame} ${S.manifest.frame_check.status}`;
  $("geom-badge").className = `badge ${S.manifest.frame_check.status === "PASS" ? "ok" : "fail"}`;
  $("geom-badge").title = `${S.manifest.frame_check.what}: ${S.manifest.frame_check.distance_mm} mm (tol ${S.manifest.frame_check.tolerance_mm}). Mesh set ${id}.`;
}

// PLAY-EDGES: the FE catalogue, asked again in the background when its one request at load failed (the page goes on
// loading meanwhile). When it comes late, what the page does at load with a catalogue is done then.
async function loadFeCatalogue(id) {
  const fe = S.feStress;
  if (await fe.loadCatalog(id, BUILD)) return;
  S.feWhy = "the FE stress list has not loaded yet: asking the server again";
  const again = async () => {
    if (!(await fe.loadCatalog(id, BUILD))) throw fe.catalogError;
  };
  (fe.catalogError?.final ? Promise.reject(fe.catalogError) : withRetry(again, 1)).then(() => {
    S.feWhy = null;
    if (S.payload?.twin_request && fe.hasFields()) fe.loadScales(S.payload.twin_request, S.payload.fe_scales);
  }, (e) => {
    S.feWhy = "the FE stress list did not load (the server did not answer): reload the page";
    pageNotice("fe", "The FE stress colours did not load: the server did not answer. Reload the page.");
    console.warn(`FE catalogue: ${e?.message || e}`);
  }).then(() => {
    if (!timelineWired || !S.cur) return; // still loading: the page's own first draw takes it
    S.lastIdx = null; // the overlay list says it too
    redrawAll();
  });
}

// PLAY-EDGES: everything drawn again after something landed late: the timeline at its cursor, and while Play is on Play's
// own state over it (setU's frame hook makes Play place every part again at its next frame; a hidden or paused Play now)
function redrawAll() {
  setU(S.u);
  const toy = window.PX2V.toy;
  if (toy?.on && toy.live?.payload) applyLive(toy.live.payload);
}

// TWIN-7: the part map of this mesh set (TWIN-3) drives the motion. No map: parts stay static.
async function loadPartMap(id) {
  try {
    const r = await fetch(`/web/3d/twin/partmap_${id}.json`);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    S.partmap = await r.json();
  } catch (e) {
    S.partmap = null;
    S.partmapError = `no part map for mesh set ${id} (${e.message}): parts stay static`;
    return;
  }
  const tubes = new THREE.Group();
  tubes.name = "tubes";
  scene.add(tubes);
  S.anim = new Animator({ map: S.partmap, byNode: S.byNode, group: tubes });
  // TWIN-UI2: the strings' real diameters (data/string_spec.json through the API, or its marked placeholder)
  try {
    const r = await fetch("/api/twin/string_spec");
    S.stringSpec = r.ok ? await r.json() : null;
  } catch (_) {
    S.stringSpec = null;
  }
  S.anim.setStringSpec(S.stringSpec);
  await useDisplayDrivers(id);
  if (S.anim.missingNodes.length) S.errors.push(`part map nodes missing in the mesh: ${S.anim.missingNodes.join(", ")}`);
}

// TWIN-UI4-C: motion the part map leaves out.
//   - Trigger: a map that leaves it static (2026-12-04 export: its CAD outline differs from the sim's profile by up to
//     1.57 mm outside the latch zone, TWIN-13 section 4) still turns it, by the payload's poses.trigger (the channel the
//     trigger section draws) about the contract pivot. Reference: the CAD body is drawn as exported at contract angle
//     0 deg, the latched rest angle at which TWIN-13 measured the latch zone (x > -205) within 0.48 mm of the sim
//     outline. Marked "sim angle": the angle is simulated, the outline is the CAD's.
//   - HandleSwivel: no sim poses it (a free hinge on its M4x30 pivot bolt in CAD). It turns rearward by the display
//     rule of twin/swivel_rule_<mesh>.json (checks/swivel_clearance.py: the smallest turn that keeps the arm 2 mm
//     clear, up to its stop), driven by the drawn lever angle. Marked "display rule". A clash the rule cannot avoid is
//     reported with its lever angle in the animation status line.
//   - Folding handle (CAD-RESYNC-HANDLE, the mesh sets that have it): twin/fold_rule_<mesh>.json (checks/handle_fold.py),
//     driven by the same lever angle: down at rest, folded before the arm comes near. Marked "display rule".
const TRIGGER_REF_DEG = 0;
async function useDisplayDrivers(id) {
  const tr = S.partmap.parts?.trigger;
  if (tr && tr.animated !== true) {
    S.anim.driveBySimAngle("trigger", TRIGGER_REF_DEG,
      `turned by the simulated trigger angle (payload poses.trigger, the trigger section's channel) about the trigger pivot; CAD body as exported at ${TRIGGER_REF_DEG} deg. ` +
      `Its outline is the CAD's, not the sim profile (they differ by up to ${tr.residual_mm ?? 1.57} mm outside the latch zone, TWIN-13). Part map: ${tr.reason || "animated: false"}`);
  }
  // TOY-ACC rework (Gabriel 12-20 ~17:20, "sear doesn't animate"): a map that leaves the sear static (12-17 and 12-20
  // exports: the contract outline's worst vertex 0.729 mm off the mesh's Sear+SearRoller, rms 0.26 mm, over the map's
  // 0.5 mm) still turns it, the same way as the trigger: by the payload's poses.sear about the contract pivot. The
  // reference is the map's own fitted angle (cad_pose.angle_deg: the contract angle at which the exported body lies).
  const se = S.partmap.parts?.sear;
  if (se && se.animated !== true && Number.isFinite(se.cad_pose?.angle_deg)) {
    const ref = se.cad_pose.angle_deg;
    S.anim.driveBySimAngle("sear", ref,
      `turned by the simulated sear angle (payload poses.sear) about the sear pivot; CAD body as exported at ${ref} deg (the part map's fit). ` +
      `Its outline is the CAD's, not the sim profile (rms ${se.reference_points?.at(-1)?.rms_mm ?? "?"} mm, worst ${se.residual_mm} mm). Part map: ${se.reason || "animated: false"}`);
  }
  S.swivelRule = S.foldRule = null;
  try {
    const fold = !!S.byNode["HandleKey#1"];
    const r = await fetch(`/web/3d/twin/${fold ? "fold" : "swivel"}_rule_${id}.json`);
    if (r.ok && fold) {
      const { bodies, ...rule } = await r.json();
      if (bodies.map((b) => S.anim.addRule({ ...rule, ...b })).every(Boolean)) S.foldRule = rule;
    } else if (r.ok) {
      const rule = await r.json();
      if (S.anim.addRule(rule)) S.swivelRule = rule;
    }
  } catch (_) {
    S.swivelRule = S.foldRule = null;
  }
  // SMALL-MOVERS: the bolt-hold arm, the trigger plunger and the springs, on their contact rule (checks/small_movers.py)
  S.anim.boltX = () => S.shot?.drawnBoltX() ?? null;
  try {
    const r = await fetch(`/web/3d/twin/movers_rule_${id}.json`);
    if (r.ok) S.anim.addMovers(await r.json());
  } catch (_) {
    /* no rule file for this mesh set: these parts stay where the part map puts them */
  }
}

// TWIN-UI4-C: the swivel's state now, and the CAD clash it cannot avoid (rule file, measured on the CAD export).
function swivelNow() {
  const d = S.anim?.rules?.[S.swivelRule?.part];
  if (!d) return null;
  const R = S.swivelRule;
  const on = R.clash_onset_lever_deg;
  const clash = d.driverDeg !== null && typeof on === "number" && d.driverDeg < on;
  return { part: d.id, lever_deg: d.driverDeg, swivel_deg: d.deg, clash, onset_deg: on, rear: R.clash_at_rear_stop };
}

// CAD-RESYNC-HANDLE: where the folding handle is now: "down", "folded" or "folding"
function foldNow() {
  const a = S.anim?.rules?.["Handle grip"]?.driverDeg;
  if (!S.foldRule || typeof a !== "number") return S.foldRule ? "down" : null;
  return a >= S.foldRule.down_from_lever_deg ? "down" : a <= S.foldRule.folded_below_lever_deg ? "folded" : "folding";
}

// TWIN-UI2: the drawn string diameters and where they come from (placeholder marked).
function stringNote() {
  const tb = Object.values(S.anim?.tubes || {});
  const by = {};
  for (const x of tb) by[x.role] = x;
  const parts = Object.values(by).map((x) => `${x.role === "cable_secondary" ? "cable" : "string"} Ø${x.diameter.toFixed(2)} mm (CAD cord ${typeof x.cadDiameter === "number" ? x.cadDiameter.toFixed(2) : "?"})`);
  const ph = tb.some((x) => x.placeholder);
  return `${parts.join(", ")}${ph ? `, <b>placeholder</b>: ${esc(S.stringSpec?.source || "no string spec read")}` : `, from ${esc(S.stringSpec?.source || "?")}`}`;
}

// The mesh-set badge: which CAD export is drawn, and whether it is the build being simulated.
function meshBadge() {
  const el = $("mesh-badge");
  const date = S.manifest.source.step_header_time?.slice(0, 10) ?? "?";
  const ovN = Object.keys(S.overrides || {}).length;
  const pre = S.run?.preset_name;
  const map = S.partmap;
  const matches = !!map && map.mesh?.id === S.meshId && pre === map.preset && ovN === 0;
  const what = `geometry: CAD of ${date} (mesh set ${S.meshId})`;
  let txt;
  if (!map) txt = `${what} · static: ${S.partmapError || "no part map"}`;
  else if (matches) txt = `${what} · matches this build (preset ${pre})`;
  else txt = `${what} · not this build: drawn from preset ${map.preset}, simulating ${pre}${ovN ? ` + ${ovN} override${ovN > 1 ? "s" : ""}` : ""}`;
  el.textContent = txt;
  el.className = `badge ${matches ? "ok" : "warn"}`;
  el.title = map
    ? `Part map ${map.tool} ${map.version} for ${map.mesh.id} (STEP ${map.mesh.step_header_time}), preset ${map.preset}, snapshot ${map.snapshot}. ` +
      `Rigid parts move by pose(u) o cad_pose^-1; limbs are bent onto the contract's centreline; strings are tubes along the contract shapes. ` +
      (matches ? "The CAD outlines are those of the simulated build." : "Parts are placed where this build's simulation puts them, but their outlines (cam, limb width, plates) are those of the CAD export.")
    : txt;
  S.meshMatches = matches;
}

// Part tree marks: what each node does in the animation.
function markTree() {
  if (!S.anim) return;
  const roles = S.anim.nodeRoles();
  document.querySelectorAll("#tree li").forEach((li) => {
    li.querySelector(".amark")?.remove();
    const r = roles[li.dataset.node];
    if (!r) return;
    const m = document.createElement("span");
    m.className = `amark ${r.kind}`;
    if (r.kind === "static_na") {
      m.textContent = "not animated";
      m.title = `stays at its CAD pose: ${r.reason || "listed animated: false in the part map"}`;
    } else if (r.kind === "display") {
      m.textContent = "sim angle";
      m.title = r.reason;
    } else if (r.kind === "rule") {
      m.textContent = "display rule";
      m.title = `not a simulation: ${r.reason}`;
    } else if (r.kind === "rigid") {
      m.textContent = r.part;
      m.title = `moves with the contract pose of ${r.part}`;
    } else if (r.kind === "bends") {
      m.textContent = "bends";
      m.title = `re-placed on the contract shape ${r.part}`;
    } else {
      m.textContent = "tube";
      m.title = `CAD body hidden; drawn as tubes along ${r.part.join(", ")}`;
      const cb = li.querySelector("input");
      if (cb) cb.checked = S.byNode[li.dataset.node]?.mesh.visible ?? false;
    }
    li.appendChild(m);
  });
}

// One line under the read-out: what moves and which drawn poses are assumed at this sample.
function renderAnimStatus() {
  const el = $("anim-status");
  if (!el) return;
  if (!S.anim) {
    el.textContent = S.partmapError || "";
    return;
  }
  const st = S.anim.state;
  if (S.contract?.kind !== "v1" || st.idx === null) {
    el.innerHTML = `Parts at their CAD pose: ${S.contract?.kind !== "v1" ? "the draft reader has no poses" : "no sample"}.`;
    return;
  }
  const nR = Object.values(S.anim.rigid).filter((r) => r.animated).length;
  const na = Object.values(S.anim.rigid).filter((r) => !r.animated && !r.display).map((r) => r.id);
  const disp = Object.values(S.anim.rigid).filter((r) => !r.animated && r.display).map((r) => r.id);
  const parts = [`Moving: ${nR} rigid parts, ${Object.keys(S.anim.limbs).length} bent limbs, ${Object.keys(S.anim.tubes).length} string tubes`];
  if (na.length) parts.push(`not animated: ${na.join(", ")}`);
  if (disp.length) parts.push(`sim angle on the CAD body: ${disp.join(", ")}`);
  const sw = swivelNow();
  if (sw) {
    parts.push(`HandleSwivel by display rule (not a sim): ${sw.swivel_deg === null ? "at its CAD pose" : `${sw.swivel_deg.toFixed(1)}° at lever ${sw.lever_deg.toFixed(1)}°`} ${provChip("assumed")}`);
    if (sw.clash) parts.push(`<span class="held">CAD clash: the arm plates cut the HandleSwivel boss at its pivot from lever ${sw.onset_deg}° (${sw.rear ? `${sw.rear.arm_interference_mm3} mm³ at ${sw.rear.lever_deg}°, ` : ""}whatever the swivel angle)</span>`);
  }
  const fd = foldNow();
  if (fd) parts.push(`handle ${fd === "folding" ? "half folded" : fd} by display rule (not a sim): you fold it by hand before cocking ${provChip("assumed")}`);
  const mv = Object.keys(S.anim.movers);
  if (mv.length) parts.push(`placed by display rule (not a sim), on what they touch: ${mv.map((k) => k.replaceAll("_", " ")).join(", ")} ${provChip("assumed")}`);
  if (st.notSim.length) parts.push(`drawn by assumption: ${st.notSim.join(", ")} ${provChip("assumed")}`);
  if (st.held.length) parts.push(`<span class="held">held (no pose in the contract here, last one shown): ${st.held.join(", ")}</span> ${provChip("assumed")}`);
  if (st.cadPose.length) parts.push(`at CAD pose (none yet): ${st.cadPose.join(", ")}`);
  el.innerHTML = parts.join(" · ");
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
const treeLis = new Map();
let treeDirty = false;
let legendDirty = false;
let lastLegendSig = null;
let panelDirty = false;
let lastPanelSig = null;
let lastAppSig = null;

function isDrawerOpen(side) {
  if (document.body.classList.contains("ws")) {
    return document.body.classList.contains(`open-${side}`);
  }
  if (side === "left" && document.body.classList.contains("embed") && !SMALL) return false;
  return SMALL
    ? document.body.classList.contains(`open-${side}`)
    : !document.body.classList.contains(`hide-${side}`);
}

function flushDrawers() {
  if (treeDirty && isDrawerOpen("left")) markEffortTree(null);
  if (isDrawerOpen("right")) {
    if (legendDirty || lastLegendSig === null) renderEffortLegend();
    if (panelDirty) renderEffortPanel();
  }
}

function buildTree() {
  const box = $("tree");
  box.innerHTML = "";
  treeLis.clear();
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
      groups[asm].forEach((p) => setPartVisible(p, cb.checked && !p.hiddenFor));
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
      treeLis.set(p.node, li);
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
  if (p.mesh.visible !== on) {
    p.mesh.visible = on;
    shadowDirty();
  }
}

function select(node) {
  S.selected = node && S.byNode[node] ? node : null;
  applyAppearance();
  document.querySelectorAll("#tree li").forEach((li) => li.classList.toggle("sel", li.dataset.node === S.selected));
  const el = document.querySelector(`#tree li.sel`);
  if (el) {
    el.closest("details").open = true;
    el.scrollIntoView({ block: "nearest" });
  }
  const info = $("part-info");
  if (!S.selected) {
    info.innerHTML = `<span class="muted">Click a part in the view or the tree.</span>`;
    lastPanelSig = null;
    panelDirty = false;
  } else {
    const p = S.byNode[S.selected].info;
    const b = p.bbox_B;
    const sz = [0, 1, 2].map((k) => (b[1][k] - b[0][k]).toFixed(2));
    const r = realAppearance(p.product, p.material_class); // TWIN-UI4-B: the CAD material's appearance
    const role = S.anim?.nodeRoles()[S.selected]; // CUSHIONS-BACK: a part placed by a display rule says so on click
    info.innerHTML = `
      <div class="pi-name">${p.node}</div>
      <table>
        <tr><th>CAD product</th><td>${p.product} (occurrence ${p.occurrence})</td></tr>
        <tr><th>Assembly</th><td>${p.assembly}</td></tr>
        <tr><th>bbox min B</th><td class="mono">${b[0].map((v) => v.toFixed(2)).join(", ")} mm</td></tr>
        <tr><th>bbox max B</th><td class="mono">${b[1].map((v) => v.toFixed(2)).join(", ")} mm</td></tr>
        <tr><th>size x y z</th><td class="mono">${sz.join(" × ")} mm</td></tr>
        <tr><th>Material</th><td>${p.material_class}${p.sldmat_material ? ` (${p.sldmat_material})` : ""} ${provChip(p.material_provenance)}</td></tr>
        <tr><th>Look</th><td class="muted">realistic: ${r.cad} · ${r.source}</td></tr>
        <tr><th>Faces</th><td>${p.faces}</td></tr>${role?.kind === "rule" ? `
        <tr><th>Placement</th><td class="muted" data-rule>display rule, not a simulation: ${esc(role.reason)}</td></tr>` : ""}
      </table><div id="effort-panel">${effortPanel()}</div>`;
    syncMark(info.querySelector(".pi-name"), S.feStressOn ? partAccuracy(S.feStress, S.selected) : null); // VIEW-BLACK
    const i = S.cur?.frame ? S.cur.frameIndex : 0;
    lastPanelSig = panelSig(i);
    panelDirty = false;
  }
  draw();
}

// ---------------------------------------------------------------- TWIN-10: effort colours + FE-TEX per-vertex stress
// The look's materials first, then (overlay on, answer with effort) every CAD part painted by effort.js,
// then (FE stress overlay on) parts with an exported FE field painted per vertex by fe_stress.js.
function bgSig() {
  const bg = (looks.bg || {}).realistic;
  return bg ? (bg.isTexture ? `tex:${bg.uuid}` : String(bg)) : "default";
}

function feStaleSig() {
  const fs = S.feStress?.catalog?.fields;
  if (!fs?.length) return "";
  let out = "";
  for (const f of fs) if (f.stale) out += (out ? "," : "") + f.id;
  return out;
}

function appearanceSig() {
  const fe = S.feStress;
  return [
    S.look,
    S.selected || "",
    S.effortOn && !!S.payload?.effort ? 1 : 0,
    S.effort.mode,
    effortBands(),
    S.feStressOn && !!fe?.hasFields() ? 1 : 0,
    fe?.caseOverride || "auto",
    fe?.scaleMode || "live",
    S._answerGen || 0,
    S._feReadyGen || 0,
    feStaleSig(),
    bgSig(),
  ].join("|");
}

function applyAppearance() {
  const i = S.cur?.frame ? S.cur.frameIndex : null;
  const sig = appearanceSig();
  if (S._legacyAppearance || sig !== lastAppSig) {
    lastAppSig = S._legacyAppearance ? null : sig;
    perf.count("looks.apply");
    perf.time("appearance.looks", () => looks.apply(S.look, S.parts, S.selected));
    if (S.anim) S.anim.setPlainCords(!!(S.effortOn || S.feStressOn)); // TWIN-STRINGS: those views keep today's cord colour
    if (S.effortOn && S.payload?.effort && i !== null) perf.time("appearance.effort", () => S.effort.paint(S.parts, S.look, S.selected, i));
    else S.effort.state = {};
    if (S.feStressOn && S.feStress?.hasFields()) {
      perf.time("appearance.feStress", () => S.feStress.paint(S.parts, S.look, S.selected, i ?? 0, S.payload));
      if (S.limbRoot?.rigs.size) S.limbRoot.applyLook(S.look, S.feStress); // LIMB-ROOT-TWIN: the overlay follows the look
    } else if (S.feStress) S.feStress.state = {};
    perf.time("appearance.markEffortTree", () => markEffortTree(null));
  } else {
    let changed = null;
    if (S.effortOn && S.payload?.effort && i !== null) changed = perf.time("appearance.effort", () => S.effort.updateSample(i));
    else S.effort.state = {};
    if (S.feStressOn && S.feStress?.hasFields()) perf.time("appearance.feStress", () => S.feStress.paint(S.parts, S.look, S.selected, i ?? 0, S.payload));
    else if (S.feStress) S.feStress.state = {};
    perf.time("appearance.markEffortTree", () => markEffortTree(changed || []));
  }
}

function effortPanel() {
  const i = S.cur?.frame ? S.cur.frameIndex : 0;
  let html = "";
  if (S.feStressOn && S.feStress?.hasFields() && S.selected) {
    html += `<h3>FE stress (3D)</h3>${S.feStress.panelHtml(S.selected, i, S.payload)}${S.limbRoot?.panelHtml(S.selected) ?? ""}`;
  }
  if (S.effortOn && S.payload?.effort && S.selected && S.cur?.frame) {
    html += `<h3>Effort</h3>${S.effort.panelHtml(S.selected, S.cur.frameIndex)}`;
  }
  return html;
}

function panelSig(i) {
  const fe = S.feStress;
  return [
    i,
    S.effort.liveSerial, // TOY-LOADS: Play's live block
    S.feStress?.liveSerial || 0, // TOY-FE: Play's live FE entry
    S.selected || "",
    S.effortOn && !!S.payload?.effort ? 1 : 0,
    S.effort.mode,
    S.feStressOn && !!fe?.hasFields() ? 1 : 0,
    fe?.caseOverride || "auto",
    fe?.scaleMode || "live",
    S.feStressOn ? fe?.detailLevel?.() : null, // DMESH-LITE-PEAK: the light level has its own ≈ marks
    S._answerGen || 0,
    S._feReadyGen || 0,
    feStaleSig(),
  ].join("|");
}

function renderEffortPanel() {
  const el = $("effort-panel");
  if (!el) return;
  if (!el._efmk) {
    el._efmk = true;
    el.addEventListener("click", onEffortMark); // TOY-LOADS: ≈ markers in the part panel
  }
  syncMark(document.querySelector("#part-info .pi-name"), S.feStressOn && S.selected ? partAccuracy(S.feStress, S.selected) : null); // VIEW-BLACK
  if (S._legacyAppearance) {
    el.innerHTML = effortPanel();
    return;
  }
  const i = S.cur?.frame ? S.cur.frameIndex : 0;
  const sig = panelSig(i);
  if (!isDrawerOpen("right")) {
    if (sig !== lastPanelSig) panelDirty = true;
    return;
  }
  if (!panelDirty && sig === lastPanelSig) return;
  lastPanelSig = sig;
  panelDirty = false;
  el.innerHTML = effortPanel();
}

function syncTreeLi(li, node, st) {
  let m = li._efmark ?? li.querySelector(".efmark");
  const x = S.effortOn ? st[node] : null;
  if (!x) {
    if (m) {
      m.remove();
      li._efmark = null;
    }
    return;
  }
  if (!m) {
    m = document.createElement("span");
    li.appendChild(m);
    li._efmark = m;
  }
  m.className = `efmark ${x.kind}`;
  m.textContent = x.tag;
  m.dataset.u = x.kind === "value" ? String(x.u) : "";
  m.style.background = x.kind === "value" ? x.colour : NO_SIM_CSS; // no value = plain grey (Gabriel 12-09)
  m.style.color = x.kind === "value" ? tagText(x.colour) : "#fff"; // black or white per colour (>= 4.5:1); white on the no-value grey #6f747c (4.7:1)
  m.title = x.kind === "value" ? `${x.part} · ${x.row}` : x.kind === "none" ? `modelled (${x.parts.join(", ")}), no value here: ${x.why}` : `no model${x.group ? `: ${x.group}` : ""}`;
}

// Part tree tags: "u 0.80", "no value here" or "no model" next to every CAD part while the colours are on.
function markEffortTree(nodes = null) {
  if (!S._legacyAppearance && !isDrawerOpen("left")) {
    treeDirty = true;
    return;
  }
  treeDirty = false;
  syncAccTree(nodes === null);
  const st = S.effort.state;
  if (S._legacyAppearance || nodes === null) {
    for (const [node, li] of treeLis) syncTreeLi(li, node, st);
    return;
  }
  for (const node of nodes) {
    const li = treeLis.get(node);
    if (li) syncTreeLi(li, node, st);
  }
}

// VIEW-BLACK: "≈" after the name of each part whose shown FE field is marked approximate (fe_accuracy.js). Only the
// parts that carry or carried a mark are touched, and only when that set changes.
let accTreeSig = "";
const accTreeNodes = new Set();
function syncAccTree(force = false) {
  const fe = S.feStressOn ? S.feStress : null;
  const now = new Map();
  for (const node of Object.keys(fe?.state || {})) {
    const acc = partAccuracy(fe, node);
    if (acc) now.set(node, acc);
  }
  const sig = [...now].map(([n, a]) => `${n}:${a.level}:${a.note}`).join("|");
  if (!force && sig === accTreeSig) return;
  accTreeSig = sig;
  for (const node of new Set([...accTreeNodes, ...now.keys()])) {
    const li = treeLis.get(node);
    if (li) syncMark(li.querySelector(".pname"), now.get(node) || null);
  }
  accTreeNodes.clear();
  for (const n of now.keys()) accTreeNodes.add(n);
}

function legendSig(i) {
  const fe = S.feStress;
  return [
    i,
    S.effort.liveSerial, // TOY-LOADS: Play's live block
    S.feStress?.liveSerial || 0, // TOY-FE: Play's live FE entry
    S.effortOn && !!S.payload?.effort ? 1 : 0,
    S.effort.mode,
    effortBands(),
    S.feStressOn && !!fe?.hasFields() ? 1 : 0,
    fe?.caseOverride || "auto",
    fe?.scaleMode || "live",
    S.feStressOn ? fe?.detailLevel?.() : null, // DMESH-LITE-PEAK: the light level has its own ≈ marks
    S._answerGen || 0,
    S._feReadyGen || 0,
    feStaleSig(),
  ].join("|");
}

function ensureLegendDelegated(el) {
  if (el._delegated) return;
  el._delegated = true;
  el.addEventListener("change", (e) => {
    const t = e.target;
    if (t.matches("input[name=ef-mode]")) setEffortMode(t.value);
    else if (t.matches(".fe-case-select")) setFeCase(t.value);
    else if (t.matches(".fe-scale-mode")) setFeScaleMode(t.value);
  });
  el.addEventListener("click", onEffortMark);
}

// TOY-LOADS: a click on a ≈ marker (legend or part panel) shows or hides its reason
function onEffortMark(e) {
  const m = e.target.closest?.(".ef-mk");
  if (!m) return;
  S.effort.toggleMark(m.dataset.key);
  renderEffortLegend();
  renderEffortPanel();
}

// TOY-LOADS (Play): Play's live effort block (the toy load module's liveBlock) drawn by the same EffortView code as the
// timeline's: part colours, tree tags, legend list, part panel. null leaves Play's block (the timeline's again).
function liveEffort(block) {
  S.effort.setLive(block);
  // TOY-2D: the 2D windows colour with this block too: they follow it at once (Play writes it at its 10 Hz read-out tick)
  const toy = window.PX2V.toy;
  // PLAY-FIRST-PULL-SMOOTH: not when this same frame still draws them (liveWindows below): they were drawn twice then
  if (block && S.hooks.live.length && toy?.on && toy.live?.payload && !S._windowsDue) runHooks("live", toy.live.payload);
  if (!S.effortOn || !S.payload?.effort) return;
  const changed = S.effort.updateSample(S.cur?.frame ? S.cur.frameIndex : 0);
  markEffortTree(changed);
  renderEffortLegend();
  renderEffortPanel(); // no render of its own: Play renders its moving frames, and the colours change only with motion
}

// TOY-FE (Play): the FE colours from Play's live scales (toy/fe_live.js liveScales): the same FEStressView.paint, the
// same materials and programs, uniforms only. paint is per drawn frame; the legend, panel and tree marks at Play's
// read-out tick (panel = true). null leaves Play's entry (the timeline's scales again).
function liveFe(block, panel = false) {
  if (!S.feStress) return;
  S.feStress.setLive(block);
  if (!block) {
    if (S.feStressOn) refreshEffort();
    return;
  }
  if (!(S.feStressOn && S.feStress.hasFields())) return;
  if (panel) {
    S.feStress.liveSerial = (S.feStress.liveSerial || 0) + 1;
    renderEffortLegend();
    renderEffortPanel();
    syncAccTree();
    return;
  }
  perf.time("toy.fe", () => {
    S.feStress.paint(S.parts, S.look, S.selected, 0, block.payload);
    if (S._feLanded) { // what applyAppearance does after its paint
      S._feLanded = false;
      if (S.limbRoot?.rigs.size) S.limbRoot.applyLook(S.look, S.feStress);
      markEffortTree(null);
    }
    if (S.limbRoot?.rigs.size) syncLimbRoot();
  });
}

function renderEffortLegend() {
  const el = $("effort-legend");
  if (!el) return;
  ensureLegendDelegated(el);
  const i = S.cur?.frame ? S.cur.frameIndex : 0;
  if (!S._legacyAppearance) {
    const sig = legendSig(i);
    if (!isDrawerOpen("right")) {
      if (sig !== lastLegendSig) legendDirty = true;
      return;
    }
    if (!legendDirty && sig === lastLegendSig) return;
    lastLegendSig = sig;
    legendDirty = false;
  } else {
    lastLegendSig = null;
  }
  const feHtml = S.feStressOn && S.feStress?.hasFields() ? S.feStress.legendHtml(i, S.payload) : "";
  let effHtml = "";
  if (!S.payload?.effort) {
    effHtml = `<span class="muted">${S.contract?.kind === "v1" && !S.shot ? "Effort colours need a twin build (Build selector, or ?build=p2_pick): the preset contract carries no effort." : "No effort block in this answer."}</span>`;
  } else if (!S.effortOn) {
    effHtml = `<span class="muted">Effort colours are off (overlay "Effort colours").</span>`;
  } else {
    effHtml = S.effort.legendHtml(i);
  }
  el.innerHTML = feHtml + effHtml;
  if (feHtml) decorateLegend(el, S.feStress, S.feStress.activeEntry(i, S.payload)); // VIEW-BLACK
}

function setEffortMode(mode) {
  S.effort.mode = mode === "peak" ? "peak" : "now";
  refreshEffort();
}

function setFeCase(caseId) {
  if (!S.feStress) return;
  S.feStress.caseOverride = caseId || "auto";
  refreshEffort();
}

function setFeScaleMode(mode) {
  if (!S.feStress) return;
  S.feStress.scaleMode = mode === "baked" ? "baked" : "live";
  refreshEffort();
}

// Repaint, legend and the selection's panel (sample, mode, overlay or answer changed).
function refreshEffort({ hooks = true } = {}) {
  applyAppearance();
  perf.time("appearance.legend", () => renderEffortLegend());
  if ($("effort-panel")) perf.time("appearance.panel", () => renderEffortPanel());
  if (hooks) {
    runHooks("frame", S);
    draw();
  }
}

function onEffortOverlay(on) {
  const want = !!on && !!S.payload?.effort;
  if (want === S.effortOn) return;
  S.effortOn = want;
  queueMicrotask(refreshEffort); // after the overlay pass that called us
}

// VIEW-MESH: which solved mesh each FE part shows (the case the FE colours pick at this sample), its pose and the
// theme's line colour (light edges on a dark or black background).
function syncFeMesh() {
  const i = S.cur?.frame ? S.cur.frameIndex : 0;
  S.feMesh.update(S.parts, S.feStress, S.payload, i);
  const bg = scene.background;
  const dark = bg?.isColor ? 0.2126 * bg.r + 0.7152 * bg.g + 0.0722 * bg.b < 0.35 : document.body.classList.contains("va-dark");
  S.feMesh.sync(dark);
}

// LIMB-ROOT-TWIN: LIMB-ROOT's root and tip fields on the limbs (FE stress), their elements (mesh view), posed with the limb.
function syncLimbRoot() {
  const i = S.cur?.frame ? S.cur.frameIndex : 0;
  const feOn = !!(S.feStressOn && S.feStress?.hasFields());
  const mesh = S.feMesh?.on ? S.feMesh.mat[S.feMesh.drawnAs] : null;
  const lv = S.feStress?.live; // TOY-FE: Play's one live sample
  S.limbRoot.sync({ anim: S.anim, feOn, mesh, feStress: S.feStress, payload: lv ? lv.payload : S.payload, sampleIdx: lv ? 0 : i, look: S.look });
}

function onFeMeshOverlay(on) {
  const want = !!on && !!S.feStress?.hasFields();
  if (!S.feMesh || want === S.feMesh.on) return;
  S.feMesh.setOn(want);
  draw();
}

function onFeStressOverlay(on) {
  const want = !!on && !!S.feStress?.hasFields();
  if (want === S.feStressOn) return;
  S.feStressOn = want;
  if (want && S._feReadyMissed) {
    S._feReadyMissed = false;
    S._feReadyGen = (S._feReadyGen || 0) + 1; // data that landed while FE colours were off
  }
  queueMicrotask(refreshEffort);
}

// FIX-PERF: an FE field, its moving lines or the load scales landed (fe_stress.js onReady). FE loads started while FE
// colours were on keep landing after they are switched off (on a loaded PC, seconds later); with FE colours off nothing
// on screen reads FE data (appearance, legend, panel and the workstation contour all gate on S.feStressOn), so the
// arrival is only noted, and turning FE colours on repaints with it. Before, each late arrival ran the frame hooks and
// a full repaint in the middle of whatever the user was doing (6 frame hooks instead of 1 in the PERF-1 input burst).
function onFeReady() {
  perf.count("fe.ready");
  if (!S.feStressOn) {
    S._feReadyMissed = true;
    perf.count("fe.ready.off");
    return;
  }
  S._feReadyGen = (S._feReadyGen || 0) + 1;
  // PLAY-FIRST-PULL-SMOOTH: Play's running loop paints and draws the landed field in its next frame (liveFe below), not
  // once here and once more there, and it does not place every part again for it
  if (S.feStress.live && window.PX2V.toy?.redrawNext?.()) {
    S._feLanded = true;
    return;
  }
  refreshEffort();
}

// ---------------------------------------------------------------- TWIN-10: arrows the frame forces do not carry
// Latch contacts: the payload's nut-sear and sear-trigger contacts (point, normal, normal force; where latch_contact
// evaluated them), drawn along the normal on the body named by `normal_on`. Hand and trigger finger: the payload
// gives the value only ("point and direction not exported by the sim"); the viewer places the arrow from the
// payload's own words and poses, marked "placed by the viewer" (amber, translucent):
//   hand:   on the lever's radius through the ArmSpacer (the grip; carriage_statics' grip radius is its centroid,
//           216.77 mm) at the radius the force's note gives, normal to the lever, in the sense the grip moves while
//           cocking (sign of the lever angle change over the payload's draw samples);
//   finger: on the trigger blade's front (+x) edge at the finger radius the note gives, from the trigger pivot (the
//           payload's trigger pose origin), normal to that radius, pulling rearward (-x).
// Values are the nearest sample's (never blended); only the placement follows the drawn parts.
const isVec3 = (v) => Array.isArray(v) && v.length === 3 && v.every((x) => typeof x === "number" && Number.isFinite(x));
const noteRadius = (note, what) => {
  const m = new RegExp(`${what} radius ([0-9.]+) mm`).exec(note || "");
  return m ? Number(m[1]) : null;
};
let fingerCad = null; // the finger point on the CAD trigger (CAD pose), found once

function leverCockSign() {
  if (S._cockSign !== undefined) return S._cockSign;
  const a = S.payload.samples.filter((x) => x.phase === "draw" && x.poses?.lever).map((x) => x.poses.lever.angle_deg);
  S._cockSign = a.length > 1 ? Math.sign(a[a.length - 1] - a[0]) || null : null;
  return S._cockSign;
}

function fingerPointCad(pivotCad, r) {
  if (fingerCad && fingerCad.r === r) return fingerCad;
  const trig = S.anim?.rigid?.trigger;
  if (!trig) return null;
  let best = null;
  const v = new THREE.Vector3();
  for (const p of trig.nodes.filter((q) => /^Trigger(Left|Right)$/.test(q.product))) {
    const pos = p.mesh.geometry.attributes.position;
    for (let k = 0; k < pos.count; k++) {
      v.fromBufferAttribute(pos, k);
      const d = Math.hypot(v.x - pivotCad[0], v.z - pivotCad[2]);
      if (Math.abs(d - r) < 0.75 && (!best || v.x > best.x)) best = { x: v.x, z: v.z };
    }
  }
  fingerCad = best ? { r, p: new THREE.Vector3(best.x, 0, best.z) } : null;
  return fingerCad;
}

function computeExtraForces(frLive = null, sampleLive = null) {
  const fr = frLive || S.cur?.frame; // TOY-LEVER: Play passes its live frame and sample (applyLive)
  if (!fr || S.contract?.kind !== "v1") return [];
  const out = [];
  for (const c of fr.contacts || []) {
    if (!["nut_sear", "sear_trigger"].includes(c.key) || !c.evaluated || !isVec3(c.normal_B) || !(c.N > 0)) continue;
    out.push({ key: c.key, family: "latch", on: c.on, at_B: c.at_B, dir_B: c.normal_B, N: c.N, prov: c.prov, basis: c.basis,
      label: `${c.key} <span class="muted">normal on ${c.on || "?"}</span>: ${c.N.toFixed(1)} N ${provChip(c.prov)}${c.basis && c.basis !== "sim" ? ` <span class="muted">${c.basis}</span>` : ""}` });
  }
  const P = sampleLive || S.payload?.samples?.[fr.idx];
  const anim = S.anim;
  for (const f of fr.valueOnly || []) {
    if (!(f.N > 0) || !P?.poses) continue;
    const lbl = (where) => `${f.key} <span class="muted">on ${f.on}</span>: ${f.N.toFixed(1)} N ${provChip(f.prov)} <span class="muted">arrow placed by the viewer (${where}) ${provChip("assumed")}</span>`;
    if (f.key === "hand_on_lever") {
      const pose = P.poses.lever;
      const r = noteRadius(f.note, "grip");
      const sp = S.parts.find((q) => q.product === "ArmSpacer");
      const sgn = leverCockSign();
      if (!pose || !r || !sp || !sgn || !anim?.rigid?.lever?.animated) continue;
      const b = sp.info.bbox_B;
      const c = new THREE.Vector3((b[0][0] + b[1][0]) / 2, 0, (b[0][2] + b[1][2]) / 2).applyMatrix4(anim.rigid.lever.M);
      const piv = new THREE.Vector3(...pose.origin_B);
      const rad = new THREE.Vector3(c.x - piv.x, 0, c.z - piv.z).normalize();
      const at = piv.clone().addScaledVector(rad, r);
      const dir = new THREE.Vector3(...pose.axis_B).cross(rad).multiplyScalar(sgn);
      out.push({ key: f.key, family: "hand", on: "lever", at_B: at.toArray(), dir_B: dir.toArray(), N: f.N, prov: f.prov, basis: f.basis, placed: true,
        label: lbl(`grip radius ${r} mm through the ArmSpacer, normal to the lever, cocking sense`) });
    } else if (f.key === "trigger_finger") {
      const pose = P.poses.trigger;
      const r = noteRadius(f.note, "finger");
      const cad = S.partmap?.parts?.trigger?.cad_pose?.origin_B;
      // TWIN-13: a trigger the part map leaves static (2026-12-04 export, TWIN-13 handoff section 4) keeps its
      // identity matrix, so the arrow sits on the blade as drawn, at the CAD pose, instead of being dropped
      if (!pose || !r || !cad || !anim?.rigid?.trigger) continue;
      const trigStatic = !anim.rigid.trigger.animated && !anim.rigid.trigger.display;
      const fc = fingerPointCad(cad, r);
      if (!fc) continue;
      const at = fc.p.clone().applyMatrix4(anim.rigid.trigger.M);
      at.y = 0;
      const piv = new THREE.Vector3(...pose.origin_B);
      const rad = new THREE.Vector3(at.x - piv.x, 0, at.z - piv.z).normalize();
      const dir = new THREE.Vector3(...pose.axis_B).cross(rad);
      if (dir.x > 0) dir.negate(); // the finger pulls the blade rearward
      out.push({ key: f.key, family: "finger", on: "trigger", at_B: at.toArray(), dir_B: dir.toArray(), N: f.N, prov: f.prov, basis: f.basis, placed: true,
        label: lbl(`finger radius ${r} mm on the blade's front edge, normal to the radius, pulling rearward${trigStatic ? "; trigger not animated: on the blade at its CAD pose" : ""}`) });
    }
  }
  return out;
}

function renderForceFamilies() {
  const el = $("force-families");
  if (!el) return;
  const fr = shownFrame();
  const present = new Set([...(fr?.forces || []).map((f) => familyOf(f.key)), ...shownExtra().map((x) => x.family), ...(fr?.valueOnly || []).map((f) => familyOf(f.key))]);
  const fams = [...FORCE_FAMILIES, OTHER_FAMILY].filter((f) => f !== OTHER_FAMILY || present.has("other"));
  el.innerHTML = fams.map((f) => `<label class="ff ${present.has(f.key) ? "" : "absent"}" title="${present.has(f.key) ? "" : "none at this sample"}"><input type="checkbox" data-family="${f.key}" ${S.forceFamiliesOff.has(f.key) ? "" : "checked"}> ${f.label}</label>`).join("");
  el.querySelectorAll("input[data-family]").forEach((cb) => cb.addEventListener("change", () => setForceFamily(cb.dataset.family, cb.checked)));
}

// PLAY-LOAD-FORCES: the frame and the placed arrows on screen: Play's while it is on, else the timeline's
const shownFrame = () => S.toyFrame || S.cur?.frame || null;
const shownExtra = () => (S.toyFrame ? S.toyExtraForces : S.extraForces);

// TWINCODE-2: the panels that say which arrows there are followed the timeline's cursor only: through Play, and after it,
// they spoke of another state. Written again only when what they say changes
function syncForcePanels() {
  const f = overlays.state.forces, fr = shownFrame();
  const fams = new Set([...(fr?.forces || []), ...(fr?.valueOnly || [])].map((x) => familyOf(x.key)));
  for (const x of shownExtra() || []) fams.add(x.family);
  const sig = `${f.ok}|${overlays.groups.forces.visible}|${[...fams].sort()}`;
  if (sig === S._forcePanels) return;
  S._forcePanels = sig;
  buildOverlayToggles();
  renderForceFamilies();
  renderLegend();
}

function setForceFamily(key, on) {
  if (on) S.forceFamiliesOff.delete(key);
  else S.forceFamiliesOff.add(key);
  overlays.update(overlayCtx());
  renderForceFamilies();
  renderLegend();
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
  // a force arrow is drawn on top of the parts: a click on it pins its label
  const fk = pickForceAt(e.clientX, e.clientY);
  if (fk) {
    pinForce(S.pinnedForce === fk ? null : fk);
    return;
  }
  const hit = pickAt(e.clientX, e.clientY);
  select(hit);
});

// hover over a force arrow: label with value, unit, provenance (values of the nearest sample)
renderer.domElement.addEventListener("pointermove", (e) => {
  const tip = $("force-tip");
  if (e.buttons) {
    tip.hidden = true;
    return;
  }
  const fk = pickForceAt(e.clientX, e.clientY);
  const f = fk && shownFrame()?.forces?.find((x) => x.key === fk);
  const x = fk && !f && shownExtra().find((q) => q.key === fk);
  if (!f && !x) {
    tip.hidden = true;
    return;
  }
  const r = host.getBoundingClientRect();
  tip.innerHTML = f ? forceLabel(f) : x.label;
  tip.style.left = `${e.clientX - r.left + 14}px`;
  tip.style.top = `${e.clientY - r.top + 10}px`;
  tip.hidden = false;
});

function pickForceAt(clientX, clientY) {
  const g = overlays.groups.forces;
  if (!g || !g.visible) return null;
  const arrows = g.children.filter((c) => c.userData.forceKey);
  const extra = g.getObjectByName("force-extra")?.children || [];
  if (!arrows.length && !extra.length) return null;
  const r = renderer.domElement.getBoundingClientRect();
  const ndc = new THREE.Vector2(((clientX - r.left) / r.width) * 2 - 1, -((clientY - r.top) / r.height) * 2 + 1);
  camera.updateMatrixWorld();
  g.updateMatrixWorld(true);
  ray.setFromCamera(ndc, camera);
  const hits = ray.intersectObjects(arrows, true); // the frame's own arrows first (TWIN-2 behaviour)
  if (hits.length) return hits[0].object.parent.userData.forceKey;
  const hx = ray.intersectObjects(extra, true);
  return hx.length ? hx[0].object.parent.userData.extraKey : null;
}

function pinForce(key) {
  S.pinnedForce = key;
  overlays.update(overlayCtx());
  document.querySelectorAll("#tl-readout [data-f]").forEach((el) => el.classList.toggle("pinned", el.dataset.f === key));
  draw();
}

function pickAt(clientX, clientY) {
  const r = renderer.domElement.getBoundingClientRect();
  const ndc = new THREE.Vector2(((clientX - r.left) / r.width) * 2 - 1, -((clientY - r.top) / r.height) * 2 + 1);
  camera.updateMatrixWorld(); // rendering is deferred to the next frame; the pick must not be
  ray.setFromCamera(ndc, camera);
  const hits = ray.intersectObjects(S.parts.filter((p) => p.mesh.visible).map((p) => p.mesh), false);
  return hits.length ? hits[0].object.userData.partNode : null;
}

// ---------------------------------------------------------------- looks
// TWIN-CLEAN-UI (Gabriel 12-13: "remove the engineering display mode from the twin, I never use it"): realistic is the
// only look. setLook stays as the one call that re-applies the look (a page that changes the background calls it).
function setLook() {
  S.look = "realistic";
  applyAppearance();
  if (S.anim) S.anim.setLook(S.look);
  if (S.shot) S.shot.setLook(S.look); // TWIN-GAB5: the bolt follows the look
  document.querySelectorAll("[data-look]").forEach((b) => b.classList.toggle("on", b.dataset.look === S.look));
  document.body.dataset.look = S.look;
  stage.setLook(S.look);
  shadowDirty();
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
      // TWIN-GAB4: a follower (FE mesh follows FE stress) may have changed too: every checkbox shows its state
      box.querySelectorAll("input[data-overlay]").forEach((o) => (o.checked = !!overlays.state[o.dataset.overlay]?.enabled));
      renderLegend();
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
  return {
    contract: S.contract,
    frame: shownFrame(),
    drawFrame: S.toyFrame || S.drawFrame || S.cur?.frame || null,
    groundZ: bbox.min.z - 2,
    look: S.look,
    forceScale: S.forceScale,
    pinnedForce: S.pinnedForce,
    onLegend: (lg) => (S.legend = lg),
    effort: !!S.payload?.effort,
    onEffort: onEffortOverlay,
    feAvailable: !!S.feStress?.hasFields(),
    feWhy: S.feWhy || null, // PLAY-EDGES: why there are none, when the list itself did not load
    onFeStress: onFeStressOverlay,
    onFeMesh: onFeMeshOverlay,
    forceFamiliesOff: S.forceFamiliesOff,
    extraForces: shownExtra(),
  };
}

function wireForceScale() {
  const sel = $("force-scale");
  sel.innerHTML = FORCE_SCALES.map((v) => `<option value="${v}" ${v === S.forceScale ? "selected" : ""}>${v} mm/N (${+(1 / v).toFixed(1)} N per mm)</option>`).join("");
  sel.addEventListener("change", () => {
    S.forceScale = Number(sel.value);
    overlays.update(overlayCtx());
    renderLegend();
    draw();
  });
}

function renderLegend() {
  const el = $("force-legend");
  if (!overlays.groups.forces.visible || !S.legend) {
    el.innerHTML = overlays.state.forces.ok ? "Force arrows are off." : `No arrow here: ${overlays.state.forces.reason || "no force"}.`;
    return;
  }
  const lg = S.legend;
  el.innerHTML = `One scale for every arrow: <b>${lg.scale} mm per N</b>. The arrow by the 50 mm scale bar is <b>${lg.N} N</b> (${+lg.length_mm.toFixed(3)} mm).` +
    `<div>Colour = body the force acts on: <span style="color:#ff453a">carriage</span>, <span style="color:#0a84ff">cams (axle load)</span>, <span style="color:#ffd60a">nut</span>, ` +
    `<span style="color:#bf5af2">trigger</span>, <span style="color:#ff9f0a">sear</span>, <span style="color:#30d158">lever</span>; <span style="color:#f5a524">amber, translucent</span> = mirrored or held value, or an arrow placed by the viewer for a value the sim gives without a point (hand, finger) ${provChip("assumed")}.</div>` +
    `<div>Hover an arrow for its value; click it to pin the label.</div>`;
}

// ---------------------------------------------------------------- timeline
const fmtNum = (v) => (typeof v === "number" ? v.toFixed(Math.abs(v) < 10 ? 3 : 1) : String(v));
const fmtV = (v, unit) => `${fmtNum(v)}${unit ? ` ${unit}` : ""}`;
const esc = (t) => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

const playback = new Playback({
  getU: () => S.u,
  setU: (u) => setU(u),
  onState: () => {
    S.playing = playback.playing;
    $("tl-play").textContent = playback.playing ? "Pause" : "Play";
  },
});

function renderBands() {
  const bar = $("tl-bands");
  bar.innerHTML = "";
  const v1 = S.contract.kind === "v1";
  for (const b of S.bands) {
    const allNo = v1 && b.segments.length > 0 && b.nosim.length === b.segments.length;
    const d = document.createElement("div");
    d.className = `band ${b.n && !allNo ? "" : "empty"} ${b.assumed ? "assumed" : ""}`;
    d.style.left = `${b.u0 * 100}%`;
    d.style.width = `${(b.u1 - b.u0) * 100}%`;
    d.dataset.phase = b.key;
    const sub = !b.n ? "no sim" : b.assumed ? `${b.n} assumed` : allNo ? `${b.n} · no sim` : b.nosim?.length ? `${b.n} · part no sim` : b.n;
    d.title = b.n ? `${b.label}: ${b.n} samples from ${b.sims.join(", ")}${b.note ? ` — ${b.note}` : ""}` : `${b.label}: ${b.note || "no simulation"}`;
    d.innerHTML = `<span>${b.label}</span><small>${sub}</small>`;
    d.addEventListener("click", () => setU(b.n ? uOfFrame(S.bands, b.key, 0) : (b.u0 + b.u1) / 2));
    bar.appendChild(d);
    for (const g of b.nosim || []) {
      const z = document.createElement("div");
      z.className = "nosim-seg";
      z.dataset.seg = `${b.key}.${g.name}`;
      z.style.left = `${g.u0 * 100}%`;
      z.style.width = `${(g.u1 - g.u0) * 100}%`;
      const kin = kinematicOnly(b.key, g.name);
      z.title = `${b.key}.${g.name}: ${kin || "no simulation"}. ${g.description}`;
      z.textContent = kin ? "kinematic only" : "no simulation"; // short: the band is narrow (full words in the title)
      bar.appendChild(z);
    }
  }
  // seams: where two sims meet the jump is kept, not smoothed (one tick per u)
  const byU = {};
  for (const sm of S.contract.seams || []) (byU[sm.u.toFixed(4)] ||= []).push(sm);
  for (const [u, list] of Object.entries(byU)) {
    const t = document.createElement("div");
    t.className = "seam-tick";
    t.style.left = `${Number(u) * 100}%`;
    t.title = `seam at u ${u} (kept, not smoothed):\n` + list.slice(0, 12).map((x) => `${x.between}: ${x.quantity} ${fmtNum(x.before)} → ${fmtNum(x.after)} (${x.delta >= 0 ? "+" : ""}${fmtNum(x.delta)} ${x.unit})`).join("\n") + (list.length > 12 ? `\n… ${list.length - 12} more` : "");
    bar.appendChild(t);
  }
  // TWIN-7: where the contract gives no pose or shape for a moving part, the last one is held
  // (drawn amber); the jump where the contract resumes is listed here, like a seam.
  if (S.anim && S.contract.kind === "v1" && S.anim.payload) {
    const byRange = {};
    // only what the animator draws (the payload's bolt pose is drawn by shot.js, where it exists)
    const drawn = new Set([...Object.keys(S.anim.rigid), ...Object.values(S.anim.limbs).map((x) => x.sid), ...Object.values(S.anim.tubes).map((x) => x.sid)]);
    for (const g of S.anim.gaps.filter((x) => drawn.has(x.id))) (byRange[`${g.i0}-${g.i1}`] ||= { ...g, ids: [] }).ids.push(g.id);
    for (const g of Object.values(byRange)) {
      const z = document.createElement("div");
      z.className = "held-gap";
      z.dataset.gap = `${g.i0}-${g.i1}`;
      z.style.left = `${g.u0 * 100}%`;
      z.style.width = `${Math.max(0.2, (g.u1 - g.u0) * 100)}%`;
      z.title = `samples ${g.i0}-${g.i1} (u ${g.u0.toFixed(4)}-${g.u1.toFixed(4)}): the contract gives no pose or shape for ${g.ids.join(", ")}. ` +
        `The last one is held (assumed); the part jumps where the contract resumes.`;
      bar.appendChild(z);
    }
  }
  if (S.shot) S.shot.renderEvents(bar); // TWIN-9: catch, latched, sear break, string taut, bolt exit, stop peak
  const chips = $("tl-chips");
  chips.innerHTML = "";
  for (const b of S.bands) {
    const c = document.createElement("button");
    c.type = "button";
    c.dataset.phase = b.key;
    const allNo = !b.n || (v1 && b.segments.length > 0 && b.nosim.length === b.segments.length);
    c.className = allNo ? "nosim" : "";
    c.textContent = b.label;
    c.title = allNo ? `${b.label}: no simulation` : `jump to ${b.label}`;
    c.addEventListener("click", () => setU(b.n ? uOfFrame(S.bands, b.key, 0) : (b.u0 + b.u1) / 2));
    chips.appendChild(c);
  }
}

let scrubRaf = 0;
let scrubWantedU = null;
function cancelScrub() {
  if (scrubRaf) {
    cancelAnimationFrame(scrubRaf);
    scrubRaf = 0;
  }
  scrubWantedU = null;
}
function flushScrub() {
  if (scrubRaf) {
    cancelAnimationFrame(scrubRaf);
    scrubRaf = 0;
  }
  const v = scrubWantedU;
  scrubWantedU = null;
  if (v !== null) setU(v);
}
function queueScrubU(u) {
  scrubWantedU = u;
  if (scrubRaf) return;
  scrubRaf = requestAnimationFrame(() => {
    scrubRaf = 0;
    const v = scrubWantedU;
    scrubWantedU = null;
    if (v !== null) setU(v);
  });
}

let timelineWired = false;
function buildTimelineUI() {
  renderBands();
  if (timelineWired) return;
  timelineWired = true;
  // step "any": every sample of every phase is a reachable slider value (a fixed step of 0.0005
  // skipped 102 of 361 stow samples). Arrow keys move by exactly one sample.
  $("tl-slider").step = "any";
  $("tl-slider").addEventListener("input", (e) => queueScrubU(Number(e.target.value)));
  $("tl-slider").addEventListener("change", () => flushScrub());
  $("tl-slider").addEventListener("keydown", (e) => {
    const d = e.key === "ArrowRight" || e.key === "ArrowUp" ? 1 : e.key === "ArrowLeft" || e.key === "ArrowDown" ? -1 : 0;
    if (!d) return;
    e.preventDefault();
    stepFrame(d);
  });
  $("tl-play").addEventListener("click", () => playback.toggle());
  $("tl-prev").addEventListener("click", () => stepFrame(-1));
  $("tl-next").addEventListener("click", () => stepFrame(1));
  const sp = $("tl-speed");
  sp.innerHTML = SPEEDS.map((x) => `<option value="${x}" ${x === 1 ? "selected" : ""}>${x}×</option>`).join("");
  sp.addEventListener("change", () => playback.setSpeed(sp.value));
  $("tl-loop").addEventListener("change", (e) => playback.setLoop(e.target.checked));
  bindKeys(document, { toggle: () => playback.toggle(), step: stepFrame });
}

function useContract(c) {
  S._answerGen = (S._answerGen || 0) + 1;
  S.contract = c;
  S.bands = buildTimeline(c);
  S.lastIdx = null;
  renderBands();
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

function setU(u) {
  cancelScrub();
  S.u = Math.max(0, Math.min(1, u));
  $("tl-slider").value = String(S.u);
  S.cur = frameAt(S.contract, S.bands, S.u);
  const { band, frame } = S.cur;
  const bl = S.cur.blend;
  S.drawFrame = frame && bl ? blendFrame(frame, bl.a, bl.b, bl.t) : frame;
  perf.time("setU.bolt", () => {
    if (S.shot) S.shot.updateBolt(S.cur); // TWIN-9: the bolt at the payload's pose (hidden where it has none); before the parts: the bolt-hold arm rests on it
  });
  perf.time("setU.anim", () => {
    if (S.anim) {
      if (S.contract.kind === "v1" && frame) S.anim.update(S.cur, S.drawFrame);
      else S.anim.reset();
      renderAnimStatus();
    }
    // TOY-SAFE: the safety's slide, an option (?safety=1, or More > Timeline), off by default; else the bolt at its CAD pose
    placeSafetyBolt(S, S.safetyStep && S.contract.kind === "v1" ? SLIDE_MM * stowStep(S.payload, S.u) : 0);
  });
  perf.time("setU.boltCam", () => {
    if (rig.follow) rig.onBolt(boltPoint()); // TWIN-11: the camera rides with the bolt (holds where there is none)
  });
  $("tl-cursor").style.left = `${S.u * 100}%`;
  perf.time("setU.overlays", () => {
    S.extraForces = computeExtraForces();
    overlays.update(overlayCtx());
  });
  const idx = frame ? S.cur.frameIndex : `none:${band.key}`;
  if (idx !== S.lastIdx) {
    // the read-out changes only when the sample under the cursor changes
    S.lastIdx = idx;
    perf.time("setU.readout", () => {
      document.querySelectorAll("#tl-bands .band").forEach((d) => d.classList.toggle("cur", d.dataset.phase === band.key));
      document.querySelectorAll("#tl-chips button").forEach((d) => d.classList.toggle("cur", d.dataset.phase === band.key));
      if (S.contract.kind === "v1" && frame) renderReadoutV1(band, frame);
      else renderReadoutDraft(band, frame);
      if (S.shot && frame) renderShotHud(frame.idx);
      buildOverlayToggles();
      renderForceFamilies();
    });
    if (S.effortOn || S.feStressOn) perf.time("setU.refreshEffort", () => refreshEffort({ hooks: !!S._legacyDoubleHook }));
  }
  perf.time("setU.renderLegend", () => {
    renderLegend();
    if (S._forcePanels) { // Play has written them: the timeline's again
      S._forcePanels = null;
      buildOverlayToggles();
      renderForceFamilies();
    }
  });
  perf.time("setU.hooks", () => runHooks("frame", S));
  shadowDirty();
  draw();
}

// TOY-SHELL: Play mode (off by default). Play places the parts from one live sample in the contract's format
// (toy/live_sample.js) through applyLive, beside setU, which stays the timeline's path. The toy files are imported
// only when Play is entered (?play=1, or the Play link in More > Modes); without it nothing below runs.
// TOY-PERF: opts { fast: true } (Play's frame loop): the Animator's fast path (only what moved is placed again, the bow
// redrawn only when the live sample's bow changed) and the render in this same frame (no frame of latency); without
// opts, the full update (all parts placed, the bow redrawn) and a queued render.
function applyLive(payload, opts = null) {
  const fast = !!opts?.fast;
  const frame = perf.time("toy.parts", () => {
    const f = v1Frame(payload.samples[0], 0, 1, null);
    if (S.anim) S.anim.update({ band: S.cur?.band, frameIndex: 0, frame: f, k: 0, blend: null }, f, fast ? { live: true, shapes: payload.bowSerial } : opts?.reference ? null : { live: true, full: true });
    return f;
  });
  perf.time("toy.overlays", () => {
    if (payload.arrows) { // PLAY-LOAD-FORCES: string, cable, nut and latch forces (toy/arrows.js)
      frame.forces.push(...payload.arrows.forces);
      frame.contacts.push(...payload.arrows.contacts);
    }
    S.toyExtraForces = computeExtraForces(frame, payload.samples[0]); // the hand arrow, placed from the live sample
    S.toyFrame = frame;
    overlays.update(overlayCtx());
    syncForcePanels();
  });
  shadowDirty();
  if (fast && opts.now) drawNow();
  else draw();
  S._windowsDue = payload;
  if (!opts?.windowsLater) liveWindows(); // TOY-2D: the 2D windows follow
  return frame;
}
// PLAY-FIRST-PULL-SMOOTH: the 2D windows of the frame applyLive drew last, if not drawn yet. Play's frame calls it after
// its read-out tick (the tick's effort colours are then in them already).
function liveWindows() {
  const payload = S._windowsDue;
  S._windowsDue = null;
  if (payload && S.hooks.live.length) perf.time("toy.ws2d", () => runHooks("live", payload));
}
// TOY-PERF: Play's lite switch drives the two mechanisms that exist: the FE display's detail level (fe_stress.js
// setDetailLevel: "lite" while on, its own rule again when off) and the renderer's pixel ratio under PIXEL_RATIO_CAP
// (1 while on, min(PIXEL_RATIO_CAP, devicePixelRatio) when off, as at load). Nothing else changes.
function setLiteRender(on) {
  if (S.feStress) S.feStress.setDetailLevel(on ? "lite" : null);
  const pr = on ? Math.min(1, PIXEL_RATIO_CAP, window.devicePixelRatio || 1) : Math.min(PIXEL_RATIO_CAP, window.devicePixelRatio || 1);
  if (renderer.getPixelRatio() !== pr) {
    renderer.setPixelRatio(pr);
    setHatchPixelRatio(pr);
    resize();
  }
  if (S.feStressOn) refreshEffort();
  draw();
  return { on: !!on, pixelRatio: renderer.getPixelRatio(), feDetail: S.feStress?.detailLevel?.() ?? null };
}
// TOY-PERF: PX2V.frameTime(n, true) in Play: the moving frame is one 60 Hz frame of a scripted Play session (pull,
// hold, release, snap-back: toy/perf_play.js), rendered and GPU-synced by the same measureFrameTime
async function playFrameTime(n) {
  const toy = window.PX2V.toy;
  toy.pause(true);
  toy.reset("rest");
  try {
    const r = await measureFrameTime({ renderer, renderFrame: drawNow, n, frame: (i) => toy.scriptFrame(i / 60, 1 / 60) });
    r.moving_frame = "Play: scripted pull, hold, release, snap-back (toy/perf_play.js), 1/60 s per frame";
    return r;
  } finally {
    toy.pause(false);
  }
}
// TOY-PLAY-FIX: one entry at a time (a second click while Play prepares joins the first instead of starting a second
// Play), and a message from the click on: "Play: preparing…" (with the server's bake progress while the lever tables
// are baked), removed when Play is on; a failure stays as a message until clicked. Nothing is shown before a click.
let playEntering = null;
function playMessage(text, isError = false) {
  let m = $("toy-preparing");
  if (!m) {
    m = document.createElement("span");
    m.id = "toy-preparing";
    m.className = "badge";
    m.setAttribute("role", "status");
    m.style.marginLeft = "8px";
    m.addEventListener("click", () => m.dataset.error === "1" && m.remove());
    (document.querySelector("footer.timeline .ws-tl-row") || document.querySelector("footer.timeline") || document.body).append(m);
  }
  m.textContent = text;
  m.dataset.error = isError ? "1" : "0";
  m.title = isError ? "Play could not start (click to close)" : "Play mode is loading: the lever's tables come from the server";
  m.style.cursor = isError ? "pointer" : "";
  return m;
}
// Gabriel 12-20 ~21:00 ("Can't it start calculating the play mode in the background before I activate it"): once the
// twin is up and the page is idle, Play's code is imported and its table packs are asked for once, so a cold server
// starts baking them (once per build) while you look at the timeline; entering Play then finds them ready. The shot
// pack is not asked (its first request starts the server's whole bolt grid). Nothing here touches the page.
const loadToy = () => import("./toy/mode.js"); // the one way in to Play's code (test_toy_shell)
function warmPlaySoon() {
  if (S.contract?.kind !== "v1") return;
  const go = () => {
    loadToy().catch(() => {});
    const b = encodeURIComponent(BUILD || "");
    // one part after the other (the server bakes one background pack at a time); a 202 (baking) is asked again every
    // 5 s, for at most 15 min; any answer other than 202 ends that part
    (async () => {
      const t0 = performance.now();
      for (const part of ["cocking", "lever", "latch", "trigger", "trigger_loads", "bolt_rail", "decock"]) {
        for (;;) {
          if (window.PX2V.toy?.on || performance.now() - t0 > 900e3) return; // Play is up (it asks for itself)
          const r = await fetch(`/api/twin/toy_pack?build=${b}&part=${part}`, { priority: "low" }).catch(() => null);
          if (!r) break;
          r.body?.cancel?.();
          if (r.status !== 202) break;
          await new Promise((ok) => setTimeout(ok, 5000));
        }
      }
    })();
  };
  if (window.requestIdleCallback) requestIdleCallback(go, { timeout: 8000 });
  else setTimeout(go, 3000);
}
function enterPlay() {
  if (window.PX2V.toy?.on) return Promise.resolve(window.PX2V.toy);
  if (playEntering) return playEntering;
  playMessage("Play: preparing…");
  playEntering = enterPlayOnce()
    .then((toy) => {
      $("toy-preparing")?.remove();
      return toy;
    })
    .catch((err) => {
      playMessage(`Play: could not start: ${err.message || err}`, true);
      throw err;
    })
    .finally(() => (playEntering = null));
  return playEntering;
}
async function enterPlayOnce() {
  let wasPlaying = playback.playing; // TOY-POLISH: leaving Play puts the timeline back as it was, playing included
  if (wasPlaying) playback.pause();
  const useLive = (p) => {
    // PLAY-EDGES: started again while Play was preparing (its buttons stay until now): it would run on under Play
    if (playback.playing) {
      wasPlaying = true;
      playback.pause();
    }
    S.anim.useLive(p);
  };
  const { enterPlay: enter } = await loadToy();
  const toy = await enter({ S, host, canvas: renderer.domElement, camera, controls, pickAt, setU, applyLive, liveWindows, build: BUILD,
    useLive, endLive: () => { S._windowsDue = null; S.toyFrame = null; S.toyExtraForces = []; S.anim.endLive(); if (S.hooks.live.length) runHooks("live", null); }, setLiteRender, isSoftware: () => isSoftwareRenderer(renderer),
    liveEffort, effortOn: () => !!(S.effortOn && S.payload?.effort),
    liveFe, feOn: () => !!(S.feStressOn && S.feStress?.hasFields()), feView: () => S.feStress, // TOY-FE
    progress: (text) => playMessage(text), afterLeave: () => wasPlaying && playback.play() });
  // TOY-PERF hooks live under PX2V.toy (TOY-SHELL-FIX): Play adds only toy and applyLive to PX2V (test_toy_shell.py)
  Object.assign(toy, {
    renderNow: drawNow, // TOY-PERF: a render now (tests, frameTime)
    // TOY-PERF (tests): the Animator's own full update of Play's live sample (the timeline's code path)
    animFullUpdate: () => { applyLive(toy.live.payload, { reference: true }); drawNow(); }, // three's own methods: what the fast path is checked against
  });
  Object.assign(window.PX2V, { toy, applyLive });
  return toy;
}

function renderReadoutDraft(band, frame) {
  const ro = $("tl-readout");
  if (!frame) {
    S.shown = { sampleIndex: null, phase: band.key, scalars: {}, forces: {} };
    ro.innerHTML = `<b>${band.label}</b> <span class="badge warn">no simulation</span> <span class="muted">${band.note || ""}</span>`;
    return;
  }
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
    .map(([k, s]) => `<span class="sc" data-k="${k}"><i>${k}</i> <b class="v">${fmtV(s.v, s.unit)}</b> ${provChip(s.prov)}</span>`)
    .join("");
  const lb = Object.entries(frame.labels || {}).map(([k, v]) => `<span class="sc"><i>${k}</i> ${v}</span>`).join("");
  ro.innerHTML = `<b>${band.label}</b> · <span class="mono">${frame.sim}</span> sample ${frame.sample} (${S.cur.k + 1}/${band.n} in phase) ${nv}${notSim}<div class="scs">${sc}${lb}</div>${drawnBy}`;
  S.shown = {
    sampleIndex: S.cur.frameIndex,
    phase: frame.phase,
    scalars: Object.fromEntries(Object.entries(frame.scalars).filter(([, s]) => s.v !== null && s.v !== undefined)
      .map(([k, s]) => [k, { value: s.v, unit: s.unit, provenance: s.prov, source: s.sim, text: fmtV(s.v, s.unit) }])),
    forces: Object.fromEntries((frame.forces || []).map((f) => [f.key, { value_N: f.N, provenance: f.prov, arrow: true }])),
  };
}

// Contract v1 read-out: every value is the payload value of this one sample, formatted.
function renderReadoutV1(band, frame) {
  const c = S.contract;
  const shown = {
    sampleIndex: frame.idx,
    u: frame.u,
    phase: frame.phase,
    segment: frame.segment,
    simulated: frame.simulated,
    holder: frame.holder,
    coord: { ...frame.coord },
    scalars: {},
    forces: {},
  };
  const notSim = (b) => (b && b !== "sim" && b !== "derived" ? ` <span class="muted">${b}</span>` : "");
  const sc = [];
  for (const [k, s] of Object.entries(frame.scalars)) {
    if (s.v === null || s.v === undefined) continue;
    const text = fmtV(s.v, s.unit);
    shown.scalars[k] = { value: s.v, unit: s.unit, provenance: s.prov, basis: s.basis, source: s.sim, text };
    sc.push(`<span class="sc" data-k="${k}" title="${esc(`${s.sim} · basis ${s.basis}`)}"><i>${k}</i> <b class="v">${esc(text)}</b> ${provChip(s.prov)}${notSim(s.basis)}</span>`);
  }
  const fs = [];
  for (const f of frame.forces) {
    shown.forces[f.key] = { value_N: f.N, on: f.on, provenance: f.prov, basis: f.basis, arrow: true, text: fmtV(f.N, "N") };
    fs.push(`<span class="sc ${S.pinnedForce === f.key ? "pinned" : ""}" data-f="${f.key}" title="${esc(`on ${f.on} · ${f.sim} · ${f.note}`)}"><i>${f.key}</i> <b class="v">${fmtV(f.N, "N")}</b> ${provChip(f.prov)}${notSim(f.basis)}</span>`);
  }
  for (const f of frame.valueOnly) {
    shown.forces[f.key] = { value_N: f.N, on: f.on, provenance: f.prov, basis: f.basis, arrow: false, reason: f.reason, text: fmtV(f.N, "N") };
    fs.push(`<span class="sc vo" data-f="${f.key}" title="${esc(`${f.reason}. ${f.note}`)}"><i>${f.key}</i> <b class="v">${fmtV(f.N, "N")}</b> ${provChip(f.prov)}${notSim(f.basis)} <span class="muted">(no arrow: value only)</span></span>`);
  }
  const sims = frame.sources.map((x) => `<span class="mono">${x}</span> ${auditBadge(c, x)}`).join(" ");
  const kin = frame.simulated ? null : kinematicOnly(frame.phase ?? frame.key, frame.segment);
  const nos = frame.simulated
    ? ""
    : kin ? ` <span class="badge warn">${kin}</span> <span class="muted">no load model: motion from the mechanism geometry; ${esc(frame.basis_note)}</span>`
    : ` <span class="badge warn">no simulation</span> <span class="badge assumed">ASSUMED · not simulated</span> <span class="muted">${esc(frame.basis_note)}</span>`;
  const bases = [...Object.values(frame.polyBasis), ...Object.values(frame.pointBasis), ...Object.values(frame.scalars).map((x) => x.basis), ...frame.forces.map((f) => f.basis)];
  const dn = [];
  if (bases.includes("mirrored")) dn.push("the −Y (right) side is the +Y (left) result mirrored");
  if (bases.includes("held")) dn.push(`${bases.filter((b) => b === "held").length} values are held (a sim output shown where that sim did not solve)`);
  if (bases.includes("adapter")) dn.push("the carriage path or a value is written by the adapter");
  dn.push("XZ parts and their forces are placed at y = 0");
  const drawnBy = `<div class="drawn-by">Drawn by assumption: ${dn.join("; ")}. ${provChip("assumed")}</div>`;
  const det = frame.missing.length || frame.notes.length
    ? `<details><summary>${frame.missing.length} missing · ${frame.notes.length} notes</summary><ul>${frame.missing.map((m) => `<li><b>${esc(m.item)}</b>: ${esc(m.reason)} <span class="muted">(${esc(m.owner)})</span></li>`).join("")}${frame.notes.map((n) => `<li>${esc(n)}</li>`).join("")}</ul></details>`
    : "";
  $("tl-readout").innerHTML =
    `<b>${band.label}</b> · <span class="mono">${frame.segment}</span> · sample ${frame.idx + 1}/${frame.n_samples} (${S.cur.k + 1}/${band.n} in phase) · ` +
    `<span class="mono">${frame.coord.name} ${esc(fmtV(frame.coord.value, frame.coord.unit === "-" ? "" : frame.coord.unit))}</span> · holder ${frame.holder ?? "—"}${nos} · ${sims}` +
    `<div class="scs">${sc.join("")}</div><div class="scs forces">${fs.join("")}</div>${drawnBy}${det}`;
  document.querySelectorAll("#tl-readout [data-f]").forEach((el) => el.addEventListener("click", () => pinForce(S.pinnedForce === el.dataset.f ? null : el.dataset.f)));
  S.shown = shown;
}

// What the read-out shows, as data (a copy). Tests compare it with the payload sample.
function readouts() {
  return S.shown ? JSON.parse(JSON.stringify(S.shown)) : null;
}

function sampleIndex() {
  return S.cur?.frame ? S.cur.frameIndex : null;
}

function setSample(i) {
  if (S.contract.kind === "v1") setU(S.contract.frames[i].u);
}

// TWIN-7: the matrix applied to a rigid part's nodes now (row-major 4x4, 16 numbers, mm); null
// for a part that is not rigid. Identity = the CAD Load pose.
function partMatrix(id) {
  return S.anim ? S.anim.partMatrix(id) : null;
}

// ---------------------------------------------------------------- run + contract
async function loadRun() {
  if (BUILD) await loadBuild();
  else await loadPresetRun();
  finishRun();
}

// TWIN-9: build mode. The checks and the bolt design come from GET /api/twin/run_info, the timeline from
// POST /api/twin/timeline (one shot setting); S.run carries only what the page reads from /api/run.
async function loadBuild() {
  const wait = (t) => {
    $("run-badge").textContent = `Twin: ${t}`;
    $("run-badge").className = "badge warn";
    if (!document.body.dataset.ready) loadCard.step("warm", `The server is preparing build ${BUILD} (first start about a minute, then seconds): ${t.replace(/^build \S+ warming: /, "")}`);
  };
  loadCard.step("info", `Asking the server for build ${BUILD}`);
  const shot = new ShotMode({ build: BUILD, scene, onPayload: applyPayload, onWait: wait, draw });
  S.shot = shot;
  shot.setLook(S.look);
  S.overrides = {};
  document.body.classList.add("build-mode");
  await fillBuildSelect(shot);
  const info = await shot.loadInfo();
  S.run = {
    preset_name: info.preset_name,
    cad_version: info.cad_version,
    checks: info.checks,
    design: { limbs_strings: { limb_width_mm: info.design_limb_width_mm } },
    sims: {},
    build: info,
  };
  S.request = { build: BUILD, ...TWIN_REQUEST };
  loadCard.step("timeline", `Computing the timeline of ${BUILD}: 250 gr bolt, string EA ${shot.req.ea_kN} kN`);
  await shot.request(); // the first shot setting: 250 gr, the build's EA (300 kN on p2_pick, 222.5 on p2_sized)
  if (!S.payload) throw new Error(`twin timeline of ${BUILD} not loaded: ${shot.error || "no answer"}`);
  try {
    const names = (await (await fetch("/api/presets")).json()).names;
    const sel = $("preset-3d");
    if (!sel) throw new Error("no preset picker on this page"); // TWIN-REVIEW-FIX: the va page has none (link and API only)
    sel.innerHTML = `<option value="" selected>—</option>` + names.map((n) => `<option>${n}</option>`).join("");
    sel.addEventListener("change", () => {
      if (!sel.value) return;
      const q = new URLSearchParams(location.search);
      q.set("preset", sel.value);
      q.delete("build");
      location.search = q.toString();
    });
  } catch (_) {
    /* preset list is a convenience */
  }
}

async function fillBuildSelect(shot) {
  const sel = $("build-3d");
  if (!sel) return;
  let names = [BUILD || "p2_sized"];
  let def = "p2_sized";
  try {
    const b = shot ? await shot.builds() : await (await fetch("/api/twin/builds")).json();
    if (b) {
      names = b.builds.map((x) => x.name);
      def = b.default;
    }
  } catch (_) {
    /* the list is a convenience */
  }
  sel.innerHTML = (BUILD ? "" : `<option value="" selected>— (preset view)</option>`) +
    names.map((n) => `<option value="${n}" ${n === BUILD ? "selected" : ""}>${n}${n === def ? " (default)" : ""}</option>`).join("");
  sel.title = `twin builds (data/twin/builds/); default ${def}`;
  sel.addEventListener("change", () => {
    if (!sel.value) return;
    const q = new URLSearchParams();
    q.set("build", sel.value);
    if (params.has("embed")) q.set("embed", params.get("embed")); // TWIN-11: stay embedded in the main app
    location.search = q.toString();
  });
}

// TWIN-GAB4 item 1: the cam tracks and the knob eye the wrapped strings are drawn from (animate.js setWrapGeometry),
// fetched once per build after its answer (the build is warm by then; 202 retried). Until they arrive, or on an error,
// the strings end at the cam tangent points as before (S.wrapError says why).
async function loadWrapGeometry(p) {
  const b = p?.twin_request?.build;
  if (!S.anim || !b || S._wrapBuild === b) return;
  S._wrapBuild = b;
  const url = `/api/twin/mechanism_geometry?build=${encodeURIComponent(b)}`;
  try {
    for (let k = 0; k < 90; k++) {
      const { r, mg } = await withRetry(async () => { // PLAY-EDGES: a failed request asked again
        const a = await fetch(url);
        return { r: a, mg: a.status === 202 ? null : await answerJSON(a, url) };
      });
      if (r.status === 202) {
        await new Promise((ok) => setTimeout(ok, 2000));
        continue;
      }
      if (S._wrapBuild !== b) return;
      pageNotice("wrap", null);
      S.anim.setWrapGeometry(mg);
      S.wrapError = S.anim.wrapGeo ? null : "no cam tracks for this build";
      const toy = window.PX2V.toy;
      if (toy?.on && toy.live?.payload) applyLive(toy.live.payload); // PLAY-EDGES: Play's bow, not the timeline's, gets them
      else if (S.cur && S.anim.payload && S.contract?.kind === "v1") S.anim.update(S.cur, S.drawFrame);
      shadowDirty();
      return;
    }
    throw new Error("still warming");
  } catch (e) {
    S.wrapError = `string wrap not drawn: ${e.message}`;
    pageNotice("wrap", "The string on the cams did not load, so it is drawn ending at the cams' edge: the server did not answer. Reload the page.");
    S._wrapBuild = null;
  }
}

// A twin answer arrived (first load or a new shot setting): re-read it; the cursor keeps its u.
function applyPayload(p) {
  S._answerGen = (S._answerGen || 0) + 1;
  S.payload = p;
  S.contract = readV1(p, S.run);
  S.bands = buildTimeline(S.contract);
  S.lastIdx = null;
  S._cockSign = undefined;
  S.effort.setPayload(p, S.parts); // TWIN-10: rows and grey list of this answer onto the CAD parts
  if (S.feStress?.hasFields() && p?.twin_request) S.feStress.loadScales(p.twin_request, p.fe_scales);
  // PLAY-EDGES: an answer that lands while Play is on becomes the timeline Play leaves to; the parts stay Play's
  const live = S.anim?.livePayload() || null;
  if (live) S.anim.endLive();
  if (S.anim) S.anim.usePayload(p);
  mergeOutlines(); // TOY-OUTLINE
  if (live) S.anim.useLive(live);
  loadWrapGeometry(p);
  shadowDirty();
  runHooks("payload", p);
  if (timelineWired) {
    renderBands();
    redrawAll();
  }
}

function renderShotHud(idx) {
  const P = S.payload;
  S.hud = hudData(P.samples[idx], idx, P, S.run.checks);
  renderHud($("hud-body"), S.hud);
  if (S.shown) S.shown.hud = S.hud;
  $("hud-checks-link")?.addEventListener("click", (e) => {
    e.preventDefault();
    const cb = document.querySelector("#overlay-toggles input[data-overlay=checks]");
    if (cb && !cb.checked) cb.click();
    $("checks-panel").hidden = false;
    $("checks-panel").scrollIntoView({ block: "nearest" });
  });
  S.shot.renderClock(P.samples[idx]);
}

async function loadPresetRun() {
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
  loadCard.step("run", `Running the simulations for preset ${preset}${Object.keys(overrides).length ? ` + ${Object.keys(overrides).length} override(s)` : ""} (first run about 10 s)`);
  // /api/run gives the checks, the design (limb width note) and the draft fallback; the cycle
  // contract v1 is asked for the same preset and overrides (the engine caches the run).
  const r = await fetch("/api/run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ preset, overrides }),
  });
  if (!r.ok) throw new Error(`/api/run failed: ${r.status}`);
  S.run = await r.json();
  try {
    const sel = $("preset-3d");
    if (!sel) throw new Error("no preset picker on this page"); // TWIN-REVIEW-FIX: the va page has none (link and API only)
    const names = (await (await fetch("/api/presets")).json()).names;
    sel.innerHTML = names.map((n) => `<option ${n === preset ? "selected" : ""}>${n}</option>`).join("");
    sel.addEventListener("change", () => {
      const q = new URLSearchParams(location.search);
      q.set("preset", sel.value);
      q.delete("overrides"); // overrides belong to the preset they were made on
      q.delete("build");
      location.search = q.toString();
    });
  } catch (_) {
    /* preset list is a convenience */
  }
  const cad = cadFromMesh();
  S.request = { preset, overrides, ...V1_READS.request };
  loadCard.step("timeline", "Building the cycle timeline (241 samples)");
  const got = await loadCycle(S.run, cad, { preset, overrides }, params.get("contract") === "draft" ? "draft" : "v1");
  S.contract = got.contract;
  S.payload = got.payload;
  S.bands = buildTimeline(S.contract);
  if (S.anim && S.contract.kind === "v1" && S.payload) {
    S.anim.usePayload(S.payload);
    mergeOutlines(); // TOY-OUTLINE
    loadWrapGeometry(S.payload);
  }
  fillBuildSelect(null);
}

// Badges and notes, both modes.
function finishRun() {
  const cad = cadFromMesh();
  const overrides = S.overrides || {};
  meshBadge();
  markTree();
  const ovKeys = Object.keys(overrides);
  $("run-badge").textContent = `Sims: preset ${S.run.preset_name}${ovKeys.length ? ` + ${ovKeys.length} override${ovKeys.length > 1 ? "s" : ""}` : ""} · CAD snapshot ${S.run.cad_version} · contract ${S.contract.version} (${S.contract.source})`;
  if (S.shot) {
    $("run-badge").className = "badge";
    $("run-badge").textContent = `Twin build ${BUILD} (${S.run.preset_name}) · CAD snapshot ${S.run.cad_version} · contract ${S.contract.version} (POST /api/twin/timeline)`;
    $("run-badge").title = S.run.build?.label || "";
  }
  if (ovKeys.length) $("run-badge").classList.add("warn");
  const na = notAuditedSims(S.contract);
  $("nv-badge").textContent = na.length ? `${na.length} sims NOT AUDITED · none validated` : "all sims audited · none validated";
  $("nv-badge").className = `badge ${na.length ? "nv" : "aud"}`;
  $("nv-badge").title = na.length
    ? `No current audit for: ${na.join(", ")}. A simulation is shown as audited only when the contract says so; none is physically validated.`
    : "Audited means the simulation passed its audit. Nothing here is physically validated.";
  const notes = [];
  if (S.contract.kind !== "v1") notes.push(`<span class="badge warn">draft</span> Cycle contract v1 not used: ${esc(S.contract.fallback_reason || "")}. Showing the VIS-01 draft adapter.`);
  if (S.shot) {
    const b = S.run.build;
    notes.push(`<span class="badge ok">twin</span> Build <b>${esc(BUILD)}</b>: ${esc(b.label || "")}. Loading phases are the build's run (run_build); launch and after-shot are shot_dynamics' timeline of the shot set below the timeline (bolt mass, dry fire, string EA ${provChip("assumed")}), re-run by the API on the build's cached family. ` +
      `Checks: ${esc(b.checks_basis)}. HUD values are payload fields of the sample under the cursor or of the shot's point result; nothing is computed in the page.`);
  }
  if (S.contract.problems?.length) {
    notes.push(`<span class="badge fail">payload</span> ${S.contract.problems.length} field problems in the contract payload: ${S.contract.problems.slice(0, 5).map(esc).join("; ")}`);
  }
  if (ovKeys.length) {
    notes.push(`<span class="badge warn">overrides</span> This is preset ${S.run.preset_name} with ${ovKeys.length} parameter${ovKeys.length > 1 ? "s" : ""} changed: ` +
      ovKeys.map((k) => `<span class="mono">${k} = ${JSON.stringify(overrides[k])}</span>`).join(", ") + ".");
  }
  if (S.anim && S.contract.kind === "v1") {
    const lbs = Object.values(S.anim.limbs);
    notes.push(`Geometry is the CAD export (Load pose) moved by the contract: ${Object.values(S.anim.rigid).filter((r) => r.animated).length} rigid parts by pose(u) ∘ cad_pose⁻¹ (part map ${S.partmap.mesh.id}), ` +
      `${lbs.length} limbs bent onto the contract's centreline (${lbs[0]?.crownRoot ? "root bent on the rear holder and the crown as simulated" : "clamped root static"}, straight tip on the limb-tip pose), CAD string bodies hidden and drawn as ${Object.keys(S.anim.tubes).length} tubes along the contract shapes (the sims' centrelines), ${stringNote()}. ` +
      `Poses the contract does not give are held from the last sample (amber on the timeline). Outlines are the CAD's.`);
  } else {
    notes.push(`Geometry is the CAD export, static in its exported pose (Load)${S.partmapError ? `: ${esc(S.partmapError)}` : ": the draft reader has no poses"}; overlays are drawn at simulated positions.`);
  }
  if (S.contract.kind === "v1") {
    const nos = S.contract.segments.filter((g) => !g.simulated).map((g) => `${g.phase}.${g.name}`);
    notes.push(`Contract v1: ${S.contract.frames.length} samples, ${nos.length} segments with no simulation (${nos.join(", ")}), ${S.contract.seams.length} seams kept as jumps (red ticks on the timeline).`);
  }
  const wCad = cad.limb_width_cad_mm;
  const wPre = S.run.design?.limbs_strings?.limb_width_mm;
  if (wCad && wPre && Math.abs(wCad - wPre) > 0.1) {
    notes.push(`CAD limb width ${wCad.toFixed(1)} mm ≠ preset ${wPre.toFixed(1)} mm: this STEP is older than the preset.`);
  }
  // Pose check: simulated full-draw cam axle vs the CAD axle dowel.
  const axle = S.parts.find((p) => p.product === "6X25" && p.info.bbox_B[0][1] > 0);
  let a = null;
  let prov = "assumed";
  if (S.contract.kind === "v1") {
    // full draw = the sample with the largest draw_mm where the cam pose is the sim's own
    let best = null;
    for (const f of S.contract.frames) {
      const d = f.scalars.draw_mm?.v;
      if (f.pointBasis.cam_left === "sim" && typeof d === "number" && (!best || d > best.scalars.draw_mm.v)) best = f;
    }
    if (best) {
      a = best.points.cam_left;
      prov = best.scalars.draw_mm.prov;
    }
  } else {
    const draw = S.contract.phases.find((p) => p.key === "draw");
    if (draw && draw.frames.length) {
      const fr = S.contract.frames[draw.frames[draw.frames.length - 1]];
      a = fr.points.cam_axle_pY_B;
      prov = fr.scalars.hook_N.prov;
    }
  }
  if (a && axle) {
    const b = axle.info.bbox_B;
    const c = [(b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2];
    const d = Math.hypot(a[0] - c[0], a[1] - c[1]);
    S.poseCheck = { sim_axle_B: [a[0], a[1]], cad_axle_B: c, d_mm: d, preset: S.run.preset_name };
    const cls = d > 1.0 ? "warn" : "ok";
    notes.push(`<span class="badge ${cls}">pose</span> Sim full-draw cam axle (${a[0].toFixed(2)}, ${a[1].toFixed(2)}) vs CAD Load axle (${c[0].toFixed(2)}, ${c[1].toFixed(2)}): <b>${d.toFixed(2)} mm</b> ${provChip(prov)}${d > 1.0 ? " — the simulated design and this CAD export differ: parts are placed where the simulation puts them, with the CAD's outlines." : ""}`);
  }
  $("notes").innerHTML = notes.map((n) => `<div>${n}</div>`).join("") +
    `<details><summary>Contract assumptions (${S.contract.assumptions?.length || 0})</summary><ul>${(S.contract.assumptions || []).map((x) => `<li>${x} ${provChip("assumed")}</li>`).join("")}</ul></details>`;
}

// ---------------------------------------------------------------- self-test (headless checks)
const positive = (t) => /validated/i.test(t) && !/(not|none) validated/i.test(t);

async function selftest() {
  const res = {};
  res.parts_loaded = S.parts.length;
  res.parts_in_manifest = S.manifest.n_parts;
  res.missing = S.errors.length;
  res.frame_check = S.manifest.frame_check.status;
  res.bbox_B = [bbox.min.toArray().map((v) => +v.toFixed(2)), bbox.max.toArray().map((v) => +v.toFixed(2))];
  // the realistic look (the only one since TWIN-CLEAN-UI) gives the aluminium its PBR material
  const p0 = S.parts.find((p) => p.materialClass === "aluminium");
  setLook("realistic");
  res.real_material = p0.mesh.material.type;
  res.look_buttons = document.querySelectorAll("button[data-look]").length; // TWIN-CLEAN-UI: the look toggle is gone
  res.real_env = !!scene.environment;
  // selection by name and by picking the centre of the selected part's bbox on screen
  const target = S.byNode["NutV2#1"] ? "NutV2#1" : S.parts[0].node;
  select(target);
  res.selected = S.selected;
  res.selected_emissive = S.byNode[target].mesh.material.emissive?.getHexString();
  select(null);

  // --- the VIS-01 draft adapter, kept as the fallback reader: its own checks against /api/run
  // (frame counts, raw sim values, the Return replay marked assumed). The page shows contract v1.
  const main = S.contract;
  S.draft = S.draft || (main.kind === "draft" ? main : adaptRunToDraft(S.run, cadFromMesh()));
  useContract(S.draft);
  res.draft_checked_on = "VIS-01 draft adapter (fallback reader) from /api/run";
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
  const nonsimSimulated = (frames) => frames.filter((f) => f.basis !== "sim" && Object.values(f.scalars).some((s) => s.prov !== "assumed")).length;
  res.simulated_in_nonsim_frames = nonsimSimulated(S.contract.frames);
  res.ui_validated_claims = 0;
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
  useContract(main);

  // --- what the page shows: contract v1
  res.contract_kind = S.contract.kind;
  res.contract_version = S.contract.version;
  res.phases = S.bands.map((b) => `${b.key}:${b.n}`);
  res.simulated_in_nonsim_frames += nonsimSimulated(S.contract.frames);
  setU(uOfFrame(S.bands, "draw", S.bands.find((b) => b.key === "draw").n - 1));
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

  if (S.contract.kind === "v1") await selftestV1(res);
  else res.v1 = { error: S.contract.fallback_reason || "contract v1 not loaded" };
  await selftestAnim(res);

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
  // click-pick: find a pixel the raycaster maps to the target (and no force arrow covers), then click it
  setView("iso");
  const pickTarget = S.byNode["LeftCam#1"] ? "LeftCam#1" : S.parts[0].node;
  let px = null;
  for (const st of [24, 6]) {
    for (let y = rect.top + 10; y < rect.bottom - 10 && !px; y += st) for (let x = rect.left + 10; x < rect.right - 10; x += st) if (pickAt(x, y) === pickTarget && !pickForceAt(x, y)) { px = [x, y]; break; }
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
  // scale bar readable (WCAG contrast ratio against the background; 3.0 = graphics minimum)
  const lum = (c) => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b; // THREE.Color is linear
  const contrast = () => {
    const bar = overlays.groups.frame.getObjectByName("scale-bar");
    if (!bar) return 0;
    const a = lum(bar.material.color), b = lum(scene.background);
    return +((Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)).toFixed(2);
  };
  res.scale_contrast = { realistic: contrast() };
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
  // held points (nut, sear, trigger outside the latch window) are amber and labelled held
  const heldPts = Object.entries(S.cur.frame.pointShort || {}).filter(([, v]) => v === "held").map(([k]) => k);
  res.held_points = heldPts;
  res.held_point_labels = [...document.querySelectorAll(".ov-label.pt.derived")].filter((e) => /held/.test(e.innerText) && e.querySelector(".prov-assumed")).length;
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
  flushScrub();
  res.slider_input = [S.cur.band.key, S.cur.k, kMid];
  sl.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true, cancelable: true }));
  res.slider_key = [S.cur.band.key, S.cur.k, kMid + 1];
  setU(uOfFrame(S.bands, "draw", S.bands.find((b) => b.key === "draw").n - 1));

  res.pass_inputs =
    res.orbit_moved_mm > 50 && res.orbit_radius_change_mm < 0.01 && res.orbit_selected_nothing &&
    res.click_selected === pickTarget && res.click_tree === pickTarget && res.click_info === pickTarget &&
    res.real_material === "MeshStandardMaterial" && res.look_buttons === 0 &&
    res.toggle_simlines[0] === false && res.toggle_simlines[1] === true && res.toggle_simlines[2] > 0 && res.toggle_simlines[3] === false &&
    res.toggle_provenance[1] === !res.toggle_provenance[0] && res.toggle_provenance[2] === res.toggle_provenance[0] &&
    res.slider_unreachable === 0 && res.slider_input[1] === kMid && res.slider_key[1] === kMid + 1 &&
    res.scale_contrast.realistic >= 3;
  res.pass_truth =
    res.audit_no_registry === false && res.audit_missing_entry === false && res.audit_truthy_not_true === false && res.audit_true === true &&
    /not audited/.test(res.badge_missing_entry) && res.ui_validated_claims === 0 &&
    res.simulated_in_nonsim_frames === 0 &&
    (!rb.n || (res.return_basis === "reversed" && res.return_band_assumed && res.other_bands_assumed === 0 && res.return_chips_simulated === 0 && res.return_chips_assumed >= 5 && res.return_flagged)) &&
    res.mirror_derived > 0 && res.mirror_dashed && res.mirror_labels === res.mirror_derived && res.draw_readout_says_mirror &&
    res.held_point_labels === res.held_points.length;
  res.pass_v1 = res.contract_kind === "v1" && res.v1?.pass === true;
  res.pass_anim = res.anim?.pass === true;
  res.pass =
    res.pass_anim &&
    res.pass_inputs &&
    res.pass_truth &&
    res.pass_v1 &&
    res.parts_loaded === res.parts_in_manifest &&
    res.missing === 0 &&
    res.frame_check === "PASS" &&
    res.real_material === "MeshStandardMaterial" && // TWIN-CLEAN-UI: was the engineering material and its edges
    res.selected === target &&
    res.frames_total === res.frames_expected &&
    res.draw100_hook_N === res.draw100_hook_N_run &&
    res.trig0_N_ns === res.trig0_N_ns_run &&
    res.phases.length === 9 &&
    res.external_scripts === 0;
  $("selftest").textContent = JSON.stringify(res);
  return res;
}

// Contract v1 steps (TWIN-2): read-outs equal the payload, numbers never interpolated,
// unsimulated segments say so, marks kept, playback, phase chips, arrows and their legend.
async function selftestV1(res) {
  const v = {};
  res.v1 = v;
  // the reference: the payload fetched again with the same request, independent of the reader
  const r = await fetch("/api/cycle", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(S.request) });
  const P = await r.json();
  const fr = S.contract.frames;
  v.samples = [P.samples.length, fr.length];
  v.problems = S.contract.problems;
  const segOf = (f) => `${f.phase}.${f.segment}`;
  const first = (seg) => fr.findIndex((f) => segOf(f) === seg);
  const drawI = fr.filter((f) => f.phase === "draw").map((f) => f.idx);

  // 1. readouts() equals the payload sample at three indices, and the page shows those values
  const picks = [drawI[Math.floor(drawI.length / 2)], first("trigger_pull.trigger_pull") + 2, first("stow.return_cocked") + 1];
  v.readouts = [];
  for (const i of picks) {
    setSample(i);
    const ro = readouts();
    const s = P.samples[i];
    const bad = [];
    if (sampleIndex() !== i || ro.sampleIndex !== i || ro.u !== s.u || ro.phase !== s.phase || ro.segment !== s.segment) bad.push("index/u/segment");
    for (const [k, x] of Object.entries(s.scalars)) {
      const y = ro.scalars[k];
      if (x.value === null || x.value === undefined) {
        if (y) bad.push(`null shown ${k}`);
        continue;
      }
      if (!y) {
        bad.push(`not shown ${k}`);
        continue;
      }
      if (y.value !== x.value || y.unit !== x.unit || y.provenance !== x.provenance || y.basis !== x.basis || y.source !== x.source) bad.push(`${k}: ${y.value} vs ${x.value}`);
      const span = document.querySelector(`#tl-readout .sc[data-k="${k}"] .v`);
      if (!span || span.textContent !== fmtV(x.value, x.unit)) bad.push(`text ${k}: ${span?.textContent}`);
    }
    for (const k of Object.keys(ro.scalars)) if (!(k in s.scalars)) bad.push(`extra ${k}`);
    for (const f of s.forces) {
      const y = ro.forces[f.id];
      if (!y || y.value_N !== f.value_N || y.provenance !== f.provenance || y.basis !== f.basis || y.on !== f.on) bad.push(`force ${f.id}`);
      const span = document.querySelector(`#tl-readout [data-f="${f.id}"] .v`);
      if (!span || span.textContent !== fmtV(f.value_N, "N")) bad.push(`force text ${f.id}`);
    }
    if (Object.keys(ro.forces).length !== s.forces.length) bad.push("force count");
    v.readouts.push({ i, seg: `${s.phase}.${s.segment}`, n_scalars: Object.keys(ro.scalars).length, n_forces: s.forces.length, bad });
  }
  v.readouts_ok = v.readouts.length === 3 && v.readouts.every((x) => x.bad.length === 0 && x.n_scalars >= 5);

  // 2. between two samples of one segment: drawing blended, numbers from ONE sample
  const ia = drawI[10];
  const A = P.samples[ia];
  const B = P.samples[ia + 1];
  const differ = Object.keys(A.scalars).filter((k) => typeof A.scalars[k].value === "number" && typeof B.scalars[k]?.value === "number" && A.scalars[k].value !== B.scalars[k].value);
  setU(A.u + 0.4 * (B.u - A.u));
  const r1 = readouts();
  const blend1 = S.drawFrame?.blended ?? 0;
  const nockA = fr[ia].points.nock?.[0];
  const nockB = fr[ia + 1].points.nock?.[0];
  const nock1 = S.drawFrame?.points?.nock?.[0];
  setU(A.u + 0.6 * (B.u - A.u));
  const r2 = readouts();
  v.mid = { i: ia, idx: [r1.sampleIndex, r2.sampleIndex], blend: blend1, differ: differ.length, nock: [nockA, nock1, nockB] };
  v.mid_ok = differ.length > 0 && r1.sampleIndex === ia && r2.sampleIndex === ia + 1 &&
    differ.every((k) => r1.scalars[k].value === A.scalars[k].value && r2.scalars[k].value === B.scalars[k].value) &&
    blend1 > 0.3 && blend1 < 0.5 && nock1 > Math.min(nockA, nockB) && nock1 < Math.max(nockA, nockB);

  // 3. unsimulated segments say "no simulation" (or "unloaded, kinematic only"), on the read-out and on the timeline
  v.nosim = P.segments.filter((g) => !g.simulated).map((g) => {
    const i = fr.findIndex((f) => f.phase === g.phase && f.segment === g.name);
    setSample(i);
    const t = $("tl-readout").innerText;
    const z = document.querySelector(`#tl-bands .nosim-seg[data-seg="${g.phase}.${g.name}"]`);
    return { seg: `${g.phase}.${g.name}`, i, says: /no simulation|kinematic only/.test(t), chips_simulated: $("tl-readout").querySelectorAll(".prov-simulated").length, band: !!z && /no simulation|kinematic only/.test(z.textContent) };
  });
  v.nosim_ok = v.nosim.length >= 3 && v.nosim.every((x) => x.i >= 0 && x.says && x.chips_simulated === 0 && x.band);
  setSample(drawI[5]);
  v.sim_sample_says_no_sim = /no simulation/.test($("tl-readout").innerText);

  // 4. force arrows at full draw of the draw segment: one scale, legend equal, marks kept
  setU(uOfFrame(S.bands, "draw", S.bands.find((b) => b.key === "draw").n - 1));
  const arrowsNow = () => overlays.groups.forces.children.filter((c) => c.userData.forceKey);
  const per = (a) => arrowLength(a) / Math.abs(a.userData.N);
  const legendCheck = () => {
    const leg = overlays.groups.forces.getObjectByName("force-legend");
    const arr = arrowsNow();
    const L = per(leg);
    return {
      scale: S.forceScale,
      legend_N: leg.userData.N,
      legend_mm: arrowLength(leg),
      legend_per_N: L,
      arrows: arr.length,
      max_rel_dev: Math.max(...arr.map((a) => Math.abs(per(a) - L) / L)),
      legend_equals_scale: Math.abs(L - S.forceScale) < 1e-12,
      label: [...document.querySelectorAll(".ov-label.scale")].some((e) => e.textContent === `${leg.userData.N} N`),
      panel: $("force-legend").innerText.includes(`${leg.userData.N} N`) && $("force-legend").innerText.includes(`${S.forceScale} mm per N`),
    };
  };
  const frm = S.cur.frame;
  v.arrows_expected = frm.forces.filter((f) => Math.abs(f.N) * S.forceScale >= MIN_ARROW_MM).length;
  v.legend = [legendCheck()];
  const arr = arrowsNow();
  v.arrow_marks = arr.map((a) => [a.userData.forceKey, a.userData.basis, a.userData.colour === NOT_SIM_COLOUR]);
  v.marks_ok = arr.length > 0 && arr.some((a) => a.userData.basis === "mirrored") &&
    arr.every((a) => (a.userData.basis === "sim" || a.userData.basis === "derived") !== (a.userData.colour === NOT_SIM_COLOUR));
  v.value_only = frm.valueOnly.map((f) => f.key);
  v.value_only_shown = frm.valueOnly.every((f) => /no arrow/.test(document.querySelector(`#tl-readout [data-f="${f.key}"]`)?.innerText || ""));
  const fsel = $("force-scale");
  fsel.value = "0.05";
  fsel.dispatchEvent(new Event("change", { bubbles: true }));
  v.legend.push(legendCheck());
  // hover shows the label, a click pins it (values of the sample)
  setView("iso");
  const longest = arrowsNow().sort((a, b) => arrowLength(b) - arrowLength(a))[0];
  const mid = longest.localToWorld(new THREE.Vector3(0, arrowLength(longest) * 0.6, 0)).project(camera);
  const rc = renderer.domElement.getBoundingClientRect();
  const hx = rc.left + ((mid.x + 1) / 2) * rc.width;
  const hy = rc.top + ((1 - mid.y) / 2) * rc.height;
  const pe = (type, b) => new PointerEvent(type, { bubbles: true, cancelable: true, clientX: hx, clientY: hy, pointerId: 1, pointerType: "mouse", isPrimary: true, button: type === "pointermove" ? -1 : 0, buttons: b });
  const key = pickForceAt(hx, hy) || longest.userData.forceKey; // the arrow on top at that pixel
  const fN = frm.forces.find((f) => f.key === key).N;
  renderer.domElement.dispatchEvent(pe("pointermove", 0));
  v.hover = { key, tip: $("force-tip").hidden ? null : $("force-tip").innerText };
  renderer.domElement.dispatchEvent(pe("pointerdown", 1));
  renderer.domElement.dispatchEvent(pe("pointerup", 0));
  v.pinned = S.pinnedForce;
  v.pinned_label = [...document.querySelectorAll(".ov-label.force")].map((e) => e.innerText).find((t) => t.startsWith(key)) || null;
  pinForce(null);
  renderer.domElement.dispatchEvent(pe("pointermove", 0)); // leave the tip as the user would see it
  v.hover_ok = !!v.hover.tip && v.hover.tip.includes(fN.toFixed(1)) && v.hover.tip.includes("N") && v.pinned === key && !!v.pinned_label && v.pinned_label.includes(fN.toFixed(1));
  fsel.value = String(DEFAULT_FORCE_SCALE);
  fsel.dispatchEvent(new Event("change", { bubbles: true }));
  v.legend_ok = v.legend.every((x) => x.arrows === v.arrows_expected && x.arrows > 0 && x.max_rel_dev < 1e-9 && x.legend_equals_scale && x.label && x.panel) &&
    v.legend[0].scale !== v.legend[1].scale && v.value_only_shown;

  // 5. playback: Play button, fixed-dt advance (same path as the animation loop), speed, loop, keys
  setU(uOfFrame(S.bands, "draw", 0));
  const i0 = sampleIndex();
  $("tl-play").click();
  const started = playback.playing && playback.raf !== null && $("tl-play").textContent === "Pause";
  playback.advance(0.5);
  const i1 = sampleIndex();
  const sp = $("tl-speed");
  sp.value = "4";
  sp.dispatchEvent(new Event("change", { bubbles: true }));
  playback.advance(0.5);
  const i2 = sampleIndex();
  $("tl-play").click();
  const stopped = !playback.playing && $("tl-play").textContent === "Play";
  sp.value = "1";
  sp.dispatchEvent(new Event("change", { bubbles: true }));
  v.play = { started, steps: [i1 - i0, i2 - i1], speed_after: playback.speed, stopped };
  document.body.dispatchEvent(new KeyboardEvent("keydown", { key: " ", code: "Space", bubbles: true, cancelable: true }));
  const kOn = playback.playing;
  document.body.dispatchEvent(new KeyboardEvent("keydown", { key: " ", code: "Space", bubbles: true, cancelable: true }));
  const kOff = !playback.playing;
  const j0 = sampleIndex();
  document.body.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true, cancelable: true }));
  v.keys = { space: [kOn, kOff], arrow: [j0, sampleIndex()] };
  setU(0.995);
  playback.advance(0.5);
  const wrapped = S.u < 0.1;
  $("tl-loop").click(); // loop off
  setU(0.995);
  playback.play();
  playback.advance(0.5);
  const ended = S.u === 1 && !playback.playing;
  $("tl-loop").click(); // loop back on
  v.loop = { wrapped, ended, loop: playback.loop };
  v.play_ok = started && i1 > i0 && i2 - i1 >= 3 * (i1 - i0) && stopped && playback.speed === 1 &&
    kOn && kOff && v.keys.arrow[1] === j0 + 1 && wrapped && ended && playback.loop;

  // 6. phase chips jump to the first sample of their phase
  document.querySelector("#tl-chips button[data-phase=trigger_pull]").click();
  v.chip = [S.cur.band.key, S.cur.k, document.querySelector("#tl-chips button.cur")?.dataset.phase];
  v.chip_ok = v.chip[0] === "trigger_pull" && v.chip[1] === 0 && v.chip[2] === "trigger_pull";

  if (positive($("tl-readout").innerText)) res.ui_validated_claims++;
  v.pass = v.samples[0] === v.samples[1] && v.problems.length === 0 && v.readouts_ok && v.mid_ok && v.nosim_ok &&
    !v.sim_sample_says_no_sim && v.marks_ok && v.legend_ok && v.hover_ok && v.play_ok && v.chip_ok;
}

// ---------------------------------------------------------------- TWIN-7 self-test: the parts move
// Named samples of the loading sequence (also used by render_checks.py for the screenshots).
function namedSamples() {
  const P = S.payload;
  const fr = S.contract.frames;
  const dm = (i) => P.samples[i].scalars.draw_mm?.value;
  const drawI = fr.filter((f) => f.phase === "draw").map((f) => f.idx);
  // full draw as in the pose check: the largest draw_mm where the cam pose is the sim's own
  let full = null;
  for (const f of fr) {
    const d = dm(f.idx);
    if (P.samples[f.idx].poses.cam_left?.basis === "sim" && typeof d === "number" && (full === null || d > dm(full))) full = f.idx;
  }
  const brace = drawI[0];
  let half = drawI[0];
  for (const i of drawI) if (Math.abs(dm(i) - dm(full) / 2) < Math.abs(dm(half) - dm(full) / 2)) half = i;
  const latched = P.samples.findIndex((s) => s.string_holder === "nut");
  const stowI = fr.filter((f) => f.phase === "stow").map((f) => f.idx);
  return { brace, half_draw: half, full_draw: full, latched, stowed: stowI[stowI.length - 1] };
}

async function selftestAnimOnly() {
  const res = { mode: "anim", parts_loaded: S.parts.length, missing: S.errors.length, contract_kind: S.contract.kind };
  await selftestAnim(res);
  // TWIN-13: which mesh set is drawn, its badge, and the pose check (sim full-draw axle vs the CAD axle)
  res.mesh_id = S.meshId;
  res.badge = $("mesh-badge").textContent;
  res.pose_check = S.poseCheck ?? null;
  res.pass = res.anim.pass === true && res.missing === 0;
  $("selftest").textContent = JSON.stringify(res);
  return res;
}

// A crown + TPU build's limb root is not static: it bends with the simulated root (animate.js rootBend). At this sample,
// at the limb's mid-width, in the root frame (s along the 15 deg axis from the clamp exit, n to the tension side), every
// mm: the drawn mid-plane off the simulated one, the gaps to the retainer crown and the rear holder's flat, and the bend
// over 8 mm. Same measures and limits as test_limb_root_twin.py test_drawn_root_is_the_simulated_root.
const ROOT_LIMITS = { off_sim_mm: 0.05, crown_gap_mm: 0.15, holder_gap_mm: 0.15, bend_per_mm: 0.0081 / 2.5 + (4 * 0.02) / 64 };
function drawnRoot(lb, i) {
  const c = Math.cos(Math.PI / 12), s = Math.sin(Math.PI / 12), sg = Math.sign(lb.P0[1]), zc = lb.zc + 0.013, S0 = -56, N = 117;
  const frame = (x, y) => [(x + 286.43) * c + (sg * y - 72.74) * s, -(x + 286.43) * s + (sg * y - 72.74) * c];
  const faces = (mesh) => {
    const g = mesh.geometry, P = g.attributes.position, I = g.index, lo = new Array(N).fill(Infinity), hi = new Array(N).fill(-Infinity);
    for (let f = 0; f < (I ? I.count : P.count); f += 3) {
      const v = [0, 1, 2].map((k) => new THREE.Vector3().fromBufferAttribute(P, I ? I.getX(f + k) : f + k).applyMatrix4(mesh.matrixWorld)), q = [];
      for (let k = 0; k < 3; k++) {
        const a = v[k], b = v[(k + 1) % 3];
        if (a.z < zc !== b.z < zc) { const w = a.clone().lerp(b, (zc - a.z) / (b.z - a.z)); q.push(frame(w.x, w.y)); }
      }
      if (q.length < 2) continue;
      const [a, b] = q[0][0] < q[1][0] ? q : [q[1], q[0]];
      if (b[0] - a[0] < 1e-9) continue;
      for (let j = Math.max(0, Math.ceil(a[0]) - S0); j < N && S0 + j <= b[0]; j++) {
        const n = a[1] + ((b[1] - a[1]) * (S0 + j - a[0])) / (b[0] - a[0]);
        lo[j] = Math.min(lo[j], n); hi[j] = Math.max(hi[j], n);
      }
    }
    return { lo, hi };
  };
  const near = (re) => faces(S.parts.find((p) => re.test(p.product) && Math.sign(p.info.bbox_B[0][1]) === sg && p.info.bbox_B[0][2] < zc && p.info.bbox_B[1][2] > zc).mesh);
  const L = faces(lb.part.mesh), crown = near(/LimbRetainer/).hi, holder = near(/^RearLimbHolder/).lo;
  const mid = L.lo.map((x, j) => (x + L.hi[j]) / 2), sim = S.payload.samples[i].shapes[lb.sid].points_B.map((p) => frame(p[0], p[1]));
  const o = { off_sim_mm: 0, crown_gap_mm: Infinity, holder_gap_mm: Infinity, bend_per_mm: 0 };
  for (let j = 0, k = 0; j < N; j++) {
    const x = S0 + j;
    if (x >= 1) {
      while (sim[k + 1][0] < x) k++;
      const n = sim[k][1] + ((sim[k + 1][1] - sim[k][1]) * (x - sim[k][0])) / (sim[k + 1][0] - sim[k][0]);
      o.off_sim_mm = Math.max(o.off_sim_mm, Math.abs(mid[j] - n));
    }
    if (Number.isFinite(crown[j])) o.crown_gap_mm = Math.min(o.crown_gap_mm, L.lo[j] - crown[j]);
    if (x <= -43 && Number.isFinite(L.hi[j])) o.holder_gap_mm = Math.min(o.holder_gap_mm, holder[j] - L.hi[j]);
    if (x >= -40 && x <= 50) o.bend_per_mm = Math.max(o.bend_per_mm, Math.abs(mid[j - 8] - 2 * mid[j] + mid[j + 8]) / 64);
  }
  return o;
}

async function selftestAnim(res) {
  const a = {};
  res.anim = a;
  const A = S.anim;
  if (!A || S.contract.kind !== "v1" || !S.payload) {
    a.error = !A ? S.partmapError || "no animator" : "contract v1 not loaded";
    a.pass = false;
    return;
  }
  const t0 = performance.now();
  const P = S.payload;
  const n = P.samples.length;
  const err0 = consoleErrors.length;
  const named = namedSamples();
  a.named = named;
  a.named_phase = Object.fromEntries(Object.entries(named).map(([k, i]) => [k, `${P.samples[i].phase}.${P.samples[i].segment}:${P.samples[i].string_holder}`]));
  const rigidIds = Object.values(A.rigid).filter((r) => r.animated).map((r) => r.id);
  a.rigid_parts = rigidIds;
  a.limbs = Object.keys(A.limbs);
  a.tube_shapes = Object.keys(A.tubes);
  const mat = (M) => new THREE.Matrix4().fromArray(M).transpose(); // row-major -> THREE

  // 1. matrices at the requested samples (compared in Python with cycle.place_rigid)
  const want = (params.get("anim_samples") || "").split(",").filter((x) => x !== "").map(Number);
  const list = [...new Set([...want, ...Object.values(named)])].filter((i) => i >= 0 && i < n).sort((x, y) => x - y);
  a.samples = {};
  let meshVsMatrix = 0;
  for (const i of list) {
    setSample(i);
    const rec = { u: S.u, idx: sampleIndex(), parts: {} };
    for (const id of rigidIds) {
      const M = partMatrix(id);
      const r = A.rigid[id];
      for (const q of r.nodes) {
        const e = q.mesh.matrixWorld.clone().transpose().elements;
        for (let k = 0; k < 16; k++) meshVsMatrix = Math.max(meshVsMatrix, Math.abs(e[k] - M[k]));
      }
      const pose = P.samples[i].poses[id];
      rec.parts[id] = { M, held: r.held, basis: r.basis, angle_deg: pose ? pose.angle_deg : null };
    }
    a.samples[i] = rec;
  }
  a.mesh_vs_partMatrix_max = meshVsMatrix;

  // 2. at full draw, every rigid part's mesh features sit on the sim's points (map reference points)
  setSample(named.full_draw);
  const sF = P.samples[named.full_draw];
  let featMax = 0;
  const feat = {};
  for (const id of rigidIds) {
    const r = A.rigid[id];
    const pose = sF.poses[id];
    if (!pose) continue;
    const cadInv = poseMatrixOf(r.cad).invert();
    const Pu = poseMatrixOf(pose);
    const M = mat(partMatrix(id));
    let worst = 0;
    for (const rp of S.partmap.parts[id].reference_points || []) {
      if (!rp.placed || !rp.mesh) continue;
      const to3 = (q) => (r.plane === "XZ" ? new THREE.Vector3(q[0], r.cad.origin_B[1], q[1]) : new THREE.Vector3(q[0], q[1], r.cad.origin_B[2]));
      const simPt = to3(rp.placed).applyMatrix4(cadInv).applyMatrix4(Pu);
      const moved = to3(rp.mesh).applyMatrix4(M);
      worst = Math.max(worst, simPt.distanceTo(moved));
    }
    feat[id] = +worst.toFixed(4);
    featMax = Math.max(featMax, worst);
  }
  a.features_full_draw_mm = feat;
  a.features_max_mm = featMax;
  // cam angle on screen = payload angle (at brace and at full draw)
  const camAngle = (i, id) => {
    setSample(i);
    const r = A.rigid[id];
    const R = mat(partMatrix(id)).multiply(poseMatrixOf(r.cad));
    const v = new THREE.Vector3(1, 0, 0).transformDirection(R);
    const ang = THREE.MathUtils.radToDeg(Math.atan2(v.y, v.x));
    let d = ang - P.samples[i].poses[id].angle_deg;
    d -= 360 * Math.round(d / 360);
    return { mesh_deg: ang, payload_deg: P.samples[i].poses[id].angle_deg, diff_deg: d };
  };
  a.cam_brace = camAngle(named.brace, "cam_left");
  a.cam_right_brace = camAngle(named.brace, "cam_right");

  // 3. limbs: clamped root static (crown + TPU root: drawn as simulated), mid-surface on the sim centreline at full draw, thickness kept
  a.limb = {};
  for (const lb of Object.values(A.limbs)) {
    let rootMove = 0;
    const rootDrawn = lb.crownRoot ? {} : null; // crown + TPU root: the drawn root against the simulated one
    for (const [name, i] of Object.entries(named)) {
      setSample(i);
      if (rootDrawn) rootDrawn[name] = drawnRoot(lb, i);
      const arr = lb.part.mesh.geometry.attributes.position.array;
      for (let v = 0; v < lb.st.length; v++) {
        if (lb.st[v] > lb.s0) continue;
        rootMove = Math.max(rootMove, Math.hypot(arr[3 * v] - lb.P0[3 * v], arr[3 * v + 1] - lb.P0[3 * v + 1], arr[3 * v + 2] - lb.P0[3 * v + 2]));
      }
    }
    setSample(named.full_draw);
    const sim = P.samples[named.full_draw].shapes[lb.sid].points_B;
    const g = lb.part.mesh.geometry;
    const pos = g.attributes.position.array;
    const ix = g.index ? g.index.array : null;
    const nT = ix ? ix.length / 3 : pos.length / 9;
    const tri = new THREE.Triangle();
    const q = new THREE.Vector3();
    const cen = new THREE.Vector3();
    const nrm = new THREE.Vector3();
    let errMax = 0;
    let rawMax = 0;
    let offMax = 0;
    let thMin = Infinity;
    let thMax = 0;
    // CAD-TOUCH (65cadf27, Gabriel 12-13) draws the free length off the sim centreline on purpose, by the documented
    // crown offset limbCrownOffset(s) along the left normal times crownSign (drawing only, sims unchanged). The
    // mid-surface is checked against that intended line (sim point + offset); the raw distance to the bare sim
    // centreline and the offset itself are reported beside it (MAINRED-ANIM).
    const crownSign = lb.posed?.crownSign || 0;
    let sArc = 0;
    for (let k = 1; k < sim.length - 1; k++) {
      sArc += Math.hypot(sim[k][0] - sim[k - 1][0], sim[k][1] - sim[k - 1][1]);
      const tx = sim[k + 1][0] - sim[k - 1][0], ty = sim[k + 1][1] - sim[k - 1][1];
      const tl = Math.hypot(tx, ty);
      const Nk = new THREE.Vector3(-ty / tl, tx / tl, 0);
      const offK = crownSign ? crownSign * limbCrownOffset(sArc) : 0;
      const Pk = new THREE.Vector3(...sim[k]).addScaledVector(Nk, offK);
      let dp = Infinity, dm = Infinity;
      for (let f = 0; f < nT; f++) {
        const vi = [0, 1, 2].map((j) => (ix ? ix[3 * f + j] : 3 * f + j));
        tri.a.fromArray(pos, 3 * vi[0]);
        tri.b.fromArray(pos, 3 * vi[1]);
        tri.c.fromArray(pos, 3 * vi[2]);
        tri.getMidpoint(cen);
        if (Math.hypot(cen.x - Pk.x, cen.y - Pk.y) > 12) continue;
        tri.getNormal(nrm);
        const c = nrm.dot(Nk);
        if (Math.abs(c) < 0.8) continue;
        tri.closestPointToPoint(Pk, q);
        const d = q.distanceTo(Pk);
        if (c > 0) dp = Math.min(dp, d);
        else dm = Math.min(dm, d);
      }
      errMax = Math.max(errMax, Math.abs(dp - dm) / 2);
      rawMax = Math.max(rawMax, Math.abs((dp + offK) - (dm - offK)) / 2); // from the bare sim point (c>0 side is +Nk)
      offMax = Math.max(offMax, Math.abs(offK));
      thMin = Math.min(thMin, dp + dm);
      thMax = Math.max(thMax, dp + dm);
    }
    a.limb[lb.sid] = {
      node: lb.node, root_static_max_mm: rootMove, root_drawn: rootDrawn,
      root_ok: rootDrawn ? Object.values(rootDrawn).every((o) => Object.entries(ROOT_LIMITS).every(([q, lim]) => Math.abs(o[q]) <= lim)) : rootMove <= 0.05,
      n_root_vertices: lb.nRoot, n_tip_vertices: lb.nTip,
      cad_centreline_to_contract_root_mm: lb.rootGap, cad_centreline_to_tip_start_mm: lb.tipGap, contract_root_drift_mm: lb.rootDrift,
      cad_free_length_mm: lb.Lcad, sim_length_mm: lb.Lsim, thickness_cad_mm: lb.thickness,
      full_draw_midsurface_max_mm: errMax, full_draw_thickness_mm: [thMin, thMax], basis: lb.basis,
      full_draw_midsurface_vs_sim_max_mm: rawMax, full_draw_crown_offset_max_mm: offMax,
    };
  }

  // 4. strings: CAD bodies hidden, tubes on the contract shapes, assumed shapes marked
  // (the string wraps come after the page is ready: the cables are checked as they stay drawn, with their knob eyes)
  for (let k = 0; k < 300 && S._wrapBuild && !A.wrapGeo && !S.wrapError; k++) await new Promise((ok) => setTimeout(ok, 100));
  setSample(named.full_draw);
  a.cad_string_hidden = S.partmap.string.nodes.every((nd) => S.byNode[nd] && S.byNode[nd].mesh.visible === false);
  a.tubes = {};
  for (const tb of Object.values(A.tubes)) {
    const sh = P.samples[named.full_draw].shapes[tb.sid];
    let dmax = 0;
    // TWIN-FIX4 (Gabriel 12-11): with the knob eye drawn, a cable leg starts at the eye's throat instead of the contract's
    // cable post (tb.simPost keeps the post). The post is then held to the contract, and the drawn start to the throat's
    // definition, worked out here: on the line knob centre -> cam tangent point, throat_mm from the centre, at the eye's z.
    let start = null;
    const drawn = tb.points ? tb.points.map((p) => p) : null;
    if (drawn && tb.simPost) {
      const E = A.wrapGeo.knob, K = A.knobCentre(tb.sid.endsWith("_left") ? "left" : "right"), F = drawn[0], T = drawn[drawn.length - 1];
      const L = Math.hypot(T[0] - K[0], T[1] - K[1]), t = E.throat_mm / L;
      start = Math.hypot(F[0] - (K[0] + t * (T[0] - K[0])), F[1] - (K[1] + t * (T[1] - K[1])), F[2] - (typeof E.z_mm === "number" ? E.z_mm : tb.simPost[2] + (E.dz_mm || 0)));
      drawn[0] = tb.simPost;
    }
    if (sh && drawn && drawn.length === sh.points_B.length) for (let k = 0; k < sh.points_B.length; k++) dmax = Math.max(dmax, Math.hypot(...[0, 1, 2].map((j) => drawn[k][j] - sh.points_B[k][j])));
    else dmax = Infinity;
    a.tubes[tb.sid] = { basis: tb.basis, shape_basis: sh?.basis ?? null, visible: tb.mesh.visible, dashed: tb.line.visible, translucent: tb.mesh.material.transparent === true, diameter_mm: tb.diameter, cad_diameter_mm: tb.cadDiameter, placeholder: tb.placeholder, points_vs_shape_mm: dmax,
      eye_start_mm: start, start_moved_mm: start === null ? 0 : Math.hypot(...[0, 1, 2].map((j) => tb.points[0][j] - sh.points_B[0][j])) };
  }
  const simB = (b) => b === "sim" || b === "derived";
  a.tubes_ok = Object.keys(a.tubes).length === 4 && Object.values(a.tubes).every((t) => t.visible && t.points_vs_shape_mm < 1e-9 && (t.eye_start_mm ?? 0) < 1e-9 && t.dashed === !simB(t.shape_basis) && t.translucent === !simB(t.shape_basis)) &&
    Object.values(a.tubes).some((t) => t.dashed);
  a.status_text = $("anim-status").innerText;
  a.status_marks_mirrored = /mirrored/.test(a.status_text);

  // 5. badge: names the mesh set and says whether it matches the build
  a.badge = $("mesh-badge").textContent;
  const ovN = Object.keys(S.overrides || {}).length;
  a.badge_should_match = S.run.preset_name === S.partmap.preset && ovN === 0;
  a.badge_ok = a.badge.includes(S.meshId) && a.badge.includes("geometry: CAD of") && (a.badge_should_match ? /matches this build/.test(a.badge) : /not this build/.test(a.badge));

  // 6. a part with animated: false stays static with a mark (the map path, exercised on the nut)
  A.setAnimated("nut", false, "self-test: animated false");
  markTree();
  setSample(named.full_draw);
  const nutM = partMatrix("nut");
  const ident = new THREE.Matrix4().identity().elements;
  a.static_part = {
    matrix_identity: nutM.every((v, k) => Math.abs(v - ident[k]) < 1e-12),
    mesh_identity: S.byNode[A.rigid.nut.nodes[0].node].mesh.matrixWorld.elements.every((v, k) => Math.abs(v - ident[k]) < 1e-12),
    mark: document.querySelector(`#tree li[data-node="${A.rigid.nut.nodes[0].node}"] .amark`)?.textContent ?? null,
    status: /not animated: nut/.test($("anim-status").innerText),
  };
  A.setAnimated("nut", true);
  markTree();
  setSample(named.full_draw);
  a.static_part.restored = !partMatrix("nut").every((v, k) => Math.abs(v - ident[k]) < 1e-12);
  a.static_ok = a.static_part.matrix_identity && a.static_part.mesh_identity && a.static_part.mark === "not animated" && a.static_part.status && a.static_part.restored;
  a.na_in_map = Object.entries(S.partmap.parts).filter(([, p]) => p.animated !== true).map(([k]) => k);
  // TWIN-UI4-C: a map-static part that is turned by its sim angle on the CAD body (the trigger) is marked "sim angle"
  a.na_marked = a.na_in_map.every((id) => A.rigid[id].nodes.every((q) => document.querySelector(`#tree li[data-node="${q.node}"] .amark`)?.textContent === (A.rigid[id].display ? "sim angle" : "not animated")));

  // 7. the whole cycle, sample by sample: a part that jumps must be on a reported seam or a gap edge
  const probes = {};
  for (const id of rigidIds) {
    const box = new THREE.Box3();
    for (const q of A.rigid[id].nodes) box.union(new THREE.Box3().setFromArray(q.mesh.geometry.attributes.position.array));
    const c = [];
    for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) c.push(new THREE.Vector3(x, y, z));
    probes[id] = c;
  }
  const track = {};
  for (let i = 0; i < n; i++) {
    setSample(i);
    for (const id of rigidIds) (track[id] ||= []).push(probes[id].map((p) => p.clone().applyMatrix4(A.rigid[id].M)));
    for (const lb of Object.values(A.limbs)) {
      const arr = lb.part.mesh.geometry.attributes.position.array;
      const pts = [];
      for (let v = 0; v < lb.st.length; v += 23) pts.push(new THREE.Vector3(arr[3 * v], arr[3 * v + 1], arr[3 * v + 2]));
      (track[lb.sid] ||= []).push(pts);
    }
    for (const tb of Object.values(A.tubes)) (track[tb.sid] ||= []).push(tb.mesh.visible && tb.points ? tb.points.map((p) => new THREE.Vector3(...p)) : []);
  }
  const step = (arr, i) => {
    const p = arr[i], q = arr[(i + 1) % n];
    if (!p.length || !q.length) return 0;
    if (p.length !== q.length) return Infinity;
    let d = 0;
    for (let k = 0; k < p.length; k++) d = Math.max(d, p[k].distanceTo(q[k]));
    return d;
  };
  const owner = (id) => {
    const side = id.includes("right") ? "right" : "left";
    if (id.startsWith("limb_")) return [id, `limb_tip_${side}`];
    if (id.startsWith("string_") || id.startsWith("cable_")) return [id, `cam_${side}`, "string"];
    return [id];
  };
  const jumps = [];
  for (const [id, arr] of Object.entries(track)) {
    const d = arr.map((_, i) => step(arr, i));
    for (let i = 0; i < n; i++) {
      const prev = d[(i - 1 + n) % n], next = d[(i + 1) % n];
      if (!(d[i] > 0.2 && d[i] > 3 * Math.max(prev, next))) continue;
      const j = (i + 1) % n;
      const u0 = P.samples[i].u, u1 = P.samples[j].u;
      const seam = (P.seams || []).filter((sm) => (j === 0 ? sm.u === 0 : sm.u > u0 && sm.u <= u1) && owner(id).some((o) => sm.quantity.startsWith(o)));
      const src = A.src[id];
      const gapEdge = !!src && (src[i] !== i || src[j] !== j);
      const topo = d[i] === Infinity; // the contract shape changes its point count (string holder change)
      const segChange = P.samples[i].segment !== P.samples[j].segment || P.samples[i].phase !== P.samples[j].phase;
      // Two consecutive samples are blended while playing (TWIN-SMOOTH: across a segment boundary too): a large step
      // there is the contract's own motion between two samples, drawn smoothly. Only the loop back (last -> first
      // sample) is not blended: a step there must be a reported seam or a hold edge.
      jumps.push({ id, i, j, d_mm: d[i] === Infinity ? "points" : +d[i].toFixed(3), around_mm: +Math.max(prev, next).toFixed(3), seg_change: segChange,
        why: seam.length ? `seam: ${seam.map((x) => `${x.quantity} ${x.delta.toFixed(3)} ${x.unit}`).join("; ")}` : gapEdge ? "gap edge: the contract gives no pose here, the last one is held" : topo ? "shape point count changes (string holder)" : j !== 0 ? (segChange ? "contract step across a stage change (blended in playback)" : "contract step inside one segment (blended in playback)") : null });
    }
  }
  a.jumps = jumps;
  a.unexplained_jumps = jumps.filter((x) => !x.why);
  // the same blend check on screen: halfway between two samples of one segment, a rigid part is
  // drawn between them (no jump where the contract moves fast)
  a.blend_checks = [];
  for (const x of jumps.filter((y) => y.why?.startsWith("contract step") && A.rigid[y.id])) {
    setU((P.samples[x.i].u + P.samples[x.j].u) / 2);
    const mid = probes[x.id].map((p) => p.clone().applyMatrix4(A.rigid[x.id].M));
    const da = Math.max(...mid.map((p, k) => p.distanceTo(track[x.id][x.i][k])));
    const db = Math.max(...mid.map((p, k) => p.distanceTo(track[x.id][x.j][k])));
    a.blend_checks.push({ id: x.id, i: x.i, to_a_mm: +da.toFixed(3), to_b_mm: +db.toFixed(3), step_mm: x.d_mm });
  }
  a.blend_ok = a.blend_checks.every((b) => b.to_a_mm < b.step_mm && b.to_b_mm < b.step_mm && b.to_a_mm > 0.2 * b.step_mm);
  a.loading_end = P.samples.findIndex((s) => s.phase === "trigger_pull");
  a.unexplained_in_loading = a.unexplained_jumps.filter((x) => x.i < a.loading_end);

  // 8. play the whole cycle through the playback path (blended frames), then render the named samples
  setU(0);
  playback.setSpeed(4);
  let steps = 0;
  while (S.u < 0.999 && steps < 5000) {
    playback.advance(0.02);
    steps++;
    if (playback.loop && S.u < 0.01 && steps > 10) break;
  }
  playback.pause();
  playback.setSpeed(1);
  a.play_steps = steps;
  for (const i of Object.values(named)) {
    setSample(i);
    drawNow();
  }
  a.console_errors = consoleErrors.slice(err0);
  a.ms = Math.round(performance.now() - t0);
  setU(uOfFrame(S.bands, "draw", S.bands.find((b) => b.key === "draw").n - 1));
  a.pass = a.rigid_parts.length >= 10 && a.mesh_vs_partMatrix_max < 1e-9 && a.features_max_mm <= 0.5 &&
    Math.abs(a.cam_brace.diff_deg) < 1e-6 && Math.abs(a.cam_right_brace.diff_deg) < 1e-6 &&
    a.limbs.length === 4 && Object.values(a.limb).every((l) => l.root_ok && l.full_draw_midsurface_max_mm <= 0.5 && l.n_root_vertices > 0) &&
    a.cad_string_hidden && a.tubes_ok && a.status_marks_mirrored && a.badge_ok && a.static_ok && a.na_marked &&
    a.unexplained_jumps.length === 0 && a.blend_ok && a.console_errors.length === 0;
}

// ---------------------------------------------------------------- TWIN-UI4-C self-test: motion (?build=p2_pick&selftest=motion)
// The trigger and HandleSwivel in the main 3D view. Runs after the page is ready (on a workstation page, after its
// windows are wired) so it can read the trigger section's own sample.
//   - trigger: at every sample the angle of the matrix on its nodes (+ its reference angle) is the payload's
//     poses.trigger angle (held as the animator holds it), about the fixed contract pivot; at Safe (last sample before
//     the pull), Fire (first release sample: the break) and release (last release sample) it is also the angle of the
//     sample the trigger section draws;
//   - swivel: at every sample its angle is the rule's interpolation of the drawn lever angle, about its pivot bolt,
//     within [stop, 0], monotone in the lever angle; past the rule's clash onset the status line names the clash.
// angle of M about pose's axis, and how far M takes pose's origin from `to` (the pivot it must land on)
function rotAbout(M, pose, to = pose.origin_B) {
  const e = M.elements;
  const s = -Math.sign(pose.axis_B[1]); // axis -Y: +angle turns +x toward +z
  const o = new THREE.Vector3(...pose.origin_B).applyMatrix4(M);
  return { deg: THREE.MathUtils.radToDeg(s * Math.atan2(e[2], e[0])), pivot_err: o.distanceTo(new THREE.Vector3(...to)) };
}

function motionState() {
  const A = S.anim;
  if (!A) return null;
  const t = A.rigid.trigger;
  const out = { idx: sampleIndex(), u: S.u };
  if (t) {
    const ref = t.display ? t.display.ref_angle_deg : t.cad.angle_deg;
    const now = out.idx === null ? null : A.pose("trigger", out.idx)?.pose; // the CAD pin lands on the contract pivot
    const r = rotAbout(t.M, t.cad, now && (t.animated || t.display) ? now.origin_B : t.cad.origin_B);
    out.trigger = { kind: t.animated ? "rigid" : t.display ? "sim_angle" : "static", angle_deg: t.angle, drawn_deg: t.animated || t.display ? r.deg + ref : null, pivot_err_mm: r.pivot_err, basis: t.basis, held: t.held };
  }
  if (S.foldRule) out.fold = { state: foldNow(), lever_deg: A.rules["Handle grip"].driverDeg, bodies: Object.fromEntries(Object.values(A.rules).map((d) => [d.id, A.partMatrix(d.id)])) };
  const sw = swivelNow();
  if (sw) {
    const d = A.rules[sw.part];
    const r = rotAbout(d.M, d.pivot);
    out.swivel = { ...sw, drawn_deg: r.deg, pivot_err_mm: r.pivot_err };
  }
  return out;
}

async function selftestMotion() {
  const res = { mode: "motion", build: BUILD, mesh: S.meshId };
  const err0 = consoleErrors.length;
  try {
    const P = S.payload;
    const A = S.anim;
    const hasWs = !!document.getElementById("ws-section");
    for (let k = 0; hasWs && k < 1200 && document.body.dataset.wsReady !== "1"; k++) await new Promise((r) => setTimeout(r, 50));
    res.workstation = hasWs ? document.body.dataset.wsReady : "none";
    const N = P.samples.length;
    const firstOf = (ph) => P.samples.findIndex((x) => x.phase === ph);
    const lastOf = (ph) => P.samples.reduce((j, x, i) => (x.phase === ph ? i : j), -1);
    let rear = 0;
    P.samples.forEach((x, i) => { if ((x.poses?.lever?.angle_deg ?? 0) < (P.samples[rear].poses?.lever?.angle_deg ?? 0)) rear = i; });
    // TIMELINE-GAPS (12-23): the release segment is the instant of the break; nut, sear and trigger swing during the launch
    const named = { safe: firstOf("trigger_pull") - 1, fire: firstOf("release"), release: lastOf("launch"), rear_stop: rear };
    res.named = named;
    res.trigger_kind = A.rigid.trigger.animated ? "rigid" : A.rigid.trigger.display ? "sim_angle" : "static";
    res.trigger_mark = document.querySelector(`#tree li[data-node="${A.rigid.trigger.nodes[0]?.node}"] .amark`)?.textContent ?? null;
    let dTrig = 0, dPiv = 0, dSw = 0, dSwPiv = 0, swMin = 0, swMax = -1e9, mono = true;
    const pairs = [];
    for (let i = 0; i < N; i++) {
      setSample(i);
      const m = motionState();
      const want = A.pose("trigger", i)?.pose?.angle_deg ?? null;
      if (want !== null) {
        dTrig = Math.max(dTrig, Math.abs(m.trigger.drawn_deg - want));
        dPiv = Math.max(dPiv, m.trigger.pivot_err_mm);
      }
      if (m.swivel && m.swivel.lever_deg !== null) {
        dSw = Math.max(dSw, Math.abs(m.swivel.drawn_deg - A.ruleAngle(A.rules[m.swivel.part], m.swivel.lever_deg)));
        dSwPiv = Math.max(dSwPiv, m.swivel.pivot_err_mm);
        swMin = Math.min(swMin, m.swivel.swivel_deg);
        swMax = Math.max(swMax, m.swivel.swivel_deg);
        pairs.push([m.swivel.lever_deg, m.swivel.swivel_deg]);
      }
    }
    pairs.sort((a, b) => a[0] - b[0]);
    for (let k = 1; k < pairs.length; k++) if (pairs[k][1] < pairs[k - 1][1] - 1e-9) mono = false;
    res.trigger_max_diff_deg = dTrig;
    res.trigger_pivot_err_mm = dPiv;
    res.swivel_max_diff_deg = dSw;
    res.swivel_pivot_err_mm = dSwPiv;
    res.swivel_range_deg = [swMin, swMax];
    res.swivel_stop_deg = S.swivelRule?.travel_deg?.rearward_stop ?? null;
    res.swivel_monotone = mono;
    res.at = {};
    for (const [k, i] of Object.entries(named)) {
      setSample(i);
      const m = motionState();
      const secAng = window.PX2WS?.sec?.trigger?.sample?.poses?.trigger?.angle_deg ?? null;
      res.at[k] = { i, phase: `${P.samples[i].phase}.${P.samples[i].segment}`, trigger_payload_deg: P.samples[i].poses?.trigger?.angle_deg ?? null, trigger_3d_deg: m.trigger.drawn_deg,
        trigger_section_deg: secAng, trigger_mark: res.trigger_mark, lever_deg: m.swivel?.lever_deg ?? null, swivel_deg: m.swivel?.swivel_deg ?? null, clash: m.swivel?.clash ?? null,
        status: $("anim-status")?.innerText ?? "" };
    }
    const at = Object.values(res.at);
    res.section_agrees = !hasWs || at.every((x) => x.trigger_section_deg !== null && Math.abs(x.trigger_section_deg - x.trigger_3d_deg) < 1e-9);
    res.trigger_moves = new Set([res.at.safe, res.at.fire, res.at.release].map((x) => x.trigger_3d_deg.toFixed(3))).size === 3;
    res.clash_reported = !!(res.at.rear_stop.clash && /CAD clash/.test(res.at.rear_stop.status)) && !/CAD clash/.test(res.at.safe.status);
    res.swivel_marked = document.querySelector(`#tree li[data-node="${S.swivelRule?.part}"] .amark`)?.textContent === "display rule";
    res.console_errors = consoleErrors.slice(err0);
    res.pass = res.trigger_kind !== "static" && dTrig < 1e-6 && dPiv < 1e-6 && res.trigger_moves && res.section_agrees &&
      !!S.swivelRule && dSw < 1e-6 && dSwPiv < 1e-6 && mono && swMax <= 1e-9 && swMin >= res.swivel_stop_deg - 1e-9 && swMin < -10 &&
      res.clash_reported && res.swivel_marked && res.console_errors.length === 0;
  } catch (err) {
    res.error = String(err && err.stack ? err.stack : err);
    res.pass = false;
  }
  $("selftest").textContent = JSON.stringify(res);
  document.body.dataset.selftest = "1";
}

// ---------------------------------------------------------------- TWIN-SMOOTH self-test (?build=p2_pick&selftest=smooth)
// The answer the page plays is the smooth one; the bolt is drawn at the payload's pose on the rail in the trigger pull
// and in flight at the end of the ring-down, not in the draw; halfway across a stage change (release -> launch) the
// drawing is blended (cam angle and bolt between the two samples). Numbers only, no picture.
async function selftestSmooth() {
  const res = { mode: "smooth", build: BUILD };
  const err0 = consoleErrors.length;
  try {
    const P = S.payload;
    const sh = S.shot;
    res.requested = P?.twin_request?.smooth === true;
    const first = (ph) => P.samples.findIndex((s) => s.phase === ph);
    const at = (i) => {
      setSample(i);
      drawNow();
      const m = sh?.bolt?.group.matrix.elements;
      return { i, phase: P.samples[i].phase, segment: P.samples[i].segment, visible: !!sh?.boltVisible, pos: m ? [m[12], m[13], m[14]] : null, pose: P.samples[i].poses.bolt?.origin_B || null };
    };
    const ring = P.samples.map((s, i) => [s, i]).filter(([s]) => s.segment === "ring_down").map(([, i]) => i);
    res.bolt = [at(first("trigger_pull")), at(ring[ring.length - 1]), at(first("draw"))];
    res.bolt_ok = res.bolt[0].visible && res.bolt[1].visible && !res.bolt[2].visible &&
      res.bolt.slice(0, 2).every((b) => b.pose && b.pos && b.pos.every((v, k) => Math.abs(v - b.pose[k]) < 1e-9));
    const iL = first("launch");
    const iRel = iL - 1;
    setU((P.samples[iRel].u + P.samples[iL].u) / 2);
    drawNow();
    const between = (x) => x[1] !== null && x[1] >= Math.min(x[0], x[2]) - 1e-9 && x[1] <= Math.max(x[0], x[2]) + 1e-9;
    res.cross = {
      i: [iRel, iL], blend: !!S.cur.blend, t: S.cur.blend?.t ?? null,
      cam_deg: [P.samples[iRel].poses.cam_left.angle_deg, S.anim?.rigid?.cam_left?.angle ?? null, P.samples[iL].poses.cam_left.angle_deg],
      bolt_x: [P.samples[iRel].poses.bolt?.origin_B[0] ?? null, sh?.bolt?.group.matrix.elements[12] ?? null, P.samples[iL].poses.bolt?.origin_B[0] ?? null],
    };
    res.cross_ok = res.cross.blend && res.cross.t > 0.3 && res.cross.t < 0.7 && between(res.cross.cam_deg) && between(res.cross.bolt_x);
    res.console_errors = consoleErrors.slice(err0);
    res.pass = res.requested && res.bolt_ok && res.cross_ok && res.console_errors.length === 0;
  } catch (err) {
    res.error = String(err && err.stack ? err.stack : err);
    res.pass = false;
  }
  $("selftest").textContent = JSON.stringify(res);
  document.body.dataset.selftest = "1";
  return res;
}

// ---------------------------------------------------------------- TWIN-9 self-test: shot mode (?build=..&selftest=shot)
// The reference for every comparison is the API answer fetched again by the test itself (same request),
// independent of the page's reader and HUD.
async function selftestShot() {
  const res = { mode: "shot", build: BUILD, parts_loaded: S.parts.length, missing: S.errors.length, contract_kind: S.contract.kind };
  const sh = S.shot;
  const t0 = performance.now();
  const err0 = consoleErrors.length;
  if (!sh || !S.payload) {
    res.error = "not in build mode";
    res.pass = false;
    $("selftest").textContent = JSON.stringify(res);
    return res;
  }
  let posts = 0;
  const f0 = window.fetch;
  window.fetch = (url, init) => {
    if (String(url).includes("/api/twin/timeline")) posts++;
    return f0(url, init);
  };
  const answer = async (req) =>
    (await f0("/api/twin/timeline", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...req, ...TWIN_REQUEST, ringdown: TWIN_RINGDOWN, smooth: TWIN_SMOOTH }) })).json();
  const td = (key, k) => document.querySelectorAll(`#hud-body tr[data-hud="${key}"] td`)[k];
  try {
    res.start = { bolt_gr: S.payload.shot.bolt_gr, ea_kN: S.payload.shot.ea_kN, mode: S.payload.shot.mode, api_calls: sh.apiCalls };

    // 1. bolt slider to 300 gr: `input` moves the label only; the release makes ONE call and shows "computing"
    const sl = $("bolt-gr");
    const calls0 = sh.apiCalls;
    posts = 0;
    for (const v of [262, 281, 300]) {
      sl.value = String(v);
      sl.dispatchEvent(new Event("input", { bubbles: true }));
    }
    const onInput = posts;
    const label = $("bolt-gr-out").textContent;
    sl.dispatchEvent(new Event("change", { bubbles: true }));
    const computing = !!$("chip-computing") && /computing/.test($("shot-status").innerText);
    await sh.pending;
    const A = await answer({ build: BUILD, bolt_gr: 300, dry_fire: false, ea_kN: 300 });
    const ss = sh.shotSamples();
    setSample(ss.exit);
    const sp = S.hud.rows.bolt_speed;
    const spText = td("bolt_speed", 1)?.querySelector("b")?.textContent;
    res.slider = {
      posts_on_input: onInput, posts: posts, api_calls: sh.apiCalls - calls0, label_while_moving: label, computing_shown: computing,
      answer_bolt_gr: S.payload.shot.bolt_gr, cache: S.payload.cache?.status, seconds: S.payload.cache?.seconds,
      hud_exit_speed: sp.peak.value, api_v_bolt_mps: A.shot.row.v_bolt_mps, hud_text: spText,
      hud_now_speed: sp.now.value, exit_sample_v: A.samples[ss.exit].scalars.v_bolt_mps.value,
    };
    res.slider_ok = onInput === 0 && posts === 1 && res.slider.api_calls === 1 && computing && res.slider.answer_bolt_gr === 300 &&
      sp.peak.value === A.shot.row.v_bolt_mps && spText === `${fmtHud(A.shot.row.v_bolt_mps)} m/s` && sp.now.value === res.slider.exit_sample_v;

    // 2. readouts() equals the payload sample at three launch samples (scalars, forces, every HUD field)
    const pr = A.point_results.find((x) => x.sim === "shot_dynamics").values;
    const launchI = A.samples.map((x, i) => [x, i]).filter(([x]) => x.phase === "launch").map(([, i]) => i);
    const picks = [launchI[1], launchI[Math.floor(launchI.length / 2)], launchI[launchI.length - 1]];
    const want = (spec, smp) => {
      if (!spec) return undefined;
      if (spec.from === "scalar") return typeof smp.scalars[spec.name]?.value === "number" ? smp.scalars[spec.name].value : null;
      if (spec.from === "force") return smp.forces.find((f) => f.id === spec.name)?.value_N ?? null;
      if (spec.from === "point") return pr[spec.name]?.value ?? null;
      if (spec.from === "best") return A.shot.best_estimate?.[spec.name] ?? null;
      if (spec.from === "axles") {
        const l = smp.poses.cam_left?.origin_B, r = smp.poses.cam_right?.origin_B;
        return l && r ? Math.hypot(l[0] - r[0], l[1] - r[1], l[2] - r[2]) : null;
      }
      return A.shot.row[spec.name] ?? null;
    };
    res.readouts = [];
    for (const i of picks) {
      setSample(i);
      const ro = readouts();
      const smp = A.samples[i];
      const bad = [];
      if (ro.sampleIndex !== i || ro.u !== smp.u || ro.phase !== smp.phase) bad.push("index/u/phase");
      for (const [k, x] of Object.entries(smp.scalars)) {
        if (x.value === null || x.value === undefined) continue;
        const y = ro.scalars[k];
        if (!y || y.value !== x.value || y.unit !== x.unit || y.provenance !== x.provenance || y.basis !== x.basis) bad.push(`scalar ${k}`);
      }
      for (const f of smp.forces) if (ro.forces[f.id]?.value_N !== f.value_N || ro.forces[f.id]?.provenance !== f.provenance) bad.push(`force ${f.id}`);
      let nHud = 0;
      for (const r of HUD_ROWS) {
        for (const part of ["now", "peak"]) {
          const spec = r[part];
          if (!spec) continue;
          const w = want(spec, smp);
          const got = ro.hud.rows[r.key][part];
          if (w === null) {
            if (!got.absent) bad.push(`hud ${r.key}.${part} shown, payload has none`);
            continue;
          }
          nHud++;
          const f = spec.display ? DISPLAY[spec.display].factor : 1;
          const unit = spec.display ? DISPLAY[spec.display].to : got.unit;
          const text = td(r.key, part === "now" ? 0 : 1)?.querySelector("b")?.textContent;
          if (got.absent || got.value !== w || got.shown !== w * f || text !== `${fmtHud(w * f)}${unit && unit !== "-" ? ` ${unit}` : ""}`) bad.push(`hud ${r.key}.${part}: ${got.value} vs ${w} (${text})`);
          if (!["assumed", "simulated", "measured"].includes(got.provenance) || !document.querySelectorAll(`#hud-body tr[data-hud="${r.key}"] td`)[part === "now" ? 0 : 1].querySelector(".prov")) bad.push(`hud ${r.key}.${part}: no provenance chip`);
        }
      }
      const clock = $("shot-clock").innerText;
      if (!clock.includes(`slow motion 1/${sh.slowmo}`) || !clock.includes(`${(smp.scalars.time_s.value * 1e3).toFixed(3)} ms since release`)) bad.push(`clock: ${clock}`);
      res.readouts.push({ i, t_ms: smp.scalars.time_s.value * 1e3, n_hud_values: nHud, bad });
    }
    res.readouts_ok = res.readouts.length === 3 && res.readouts.every((x) => x.bad.length === 0 && x.n_hud_values >= 12);

    // 3. the bolt: nearest designed bolt (B250 for 300 gr), at the payload pose, shown in the shot
    setSample(picks[1]);
    const bp = A.samples[picks[1]].poses.bolt;
    const m = sh.bolt?.group.matrix.elements;
    res.bolt = { design: sh.bolt?.design.id, visible: sh.boltVisible, pos: m ? [m[12], m[13], m[14]] : null, pose: bp?.origin_B, drawn_label: $("bolt-drawn")?.innerText || null };
    const loadI = A.samples.findIndex((x) => x.phase === "draw");
    setSample(loadI);
    res.bolt.visible_in_draw = sh.boltVisible;
    res.bolt_ok = res.bolt.design === "B250" && res.bolt.visible && !!bp && res.bolt.pos.every((v, k) => Math.abs(v - bp.origin_B[k]) < 1e-9) && /nearest designed bolt/.test(res.bolt.drawn_label || "") &&
      res.bolt.visible_in_draw === !!A.samples[loadI].poses.bolt;

    // 4. the two clocks: Shoot plays the trigger pull at display pace, the shot in physical time / slowmo
    const T = sh.T;
    const play = (btn, dt = 0.05) => {
      $(btn).click();
      const started = playback.playing;
      const u0 = S.u;
      const rates = [];
      const clocks = new Set();
      let steps = 0;
      while (playback.playing && steps < 20000) {
        const ua = S.u;
        const ta = sh.timeOfU(ua);
        playback.advance(dt);
        steps++;
        const tb = sh.timeOfU(S.u);
        if (ta !== null && tb !== null && S.u < T[T.length - 1].u) rates.push((tb - ta) / dt);
        clocks.add($("shot-clock").className.replace("clock ", ""));
      }
      return { started, u0, u_end: S.u, steps, end_phase: S.cur.frame.phase, rate_min: rates.length ? Math.min(...rates) : null, rate_max: rates.length ? Math.max(...rates) : null, n_rates: rates.length, clocks: [...clocks].sort() };
    };
    const rg = sh.ranges();
    res.play = { shoot: play("btn-shoot") };
    const r1 = 1 / sh.slowmo;
    $("slowmo").value = "1000";
    $("slowmo").dispatchEvent(new Event("change", { bubbles: true }));
    res.play.shoot_1000 = play("btn-shoot");
    $("slowmo").value = String(400);
    $("slowmo").dispatchEvent(new Event("change", { bubbles: true }));
    res.play.load = play("btn-load", 0.5);
    res.play.load_shoot = play("btn-load-shoot", 0.5);
    setSample(A.samples.findIndex((x) => x.phase === "draw") + 5);
    res.play.loading_label = $("shot-clock").innerText;
    const near = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b));
    const P = res.play;
    res.play_ok = P.shoot.started && near(P.shoot.u0, rg.shoot[0]) && P.shoot.u_end === rg.shoot[1] && P.shoot.n_rates > 10 &&
      Math.abs(P.shoot.rate_min / r1 - 1) < 1e-6 && Math.abs(P.shoot.rate_max / r1 - 1) < 1e-6 && P.shoot.clocks.includes("shot") && P.shoot.clocks.includes("load") &&
      Math.abs(P.shoot_1000.rate_max * 1000 - 1) < 1e-6 && P.shoot_1000.n_rates > 2.4 * P.shoot.n_rates &&
      P.load.u_end === rg.load[1] && P.load.end_phase === "stow" && !P.load.clocks.includes("shot") &&
      P.load_shoot.u_end === rg.load_shoot[1] && near(P.load_shoot.u0, rg.load_shoot[0]) && /not to time scale/.test(P.loading_label);

    // 5. event marks on the timeline
    res.events = (sh.marks || []).map((x) => x.key);
    res.events_dom = [...document.querySelectorAll("#tl-bands .ev-mark")].map((e) => e.dataset.ev);
    const evWant = ["catch", "latched", "sear_break", "string_taut", "exit", "stop_peak"];
    res.events_ok = evWant.every((k) => res.events.includes(k) && res.events_dom.includes(k));

    // 6. string EA 75 / 300 / 1200 kN, marked assumed; checks summary with a link to the list
    res.ea = { options: [...$("ea-kn").options].map((o) => Number(o.value)), assumed: /assumed/.test($("ea-prov").innerText) };
    const cs = S.hud.checks;
    const cnt = (st) => S.run.checks.filter((c) => c.status === st).length;
    $("hud-checks-link").click();
    res.checks = { ...cs, n: S.hud.n_checks, run: S.run.checks.length, panel_open: !$("checks-panel").hidden && /\d+P \d+W \d+F/.test($("checks-panel").innerText) };
    res.ea_ok = JSON.stringify(res.ea.options) === "[75,300,1200]" && res.ea.assumed;
    res.checks_ok = cs.PASS === cnt("PASS") && cs.WARN === cnt("WARN") && cs.FAIL === cnt("FAIL") && res.checks.n === res.checks.run && res.checks.n > 0 && res.checks.panel_open;

    // 7. dry fire: one call, the bolt disappears, a warning chip says dry fire, HUD reads the nock's speed
    const calls1 = sh.apiCalls;
    posts = 0;
    $("dry-fire").click();
    await sh.pending;
    const D = await answer({ build: BUILD, bolt_gr: null, dry_fire: true, ea_kN: 300 });
    const dryI = D.samples.map((x, i) => [x, i]).filter(([x]) => x.phase === "launch").map(([, i]) => i);
    const shown = [];
    for (const i of dryI) {
      setSample(i);
      if (sh.boltVisible || (sh.bolt && sh.bolt.group.visible)) shown.push(i);
    }
    setSample(dryI[Math.floor(dryI.length / 2)]);
    const sd = D.samples[dryI[Math.floor(dryI.length / 2)]];
    res.dry = {
      posts, api_calls: sh.apiCalls - calls1, mode: S.payload.shot.mode, bolt_shown_at: shown, chip: $("chip-dry")?.innerText || null,
      hud_label: S.hud.rows.bolt_speed.label, hud_now_absent: S.hud.rows.bolt_speed.now.absent || null,
      hud_brace_speed: S.hud.rows.bolt_speed.peak.value, api_brace_speed: D.point_results.find((x) => x.sim === "shot_dynamics").values.v_bolt_mps.value,
      missing_bolt: sd.missing.some((x) => x.item === "bolt"),
    };
    res.dry_ok = posts === 1 && res.dry.api_calls === 1 && res.dry.mode === "dry_fire" && shown.length === 0 && /dry fire/i.test(res.dry.chip || "") &&
      /Nock speed/.test(res.dry.hud_label) && !!res.dry.hud_now_absent && res.dry.hud_brace_speed === res.dry.api_brace_speed && res.dry.missing_bolt;
  } catch (e) {
    res.error = String(e && e.stack ? e.stack : e);
  } finally {
    window.fetch = f0;
  }
  res.ui_validated_claims = [$("hud").innerText, $("shot-bar").innerText, $("tl-readout").innerText, $("notes").innerText].filter((t) => positive(t)).length;
  res.console_errors = consoleErrors.slice(err0);
  res.ms = Math.round(performance.now() - t0);
  res.pass = !res.error && res.slider_ok && res.readouts_ok && res.bolt_ok && res.play_ok && res.events_ok && res.ea_ok && res.checks_ok && res.dry_ok &&
    res.ui_validated_claims === 0 && res.console_errors.length === 0 && res.missing === 0;
  $("selftest").textContent = JSON.stringify(res);
  return res;
}

// ---------------------------------------------------------------- TWIN-10 self-test: effort colours, part panel, arrows
// (?build=..&selftest=effort). The reference is the API answer fetched again by the test (same request, effort on),
// independent of the page's reader: displayed utilisation = payload effort at three samples, colours = the colour
// function of the payload u, a no-row part in the no-model state, the legend's stops = the colour function, the
// part panel's rows = effort.sample_rows / the shot's point rows, the 154 gr stop peak and the EA 1200 dry fire,
// and every force family drawn at one scale with its toggle.
async function selftestEffort() {
  const res = { mode: "effort", build: BUILD };
  const t0 = performance.now();
  const err0 = consoleErrors.length;
  const f0 = window.fetch;
  const answer = async (req) =>
    (await f0("/api/twin/timeline", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...req, ...TWIN_REQUEST, effort: true, ringdown: TWIN_RINGDOWN, smooth: TWIN_SMOOTH }) })).json();
  const settle = () => new Promise((r) => setTimeout(r, 0));
  // the timeline sample a peak is placed at (a point result's u is the nearest sample's, TWIN-8)
  const nearestSample = (samples, u) => samples.reduce((b, x, i) => (Math.abs(x.u - u) < Math.abs(samples[b].u - u) ? i : b), 0);
  const hexOf = (m) => `#${m.color.getHexString()}`;
  const near = (a, b) => {
    const x = parseInt(a.slice(1), 16);
    const y = parseInt(b.slice(1), 16);
    return [16, 8, 0].every((k) => Math.abs(((x >> k) & 255) - ((y >> k) & 255)) <= 1);
  };
  const expColour = (E, node) => {
    const m = S.effort.byNode[node];
    if (!m || !m.parts.length) return NO_MODEL;
    // TWIN-GAB4: the governing part is the one with the highest judged u; its colour is on its display u when it has
    // one (the limbs' 0.78 %, display only), as effort.js nodeState
    const es = m.parts.map((q) => E[q]).filter((e) => typeof e?.u === "number");
    if (!es.length) return NO_VALUE;
    const g = es.reduce((b, e) => (e.u > b.u ? e : b));
    return effortColour(typeof g.u_display === "number" ? g.u_display : g.u);
  };
  const sh = S.shot;
  const hadOpenL = document.body.classList.contains("open-left");
  const hadOpenR = document.body.classList.contains("open-right");
  try {
    document.body.classList.add("open-left", "open-right");
    flushDrawers();
    if (!sh || !S.payload?.effort) throw new Error("not in build mode or the answer has no effort block");
    if (!S.effortOn) {
      overlays.setEnabled("stress", true);
      await settle();
    }
    res.effort_on = S.effortOn;
    const setting = { build: BUILD, bolt_gr: S.payload.shot.bolt_gr, dry_fire: false, ea_kN: S.payload.shot.ea_kN };
    const ref = await answer(setting);
    const RS = ref.samples;
    const last = (ph) => RS.map((x, i) => [x, i]).filter(([x]) => x.phase === ph).map(([, i]) => i);
    const draws = last("draw");
    const launch = last("launch");
    const iLatch = ref.effort.peaks.limbs?.at?.kind === "sample" ? ref.effort.peaks.limbs.at.index : last("latch")[0];
    const picks = [draws[draws.length - 1], iLatch, launch[Math.floor(launch.length / 2)]];

    // 1. three samples: every effort part's displayed u (legend list) and every CAD part's colour and tag
    S.effort.mode = "now";
    res.samples = [];
    for (const i of picks) {
      setSample(i);
      await settle();
      const E = ref.effort.samples[i];
      const bad = [];
      let shown = 0;
      for (const part of ref.effort.parts) {
        const li = document.querySelector(`#effort-legend li[data-part="${part}"]`);
        const exp = E[part].u;
        const got = !li ? undefined : li.dataset.u === "" ? null : Number(li.dataset.u);
        const txt = li?.querySelector(".v")?.textContent;
        if (got !== exp || txt !== fmtU(exp)) bad.push(`${part}: shown ${got} (${txt}) vs payload ${exp}`);
        else shown++;
      }
      let painted = 0;
      for (const p of S.parts) {
        const exp = expColour(E, p.node);
        const st = S.effort.state[p.node];
        const tag = document.querySelector(`#tree li[data-node="${CSS.escape(p.node)}"] .efmark`);
        const ok = p.mesh.material.userData.colour === exp && near(hexOf(p.mesh.material), exp) && st?.colour === exp && tag?.textContent === st.tag;
        if (!ok) bad.push(`${p.node}: colour ${p.mesh.material.userData.colour} vs ${exp}, tag ${tag?.textContent}`);
        else painted++;
      }
      res.samples.push({ i, phase: RS[i].phase, segment: RS[i].segment, parts_shown: shown, cad_painted: painted, bad: bad.slice(0, 8) });
    }
    res.samples_ok = res.samples.length === 3 && res.samples.every((x) => !x.bad.length && x.parts_shown === ref.effort.parts.length && x.cad_painted === S.parts.length);

    // 2. a part with no row: grey, tagged and explained
    const nm = S.parts.find((p) => p.product === "BoltGuide");
    select(nm.node);
    const nmText = $("effort-panel").innerText;
    res.no_model = {
      node: nm.node, kind: S.effort.state[nm.node]?.kind, colour: nm.mesh.material.userData.colour,
      tag: document.querySelector(`#tree li[data-node="${CSS.escape(nm.node)}"] .efmark`)?.textContent,
      panel_says_no_model: /no model/.test(nmText), panel_says_what_it_takes: /What it would take/.test(nmText),
      in_payload_no_model: ref.effort.no_model.some((g) => g.cad_products.some((c) => new RegExp(c).test("BoltGuide"))),
    };
    res.no_model_count = Object.values(S.effort.state).filter((x) => x.kind === "no_model").length;
    res.no_model_ok = res.no_model.kind === "no_model" && res.no_model.colour === NO_MODEL && res.no_model.tag === "no model" &&
      res.no_model.panel_says_no_model && res.no_model.panel_says_what_it_takes && res.no_model.in_payload_no_model;

    // 3. legend: ticks 0 / 0.5 / 1.0 with the colour function's colours, the words, the over-limit and grey swatches
    const ticks = [...document.querySelectorAll("#effort-legend .ef-tick")].map((t) => ({ u: Number(t.dataset.u), colour: t.dataset.colour, text: t.textContent }));
    const bar = document.querySelector("#effort-legend .ef-bar")?.style.background || "";
    res.legend = { ticks, caption: document.querySelector("#effort-legend .ef-cap")?.textContent, swatches: [...document.querySelectorAll("#effort-legend .ef-sw i")].map((i) => i.dataset.colour), stops_in_bar: EFFORT_STOPS.length };
    res.legend_ok = JSON.stringify(ticks.map((t) => t.u)) === JSON.stringify(LEGEND_TICKS) && ticks.every((t) => t.colour === effortColour(t.u)) &&
      res.legend.caption === "stress / allowable" && JSON.stringify(res.legend.swatches) === JSON.stringify([OVER_LIMIT, NO_MODEL, NO_VALUE]) &&
      /linear-gradient/.test(bar) && effortColour(1.0001) === OVER_LIMIT && !EFFORT_STOPS.some(([, c]) => c === OVER_LIMIT) && effortColour(null) === null;

    // 4. the cam's panel at the full-draw sample: every row of the part with check, load, stress, allowable, u, source, tag
    const cam = S.parts.find((p) => p.product === "LeftCam");
    setSample(picks[0]);
    select(cam.node);
    const rowsCam = ref.effort.rows.filter((r) => r.part === "cams");
    const trs = [...document.querySelectorAll("#effort-panel .ef-row[data-row]")];
    const SR = ref.effort.sample_rows[picks[0]];
    res.panel = {
      rows_shown: trs.length, rows_expected: rowsCam.length,
      bad: trs.filter((tr) => {
        const v = SR[tr.dataset.row];
        const r = rowsCam.find((x) => x.id === tr.dataset.row);
        const q = (c) => tr.querySelector(c)?.textContent || "";
        return !r || (v ? Number(tr.dataset.u) !== v.u || q(".u") !== fmtU(v.u) : tr.dataset.u !== "") || q(".chk").indexOf(r.check) !== 0 ||
          !q(".load").startsWith(r.load) || !q(".allow") || q(".src") !== r.source_file || q(".tag") !== r.tag;
      }).map((tr) => tr.dataset.row),
      scaling_note: /load direction/.test($("effort-panel").innerText),
    };
    res.panel_ok = res.panel.rows_shown === res.panel.rows_expected && res.panel.bad.length === 0 && res.panel.scaling_note;

    // 5. forces: every family at full draw and in the trigger pull, one scale, per-family toggles
    const fams = () => {
      const g = overlays.groups.forces;
      const all = [...g.children.filter((c) => c.userData.forceKey), ...(g.getObjectByName("force-extra")?.children || [])];
      const out = {};
      for (const a of all) {
        const fk = a.userData.family || familyOf(a.userData.forceKey);
        out[fk] = (out[fk] || 0) + 1;
      }
      const leg = g.getObjectByName("force-legend");
      const per = (a) => arrowLength(a) / Math.abs(a.userData.N);
      const L = leg ? per(leg) : null;
      return { count: out, n: all.length, legends: g.children.filter((c) => c.name === "force-legend").length, max_rel_dev: all.length && L ? Math.max(...all.map((a) => Math.abs(per(a) - L) / L)) : null };
    };
    const iPull = last("trigger_pull")[Math.floor(last("trigger_pull").length / 2)];
    setSample(picks[0]);
    const atDraw = fams();
    const hand = S.extraForces.find((x) => x.key === "hand_on_lever");
    const leverPose = S.payload.samples[picks[0]].poses.lever;
    setSample(iPull);
    const atPull = fams();
    const finger = S.extraForces.find((x) => x.key === "trigger_finger");
    const trigPose = S.payload.samples[iPull].poses.trigger;
    const dist = (a, b) => Math.hypot(a[0] - b[0], a[2] - b[2]);
    const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    const sp = S.parts.find((q) => q.product === "ArmSpacer").info.bbox_B;
    const cadPiv = S.partmap.parts.lever.cad_pose.origin_B;
    res.forces = {
      at_draw: atDraw, at_pull: atPull,
      hand: hand && { N: hand.N, r_mm: dist(hand.at_B, leverPose.origin_B), radial_dot: dot(hand.dir_B, [hand.at_B[0] - leverPose.origin_B[0], 0, hand.at_B[2] - leverPose.origin_B[2]]) },
      armspacer_cad_radius_mm: dist([(sp[0][0] + sp[1][0]) / 2, 0, (sp[0][2] + sp[1][2]) / 2], cadPiv),
      finger: finger && { N: finger.N, r_mm: dist(finger.at_B, trigPose.origin_B), dir_B: finger.dir_B },
      payload_hand_N: RS[picks[0]].forces.find((f) => f.id === "hand_on_lever")?.value_N,
      payload_finger_N: RS[iPull].forces.find((f) => f.id === "trigger_finger")?.value_N,
    };
    // toggle the string family off and back on: only its arrows go
    const cb = document.querySelector('#force-families input[data-family="string"]');
    cb.checked = false;
    cb.dispatchEvent(new Event("change", { bubbles: true }));
    const off = fams();
    cb.checked = true;
    cb.dispatchEvent(new Event("change", { bubbles: true }));
    const on = fams();
    res.forces.toggle = { off: off.count, on: on.count };
    const need = { draw: ["string", "tip", "axle", "hook_nut", "slot", "midarm", "hand"], pull: ["string", "tip", "axle", "hook_nut", "latch", "finger"] };
    res.forces_ok = need.draw.every((k) => atDraw.count[k] > 0) && need.pull.every((k) => atPull.count[k] > 0) &&
      atDraw.legends === 1 && atPull.legends === 1 && atDraw.max_rel_dev < 1e-9 && atPull.max_rel_dev < 1e-9 &&
      !off.count.string && JSON.stringify(on.count) === JSON.stringify(atPull.count) &&
      Object.keys(atPull.count).filter((k) => k !== "string").every((k) => off.count[k] === atPull.count[k]) &&
      !!hand && hand.N === res.forces.payload_hand_N && Math.abs(res.forces.hand.r_mm - Number(/grip radius ([0-9.]+)/.exec(RS[picks[0]].forces.find((f) => f.id === "hand_on_lever").note)[1])) < 1e-6 &&
      Math.abs(res.forces.hand.radial_dot) < 1e-6 && !!finger && finger.N === res.forces.payload_finger_N && Math.abs(res.forces.finger.r_mm - 38) < 1.0 && finger.dir_B[0] < 0;

    // 6. the 154 gr stop peak, mode "peak of this shot": the cam's colour and its rows at the shot's run maxima
    await sh.request({ bolt_gr: 154, dry_fire: false });
    const r154 = await answer({ ...setting, bolt_gr: 154 });
    setEffortMode("peak");
    const pk = r154.effort.peaks.cams;
    const iPk = nearestSample(r154.samples, pk.at.u);
    setSample(iPk);
    select(cam.node);
    const pt = r154.effort.points.find((x) => x.sim === pk.at.sim && x.u === pk.at.u);
    const r025 = pt.rows.find((r) => r.id === "cam_post_root_r025");
    const tr025 = document.querySelector('#effort-panel .ef-row[data-row="cam_post_root_r025"]');
    res.stop154 = {
      sample: iPk, sample_du: Math.abs(r154.samples[iPk].u - pk.at.u), at: pk.at.kind, payload_bolt_gr: S.payload.shot.bolt_gr, cams_u: pk.u, cams_row: pk.row, cam_colour: cam.mesh.material.userData.colour,
      cam_tag: document.querySelector(`#tree li[data-node="${CSS.escape(cam.node)}"] .efmark`)?.textContent,
      r025_payload_u: r025.u, r025_shown_u: tr025 ? Number(tr025.dataset.u) : null, r025_text: tr025?.querySelector(".u")?.textContent,
      tp_peak_N: pt.loads.Tp_N.value,
    };
    res.stop154_ok = res.stop154.payload_bolt_gr === 154 && pk.at.kind === "point_result" && res.stop154.cam_colour === effortColour(pk.u) &&
      res.stop154.r025_shown_u === r025.u && res.stop154.r025_text === fmtU(r025.u) && res.stop154.cam_tag === `u ${fmtU(pk.u)}`;

    // 7. dry fire at EA 1200: the cam above 1, in the over-limit colour (peak of this shot, and now at the stop peak)
    await sh.request({ dry_fire: true, ea_kN: 1200 });
    const rdry = await answer({ ...setting, dry_fire: true, ea_kN: 1200, bolt_gr: null });
    const pd = rdry.effort.peaks.cams;
    const iD = nearestSample(rdry.samples, pd.at.u);
    setSample(iD);
    const dryPeak = { u: pd.u, row: pd.row, colour: cam.mesh.material.userData.colour, tag: document.querySelector(`#tree li[data-node="${CSS.escape(cam.node)}"] .efmark`)?.textContent };
    // "now": the sample the peak is placed at (after the brace crossing a dry fire has no simulated load: grey,
    // no value), and the timeline sample where the cam's own u is largest
    setEffortMode("now");
    const nowE = rdry.effort.samples[iD].cams;
    const atPeakSample = { i: iD, phase: rdry.samples[iD].phase, u: nowE.u, why: nowE.why || null, colour: cam.mesh.material.userData.colour };
    const iMax = rdry.effort.samples.reduce((b, e, i) => ((e.cams.u ?? -1) > (rdry.effort.samples[b].cams.u ?? -1) ? i : b), 0);
    setSample(iMax);
    const maxE = rdry.effort.samples[iMax].cams;
    const atMax = { i: iMax, phase: rdry.samples[iMax].phase, u: maxE.u, colour: cam.mesh.material.userData.colour };
    const colourOk = (x) => (typeof x.u === "number" ? x.colour === effortColour(x.u) : x.colour === NO_VALUE);
    res.dry1200 = { mode: S.payload.shot.mode, ea_kN: S.payload.shot.ea_kN, peak: dryPeak, now_at_peak_sample: atPeakSample, now_max: atMax, governing: rdry.effort.governing.part };
    res.dry1200_ok = res.dry1200.mode === "dry_fire" && res.dry1200.ea_kN === 1200 && pd.u > 1 && dryPeak.colour === OVER_LIMIT &&
      dryPeak.tag === `u ${fmtU(pd.u)}` && colourOk(atPeakSample) && colourOk(atMax) && (atMax.u > 1) === (atMax.colour === OVER_LIMIT);
  } catch (e) {
    res.error = String(e && e.stack ? e.stack : e);
  } finally {
    if (!hadOpenL) document.body.classList.remove("open-left");
    if (!hadOpenR) document.body.classList.remove("open-right");
  }
  res.ui_validated_claims = [$("effort-legend").innerText, $("part-info").innerText, $("notes").innerText].filter((t) => positive(t)).length;
  res.console_errors = consoleErrors.slice(err0);
  res.ms = Math.round(performance.now() - t0);
  res.pass = !res.error && res.effort_on && res.samples_ok && res.no_model_ok && res.legend_ok && res.panel_ok && res.forces_ok && res.stop154_ok && res.dry1200_ok &&
    res.ui_validated_claims === 0 && res.console_errors.length === 0;
  $("selftest").textContent = JSON.stringify(res);
  return res;
}

// TWIN-11 self-test (?build=p2_pick&selftest=polish): camera presets and their eased moves, follow the bolt, phase
// colours and event marks, errors in plain words, the small-screen settings and the drawers. Drawing and layout only.
async function selftestPolish() {
  const res = { small: SMALL, viewport: [innerWidth, innerHeight] };
  try {
    const gl = renderer.getContext();
    res.msaa = gl.getContextAttributes().antialias;
    res.pixel_ratio = renderer.getPixelRatio();
    res.device_pixel_ratio = window.devicePixelRatio;
    res.view_css = [host.clientWidth, host.clientHeight];
    res.scroll_w = document.documentElement.scrollWidth;
    res.touch_action = getComputedStyle(renderer.domElement).touchAction;
    res.load_card = { hidden: $("load-card").hidden, state: $("load-card").dataset.state, steps: loadCard.steps.length };
    // presets: each lands on its own pose; close-ups are centred on their parts as drawn now
    res.presets = {};
    for (const name of Object.keys(CAM_PRESETS)) {
      await camPreset(name, 0);
      const want = rig.poseOf(name);
      const P = CAM_PRESETS[name];
      const c = P.nodes ? boxOfNodes(P.nodes).getCenter(new THREE.Vector3()) : bbox.getCenter(new THREE.Vector3());
      res.presets[name] = { d_pos: camera.position.distanceTo(want.pos), d_target_centre: controls.target.distanceTo(c), on: document.querySelector(`[data-cam="${name}"]`)?.classList.contains("on") ?? S.view === name }; // TWIN-CLEAN-UI: presets without a button (the cube's home = hero)
    }
    // the trigger close-up's cut-away hides only parts wholly on the -Y side, never its own parts; the next preset
    // puts every one of them back
    const vis0 = S.parts.filter((p) => p.mesh.visible).length;
    await camPreset("trigger", 0);
    const cut = S.cutaway ? [...S.cutaway.nodes] : [];
    const cutBoxes = cut.map((n) => new THREE.Box3().setFromObject(S.byNode[n].mesh));
    res.cutaway = { n: cut.length, hidden: cut.every((n) => !S.byNode[n].mesh.visible), own_visible: CAM_PRESETS.trigger.nodes.every((n) => S.byNode[n].mesh.visible),
      max_y: cutBoxes.length ? Math.max(...cutBoxes.map((b) => b.max.y)) : null, chip: !$("cutaway").hidden };
    await camPreset("hero", 0);
    res.cutaway.restored = cut.every((n) => S.byNode[n].mesh.visible) && S.parts.filter((p) => p.mesh.visible).length === vis0 && $("cutaway").hidden;
    // the eased move: driven at chosen times, the camera is part way along the ease, then exactly there
    await camPreset("hero", 0);
    const from = camera.position.clone();
    const go = camPreset("side", 1000);
    const m = rig.move;
    const ease = [];
    for (const f of [0.25, 0.5, 0.75]) {
      rig.step(m.t0 + f * 1000);
      ease.push({ t: f, at: +(camera.position.distanceTo(from) / m.p1.distanceTo(from)).toFixed(6) });
    }
    rig.step(m.t0 + 1000);
    await go;
    res.ease = { samples: ease, end_d: camera.position.distanceTo(rig.poseOf("side").pos) };
    // follow the bolt through the launch: the orbit target is on the bolt's middle at every sample
    await camPreset("hero", 0);
    $("follow-bolt").click();
    const launch = S.payload.samples.map((x, i) => [x.phase, i]).filter((x) => x[0] === "launch").map((x) => x[1]);
    res.follow = [];
    for (const i of launch) {
      setSample(i);
      if (rig.move) rig.step(rig.move.t0 + rig.move.ms); // finish the centring move at once (no wall clock here)
      const b = boltPoint();
      res.follow.push(b ? controls.target.distanceTo(new THREE.Vector3(...b)) : null);
    }
    $("follow-bolt").click();
    res.follow_max = Math.max(...res.follow.filter((x) => x !== null));
    res.follow_n = res.follow.filter((x) => x !== null).length;
    // timeline: one colour per phase, the event marks
    const bands = [...document.querySelectorAll("#tl-bands .band")];
    res.phase_colours = bands.map((b) => getComputedStyle(b).getPropertyValue("--ph").trim());
    res.event_marks = [...document.querySelectorAll("#tl-bands .ev-mark")].map((e) => e.dataset.ev);
    // errors in plain words
    const cases = { server: "TypeError: Failed to fetch", mesh: "No mesh set served. Run: python -m tools.mesh_pipeline --mirror-only",
      warm: "/api/twin/timeline: still warming after 300 s", build: "/api/twin/run_info?build=x failed: 400 {\"detail\":\"unknown build 'x'\"}",
      sim: "/api/twin/timeline failed: 500 boom", webgl: "WebGL: Error creating WebGL context." };
    res.plain = Object.fromEntries(Object.entries(cases).map(([k, msg]) => [k, plainError(new Error(msg)).kind === k]));
    // panels: the buttons open and close them (desktop: collapse; small screen: drawers over the view)
    const side = (k) => (SMALL ? document.body.classList.contains(`open-${k}`) : !document.body.classList.contains(`hide-${k}`));
    const before = { left: side("left"), right: side("right") };
    $("btn-right").click();
    const mid = { left: side("left"), right: side("right"), scrim: !$("scrim").hidden };
    $("btn-right").click();
    res.panels = { before, after_click: mid, after_second_click: { left: side("left"), right: side("right") } };
    res.hud_folded = $("hud").classList.contains("folded");
    res.console_errors = consoleErrors.slice();
    const close = (x) => x !== null && x < 1e-6;
    res.presets_ok = Object.values(res.presets).every((x) => x.d_pos < 1e-6 && x.d_target_centre < 1e-6 && x.on) &&
      res.cutaway.n > 0 && res.cutaway.hidden && res.cutaway.own_visible && res.cutaway.max_y <= 0.5 && res.cutaway.chip && res.cutaway.restored;
    res.ease_ok = ease.every((e) => Math.abs(e.at - +((e.t < 0.5 ? 4 * e.t ** 3 : 1 - Math.pow(-2 * e.t + 2, 3) / 2)).toFixed(6)) < 2e-6) && res.ease.end_d < 1e-6;
    res.follow_ok = res.follow_n >= 5 && res.follow.filter((x) => x !== null).every(close);
    res.timeline_ok = res.phase_colours.length === 9 && new Set(res.phase_colours).size === 9 && !res.phase_colours.includes("") && res.event_marks.length >= 5;
    res.plain_ok = Object.values(res.plain).every(Boolean);
    res.small_ok = SMALL
      ? res.msaa === false && res.pixel_ratio <= 2 && res.hud_folded && before.left === false && before.right === false && mid.right && mid.scrim && !res.panels.after_second_click.right && res.view_css[1] >= 0.35 * innerHeight
      : res.pixel_ratio <= 2 && before.left && before.right && !mid.right && res.panels.after_second_click.right;
    res.layout_ok = res.scroll_w <= innerWidth && res.touch_action === "none" && res.load_card.hidden && res.load_card.state === "done" && res.load_card.steps >= 3;
    res.pass = res.presets_ok && res.ease_ok && res.follow_ok && res.timeline_ok && res.plain_ok && res.small_ok && res.layout_ok && res.console_errors.length === 0;
  } catch (e) {
    res.error = String(e && e.stack ? e.stack : e);
    res.pass = false;
  }
  const pre = $("selftest");
  pre.textContent = JSON.stringify(res);
  return res;
}

const poseMatrixOf = (pose) => {
  const m = new THREE.Matrix4().makeRotationAxis(new THREE.Vector3(...pose.axis_B).normalize(), THREE.MathUtils.degToRad(pose.angle_deg));
  return m.setPosition(pose.origin_B[0], pose.origin_B[1], pose.origin_B[2]);
};

// ---------------------------------------------------------------- boot
let bootStage = "loading the CAD parts";
async function boot() {
  try {
    await loadGeometry();
    bootStage = "building the part tree";
    buildTree();
    // TWIN-11: without ?view= the page opens on the hero preset (fits a phone screen too); ?view= as before
    if (params.has("view")) setView(params.get("view"));
    else camPreset("hero", 0);
    bootStage = BUILD ? `loading build ${BUILD}` : "running the simulations";
    // TWIN-CLEAN-UI: ?slowload=ms holds the run back that long (a slow start, like the API warming a build) so the
    // startup settings can be checked on a slow load (ws_v/a/boot_check.js)
    if (params.has("slowload")) await new Promise((r) => setTimeout(r, Number(params.get("slowload")) || 0));
    await loadRun();
    bootStage = "drawing the first sample";
    wireForceScale();
    buildTimelineUI();
    if (S.shot) {
      S.shot.wire(playback, setU);
      renderBands();
    }
    if (BUILD) {
      loadRanges(BUILD);
      wireRanges(() => { // the answer on the page; in Play, with the bolt and cord chosen there
        const sel = window.PX2V.toy?.on ? window.PX2V.toy.shotSel() : null;
        return sel ? { ...S.payload, shot: { ...S.payload.shot, mode: sel.gr === null ? "dry_fire" : "bolt", bolt_gr: sel.gr, ea_kN: sel.ea } } : S.payload;
      });
    }
    document.querySelectorAll("[data-view]").forEach((b) => b.addEventListener("click", () => setView(b.dataset.view)));
    document.querySelectorAll("[data-cam]").forEach((b) => b.addEventListener("click", () => camPreset(b.dataset.cam)));
    $("follow-bolt").addEventListener("change", (e) => {
      rig.setFollow(e.target.checked);
      if (e.target.checked) rig.onBolt(boltPoint());
    });
    // TOY-SAFE: the timeline's safety step
    S.safetyStep = params.get("safety") === "1";
    const sfOpt = $("safety-step");
    if (sfOpt) {
      sfOpt.checked = S.safetyStep;
      sfOpt.addEventListener("change", () => {
        S.safetyStep = sfOpt.checked;
        if (!window.PX2V.toy?.on) setU(S.u); // Play has its own switch; leaving it sets the timeline again
      });
    }
    wirePanels({ onResize: resize });
    document.addEventListener("click", (e) => {
      if (e.target.closest(".drawer-btn, #btn-left, #btn-right, #scrim")) flushDrawers();
    });
    new MutationObserver(() => flushDrawers()).observe(document.body, { attributes: true, attributeFilter: ["class"] });
    // TWIN-CLEAN-UI (Gabriel 12-13: "orthographic views menu should be a little cube instead like in fusion"): the view
    // cube replaces Hero, Side, Top, Cam, Fit and the Iso / Top / Side buttons; its home button is the hero view.
    if (!params.has("nocube")) {
      S.cube = new ViewCube({ host: host.parentElement || host, camera, controls, size: SMALL ? 100 : 96,
        onPick: (dir, key) => cubeView(dir, key), onHome: () => camPreset("hero") });
      S.cube.update();
    }
    // URL state, so a headless browser can reproduce any screen
    if (params.has("ov")) {
      const on = new Set(params.get("ov").split(",").filter(Boolean));
      for (const d of overlays.defs) overlays.state[d.key].enabled = on.has(d.key);
    }
    if (params.get("fe") === "1" || params.get("colour") === "fe") {
      overlays.state.fe_stress.enabled = true;
      overlays.state.fe_mesh.enabled = true; // TWIN-GAB4: the FE stress view opens with its mesh on
    }
    if (params.get("femesh") === "1") overlays.state.fe_mesh.enabled = true; // VIEW-MESH
    if (params.get("femesh") === "0") overlays.holdOff("fe_mesh"); // TWIN-GAB4: FE view without the mesh (held through mode changes)
    if (params.has("hide")) {
      const hide = params.get("hide").split(",");
      S.parts.filter((p) => hide.includes(p.assembly) || hide.includes(p.product)).forEach((p) => setPartVisible(p, false));
    }
    setLook();
    let u = 0;
    if (params.has("phase")) u = uOfFrame(S.bands, params.get("phase"), Number(params.get("k") || 0));
    else if (params.has("u")) u = Number(params.get("u"));
    else u = uOfFrame(S.bands, "draw", S.bands.find((b) => b.key === "draw").n - 1);
    setU(u);
    if (params.has("sel")) select(params.get("sel"));
    else select(null);
    if (params.has("zoom")) setView(params.get("view") || "iso", new THREE.Box3().setFromObject(S.byNode[params.get("zoom")].mesh).expandByScalar(Number(params.get("pad") || 20)));
    loadCard.done();
    if (params.has("selftest")) {
      const m = params.get("selftest");
      if (m !== "motion") await (m === "anim" ? selftestAnimOnly() : m === "shot" ? selftestShot() : m === "smooth" ? selftestSmooth() : m === "effort" ? selftestEffort() : m === "polish" ? selftestPolish() : selftest());
    }
    drawNow();
    window.PX2V = { S, ready: true, select, setLook, setU, queueScrubU, flushDrawers, setView, pickAt, selftest, overlays, camera, controls, draw: drawNow, requestDraw: draw, uOfFrame, auditState, readouts, sampleIndex, setSample, playback, pinForce, partMatrix, anim: S.anim, namedSamples, shot: S.shot, hud: () => (S.hud ? JSON.parse(JSON.stringify(S.hud)) : null), effort: S.effort, setEffortMode, setForceFamily, effortState: () => JSON.parse(JSON.stringify(S.effort.state)),
      feStress: S.feStress, setFeStress: (on) => overlays.setEnabled("fe_stress", !!on), setFeCase, setFeScaleMode, refreshEffort,
      limbRoot: () => (S.limbRoot ? JSON.parse(JSON.stringify(S.limbRoot.state())) : null), // LIMB-ROOT-TWIN
      feMesh: () => (S.feMesh ? S.feMesh.state() : null), setFeMesh: (on) => overlays.setEnabled("fe_mesh", !!on), // VIEW-MESH
      setFeMeshEdge: (e) => { S.feMesh?.setEdge(e); draw(); }, // TWIN-GAB4: "auto" | "white" | "black"
      setFeColourMode: (m) => { S.feStress?.setColourMode(m); refreshEffort(); draw(); }, // TWIN-GAB5: "margin" | "weak"
      feState: () => (S.feStress ? JSON.parse(JSON.stringify(S.feStress.state)) : {}),
      fitSelected: (view = "iso", pad = 20) => S.selected && setView(view, new THREE.Box3().setFromObject(S.byNode[S.selected].mesh).expandByScalar(pad)),
      // TWIN-11
      // building blocks for TWIN-UI: setCameraPreset(name, ms) -> Promise; followBolt(on) -> on
      setCameraPreset: (name, ms) => camPreset(name, ms),
      followBolt: (on) => {
        $("follow-bolt").checked = !!on;
        rig.setFollow(!!on);
        if (on) rig.onBolt(boltPoint());
        return rig.follow;
      },
      camPreset, cubeView, cube: () => S.cube, rig, CAM_PRESETS, pickForceAt, boltPoint, stage: { shadows: stage.shadows }, shadowDirty, setPartVisible, loadMs: loadCard.ms, loadSteps: loadCard.steps.map((x) => x.text), small: SMALL,
      // moving: the cursor steps through the cycle, one sample per frame (every part re-placed); false: camera still
      frameTime: (n = 120, moving = true) => (window.PX2V.toy?.on && moving ? playFrameTime(n) : measureFrameTime({ renderer, renderFrame: drawNow, n, frame: moving ? (i) => S.payload && setSample(i % S.payload.samples.length) : () => {} })),
      plainError: (m) => plainError(new Error(m)),
      // TWIN-UI4-C: what the trigger and the HandleSwivel do at the cursor
      motion: () => motionState(),
      // TWIN-GAB4 item 1: the wrapped strings at the cursor (numbers for test_string_wrap.py); wrapsOn(false) draws the
      // strings as before (to time a frame without the wraps)
      wraps: () => (S.anim ? { error: S.wrapError || null, geo: !!S.anim.wrapGeo, ...S.anim.wrapReport() } : null),
      ends: () => (S.anim ? S.anim.endReport() : null), // TWIN-FIX4 item 4: string ends to their cam post eyes
      wrapsOn: (on) => { if (S.anim) { S.anim.wrapsOn = on !== false; if (S.cur && S.contract?.kind === "v1") S.anim.update(S.cur, S.drawFrame); } } };
    document.body.dataset.ready = "1";
    if (params.get("selftest") === "motion") await selftestMotion();
    // TOY-SHELL: the Play link enters Play in place (the timeline's u is kept for the way back); ?play=1 at load
    $("va-play-link")?.addEventListener("click", (e) => {
      e.preventDefault();
      enterPlay().catch((err) => console.error(`Play: ${err.message || err}`));
    });
    if (params.get("play") === "1") await enterPlay().catch((err) => console.error(`Play: ${err.message || err}`));
    else warmPlaySoon();
  } catch (err) {
    console.error(err);
    $("notes").innerHTML = `<div class="err">${err.message}</div>`;
    loadCard.error(err, bootStage);
    document.body.dataset.ready = "error";
    window.PX2V = { S, ready: false, error: String(err) };
  }
}
if (params.has("embed")) document.body.classList.add("embed");
boot();
