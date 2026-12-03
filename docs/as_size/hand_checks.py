"""AS-SIZE: hand checks (and one 2.5D plate FE) of the parts nobody sized for after-shot and dry-fire loads.

Loads: BAL-04 (docs/ballistics/after_shot_pick.json), simulated, E 35 GPa; the E 40 column scales by 40/35 (assumed,
as BAL-04 does). Geometry: CAD reads cited per row. Methods and material allowables: assumed (hand formulas, typical
handbook values). Units mm, N, MPa.

    python docs/as_size/hand_checks.py   -> docs/as_size/hand_checks.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))

E40 = 40.0 / 35.0
# BAL-04 run maxima (BAL-03 lumped model), N. Ts per cable, axle = cam on its pin, clamp = tip assembly on the limbs
# (both limbs of one cam).
LOADS = {
    "154 gr": dict(Tp=679.0, Ts=1310.9, axle=1702.0, clamp=1407.1),
    "250 gr": dict(Tp=447.1, Ts=869.2, axle=1128.6, clamp=937.0),
    "400 gr": dict(Tp=270.2, Ts=547.8, axle=713.1, clamp=643.7),
    "dry fire EA 300": dict(Tp=858.4, Ts=1657.2, axle=2146.0, clamp=1774.8),
    "dry fire EA 1200": dict(Tp=1929.0, Ts=3690.0, axle=4785.0, clamp=3938.0),
}
# EA band of the dry fire (BAL-04 table, simulated): EA kN -> loads; used to state the largest EA a part takes
DRY_EA = {75.0: dict(Tp=359.0, Ts=708.0, axle=913.0, clamp=764.0), 300.0: LOADS["dry fire EA 300"],
          1200.0: LOADS["dry fire EA 1200"]}

SY = {"6061-T6": 276.0, "7075-T6": 503.0, "M6 10.9": 940.0, "M6 8.8": 640.0, "dowel ISO 8734 (hardened)": 1300.0,
      "alloy steel (CAD library)": 620.4}


def ea_for(key: str, limit: float) -> float | None:
    """Largest dry-fire EA (kN) whose load `key` stays <= limit: log-linear between BAL-04's band points (assumed)."""
    pts = sorted(DRY_EA.items())
    if limit >= pts[-1][1][key]:
        return pts[-1][0]
    for (e0, l0), (e1, l1) in zip(pts, pts[1:]):
        if l0[key] <= limit <= l1[key]:
            f = (limit - l0[key]) / (l1[key] - l0[key])
            return round(e0 * (e1 / e0) ** f, -1)
    return None


def rows_for(part, check, key, coef, allow, allow_name, tag, unit="MPa", note=""):
    """One row per load case: value = coef * load[key]."""
    out = []
    for case, L in LOADS.items():
        v = coef * L[key]
        out.append(dict(part=part, check=check, case=case, load_N=L[key], value=round(v, 1), unit=unit,
                        allowable=allow, allowable_basis=allow_name, margin=round(allow / v, 2),
                        margin_E40=round(allow / (v * E40), 2), passes=bool(v <= allow), tag=tag, note=note))
    lim = allow / coef
    return out, dict(part=part, check=check, load=key, limit_N=round(lim, 0), largest_dry_fire_EA_kN=ea_for(key, lim))


# ---------------------------------------------------------------------------------------------------------------
# 1. CableKnob, its M6 screw, the Tensioner ear (CAD: 2026-12-01_asbuilt.json strings.anchors.secondary.cable_posts;
#    2026-12-01_anchor_envelope.json carriers.Tensioner_ear_*; Tensioner mesh sections, this task)
KNOB = dict(groove_floor_r=6.0, pitch_r=7.5, cord_d=3.0, height=4.0, csk_d=12.6, hole_d=6.4, z_cable_above_ear=2.0)
M6 = dict(d3=4.773, As=20.1)  # minor diameter, stress area (ISO 261/898)
EAR = dict(t=5.1, z_mid_to_cable=20.0 - (12.9 + 18.0) / 2, slot_w=6.1, edge_dist_axis=7.45, chamfer=1.0,
           root_x=-197.0, knob=(-188.187, 27.677), root_y=(17.6, 32.8))


