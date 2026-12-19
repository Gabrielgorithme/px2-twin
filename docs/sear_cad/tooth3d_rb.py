"""SEAR-CAD session 11, Part C: the option-zero tooth model of tooth3d_s10.py re-run on the sear AS SAVED in Gabriel's
CAD after his 12-19 approval (read-back), instead of session 10's two simplifications:

  1. the Ø1.5 lock pin at its NEW place (SEAR-CHK option A, "Cut-LockPin optionA": 2.51 / 2.98 mm from the pivot,
     B(-197.9427, 6.6101)); session 10's model still had the old hole B(-199.47, 11.06) (wall 0.12 to the lobe step);
  2. the centre layer's 0.19 mm step proud of the cheek on the tooth's inner flank KEPT as drawn, sharp (session 10
     filled the cheek layer to the centre's line there); the stress near it is read separately ("step" reads, nodes
     within 0.6 mm of the proud strips, y 3.0-4.0).
  3. the nose-side layer step (the centre layer cut back under the cheek round the nut, a re-entrant edge at y 3.5):
     the first run with it sharp (SEARCAD_RB_STEP_R=0, key 7cd701b2c7f11bd2, tooth3d_rb_sharp.json) is singular there
     (884.7 MPa at h 0.034, +19.4 %, not converged). The default run softens that edge with a small corner fill (see
     geo(): a conservative stand-in for the cutter's corner radius; OCC fillet fails on these edge chains).

Same loads, holds, material and state as tooth3d_s10.py (600 N, stiffest sleeve 143.5 MPa, F 1411.5 N; linear, so every
number scales per newton of stop force). Extra reads from the same run: the pivot bore (the S12 row under the stop
loads, owed since session 10) and the lock-pin hole edge. The mesh is refined at the bore too.

    python docs/sear_cad/tooth3d_rb.py        -> docs/sear_cad/tooth3d_rb.json
Labels: geometry measured (CAD as saved, read-back of the feature sizes); loads simulated (ring law) and assumed
(split, cosine law, inertia shares); stresses simulated (CalculiX C3D10 via tools/fe, adaptive two-density at the peak).
"""
import gc
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools import fe  # noqa: E402
from docs.sear_cad import tooth3d_s10 as T  # noqa: E402

PS, NOSE, AXLE = T.PS, T.NOSE, T.AXLE
LOCK_A = (PS[0] - 2.51, PS[1] - 2.98)            # "LockPin optionA sketch" (D: 2.51 / 2.98 mm from the pivot)
STRIP = __import__('os').environ.get('SEARCAD_RB_STRIP', 'fill')   # 'fill' (session 10's one contour) or 'keep' (0.19 ledge)
STEP_R = float(__import__('os').environ.get('SEARCAD_RB_STEP_R', '0.25'))   # 0 = sharp (first run)
CKPT = ROOT / "scratch" / "searcad_tooth3d_rb_ckpt.json"
N_ARC = int(__import__('os').environ.get('SEARCAD_RB_NARC', '8'))     # facets on the quarter circle (kink 90/N_ARC deg)
OUT = HERE / ("tooth3d_rb.json" if (STEP_R == 0.25 and N_ARC == 8) else f"tooth3d_rb_R{STEP_R}_n{N_ARC}.json")


