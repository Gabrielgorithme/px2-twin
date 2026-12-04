"""TENS-OPT follow-up (Gabriel chose option (b), 12-03 21:00): one knob slot that reaches both (b) and (c).

The slot is a path in the wing: a straight "dial" from (b) B(-190.5, 38.5) to (c) B(-197.0, 40.0), then a take-up leg
from (c). Along the dial every knob position is a level-A design (cam D kept, cable re-set to 0.770 % at full draw,
anchor_study.size). This script solves:

    dial   : knob at s = -0.08 (forward end F), 0, 0.25, 0.5, 0.75, 1 of the (b)->(c) segment, cable re-set, hand
             force on the hooks
    grad   : knob at (c) +-2 mm in x and y (hand-force and energy gradients there, to aim the take-up leg)
    leg    : knob on the take-up leg from (c) (direction from `grad`), cable re-set
    dry    : BAL-04's after-shot model (154 / 250 / 400 gr, dry fire EA 75 / 300 / 1200) at the dial and leg points

Frame B, mm, N, J. Forces, energies, strains simulated (draw_force with cam D, E 35 GPa assumed; E 40 = x 40/35).
Outputs in docs/tens_opt/: slot_<mode>.json.

    python docs/tens_opt/slot_study.py dial|grad|leg|dry
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

B = (-190.5, 38.5)  # option (b), Gabriel's choice (TENS-OPT section 3)
C = (-197.0, 40.0)  # option (c), 120 N
DIAL_S = (-0.08, 0.0, 0.25, 0.5, 0.75, 1.0)  # -0.08: forward end, 0.53 mm ahead of (b) (E 40 root margin, see handoff)
GRAD_STEP = 2.0


def dial_point(s):
    return (B[0] + s * (C[0] - B[0]), B[1] + s * (C[1] - B[1]))


def _size(args):
    anchor, dls0 = args
    import anchor_study as A
    t = time.time()
    r = A.size(tuple(anchor), dls0, hand=True)
    r.pop("curve", None)
    r["runtime_s"] = time.time() - t
    return r


def _guess(anchor):
    import anchor_study as A
    return A._dls_guess(anchor)


def run_sized(points, name, extra=None):
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(_size, [(p, _guess(p)) for p in points]))
    out = dict(note="Level A, cable re-set to 0.770 % at full draw at each knob position; simulated (draw_force, cam D, "
                    "E 35 assumed).", rows=rows, **(extra or {}))
    (HERE / f"slot_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        print(r["anchor"], r.get("ok"), r.get("error"), {k: (round(r[k], 3) if isinstance(r.get(k), float) else r.get(k))
                                                for k in ("dLs", "Ls", "dU_J", "hand_N", "hooks_rear_stop_N", "latched_N",
                                                          "brace_Tp", "rot", "catch_margin_mm")})
    return rows


def leg_dir():
    """Take-up leg direction at (c): along the hand-force iso-line, pointing rearward (away from the cam), from the
    gradient of the hand force (E 35) in slot_grad.json."""
    g = {tuple(round(v, 3) for v in r["anchor"]): r for r in json.loads((HERE / "slot_grad.json").read_text())["rows"]}
    def h(dx, dy):
        return g[(round(C[0] + dx, 3), round(C[1] + dy, 3))]["hand_N"]
    gx = (h(GRAD_STEP, 0) - h(-GRAD_STEP, 0)) / (2 * GRAD_STEP)
    gy = (h(0, GRAD_STEP) - h(0, -GRAD_STEP)) / (2 * GRAD_STEP)
    d = np.array([gy, -gx])  # perpendicular to the gradient
    d /= np.linalg.norm(d)
    if d[0] > 0:  # rearward
        d = -d
    return d, (gx, gy)


LEG_K = (0.0, 2.5, 5.0, 7.5)
# (c) itself gives 120.02 N at E 40 (slot_dial.json) and the leg drifts +0.013 N over 7.5 mm, so the leg
# starts 0.047 mm before (c) (s 0.993, 119.98 N)
S_END = 0.993


def leg_points():
    d, _ = leg_dir()
    c = dial_point(S_END)
    return [(c[0] + k * d[0], c[1] + k * d[1]) for k in LEG_K]


# ------------------------------------------------------------------------------------------------ after-shot model
JOBS = [dict(kind="bal03", gr=154.0), dict(kind="bal03", gr=250.0), dict(kind="bal03", gr=400.0),
        dict(kind="bal03", gr=0.0), dict(kind="bal03", gr=0.0, ea=75.0), dict(kind="bal03", gr=0.0, ea=1200.0)]


def _dry(args):
    anchor, dls = args
    import dryfire_anchor as D
    t = time.time()
    asp = D._init_case(anchor, dls)
    runs = [asp._run(j) for j in JOBS]
    return dict(anchor=list(anchor), dLs=dls, e_shot_J=asp._CTX["e"], ref=asp._CTX["ref"],
                runs=[dict(gr=r["gr"], ea=r.get("ea", 300.0), v=r["v"], peaks=r["peaks"], res=r["res"]) for r in runs],
                secs=time.time() - t)


def dry():
    pts = []
    for name in ("dial", "leg"):
        p = HERE / f"slot_{name}.json"
        if p.exists():
            pts += [(tuple(r["anchor"]), r["dLs"]) for r in json.loads(p.read_text())["rows"] if r.get("ok")]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(_dry, pts))
    out = dict(note="BAL-03 lumped after-shot model (BAL-04's after_shot_pick), knob on the slot path, cable re-set to "
                    "0.770 %; simulated on assumed inputs (masses, EA, E 35).", cases=res)
    (HERE / "slot_dry.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    for c in res:
        print(c["anchor"], {(r["gr"], r["ea"]): (round(r["v"], 2), round(r["peaks"]["Tp"]), round(r["peaks"]["Ts"])) for r in c["runs"]})


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "dial"
    t0 = time.time()
    if mode == "dial":
        run_sized([dial_point(s) for s in DIAL_S], "dial", dict(s=list(DIAL_S), B=B, C=C))
    elif mode == "grad":
        pts = [(C[0] + dx, C[1] + dy) for dx, dy in ((GRAD_STEP, 0), (-GRAD_STEP, 0), (0, GRAD_STEP), (0, -GRAD_STEP))]
        run_sized(pts, "grad", dict(step=GRAD_STEP, centre=C))
    elif mode == "leg":
        d, g = leg_dir()
        print("leg direction", d, "hand gradient E35 N/mm", g)
        run_sized(leg_points(), "leg", dict(direction=list(d), hand_grad_E35=list(g), k=list(LEG_K)))
    elif mode == "dry":
        dry()
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
