"""SEAR-CHK: FE of the sear's centre plate as drawn in the CAD (tooth + lock-pin ligament), CalculiX via tools/fe.

Geometry: the centre plate's CAD profile (docs/sear_chk/cad_profiles.json, measured read-back of Sear.SLDPRT as saved by
SEAR-BUSH session 2), frame B in plane: FE X = x_B, Y = z_B, Z = through the thickness. A slab of T_SLAB of the 7.0
plate: the sleeve's pressure is uniform through the loaded width (6.35 of 7.0), so the in-plane stress is that of a
slice. Two brackets: plane stress (Z held on one face only: a symmetry plane, free surface on the other) and plane
strain (Z held on both faces). Plane stress is the conservative one for an edge stress.

Loads, per slab, at one state (600 N, stiff reel 143.5 MPa, with the roller-inertia energy factor; sear_chk.json):
- sleeve on the R3.30 hollow: fe.bearing (cosine law) with the centre plate's ring-law resultant direction and
  magnitude share x F_N (TRIG-STOPS2's law re-run on the CAD outline), per mm of the 6.35 loaded width;
- d'Alembert torque of the centre plate's own inertia (fe.rot_inertia about the pivot axis);
- lock pin: fe.bearing on the Ø1.5 hole with the tangential force that balances the torque (it hands the cheeks'
  share on); pivot: rigid frictionless pin (radial hold), one tangential stabilizer node.
Linear elastic steel E 210 GPa, nu 0.3 (assumed); other states scale with the centre-plate force (linear).

    python docs/sear_chk/tooth_fe.py [--where local]   -> docs/sear_chk/tooth_fe.json
Labels: geometry measured, loads simulated (ring law) and assumed (load split, cosine law), stresses simulated (FE).
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools import fe  # noqa: E402

T_SLAB = 0.2
PS = (-195.4327, 9.5901)
LOCK = (-199.4734, 11.0608)
HOLLOW = (-195.4327 - 2.973, 9.5901 + 7.862)            # CAD R3.30 hollow centre, centre plate
HOLLOW_CHEEK = (-195.4327 - 2.9611, 9.5901 + 7.862)     # the cheeks' R3.30 hollow (CAD)
LIG = (LOCK[0] + 0.81 * math.cos(math.radians(133.7)), LOCK[1] + 0.81 * math.sin(math.radians(133.7)))
W_LOADED = 6.35
STATE = "600N_stiff_143.5"


def profile(variant="cad"):
    """The centre plate's profile: 'cad' as drawn; 'full_tooth' = the CAD plate united with TRIG-STOPS2's own tooth
    outline (stops2.json), its inside corners near the tooth closed at R0.75 (the 1.5 end mill): option T1."""
    from shapely.geometry import Polygon, box
    p = json.loads((HERE / "cad_profiles.json").read_text())["plates"]["cheek_m" if variant == "cheek_m" else "centre"]
    g = Polygon(p["exterior"], p["holes"])
    if variant == "full_tooth":
        s2 = json.loads((ROOT / "docs" / "trig_stops2" / "stops2.json").read_text())
        oc = Polygon(s2["tooth"]["centre"]["outline_B_latch_pose"]).buffer(0)
        v = g.union(oc)
        g = v.union(v.buffer(0.75, resolution=64).buffer(-0.75, resolution=64).intersection(box(-199.5, 10.5, -192.0, 21.0)))
    return g


def centre_slab(gmsh, t=T_SLAB, tol=0.0003, variant="cad"):
    # the buffered variant has thousands of micro-segments: 3 um chords there (the meshing guard tripped at 0.3 um)
    g = profile(variant).simplify(0.003 if variant == "full_tooth" else tol, preserve_topology=True)
    occ = gmsh.model.occ

    def loop(coords):
        pts = [occ.addPoint(x, y, 0.0) for x, y in coords[:-1]]
        lines = [occ.addLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
        return occ.addCurveLoop(lines)

    outer = occ.addPlaneSurface([loop(list(g.exterior.coords))])
    holes = [(2, occ.addPlaneSurface([loop(list(r.coords))])) for r in g.interiors]
    cut, _ = occ.cut([(2, outer)], holes)
    occ.extrude(cut, 0, 0, t)
    occ.synchronize()


def loads():
    S = json.loads((HERE / "sear_chk.json").read_text())
    tc = S["tooth_cutline"][STATE]["CAD"]
    law = S["stop_law_CAD"][STATE]["CAD_outline_x_energy_factor"]
    lp = S["lock_pin_load"][STATE]
    F_N, share = law["F_N"], tc["share_centre"]
    Fc = share * F_N
    ux, uy = tc["F_centre_B"][0] / tc["F_centre_N"], tc["F_centre_B"][1] / tc["F_centre_N"]
    k = T_SLAB / W_LOADED
    Fs = (Fc * ux * k, Fc * uy * k)
    T_s = (HOLLOW[0] - PS[0]) * Fs[1] - (HOLLOW[1] - PS[1]) * Fs[0]       # bearing resultant passes the hollow centre
    T_inert = -lp["T_centre_own_inertia_Nmm"] * T_SLAB / 7.0           # I_c alpha, same sign as the sleeve torque
    T_dA = -T_inert
    T_l = -(T_s - T_inert)
    phi = math.atan2(LOCK[1] - PS[1], LOCK[0] - PS[0])
    Rl = math.hypot(LOCK[0] - PS[0], LOCK[1] - PS[1])
    Fl = (T_l / Rl * -math.sin(phi), T_l / Rl * math.cos(phi))
    return dict(F_N=F_N, share=share, Fc_full_N=Fc, F_sleeve_slab=Fs, T_sleeve_slab=T_s, T_dAlembert_slab=T_dA,
                F_lock_slab=Fl, T_lock_slab=T_l, per_mm_factor=1.0 / T_SLAB)


def case(plane_strain=False, L=None, variant="cad"):
    L = L or loads()
    t = T_SLAB
    # the CAD runs held rotation with a node ON the pivot bore, whose dofs the cylindrical hold had already turned into
    # radial: rotation was free (huge rigid turn, stresses unaffected: equilibrium 0.5 %). The variant holds it off the bore.
    stab = ([PS[0], PS[1] + 1.5, t / 2], "x") if variant == "cad" else ([-200.6, 4.6, t / 2], "x")
    fix = [fe.fix(fe.cyl([PS[0], PS[1], 0.0], [0, 0, 1], 1.5, tol=0.02), "x", cyl=[[PS[0], PS[1], 0.0], [0, 0, 1]]),
           fe.stabilize(stab[0], stab[1], label="tangential stabilizer"),
           fe.fix(fe.plane("z", 0.0), "z")]
    if plane_strain:
        fix.append(fe.fix(fe.plane("z", t), "z"))
    if variant == "cheek_m":
        # -y cheek: the same sleeve load per mm as the centre plate (centre 189, cheek 185 N/mm at this state: the
        # larger), reacted at the pivot and by the lock pin alone (its own inertia, the nose dowel and the axle not
        # credited: the tooth sees the same load either way)
        hc = HOLLOW_CHEEK
        Fs = L["F_sleeve_slab"]
        T_s = (hc[0] - PS[0]) * Fs[1] - (hc[1] - PS[1]) * Fs[0]
        phi = math.atan2(LOCK[1] - PS[1], LOCK[0] - PS[0])
        Rl = math.hypot(LOCK[0] - PS[0], LOCK[1] - PS[1])
        Fl = (-T_s / Rl * -math.sin(phi), -T_s / Rl * math.cos(phi))
        ld = [fe.bearing(fe.cyl([hc[0], hc[1], 0.0], [0, 0, 1], 3.30, tol=0.02), [*Fs, 0.0]),
              fe.bearing(fe.cyl([LOCK[0], LOCK[1], 0.0], [0, 0, 1], 0.75, tol=0.02), [*Fl, 0.0])]
    else:
        ld = [fe.bearing(fe.cyl([HOLLOW[0], HOLLOW[1], 0.0], [0, 0, 1], 3.30, tol=0.02), [*L["F_sleeve_slab"], 0.0]),
              fe.bearing(fe.cyl([LOCK[0], LOCK[1], 0.0], [0, 0, 1], 0.75, tol=0.02), [*L["F_lock_slab"], 0.0]),
              fe.rot_inertia([PS[0], PS[1], 0.0], [0, 0, 1], L["T_dAlembert_slab"])]
    peak = [{"box": [[-199.2, 12.5, -1], [-192.4, 21.0, 1]]}, {"box": [[-199.2, 10.0, -1], [-197.2, 12.5, 1]]},
            {"box": [[-193.8, 10.0, -1], [-192.4, 12.5, 1]]}]
    geo = {"py": "docs.sear_chk.tooth_fe:centre_slab", "cache_tag": "cad_1216_v2"}
    if variant != "cad":
        geo["args"] = {"variant": variant}
        geo["cache_tag"] = "cad_1216_v3"
    return dict(name="searchk_centre_" + ("pstrain" if plane_strain else "pstress") + ("" if variant == "cad" else "_" + variant),
                geometry=geo,
                material={"E": 210000.0, "nu": 0.30, "Sy": 655.0}, h=0.2,
                refine=[dict(at=[HOLLOW[0], HOLLOW[1], t / 2], r=4.6, h=0.12),
                        dict(at=[LIG[0], LIG[1], t / 2], r=0.4, h=0.04)],
                fix=fix, loads=ld, peak_in=peak, allowable=655.0)


def main():
    where = "local" if "--where" in sys.argv and sys.argv[sys.argv.index("--where") + 1] == "local" else "winder"
    L = loads()
    print("loads per slab", json.dumps({k: (list(map(lambda v: round(v, 3), v)) if isinstance(v, tuple) else round(v, 3))
                                        for k, v in L.items()}), flush=True)
    out = {"variants": {"cad": "as drawn", "full_tooth": "option T1: CAD plate + TRIG-STOPS2's tooth outline, inside "
                        "corners closed at R0.75 (area %.3f mm2 vs %.3f)" % (profile("full_tooth").area, profile("cad").area)},
           "_labels": "geometry measured (CAD profile); loads simulated (ring law, CAD outline) / assumed (split, "
                      "cosine law); stresses simulated (CalculiX, tools/fe)", "state": STATE, "slab_mm": T_SLAB,
           "loads": {k: (list(v) if isinstance(v, tuple) else v) for k, v in L.items()}, "runs": {}}
    import numpy as np
    for ps, var in ((False, "cad"), (True, "cad"), (False, "full_tooth"), (False, "cheek_m")):
        c = case(ps, L, var)
        r = fe.solve(c, where=where)
        f = r.fields()
        X, vm = np.asarray(f["nodes"]), np.asarray(f["vm"])
        d = np.hypot(X[:, 0] - LIG[0], X[:, 1] - LIG[1])
        near = d < 0.35
        i = int(np.argmax(np.where(near, vm, -1)))
        St = np.asarray(f["stress"])
        m = np.zeros(len(X), bool)
        for b in c["peak_in"]:
            (x0, y0, _), (x1, y1, _) = b["box"]
            m |= (X[:, 0] >= x0) & (X[:, 0] <= x1) & (X[:, 1] >= y0) & (X[:, 1] <= y1)
        # the lock-pin hole edge carries a bearing singularity (a cosine load on a rigid ring of nodes): the tooth is read
        # 1.3 mm or more from the pin centre (the pin's own stresses are hand-checked in options_scaling)
        m &= np.hypot(X[:, 0] - LOCK[0], X[:, 1] - LOCK[1]) > 1.3
        M = np.zeros((len(St), 3, 3))
        for a, (i_, j_) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2))):
            M[:, i_, j_] = M[:, j_, i_] = St[:, a]
        ev = np.linalg.eigvalsh(M)
        it = int(np.argmax(np.where(m, ev[:, 2], -1e9)))
        ic = int(np.argmin(np.where(m, ev[:, 0], 1e9)))
        out["runs"].setdefault(c["name"], {})
        iv = int(np.argmax(np.where(m, vm, -1.0)))
        out["runs"][c["name"]].update({"tooth_peak_vm_MPa": float(vm[iv]), "tooth_peak_vm_at": X[iv].tolist(),
                                       "tooth_peak_principals_MPa": [float(ev[iv, 2]), float(ev[iv, 0])],
                                       "tooth_max_tension_MPa": float(ev[it, 2]), "tooth_max_tension_at": X[it].tolist(),
                                       "tooth_vm_at_max_tension_MPa": float(vm[it]),
                                       "tooth_min_principal_MPa": float(ev[ic, 0]), "tooth_min_principal_at": X[ic].tolist(),
                                       "ligament_max_principal_MPa": float(ev[i, 2])})
        out["runs"][c["name"]].update({"key": r["key"], "peak_vm_MPa": r.peak_vm, "peak_at": r.peak_at,
                                  "converged": r.converged, "convergence": r["convergence"],
                                  "reaction_audit": r.reaction_audit, "warnings": r.warnings,
                                  "ligament_max_vm_MPa": float(vm[i]), "ligament_at": X[i].tolist(),
                                  "body_max_vm_MPa": float(vm.max()), "body_max_at": X[int(np.argmax(vm))].tolist()})
        print(c["name"], "peak", r.peak_vm, r.peak_at, "lig", round(float(vm[i]), 1), flush=True)
    (HERE / "tooth_fe.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