def profiles():
    """Cheek layer: the cheek outline alone. Centre layer: as tooth3d_s10's cleaned centre, plus the centre material
    that stands proud of the cheek inside the tooth box (the 0.19 mm step, as drawn)."""
    from shapely.geometry import Polygon, box
    prof = json.loads((ROOT / "docs" / "sear_chk" / "cad_profiles.json").read_text())["plates"]
    pk = Polygon(prof["cheek_m"]["exterior"]).buffer(0)
    pc = Polygon(prof["centre"]["exterior"]).buffer(0)
    if STRIP == "fill":                                # the 0.19 mm ledge filled: cheek layer to the centre's line in
        pk = pk.union(pc.difference(pk).intersection(box(*T.TOOTH_BOX))).buffer(0)   # the tooth box (tooth3d_s10)
    pk = max(getattr(pk, "geoms", [pk]), key=lambda q: q.area).simplify(0.004, preserve_topology=True)
    gap = pk.difference(pc).buffer(-0.02, 4).buffer(0.02, 4)
    pcl = pk.difference(gap).buffer(0)
    pcl = max(getattr(pcl, "geoms", [pcl]), key=lambda q: q.area).simplify(0.004, preserve_topology=True)
    pcl = pcl.intersection(pk).buffer(0)
    pcl = max(getattr(pcl, "geoms", [pcl]), key=lambda q: q.area)
    proud = pc.intersection(box(*T.TOOTH_BOX)).difference(pk).buffer(0)
    proud = [g for g in getattr(proud, "geoms", [proud]) if g.area > 0.01]   # the two real strips (0.55 / 0.06 mm2)
    from shapely.ops import unary_union
    proud = unary_union(proud)
    step = pcl.union(proud).buffer(0)                  # proud's edge on the cheek side IS the cheek's edge: no simplify
    step = max(getattr(step, "geoms", [step]), key=lambda q: q.area)
    return step, pk, proud


NOSE_STEP_AT = (-193.65, 14.59)                  # the sharp-step peak of the first rb run (7cd701b2c7f11bd2)


def nose_chain(pc, pk):
    """The centre layer's wall under the cheek overhang on the nose side (round the nut): the run of centre-outline
    vertices on the boundary of the cheek-proud region that holds NOSE_STEP_AT, with the junction vertex at each end."""
    from shapely.geometry import Point
    cut = pk.difference(pc)
    reg = [g for g in getattr(cut, "geoms", [cut]) if g.distance(Point(*NOSE_STEP_AT)) < 0.05][0]
    co = list(pc.exterior.coords)[:-1]
    n = len(co)
    on = [reg.exterior.distance(Point(q)) < 1e-6 and pk.exterior.distance(Point(q)) > 1e-6 for q in co]
    start = [i for i in range(n) if on[i] and not on[(i - 1) % n]][0]
    chain, i = [co[(start - 1) % n]], start
    while on[i]:
        chain.append(co[i])
        i = (i + 1) % n
    chain.append(co[i])
    return chain


