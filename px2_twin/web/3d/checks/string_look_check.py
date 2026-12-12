"""TWIN-STRINGS: the cords as drawn, by numbers (and the acceptance screenshots).

Starts the app server and one headless browser on the default page (p2_sized), steps every sample of the timeline and
reads `Animator.cordReport()` plus the drawn ring radii straight from the tube buffers:
  - drawn diameter per zone (median over the rings of that zone, ring radius = vertex distance to the centreline point,
    mitred corner rings excluded) against data/string_spec.json, stated tolerance 2 %;
  - zone edges (serving start / end) on each drawn piece and how far they move against the cord: the span scale k
    (1 = the cord is drawn at its twin pitch length) and, for edges on the cam (wrap / end pieces), their spread in the
    cam frame over the samples where they sit there;
  - the material each piece is drawn with (cord shader, or plain under effort / FE).
Writes audit_out/string_look_check.json and, with --shots DIR, six PNGs (whole bow at brace and full draw, close-ups).

    python -m px2_twin.web.3d.checks.string_look_check   (or run the file) [--shots DIR]
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import socket
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

from browser_life import Headless  # noqa: E402
from headless_dump import WARM_TIMEOUT_S, alive, kill_profile, kill_tree, wait_build  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

TOL = 0.02  # drawn vs spec diameter (acceptance, stated before the check)

JS_RUN = r"""
window.__sl = null;
(async () => {
  const V = window.PX2V, S = V.S, A = S.anim, out = { samples: [] };
  for (let k = 0; k < 600 && !A.wrapGeo && !S.wrapError; k++) await new Promise((r) => setTimeout(r, 100));
  out.error = S.wrapError || null;
  out.look = A.cordLook;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const mats = () => Object.values(A.tubes).map((t) => (t.mesh.material.userData.cord ? "cord" : "plain"));
  const colour = async (on) => { V.overlays.setEnabled("stress", on); if (V.overlays.state.fe_stress) V.overlays.setEnabled("fe_stress", false); V.requestDraw(); await wait(400); V.draw(); };
  out.materials_effort_view = mats(); // the workstation opens in its effort colour mode
  await colour(false); // the materials colour mode (real materials)
  out.named = V.namedSamples();
  const P = S.payload.samples, R = A.tubeRadial;
  const pieces = () => [...Object.values(A.tubes).map((t) => [`tube:${t.sid}`, t, t.points]), ...Object.values(A.wraps).map((w) => [w.key, w, w.points]),
    ...Object.values(A.ends).map((e) => [e.key, e, e.points])];
  for (let i = 0; i < P.length; i++) {
    A.update({ frameIndex: i, blend: null }, null);
    const rep = A.cordReport();
    const row = { i, phase: P[i].phase, cords: {} };
    for (const [key, o, pts0] of pieces()) {
      const c = rep.cords[key];
      if (!c) continue;
      const pts = o.cordP || pts0;
      const arr = o.mesh.geometry.attributes.position.data.array, st = 4;
      const ring = [];
      for (let j = 0; j < pts.length; j++) {
        let m = 0;
        for (let q = 0; q < R; q++) { const b = (j * R + q) * st; m += Math.hypot(arr[b] - pts[j][0], arr[b + 1] - pts[j][1], arr[b + 2] - pts[j][2]); }
        // straightness: angle between the two adjacent segments (mitred rings are scaled, skip them)
        let bend = 0;
        if (j > 0 && j < pts.length - 1) {
          const a = [0, 1, 2].map((k) => pts[j][k] - pts[j - 1][k]), b2 = [0, 1, 2].map((k) => pts[j + 1][k] - pts[j][k]);
          const la = Math.hypot(...a), lb = Math.hypot(...b2);
          if (la > 1e-9 && lb > 1e-9) bend = Math.acos(Math.min(1, (a[0] * b2[0] + a[1] * b2[1] + a[2] * b2[2]) / la / lb));
        }
        ring.push([+(2 * m / R).toFixed(4), +bend.toFixed(4), +c.u[j].toFixed(3)]);
      }
      const camM = o.M ? o.M.clone().invert() : (o.wrap && A.wraps[o.wrap]?.M ? A.wraps[o.wrap].M.clone().invert() : null);
      const edges = c.edges.map((e) => {
        let cam = null;
        if (camM) { const v = A.group.position.clone().set(e.at_B[0], e.at_B[1], 0).applyMatrix4(camM); cam = [v.x, v.y]; }
        return { zone: e.zone, u: e.u, at_B: e.at_B, seg_mm: e.seg_mm, cam };
      });
      row.cords[key] = { role: c.role, side: c.side, u0: c.u0, u1: c.u1, ring, edges, cord: c.cord, material: c.material, centre: key.startsWith("tube:") ? pts[0] : null };
    }
    out.samples.push(row);
  }
  out.materials_default = mats(); // materials colour mode
  out.tube_basis = Object.values(A.tubes).map((t) => [t.sid, t.basis, t.mesh.material.userData.cord ? "cord" : "plain"]);
  await colour(true);
  out.materials_effort = mats(); // back in the effort mode: plain, as today
  await colour(false);
  out.effort_on_after = S.effortOn;
  return JSON.stringify(out);
})().then((r) => { window.__sl = r; }, (e) => { window.__sl = JSON.stringify({ error: String(e && e.stack || e) }); });
"""

# Camera on a point, looking down -Z (top), parts above the string plane over the window hidden; restored after.
JS_CAM = r"""
((cx, cy, cz, half, dirx, diry, dirz, keep) => {
  const V = window.PX2V, S = V.S, A = S.anim, cam = V.camera;
  for (const p of S.parts) if (p._slHidden) { p.mesh.visible = true; p._slHidden = false; }
  const scene = A.group.parent;
  for (const ch of scene.children) if (ch._slH) { ch.visible = true; ch._slH = false; }
  const roots = new Set([A.group]);
  for (const p of S.parts) { let r = p.mesh; while (r.parent && r.parent !== scene) r = r.parent; roots.add(r); }
  for (const ch of scene.children) if (!roots.has(ch) && ch.visible && !ch.isLight) { ch.visible = false; ch._slH = true; }
  const re = new RegExp(keep);
  for (const p of S.parts) {
    if (!p.mesh.visible || p.hiddenFor || re.test(p.node)) continue;
    p.mesh.geometry.computeBoundingBox();
    const b = p.mesh.geometry.boundingBox.clone().applyMatrix4(p.mesh.matrixWorld);
    if (b.max.x > cx - 3 * half && b.min.x < cx + 3 * half && b.max.y > cy - 3 * half && b.min.y < cy + 3 * half) { p.mesh.visible = false; p._slHidden = true; }
  }
  const d = half / Math.tan((cam.fov * Math.PI) / 360);
  const n = Math.hypot(dirx, diry, dirz);
  cam.position.set(cx + (dirx / n) * d, cy + (diry / n) * d, cz + (dirz / n) * d);
  V.controls.target.set(cx, cy, cz);
  cam.near = Math.max(0.05, d / 50); cam.far = d * 50; cam.updateProjectionMatrix(); V.controls.update(); cam.updateMatrixWorld();
  V.draw();
  return true;
})
"""


def _median(v):
    v = sorted(v)
    return v[len(v) // 2] if v else None


def analyse(res: dict) -> dict:
    look = res["look"]
    zones = {role: run["zones"] for role, run in look.items()}
    drawn: dict = {}
    edge_cam: dict = {}
    ks = []
    for row in res["samples"]:
        for key, c in row["cords"].items():
            if c.get("cord"):
                ks.append(c["cord"]["k"])
            for d, bend, u in c["ring"]:
                if bend > 0.05 or any(abs(u - z["uEnd"]) < 0.06 for z in zones[c["role"]]):
                    continue  # mitred corner ring, or a ring on a zone edge (the 0.1 mm step itself)
                z = next((z for z in zones[c["role"]] if u < z["uEnd"]), zones[c["role"]][-1])
                drawn.setdefault((c["role"], z["name"]), []).append(d / z["d"])
            if not key.startswith("tube:"):
                for e in c["edges"]:
                    if e["cam"]:
                        edge_cam.setdefault((key, e["zone"]), []).append(e["cam"])
    table = []
    for (role, name), r in sorted(drawn.items()):
        z = next(z for z in zones[role] if z["name"] == name)
        med = _median(r)
        table.append({"role": role, "zone": name, "spec_d_mm": z["d"], "drawn_d_mm_median": round(med * z["d"], 4),
                      "err_pct_median": round(100 * (med - 1), 3), "err_pct_worst_straight": round(100 * max(abs(x - 1) for x in r), 3),
                      "rings": len(r), "pass_2pct": abs(med - 1) <= TOL})
    spread = []
    for (key, zone), pts in sorted(edge_cam.items()):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        spread.append({"piece": key, "edge": zone, "samples": len(pts), "cam_frame_spread_mm": round(math.hypot(max(xs) - min(xs), max(ys) - min(ys)), 4)})
    return {"diameters": table, "k_min": min(ks) if ks else None, "k_max": max(ks) if ks else None, "edges_on_cam": spread}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", type=Path, default=None)
    a = ap.parse_args()
    browser = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        print("no headless browser")
        return 2
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1", "--port", str(port)],
                           cwd=str(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    hb = None
    try:
        from px2_twin.twin.defaults import DEFAULT_BUILD

        wait_build(base, DEFAULT_BUILD, WARM_TIMEOUT_S, srv)
        print("server warm", flush=True)
        hb = Headless(browser, 1600, 1000, ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"], QUIET_FLAGS, tag="px2strl_")
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{base}/web/3d/ws_v/a/index.html?nodense=1&shadows=0")
        c.wait("!!(window.PX2V && window.PX2V.ready === true)", 600)
        print("page ready", flush=True)
        c.js(JS_RUN, await_promise=False)
        c.wait("!!window.__sl", 1200)
        raw = c.js("window.__sl")
        (REPO / "audit_out").mkdir(exist_ok=True)
        (REPO / "audit_out" / "string_look_raw.json").write_text(raw, encoding="utf-8", newline=chr(10))
        res = json.loads(raw)
        if res.get("error"):
            print("ERROR", res["error"])
        out = {"analysis": analyse(res), "named": res.get("named"), "materials_default": res.get("materials_default"),
               "materials_effort": res.get("materials_effort"), "tube_basis": res.get("tube_basis"), "look": res.get("look")}
        # per-sample edges, compact
        nm = res.get("named") or {}
        out["edges_at"] = {}
        for label in ("brace", "full_draw", "latched"):
            i = nm.get(label)
            if i is None:
                continue
            row = res["samples"][i]
            out["edges_at"][label] = {k: {"u0": v["u0"], "u1": v["u1"], "cord": v.get("cord"), "edges": v["edges"], "centre": v.get("centre")} for k, v in row["cords"].items()}
        dst = REPO / "audit_out" / "string_look_check.json"
        dst.parent.mkdir(exist_ok=True)
        dst.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
        print(json.dumps(out["analysis"], indent=1))
        print("materials (effort view at open / materials mode / effort again)", res.get("materials_effort_view"), out["materials_default"], out["materials_effort"])
        if a.shots:
            a.shots.mkdir(parents=True, exist_ok=True)
            shots(c, res, a.shots)
    finally:
        if hb is not None:
            try:
                hb.close()
            finally:
                kill_profile(hb.prof)
        kill_tree(srv)
    if hb is not None and alive(hb.prof):
        print("browser left alive", alive(hb.prof))
    return 0


def shots(c, res, folder: Path) -> None:
    nm = res["named"]

    def snap(name):
        c.js("window.PX2V.draw(); true")
        data = c.call("Page.captureScreenshot", format="png")["data"]
        (folder / f"{name}.png").write_bytes(base64.b64decode(data))
        print("shot", name, flush=True)

    def at(i):
        c.js(f"window.PX2V.setSample({i}); true")

    for label in ("brace", "full_draw"):
        at(nm[label])
        c.js("window.PX2V.setView('iso'); true")
        snap(f"bow_{label}")
    eb = res["samples"][nm["brace"]]["cords"]
    el = res["samples"][nm["latched"]]["cords"]
    tl = next(v for k, v in el.items() if k.startswith("tube:") and v["role"] == "string_primary")
    x, y, z = tl["centre"]
    at(nm["latched"])
    c.js(f"{JS_CAM}({x}, {y}, {z}, 7, 0.35, -0.5, 1, 'NutV2')")
    snap("closeup_centre_serving_nut")
    at(nm["brace"])
    w = next(v for k, v in eb.items() if k.startswith("wrap:") and v["role"] == "string_primary" and v["side"] == "left")
    e0 = w["edges"][0]["at_B"] if w["edges"] else None
    c.js("true")
    p = res["samples"][nm["brace"]]
    # cam groove: the brace wrap's middle; cam post eye and knob eye from the report pieces
    wr = c.js(f"(() => {{ window.PX2V.setSample({nm['brace']}); const A = window.PX2V.S.anim; const r = {{}}; for (const w of Object.values(A.wraps)) if (w.side === 'left' && w.points) r[w.key] = w.points[Math.floor(w.points.length / 2)]; for (const e of Object.values(A.ends)) if (e.side === 'left' && e.post_B) r[e.key] = e.post_B; return JSON.stringify(r); }})()")
    wr = json.loads(wr)
    for key, pt in wr.items():
        name = ("closeup_cam_groove_" if key.startswith("wrap:string") else "closeup_cable_on_cam_" if key.startswith("wrap:") else
                "closeup_knob_eye_" if key.startswith("knob:") else "closeup_cam_post_eye_") + key.split(":")[-1]
        if key.startswith("wrap:cable"):
            continue
        keep = "CableKnob" if key.startswith("knob:") else "LeftCam"
        c.js(f"{JS_CAM}({pt[0]}, {pt[1]}, {pt[2]}, {8 if key.startswith('wrap:') else 7}, 0.3, -0.45, 1, '{keep}')")
        snap(name)
    del p, e0


if __name__ == "__main__":
    raise SystemExit(main())
