"""TRIG-03 rework 2 (audit TRIG-03.2 F1): the nose dowel's path over the whole latch cycle (approach and capture,
rear stop, pull-away, trigger pull, fire) on the released candidate and on a TRIG-03 variant, frame by frame.

F1 was a 7075 tab of the step standing beyond the R_p periphery, in the dowel's path during cocking and after
release; the sear was pushed 1.43-1.54 deg further out. With the step clipped to the body the nut outline outside the
insert is the released one, so every frame must match: nut and sear angles, contact point and force, capture,
release, minimum push angle, interference.

    python docs/trigger_v3/trig03_dowel_path.py [params.json]      (default trig03_optA4_params.json; 6 runs, ~2 min)
Writes docs/trigger_v3/trig03_dowel_path_tables.json. Loads and angles `simulated` (2D latch twin, TRIG-01 solver).
"""
import json
import math
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
HERE = Path(__file__).resolve().parent


def run(G3, params, mu, tag):
    cap = {}
    eng_run = G3.ENG.run

    def _run(*a, **k):
        res = eng_run(*a, **k)
        cap["lc"] = res.sims["latch_contact"]
        return res
    G3.ENG.run = _run
    base = dict(G3.SPEC["parameters"])
    try:
        G3.SPEC["parameters"] = {**base, **params}
        G3.run_case({}, mu, tag)
    finally:
        G3.SPEC["parameters"] = base
        G3.ENG.run = eng_run
    lc = cap["lc"]
    lc = lc if isinstance(lc, dict) else lc.model_dump()
    import numpy as np
    from px2_twin.sims.latch_contact import trigger_v3 as G
    from shapely.geometry import Point, Polygon
    allp = {**G.DEFAULTS, **G3.SPEC["parameters"], **params}
    L = G.derive(allp)
    lc["_L"] = L
    nut_rel = Polygon(G.generate(allp)["profiles_rel_B"]["nut"]).buffer(0)
    # sign convention of the sim angles (audit F1's method): every frame with a nut-sear contact, the turned nut
    # (contact point taken back to the nut rest frame) must have the contact on its outline, and the dowel centre
    # must be 1.5 from the contact
    fit = [f for f in lc["frames"] if f.get("contact_ns_B") and f.get("sear_deg") is not None]
    N = np.asarray(L["N"], float)
    best = None
    for sn in (1, -1):
        for ss in (1, -1):
            lc["_conv"] = (sn, ss)
            err = 0.0
            for f in fit:
                c = np.asarray(f["contact_ns_B"], float)
                a = math.radians(-sn * f["nut_deg"])
                cr = np.array([(c - N)[0] * math.cos(a) - (c - N)[1] * math.sin(a),
                               (c - N)[0] * math.sin(a) + (c - N)[1] * math.cos(a)])
                err = max(err, nut_rel.exterior.distance(Point(*cr)))
            if best is None or err < best[0]:
                best = (err, sn, ss)
    lc["_conv"] = best[1:]
    lc["_conv_fit_err_mm"] = best[0]
    return lc


def dowel_rel(lc, f):
    """Nose dowel centre in the nut's rest frame, as (s along the catch face from the latched contact, + outboard;
    distance from the face plane, + toward the dowel side) and its radius about the nut pivot. Uses the sim's own
    geometry: sear pivot, dowel at rest, both angles (sign convention fitted on the latched frames, as audit F1)."""
    import math
    import numpy as np
    from px2_twin.sims.latch_contact import trigger_v3 as G
    L = lc.get("_L")
    if L is None:
        return None
    S, Pn, N, C, d = L["S"], L["P_n"], L["N"], L["C_ns"], L["d_ns"]
    t = np.array([-d[1], d[0]])
    t = t if np.dot(t, C - N) > 0 else -t

    def rot(v, deg):
        c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c])
    sn, ss = lc["_conv"]
    if ss is None:
        return None
    P = S + rot(Pn - S, ss * f["sear_deg"])
    Pr = N + rot(P - N, -sn * f["nut_deg"])
    return {"s": round(float(np.dot(Pr - C, t)), 4), "n": round(float(np.dot(Pr - C, d)), 4),
            "r_about_nut_pivot": round(float(np.linalg.norm(Pr - N)), 4)}


def compare(a, b):
    fa, fb = a["frames"], b["frames"]
    out = {"n_frames": [len(fa), len(fb)]}
    for k in ("captured", "released", "sear_break_deg", "min_push_deg", "max_interf_mm", "peak_trigger_pull_N"):
        out[k] = [a.get(k), b.get(k)]
    per = {}
    for x, y in zip(fa, fb):
        ph = x["phase"]
        r = per.setdefault(ph, {"n": 0, "nut_deg": 0.0, "sear_deg": 0.0, "contact_ns_mm": 0.0, "N_ns": 0.0,
                                "phase_mismatch": 0})
        r["n"] += 1
        if y["phase"] != ph:
            r["phase_mismatch"] += 1
            continue
        for k in ("nut_deg", "sear_deg"):
            if x.get(k) is not None and y.get(k) is not None and abs(x[k] - y[k]) > r[k]:
                r[k] = abs(x[k] - y[k])
                r[f"at_{k}"] = {"t_mm": x.get("t_mm"), "nut_deg": x.get("nut_deg"), "sear_deg": x.get("sear_deg"),
                                "dowel_rel_nut": dowel_rel(a, x)}
        ca, cb = x.get("contact_ns_B"), y.get("contact_ns_B")
        if ca and cb:
            r["contact_ns_mm"] = max(r["contact_ns_mm"], max(abs(ca[0] - cb[0]), abs(ca[1] - cb[1])))
        na, nb = x.get("N_ns"), y.get("N_ns")
        if na is not None and nb is not None:
            r["N_ns"] = max(r["N_ns"], abs(na - nb))
    out["max_abs_diff_by_phase"] = per
    return out


def main(f="docs/trigger_v3/trig03_optA4_params.json"):
    import gate3_tolerance as G3
    params = json.loads((ROOT / f).read_text(encoding="utf-8"))
    res = {"variant": f, "params": params, "provenance": "simulated (2D latch twin, TRIG-01 solver)", "mu": {}}
    for mu in (0.05, 0.15, 0.30):
        a = run(G3, {}, mu, f"trig03_dp_rel_{mu}")
        b = run(G3, params, mu, f"trig03_dp_var_{mu}")
        c = compare(a, b)
        c["sign_fit_err_mm"] = [a["_conv_fit_err_mm"], b["_conv_fit_err_mm"]]
        res["mu"][f"{mu:.2f}"] = c
        print(mu, {k: v for k, v in c.items() if k != "max_abs_diff_by_phase"})
        for ph, r in c["max_abs_diff_by_phase"].items():
            print("   ", ph, r)
    (HERE / "trig03_dowel_path_tables.json").write_text(json.dumps(res, indent=1, default=str) + "\n",
                                                        encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
