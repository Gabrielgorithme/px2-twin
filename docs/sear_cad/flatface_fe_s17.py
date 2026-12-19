"""SEAR-CAD session 17: 3D FE (CalculiX via tools/fe) of the -y sear half with the flat stop face (flatface_s17.py's
pick), under the stop load of the stiff 98A ends (Gent 111 MPa and secant 200 MPa) at the 408 N and 600 N energies.

Model: session 10's -y half (tooth3d_s10.py: centre layer y' 0..3.5 + cheek_m layer 3.5..5.25, one 7075 body, the
holes of the pivot, nose dowel, axle and lock pin), each layer's outline UNITED with the flat-face lug (the sector
behind the face, flatface_s17.evaluate), in the part pose (sear at rest: the lug rotated back by the first-contact
angle). Loads, as session 10 with the sleeve bearing replaced by the face:
  - the face: the block's force on this half (5.25 of the 8.1 mm loaded width: centre 3.5 + cheek 1.75), uniform on the
    flat face, normal to it (Winkler block: no shear on the face);
  - d'Alembert: the whole sear's stop torque (the law's moment M) decelerates the 7075 sear; this half's own plates as a
    body torque, half the roller path on the Oe2 axle hole, half the nose dowel on its Oe3 hole (session 10's shares);
  - the remainder through the Oe1.5 lock pin into the +y half (bearing).
Holds: pivot bore as a rigid frictionless pin (radial), split face in y, one tangential stabilizer node.
Read: von Mises and max principal in the lug (outside 1.3 mm of the lock pin), the pivot bore bearing; the 7075 limits
of SEAR-7075D (tooth 369.8 MPa at 408 N, 460 at 600 N, the yield).
    python docs/sear_cad/flatface_fe_s17.py   -> docs/sear_cad/flatface_fe_s17.json
Labels: geometry simulated (CAD read-back outlines + the drawn lug); loads simulated (Winkler law, estimate) and assumed
(width split, inertia shares as session 10); stresses simulated (CalculiX C3D10, tools/fe, two-density check).
"""
import gc
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
from tools import fe  # noqa: E402
import tooth3d_s10 as T  # noqa: E402

PS, NOSE, LOCK, AXLE = T.PS, T.NOSE, T.LOCK, T.AXLE
A0 = -33.4
LIM = {"408": 369.8, "600": 460.0}
CKPT = ROOT / "scratch" / "searcad_flatface_fe_s17_ckpt.json"
OUT = HERE / "flatface_fe_s17.json"
PICK = HERE / "flatface_s17.json"


def design():
    d = json.loads(PICK.read_text())
    return d["pick"]


def lug_part_pose(dz):
    """The lug sector in the part pose (sear at rest)."""
    import flatface_s17 as FF
    from shapely import affinity
    th = math.radians(dz["theta_deg"])
    lug = FF.sector(PS, th - math.radians(dz["beta_deg"]), th, dz["r1"], dz["r2"])
    return affinity.rotate(lug, A0, origin=PS)


def profiles(dz):
    pc, pk = T.profiles("cad")
    lug = lug_part_pose(dz)
    out = []
    for g in (pc, pk):
        u = g.union(lug).buffer(0.01, 4).buffer(-0.01, 4)
        u = max(getattr(u, "geoms", [u]), key=lambda q: q.area).simplify(0.004, preserve_topology=True)
        out.append(u)
    pc2 = out[0].intersection(out[1]).buffer(0)
    pc2 = max(getattr(pc2, "geoms", [pc2]), key=lambda q: q.area)
    return pc2, out[1]


def geo(gmsh, tag="pick"):
    occ = gmsh.model.occ
    pc, pk = profiles(design())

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


def face_frame(dz):
    """Part-pose face line: points at r1, r2 and the unit normal pointing out of the sear into the block."""
    th = math.radians(dz["theta_deg"] + A0)
    er = np.array([math.cos(th), math.sin(th)])
    n = np.array([-math.sin(th), math.cos(th)])
    return np.array(PS) + dz["r1"] * er, np.array(PS) + dz["r2"] * er, n, er


