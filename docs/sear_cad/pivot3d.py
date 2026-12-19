"""SEAR-7075D: converged 3D CalculiX FE of the sear's pivot bore (row S12) in 7075-T6, today's sear and the design.

Why: SEAR-7075C left S12 "at the line" (456-463 MPa against the 460 minimum), a scaled bound from SEAR-7075B's
FE-TRIG value on the CAD-D2 sear; its 2D bore-load estimate gave 321 MPa. S12 is a 3D effect (the pin bends between the
frame plates and presses the bore edges), so this builds today's sear in 3D:
  - body 0: the three 7075 plates from SEAR-CHK's CAD read-back of Sear.SLDPRT as SEAR-BUSH saved it
    (docs/sear_chk/cad_profiles.json; centre plate |y| <= 3.5, cheeks 3.51..5.25), joined only by the Ø1.5 lock pin
    (fused, pressed) with a 0.01 mm gap between plates, as FE-TRIG did;
  - body 1: the Ø3 hardened pivot pin, in frictionless contact with all three bores (zero clearance), held by the frame
    plates over |y| >= Y_SUP (rigid hold over 2.0 mm, assumed; Y_SUP 5.5 is the plate face, 6.0 the sensitivity case
    "plate hole edge crushed / chamfered 0.5 mm");
  - body 2: the Ø3 nose dowel in the cheeks (tied), loaded between the cheeks (|y| <= 3.2, the 6.625 nut);
  - body 3: the Ø2 axle in the cheeks (tied), loaded between them by the bush (|y| <= 3.0).
Loads: SEAR-7075C's 600 N mu 0.30 latch set (N_ns 1012.4, N_st 427.7, friction rebalanced about the pivot), part pose.
Read: S12 = max von Mises in the bore wall (ring 1.5..1.65) of each plate, interior (|y| 3.70..5.05 cheeks, |y| <= 3.30
centre, as FE-TRIG's S12 mask) and at the plate-face edges (listed separately: sharp-edge contact, not judged as S12).
Two densities (h_bore 0.16 and 0.08 at the bore band).

Variant "design": the drawn SEAR-7075D sear (see docs/handoffs/SEAR-7075D.md): plates unchanged in outline, the pivot
bore edges broken 0.2 x 45 deg on every plate face (CH), and the pin held from 5.5 as today.

    python docs/sear_cad/pivot3d.py              -> docs/sear_cad/pivot3d.json   (Winder; checkpoint in scratch/)

SEAR-CAD A4 (copy of SEAR-7075D's script, that file untouched): the axle at v -1.00 (design_point.py); the latch loads
re-derived at v -1.00 / latch 5.49 from the latch twin's nominal 600 N mu 0.30 row (N_ns 1090.0, N_st 471.3 N, contact
normals of the latched frame turned into the part pose by the latched sear angle 5.315 deg); S12's mask follows the
face (|y| 3.70 .. face - 0.2, face = 5.25 + boss); bore play c: the pin drawn Ø(3 - c) touching the bore on the loaded
side (its centre moved c/2 against the pivot reaction).
Labels: geometry measured (CAD read-back), loads simulated (latch twin), stresses simulated (CalculiX C3D10).
"""
import gc
import os
import json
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
sys.path.insert(0, str(HERE))
import design_point as DP  # noqa: E402
# Session 3: S12 stays solved at the session-1 point v -1.00 (pivot reaction 1319 N at 600 N) as the bounding case for
# the design point v -0.85 (1281 N, -2.9 %, direction within 1.8 deg, hand on the twin rows): the cache keys are kept.
AXLE = tuple(float(c) for c in (DP.B2 + DP.V_G1 * DP.D_LINE))
A_LATCHED_TWIN = 5.315          # latched sear angle of the twin's nominal 600 N mu 0.30 row (latch_cad nom)


def _to_part(v, deg=A_LATCHED_TWIN):
    """A latched-frame direction into the part pose: the twin's sear angle d is a B rotation by -d; undo it."""
    c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([c * v[0] - s_ * v[1], s_ * v[0] + c * v[1]])


