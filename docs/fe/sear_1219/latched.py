"""FE-SEAR-1219: the twin's Sear stress map re-solved on the sear in Gabriel's 12-20 CAD (SEAR-CAD's flat stop lug,
two 7075-T6 halves), latched 600 N mu 0.30, through tools/fe (CalculiX C3D10, Winder), two-density convergence.

Replaces FE-TRIG's L2_latched_600N_mu030_4140 field (CAD-D2 three-plate 4140 sear, docs/fe/trig/sub_sear.py), which had
0 matching points on the 12-20 sear.
Model:
  - body 0: the sear from the CAD STEP (docs/fe/sear_1219/geom.py), both halves fused (each half's own outline);
  - pivot: the bore held as a rigid frictionless pin (radial, both halves over the full bore), one node held in y,
    one tangential stabilizer (the loads are moment-balanced about the pivot, so it carries ~0);
  - loads (FE-TRIG's latched case, sub_sear.sear_balanced_forces, on today's design): the latch twin's own 600 N mu 0.30
    row of the CAD design l2cad_v-0.52_c2.8_s-10.1 rest -0.95 (SEAR-CAD / CAD-RESYNC-1219 latch_recheck: N_ns 1040.5 N,
    N_st 417.5 N, latched sear 2.657 deg, contact normals fn_ns (-0.0589, 0.9983), fn_st (0.9696, -0.2445) in the
    latched frame), turned into the part pose by the latched angle (SEAR-CAD pivot3d._to_part); the nose-dowel force
    N_ns along fn_ns plus the friction tangent that balances the moment about the pivot; the roller-axle force -N_st fn_st;
    each as a cosine bearing on the hole's two cheek bands (|y| 3.5..5.25, half each side), as the dowel and axle are held
    in the cheeks and loaded between them (SEAR-CAD).
  - not_converged: the two load-application holes (nose dowel r 2.2 per cheek, axle r 1.6 per cheek, reaching their edges
    at the layer joint and the outer face) the sharp nose-arm layer step (r 1.2 each side) and
    the roller-fork layer step (r 1.6 each side)
    and every other step spot above 127 MPa of pass 4 (STEPS): singular, see NC: bearing pressure
    ends at the hole edges (SEAR-CAD s20c registered the nose hole the same way); their own rows are SEAR-CAD's F3 / axle.
Read: the whole-body peak outside the masked balls, and the named spots; u = vM / 460 MPa (7075-T6 at 600 N).
    python docs/fe/sear_1219/latched.py        -> docs/fe/sear_1219/latched.json   (checkpoint scratch/fe_sear_1219_ckpt.json)
Labels: geometry measured (CAD STEP); loads simulated (latch twin, 2D); stresses simulated (CalculiX C3D10, tools/fe).
"""
import gc
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools import fe  # noqa: E402
from docs.fe.sear_1219 import geom  # noqa: E402

