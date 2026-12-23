"""TRIGGER-FIELD: the trigger halves and the release block as saved in the CAD on 12-21/12-22, latched at 600 N, mu 0.30.

FE-TRIG's service model (docs/fe/trig/sub_trigger.py: same pin support, finger pull, screw and seat ties) with today's
three bodies from their SolidWorks STEPs, today's roller contact point and today's N_st 420.4 N. Solve frame: FE-TRIG's, so
its selectors hold; the twin's trigger is the same body turned 0.80 deg (register.py puts it there). Linear: 331 N is a scale.
    python docs/fe/trig_field/solve.py            two densities -> results.json (key, peaks per part, reactions)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from docs.fe.trig import geom, sub_trigger as S  # noqa: E402
from docs.fe.trig import loads as L  # noqa: E402
from docs.fe.trig_cheek import cheek_fe as C  # noqa: E402
from px2_twin.core.allowables import SY_7075_MPA as SY  # noqa: E402
from tools import fe  # noqa: E402

OUT = Path(__file__).with_name("results.json")
STEPS = {"TriggerLeft": "docs/cad/TRIG-STOP-TRIM/TriggerLeft_saved.step",
         "TriggerRight": "docs/cad/TRIG-STOP-TRIM/TriggerRight_saved.step",
         "TriggerReleaseBlock": "docs/cad/TRIG-SELFHOLD/TriggerReleaseBlock_saved.step"}
N600, N331 = 420.4, 235.5                               # N_st (TRIG-SELFHOLD; TRIG-CHEEK-REJUDGE's table)
R_HOLE = 0.55                                           # block's dowel hole, mm
ROLLER_FLAT = 5.4                                       # roller length on the block, mm
D_BC = 0.6                                              # mm from the bonded seats and the load patch (FE-TRIG's distance)


def geo(gmsh):
    for part, y0 in (("TriggerLeft", 5.25), ("TriggerRight", 5.25), ("TriggerReleaseBlock", 0.0)):  # bodies 0, 1, 2
        T = geom._trig_transform()
        T[7] = y0
        gmsh.model.occ.affineTransform(gmsh.model.occ.importShapes(str(ROOT / STEPS[part])), T)
    geom.add_pivot_pin(gmsh, *geom.TRIG_PIVOT_B)        # body 3
    gmsh.model.occ.synchronize()


def contact():
    """Roller contact point and unit push into the block, x-z of the solve frame, from the audited latch pose (cheek_fe)."""
    c, s = math.cos(-C.A), math.sin(-C.A)
    R = np.array([[c, -s], [s, c]])
    T = np.array(geom._trig_transform()).reshape(4, 4)
    M, o = T[np.ix_([0, 2], [0, 1])], T[[0, 2], 3]
    n = M @ R @ np.array(C.LATCH_N)
    return M @ R @ np.array(C.LATCH_P) + o, n / np.hypot(*n)


def hole():
    T = np.array(geom._trig_transform()).reshape(4, 4)
    return T[np.ix_([0, 2], [0, 1])] @ np.array(C.HOLE) + T[[0, 2], 3]


def peak_boxes(patch):
    """The block's box less its bonded seats and the load patch, each widened by D_BC in x and z."""
    lo, hi = [-199.25, -3.55, -2.12], [-196.35, 3.55, 1.90]
    rects = [(a[0] - D_BC, b[0] + D_BC, a[2] - D_BC, b[2] + D_BC) for a, b in list(S.BLOCK_BC_BOXES[:3]) + [patch]]
    xs = sorted({lo[0], hi[0], *[v for r in rects for v in r[:2] if lo[0] < v < hi[0]]})
    zs = sorted({lo[2], hi[2], *[v for r in rects for v in r[2:] if lo[2] < v < hi[2]]})
    out = []
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            x, z = (x0 + x1) / 2, (z0 + z1) / 2
            if not any(a < x < b and c < z < d for a, b, c, d in rects):
                out.append({"box": [[x0, lo[1], z0], [x1, hi[1], z1]], "tol": 0.0, "body": 2})
    return out


