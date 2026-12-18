"""SEAR-CAD session 10, option zero: Gabriel's EXISTING sear opening stop (the Ø3 dowel + TPU OD 6.5 sleeve at
B(-202.50, 14.18), TRIG-STOPS2's tooth with the R3.30 hollow, as in his CAD today) on the TWO-HALF 7075 sear.

Why: SEAR-7075C rejected this stop in 7075 (route R2) on two rows: the Ø1.5 lock pin had to hand 0.69-0.91 of the stop
torque from the centre plate to the cheeks (fails 25k, u 1.03-1.58), and the tooth (2D FE, SEAR-CHK) fails on the stiff
reel (as drawn u 1.07-1.77; T1 full buttress u 0.89-1.47). Since session 4 the sear is two halves, each ONE 7075 piece
(half the centre plate + its cheek): the hand-over is gone, and the centre-plate tooth of each half is fused to its
cheek, whose own tooth root is much larger on the nose side (2D: 445 vs 861 MPa at the same load per mm). This 3D model
measures that.

Model: the -y half (the loaded one: the 8.1 mm sleeve covers y_B -5.25 .. +2.85, i.e. all of this half's 3.5 mm of
centre plate and its -y cheek; the +y half gets only 2.85 mm of centre plate and an unloaded cheek), y' = distance from
the split face: centre layer 0..3.5 (outline 'cad' or 'T1'), cheek_m layer 3.5..5.25, one body (outlines snapped as
pivot3d geo_rev 3). FE X = x_B, Y = y', Z = z_B, the part pose of docs/sear_chk/cad_profiles.json.
Loads (7075 energy, R2 law of docs/sear_7075c/routes.json; one state, linear):
  - sleeve: cosine bearing on each layer's R3.30 hollow, SEAR-CHK's split (centre 0.787 of F over 6.35 mm, cheek_m
    0.213 over 1.75 mm) and direction (tooth_cutline F_centre_B of the same state);
  - d'Alembert: alpha = T / I_total (I of the 7075 sear, sear_chk inertia scaled to 7075 plates), with the half's own
    plates as a body torque, the roller (DIN 179 bush + needles, half) + half axle + one washer as a tangential bearing
    on the Ø2 axle hole (cheek layer), half the nose dowel on its Ø3 hole (cheek layer);
  - the remainder (the -y half carries more sleeve than inertia) through the Ø1.5 lock pin into the +y half (bearing);
Holds: the pivot bore as a rigid frictionless pin (radial), the split face in y, one tangential stabilizer node.
Read: von Mises and principal stresses in the tooth region (nodes >= 1.3 mm from the lock-pin centre), as SEAR-CHK.

    python docs/sear_cad/tooth3d_s10.py [cad|T1 ...]   -> docs/sear_cad/tooth3d_s10.json
Labels: geometry measured (CAD read-back) / T1 outline from TRIG-STOPS2; loads simulated (ring law) and assumed
(split, cosine law, inertia shares); stresses simulated (CalculiX C3D10 via tools/fe, adaptive two-density at the peak).
"""
import gc
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools import fe  # noqa: E402

PS = (-195.4327, 9.5901)
NOSE = (-192.1337, 15.1907)
LOCK = (-199.47338, 11.06079)
AXLE = (-201.8449, 0.6459)                       # Gabriel's CAD axle (v -0.52), part pose, 11.005 from the pivot
HOLLOW_C = (-195.4327 - 2.973, 9.5901 + 7.862)
HOLLOW_K = (-195.4327 - 2.9611, 9.5901 + 7.862)
E_AL, NU_AL = 71700.0, 0.33
STATE = "600N_stiff_143.5"
F_TOTAL = 1411.5                                 # R2 law at the 7075 energy, 600 N stiff reel (routes.json R2)
ARM = 7.959                                      # sear_chk stop_law_CAD arm at that state (mm)
SHARE_C, SHARE_K, W_C = 0.787, 0.213, 6.35
STEEL_TO_AL = 2.81 / 7.85
import os  # noqa: E402
_SFX = os.environ.get("SEARCAD_T3D_SFX", "")      # a second process (another variant at once) keeps its own files
CKPT = ROOT / "scratch" / f"searcad_tooth3d_s10{_SFX}_ckpt.json"
OUT = HERE / f"tooth3d_s10{_SFX}.json"