FN_NS, FN_ST = (-0.0904, 0.9959), (0.9718, -0.2358)
N_NS_600, N_ST_600 = 1090.0, 471.3
TAG_SFX, CACHE_TAG = "", "searcad_p3d_half_v100"
if os.environ.get("SEARCAD_P3D_AT") == "dp":
    # session 3: the design point itself (v -0.85 / rest -1.30), the twin's nominal 600 N mu 0.30 row there
    # (latch_cad nom: N_ns 1067.3, N_st 446.1 N, latched sear 4.489 deg, normals of the latched frame)
    AXLE, A_LATCHED_TWIN = tuple(float(c) for c in (DP.B2 + DP.V_S3 * DP.D_LINE)), 4.489   # session 5: pinned to v -0.85 (DP.V moved to -0.52)
    FN_NS, FN_ST = (-0.0801, 0.9968), (0.9704, -0.2415)
    N_NS_600, N_ST_600 = 1067.3, 446.1
    TAG_SFX, CACHE_TAG = "_v85", "searcad_p3d_half_v085"
N_NS_XZ = _to_part(np.array(FN_NS) / np.hypot(*FN_NS), A_LATCHED_TWIN)
T_NS_XZ = np.array([N_NS_XZ[1], -N_NS_XZ[0]])
N_ST_XZ = _to_part(np.array(FN_ST) / np.hypot(*FN_ST), A_LATCHED_TWIN)
GAP = 0.01
E_AL, NU_AL = 71700.0, 0.33
E_ST, NU_ST = 210000.0, 0.30
CKPT = ROOT / "scratch" / "searcad_pivot3d_ckpt.json"
OUT = HERE / "pivot3d.json"