def cableknob_rows():
    rows, limits = [], []
    # (a) cable on the knob groove, rope-on-sheave bearing p = 2T / (D d) (single line wrapped; upper bound)
    c = 2.0 / (2 * KNOB["pitch_r"] * KNOB["cord_d"])
    r, l = rows_for("CableKnob", "cable bearing on the groove, p = 2T/(D d), D 15 pitch, d 3", "Ts", c, SY["6061-T6"],
                    "6061-T6 yield", "hand")
    rows += r; limits.append(l)
    # (b) knob bore on the screw head: projected half-cone (d_mean 9.5 x 3.1) + 0.9 mm bore (6.4 x 0.9), cone normal
    # at 45 deg, cos distribution (4/pi): all of Ts through the head (friction on the ear face neglected)
    a_proj = 0.5 * (12.6 + 6.4) * 3.1 + 6.4 * 0.9
    c = (1 / a_proj) / math.cos(math.radians(45)) * 4 / math.pi
    r, l = rows_for("CableKnob", "countersink bearing on the M6 head (projected 35.2 mm2, 45 deg cone, cos peak)", "Ts",
                    c, SY["6061-T6"], "6061-T6 yield", "hand")
    rows += r; limits.append(l)
    # (c) M6 at the ear face: clamped joint (preload >= the tipping force below), shear on the minor diameter, peak 4/3
    c = 4 / 3 / (math.pi / 4 * M6["d3"] ** 2)
    r, l = rows_for("M6x16 countersunk (ISO 10642, 10.9)", "shear at the ear face, minor dia 4.773, 4/3 peak (clamped)",
                    "Ts", c, 0.577 * SY["M6 10.9"], "10.9 shear yield 0.577 x 940", "hand",
                    note="needs preload >= Ts x 2.0 / 7.5 (knob tipping about its rim): 0.98 kN at EA 1200; a tightened M6 10.9 gives several kN")
    rows += r; limits.append(l)
    # (c') upper bound without preload: cantilever from the ear face, load at the head (arm 2.5)
    Z = math.pi * M6["d3"] ** 3 / 32
    A = math.pi / 4 * M6["d3"] ** 2
    c = math.sqrt((2.5 / Z) ** 2 + 3 * (4 / 3 / A) ** 2)
    r, l = rows_for("M6x16 countersunk (ISO 10642, 10.9)", "UPPER BOUND, no preload: cantilever arm 2.5 from the ear face, von Mises",
                    "Ts", c, SY["M6 10.9"], "10.9 yield 940", "hand")
    rows += r; limits.append(l)
    # (d) Tensioner slot end: shank bearing on the 5.1 ear, x1.5 for the uneven bearing through the thickness
    c = 1.5 / (6.0 * EAR["t"])
    r, l = rows_for("Tensioner (6061-T6 as drawn)", "slot-end bearing of the M6 shank, 6 x 5.1, x1.5 uneven", "Ts", c,
                    SY["6061-T6"], "6061-T6 yield", "hand")
    rows += r; limits.append(l)
    # (e) shear-out of the ligament in front of the knob (axis to ear outline 7.45 at z 15, slot end r 3.05, the
    # outline chamfers 1.0 x 45 taken off the thickness)
    lig = EAR["edge_dist_axis"] - EAR["slot_w"] / 2
    c = 1 / (2 * (EAR["t"] - EAR["chamfer"]) * lig)
    for mat in ("6061-T6", "7075-T6"):
        r, l = rows_for(f"Tensioner ({mat})", f"ligament shear-out, 2 x {EAR['t'] - EAR['chamfer']:.1f} x {lig:.2f}",
                        "Ts", c, 0.577 * SY[mat], f"{mat} shear yield", "hand")
        rows += r; limits.append(l)
    # (f) ear root section, the free tab in front of the thick body (x -197; y 17.6..32.8, t 5.1). The cable acts
    # 4.55 above the ear mid-plane: out-of-plane bending (h Fx) and torsion (h Fy) on top of in-plane bending/axial
    th = math.radians(40.0)  # cable direction from the knob at brace, where the after-shot peak is (B frame)
    b = EAR["root_y"][1] - EAR["root_y"][0]
    t = EAR["t"]
    yc = 0.5 * sum(EAR["root_y"])
    dx = EAR["knob"][0] - EAR["root_x"]
    dy = EAR["knob"][1] - yc
    h = EAR["z_mid_to_cable"]
    fx, fy = math.cos(th), math.sin(th)
    s_axial = fx / (b * t)
    s_inplane = abs(fy * dx - fx * dy) / (t * b ** 2 / 6)
    s_oop = h * fx / (b * t ** 2 / 6)
    tau_tors = h * fy / (0.267 * b * t ** 2)  # rectangle b/t ~3 (Roark alpha 0.267)
    tau_sh = 1.5 * fy / (b * t)
    c = math.sqrt((s_axial + s_inplane + s_oop) ** 2 + 3 * (0.75 * tau_tors) ** 2)  # corner: torsion ~0.75 of max
    c_mid = math.sqrt((s_axial + s_oop) ** 2 + 3 * (tau_tors + tau_sh) ** 2)  # mid long side: full torsion
    c = max(c, c_mid)
    for mat in ("6061-T6", "7075-T6"):
        r, l = rows_for(f"Tensioner ({mat})", "ear root (x -197, 15.2 x 5.1): out-of-plane 4.55 arm + in-plane + torsion, von Mises",
                        "Ts", c, SY[mat], f"{mat} yield", "hand",
                        note=f"per N: axial {s_axial:.4f}, in-plane {s_inplane:.4f}, out-of-plane {s_oop:.4f}, torsion {tau_tors:.4f} MPa")
        rows += r; limits.append(l)
    return rows, limits


