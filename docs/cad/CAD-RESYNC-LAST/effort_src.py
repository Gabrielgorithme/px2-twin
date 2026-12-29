"""CAD-RESYNC-LAST: the numbers behind the renewed Effort rows, each read from the last solve of the saved shape. No new solve.

    python -m docs.cad.CAD-RESYNC-LAST.effort_src      (or run the file from the repo root with PYTHONPATH=.)

Writes effort_src.json: "cam" (largest von Mises stress of each region of the saved cam at the shot, at the string's and at the cable's
dry-fire peak; the denser mesh where there are two, the larger of both), "sear" (stop case, rounded sear), "clamp" (elastic stress that
leaves the solved permanent strain, Neuber by hand), "axle" (SHOT-CORD's bending of the cam axle at the shot it was solved at;
EFFORT-EYE-AXLE), and "table": the design table (u per part at the new shot and dry-fire loads) that
test_effort.py holds the page's rows against. All simulated on assumed inputs unless a row says hand."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.ballistics.cord import parts as cord  # noqa: E402
from docs.cam_stronger import run_fe as R  # noqa: E402
from docs.dryfire.rejudge.rejudge import screw  # noqa: E402
from docs.dryfire.sign.parts import OLD, ROWS, knob  # noqa: E402
from tools import fe  # noqa: E402

J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
LOADS = {"shot": (645.85, 1415.75), "neck": (2630.0, 2170.0), "cable": (150.0, 5050.0)}


def regions(X):
    x, y, z = X.T
    dp, dh, da = np.hypot(x - R.POST[0], y - R.POST[1]), np.hypot(x - R.H1[0], y - R.H1[1]), np.hypot(x, y)
    return {"post_neck": (dp < 6) & (z >= 0.6) & (z <= 3.6), "post_foot": (dp < 6.5) & (z < 0.6) & (z >= 0), "post_lug": (dp < 6) & (z < 0.28),
            "cable_foot": (dp > 6.5) & (z < 0.3) & (da > 6.5), "h1_groove": (dh < 9) & (z < -0.6) & (z > -3.6),
            "h1_hole_wall": dh < 3.6, "h1_lobe": (dh < 9) & (z > 0)}


def cam():
    """BOW-FIELDS 12-29: the solves of the cam with Gabriel's dot stand beside those of the cam before it; the largest of all counts."""
    d, dot, out = J("docs/cad/CAM-FLOW-CAD/fe.json"), J("docs/fe/bow_fields/fe.json"), {}
    for case, (tp, ts) in LOADS.items():
        keys = [d[f"cf1_{case}_{m}"]["key"] for m in ("mid", "fine")] + [dot[f"dot_{case}_{m}"]["key"] for m in ("mid", "fine") if f"dot_{case}_{m}" in dot]
        out[case] = {"Tp_N": tp, "Ts_N": ts, "fe_keys": keys, "MPa": {}, "both_meshes": {}}
        for key in keys:
            f = fe.load(key).fields()
            v, X = f["vm"] if "vm" in f else f["vm_MPa"], R.B_to_part(f["nodes"])
            ok = ~R.strip(X) if hasattr(R, "strip") else np.ones(len(X), bool)
            for n, g in regions(X).items():
                out[case]["both_meshes"].setdefault(n, []).append(round(float(v[g & ok].max()), 1))
        out[case]["MPa"] = {n: max(v) for n, v in out[case]["both_meshes"].items()}
    return out


