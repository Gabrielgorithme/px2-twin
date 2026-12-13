"""REAR-HANDLE-3D: draw the scene that rear_handle_3d.py wrote (scratch/rh3d/) in headless Edge with three.js, and
write the stills and GIFs of docs/handles/3d/. VTK is blocked by this PC's application control, so the renders use the
twin's own three.js (px2_twin/web/3d/vendor) and the repo's headless-browser plumbing (browser_life: one browser at a
time, closed with its whole process tree and profile).

Run (after rear_handle_3d.py): C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/3d/render_3d.py
"""
from __future__ import annotations

import functools
import http.server
import io
import json
import sys
import threading
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCN = ROOT / "scratch" / "rh3d"
sys.path.insert(0, str(ROOT / "px2_twin" / "web" / "3d" / "checks"))
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS, free_port, wait_http  # noqa: E402

W, H = 1200, 900

PAGE = r"""<!doctype html><html><head><meta charset="utf-8">
<script type="importmap">{"imports":{"three":"/px2_twin/web/3d/vendor/three/three.module.min.js"}}</script>
<style>html,body{margin:0;background:#fff;overflow:hidden;font-family:Segoe UI,Arial,sans-serif}
#t{position:absolute;left:18px;top:12px;font-size:26px;font-weight:600;color:#222}
#s{position:absolute;left:18px;top:50px;font-size:17px;color:#444;max-width:1100px;line-height:1.3}
#l{position:absolute;left:18px;bottom:12px;font-size:14px;color:#333}
#l span{display:inline-block;width:14px;height:14px;margin:0 5px 0 14px;vertical-align:-2px;border:1px solid #777}
#k{position:absolute;right:18px;bottom:12px;font-size:13px;color:#666}</style></head><body>
<div id="t"></div><div id="s"></div>
<div id="l"><span style="background:#c8925a"></span>maple grip<span style="background:#8fb3d9"></span>new 6061 parts
<span style="background:#4a4f57"></span>steel pins<span style="background:#e07a2a"></span>cocking arm
<span style="background:#a3a8ae"></span>bow (CAD 2026-12-07)<span style="background:#f1c7a6"></span>hand, 95th % male</div>
<div id="k">PX2 REAR-HANDLE-3D concept, not CAD</div>
<script type="module">
import * as THREE from 'three';
const r = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true});
r.setPixelRatio(1); r.setSize(innerWidth, innerHeight); document.body.prepend(r.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xffffff);
const cam = new THREE.PerspectiveCamera(30, innerWidth/innerHeight, 5, 6000); cam.up.set(0,0,1);
scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8a8a, 1.6));
const key = new THREE.DirectionalLight(0xffffff, 2.0); scene.add(key); scene.add(key.target);
const fill = new THREE.DirectionalLight(0xffffff, 0.6); scene.add(fill); scene.add(fill.target);
const COL = {bow:0xa3a8ae, arm:0xe07a2a, wood:0xc8925a, alu:0x8fb3d9, steel:0x4a4f57, hand:0xf1c7a6};
const S = await (await fetch('scene.json')).json();
const objs = [];
for (const o of S.objects) {
  const buf = await (await fetch(o.file)).arrayBuffer();
  const [nv, nf] = new Uint32Array(buf, 0, 2);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(buf, 8, nv*3), 3));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, 8 + nv*12, nf*3), 1));
  if (!o.flat) g.computeVertexNormals();
  const hand = o.role === 'hand';
  const m = new THREE.MeshStandardMaterial({color: COL[o.role], roughness: o.role==='steel'?0.35:0.65,
     metalness: (o.role==='steel'||o.role==='alu')?0.25:0.0, flatShading: !!o.flat,
     transparent: hand, opacity: hand?0.42:1, depthWrite: !hand, side: THREE.DoubleSide});
  const mesh = new THREE.Mesh(g, m); mesh.matrixAutoUpdate = false; mesh.renderOrder = hand?2:0;
  mesh.userData = o; scene.add(mesh); objs.push(mesh);
}
const V = (a)=>new THREE.Vector3(...a);
function motion(mo, s) {
  const M = new THREE.Matrix4();
  if (!mo || !mo.type) return M;
  if (mo.type === 'trans') return M.makeTranslation(mo.vec[0]*s, mo.vec[1]*s, mo.vec[2]*s);
  const ax = mo.type==='roty' ? V([0,1,0]) : V([1,0,0]);
  const o = V(mo.origin);
  const R = new THREE.Matrix4().makeRotationAxis(ax, THREE.MathUtils.degToRad(mo.deg*s));
  return new THREE.Matrix4().makeTranslation(o.x,o.y,o.z).multiply(R).multiply(new THREE.Matrix4().makeTranslation(-o.x,-o.y,-o.z));
}
window.shot = (st) => {
  const lat = st.concept==='D' ? 0 : 0.15;
  const sl = lat ? Math.min(1, st.t/lat) : 0;
  const sg = lat ? Math.max(0, (st.t-lat)/(1-lat)) : st.t;
  for (const m of objs) {
    const o = m.userData, mo = o.motion || {};
    let vis = true, M = new THREE.Matrix4();
    if (o.role === 'hand') vis = !!st.hand;
    if (mo.concept) vis = mo.concept === st.concept;
    if (mo.kind === 'grip') M = motion(mo, sg);
    if (mo.kind === 'latch') M = new THREE.Matrix4().makeTranslation(mo.vec[0]*sl, mo.vec[1]*sl, mo.vec[2]*sl);
    if (mo.kind === 'arm') M = motion({type:'roty', origin: mo.origin, deg: S.arm.cad_deg - st.arm}, 1);
    m.visible = vis; m.matrix.copy(M); m.matrixWorldNeedsUpdate = true;
  }
  const c = st.cam, tg = V(c.target), d = V(c.dir).normalize();
  cam.fov = c.fov || 30; cam.position.copy(tg.clone().addScaledVector(d, c.dist)); cam.lookAt(tg); cam.updateProjectionMatrix();
  const right = new THREE.Vector3().crossVectors(d, V([0,0,1])).normalize();
  key.position.copy(cam.position).addScaledVector(V([0,0,1]), c.dist*0.8).addScaledVector(right, c.dist*0.5); key.target.position.copy(tg);
  fill.position.copy(tg).addScaledVector(d, -c.dist).addScaledVector(V([0,0,1]), -c.dist*0.3); fill.target.position.copy(tg);
  document.getElementById('t').textContent = st.title || '';
  document.getElementById('s').textContent = st.sub || '';
  document.getElementById('l').style.display = st.legend===false ? 'none' : 'block';
  r.render(scene, cam);
  return true;
};
document.body.dataset.ready = '1';
</script></body></html>
"""