def geo(gmsh):
    occ = gmsh.model.occ
    pc, pk, proud = profiles()

    def plate(poly, y0, t):
        pts = list(poly.exterior.coords)[:-1]
        p = [occ.addPoint(x, y0, z) for x, z in pts]
        ln = [occ.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
        f = occ.addPlaneSurface([occ.addCurveLoop(ln)])
        return [e for e in occ.extrude([(2, f)], 0.0, t, 0.0) if e[0] == 3]
    centre = plate(pc, 0.0, 3.5)
    mode = __import__("os").environ.get("SEARCAD_RB_MODE", "loft")
    if STEP_R > 0 and mode == "loft":                  # butt joint at y 3.5 (the loft meets the cheek's underside)
        parts = centre + plate(pk, 3.5, 1.75) + nose_fillet_loft(occ, pc, pk, STEP_R, n_arc=N_ARC)
    else:                                              # 0.1 um overlap, as tooth3d_s10 (robust fuse)
        parts = centre + plate(pk, 3.4999, 1.7501)
        if STEP_R > 0:
            parts = parts + nose_fillet_prisms(occ, pc, pk, STEP_R)
    body, _ = occ.fuse(parts[:1], parts[1:])
    cut = [(3, occ.addCylinder(PS[0], -1.0, PS[1], 0.0, 8.0, 0.0, 1.5)),
           (3, occ.addCylinder(NOSE[0], -1.0, NOSE[1], 0.0, 8.0, 0.0, 1.5)),
           (3, occ.addCylinder(AXLE[0], -1.0, AXLE[1], 0.0, 8.0, 0.0, 1.0)),
           (3, occ.addCylinder(LOCK_A[0], -1.0, LOCK_A[1], 0.0, 8.0, 0.0, 0.75))]
    occ.cut(body, cut)
    occ.synchronize()


def nose_fillet_loft(occ, pc, pk, r, n_arc=8):
    """R r at the nose-side layer step as mitred, faceted lofts: at every vertex of the centre layer's wall under the
    cheek overhang (exact chain, no simplify, so the fill's wall face lies exactly on the centre wall) a section in the
    mitre plane: the corner (0, 3.5), the wall point (0, 3.5 - r) and n_arc + 1 points on the quarter circle centred
    (r, 3.5 - r) up to (r, 3.5) on the cheek's underside (offsets s measured square to each segment). Neighbouring lofts
    share their section exactly; facets kink by 90/n_arc deg. Only the longest run of segments where the overhang is at
    least r gets the fillet (the chain's ends stay as drawn, far from the peak)."""
    from shapely.geometry import Point
    ch = [np.array(q) for q in nose_chain(pc, pk)]
    inner = pk.buffer(-0.02)
    nrm, ok = [], []
    for k in range(len(ch) - 1):
        t = ch[k + 1] - ch[k]
        t = t / np.linalg.norm(t)
        nn = np.array([-t[1], t[0]])
        if pc.contains(Point(*(0.5 * (ch[k] + ch[k + 1]) + 0.01 * nn))):
            nn = -nn
        nrm.append(nn)
        ok.append(inner.contains(Point(*(ch[k] + r * nn))) and inner.contains(Point(*(ch[k + 1] + r * nn))))
    runs, cur = [], []
    for k, g in enumerate(ok):
        if g:
            cur.append(k)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    run = max(runs, key=len)
    sec2d = [(0.0, 3.5), (0.0, 3.5 - r)] + [(r - r * np.cos(f), 3.5 - r + r * np.sin(f))
                                             for f in np.linspace(0.0, np.pi / 2, n_arc + 1)[1:]]

    def section(k, first, last):
        if first:
            m, sc = nrm[k], 1.0
        elif last:
            m, sc = nrm[k - 1], 1.0
        else:
            m = nrm[k - 1] + nrm[k]
            m = m / np.linalg.norm(m)
            sc = 1.0 / float(np.dot(m, nrm[k]))
        pts = [occ.addPoint(float((ch[k] + sv * sc * m)[0]), yv, float((ch[k] + sv * sc * m)[1])) for sv, yv in sec2d]
        ln = [occ.addLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
        return occ.addWire(ln, checkClosed=True)
    out = []
    v0, v1 = run[0], run[-1] + 1
    for k in range(v0, v1):
        w0 = section(k, k == v0, False)
        w1 = section(k + 1, False, k + 1 == v1)
        out += [x for x in occ.addThruSections([w0, w1], makeSolid=True, makeRuled=True) if x[0] == 3]
    print("nose step fillet (loft) R", r, "segments", len(out), "of", len(ch) - 1, flush=True)
    return out


def nose_fillet_prisms(occ, pc, pk, STEP_R):
    """Earlier variant (SEARCAD_RB_MODE=prisms): see the module note; singular where the fill meets the faces."""
    def plate(poly, y0, t):
        pts = list(poly.exterior.coords)[:-1]
        p = [occ.addPoint(x, y0, z) for x, z in pts]
        ln = [occ.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
        f = occ.addPlaneSurface([occ.addCurveLoop(ln)])
        return [e for e in occ.extrude([(2, f)], 0.0, t, 0.0) if e[0] == 3]
    # R STEP_R at the nose-side layer step (the cutter's corner radius): one straight fillet prism per wall segment
    # of the centre layer's wall under the cheek overhang, overlapping its neighbours by e at the kinks and the two
    # layers by o (no coincident faces), fused with the layers in one boolean. Segments where the overhang is
    # narrower than r (the chain's ends, far from the peak) get none. (OCC fillet on these edge chains fails.)
    from shapely.geometry import Point
    from shapely.geometry import LineString
    r, e, o = STEP_R, float(__import__("os").environ.get("SEARCAD_RB_E", "0.02")), float(__import__("os").environ.get("SEARCAD_RB_O", "0.05"))
    ch = list(LineString(nose_chain(pc, pk)).simplify(0.003).coords)   # no micro-segments (<= 3 um off the wall)
    inner = pk.buffer(-0.02)
    prisms = []
    for k in range(len(ch) - 1):
        p0, p1 = np.array(ch[k]), np.array(ch[k + 1])
        L = float(np.linalg.norm(p1 - p0))
        if L < 1e-6:
            continue
        t = (p1 - p0) / L
        nrm = np.array([-t[1], t[0]])
        if pc.contains(Point(*(0.5 * (p0 + p1) + 0.01 * nrm))):
            nrm = -nrm
        if not (inner.contains(Point(*(p0 + r * nrm))) and inner.contains(Point(*(p1 + r * nrm)))):
            continue                               # overhang narrower than r here (chain ends): no fillet
        q0 = p0 - e * t

        def P3(s_, y_):
            q = q0 + s_ * nrm
            return occ.addPoint(float(q[0]), y_, float(q[1]))
        # cross-section: the corner minus a quarter circle R r whose centre is shifted o into both layers. With
        # o 0.05 the fill reaches 0.05 mm along each face and meets it at ~37 deg: much less material than a true
        # R r, so this is a CONSERVATIVE stand-in for the cutter radius (a true tangent R r, o 0.01-0.03, crashes
        # gmsh's optimizer: "Failed to reach critical value ... ScaledJac"; checked with scratch/s11/meshtest.py)
        A, B = P3(-o, 3.5 + o), P3(r - o, 3.5 + o)
        Cc, O = P3(-o, 3.5 + o - r), P3(r - o, 3.5 + o - r)
        f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(A, B), occ.addCircleArc(B, O, Cc), occ.addLine(Cc, A)])])
        d = (L + 2 * e) * t
        prisms += [x for x in occ.extrude([(2, f)], float(d[0]), 0.0, float(d[1])) if x[0] == 3]
    print("nose step fillet (prisms) R", r, "segments", len(prisms), flush=True)
    return prisms