# ---------------------------------------------------------------------------------------------------------------
# 2. Axle: 6X25 pin (CAD 'Alloy Steel'), LimbClamp/ExtLimbClamp split bores Ø6.05 x 8 (CAD-09), cam bore Ø10 x 8.4
def axle_rows():
    rows, limits = [], []
    span, b = 9.2 + 8.0, 8.4  # bore centres (clamp gap 18.68..27.88 + 8 mm bores), cam width
    c = (span / 4 - b / 8) / (math.pi * 6.0 ** 3 / 32)
    for mat in ("dowel ISO 8734 (hardened)", "alloy steel (CAD library)"):
        r, l = rows_for(f"6x25 axle pin ({mat})", "bending, simply supported at the bore centres (span 17.2), cam load over 8.4",
                        "axle", c, SY[mat], f"{mat} yield", "hand")
        rows += r; limits.append(l)
    c = 2.0 / (6.05 * 8.0)  # half the axle load per clamp; x2 for edge loading as the pin bends
    r, l = rows_for("LimbClamp axle half-bore (6061-T6)", "bearing, F/2 on 6.05 x 8, x2 edge loading", "axle", c,
                    SY["6061-T6"], "6061-T6 yield", "hand",
                    note="load toward (-a, -m) at the brace pose: on the LimbClamp half, inside its +-85 deg arc; the M3 cap screws carry none")
    rows += r; limits.append(l)
    c = 4 / math.pi / (10.0 * 8.4)
    r, l = rows_for("Cam bore Ø10 (7075-T6)", "bearing of the sleeve on the bore, 10 x 8.4, cos peak", "axle", c,
                    SY["7075-T6"], "7075-T6 yield", "hand")
    rows += r; limits.append(l)
    c = 1 / (2 * 4.5 * 8.4)
    r, l = rows_for("Cam bore Ø10 (7075-T6)", "shear-out toward the loaded side, wall 4.5 (R5 to the R9.5 cable groove bottom) x 8.4",
                    "axle", c, 0.577 * SY["7075-T6"], "7075-T6 shear yield", "hand",
                    note="loaded arc centred at 141 deg (after-shot peak, brace) to 215 deg (full draw) in the cam frame")
    rows += r; limits.append(l)
    # thin primary-hub sector (R5 bore to the R6.0 groove bottom of the unused R7.5 dead-end hub, 1.0 mm, z 0.6..3.6,
    # cam angles ~300..95 deg): at most cos(46 deg) of the peak pressure reaches it; strip fixed-fixed over 3.0
    p_peak = 4 / math.pi / (10.0 * 8.4)
    c = math.cos(math.radians(46)) * p_peak * 3.0 ** 2 / (2 * 1.0 ** 2)
    r, l = rows_for("Cam bore Ø10 (7075-T6)", "1.0 mm wall behind the unused R7.5 hub groove: strip 3.0 fixed-fixed, 0.69 of peak pressure",
                    "axle", c, SY["7075-T6"], "7075-T6 yield", "hand (upper bound)")
    rows += r; limits.append(l)
    # bore element: plain sleeve 6 / 10 x 8.4; pressure on the pin projection, cos peak
    c = 4 / math.pi / (6.0 * 8.4)
    for mat, sy in (("CuSn8 bronze (Rp0.2 ~200, assumed)", 200.0), ("CuAl10Ni5Fe4 (Rp0.2 ~400, assumed)", 400.0),
                    ("sintered bronze (~100, assumed)", 100.0)):
        r, l = rows_for(f"Bore sleeve 6/10 x 8.4, {mat}", "pin bearing on the sleeve bore 6 x 8.4, cos peak", "axle", c,
                        sy, mat, "hand")
        rows += r; limits.append(l)
    return rows, limits


