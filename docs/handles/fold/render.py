"""Draws any folding-handle design on today's bow: same cameras, light, materials and picture names for every option.

A design is one JSON file (paths relative to it), frame B, mm, everything drawn in the DOWN position:

  {"title": "Option 1", "pivot": [-334, -16], "fold_deg": 150,
   "pull": [dx, dy, dz],                    optional: the handle slides this far, turns, slides back (mechanism "key")
   "parts": [{"mesh": "x.glb", "node": "bone",       .glb node, or a whole .stl / .step
              "material": "al7075",                  a key of REAL_MATERIALS in px2_twin/web/3d/looks.js, or "wood"
              "group": "fixed" | "moving" | "latch",
              "release": {"shift": [dx, dy, dz]} or {"turn": [x, z], "deg": 9}       latch only
                         or {"tilt": [x, y, z], "axis": [ax, ay, az], "deg": 8}}]}   a see-saw

  python docs/handles/fold/render.py design.json out_dir [--only rear34_down,latch_down] [--no-gif] [--today]
  python docs/handles/fold/render.py --mechanisms        draws the three block models of mechanisms.py

Pictures (1600 x 1200): rear34_down, rear34_folded, side_down, side_folded, latch_down, latch_folded, hand_down,
hand_folded; motion.gif (release, fold, arm to its rear stop and back, fold down, click). --today adds today's rear end
from the same cameras (today_rear34, today_side). The hand is a plain 95th % block hand (breadth 96 mm), not a study.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import math
import sys
import threading
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image

import interface as I

ROOT = I.ROOT
sys.path.insert(0, str(ROOT / "px2_twin" / "web" / "3d" / "checks"))
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS, free_port, wait_http  # noqa: E402

W, H = 1600, 1200
SCN = ROOT / "scratch" / "handle_fold" / "scene"
CAMS = {
    "rear34": {"target": [-322, 14, -22], "dir": [-0.74, 0.56, 0.37], "dist": 700, "fov": 25},
    "side": {"target": [-325, 0, -25], "dir": [0, 1, 0], "dist": 1600, "fov": 12},     # from the left: front to the left
    "latch_down": {"target": [-322, 8, -28], "dir": [-0.42, 0.84, -0.33], "dist": 330, "fov": 26},
    "latch_folded": {"target": [-350, 8, -10], "dir": [-0.42, 0.86, 0.28], "dist": 330, "fov": 26},
}
SHOTS = {"rear34_down": ("rear34", 0, False), "rear34_folded": ("rear34", 1, False), "side_down": ("side", 0, False),
         "side_folded": ("side", 1, False), "latch_down": ("latch_down", 0, False),
         "latch_folded": ("latch_folded", 1, False), "hand_down": ("rear34", 0, True), "hand_folded": ("rear34", 1, True)}

PAGE = r"""<!doctype html><html><head><meta charset="utf-8">
<script type="importmap">{"imports":{"three":"/px2_twin/web/3d/vendor/three/three.module.min.js","three/addons/":"/px2_twin/web/3d/vendor/three/addons/"}}</script>
<style>html,body{margin:0;background:#f4f5f6;overflow:hidden}</style></head><body><script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/RoomEnvironment.js';
import { toCreasedNormals } from 'three/addons/BufferGeometryUtils.js';
import { REAL_MATERIALS, realAppearance } from '/px2_twin/web/3d/looks.js';
const r = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true});
r.setPixelRatio(1); r.setSize(innerWidth, innerHeight); document.body.prepend(r.domElement);
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 0.72; r.shadowMap.enabled = true;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xf4f5f6);
scene.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(30, innerWidth/innerHeight, 10, 6000); cam.up.set(0,0,1);
const key = new THREE.DirectionalLight(0xffffff, 1.8); key.castShadow = true; key.shadow.mapSize.set(2048,2048);
Object.assign(key.shadow.camera, {left:-260,right:260,top:260,bottom:-260,near:10,far:2500}); key.shadow.bias = -0.0006;
scene.add(key, key.target);
const S = await (await fetch('scene.json')).json(), objs = [], cache = {};
function look(o) {
  const k = o.material || realAppearance(o.product, o.cls).key;
  if (cache[k]) return cache[k];
  let a = REAL_MATERIALS[k];
  if (k === 'wood') a = {hex:'#9a6234', metalness:0, roughness:0.55};
  if (k === 'hand') a = {hex:'#e8b899', metalness:0, roughness:0.8};
  if (!a) a = {hex:'#a9adb3', metalness:1, roughness:0.35};
  return cache[k] = new THREE.MeshStandardMaterial({color: a.hex ? new THREE.Color(a.hex) : new THREE.Color(...a.color),
    metalness: a.metalness, roughness: a.roughness, envMapIntensity: 0.75, side: THREE.DoubleSide,
    transparent: k==='hand', opacity: k==='hand'?0.5:1, depthWrite: k!=='hand'});
}
for (const o of S.objects) {
  const b = await (await fetch(o.file)).arrayBuffer(), [nv, nf] = new Uint32Array(b, 0, 2);
  let g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(b, 8, nv*3), 3));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(b, 8 + nv*12, nf*3), 1));
  g = toCreasedNormals(g, o.material==='hand' ? 1.5 : 0.5);
  const m = new THREE.Mesh(g, look(o)); m.matrixAutoUpdate = false; m.castShadow = m.receiveShadow = o.material !== 'hand';
  m.renderOrder = o.material==='hand' ? 2 : 0; m.userData = o; scene.add(m); objs.push(m);
}
const T = (v)=>new THREE.Matrix4().makeTranslation(...v), rad = THREE.MathUtils.degToRad;
function about(x, z, deg) {
  return T([x,0,z]).multiply(new THREE.Matrix4().makeRotationY(rad(deg))).multiply(T([-x,0,-z]));
}
function tilt(q, s) {
  return T(q.tilt).multiply(new THREE.Matrix4().makeRotationAxis(new THREE.Vector3(...q.axis).normalize(), rad(q.deg*s))).multiply(T(q.tilt.map(v=>-v)));
}
window.shot = (st) => {
  const f = st.fold || 0, s = st.release || 0, p = st.pull || 0, P = S.pivot;
  const M = about(P[0], P[1], S.fold_deg*f);
  if (S.pull) M.multiply(T(S.pull.map(v=>v*p)));
  for (const m of objs) {
    const o = m.userData; let X = new THREE.Matrix4(), vis = true;
    if (o.group === 'today') vis = !!st.today;
    if (['fixed','moving','latch'].includes(o.group)) vis = !st.today;
    if (o.group === 'cut') vis = !st.today;
    if (o.group === 'hand_down') vis = !!st.hand && f < 0.5;
    if (o.group === 'hand_folded') vis = !!st.hand && f > 0.5;
    if (o.group === 'moving' || o.group === 'latch') X = M.clone();
    if (o.group === 'latch' && o.release) X.multiply(o.release.tilt ? tilt(o.release, s) : o.release.shift ? T(o.release.shift.map(v=>v*s)) : about(...o.release.turn, -o.release.deg*s));
    if (o.group === 'arm') X = about(S.arm.pivot[0], S.arm.pivot[1], S.arm.cad_deg - (st.arm ?? S.arm.cad_deg));
    m.visible = vis; m.matrix.copy(X); m.matrixWorldNeedsUpdate = true;
  }
  const c = st.cam, tg = new THREE.Vector3(...c.target), d = new THREE.Vector3(...c.dir).normalize();
  cam.fov = c.fov; cam.position.copy(tg).addScaledVector(d, c.dist); cam.lookAt(tg); cam.updateProjectionMatrix();
  const rt = new THREE.Vector3().crossVectors(new THREE.Vector3(0,0,1), d).normalize();
  key.position.copy(tg).addScaledVector(d, 500).addScaledVector(new THREE.Vector3(0,0,1), 700).addScaledVector(rt, -350); key.target.position.copy(tg);
  r.render(scene, cam); return true;
};
document.body.dataset.ready = '1';
</script></body></html>
"""


def _write(name, m, objs, **kw):
    v, f = np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)
    if not len(f):
        return
    fn = f"{len(objs):03d}.bin"
    (SCN / fn).write_bytes(np.uint32([len(v), len(f)]).tobytes() + v.tobytes() + f.tobytes())
    objs.append({"name": name, "file": fn, **kw})


def _capsule(p, q, r):
    p, q = np.asarray(p, float), np.asarray(q, float)
    d, n = q - p, float(np.linalg.norm(q - p))
    c = trimesh.creation.capsule(height=n, radius=r, count=[14, 14])
    c.apply_translation(-c.bounds.mean(axis=0))
    c.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], d / n))
    c.apply_translation((p + q) / 2)
    return c


def hand(folded):
    """Right hand closed round the grip (drawn on the lowered grip). Folded, the other way up and palm at the rear."""
    a, b, vc = I.DEPTH / 2, I.WIDTH / 2, I.DEPTH / 2

    def on(u, phi, off):                       # phi 0 = finger side, pi = back of the grip, -pi/2 = right side
        c = I.W0 + I.AX * u + I.NRM * (vc + (a + off) * math.cos(phi))
        return np.array([c[0], (b + off) * math.sin(phi), c[1]])

    flip = (lambda u: 2 * I.HAND_U0 + I.HAND_BREADTH - u + 4) if folded else (lambda u: u)
    turn = (lambda p: math.pi - p) if folded else (lambda p: p)
    fw, u0, out = I.HAND_BREADTH / 4, I.HAND_U0, []
    for i in range(4):
        u = u0 + fw * (i + 0.5)
        ph = [math.pi * 1.15, math.pi * 1.45, -1.15, -0.4, 0.4, 1.2]
        ph = [p - 2 * math.pi if p > math.pi else p for p in ph]
        rr = 11.0 - 0.5 * i
        pts = [on(flip(u), turn(p), rr + (4 if k < 2 else 0)) for k, p in enumerate(ph)]
        if i == 0 and not folded:              # trigger finger
            pts = pts[:3] + [np.array([I.TRIGGER_FACE[0] - 34, -15, I.TRIGGER_FACE[1] - 1]),
                             np.array([I.TRIGGER_FACE[0] + 4, -7, I.TRIGGER_FACE[1] - 3])]
        out += [_capsule(p, q, rr) for p, q in zip(pts, pts[1:])]
    t = [on(flip(u0 + 30), turn(2.6), 15), on(flip(u0 + 14), turn(1.9), 12), on(flip(u0 + 8), turn(1.0), 11)]
    out += [_capsule(p, q, 11.5) for p, q in zip(t, t[1:])]
    heel = on(flip(u0 + 66), turn(-2.75), 18)
    back = np.array([-90.0, -10.0, -25.0])
    if folded:                                 # direction of the forearm once the handle is up: from behind, a bit low
        ang = math.radians(I.FOLD)
        d = np.array([-95.0, -10.0, -25.0])
        back = np.array([math.cos(ang) * d[0] - math.sin(ang) * d[2], d[1], math.sin(ang) * d[0] + math.cos(ang) * d[2]])
    out.append(_capsule(heel, heel + back, 27))
    return trimesh.util.concatenate(out)


def load_part(base, p):
    f = (base / p["mesh"]).resolve()
    m = trimesh.load(f) if f.suffix.lower() not in (".step", ".stp") else _step(f)
    if isinstance(m, trimesh.Scene):
        if "node" in p:
            T, g = m.graph[p["node"]]
            m = m.geometry[g].copy()
            m.apply_transform(T)
        else:
            m = m.to_geometry()
    return m


def _step(f):
    import gmsh
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.model.occ.importShapes(str(f))
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 32)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 8)
    gmsh.model.mesh.generate(2)
    t = SCN / "_step.stl"
    gmsh.write(str(t))
    gmsh.finalize()
    return trimesh.load(t)


def scene(design, base, cut_z=I.CHEEK_CUT_Z):
    SCN.mkdir(parents=True, exist_ok=True)
    meta = {p["node"]: p for p in json.loads((ROOT / "data/meshes" / I.MESH_SET / "parts.json").read_text(encoding="utf-8"))["parts"]}
    objs, midarm = [], ("PlateMidarm",)
    for n, m in I.bow().items():
        if n.startswith(midarm) or m.bounds[0][0] > 60 or n.startswith("Preload"):
            continue
        q = {"product": n.split("#")[0], "cls": meta.get(n, {}).get("material_class", "")}
        if n in I.REPLACED:
            _write(n, m, objs, group="today", **q)
        elif n in ("HandleLeft#1", "HandleRight#1", "HandleMiddle#1"):
            _write(n, m, objs, group="today", **q)
            _write(n + " cut", trimesh.intersections.slice_mesh_plane(m, [0, 0, 1], [0, 0, cut_z]), objs, group="cut", **q)
        elif n in I.ARM:
            _write(n, m, objs, group="arm", **q)
        else:
            _write(n, m, objs, group="bow", **q)
    for p in design["parts"]:
        _write(p.get("node", p["mesh"]), load_part(base, p), objs, group=p["group"], material=p["material"], release=p.get("release"))
    P, F = design.get("pivot", I.PIVOT), design.get("fold_deg", I.FOLD)
    _write("hand down", hand(False), objs, group="hand_down", material="hand")
    h = hand(True)
    h.apply_translation([-P[0], 0, -P[1]])
    h.apply_transform(trimesh.transformations.rotation_matrix(math.radians(F), [0, 1, 0]))
    h.apply_translation([P[0], 0, P[1]])
    _write("hand folded", h, objs, group="hand_folded", material="hand")
    (SCN / "scene.json").write_text(json.dumps({"objects": objs, "pivot": P, "fold_deg": F, "pull": design.get("pull"),
        "arm": {"pivot": I.ARM_PIVOT, "cad_deg": I.ARM_CAD_DEG}}), encoding="utf-8", newline="\n")
    (SCN / "index.html").write_text(PAGE, encoding="utf-8", newline="\n")


def render(design_file, out, only=None, gif=True, today=False):
    design_file, out = Path(design_file).resolve(), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    scene(json.loads(design_file.read_text(encoding="utf-8")), design_file.parent)
    port = free_port()

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{port}/scratch/handle_fold/scene/index.html"
        wait_http(url)
        exe = next(b for b in BROWSERS if Path(b).exists())
        with Headless(exe, W, H, ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"], QUIET_FLAGS, tag="px2hf_") as hb:
            c = hb.page()
            c.call("Page.enable")
            c.call("Runtime.enable")
            c.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=False)
            c.keep_visible()
            c.goto(url)
            c.wait("document.body && document.body.dataset.ready === '1'", 300)

            def snap(st):
                c.js(f"window.shot({json.dumps(st)})")
                c.shot(SCN / "_shot.png")
                return Image.open(SCN / "_shot.png").convert("RGB")

            todo = [(n, {"cam": CAMS[k], "fold": f, "hand": h}) for n, (k, f, h) in SHOTS.items() if not only or n in only]
            if today:
                todo += [("today_rear34", {"cam": CAMS["rear34"], "today": True}), ("today_side", {"cam": CAMS["side"], "today": True})]
            for n, st in todo:
                snap(st).quantize(200, method=Image.Quantize.MEDIANCUT).save(out / f"{n}.png", optimize=True)
                print(n, flush=True)
            if gif:
                cad, stop = I.ARM_CAD_DEG, I.ARM_STOP_DEG
                fold = [dict(release=1, pull=1, fold=i / 9) for i in range(10)]
                seq = [dict()] * 3 + [dict(release=1), dict(release=1, pull=1)] + fold + [dict(fold=1)] * 3
                seq += [dict(fold=1, arm=cad + (stop - cad) * i / 8) for i in range(1, 9)]
                seq += [dict(fold=1, arm=stop + (cad - stop) * i / 5) for i in range(1, 6)]
                seq += [dict(fold=1, release=1)] + fold[::-1] + [dict()] * 4
                fr = [snap({"cam": CAMS["rear34"], **s}).resize((800, 600), Image.LANCZOS) for s in seq]
                pal = fr[12].quantize(96)
                q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
                q[0].save(out / "motion.gif", save_all=True, append_images=q[1:], duration=110, loop=0, optimize=True, disposal=1)
                print("motion", flush=True)
    finally:
        srv.shutdown()
        srv.server_close()


def mechanisms(only, gif):
    import mechanisms as M
    look = {"7075": "al7075", "steel": "steel", "spring": "steel", "maple": "wood"}
    for i, (name, fn) in enumerate(M.BUILD.items()):
        ps = []
        for p in fn()[0]:
            q = {"mesh": f"{name}.glb", "node": p.name, "group": p.group, "material": look[p.mat]}
            if p.release:
                k = p.release
                q["release"] = ({"shift": list(k[1])} if k[0] == "shift" else {"turn": [float(v) for v in k[1]], "deg": k[2]} if k[0] == "turn"
                                else {"shift": [0.0, float(k[1]), 0.0]} if k[0] == "lift"
                                else {"tilt": [float(v) for v in k[1]], "axis": [float(v) for v in k[2]], "deg": k[3]})
            ps.append(q)
        d = {"title": name, "pivot": I.PIVOT, "fold_deg": I.FOLD, "parts": ps}
        if name == "key":
            a = math.radians(M.KEY_DIR)
            d["pull"] = [M.KEY_PULL * math.cos(a), 0, M.KEY_PULL * math.sin(a)]
        f = M.OUT / f"{name}.json"
        f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        render(f, I.HERE / "pictures" / name, only, gif, today=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("design", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--only")
    ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--today", action="store_true")
    ap.add_argument("--mechanisms", action="store_true")
    a = ap.parse_args()
    sel = a.only.split(",") if a.only else None
    if a.mechanisms:
        mechanisms(sel, not a.no_gif)
    else:
        render(a.design, a.out, sel, not a.no_gif, a.today)