# ---------------------------------------------------------------- views (frame B: x forward, y left, z up)
# 3/4 from the front right, a little below the limbs (the limbs reach |y| 90 and would hide the grip from above)
TQ = {"target": [-292, -5, -66], "dir": [0.55, -0.80, -0.14], "dist": 640}
TQ_C = {"target": [-295, -45, -60], "dir": [0.50, -0.82, -0.18], "dist": 760}
SIDE = {"target": [-300, 0, -60], "dir": [0, -1, 0], "dist": 1500, "fov": 16}  # from the right, front to the right
CLOSE = {
    "A": {"target": [-300, 12, -42], "dir": [-0.30, 0.90, -0.32], "dist": 400},  # left, a little rear and below
    "C": {"target": [-280, -6, -38], "dir": [0.62, -0.38, -0.69], "dist": 400},  # below-front-right: hinge and latch
    "D": {"target": [-312, 0, -42], "dir": [-0.70, 0.40, -0.59], "dist": 300},  # rear-left-below: block and pins
}
NAME = {"A": "A  rear fold", "C": "C  side fold", "D": "D  split grip (new)"}
HOW = {
    "A": ("Shoot: hand on the grip, finger on the trigger; the plunger on the left locks the grip.",
          "Cock: pull the plunger knob with the thumb, swing the grip 130 deg back, pull the arm through, swing it back (click)."),
    "C": ("Shoot: hand on the grip; the plunger on the left locks the grip, the hinge on the right takes the loads.",
          "Cock: pull the plunger, fold the grip 90 deg to the right, hold it as a side handle and pull the arm through."),
    "D": ("Shoot: the two maple halves are closed into one 32 mm grip; the hand squeezes them shut.",
          "Cock: pull the two halves apart (19 mm each, they click open), pull the arm through between them, push them shut."),
}