def loads(dz, st):
    """st: the law state {F_N, M_Nmm} for the whole 8.1 mm width."""
    p1, p2, n, er = face_frame(dz)
    F_tot = st["F_N"]
    F_half = -n * F_tot * 5.25 / 8.1                      # the block pushes the face back (into the sear)
    lever = st["M_Nmm"] / F_tot
    T_all = -F_tot * lever                                # moment of -n*F at radius `lever` about the pivot
    at = np.array(PS) + lever * er
    T_half = T.mz(at, F_half)
    I, tot = T.inertia()
    alpha_T = -T_all / tot
    I_own = I["centre"] / 2 + I["cheek_m"]
    I_ax = (I["roller"] + I["needles"] + I["axle"]) / 2 + I["washers"] / 2
    I_nose = I["nose"] / 2
    t_ax, r_ax = T.tangent(AXLE, np.sign(alpha_T))
    t_no, r_no = T.tangent(NOSE, np.sign(alpha_T))
    F_ax = t_ax * abs(I_ax * alpha_T) / r_ax
    F_no = t_no * abs(I_nose * alpha_T) / r_no
    T_own = I_own * alpha_T
    T_res = -(T_half + T_own + T.mz(AXLE, F_ax) + T.mz(NOSE, F_no))
    t_lk, r_lk = T.tangent(LOCK, np.sign(T_res))
    F_lk = t_lk * abs(T_res) / r_lk
    return dict(F_face_half=F_half.tolist(), F_total=F_tot, lever=lever, T_all=T_all, T_half=T_half, I_total=tot,
                T_own=T_own, F_axle=F_ax.tolist(), F_nose=F_no.tolist(), F_lock=F_lk.tolist(), T_lock=T_res)


def case(tag, dz, L, h_face=0.15):
    p1, p2, n, er = face_frame(dz)
    cy = lambda c, r, y0, y1, tol=0.03: {**fe.cyl([c[0], 0.0, c[1]], [0, 1, 0], r, tol=tol),
                                         "box": [[c[0] - r - 0.5, y0 - 0.01, c[1] - r - 0.5], [c[0] + r + 0.5, y1 + 0.01, c[1] + r + 0.5]]}
    b = lambda F: [float(F[0]), 0.0, float(F[1])]
    lo = np.minimum(p1, p2) - 0.12
    hi = np.maximum(p1, p2) + 0.12
    face = {"box": [[lo[0], 0.0, lo[1]], [hi[0], 5.25, hi[1]]], "normal": [float(n[0]), 0.0, float(n[1])], "tol": 0.1}
    mid = 0.5 * (p1 + p2)
    return dict(
        name=f"searcad_flatface_s17_{tag}",
        geometry={"py": "docs.sear_cad.flatface_fe_s17:geo", "args": {"tag": "pick"}, "cache_tag": "s17_" + dz["key"]},
        material={"name": "7075_T6", "E": T.E_AL, "nu": T.NU_AL, "Sy": 460.0},
        h=0.8, curvature=6,
        refine=[dict(at=[float(mid[0]), 2.6, float(mid[1])], r=3.5, h=0.3),
                dict(at=[float(p1[0]), 2.6, float(p1[1])], r=1.5, h=h_face)],
        fix=[fe.fix(cy(PS, 1.5, 0.0, 5.25), "x", cyl=[[PS[0], 0.0, PS[1]], [0, 1, 0]], label="pivot pin (radial)"),
             fe.fix(fe.plane("y", 0.0), "y", label="split face"),
             fe.stabilize([PS[0], 2.6, PS[1] + 1.5], "x", label="tangential stabilizer")],
        loads=[fe.force(face, b(L["F_face_half"])),
               fe.rot_inertia([PS[0], 0.0, PS[1]], [0, 1, 0], -L["T_own"]),
               fe.bearing(cy(AXLE, 1.0, 3.5, 5.25), b(L["F_axle"])),
               fe.bearing(cy(NOSE, 1.5, 3.5, 5.25), b(L["F_nose"])),
               fe.bearing(cy(LOCK, 0.75, 0.0, 5.25), b(L["F_lock"]))],
        allowable=460.0, converge=True)