def _plate(occ, pts, y0, t):
    p = [occ.addPoint(x, y0, z) for x, z in pts]
    ln = [occ.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
    f = occ.addPlaneSurface([occ.addCurveLoop(ln)])
    return [e for e in occ.extrude([(2, f)], 0.0, t, 0.0) if e[0] == 3]


def pin_centre(play):
    F_ns, F_st = latch_loads()
    F = F_ns + F_st
    u = F / np.linalg.norm(F)
    return (PS[0] - u[0] * play / 2, PS[1] - u[1] * play / 2)


def geo(gmsh, variant="today", chamfer=0.0, play=0.0, geo_rev=1):
    """Half model y >= 0 (symmetry plane y = 0): half the centre plate, the +y cheek, half of each pin."""
    from shapely.geometry import Polygon
    occ = gmsh.model.occ
    prof = json.loads((ROOT / "docs" / "sear_chk" / "cad_profiles.json").read_text())["plates"]

    def poly(k):
        return Polygon(prof[k]["exterior"]).simplify(0.005, preserve_topology=True)

    def coords(g):
        g = max(getattr(g, "geoms", [g]), key=lambda q: q.area).simplify(0.005, preserve_topology=True)
        return list(g.exterior.coords)[:-1]
    boss_h, boss_r = 0.15, 3.0
    if variant.startswith("d7"):                 # session 3: the spec's first S12 fallback, boss Ø7 (faced height as named)
        boss_r, variant = 3.5, variant[2:]
    if variant.endswith("boss12"):               # the boss at its lower limit (drawn 0.15 -0.03)
        boss_h, variant = 0.12, variant[:-2]
    boss = variant.endswith("boss")              # Ø6.0 x 0.15 boss on each outer cheek face round the bore
    if boss:
        variant = variant[:-4]
    gap = 0.0 if variant == "mono" else GAP
    pc, pk = poly("centre"), poly("cheek_p")
    if variant == "mono" and geo_rev >= 3:
        # geo_rev 3: geo_rev 2 left the two outlines 0.06-0.3 um apart over the 19 mm where they coincide (a seam of
        # near-coincident faces at y 3.5: one node row at 500-1117 MPa, an artefact); the centre outline is snapped
        # onto the cheek's (0.01 mm), the thin wedges cut exactly, and neither outline is simplified again
        from shapely.ops import snap
        pc = snap(pc, pk, 0.01).buffer(0)
        raw_dc = pc.difference(pk)
        pc = max(getattr(g := pc.difference(raw_dc.difference(raw_dc.buffer(-0.1, 16).buffer(0.1, 16))), "geoms", [g]),
                 key=lambda q: q.area)

        def coords(g):   # noqa: F811
            g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
            return list(g.exterior.coords)[:-1]
    elif variant == "mono" and geo_rev >= 2:
        # geo_rev 2 (session 4): the raw outlines (they fuse correctly, 512 mm3 before the holes), with only the thin
        # acute wedges of the centre-only area (e.g. the bush cut-out tip B(-198.2, 1.8)) trimmed off the centre plate
        raw_dc = pc.difference(pk)
        pc = pc.difference(raw_dc.difference(raw_dc.buffer(-0.1, 16).buffer(0.1, 16)).buffer(0.002)).buffer(0)
    elif variant == "mono":
        # one block: the step between the two outlines keeps only the parts wider than 0.2 mm (the acute wedges
        # where the outlines part, e.g. at the bush cut-out tip B(-198.2, 1.8), are dropped: a few hundredths of mm2
        # far from the bore); the common part is shared exactly
        com = pc.intersection(pk)
        dc = pc.difference(pk).buffer(-0.1, 16).buffer(0.1, 16)
        dk = pk.difference(pc).buffer(-0.1, 16).buffer(0.1, 16)
        pc, pk = com.union(dc).buffer(0), com.union(dk).buffer(0)
    # geo_rev 2 (session 4): OCC's fuse of these cleaned outlines, face-touching at y 3.5, kept only the cheek (sear
    # 216 mm3 instead of ~459; every geo_rev 1 mono run is void); the cheek starting 0.0001 inside the centre plate
    # fuses correctly (511 mm3 before the holes)
    centre = _plate(occ, coords(pc), 0.0, 3.5)
    cp = _plate(occ, coords(pk), 3.5 + gap, 1.75 - gap)
    lock = [(3, occ.addCylinder(LOCK[0], 0.0, LOCK[1], 0.0, 5.25, 0.0, 0.75))]
    extra = [(3, occ.addCylinder(PS[0], 5.25 - 0.01, PS[1], 0.0, boss_h + 0.01, 0.0, boss_r))] if boss else []
    plates, _ = occ.fuse(centre, cp + lock + extra)
    cut = [(3, occ.addCylinder(PS[0], -1.0, PS[1], 0.0, 8.0, 0.0, 1.5)),
           (3, occ.addCylinder(NOSE[0], -1.0, NOSE[1], 0.0, 8.0, 0.0, 1.5)),
           (3, occ.addCylinder(AXLE[0], -1.0, AXLE[1], 0.0, 8.0, 0.0, 1.0))]
    if chamfer > 0:
        for y0, s_ in (((5.25, -1),) if variant == "mono" else ((3.5, -1), (3.5 + GAP, 1), (5.25, -1))):
            cut.append((3, occ.addCone(PS[0], y0 - s_ * 0.001, PS[1], 0.0, s_ * (chamfer + 0.002), 0.0,
                                       1.5 + chamfer + 0.001, 1.5 - 0.001)))
    sear, _ = occ.cut(plates, cut)
    pc_ = pin_centre(play)
    occ.addCylinder(pc_[0], 0.0, pc_[1], 0.0, 7.5, 0.0, 1.5 - play / 2)  # body 1 pivot pin (half)
    occ.addCylinder(NOSE[0], 0.0, NOSE[1], 0.0, 5.25, 0.0, 1.5)         # body 2 nose dowel (half)
    occ.addCylinder(AXLE[0], 0.0, AXLE[1], 0.0, 5.25, 0.0, 1.0)         # body 3 axle (half)
    occ.synchronize()


def latch_loads():
    r_ns, r_st = np.subtract(NOSE, PS), np.subtract(AXLE, PS)
    F_st = -N_ST_600 * N_ST_XZ
    M_st = r_st[0] * F_st[1] - r_st[1] * F_st[0]
    m_n = r_ns[0] * N_NS_XZ[1] - r_ns[1] * N_NS_XZ[0]
    m_t = r_ns[0] * T_NS_XZ[1] - r_ns[1] * T_NS_XZ[0]
    T_ns = -(N_NS_600 * m_n + M_st) / m_t
    return N_NS_600 * N_NS_XZ + T_ns * T_NS_XZ, F_st


def case(variant, h_bore, y_sup=5.5, chamfer=0.0, h_peak=None, play=0.0):
    """Half model: half the latch loads, symmetry plane y = 0 on every body, bore refined in the cheek band (where
    S12 sits) and coarser in the centre plate, optional ball h_peak at S12's coarse peak (PEAK_AT)."""
    sx, sz = PS
    F_ns, F_st = latch_loads()
    F_ns, F_st = 0.5 * F_ns, 0.5 * F_st
    cyl = lambda c, r, y0, y1, b, tol=0.05: {**fe.cyl([c[0], 0.0, c[1]], [0, 1, 0], r, tol=tol),
                                             "box": [[c[0] - 2, y0, c[1] - 2], [c[0] + 2, y1, c[1] + 2]], "body": b}
    ties = []
    for (c, r, b) in ((NOSE, 1.5, 2), (AXLE, 1.0, 3)):
        for nz in (-1.0, 1.0):
            ties.append(fe.tie({**cyl(c, r, 3.52, 5.25, b, 0.12), "normal": [0, 0, nz], "centroid": True},
                               {**cyl(c, r, 3.52, 5.25, 0, 0.12), "normal": [0, 0, nz], "centroid": True}))
    pc_ = pin_centre(play)
    rp = 1.5 - play / 2
    contacts = [fe.contact(cyl(pc_, rp, 0.0, 5.45 if "boss" in variant else 5.3, 1), {**fe.cyl([sx, 0, sz], [0, 1, 0], 1.5, tol=0.05), "body": 0},
                           mu=0.0, k=3.0 * E_ST)]
    sup = [cyl(pc_, rp, y_sup, y_sup + 2.0, 1)]
    fields = [f"Min(1.2, {h_bore} + 0.8*Max(0, Abs(Sqrt((x+{abs(sx):.4f})^2 + (z-{sz:.4f})^2) - 1.5) - 0.05"
              f" + Max(0, Abs(y)-5.6) + {0.6 if variant == 'today' else 0.15}*Max(0, 3.3-Abs(y))))"]
    refine = []
    if h_peak:
        refine.append(dict(at=PEAK_AT[variant], r=0.6, h=h_peak))
    tag = f"{variant}_half_h{int(round(h_bore * 1000)):03d}" + (f"_p{int(round(h_peak * 1000)):03d}" if h_peak else "") +         f"_y{int(round(y_sup * 10))}" + (f"_c{int(round(play * 1000)):03d}" if play else "") + TAG_SFX +         (f"_g{GEO_REV_MONO}" if "mono" in variant else "")
    return dict(
        name=f"searcad_pivot3d_{tag}",
        geometry={"py": "docs.sear_cad.pivot3d:geo", "args": {"variant": variant, "chamfer": chamfer, "play": play,
                                                              **({"geo_rev": GEO_REV_MONO} if "mono" in variant else {})},
                  "cache_tag": CACHE_TAG},
        material=[{"name": "7075_T6", "E": E_AL, "nu": NU_AL, "Sy": 460.0},
                  {"name": "pin", "E": E_ST, "nu": NU_ST, "Sy": 1200.0},
                  {"name": "dowel", "E": E_ST, "nu": NU_ST, "Sy": 1200.0},
                  {"name": "axle", "E": E_ST, "nu": NU_ST, "Sy": 1000.0}],
        h=1.2, curvature=7, fields=fields, refine=refine,
        fix=[fe.fix(sup, "xyz"), fe.fix(fe.plane("y", 0.0), "y"),
             fe.stabilize([-203.2, 4.4, 1.0], "x", body=0, label="sear spin")],
        loads=[fe.bearing(cyl(NOSE, 1.5, 0.0, 3.2, 2), [float(F_ns[0]), 0.0, float(F_ns[1])]),
               fe.bearing(cyl(AXLE, 1.0, 0.0, 3.0, 3), [float(F_st[0]), 0.0, float(F_st[1])])],
        contacts=contacts, ties=ties,
        peak_in={"box": [[sx - 1.8, 0.0, sz - 1.8], [sx + 1.8, 5.3, sz + 1.8]], "body": 0},
        allowable=[460.0, 1200.0, 1200.0, 1000.0], converge=False), tag




def post(r, face=5.25):
    f = r.fields()
    X, vm, S = np.asarray(f["nodes"]), np.asarray(f["vm"]), np.asarray(f["stress"], float)
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    rr = np.hypot(X[:, 0] - PS[0], X[:, 2] - PS[1])
    ay = np.abs(X[:, 1])
    ring = (nb == 0) & (rr <= 1.65) & (rr >= 1.49)

    def mx(m):
        if not m.any():
            return None
        i = int(np.argmax(np.where(m, vm, -1.0)))
        s = S[i]
        T = np.array([[s[0], s[3], s[5]], [s[3], s[1], s[4]], [s[5], s[4], s[2]]])
        return {"vm_MPa": round(float(vm[i]), 1), "at_B": [round(float(v), 3) for v in X[i]],
                "p1_MPa": round(float(np.linalg.eigvalsh(T)[-1]), 1)}
    U = np.asarray(f["disp"], float)
    out = {"key": r["key"], "n_nodes": int(len(X)),
           "S12_cheek_interior": mx(ring & (ay >= 3.70) & (ay <= 5.05)),
           "S12_face_mask": mx(ring & (ay >= 3.70) & (ay <= face - 0.2)),
           "face_y": face,
           "S12_cheek_interior_0p4": mx(ring & (ay >= 3.70) & (ay <= 4.85)),
           "S12_boss_interior": mx(ring & (ay > 5.05) & (ay <= 5.20)),
           "S12_centre_interior": mx(ring & (ay <= 3.30)),
           "ring_vm_max_by_y": {f"{y0:.1f}": round(float(vm[ring & (ay >= y0) & (ay < y0 + 0.1)].max()), 1)
                                for y0 in np.arange(3.0, 5.45, 0.1) if (ring & (ay >= y0) & (ay < y0 + 0.1)).any()},
           "bore_cheek_face_edges": mx(ring & (((ay > 3.505) & (ay < 3.70)) | (ay > 5.05))),
           "bore_centre_face_edges": mx(ring & (ay > 3.30) & (ay <= 3.505)),
           "sear_max": mx(nb == 0), "pin_max_mid": mx((nb == 1) & (ay <= 5.0)),
           "pin_defl_mid_minus_sup_um": None,
           "reaction_audit": {k: r.reaction_audit.get(k) for k in ("applied_mag_N", "total_reaction_mag_N",
                                                                   "equilibrium_ok", "equilibrium_error_pct")},
           "stabilizers_N": {k: round(float(v.get("mag_N", 0)), 2) for k, v in r.reaction_audit.get("per_fix", {}).items()
                             if v.get("stabilizer")},
           "warnings": [str(w)[:200] for w in (r.warnings or [])]}
    pm = (nb == 1) & (ay <= 0.5) & (np.abs(rr) < 0.2)
    ps = (nb == 1) & (np.abs(ay - 6.5) < 0.5) & (np.abs(rr) < 0.2)
    if pm.any() and ps.any():
        out["pin_defl_mid_minus_sup_um"] = [round(1000 * float(v), 2) for v in (U[pm].mean(0) - U[ps].mean(0))]
    # load share per plate: bore contact reaction is not exported per plate; use the mean contact pressure if present
    if "cpress" in f and f["cpress"] is not None:
        cp = np.asarray(f["cpress"], float)
        if cp.shape[0] == len(X):
            for tag, m in (("cheek_p", ring & (X[:, 1] > 3.5)), ("centre", ring & (ay <= 3.5)),
                           ("cheek_m", ring & (X[:, 1] < -3.5))):
                out[f"cpress_max_{tag}_MPa"] = round(float(cp[m].max()), 1) if m.any() else None
    del f, X, vm, S, U
    gc.collect()
    return out


PEAK_AT = {"today": [-194.22, 5.04, 8.71], "mono": [-194.22, 5.04, 8.71], "monoboss": [-194.16, 5.04, 8.79],
           "todayboss": [-194.16, 5.04, 8.79], "todayboss12": [-194.16, 5.04, 8.79],
           "d7todayboss12": [-194.16, 5.04, 8.79], "monoboss12": [-194.16, 5.04, 8.79],
           "d7monoboss12": [-194.16, 5.04, 8.79]}   # coarse S12 peaks (h 0.24 runs)
JOBS_7075D = [("today", 0.24, 5.5, 0.0, None), ("mono", 0.24, 5.5, 0.2, None), ("today", 0.24, 5.5, 0.0, 0.12),
        ("mono", 0.24, 5.5, 0.2, 0.12), ("monoboss", 0.24, 5.5, 0.0, None), ("todayboss", 0.24, 5.5, 0.0, None),
        ("todayboss", 0.24, 5.5, 0.0, 0.12), ("monoboss", 0.24, 5.5, 0.0, 0.12),
        # continuation 1: the boss at its lower limit 0.12 (rigid hold from the plate face 5.5), and the 0.15 boss
        # with the hold starting 0.5 mm further out (plate-hole edge chamfered / crushed, hole clearance: the
        # compliant-hold proxy, as FE-TRIG's Y_SUP 6.0 sensitivity case)
        ("todayboss12", 0.24, 5.5, 0.0, 0.12), ("todayboss", 0.24, 6.0, 0.0, 0.12)]
# SEAR-CAD A4 (v -1.00 loads): the design (boss 0.15), the stacked run (boss 0.12, hold from y 6.0, bore play 0.008 and
# 0.015), the one-piece hub with bosses refined (comparison); (variant, h_bore, y_sup, chamfer, h_peak, play)
JOBS = [("todayboss", 0.24, 5.5, 0.0, 0.12, 0.0), ("todayboss12", 0.24, 6.0, 0.0, 0.12, 0.008),
        ("todayboss12", 0.24, 6.0, 0.0, 0.12, 0.015), ("monoboss", 0.24, 5.5, 0.0, 0.12, 0.0),
        # session 3: the stacked c008 run read 462.2 > 460 at the v -1.00 loads: the spec's first fallback, boss Ø7
        ("d7todayboss12", 0.24, 6.0, 0.0, 0.12, 0.015),
        # session 4: the spec's next fallback, the two-half sear split at y 0: each half one 7075 piece (half the centre
        # plate and its cheek, 5.25 thick, no 0.01 plate gap), the halves meeting at y 0 (in this half model the y 0
        # symmetry plane is that joint: frictionless, assumed closed, the halves clamped by the pins and the frame slot);
        # Ø6 and Ø7 bosses, stacked (boss 0.12, hold from 6.0, play 0.015); run with SEARCAD_P3D_AT=dp
        ("monoboss12", 0.24, 6.0, 0.0, 0.12, 0.015), ("d7monoboss12", 0.24, 6.0, 0.0, 0.12, 0.015),
        # second density of the two-half stacked run (bore band 0.16, ball 0.06 at the peak)
        ("monoboss12", 0.16, 6.0, 0.0, 0.06, 0.015)]


GEO_REV_MONO = int(os.environ.get("SEARCAD_P3D_GEO", "3"))   # 2 reproduces the session-4 _g2 runs (seam artefact)


def face_of(variant):
    return 5.25 + (0.12 if variant.endswith("boss12") else 0.15 if variant.endswith("boss") else 0.0)


def main():
    where = "local" if "--local" in sys.argv else "winder"
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    res = json.loads(OUT.read_text()) if OUT.is_file() else {}
    res["_labels"] = ("geometry measured (SEAR-CHK CAD read-back of today's Sear.SLDPRT); loads simulated (600 N mu 0.30 "
                      "latch set, SEAR-7075C); stresses simulated (CalculiX C3D10, frictionless pin contact, tools/fe); "
                      "pin hold by the frame plates assumed rigid over 2 mm from Y_SUP")
    F_ns, F_st = latch_loads()
    res["loads_N"] = {"F_ns_xz": [round(float(v), 2) for v in F_ns], "F_st_xz": [round(float(v), 2) for v in F_st],
                      "pivot_reaction_mag": round(float(np.hypot(*(F_ns + F_st))), 1)}
    res.setdefault("runs", {})
    todo = []
    for variant, h, ys, ch, hp, pl in JOBS:
        c, tag = case(variant, h, ys, ch, hp, pl)
        if only and tag not in only:
            continue
        todo.append((tag, c, face_of(variant)))
    for tag, c, face in todo:
        r = fe.checkpoint_solve(CKPT, tag, c, where=where, post_fn=lambda q, f=face: post(q, f), timeout_s=3600.0)
        res["runs"][tag] = r["checkpoint_post"]
        print(tag, json.dumps({k: res["runs"][tag].get(k) for k in ("n_nodes", "S12_face_mask", "S12_cheek_interior",
                                                                       "S12_centre_interior", "bore_cheek_face_edges")}),
              flush=True)
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        del r
        gc.collect()


def repost():
    """Recompute post() for every run from the FE cache (no solve)."""
    res = json.loads(OUT.read_text())
    only = [a for a in sys.argv[2:] if not a.startswith("--")]   # session 5: optional tag filter
    for tag, run in res["runs"].items():
        if only and tag not in only:
            continue
        r = fe.load(run["key"])
        keep = {k: run[k] for k in ("u_rel_600_mm",) if k in run}
        res["runs"][tag] = {**post(r, run.get("face_y", 5.25)), **keep}
        print(tag, res["runs"][tag]["S12_cheek_interior"], res["runs"][tag]["S12_cheek_interior_0p4"],
              res["runs"][tag]["ring_vm_max_by_y"], flush=True)
        del r
        gc.collect()
    OUT.write_text(json.dumps(res, indent=1) + chr(10), encoding="utf-8", newline=chr(10))


def disp():
    """Add each run's nose-dowel and axle displacement relative to the pivot pin (frame B x, z, mm; mean over the pin
    lengths inside the cheeks, |y| 3.6..5.2, and the pin's length in the bores) from the cached results."""
    res = json.loads(OUT.read_text())
    only = [a for a in sys.argv[2:] if not a.startswith("--")]   # session 5: optional tag filter
    for tag, run in res["runs"].items():
        if only and tag not in only:
            continue
        r = fe.load(run["key"])
        f = r.fields()
        X, U = np.asarray(f["nodes"]), np.asarray(f["disp"], float)
        nb = np.zeros(len(X), int)
        nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
        ay = np.abs(X[:, 1])
        m = lambda b, lo, hi: U[(nb == b) & (ay >= lo) & (ay <= hi)][:, [0, 2]].mean(axis=0)
        pin = m(1, 0.0, 5.25)
        run["u_rel_600_mm"] = {"nose_dowel": [round(float(v), 5) for v in m(2, 3.6, 5.2) - pin],
                               "axle": [round(float(v), 5) for v in m(3, 3.6, 5.2) - pin],
                               "nose_dowel_mid": [round(float(v), 5) for v in m(2, 0.0, 3.2) - pin],
                               "axle_mid": [round(float(v), 5) for v in m(3, 0.0, 3.0) - pin],
                               "pin_in_bores_abs": [round(float(v), 5) for v in pin]}
        print(tag, run["u_rel_600_mm"], flush=True)
        del r, f, X, U
        gc.collect()
    OUT.write_text(json.dumps(res, indent=1) + chr(10), encoding="utf-8", newline=chr(10))


def disp_7075d(key="2a07ceb715c63708", tag="s7075d_todayboss_half_h240_p120_y55"):
    """A6's p3d compliance before this task's own runs land: SEAR-7075D's cached design run (boss 0.15, refined; its
    v -0.52 axle and its 1012.4 / 427.7 N load set) read from the FE cache (no solve), displacements as disp()."""
    res = json.loads(OUT.read_text()) if OUT.is_file() else {"runs": {}}
    r = fe.load(key)
    f = r.fields()
    X, U = np.asarray(f["nodes"]), np.asarray(f["disp"], float)
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    ay = np.abs(X[:, 1])
    m = lambda b, lo, hi: U[(nb == b) & (ay >= lo) & (ay <= hi)][:, [0, 2]].mean(axis=0)
    pin = m(1, 0.0, 5.25)
    res.setdefault("runs", {})[tag] = {"key": key, "source": "SEAR-7075D cache (v -0.52 axle, 1012.4 / 427.7 N)",
                                       "u_rel_600_mm": {"nose_dowel": [round(float(v), 5) for v in m(2, 3.6, 5.2) - pin],
                                                        "axle": [round(float(v), 5) for v in m(3, 3.6, 5.2) - pin]}}
    print(tag, res["runs"][tag])
    OUT.write_text(json.dumps(res, indent=1) + chr(10), encoding="utf-8", newline=chr(10))


if __name__ == "__main__":
    if "disp_7075d" in sys.argv:
        disp_7075d()
    elif "disp" in sys.argv:
        disp()
    elif "repost" in sys.argv:
        repost()
    else:
        main()