def inertia():
    S = json.loads((ROOT / "docs" / "sear_chk" / "sear_chk.json").read_text())["inertia"]
    pl, st = S["plates_kg_m2"], S["stock_kg_m2"]
    I = {"centre": pl["centre"] * STEEL_TO_AL, "cheek_m": pl["cheek_m"] * STEEL_TO_AL, "cheek_p": pl["cheek_p"] * STEEL_TO_AL}
    I.update({k.split(" ")[0]: v for k, v in st.items()})
    tot = sum(I.values())
    return I, tot


TOOTH_BOX = (-200.0, 12.3, -191.0, 21.0)          # x0, z0, x1, z1 (B, part pose)


def profiles(variant):
    """Centre-layer and cheek-layer outlines of the -y half, cleaned for one fused body.
    In the tooth box the two layers get ONE contour on the inner (lobe-side) flank: the cheek layer takes the centre
    plate's material where the centre stands proud of it (as drawn up to 0.19 mm at B(-198.75..-196.28, 13.1..14.9);
    with T1 the T1 tooth): the edit list's "where the outlines coincide, one contour". Elsewhere the centre layer
    follows the cheek's edge wherever it lies within 0.02 mm of it (no sliver faces at the layer joint), and keeps its
    own edge where it is cut back (nose side, round the nut; the bush pocket). Centre-only material outside the tooth box
    (thin wedges by the bush pocket) is dropped: far from the tooth (geo_rev 3 note in pivot3d.py)."""
    from shapely.geometry import Polygon, box
    prof = json.loads((ROOT / "docs" / "sear_chk" / "cad_profiles.json").read_text())["plates"]
    pk = Polygon(prof["cheek_m"]["exterior"]).buffer(0)
    if variant == "T1":
        sys.path.insert(0, str(ROOT / "docs" / "sear_chk"))
        import tooth_fe as TF
        g = TF.profile("full_tooth")
        pc = Polygon(max(getattr(g, "geoms", [g]), key=lambda q: q.area).exterior).buffer(0)
    else:
        pc = Polygon(prof["centre"]["exterior"]).buffer(0)
    tb = box(*TOOTH_BOX)
    pk = pk.union(pc.difference(pk).intersection(tb)).buffer(0)
    pk = max(getattr(pk, "geoms", [pk]), key=lambda q: q.area).simplify(0.004, preserve_topology=True)
    gap = pk.difference(pc)                              # where the centre layer is cut back from the cheek's outline
    gap = gap.buffer(-0.02, 4).buffer(0.02, 4)          # keep only real cut-backs (> 0.04 mm wide)
    pcl = pk.difference(gap).buffer(0)
    pcl = max(getattr(pcl, "geoms", [pcl]), key=lambda q: q.area).simplify(0.004, preserve_topology=True)
    pcl = pcl.intersection(pk).buffer(0)                 # exactly inside the cheek outline (shared edges identical)
    pcl = max(getattr(pcl, "geoms", [pcl]), key=lambda q: q.area)
    return pcl, pk