PS = (-195.4327, 9.5901)
# hole centres measured on the twin's px2_2026-12-20 Sear#1 (circle fits of the mesh sections at y 4.4 and 1.75; the
# STEP body sits on these vertices within 1 um). The export pose is the CAD's: the sear turned -2.79 deg about the pivot
# from SEAR-CAD's rest "part pose" (NOSE (-192.1337, 15.1907), AXLE (-201.8449, 0.6459) there), i.e. latched at 2.79 deg.
NOSE = (-191.8661, 15.0235)          # r 6.4994 from the pivot (SEAR-CAD 6.5000)
AXLE = (-202.2730, 0.9687)           # r 11.0053 (SEAR-CAD 11.0052)
LOCK = (-198.0849, 6.7358)           # the halves' Ø1.5 pin (not loaded: symmetric case)
POSE_DEG = 2.7908                    # the export pose's sear angle (geom.FIT_DEG)
LATCH_ROW = "l2cad_v-0.52_c2.8_s-10.1_d600_mu030_rest-0.95"
N_NS, N_ST = 1040.5, 417.5
A_LATCHED = 2.657
FN_NS, FN_ST = (-0.0589, 0.9983), (0.9696, -0.2445)
LIMIT = 460.0
E_AL, NU_AL = 71700.0, 0.33
CKPT = ROOT / "scratch" / "fe_sear_1219_ckpt.json"
OUT = HERE / "latched.json"
STEPS = [   # step spots of pass 4 (key bd002f0adcf8ade5) above 127 MPa outside the other masks, B frame [x, y, z], radius
    ([-201.8, 3.5, 4.6], 1.5), ([-201.8, -3.5, 4.6], 1.5),
    ([-193.608, 3.5, 19.071], 1.0), ([-193.608, -3.5, 19.071], 1.0),
    ([-193.3, 3.5, 17.8], 1.0), ([-193.3, -3.5, 17.8], 1.0),
    ([-193.6, 3.5, 13.865], 1.0), ([-193.6, -3.5, 13.865], 1.0),
    ([-190.22, 3.5, 15.83], 1.0), ([-190.22, -3.5, 15.83], 1.0),
    ([-190.435, 3.5, 11.345], 2.3), ([-190.435, -3.5, 11.345], 2.3),   # on a long straight edge: nearest twin vertex 2.165 mm
    ([-192.075, 3.5, 16.853], 1.0), ([-192.075, -3.5, 16.853], 1.0),
]
NC = ([{"region": f"{s}y nose-dowel hole (bearing load applied on its face)", "at_B": [NOSE[0], sg * 4.375, NOSE[1]],
        "radius_mm": 2.2, "reason": "load-application hole: the cosine bearing pressure ends at the cheek's hole edges; "
        "the nose-dowel hole edge is SEAR-CAD's own row F3 (dowel in its hole)"} for s, sg in (("+", 1.0), ("-", -1.0))]
      + [{"region": f"{s}y roller-axle hole (bearing load applied on its face)", "at_B": [AXLE[0], sg * 4.375, AXLE[1]],
          "radius_mm": 1.6, "reason": "load-application hole: the cosine bearing pressure ends at the cheek's hole edges"}
         for s, sg in (("+", 1.0), ("-", -1.0))]
      + [{"region": f"{s}y nose-arm centre/cheek layer step (sharp, unrounded in the CAD)", "at_B": [-193.26, sg * 3.5, 16.58],
          "radius_mm": 1.2, "reason": "sharp re-entrant step where the cheek overhangs the centre layer cut back round the nut: "
          "first pass 276.7 MPa at B(-193.30, 3.5, 15.74), +7.5 % from h 0.222 to 0.111 mm and moving 1.6 mm (FE-SEAR-1219 "
          "key 9c81bc2993f52d34): singular, not a stress; SEAR-CAD's drawing note (bull-nose cutter >= R0.25 at the layer steps) "
          "rounds it"} for s, sg in (("+", 1.0), ("-", -1.0))]
      + [{"region": f"{s}y roller-fork centre/cheek layer step (sharp, unrounded in the CAD)", "at_B": at, "radius_mm": 1.6,
          "reason": "sharp re-entrant layer step by the roller fork: -y 233.3 MPa, +27.8 % from h 0.386 to 0.193 mm (key "
          "e0f013d70e3d5fc8); +y 261.5 MPa, +23.1 % from h 0.30 to 0.15 mm (key 76078da19bdab8ef): singular, not a stress; "
          "the drawing note's R0.25 bull-nose rounds it"}
         for s, at in (("+", [-198.9, 3.5, 2.5]), ("-", [-198.9, -3.5, 2.5]))]
      + [{"region": f"{'+' if at[1] > 0 else '-'}y centre/cheek layer step at B({at[0]}, {at[2]}) (sharp, unrounded in the CAD)",
          "at_B": at, "radius_mm": rr,
          "reason": "sharp re-entrant centre/cheek layer step (the same feature as the nose-arm and roller-fork steps): the axle-lug "
          "step reached 401.4 MPa at B(-202.17, 3.5, 4.77), +60.4 % from h 0.104 to 0.052 mm (key bd002f0adcf8ade5), SEAR-CAD's "
          "singular axle-lug step; every other step spot of that pass (127-183 MPa at h 0.2-0.8) rises the same way when "
          "refined: singular, not a stress; the drawing note's R0.25 bull-nose rounds them"}
         for at, rr in STEPS])