def post(r):
    f = r.fields()
    X, vm, S = np.asarray(f["nodes"]), np.asarray(f["vm"]), np.asarray(f["stress"], float)
    dz = design()
    p1, p2, n, er = face_frame(dz)
    mid = 0.5 * (p1 + p2)
    m = np.hypot(X[:, 0] - mid[0], X[:, 2] - mid[1]) < 0.5 * dz["r2"] - 0.5 * dz["r1"] + 4.0
    m &= np.hypot(X[:, 0] - LOCK[0], X[:, 2] - LOCK[1]) > 1.3
    m &= np.hypot(X[:, 0] - PS[0], X[:, 2] - PS[1]) > 2.3
    M = np.zeros((len(S), 3, 3))
    for a, (i_, j_) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2))):
        M[:, i_, j_] = M[:, j_, i_] = S[:, a]
    ev = np.linalg.eigvalsh(M)
    iv = int(np.argmax(np.where(m, vm, -1.0)))
    it = int(np.argmax(np.where(m, ev[:, 2], -1e9)))
    bore = np.abs(np.hypot(X[:, 0] - PS[0], X[:, 2] - PS[1]) - 1.5) < 0.05
    out = {"key": r["key"], "n_nodes": int(len(X)), "peak_vm_case_MPa": r.peak_vm, "peak_at_case": r.peak_at,
           "converged": r.converged, "convergence": r.get("convergence"), "warnings": r.warnings,
           "reaction_audit": r.reaction_audit,
           "lug_vm_MPa": round(float(vm[iv]), 1), "lug_vm_at": [round(float(v), 3) for v in X[iv]],
           "lug_max_tension_MPa": round(float(ev[it, 2]), 1), "lug_max_tension_at": [round(float(v), 3) for v in X[it]],
           "bore_vm_max_MPa": round(float(vm[bore].max()), 1) if bore.any() else None,
           "body_max_vm_MPa": round(float(vm.max()), 1), "body_max_at": [round(float(v), 3) for v in X[int(np.argmax(vm))]]}
    del f, X, vm, S, M, ev
    gc.collect()
    return out


def main():
    import flatface_s17 as FF
    dz = design()
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"runs": {}}
    g = (dz["r1"], dz["r2"], dz["t1"], dz["t2"])
    for Ename, E in (("stiff_gent", 111.0), ("stiff_secant", 200.0)):
        for ld, U in (("408", FF.U408), ("600", FF.U600)):
            st = FF.law(E, 8.1, *g, U)
            L = loads(dz, st)
            tag = f"{Ename}_{ld}"
            c = case(tag, dz, L)
            print(tag, "law", json.dumps(st), flush=True)
            r = fe.checkpoint_solve(CKPT, tag, c, where="winder", post_fn=post, timeout_s=3600.0)
            p = r.get("checkpoint_post") or post(r)
            p["u_lug"] = round(p["lug_vm_MPa"] / LIM[ld], 3)
            out["runs"][tag] = {"E_c_MPa": E, "energy": ld, "law": st, "loads": L, **p}
            print(tag, json.dumps({k: p[k] for k in ("lug_vm_MPa", "lug_vm_at", "lug_max_tension_MPa", "u_lug",
                                                       "bore_vm_max_MPa", "converged")}), flush=True)
            out.update({"_labels": __doc__.split("Labels: ")[1].strip(), "design": dz, "limits_MPa": LIM})
            OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
            gc.collect()


if __name__ == "__main__":
    main()