def stills(c, out):
    S = json.loads((SCN / "scene.json").read_text())
    cad, stop = S["arm"]["cad_deg"], S["arm"]["stop_deg"]
    rec = []

    def snap(path, st, gif=False):
        c.js(f"window.shot({json.dumps(st)})")
        tmp = SCN / "_shot.png"
        c.shot(tmp)
        im = Image.open(tmp).convert("RGB")
        if gif:
            return im
        im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)
        rec.append(path.name)
        print(path.name, path.stat().st_size // 1024, "kB", flush=True)

    for k in ("A", "C", "D"):
        tq = TQ_C if k == "C" else TQ
        snap(out / f"{k}_shoot_34.png", {"concept": k, "t": 0, "arm": cad, "hand": True, "cam": tq,
                                          "title": f"{NAME[k]}: shooting", "sub": HOW[k][0]})
        snap(out / f"{k}_shoot_side.png", {"concept": k, "t": 0, "arm": cad, "hand": True, "cam": SIDE,
                                            "title": f"{NAME[k]}: shooting, side view from the right", "sub": HOW[k][0]})
        snap(out / f"{k}_cock_34.png", {"concept": k, "t": 1, "arm": stop, "hand": False, "cam": tq,
                                         "title": f"{NAME[k]}: cocking (arm at its rear stop)", "sub": HOW[k][1]})
        snap(out / f"{k}_closeup.png", {"concept": k, "t": 1.0 if k == "D" else 0.13, "arm": cad, "hand": False,
                                         "cam": CLOSE[k], "title": f"{NAME[k]}: pivot and latch close-up",
                                         "sub": {"A": "Pin in two 6061 ears under the TopHandle; plunger in a lug on the left cheek (shown pulled).",
                                                 "C": "Hinge on the right (fixed knuckles + leaf on HandleRight); plunger in a lug on the left cheek (pulled).",
                                                 "D": "Fixed 6061 block behind the arm's path; each half carries two 5 mm pins that slide through it (shown open)."}[k]})
        # GIF: grip out, arm back, arm forward, grip in (no hand), 720 px
        seq = [(0, cad)] * 2 + [(i / 6, cad) for i in range(1, 7)] + \
              [(1, cad + (stop - cad) * i / 8) for i in range(1, 9)] + [(1, stop)] * 2 + \
              [(1, stop + (cad - stop) * i / 5) for i in range(1, 6)] + [(1 - i / 5, cad) for i in range(1, 6)]
        frames = []
        for t, a in seq:
            im = snap(None, {"concept": k, "t": t, "arm": a, "hand": False, "cam": tq, "legend": False,
                             "title": NAME[k], "sub": "grip out of the way, arm sweeps to its rear stop and back"}, gif=True)
            frames.append(im.resize((720, 540), Image.LANCZOS))
        pal = frames[len(frames) // 2].quantize(colors=64, method=Image.Quantize.MEDIANCUT)
        q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
        dur = [600 if i in (0, len(q) - 1) else 110 for i in range(len(q))]
        gp = out / f"{k}_motion.gif"
        q[0].save(gp, save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=True, disposal=1)
        rec.append(gp.name)
        print(gp.name, gp.stat().st_size // 1024, "kB", flush=True)
    return rec


def main():
    out = HERE
    (SCN / "index.html").write_text(PAGE, encoding="utf-8", newline="\n")
    port = free_port()
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    handler = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        url = f"http://127.0.0.1:{port}/scratch/rh3d/index.html"
        wait_http(url)
        exe = next(b for b in BROWSERS if Path(b).exists())
        gpu = ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"]
        with Headless(exe, W, H, gpu, QUIET_FLAGS, tag="px2rh3d_") as hb:
            c = hb.page()
            c.call("Page.enable")
            c.call("Runtime.enable")
            c.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=False)
            c.keep_visible()
            c.goto(url)
            c.wait("document.body && document.body.dataset.ready === '1'", 300)
            rec = stills(c, out)
        print("wrote", len(rec), "files")
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main()