def _to_part(v, deg=A_LATCHED - POSE_DEG):
    """A latched-frame direction into the export pose: the twin's sear angle d is a B rotation by -d (SEAR-CAD
    pivot3d._to_part); the export pose is itself at d = POSE_DEG, so the net turn is by A_LATCHED - POSE_DEG."""
    c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([c * v[0] - s_ * v[1], s_ * v[0] + c * v[1]])


def latch_loads():
    """(F_ns on the nose dowel, F_st on the axle, T_ns) in the part pose, moment-balanced about the pivot
    (FE-TRIG sub_sear.sear_balanced_forces / SEAR-CAD pivot3d.latch_loads)."""
    n_ns = _to_part(np.array(FN_NS) / np.hypot(*FN_NS))
    t_ns = np.array([n_ns[1], -n_ns[0]])
    n_st = _to_part(np.array(FN_ST) / np.hypot(*FN_ST))
    r_ns, r_st = np.subtract(NOSE, PS), np.subtract(AXLE, PS)
    F_st = -N_ST * n_st
    M_st = r_st[0] * F_st[1] - r_st[1] * F_st[0]
    m_n = r_ns[0] * n_ns[1] - r_ns[1] * n_ns[0]
    m_t = r_ns[0] * t_ns[1] - r_ns[1] * t_ns[0]
    T_ns = -(N_NS * m_n + M_st) / m_t
    return N_NS * n_ns + T_ns * t_ns, F_st, float(T_ns)


def case(name="fe_sear_1219_latched_600_mu030", h_spot=0.2):
    F_ns, F_st, _ = latch_loads()
    cy = lambda c, r, y0, y1, tol=0.05: {**fe.cyl([c[0], 0.0, c[1]], [0, 1, 0], r, tol=tol),
                                         "box": [[c[0] - r - 0.5, y0, c[1] - r - 0.5], [c[0] + r + 0.5, y1, c[1] + r + 0.5]]}
    b = lambda F, k: [float(F[0]) * k, 0.0, float(F[1]) * k]
    loads = []
    for y0, y1 in ((3.45, 5.5), (-5.5, -3.45)):
        loads.append(fe.bearing(cy(NOSE, 1.5, y0, y1), b(F_ns, 0.5)))
        loads.append(fe.bearing(cy(AXLE, 1.0, y0, y1), b(F_st, 0.5)))
    return dict(
        name=name,
        geometry={"py": "docs.fe.sear_1219.geom:geo", "args": {}, "cache_tag": "sear1220_" + geom.STEP_SHA256[:16]},
        material={"name": "7075_T6", "E": E_AL, "nu": NU_AL, "Sy": LIMIT},
        h=0.8, curvature=7,
        refine=[dict(at=_pose(SPOTS[k][0], sg), r=SPOTS[k][1], h=h_spot) for k in ("nose_arm_corner", "upper_cheek")
                for sg in (1.0, -1.0)],
        fix=[fe.fix(cy(PS, 1.5, -5.6, 5.6), "x", cyl=[[PS[0], 0.0, PS[1]], [0, 1, 0]], label="pivot pin (radial)"),
             fe.stabilize([PS[0], 0.0, PS[1] + 1.5], "y", label="axial stabilizer"),
             fe.stabilize([PS[0], 2.6, PS[1] + 1.5], "x", label="tangential stabilizer")],
        loads=loads, not_converged=NC, allowable=LIMIT, converge=True,
        # straight-sided C3D10, no high-order optimisation: the CAD has 0.2-2.5 um sliver edges at two layer steps
        # (B(-198.56, y, 13.43), B(-195.72, -3.5, 19.34)) on which gmsh's curved-element optimiser aborts (ScaledJac)
        second_order_linear=1, high_order_optimize=0)