def main():
    c = cam()
    r, s = J("docs/fe/sear_stop/rounds.json")["spots"], J("docs/fe/sear_stop/stop.json")["governing_vm_MPa_scaled_by_block_force"]
    w408 = max(v["new"]["408_C"] for v in r.values())
    w600 = max(v["new"]["600_B"] for v in r.values())
    sear = {"stiff_secant_408": w408, "stiff_secant_600": w600, "stiff_gent_408": round(w408 * s["stiff_gent_408"] / s["stiff_secant_408"], 1),
            "stiff_gent_600": round(w600 * s["stiff_gent_600"] / s["stiff_secant_600"], 1), "spot": max(r, key=lambda k: r[k]["new"]["408_C"])}
    clamp = {"axle_N": 4750.0, "slot_face_MPa": round(cord.yielded(0.0022, 4750.0) * 4750.0, 1), "cap_mouth_MPa": round(cord.yielded(0.00289, 4750.0) * 4750.0, 1),
             "strain_pct": {"slot_face": 0.22, "cap_mouth": 0.289}, "from": "docs/dryfire/settle/parts_fe.json clamp_t, clamp_s; Neuber as docs/ballistics/cord/parts.py"}
    crowd = J("docs/dryfire/swing/shot/load.json")["design"]  # SHOT-SWING: nine shots in ten stay under it, every swing counted (string 880 before, limb end in a dry fire 3920)
    was = J("docs/ballistics/cord/loads.json")["set"]
    S, D = was | dict(Tp=crowd["shot_string_N"]), dict(Ts=5050.0, Tp=J("docs/dryfire/swing/load.json")["design_N"], pin=4750.0, clamp=crowd["dry_limb_end_N"])  # string: its later swings pull harder than the first (STRING-SWING; 2630 before)
    first = D | dict(Tp=2630.0, clamp=3920.0)  # settle's tables stop after the first swing
    # the two studies' own formulas, unrounded, at the design loads; checked against their written tables
    shot, shot_was = ({(p, s): f(q) / lim for p, s, f, lim, *_ in cord.rows()} for q in (S, was))
    settle, at_first = ({(p, s): (f(d) if callable(f) else f * d[k] / OLD[k]) / lim for p, s, f, k, lim, _ in ROWS if not p.startswith(("Cam, ", "Knob screw"))} for d in (D, first))
    for q, want in ((shot_was, {(x["part"], x["spot"]): x["u_set"] for x in J("docs/ballistics/cord/parts.json")["rows"]}),
                    (at_first, {(x["part"], x["spot"]): x["u"]["**settled 5050**"] for x in J("docs/dryfire/settle/parts.json")["rows"]})):
        assert all(abs(v - want[k]) < 0.011 for k, v in q.items())
    big = lambda d, p: max(v for (a, _), v in d.items() if a.startswith(p))  # noqa: E731
    table = {
        "cams": {"shot": round(max(c["neck"]["MPa"]["post_neck"] / 2630 * S["Tp"], c["shot"]["MPa"]["cable_foot"] / 1415.75 * S["Ts"]) / 338, 3),
                 "dry_fire": round(max(c["neck"]["MPa"]["post_neck"] / 2630 * D["Tp"], c["cable"]["MPa"]["cable_foot"]) / 460, 3), "from": "this file, cam (the saved cam's own solves, linear in the load)"},
        "tensioner": {"shot": big(shot, "Tensioner"), "dry_fire": max(settle["Tensioner", "knob slot edge"], settle["Tensioner", "rear corner"]), "from": "cord/parts.json, settle/parts.json"},
        "cable_anchor": {"shot": shot["Cable knob", "lip, highest clamp"], "dry_fire": big(settle, "Cable knob"), "from": "cord/parts.json, settle/parts.json (cos law, upper band)"},
        "knob_screw": {"shot": max(shot["Knob screw M6x20 12.9", "same, screw finger loose, no friction"], shot["Knob screw M6x20 12.9", "one shot, on yield"]), "dry_fire": round(screw(D["Ts"], 6250.0) / 1100, 3),
                       "from": "cord/parts.json; rejudge.py screw() at 5050 N and the new torque's 6250 N clamp"},
        "limb_tips": {"shot": big(shot, "Limb clamp"), "dry_fire": round(clamp["cap_mouth_MPa"] / 460, 3), "from": "cord/parts.json; this file, clamp"},
        "riser": {"shot": shot["Riser", "window end"], "dry_fire": settle["Riser", "window end"], "from": "cord/parts.json, settle/parts.json"},
        "axle_pin": {"shot": shot["Cam axle, ASP23", "bending"], "dry_fire": settle["Cam axle", "bending, ASP23"], "from": "cord/parts.json (fatigue, 951.6 MPa), settle/parts.json (yield)"},
        "string": {"shot": max(shot["Cable", "at the knob eye, one pull"], shot["String", "at the cam post, one pull"]),
                   "dry_fire": max(settle["Cable", "at the knob eye, on 4777 N"], settle["String", "at the cam post, on 3091 N"]), "from": "cord/parts.json, settle/parts.json (STR-SIZE's strengths, assumed)"}}
    axle = {"axle_N": 1814.5, "bending_MPa": round(shot["Cam axle, ASP23", "bending"] * 951.6 / S["pin"] * 1814.5, 1), "from": "docs/ballistics/cord/parts.py; docs/axle_bend/results.json chosen, 190 gr shot"}
    assert abs(axle["bending_MPa"] - J("docs/axle_bend/results.json")["chosen"]["190 gr shot"]["sigma_peak_MPa"]) < 0.51
    assert abs(c["neck"]["MPa"]["post_neck"] / 460 - J("docs/dryfire/settle/parts.json")["rows"][0]["u"]["**settled 5050**"]) < 0.03      # t5 -> the saved cf1: CAM-FLOW-CAD
    table = {p: {k: v if isinstance(v, str) else round(v, 4) for k, v in t.items()} for p, t in table.items()}
    out = {"note": __doc__, "cam": c, "sear": sear, "clamp": clamp, "axle": axle, "loads_N": {"shot": S, "dry_fire": D}, "table": table,
           "lip_rope_wrap_u": round(knob("eye", 5050.0) / 460, 3)}
    (HERE / "effort_src.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "note"}, indent=0))


if __name__ == "__main__":
    main()