# ---------------------------------------------------------------------------------------------------------------
# 3. Tip clamp. Direction of the tip load (both limbs of a cam) from STR-08's limb solves
#    (docs/strings/clamp_edge_pick_results.json, R40_E35 states.<state>.tip: V shear, N axial into the stop, M at the
#    exit). The pin is at a -10, m +7.75: M = 10 V - 7.75 N about the exit (checks: brace 221 vs 220.3, full draw
#    -640 vs 647). Blind slot: grip from the exit (a -20) to the floor (a -3), 17.
TIP_DIRS = {"brace (after-shot peaks)": (83.237, 78.834, 114.644), "full draw": (371.057, 561.415, 672.957)}
GRIP, A_PIN, M_PIN = 17.0, 10.0, 7.75
N_F = 78.834 / 114.644


def f_exit_per_N_clamp():
    """Exit-edge force per limb per N of clamp load (both limbs), the larger over the two load directions.
    Statics of the limb inside the clamp: R_far = M / L on the far end, R_exit = V - M / L with M signed (pin between
    the exit and the floor). STR-08's V + |M| / L is the same at full draw (M < 0) and an upper bound at brace."""
    vals = {}
    for k, (V, N, F) in TIP_DIRS.items():
        M = A_PIN * V - M_PIN * N
        vals[k] = 0.5 * (V - M / GRIP) / F
    return max(vals.values()), vals


def f_exit_str08():
    V, N, F = TIP_DIRS["brace (after-shot peaks)"]
    return 0.5 * (V + abs(A_PIN * V - M_PIN * N) / GRIP) / F


def tipclamp_rows(plate_fe: dict):
    rows, limits = [], []
    fe_ = f_exit_per_N_clamp()[0]
    # (a) R1.5 exit edge, line contact (rigid slot) as STR-08: p = 138.9 * sqrt(F_exit / 201.7) -> not linear
    out = []
    for case, L in LOADS.items():
        F = fe_ * L["clamp"]
        p = 138.88 * math.sqrt(F / 201.71)
        for mat in ("6061-T6", "7075-T6"):
            allow = 1.67 * SY[mat]  # onset of subsurface yield under a line contact, p0 = 3.3 k (Tresca), assumed
            out.append(dict(part=f"LimbClamp ({mat})", check="R1.5 exit edge, line contact upper bound (STR-08 method), on the clamp",
                            case=case, load_N=round(F, 1), value=round(p, 1), unit="MPa", allowable=round(allow, 0),
                            allowable_basis="line-contact yield onset 1.67 sy (assumed)", margin=round(allow / p, 2),
                            margin_E40=round(allow / (p * math.sqrt(E40)), 2), passes=bool(p <= allow), tag="hand",
                            note="the limb face under the same edge has no allowable yet (STR-08 coupon test)"))
    rows += out
    # (b) slot wall, tension side (it takes the exit force with the pin at mid-grip): plate FE per N of exit force
    for mat in ("6061-T6", "7075-T6"):
        for t_wall, k in plate_fe["vm_per_N_exit"].items():
            r, l = rows_for(f"LimbClamp ({mat})", f"tension-side slot wall {t_wall} thick, 2.5D plate FE (3 edges held, exit edge loaded uniformly)",
                            "clamp", k * fe_, SY[mat], f"{mat} yield", "simulated (assumed model)")
            rows += r; limits.append(l)
    # (c) blind-slot end wall (T3, 3.0 thick): STR-08 coefficients per N of axial force, axial = N_F/2 per N clamp
    c = 0.011334 * N_F / 2
    r, l = rows_for("LimbClamp (6061-T6)", "blind-slot end wall T3 bending (STR-08 coefficient)", "clamp", c,
                    SY["6061-T6"], "6061-T6 yield", "hand")
    rows += r; limits.append(l)
    c = N_F / 2 / 100.0
    r, l = rows_for("Limb end face on T3", "bearing, 100 mm2 (STR-08)", "clamp", c, 276.0,
                    "6061-T6 yield (the limb's own fibre-direction strength is far higher)", "hand")
    rows += r; limits.append(l)
    return rows, limits