def loads():
    """tooth3d_s10.loads() with the lock pin at option A (the remainder torque over the new radius)."""
    old = T.LOCK
    T.LOCK = LOCK_A
    try:
        return T.loads()
    finally:
        T.LOCK = old


def case():
    L = loads()
    c, _ = T.case("cad", L)
    c["name"] = "searcad_tooth3d_rb"
    c["geometry"] = {"py": "docs.sear_cad.tooth3d_rb:geo", "args": {}, "cache_tag": f"rb_v5_R{STEP_R}_{STRIP}_" + ("" if N_ARC == 8 else f"n{N_ARC}_") + __import__("os").environ.get("SEARCAD_RB_MODE", "loft") + "_1vol"}
    cy = lambda cc, r, y0, y1, tol=0.03: {**fe.cyl([cc[0], 0.0, cc[1]], [0, 1, 0], r, tol=tol),
                                          "box": [[cc[0] - r - 0.5, y0 - 0.01, cc[1] - r - 0.5], [cc[0] + r + 0.5, y1 + 0.01, cc[1] + r + 0.5]]}
    c["loads"][-1] = fe.bearing(cy(LOCK_A, 0.75, 0.0, 5.25), [float(L["F_lock"][0]), 0.0, float(L["F_lock"][1])])
    c["refine"] = c["refine"] + [dict(at=[PS[0], 2.6, PS[1]], r=2.2, h=0.4),
                                 dict(at=[LOCK_A[0], 2.6, LOCK_A[1]], r=1.4, h=0.45)]
    return c, L