def geo(gmsh, variant="cad"):
    occ = gmsh.model.occ
    pc, pk = profiles(variant)

    def plate(poly, y0, t):
        pts = list(poly.exterior.coords)[:-1]
        p = [occ.addPoint(x, y0, z) for x, z in pts]
        ln = [occ.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
        f = occ.addPlaneSurface([occ.addCurveLoop(ln)])
        return [e for e in occ.extrude([(2, f)], 0.0, t, 0.0) if e[0] == 3]
    centre = plate(pc, 0.0, 3.5)
    cheek = plate(pk, 3.4999, 1.7501)
    body, _ = occ.fuse(centre, cheek)
    cut = [(3, occ.addCylinder(PS[0], -1.0, PS[1], 0.0, 8.0, 0.0, 1.5)),
           (3, occ.addCylinder(NOSE[0], -1.0, NOSE[1], 0.0, 8.0, 0.0, 1.5)),
           (3, occ.addCylinder(AXLE[0], -1.0, AXLE[1], 0.0, 8.0, 0.0, 1.0)),
           (3, occ.addCylinder(LOCK[0], -1.0, LOCK[1], 0.0, 8.0, 0.0, 0.75))]
    occ.cut(body, cut)
    occ.synchronize()


def tangent(at, sense):
    """Unit vector at `at`, perpendicular to the pivot radius, turning in `sense` (+1 = +z_B x ... right-hand about +y?)
    expressed as the in-plane (x, z) direction whose moment about the pivot has the sign of `sense`."""
    r = np.subtract(at, PS)
    t = np.array([-r[1], r[0]]) / np.hypot(*r)          # moment r x t = +|r| in the (x, z) plane convention below
    return t * sense, float(np.hypot(*r))


def mz(at, F):
    r = np.subtract(at, PS)
    return float(r[0] * F[1] - r[1] * F[0])


def loads():
    S = json.loads((ROOT / "docs" / "sear_chk" / "sear_chk.json").read_text())
    d = np.array(S["tooth_cutline"][STATE]["CAD"]["F_centre_B"], float)
    u = d / np.linalg.norm(d)
    F_c = SHARE_C * F_TOTAL * 3.5 / W_C * u          # this half's 3.5 mm of the centre plate's loaded 6.35
    F_k = SHARE_K * F_TOTAL * u                      # the -y cheek
    T_sl = mz(HOLLOW_C, F_c) + mz(HOLLOW_K, F_k)
    T_all = SHARE_C * F_TOTAL * mz(HOLLOW_C, u) + SHARE_K * F_TOTAL * mz(HOLLOW_K, u)   # whole sear's sleeve torque
    I, tot = inertia()
    alpha_T = -T_all / tot                           # inertial torque per kg m2 (opposes the sleeve torque)
    I_own = I["centre"] / 2 + I["cheek_m"]
    I_ax = (I["roller"] + I["needles"] + I["axle"]) / 2 + I["washers"] / 2
    I_nose = I["nose"] / 2
    t_ax, r_ax = tangent(AXLE, np.sign(alpha_T))
    t_no, r_no = tangent(NOSE, np.sign(alpha_T))
    F_ax = t_ax * abs(I_ax * alpha_T) / r_ax
    F_no = t_no * abs(I_nose * alpha_T) / r_no
    T_own = I_own * alpha_T
    T_res = -(T_sl + T_own + mz(AXLE, F_ax) + mz(NOSE, F_no))
    t_lk, r_lk = tangent(LOCK, np.sign(T_res))
    F_lk = t_lk * abs(T_res) / r_lk
    return dict(F_sleeve_centre=F_c.tolist(), F_sleeve_cheek=F_k.tolist(), T_sleeve_half=T_sl, T_sleeve_all=T_all,
                I_total=tot, I_own=I_own, I_axle_path=I_ax, I_nose_half=I_nose, T_own=T_own, F_axle=F_ax.tolist(),
                F_nose=F_no.tolist(), F_lock=F_lk.tolist(), T_lock=T_res,
                share_of_sleeve_on_half=float(np.linalg.norm(F_c + F_k) / F_TOTAL))


def case(variant, L=None):
    L = L or loads()
    cy = lambda c, r, y0, y1, tol=0.03: {**fe.cyl([c[0], 0.0, c[1]], [0, 1, 0], r, tol=tol),
                                         "box": [[c[0] - r - 0.5, y0 - 0.01, c[1] - r - 0.5], [c[0] + r + 0.5, y1 + 0.01, c[1] + r + 0.5]]}
    b = lambda F: [float(F[0]), 0.0, float(F[1])]
    return dict(
        name=f"searcad_tooth3d_s10_{variant}",
        geometry={"py": "docs.sear_cad.tooth3d_s10:geo", "args": {"variant": variant}, "cache_tag": "s10_v3"},
        material={"name": "7075_T6", "E": E_AL, "nu": NU_AL, "Sy": 460.0},
        h=0.8, curvature=6,
        refine=[dict(at=[HOLLOW_C[0] + 3.0, 2.6, HOLLOW_C[1] - 3.0], r=2.5, h=0.2),
                dict(at=[HOLLOW_C[0], 2.6, HOLLOW_C[1]], r=4.2, h=0.3)],
        fix=[fe.fix(cy(PS, 1.5, 0.0, 5.25), "x", cyl=[[PS[0], 0.0, PS[1]], [0, 1, 0]], label="pivot pin (radial)"),
             fe.fix(fe.plane("y", 0.0), "y", label="split face"),
             fe.stabilize([PS[0], 2.6, PS[1] + 1.5], "x", label="tangential stabilizer")],
        loads=[fe.bearing(cy(HOLLOW_C, 3.30, 0.0, 3.5), b(L["F_sleeve_centre"])),
               fe.bearing(cy(HOLLOW_K, 3.30, 3.5, 5.25), b(L["F_sleeve_cheek"])),
               fe.rot_inertia([PS[0], 0.0, PS[1]], [0, 1, 0], -L["T_own"]),
               fe.bearing(cy(AXLE, 1.0, 3.5, 5.25), b(L["F_axle"])),
               fe.bearing(cy(NOSE, 1.5, 3.5, 5.25), b(L["F_nose"])),
               fe.bearing(cy(LOCK, 0.75, 0.0, 5.25), b(L["F_lock"]))],
        peak_in={"box": [[-198.3, 0.0, 12.6], [-192.3, 5.25, 21.0]]},
        allowable=460.0, converge=True), L


def post(r):
    f = r.fields()
    X, vm, S = np.asarray(f["nodes"]), np.asarray(f["vm"]), np.asarray(f["stress"], float)
    m = (X[:, 0] >= -199.2) & (X[:, 0] <= -192.3) & (X[:, 2] >= 10.0) & (X[:, 2] <= 21.0)
    m &= np.hypot(X[:, 0] - LOCK[0], X[:, 2] - LOCK[1]) > 1.3
    M = np.zeros((len(S), 3, 3))
    for a, (i_, j_) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2))):
        M[:, i_, j_] = M[:, j_, i_] = S[:, a]
    ev = np.linalg.eigvalsh(M)
    iv = int(np.argmax(np.where(m, vm, -1.0)))
    it = int(np.argmax(np.where(m, ev[:, 2], -1e9)))
    out = {"key": r["key"], "n_nodes": int(len(X)), "peak_vm_case_MPa": r.peak_vm, "peak_at_case": r.peak_at,
           "converged": r.converged, "convergence": r.get("convergence"), "warnings": r.warnings,
           "reaction_audit": r.reaction_audit,
           "tooth_vm_MPa": round(float(vm[iv]), 1), "tooth_vm_at": [round(float(v), 3) for v in X[iv]],
           "tooth_vm_principals_MPa": [round(float(ev[iv, 2]), 1), round(float(ev[iv, 0]), 1)],
           "tooth_max_tension_MPa": round(float(ev[it, 2]), 1), "tooth_max_tension_at": [round(float(v), 3) for v in X[it]],
           "body_max_vm_MPa": round(float(vm.max()), 1), "body_max_at": [round(float(v), 3) for v in X[int(np.argmax(vm))]]}
    del f, X, vm, S, M, ev
    gc.collect()
    return out