def plate_fe():
    """Tension-side slot wall as a plate: a from -20 (exit, free) to -3 (end wall T3, held), w from the boss edge
    (held: the 5 mm boss over the first 8 mm of width) to the spacer face (held: walls clamped on the spacer by the two
    M4), 21.6 mm. The exit force goes on a 1.5 mm band at the exit edge over the whole free width (conservative:
    the part over the boss goes into the boss)."""
    from shapely.geometry import box
    from px2_twin.sims.carriage_statics import fe_tet10 as fe

    res = {}
    W, L = 21.6, 17.0
    for t in (2.0, 3.0, 3.5):
        P2, T2 = fe.mesh2d(box(0, 0, L, W), lambda p: np.full(len(p), 0.35))
        mesh = fe.extrude(P2, T2, t, 6)
        X = mesh.nodes  # x = a + 20 (0 at the exit), y = w, z = m
        fixed_n = np.where((X[:, 0] > L - 1e-6) | (X[:, 1] < 1e-6) | (X[:, 1] > W - 1e-6))[0]
        fixed = (3 * fixed_n[:, None] + np.arange(3)).ravel()
        faces = fe.boundary_faces(mesh)
        Xf = X[faces[:, :3]].mean(1)
        sel = faces[(Xf[:, 2] < 1e-6) & (Xf[:, 0] < 1.5)]  # inner face (toward the limb), exit band
        f = fe.face_load(mesh, sel, lambda x: np.ones(len(x)), np.array([0.0, 0.0, 1000.0]))
        K = fe.assemble_K(mesh, 68900.0, 0.33)
        u, info = fe.solve_fixed(K, f, fixed, X)
        avg, el = fe.nodal_stress(mesh, u, 68900.0, 0.33)
        vm = fe.von_mises(avg)
        # report away from the held corners (0.5 mm), where a clamped-corner singularity would sit
        ok = ~(((X[:, 1] < 0.5) | (X[:, 1] > W - 0.5)) & (X[:, 0] > L - 0.5))
        res[f"{t:.1f}"] = float(vm[ok].max()) / 1000.0
    return dict(model="2.5D TET10 plate (px2_twin/sims/carriage_statics/fe_tet10.py), 17 x 21.6, edges a=-3, boss edge and spacer edge held",
                vm_per_N_exit=res)


# ---------------------------------------------------------------------------------------------------------------
# 4. The strings (cord not chosen: Dyneema-class, ~5 mm2 of fibre, ~12 kN fibre strength, assumed; BAL-04 sec. 3)
def string_rows():
    rows, limits = [], []
    for part, key, eff, why in (("Primary string half, served eye on the R4.0 post", "Tp", 0.5,
                                 "half the fibre strength left at a 2.7 d bend (cad_grooves.md, assumed)"),
                                ("Cable, eyes on the R8 H1 boss and the R7.5 knob", "Ts", 0.6,
                                 "bends of 5 cord diameters, 0.6 of the fibre strength (assumed)")):
        allow = 12000.0 * eff
        r, l = rows_for(part, f"tension vs {allow:.0f} N cord strength at the eye ({why})", key, 1.0, allow,
                        "cord break, assumed", "assumed", unit="N")
        rows += r; limits.append(l)
    return rows, limits