def post(r):
    f = r.fields()
    X, vm, S = np.asarray(f["nodes"]), np.asarray(f["vm"]), np.asarray(f["stress"], float)
    M = np.zeros((len(S), 3, 3))
    for a, (i_, j_) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2))):
        M[:, i_, j_] = M[:, j_, i_] = S[:, a]
    ev = np.linalg.eigvalsh(M)
    rp = np.hypot(X[:, 0] - PS[0], X[:, 2] - PS[1])
    rl = np.hypot(X[:, 0] - LOCK_A[0], X[:, 2] - LOCK_A[1])
    tooth = (X[:, 0] >= -199.2) & (X[:, 0] <= -192.3) & (X[:, 2] >= 10.0) & (X[:, 2] <= 21.0) & (rl > 1.3) & (rp > 2.6)
    bore = rp <= 2.6
    bore_in = bore & (X[:, 1] >= 0.3)                 # away from the split-face hold's edge (two holds meet at y 0)
    lock = rl <= 1.3
    from shapely.geometry import Point
    _, _, proud = profiles()
    near = proud.buffer(0.6)
    step = np.array([near.contains(Point(x, z)) for x, _, z in X]) & (X[:, 1] >= 3.0) & (X[:, 1] <= 4.0)

    def at(mask, arr):
        i = int(np.argmax(np.where(mask, arr, -1e9)))
        return round(float(arr[i]), 1), [round(float(v), 3) for v in X[i]]
    out = {"key": r["key"], "n_nodes": int(len(X)), "peak_vm_case_MPa": r.peak_vm, "peak_at_case": r.peak_at,
           "converged": r.converged, "convergence": r.get("convergence"), "warnings": r.warnings,
           "reaction_audit": r.reaction_audit}
    for k, m in (("tooth", tooth), ("bore", bore), ("bore_off_split_edge", bore_in), ("lock_hole", lock), ("step", step)):
        out[f"{k}_vm_MPa"], out[f"{k}_vm_at"] = at(m, vm)
        out[f"{k}_max_tension_MPa"], out[f"{k}_max_tension_at"] = at(m, ev[:, 2])
    out["body_max_vm_MPa"], out["body_max_at"] = at(np.ones(len(X), bool), vm)
    del f, X, vm, S, M, ev
    gc.collect()
    return out


def main():
    c, L = case()
    print("loads", json.dumps({k: (np.round(x, 2).tolist() if isinstance(x, list) else round(x, 4) if isinstance(x, float) else x)
                               for k, x in L.items()}), flush=True)
    r = fe.checkpoint_solve(CKPT, f"rb_R{STEP_R}_{STRIP}" + ("" if N_ARC == 8 else f"_n{N_ARC}"), c, where="winder", post_fn=post, timeout_s=3600.0)
    p = r.get("checkpoint_post") or post(r)
    F = T.F_TOTAL
    p["per_N_of_total_stop_force"] = {k: round(p[f"{k}_vm_MPa"] / F, 4) for k in ("tooth", "bore", "bore_off_split_edge", "lock_hole", "step")}
    p["per_N_tooth_tension"] = round(p["tooth_max_tension_MPa"] / F, 4)
    out = {"_labels": "geometry measured (CAD as saved 12-19); loads simulated (ring law, R2 law at the 7075 energy) and "
                      "assumed (split, cosine bearing, inertia shares); stresses simulated (CalculiX C3D10, tools/fe adaptive)",
           "state": T.STATE, "F_total_N": F, "lock_pin": LOCK_A, "step_fillet_R": STEP_R, "ledge": STRIP, "loads": L, **p,
           "session10_same_state": {"tooth_vm_MPa": 657.2, "per_N": 0.4656, "bore_vm_MPa_coarse": 451.4,
                                    "lock_old_hole_vm_MPa": 413.6}}
    OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: p[k] for k in p if k.endswith("_MPa") or k.startswith("per_N") or k == "converged"}), flush=True)


if __name__ == "__main__":
    main()