def main():
    variants = [a for a in sys.argv[1:] if a in ("cad", "T1")] or ["cad", "T1"]
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"runs": {}}
    for v in variants:
        c, L = case(v)
        print(v, "loads", json.dumps({k: (np.round(x, 2).tolist() if isinstance(x, list) else round(x, 4) if isinstance(x, float) else x)
                                       for k, x in L.items()}), flush=True)
        r = fe.checkpoint_solve(CKPT, v, c, where="winder", post_fn=post, timeout_s=3600.0)
        p = r.get("checkpoint_post") or post(r)
        p["per_N_of_total_stop_force"] = {"tooth_vm": round(p["tooth_vm_MPa"] / F_TOTAL, 4),
                                          "tooth_tension": round(p["tooth_max_tension_MPa"] / F_TOTAL, 4)}
        out["runs"][v] = {"loads": L, **p}
        print(v, json.dumps({k: p[k] for k in ("tooth_vm_MPa", "tooth_vm_at", "tooth_max_tension_MPa", "converged",
                                               "per_N_of_total_stop_force")}), flush=True)
        out.update({"_labels": "geometry measured (CAD read-back) / T1 from TRIG-STOPS2; loads simulated (ring law, R2 law "
                               "at the 7075 energy) and assumed (split, cosine bearing, inertia shares); stresses simulated "
                               "(CalculiX C3D10, tools/fe adaptive)", "state": STATE, "F_total_N": F_TOTAL,
                    "compare_2D_per_N": {"as_drawn_centre": 0.5783, "T1_centre": 0.4775, "cheek_m": 0.299}})
        OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        gc.collect()


if __name__ == "__main__":
    main()