SPOTS = {   # rest "part pose" (SEAR-CAD) points, turned into the export pose by _pose
    "nose_arm_corner": ([-192.84, 3.6, 18.38], 1.2),     # SEAR-CAD s20f governing lug spot (cheek R1.05)
    "upper_cheek": ([-197.27, 3.7, 13.16], 1.5),         # FE-TRIG's converged peak spot (S9 upper cheek)
}


def _pose(p, sg=1.0):
    """A rest-pose point [x, y, z] (y mirrored by sg) into the export pose (turned -POSE_DEG about the pivot)."""
    c, s_ = np.cos(np.radians(-POSE_DEG)), np.sin(np.radians(-POSE_DEG))
    dx, dz = p[0] - PS[0], p[2] - PS[1]
    return [float(PS[0] + c * dx - s_ * dz), float(sg * p[1]), float(PS[1] + s_ * dx + c * dz)]


def post(r):
    f = r.fields()
    X, vm = np.asarray(f["nodes"], float), np.asarray(f["vm"], float)
    mask = np.zeros(len(X), bool)
    for e in NC:
        mask |= np.linalg.norm(X - np.asarray(e["at_B"]), axis=1) < e["radius_mm"]
    out = {"key": r["key"], "n_nodes": int(len(X)), "peak_vm_MPa": r.peak_vm, "peak_at": r.peak_at,
           "u_peak": round(float(r.peak_vm) / LIMIT, 4), "converged": r.converged, "convergence": r.get("convergence"),
           "h_at_peak": r.get("h_at_peak"), "warnings": r.warnings, "reaction_audit": r.reaction_audit,
           "masked_max_vm_MPa": round(float(vm[mask].max()), 1) if mask.any() else None, "spots": {}}
    rec = lambda i: {"vm_MPa": round(float(vm[i]), 1), "u": round(float(vm[i]) / LIMIT, 3),
                     "at_B": [round(float(v), 3) for v in X[i]]}
    for k, (c, rad) in SPOTS.items():
        for sg in (1.0, -1.0):
            m = (np.linalg.norm(X - np.asarray(_pose(c, sg)), axis=1) < rad) & ~mask
            if m.any():
                out["spots"][f"{k}_{'+' if sg > 0 else '-'}y"] = rec(int(np.argmax(np.where(m, vm, -1.0))))
    m = (np.hypot(X[:, 0] - PS[0], X[:, 2] - PS[1]) < 1.65) & ~mask
    out["spots"]["pivot_bore_ring"] = rec(int(np.argmax(np.where(m, vm, -1.0))))
    order, peaks = np.argsort(-np.where(mask, -1.0, vm)), []
    for i in order[:20000]:
        if all(np.linalg.norm(X[i] - X[j]) > 1.5 for j in peaks):
            peaks.append(int(i))
        if len(peaks) == 8:
            break
    out["local_peaks"] = [rec(i) for i in peaks]
    del f, X, vm
    gc.collect()
    return out


def main():
    F_ns, F_st, T_ns = latch_loads()
    c = case()
    r = fe.checkpoint_solve(CKPT, "latched_600_mu030", c, where="winder", post_fn=post, timeout_s=5400.0)
    p = r.get("checkpoint_post") or post(r)
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "latch_row": LATCH_ROW,
           "loads_part_pose": {"N_ns_N": N_NS, "N_st_N": N_ST, "T_ns_balanced_N": round(T_ns, 2),
                               "F_ns_xz_N": [round(float(v), 2) for v in F_ns], "F_st_xz_N": [round(float(v), 2) for v in F_st],
                               "latched_sear_deg": A_LATCHED, "fn_ns_latched": FN_NS, "fn_st_latched": FN_ST},
           "limit_MPa": LIMIT, "not_converged": NC, "run": p}
    OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: p[k] for k in ("key", "peak_vm_MPa", "peak_at", "u_peak", "converged", "convergence")}), flush=True)
    print(json.dumps(p["spots"]), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "loads":
        print(latch_loads())
    else:
        main()