def case(h_hole, h_neck, N=N600):
    p, n = contact()
    c = S.build_service_case(f"trigfield_600_h{round(1000 * h_hole)}", N, h_pocket=h_neck, h_bore=0.6, g_pocket=0.8)
    p = [float(v) for v in p]
    patch = ([p[0] - 0.35, -ROLLER_FLAT / 2, p[1] - 0.35], [p[0] + 0.35, ROLLER_FLAT / 2, p[1] + 0.35])
    F = N * n
    r = np.array(p) - np.array(geom.TRIG_PIVOT_B)
    pull = (r[0] * F[1] - r[1] * F[0] - S.FIX1_RX_REF_N * N / 380.3 * S.FIX1_ARM_MM) / S.FG_ARM_MM
    c["loads"][0] = fe.force({"box": [list(patch[0]), list(patch[1])], "normal": [-1.0, 0.0, 0.0], "body": 2, "centroid": True},
                             [float(F[0]), 0.0, float(F[1])])
    for q in c["loads"][1:]:
        q["force"] = [-float(pull) / 2, 0.0, 0.0]
    hx, hz = hole()
    al = {"name": "7075-T6", "E": L.AL_E, "nu": L.AL_NU, "Sy": SY}
    c.update(geometry={"py": "docs.fe.trig_field.solve:geo", "cache_tag": "saved_1222"},
             material=[al, dict(al), dict(al), {"name": "pin", "E": L.STEEL_E, "nu": L.STEEL_NU, "Sy": 1200.0}],
             allowable=[SY, SY, SY, 1200.0], curvature=0, second_order_linear=1, high_order_optimize=0,
             refine=[{"at": [float(hx + R_HOLE), 0.0, float(hz)], "r": 0.1, "h": h_hole}],  # lowers gmsh's smallest size too
             peak_in=[{"box": [[-201.5, -5.3, -4.0], [-198.5, 5.3, -1.5]], "body": b} for b in (0, 1)] + peak_boxes(patch))
    c["fields"] = list(c["fields"]) + [
        f"Min(2.2, {h_hole}+0.5*Sqrt(Max(0, Sqrt((x-({hx:.4f}))^2+(z-({hz:.4f}))^2)-{R_HOLE + 0.15})^2+Max(0,Abs(y)-3.5)^2))"]
    return c


def read(r, c):
    from tools.fe.mesh import node_mask
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    m, out = node_mask(X, c["peak_in"]), {}
    for b, part in enumerate(STEPS):
        ids = np.unique(f["tets"][f["body"] == b])
        for tag, q in (("peak", ids[m[ids]]), ("anywhere", ids)):
            i = q[int(np.argmax(vm[q]))]
            out.setdefault(part, {})[tag] = {"vm_MPa": round(float(vm[i]), 1), "at": np.round(X[i], 3).tolist()}
        out[part]["u_600N"] = round(out[part]["peak"]["vm_MPa"] / SY, 3)
        out[part]["u_331N_fatigue_338"] = round(out[part]["peak"]["vm_MPa"] * N331 / N600 / 338.0, 3)
    return {"key": r["key"], "nodes": int(r["n_nodes"]), "mem_GB": round(r["mem_GB"], 2), "parts": out,
            "equilibrium": L.equilibrium_summary(r), "rear_hold_x_N": round(float(r["reactions"]["FIX1"][0]), 2),
            "applied_N": [[round(v, 2) for v in q["force"]] for q in c["loads"]]}


def main():
    got = {}
    for h_hole, h_neck in ((0.14, 0.28), (0.07, 0.20)):
        c = case(h_hole, h_neck)
        r = fe.solve(c, timeout_s=3000)
        got[c["name"]] = {"h_hole_mm": h_hole, "h_neck_mm": h_neck, **read(r, c)}
        print(json.dumps(got[c["name"]]), flush=True)
    a, b = got.values()
    change = {p: round(100 * (b["parts"][p]["peak"]["vm_MPa"] / a["parts"][p]["peak"]["vm_MPa"] - 1), 2) for p in STEPS}
    p, n = contact()
    out = {"labels": "simulated, linear; N_st 420.4 N at the 600 N string, 235.5 N at 331 N", "contact_solve_frame_xz": p.tolist(),
           "push_xz": n.tolist(), "steps": STEPS, "change_pct_coarse_to_fine": change, "cases": got}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(change)


if __name__ == "__main__":
    main()