# ---------------------------------------------------------------------------------------------------------------
# 5. Normal shots repeat: 10^5 shots at the 154 gr peak (the worst bolt), R = 0 (string tension never reverses).
#    Goodman on the largest tensile principal stress at each governing point (FE peaks include the notch, so no
#    further Kt). S-N strengths at 10^5, fully reversed, unnotched: 7075-T6 240, 6061-T6 130, alloy-steel pin 330,
#    hardened dowel 600 MPa; Su 572 / 310 / 720 / 1600 MPa (all assumed, typical handbook values, rounded down).
FAT = {"7075-T6": (240.0, 572.0), "6061-T6": (130.0, 310.0), "alloy steel (CAD library)": (330.0, 720.0),
       "dowel ISO 8734 (hardened)": (600.0, 1600.0)}


def fatigue_rows():
    post = json.loads((HERE / "cam_post_fe.json").read_text(encoding="utf-8"))["runs"][-1]["regions"]
    h1 = json.loads((HERE / "cam_h1_fe.json").read_text(encoding="utf-8"))["runs"][-1]["regions"]
    pf = plate_fe()["vm_per_N_exit"]
    fe_ = f_exit_per_N_clamp()[0]
    L = LOADS["154 gr"]
    pts = [("Cam primary post (as decided)", k, post[k]["s1_per_kN"] * L["Tp"] / 1000, "7075-T6", "simulated (assumed model)")
           for k in post] +           [("Cam H1 boss", k, h1[k]["s1_per_kN"] * L["Ts"] / 1000, "7075-T6", "simulated (assumed model)") for k in h1] +           [("LimbClamp wall 3.0 (vm as the bending stress)", "tension-side slot wall", pf["3.0"] * fe_ * L["clamp"], "7075-T6",
            "simulated (assumed model)"),
           ("LimbClamp wall 2.0 (vm as the bending stress)", "tension-side slot wall", pf["2.0"] * fe_ * L["clamp"], "7075-T6",
            "simulated (assumed model)"),
           ("Tensioner ear root (6061-T6)", "von Mises as the peak", 123.0 * L["Ts"] / 1310.9, "6061-T6", "hand"),
           ("6x25 axle pin", "bending", 261.0 * L["axle"] / 1702.0, "alloy steel (CAD library)", "hand")]
    rows = []
    for part, where, smax, mat, tag in pts:
        Se, Su = FAT[mat]
        sa = sm = smax / 2.0
        s_eq = sa / (1.0 - sm / Su)
        rows.append(dict(part=part, where=where, case="154 gr x 1e5, R 0", s_max_MPa=round(smax, 1),
                         s_eq_reversed_MPa=round(s_eq, 1), S_1e5_MPa=Se, material=mat, margin=round(Se / s_eq, 2),
                         passes=bool(s_eq <= Se), tag=tag + "; S-N assumed"))
    return rows


def main():
    pf = plate_fe()
    allrows, alllim = [], []
    for fn in (cableknob_rows, axle_rows, string_rows):
        r, l = fn()
        allrows += r; alllim += l
    r, l = tipclamp_rows(pf)
    allrows += r; alllim += l
    out = dict(task="AS-SIZE", provenance="loads simulated (BAL-04, E 35; E40 margins scale x40/35, assumed); "
               "methods and allowables assumed (hand formulas, typical handbook yields); geometry from the CAD reads cited in the code",
               loads=LOADS, plate_fe=pf,
               f_exit_per_N_clamp={k: round(v, 4) for k, v in f_exit_per_N_clamp()[1].items()},
               f_exit_per_N_clamp_STR08_formula_at_brace=round(f_exit_str08(), 4), rows=allrows, limits=alllim, fatigue_154gr=fatigue_rows())
    (HERE / "hand_checks.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    for l in alllim:
        print(f"{l['part'][:45]:45s} {l['check'][:70]:70s} limit {l['limit_N']:7.0f} N  EA {l['largest_dry_fire_EA_kN']}")
    for f in out["fatigue_154gr"]:
        print(f"FATIGUE {f['part'][:40]:40s} {f['where'][:45]:45s} smax {f['s_max_MPa']:6.1f} eq {f['s_eq_reversed_MPa']:6.1f} / {f['S_1e5_MPa']:.0f} -> {f['margin']}")


if __name__ == "__main__":
    main()
