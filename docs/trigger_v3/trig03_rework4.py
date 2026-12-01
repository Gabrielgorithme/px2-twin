"""TRIG-03 rework 4 (audit TRIG-03.3 F1-F4; SUP 2026-12-01 18:40, Gabriel request SUP-1796142134): nut catch
insert A6 = Gabriel's option A (1.0 / 0.35 / 0.65) GROUND from stock bought hardened; nothing milled or heat treated in
the insert. Reliefs in the 7075: filed floor reliefs in front of the step face and the inboard wall, a filed 45 deg
chamfer on the step's top inboard edge. The insert's only radius is the rebate root = the dressed wheel corner.

What it computes (loads `simulated`; every stress an `assumed` hand calc; nothing validated):
  1. Shoulder bearing flat with the heel bond line b (D12 0.05 +- 0.03) over the accepted step band (DTI reading
     0.35-0.37, true 0.34-0.38), the fit rebate - step d 0..0.02, the 7075 chamfer c 0.02-0.05, the insert's
     shoulder-bottom edge e 0..0.02 and the root radius r 0.03-0.10:
        flat = min(h - c - b - e, h + d - r - e)
     (7075 face top h - c; insert face from b + e up to where its root radius starts, b + rebate - r). Cases where
     the root radius would foul the chamfer, c < r - (b + d), cannot occur in a built part: the dry fit (b = 0)
     lifts the heel by r - c - d, so a 0.02 feeler entering under the heel rejects r - c - d > 0.02, and the
     bonded line b >= 0.02 then clears. With clearance, flat = h - c - b - e. Checked on the generator's polygons with the insert lifted.
  2. Beam on the bond-line foundation (trig03_tip_root.py's Winkler model) on the generator's true section and gaps,
     N_ns swept over the contact path; unit load solved once and scaled (linear). Tip 0.65 nominal, 0.61 (the
     spec's minimum: DTI 0.37 + fit 0.02) and 0.60 (DTI read 0.01 high).
  3. Axial drag: 1D shear-lag bar, shoulder spring 0..1e6 N/mm; bond-intact share at the root, and bond lost (all
     of the drag).
  4. Rebate root (ground, radius r >= 0.03 by the witness check): back fibre peak =
     Kt(r) [N/(W t) + 6 M/(W t^2)] at the same load row; M sagging from (2), N from (3), t the tip at the root. The
     friction acts at the face, so its eccentricity relieves the back fibre: not taken (conservative). Kt = the
     stepped-bar chart fit trig03_tip_root.kt_root (the shape is a shoulder fillet); the Inglis sharp-notch bound
     1 + 2 sqrt(h / r) is reported beside it. Allowables: static 600 N <= Sut/2; fatigue 517 N, R = 0, infinite life,
     GROUND surface (Shigley ka 1.58 Sut^-0.085), Goodman. Sut 2000 (HRC ~56-58) assumed; Sut 1700 (HRC ~50, spring
     steel class) as sensitivity.
  5. Unnotched maximum anywhere on the insert with the axial term: back fibre + drag/(W t_min) everywhere
     (conservative, as rework 3); and section by section with the friction couple in the beam (bend_friction: the
     drag acts at the face and is reacted at the shoulder line or by the back's bond, so the insert carries a
     couple), the axial force between the root and the contact, both drag directions, both bond states, z_R
     0.70-0.95. The root nominal in (4) takes the larger moment, without or with the couple. A crude bound (couple
     1.5 drag/(W t) added on the face everywhere between root and contact) is reported beside it.
  6. R9c bond alone on the generated bonded surfaces at N_ns 956.0 (legacy true runs), 983.8 (TRIG-12 run maximum,
     SUP-1796138230) and 985.3 (TRIG-12 envelope, SUP 14:55); 517 N at 823.8 and 847.7.

    python docs/trigger_v3/trig03_rework4.py            (a few minutes)
Writes docs/trigger_v3/trig03_rework4_tables.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import trig03_tip_root as TR  # noqa: E402  (same constants, Winkler modulus, Kt functions)

W_BOND = (6.6, 6.5, 6.4)
W_BEAR = (6.6, 6.5, 6.4)
E_ST, NU_A = 210e3, 0.38
N_NS = {517: 823.8, 600: 956.0}          # simulated, mu 0.30, legacy true runs (audit TRIG-03.3: merged 817.9 / 949.2)
N_NS_RUNMAX = {517: 847.7, 600: 983.8}   # simulated, TRIG-12 run maximum (SUP-1796138230)
N_NS_T12 = 985.3                         # simulated, 600 N mu 0.30, TRIG-12 envelope (SUP 14:55)
MU = 0.30
LIMIT_BEAR, LIMIT_BOND = 250.0, 10.0
SUT = 2000.0
B_BAND = (0.02, 0.05, 0.08)              # heel bond line, D12
H_TRUE = (0.34, 0.35, 0.36, 0.37, 0.38)  # DTI reading 0.35-0.37 accepted, one 0.01 graduation either way
FIT = (0.0, 0.02)                        # rebate - step after the dry fit (0.02 feeler)
C_CH = (0.02, 0.035, 0.05)               # 7075 step-top chamfer, filed, seen beside a 0.05 feeler
E_HEEL = (0.0, 0.01, 0.02)               # insert shoulder-bottom edge as ground, burr stoned off the faces
R_ROOT = (0.03, 0.04, 0.05, 0.06, 0.08, 0.10)  # dressed wheel corner; >= 0.03 by the witness check, target 0.03-0.06
Z_R = (0.70, 0.95)                       # depth below the face of the shoulder reaction's line (bearing band)
LINES = TR.LINES
CASES = ("drawn", "no_wedge", "soft3")
PARAMS = "docs/trigger_v3/trig03_optA6_params.json"
LOADS = np.arange(-0.015, 1.345 + 1e-9, 0.01)


def allowables(sut):
    se = 700.0 * 1.58 * sut ** -0.085 * 0.814
    return {"Sut": sut, "static_600": sut / 2.0, "fatigue_517_ground": round(2.0 / (1.0 / se + 1.0 / sut), 1)}


def _G_a(e_gpa):
    return e_gpa * 1e3 / (2 * (1 + NU_A))


def build(params):
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text(encoding="utf-8"))
    p = {**G.DEFAULTS, **cand["parameters"], **params}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    return G, p, L, nut, feats


def frame(L, p):
    N, C, d = L["N"], L["C_ns"], L["d_ns"]
    t = np.array([-d[1], d[0]])
    t = t if np.dot(t, C - N) > 0 else -t          # + = outboard (toward the catch edge)
    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(C - N)) - 0.05
    return N, C, d, t, out_len


def sections(params, n=1461):
    """Insert thickness t(s) and the gap from its back to the 7075 below (None = no 7075 below), from the
    generated polygons (nominal, drawn seated)."""
    from shapely.geometry import LineString
    G, p, L, nut, feats = build(params)
    blade = L["_nut_blade"]
    body = nut.difference(blade)
    N, C, d, t, out_len = frame(L, p)
    s_in = p["ns_blade_len_in_mm"]
    s = np.linspace(-s_in, out_len, n)
    th = np.zeros_like(s)
    gap = np.full_like(s, np.nan)
    sub = np.zeros_like(s)
    for i, si in enumerate(s):
        q = C + t * si
        x = LineString([q + d * 0.5, q - d * 3.0]).intersection(blade)
        segs = [x] if x.geom_type == "LineString" else [g for g in getattr(x, "geoms", []) if g.geom_type == "LineString"]
        segs = [g for g in segs if g.length > 1e-6]
        if not segs:
            continue
        # face-side segment: the one nearest the face
        seg = min(segs, key=lambda g: float(np.dot(np.asarray(g.coords[0]) - q, -d)))
        a0, a1 = np.asarray(seg.coords[0]), np.asarray(seg.coords[-1])
        z0, z1 = sorted([float(np.dot(a0 - q, -d)), float(np.dot(a1 - q, -d))])
        th[i] = z1 - max(z0, 0.0)
        qb = q - d * (z1 + 1e-4)
        y = LineString([qb, qb - d * 10.0]).intersection(body)
        ys = [y] if y.geom_type == "LineString" else [g for g in getattr(y, "geoms", []) if g.geom_type == "LineString"]
        ys = [g for g in ys if g.length > 1e-6]
        if ys:
            zz = [min(float(np.dot(np.asarray(c) - qb, -d)) for c in g.coords) for g in ys]
            k = int(np.argmin(zz))
            gap[i] = zz[k] + 1e-4
            sub[i] = ys[k].length
    step = p["ns_blade_end_step"]
    s_sh = out_len - step["len_mm"]
    return {"G": G, "p": p, "L": L, "nut": nut, "feats": feats, "s": s, "th": th, "gap": gap, "sub": sub,
            "s_sh": s_sh, "out_len": out_len, "s_in": s_in, "step": step, "tb": float(p["ns_blade_t_mm"])}


def line_of(g, line_deep, fit, case):
    """Bond line per node: deep line + fit under the tip + the drawn gap (reliefs)."""
    s = g["s"]
    tip = s >= g["s_sh"]
    gap = np.nan_to_num(g["gap"], nan=np.inf)
    line = line_deep + np.where(tip, fit, 0.0) + gap
    sup = np.isfinite(line) & (gap < 0.25)
    if case == "soft3":
        line = line * 3.0
    if case == "no_wedge":
        sup = sup & ~((s > 0.0) & (g["sub"] < 0.35))
    return np.where(sup, line, np.inf), sup


def bend(g, P, loads, E_a, line_deep, fit, case, th=None):
    """FD Euler-Bernoulli beam on a Winkler bond line (as trig03_tip_root.solve), section and line per node."""
    from scipy.linalg import cho_factor, cho_solve
    s = g["s"]
    h_ = s[1] - s[0]
    n = len(s)
    t = g["th"] if th is None else th
    EI = E_ST * TR.W * t ** 3 / 12.0
    line, sup = line_of(g, line_deep, fit, case)
    k = np.where(sup, TR._M(E_a) * TR.W / np.where(sup, line, 1.0), 0.0)
    D = np.zeros((n - 2, n))
    for i in range(1, n - 1):
        D[i - 1, i - 1:i + 2] = (1.0, -2.0, 1.0)
    D /= h_ * h_
    wts = np.r_[0.5, np.ones(n - 2), 0.5] * h_
    K = D.T @ (EI[1:-1, None] * h_ * D) + np.diag(k * wts)
    js = np.array([int(np.argmin(np.abs(s - sl))) for sl in loads])
    B = np.zeros((n, len(js)))
    B[js, np.arange(len(js))] = P
    Wd = cho_solve(cho_factor(K), B)
    R = (k * wts)[:, None] * Wd
    Fn = R - B
    cf = np.cumsum(Fn[::-1], axis=0)[::-1]
    cfs = np.cumsum((Fn * s[:, None])[::-1], axis=0)[::-1]
    M = np.vstack([cfs[1:] - s[:-1, None] * cf[1:], np.zeros((1, len(js)))])
    return M, t


def bend_friction(g, loads, E_a, line_deep, fit, case, th, z_R):
    """Sagging moment from a UNIT friction drag (outboard, at the face), on the same beam. The drag's line (the face)
    and its reaction's line differ, so the insert carries a clockwise couple. Two load cases (linear in the drag):
      lost:   bond lost; the drag goes to the shoulder face, reaction line z_R below the face. Couple t/2 at the
              contact (face to the tip axis) and z_R - t_tip/2 at the shoulder (tip axis to the reaction line).
      intact: bond intact; the drag is reacted by bond shear on the back, t below the face: couple t at the contact
              (all of it at the load point, a local upper bound of the shear-lag spread).
    Applied as a force pair on the two nodes either side (clockwise = outboard node pushed into the foundation).
    Drag inboard (creep in) = the same with the opposite sign: the caller takes both signs."""
    from scipy.linalg import cho_factor, cho_solve
    s = g["s"]
    h_ = s[1] - s[0]
    n = len(s)
    t = th
    EI = E_ST * TR.W * t ** 3 / 12.0
    line, sup = line_of(g, line_deep, fit, case)
    k = np.where(sup, TR._M(E_a) * TR.W / np.where(sup, line, 1.0), 0.0)
    D = np.zeros((n - 2, n))
    for i in range(1, n - 1):
        D[i - 1, i - 1:i + 2] = (1.0, -2.0, 1.0)
    D /= h_ * h_
    wts = np.r_[0.5, np.ones(n - 2), 0.5] * h_
    K = D.T @ (EI[1:-1, None] * h_ * D) + np.diag(k * wts)
    cho = cho_factor(K)
    js = np.array([int(np.argmin(np.abs(s - sl))) for sl in loads])
    i_sh = int(np.searchsorted(s, g["s_sh"]))
    t_tip = float(np.median(t[i_sh + 5:i_sh + 40]))
    out = {}
    for mode in ("lost", "intact"):
        B = np.zeros((n, len(js)))
        for c_, j in enumerate(js):
            C1 = (t[j] / 2.0) if mode == "lost" else t[j]
            B[j + 1, c_] += C1 / h_
            B[j, c_] -= C1 / h_
            if mode == "lost":
                C2 = z_R - t_tip / 2.0
                B[i_sh + 1, c_] += C2 / h_
                B[i_sh, c_] -= C2 / h_
        Wd = cho_solve(cho, B)
        R = (k * wts)[:, None] * Wd
        Fn = R - B
        cf = np.cumsum(Fn[::-1], axis=0)[::-1]
        cfs = np.cumsum((Fn * s[:, None])[::-1], axis=0)[::-1]
        out[mode] = np.vstack([cfs[1:] - s[:-1, None] * cf[1:], np.zeros((1, len(js)))])
    return out


def shear_lag(g, F, loads, E_a, line_deep, fit, K_sh, K_w, th=None, direction=+1):
    """Axial bar on the bond line's shear springs. direction +1 = drag outboard (release, creep out): the shoulder
    spring acts, the inboard wall is not credited; -1 = drag inboard (creep in): the inboard wall acts, the shoulder
    is not credited. Returns axial force N(s) (tension +) per load position, the bond shear (MPa) per node, the wall
    force."""
    from scipy.linalg import solve
    s = g["s"]
    h_ = s[1] - s[0]
    n = len(s)
    t = g["th"] if th is None else th
    EA = E_ST * TR.W * t
    line, sup = line_of(g, line_deep, fit, "drawn")
    ks = np.where(sup, _G_a(E_a) * TR.W / np.where(sup, line, 1.0), 0.0)        # N/mm per mm
    wts = np.r_[0.5, np.ones(n - 2), 0.5] * h_
    K = np.diag(ks * wts)
    EAm = 0.5 * (EA[1:] + EA[:-1]) / h_
    for i in range(n - 1):
        K[i, i] += EAm[i]
        K[i + 1, i + 1] += EAm[i]
        K[i, i + 1] -= EAm[i]
        K[i + 1, i] -= EAm[i]
    i_sh = int(np.searchsorted(s, g["s_sh"]))
    if direction > 0 and K_sh > 0:
        K[i_sh, i_sh] += K_sh
    if direction < 0 and K_w > 0:
        K[0, 0] += K_w
    js = np.array([int(np.argmin(np.abs(s - sl))) for sl in loads])
    B = np.zeros((n, len(js)))
    B[js, np.arange(len(js))] = F * direction
    U = solve(K, B, assume_a="sym")
    Nax = EAm[:, None] * (U[1:] - U[:-1]) * direction           # tension + (section inboard of an outboard drag)
    tau = (ks[:, None] * U) / TR.W * direction                   # MPa, bond shear per node
    wall = (K_sh * U[i_sh] if direction > 0 else K_w * U[0]) * direction
    return Nax, tau, wall, i_sh


def flat_table():
    """Analytic bearing flat over every band; worst admissible case per h, per b and overall."""
    rows = []
    for h in H_TRUE:
        for b in B_BAND:
            for d in FIT:
                for c in C_CH:
                    for e in E_HEEL:
                        for r in R_ROOT:
                            fouls = c < r - (b + d) - 1e-12
                            flat = min(h - c - b - e, h + d - r - e)
                            row = {"h": h, "b": b, "d": d, "c": c, "e": e, "r": r, "flat": round(flat, 4),
                                   "fouls_dry_fit_rejects": fouls}
                            for w in W_BEAR:
                                row[f"MPa_286.8_w{w}"] = round(MU * N_NS[600] / (w * flat), 1)
                                row[f"MPa_295.1_w{w}"] = round(MU * N_NS_RUNMAX[600] / (w * flat), 1)
                                row[f"MPa_295.6_w{w}"] = round(MU * N_NS_T12 / (w * flat), 1)
                                row[f"MPa_517_254.3_w{w}"] = round(MU * N_NS_RUNMAX[517] / (w * flat), 1)
                            rows.append(row)
    adm = [r for r in rows if not r["fouls_dry_fit_rejects"]]
    strip = lambda m: {k: m[k] for k in m if k != "fouls_dry_fit_rejects"}  # noqa: E731
    worst = min(adm, key=lambda r: r["flat"])
    by_h = {str(h): strip(min([r for r in adm if r["h"] == h], key=lambda r: r["flat"])) for h in H_TRUE}
    by_b = {str(b): strip(min([r for r in adm if r["b"] == b], key=lambda r: r["flat"])) for b in B_BAND}
    nominal = [r for r in rows if r["h"] == 0.35 and r["b"] == 0.05 and r["d"] == 0.0 and r["c"] == 0.05
               and r["e"] == 0.01 and r["r"] == 0.05][0]
    return {"n_cases": len(rows), "n_rejected_by_dry_fit": len(rows) - len(adm), "worst": strip(worst),
            "worst_by_h": by_h, "worst_by_b": by_b, "nominal": strip(nominal),
            "flat_needed_mm": {f"w{w}_{F}": round(F / (LIMIT_BEAR * w), 4) for w in W_BEAR for F in (286.8, 295.1, 295.6)}}


def flat_on_polygons(g, b, c_extra=0.0):
    """Bearing overlap measured on the generated outline: insert lifted by b toward the face; overlap of the 7075 just
    outboard of the step face and the insert just inboard of the shoulder, along the depth."""
    from shapely import affinity
    from shapely.geometry import LineString
    p, L = g["p"], g["L"]
    N, C, d, t, out_len = frame(L, p)
    blade = affinity.translate(L["_nut_blade"], *(d * b))
    body = g["nut"].difference(L["_nut_blade"])
    shp = L["_nut_step"]["shoulder_face_pt"]
    def zr(geom, s_off):
        q = shp + t * s_off
        x = LineString([q + d * 0.2, q - d * 2.0]).intersection(geom)
        segs = [x] if x.geom_type == "LineString" else [gg for gg in getattr(x, "geoms", []) if gg.geom_type == "LineString"]
        out = []
        for gg in segs:
            zz = sorted(float(np.dot(np.asarray(c) - C, -d)) for c in gg.coords)
            out.append((zz[0], zz[-1]))
        return out
    best = 0.0
    for e in (1e-4, 3e-4, 1e-3):                  # 1e-3: past slivers of the buffer round trips
        ins = zr(blade, -e)
        al = zr(body, +e)
        for a0, a1 in ins:
            for b0, b1 in al:
                best = max(best, min(a1, b1) - max(a0, b0))
    return best


def clearance_on_polygons(params, cases=((0.05, 0.02, 0.0), (0.05, 0.02, 0.02), (0.05, 0.05, 0.0), (0.05, 0.03, 0.02), (0.04, 0.03, 0.02),
                                         (0.08, 0.05, 0.03), (0.10, 0.05, 0.05), (0.10, 0.02, 0.02),
                                         (0.10, 0.04, 0.02), (0.08, 0.03, 0.02), (0.06, 0.02, 0.02))):
    """Overlap of the insert lifted by g with the 7075 step, for root radius r and chamfer c (generator polygons):
    checks the clearance rule c >= r - g used in flat_table (the root radius reaches r below the tip back
    along the shoulder face; the 7075 step face must start below it)."""
    import copy
    from shapely import affinity
    out = []
    for r, c, g_ in cases:
        pr = copy.deepcopy(params)
        pr["ns_blade_end_step"].update({"root_r_mm": r, "top_chamfer_mm": c})
        G, p, L, nut, feats = build(pr)
        N, C, d, t, out_len = frame(L, p)
        lifted = affinity.translate(L["_nut_blade"], *(d * g_))
        step = L["_nut_step"]["poly"]
        corner = L["_nut_step"]["shoulder_face_pt"] - d * (p["ns_blade_t_mm"] - p["ns_blade_end_step"]["h_mm"])
        from shapely.geometry import Point as _Pt
        pen = 0.0
        for q in lifted.exterior.coords:
            if np.linalg.norm(np.asarray(q) - corner) < 0.2 and step.contains(_Pt(q)):
                pen = max(pen, step.exterior.distance(_Pt(q)))
        Y = g_ + c
        pen_an = (r - math.sqrt(max(r * r - (r - Y) ** 2, 0.0))) if Y < r else 0.0
        ov_raw = lifted.intersection(step).area
        # the drawn shoulder face lies ON the step face (seated, no film); the fillet's buffer round trip moves it by
        # < 1e-3, which shows as a 0.3 mm long sliver of ~6e-4 thickness. Penetration deeper than 0.001 is the test.
        ov = lifted.intersection(L["_nut_step"]["poly"].buffer(-1e-3)).area
        out.append({"r": r, "c": c, "g": g_, "rule_margin_mm": round(c + g_ - r, 4), "rule_clears": bool(c >= r - g_ - 1e-12),
                    "overlap_deeper_than_0.001_mm2": float(f"{ov:.3g}"), "overlap_raw_mm2": float(f"{ov_raw:.3g}"),
                    "penetration_polygons_mm": round(pen, 4), "penetration_analytic_mm": round(pen_an, 4)})
    return out


def unit_solutions(g, th):
    """Beam moments and shear-lag axial force at the root per unit load, per foundation case (linear in the load)."""
    sols = []
    i_r = int(np.searchsorted(g["s"], g["s_sh"]))          # first node outboard of the shoulder = root section
    for case in CASES:
        for E_a, ln in LINES:
            for fit in FIT:
                M, t_ = bend(g, 1.0, LOADS, E_a, ln, fit, case, th=th)
                MF = {}
                for z_R in Z_R:
                    for mode, Mf in bend_friction(g, LOADS, E_a, ln, fit, case, th, z_R).items():
                        MF[(mode, z_R)] = Mf
                shares = []
                for K_sh in (0.0, 2e4, 1e5, 1e6):
                    Nax, tau, wall, i_sh = shear_lag(g, 1.0, LOADS, E_a, ln, fit, K_sh, 0.0, th=th)
                    shares.append(Nax[min(i_r, len(Nax) - 1)])
                sols.append({"case": case, "E_a": E_a, "line": ln, "fit": fit, "M": M, "t": t_, "MF": MF,
                             "share": np.max(np.vstack(shares), axis=0)})
    return sols, i_r


def root_and_tip(g, th, sols, i_r):
    t_r = float(np.median(th[i_r + 5:i_r + 40]))            # tip thickness just outboard of the root radius
    h_reb = g["tb"] - t_r
    res = {"t_root": round(t_r, 4), "rebate": round(h_reb, 4), "by_load": {}}
    loads = {"517": N_NS[517], "517_runmax": N_NS_RUNMAX[517], "600": N_NS[600], "600_runmax": N_NS_RUNMAX[600],
             "600_T12": N_NS_T12}
    tip = g["s"] >= g["s_sh"]
    for key, P in loads.items():
        drag = MU * P
        nom = {"bond_intact": 0.0, "bond_lost": 0.0}
        unn_back, unn_face, unn_face_bound, unn_back_sec, share_max, Mr = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        for so in sols:
            M = so["M"] * P
            Mroot = np.maximum(M[i_r], 0.0)
            for tag, Nax in (("bond_intact", so["share"] * drag), ("bond_lost", np.full(len(LOADS), drag))):
                v = Nax / (TR.W * t_r) + 6.0 * Mroot / (TR.W * t_r ** 2)
                nom[tag] = max(nom[tag], float(v.max()))
            tt = np.where(so["t"] >= 0.4, so["t"], np.inf)
            sig = M / (TR.W * tt[:, None] ** 2 / 6.0)
            tmin = float(so["t"][tip & (so["t"] >= 0.4)].min())
            unn_back = max(unn_back, float(sig.max()) + drag / (TR.W * tmin))
            # section by section: the drag (bond lost: all of it) is carried between the root and the contact point
            # only; on the face fibre add the bound 1.5 F/(W t) of the friction couple F t/2 (half the couple each
            # side of the point on a beam on an elastic foundation), taken over the whole carrying segment
            seg = (g["s"][:, None] >= g["s_sh"]) & (g["s"][:, None] <= LOADS[None, :] + 1e-9)
            ax = np.where(seg, drag / (TR.W * tt[:, None]), 0.0)
            unn_face_bound = max(unn_face_bound, float((ax - sig + 1.5 * ax).max()))
            # friction couple in the beam (both drag directions, both bond states, z_R band): fibre stresses with
            # the axial force between the root and the contact; the root nominal takes the larger moment
            for (mode, z_R), Mf in so["MF"].items():
                for sgn in (+1.0, -1.0):
                    Mt = M + sgn * drag * Mf
                    sg = Mt / (TR.W * tt[:, None] ** 2 / 6.0)
                    unn_face = max(unn_face, float((ax - sg).max()))
                    unn_back_sec = max(unn_back_sec, float((ax + sg).max()))
                    Mrc = np.maximum(Mt[i_r], 0.0)
                    Nax = so["share"] * drag if mode == "intact" else np.full(len(LOADS), drag)
                    v = Nax / (TR.W * t_r) + 6.0 * Mrc / (TR.W * t_r ** 2)
                    tag = "bond_intact" if mode == "intact" else "bond_lost"
                    nom[tag] = max(nom[tag], float(v.max()))
                    Mr = max(Mr, float(Mrc.max()))
            share_max = max(share_max, float(so["share"].max()))
            Mr = max(Mr, float(Mroot.max()))
        row = {"N_ns": P, "drag": round(drag, 1), "M_root_max": round(Mr, 2), "share_max": round(share_max, 3),
               "nominal_bond_intact": round(nom["bond_intact"], 1), "nominal_bond_lost": round(nom["bond_lost"], 1),
               "unnotched_back_plus_axial": round(unn_back, 1),
               "unnotched_back_plus_axial_by_section": round(unn_back_sec, 1),
               "unnotched_face_with_friction_couple": round(unn_face, 1),
               "unnotched_face_crude_couple_bound": round(unn_face_bound, 1)}
        for r in R_ROOT:
            kt, ki = TR.kt_root(g["tb"], h_reb, r), TR.kt_sharp_bound(h_reb, r)
            row[f"r{r}"] = {"Kt_chart": round(kt, 2), "Kt_inglis": round(ki, 2),
                            "peak_lost_chart": round(kt * nom["bond_lost"], 1),
                            "peak_intact_chart": round(kt * nom["bond_intact"], 1),
                            "peak_lost_inglis": round(ki * nom["bond_lost"], 1)}
        res["by_load"][key] = row
    return res


def main():
    out = {"provenance": ("N_ns simulated (legacy true runs 823.8/956.0; TRIG-12 run maximum 847.7/983.8; TRIG-12 "
                          "envelope 985.3); geometry from the generator (nominal, drawn seated); every stress an "
                          "assumed hand calc; insert steel grade and hardness assumed; nothing validated"),
           "allowables": {"Sut2000": allowables(2000.0), "Sut1700": allowables(1700.0), "R9b": LIMIT_BEAR,
                          "R9c": LIMIT_BOND}}
    print("allowables", out["allowables"])
    params = json.loads((ROOT / PARAMS).read_text(encoding="utf-8"))
    out["flat"] = flat_table()
    print("flat worst", out["flat"]["worst"])
    print("flat nominal", out["flat"]["nominal"])
    print("flat needed", out["flat"]["flat_needed_mm"])
    g = sections(params)
    out["flat_on_polygons"] = {f"b{b}": round(flat_on_polygons(g, b), 4) for b in (0.0, 0.02, 0.05, 0.08)}
    print("flat on polygons (drawn h 0.35, c 0.05, e 0.01, r 0.05):", out["flat_on_polygons"])
    out["clearance_on_polygons"] = clearance_on_polygons(params)
    print("clearance", out["clearance_on_polygons"])
    s, th, gap = g["s"], g["th"], g["gap"]
    out["geometry"] = {"s_sh": round(g["s_sh"], 4), "out_len": round(g["out_len"], 4),
                       "root_r_drawn": g["step"]["root_r_mm"], "chamfer_drawn": g["step"]["top_chamfer_mm"],
                       "relief_gap_max": round(float(np.nanmax(np.where(s < g["s_sh"], gap, np.nan))), 4),
                       "contact_path": [-0.015, 1.345], "root_to_contact_path_mm": round(-0.015 - g["s_sh"], 4)}
    print("geometry", out["geometry"])
    out["tip"] = {}
    for vk, dt in (("tip0.65", 0.0), ("tip0.61", 0.04), ("tip0.60", 0.05)):
        thv = np.where(s >= g["s_sh"], np.maximum(th - dt, 0.0), th)
        sols, i_r = unit_solutions(g, thv)
        out["tip"][vk] = root_and_tip(g, thv, sols, i_r)
        for k, v in out["tip"][vk]["by_load"].items():
            print(" ", vk, k, {kk: v[kk] for kk in ("nominal_bond_intact", "nominal_bond_lost", "share_max",
                                                    "unnotched_back_plus_axial", "unnotched_back_plus_axial_by_section",
                                                    "unnotched_face_with_friction_couple",
                                                    "unnotched_face_crude_couple_bound")},
                  "r0.03", v["r0.03"], "r0.05", v["r0.05"], flush=True)
    out["R9c"] = r9c(g)
    for k, v in out["R9c"].items():
        print("  R9c", k, v)
    (HERE / "trig03_rework4_tables.json").write_text(json.dumps(out, indent=1, default=float) + "\n",
                                                     encoding="utf-8", newline="\n")


def r9c(g):
    """Bond-alone average on the bonded surfaces parallel to the face (7075 within 0.25 of the back: milled floor,
    step top, floor reliefs at their thicker lines) and, as a second reading, the residual bond shear
    with the shoulder / inboard wall carrying their share (shear-lag, lower-bound wall stiffness)."""
    s, gap = g["s"], g["gap"]
    h_ = s[1] - s[0]
    sup = np.isfinite(gap) & (gap < 0.25)
    seated = np.isfinite(gap) & (gap < 0.005)
    L_all = float(sup.sum() * h_)
    L_seat = float(seated.sum() * h_)
    out = {"bonded_len_all_mm": round(L_all, 3), "bonded_len_seated_only_mm": round(L_seat, 3),
           "max_line_extra_mm": round(float(np.nanmax(np.where(sup, gap, np.nan))), 3)}
    for nm, P in (("600_legacy_956.0", 956.0), ("600_runmax_983.8", 983.8), ("600_T12_985.3", N_NS_T12),
                  ("517_823.8", 823.8), ("517_runmax_847.7", 847.7)):
        drag = MU * P
        out[f"bond_alone_{nm}"] = {f"w{w}": round(drag / (L_all * w), 2) for w in W_BOND}
    # residual with walls: wall spring = bearing through an epoxy film; lower bound film 0.10, E_a 2 GPa
    loads = np.arange(-0.015, 1.345 + 1e-9, 0.01)
    flat_min, wall_h = 0.20, 0.85 - 0.2
    res = {}
    for film, E_a_w in ((0.10, 2.0), (0.02, 3.0)):
        K_sh = E_a_w * 1e3 * TR.W * flat_min / film
        K_w = E_a_w * 1e3 * TR.W * wall_h / film
        worst = {"tau_peak": 0.0, "tau_avg": 0.0, "wall_share_min": 1.0}
        for E_a, ln in LINES:
            for fit in FIT:
                for direction in (+1, -1):
                    Nax, tau, wall, i_sh = shear_lag(g, MU * N_NS_T12, loads, E_a, ln, fit, K_sh, K_w, direction=direction)
                    worst["tau_peak"] = max(worst["tau_peak"], float(np.abs(tau).max()))
                    sup_ = np.abs(tau).sum(axis=0)
                    avg = (np.abs(tau) * h_).sum(axis=0) / L_all
                    worst["tau_avg"] = max(worst["tau_avg"], float(avg.max()))
                    worst["wall_share_min"] = min(worst["wall_share_min"], float((np.abs(wall) / (MU * N_NS_T12)).min()))
        res[f"film{film}_Ea{E_a_w}"] = {k: round(v, 3) for k, v in worst.items()}
        res[f"film{film}_Ea{E_a_w}"].update({"K_sh_N_per_mm": round(K_sh), "K_w_N_per_mm": round(K_w)})
    out["sensitivity_not_the_rule_elastic_shear_lag_T12_985.3"] = res
    return out


if __name__ == "__main__":
    main()
