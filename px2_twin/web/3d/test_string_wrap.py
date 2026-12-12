"""TWIN-GAB4 item 1: the strings drawn round the cams and the cable knobs (animate.js wrap tubes).

Browser check, numbers only (no screenshots). At every sample of the default p2_pick answer the page draws, beside each
contract string tube:
  - the cam wrap: the served cam track (mechanism_geometry, cam frame) from this frame's tangent station to the track's
    anchor end, placed by the contract pose cam_<side>. Its drawn length must equal the string model's wrapped length
    (draw_force's s_wrap: the arc length of the FULL-resolution track from its first point to the tangent point,
    recomputed here in Python from px2_twin.twin.build.cam_polylines) within 0.5 mm, and it must join the contract
    tube's end (the tangent point);
  - the knob eye (cable only): the CAD-STR teardrop round the mesh's own CableKnob; its drawn length must equal CAD-STR's
    knob_eye_loop within 0.5 mm.
Wrap angles at brace, full draw (latched) and the rear stop and the frame time with and without the wraps go to
audit_out/string_wrap_browser.json.
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[3]
V3D = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(V3D / "checks"))

TOL_MM = 0.5  # drawn vs model length (acceptance, stated before the check)

JS_RUN = r"""
window.__sw = null;
(async () => {
  const V = window.PX2V, S = V.S, A = S.anim, out = { samples: [] };
  for (let k = 0; k < 600 && !A.wrapGeo && !S.wrapError; k++) await new Promise((r) => setTimeout(r, 100));
  out.error = S.wrapError || null;
  out.geo = !!A.wrapGeo;
  out.knob = A.wrapGeo ? A.wrapGeo.knob : null;
  out.knob_centres = A.knobs;
  const P = S.payload.samples;
  for (let i = 0; i < P.length; i++) {
    A.update({ frameIndex: i, blend: null }, null);
    const r = V.wraps();
    const cam = P[i].poses && P[i].poses.cam_left;
    const en = V.ends ? V.ends() : null;
    out.samples.push({ i, phase: P[i].phase, holder: P[i].string_holder, phi: cam ? cam.angle_deg : null, wraps: r.wraps,
                       ends: en ? en.ends : null });
  }
  V.setU(S.u);
  V.wrapsOn(false);
  out.frame_off = (await V.frameTime(20, true)).frame;
  V.wrapsOn(true);
  out.frame_on = (await V.frameTime(20, true)).frame;
  out.visible_on = Object.values(V.wraps().wraps).filter((w) => w.visible).length;
  return JSON.stringify(out);
})().then((r) => { window.__sw = r; }, (e) => { window.__sw = JSON.stringify({ error: String(e && e.stack || e) }); });
"""


def _locate(P: np.ndarray, q: np.ndarray) -> tuple[float, float]:
    d = P[1:] - P[:-1]
    L = np.hypot(d[:, 0], d[:, 1])
    s = np.concatenate([[0.0], np.cumsum(L)])
    f = np.clip(((q - P[:-1]) * d).sum(1) / np.maximum(L ** 2, 1e-12), 0, 1)
    dist = np.hypot(*(P[:-1] + f[:, None] * d - q).T)
    i = int(np.argmin(dist))
    return float(s[i] + f[i] * L[i]), float(dist[i])


def test_string_wrap_browser(twin_server):
    import urllib.request

    from browser_life import Headless
    from headless_dump import alive, kill_profile
    from render_checks import BROWSERS, QUIET_FLAGS

    from px2_twin.twin.build import build_design, cam_polylines, load_definition

    browser = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        pytest.skip("no headless browser")
    req = {"build": "p2_pick", "bolt_gr": 250, "dry_fire": False, "ea_kN": 300, "n": 241,
           "include_shapes": True, "effort": True, "ringdown": True, "smooth": True, "fe": True}
    warm = urllib.request.Request(f"{twin_server}/api/twin/timeline", data=json.dumps(req).encode(),
                                  headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(warm, timeout=180) as r:
        assert r.status == 200
        payload = json.loads(r.read())
    defn = load_definition("p2_pick")
    polys = cam_polylines(defn, build_design(defn))
    full = {k: np.asarray(p[0] if isinstance(p, tuple) else p)[:, :2] for k, p in zip(("primary", "cable"), polys[:2])}
    gpu = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    hb = Headless(browser, 1600, 1000, gpu, QUIET_FLAGS, tag="px2wrap_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0")
        c.wait("!!(window.PX2V && window.PX2V.ready === true)", 600)
        c.js(JS_RUN, await_promise=False)
        c.wait("!!window.__sw", 1200)
        res = json.loads(c.js("window.__sw"))
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
    assert alive(hb.prof) == []
    assert res.get("error") is None and res["geo"] is True, res.get("error")
    S = payload["samples"]
    assert len(res["samples"]) == len(S)
    worst = {"cam": 0.0, "knob": 0.0, "join": 0.0}
    rows = []
    ends_seen: set = set()
    for row in res["samples"]:
        for key, w in row["wraps"].items():
            if not w["visible"]:
                continue
            if w["part"] == "cam":
                sg = -1.0 if w["side"] == "right" else 1.0
                po = w["pose"]  # the cam pose the page drew with (the contract's, held like the cam mesh where absent)
                a = math.radians(po["angle_deg"])
                o = po["origin_B"]
                tp = w["shape_end"]
                x, y = tp[0] - o[0], tp[1] - o[1]
                q = np.array([x * math.cos(a) + y * math.sin(a), sg * (-x * math.sin(a) + y * math.cos(a))])
                model, _ = _locate(full[w["kind"]], q)
                worst["cam"] = max(worst["cam"], abs(w["drawn_mm"] - model))
                worst["join"] = max(worst["join"], math.dist(w["first"][:2], tp[:2]))
                w["model_full_mm"] = model
            else:
                worst["knob"] = max(worst["knob"], abs(w["drawn_mm"] - res["knob"]["loop_mm"]))
                # TWIN-FIX4 item 0 (Gabriel 12-11): loop, cable line and knob groove are one cable. The drawn cable
                # leg starts at the eye's throat, the eye is centred on the CAD-STR knob (+y; -y 0.100 further out)
                # and sits at the knob groove's mid-plane (the mesh knob's z centre).
                K, th = w["knob_centre"], w["throat"]
                cad = (-190.496, 38.499 if w["side"] == "left" else -38.599)
                worst["knob_join"] = max(worst.get("knob_join", 0.0), math.dist(w["shape_end"], th), math.dist(w["first"], th),
                                         math.dist(K[:2], cad), abs(K[2] - th[2]))
        # TWIN-FIX4 item 4 (Gabriel 12-11): each string goes on from its cam wrap's end to its eye round the cam post
        # (CAD-STR): the end starts where the wrap ends, and the eye lies on the post's groove circle.
        for key, e in (row.get("ends") or {}).items():
            if not e["visible"]:
                continue
            ends_seen.add(key)
            worst["end_join"] = max(worst.get("end_join", 0.0), math.dist(e["first"], e["wrap_last"]))
            worst["eye_on_post"] = max(worst.get("eye_on_post", 0.0),
                                       max(abs(math.dist(p[:2], e["post_B"][:2]) - e["post_r"]) for p in e["eye"]))
        rows.append(row)

    def pick(pred):
        return next(r for r in res["samples"] if pred(r))

    lat = [r for r in res["samples"] if r["holder"] == "nut" and r["phase"] == "trigger_pull"]
    named = {"brace": res["samples"][0], "full_draw_latched": lat[-1] if lat else pick(lambda r: r["holder"] == "nut"),
             "rear_stop": min((r for r in res["samples"] if r["phi"] is not None and r["phase"] in ("draw", "latch")),
                              key=lambda r: r["phi"])}
    table = {k: {"i": r["i"], "phase": r["phase"], "phi_deg": r["phi"],
                 **{wk: {f: w.get(f) for f in ("drawn_mm", "model_mm", "model_full_mm", "angle_deg", "offset_mm")}
                    for wk, w in r["wraps"].items() if w["visible"]}} for k, r in named.items()}
    out = {"tol_mm": TOL_MM, "worst": worst, "named": table, "frame_off": res["frame_off"], "frame_on": res["frame_on"],
           "visible_on": res["visible_on"], "knob": res["knob"], "knob_centres": res["knob_centres"]}
    print("string-wrap:", json.dumps(out, indent=1))
    dst = REPO / "audit_out" / "string_wrap_browser.json"
    dst.parent.mkdir(exist_ok=True)
    dst.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    assert res["visible_on"] == 6  # two cam wraps per side (string, cable) + two knob eyes
    assert worst["cam"] <= TOL_MM and worst["knob"] <= TOL_MM
    assert worst["knob_join"] <= TOL_MM, worst  # TWIN-FIX4 item 0
    assert len(ends_seen) == 4 and worst["end_join"] <= TOL_MM and worst["eye_on_post"] <= TOL_MM, worst  # item 4
    assert worst["join"] <= 1.5  # wrap starts at the tangent point (ring-down frames sit up to ~1.1 mm off the track)
    for k in ("brace", "full_draw_latched", "rear_stop"):
        assert all(v["angle_deg"] > 30 for v in table[k].values() if isinstance(v, dict)), k
