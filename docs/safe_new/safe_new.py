"""SAFE-NEW: a manual safety outside the cocking lever's swept footprint (frame B: mm, N, MPa, deg).

Design study, no SolidWorks edit. Recommended option A: a push-through cross-bolt safety at B(-209.5, 4.5), through
the trigger's front arm, in plain H7 holes of the three plates each side (no bushes). Option B (rotary selector on the
same axis) and option C (top tang plunger on the trigger tail) are sized at the level needed to compare.

    python docs/safe_new/safe_new.py --extract   # read the 12-04 STEP exports (OneDrive\\PX2\\STEP, needs cascadio)
                                                 # and cache the outlines in docs/safe_new/outlines.json
    python docs/safe_new/safe_new.py             # checks -> docs/safe_new/safe_new.json + safe_new.png

Sources (read only):
- trigger halves and the three side plates: CAD-D5's STEP exports of 2026-12-04 (part frames mapped to B with the
  frames in data/cad_snapshots/2026-12-04_CAD-D5_trigger_hw.json), sections cached in outlines.json;
- sear, roller, nut, pins, Tensioner slab: docs/trigger_hw (hw_geom.py, trig_hw.py), TRIG-HW / TRIG-NUT outlines;
- cocking lever: PlateArm / PlateArm_ M meshes of data/cad_exports/2026-11-30_v1 (Load = stow, alpha 7.0 deg),
  sectioned at its y layers and turned about the lever pivot B(-229.8867, 6.0) through 132.7 deg (alpha 7.0 -> 139.7,
  the crank turns down: crank pin below the body). CAD-D5 round 4 measured the same plates (|y| 12.6-16.9, R5.0 boss).
Labels: outlines and clearances = design values from CAD; latch angles and loads = simulated (TRIG-HW hw_twin.json);
bolt, wire, contact and section stresses = assumed (hand calculations). Nothing measured.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, mapping, shape
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
import hw_geom as H  # noqa: E402
import trig_hw as TH  # noqa: E402

STEP_DIR = Path("C:/Users/gabri/OneDrive/PX2/STEP")
PT = np.array([-215.89, 6.0])           # trigger pivot (drawing value; CAD -215.8867)
PL = (-229.8867, 6.0)                   # lever pivot
PHI_T = 1.5345558350306845              # trigger part frame rotation (CAD-D3)

# ------------------------------------------------------------------ design values, option A (frame B)
A = {
    "Q": (-209.50, 4.50),      # bolt axis, plain Ø4.000 H7 holes in OutPlateV2, MidPlate2, MidPlateV2 (+ mirrors)
    "d": 4.0,                  # bolt Ø4 h6, hardened 58-62 HRC (TRIG-HW bolt material)
    "dn": 2.6,                 # neck Ø2.60 (TRIG-HW groove), R0.3 roots
    "slot_w": 3.0,             # neck slot in both halves (TRIG-HW groove slot width)
    "gap": 0.08,               # pocket radial gap (TRIG-HW safe_gap): pocket R2.08
    "rest_lo": -1.6,           # pocket admits the bolt for trigger rest from -1.6 ...
    "rest_hi": 0.1,            # ... to +0.10 deg (bench window -0.22 .. +0.10, TRIG-HW sec. 6)
    "travel_lo": -1.6,         # Fire: neck free from the lowest rest (bush range -1.58) ...
    "travel_hi": 22.6,         # ... past the overtravel stop (22.09 at the far end of the adjustment)
    "wall": 2.0,               # 7075 wall beside the slot (jaws)
    "tooth_top": 7.7,          # tooth on the front arm top, rest pose (flat today at z 6.2)
    "tooth_x": (-213.0, -206.5),
    "shift": 3.0,              # Fire <-> Safe travel along y (TRIG-HW)
    "len": 32.0,               # bolt length; Fire: +y end at y 17.5, -y end at -14.5 (TRIG-HW)
    "neck_from_pY": (11.95, 23.05),   # neck from the +y end: Fire y +5.55 .. -5.55 (both halves, 0.3 clear)
    "shoulder": 0.404,         # 30 deg from the radial face (CAD-D5 decision 16)
    "interlock_deg": 15.3,     # trigger held by the sear roller after a shot (TRIG-HW sec. 2)
}
TOL = {"trigger_features": 0.05, "plate_hole": 0.05}      # TRIG-HW's hole / halves tolerance
BREAK_ABS = (2.80, 3.38)       # absolute break angle, nominal parts (hw_twin rows: break_deg + rest = constant)
YANK = 150.0                   # abuse pull at the groove, N (TRIG-HW)
CAP = 45.0                     # trigger pull cap, N (lock sec. 3)
ARM_GROOVE = (26.08, 32.16)    # finger arm band (TRIG-CHK1)
N_ST_600 = 379.2               # sear-trigger normal force at 600 N mu 0.30 (hw_twin final_600_mu030), simulated
E_STEEL, E_7075 = 206000.0, 71700.0
NU_S, NU_A = 0.30, 0.33
RM_WIRE = {0.5: 2490.0, 0.8: 2400.0, 1.0: 2230.0}         # EN 10270-1 DH (trig_hw.RM, assumed)
TENSIONER_WING_Z = 12.9        # wing and root lower block bottom (TENS-ROOT2 R2, |y| >= 13.9, x -217.4 .. -184)
HANDLE_X_MAX = -220.89         # HandleLeft / Right front edge (CAD export 11-30)


def rnd(v, n=3):
    if isinstance(v, dict):
        return {k: rnd(x, n) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [rnd(x, n) for x in v]
    if isinstance(v, (float, np.floating)):
        return round(float(v), n)
    return v


# ------------------------------------------------------------------ outlines
def extract():
    import cascadio
    import tempfile
    import trimesh

    def load(name):
        out = Path(tempfile.gettempdir()) / f"safe_new_{name}.glb"
        cascadio.step_to_glb(str(STEP_DIR / f"{name}.step"), str(out), tol_linear=0.01, tol_angular=0.1)
        m = trimesh.load(out).to_geometry()
        m.apply_scale(1000.0)
        return m

    def even_odd(loops):
        g = Polygon()
        for P in loops:
            g = g.symmetric_difference(Polygon(P).buffer(0))
        return g

    out = {"source": "OneDrive/PX2/STEP, CAD-D5 exports of 2026-12-04 (plates 07:41, triggers 07:41)", "parts": {}}
    for name in ("SliderBody_OutPlateV2", "SliderBody_MidPlateV2", "SliderBody_MidPlate2"):
        m = load(name)
        z0, z1 = m.bounds[:, 2]
        secs = {}
        for tag, z in (("outer", z0 + 0.05), ("inner", z1 - 0.05)):
            s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
            g = even_odd([np.c_[d[:, 1] - 235.8867, -d[:, 0]] for d in s.discrete])   # plate frame -> B
            secs[tag] = mapping(g.simplify(0.005))
        out["parts"][name] = secs
    c, s_ = math.cos(math.radians(PHI_T)), math.sin(math.radians(PHI_T))
    for name in ("TriggerLeft", "TriggerRight"):
        m = load(name)
        z0, z1 = m.bounds[:, 2]
        loops_all = []
        for z in np.linspace(z0 + 0.05, z1 - 0.05, 9):
            s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
            loops = []
            for d in s.discrete:
                x, y = d[:, 0], -d[:, 1]
                loops.append(np.c_[c * x - s_ * y + PT[0], s_ * x + c * y + PT[1]])
            loops_all.append(even_odd(loops))
        out["parts"][name] = {"silhouette": mapping(unary_union(loops_all).buffer(0).simplify(0.005)),
                              "mid": mapping(loops_all[len(loops_all) // 2].simplify(0.005))}
    (HERE / "outlines.json").write_text(json.dumps(out), encoding="utf-8", newline="\n")
    print("outlines.json written")


def outlines():
    O = json.loads((HERE / "outlines.json").read_text(encoding="utf-8"))["parts"]
    plates = {k: shape(v["outer"]) for k, v in O.items() if k.startswith("Slider")}
    plates_in = {k: shape(v["inner"]) for k, v in O.items() if k.startswith("Slider")}
    return plates, plates_in, shape(O["TriggerLeft"]["silhouette"]), shape(O["TriggerRight"]["silhouette"])


def lever_sweep():
    """Lever crank plates (+y; the -y plate is the mirror), stowed outline and the region swept from alpha 7.0 to
    139.7 deg, every y layer of the plates united (a conservative 2D footprint for any part at |y| 4.5-16.9)."""
    import trimesh
    base = ROOT / "data" / "cad_exports" / "2026-11-30_v1"
    t = json.loads((base / "transforms.json").read_text(encoding="utf-8"))["components"]
    polys = []
    for n in ("A. Arm-1/PlateArm-1", "A. Arm-1/ArmSpacer-1"):
        c = t[n]
        m = trimesh.load(base / c["mesh"])
        R = np.array(c["Load"]["R_rowvec"]).reshape(3, 3)
        m.vertices = m.vertices @ R + np.array(c["Load"]["T_mm"])
        y0, y1 = m.bounds[:, 1]
        for y in np.linspace(y0 + 0.05, y1 - 0.05, 12):
            s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
            if s is None:
                continue
            g = Polygon()
            for d in s.discrete:
                g = g.symmetric_difference(Polygon(d[:, [0, 2]]).buffer(0))
            polys.append(g)
    stow = unary_union(polys).buffer(0)
    swept = unary_union([affinity.rotate(stow, -a, origin=PL) for a in np.arange(0.0, 132.71, 0.25)]).buffer(0)
    return stow, swept


def arc_band(r, hw, a0, a1, n=240):
    phi = np.radians(np.linspace(a0, a1, n))
    return LineString([(PT[0] + r * math.cos(p), PT[1] + r * math.sin(p)) for p in phi]).buffer(hw, 64)


def place(g, deg):
    return affinity.rotate(g, -deg, origin=tuple(PT))


def first_contact(moving, obstacle, a0, a1, step=0.01):
    n = int(abs(a1 - a0) / step) + 1
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        if place(moving, a).intersects(obstacle):
            return round(a, 3)
    return None


# ------------------------------------------------------------------ option A geometry
def option_a(TL, TR, Q=None):
    Q = np.array(Q if Q is not None else A["Q"])
    r = float(np.linalg.norm(Q - PT))
    phi = math.degrees(math.atan2(Q[1] - PT[1], Q[0] - PT[0]))
    # tooth: front-arm top raised to tooth_top between tooth_x, R1.1 blends into the arm (closing by 1.1)
    x0, x1 = A["tooth_x"]
    tooth = Polygon([(x0, 5.0), (x1, 5.0), (x1, A["tooth_top"]), (x0, A["tooth_top"])])

    def add_tooth(T):
        U = unary_union([T, tooth])
        local = Polygon([(x0 - 2.5, 5.0), (x1 + 1.5, 5.0), (x1 + 1.5, A["tooth_top"] + 0.5), (x0 - 2.5, A["tooth_top"] + 0.5)])
        filled = U.buffer(1.1, 64).buffer(-1.1, 64)
        return unary_union([U, filled.intersection(local)]).buffer(0)

    hw_s = A["slot_w"] / 2
    # neck slot: from the lowest rest position, open through the tooth top (continues past the travel end)
    slot_open = unary_union([arc_band(r, hw_s, phi + A["travel_lo"], phi + A["travel_hi"]),
                             LineString([tuple(PT + r * np.array([math.cos(math.radians(phi + A["travel_hi"])),
                                                                  math.sin(math.radians(phi + A["travel_hi"]))])),
                                         (Q[0] + 0.25, 12.0)]).buffer(hw_s, 64)])
    pocket = arc_band(r, A["d"] / 2 + A["gap"], phi + A["rest_lo"], phi + A["rest_hi"])
    TL_new = add_tooth(TL).difference(unary_union([pocket, slot_open])).buffer(0)   # keyhole: pocket + slot
    TR_new = add_tooth(TR).difference(slot_open).buffer(0)                          # slot only
    return {"Q": Q, "r": r, "phi": phi, "tooth": tooth, "slot": slot_open, "pocket": pocket,
            "TL": TL_new, "TR": TR_new, "TL0": TL, "TR0": TR}


def checks_a(G, plates, plates_in, stow, swept):
    Q, r = G["Q"], G["r"]
    R = A["d"] / 2
    res = {"Q_B": list(Q), "r_from_trigger_pivot": r, "phi_deg": G["phi"]}
    bolt, neck = Point(tuple(Q)).buffer(R, 128), Point(tuple(Q)).buffer(A["dn"] / 2, 128)
    # plates: wall to the outline and to every other hole, all three plates (outer and inner section)
    walls = {}
    for name, g in list(plates.items()) + [(k + "_inner", v) for k, v in plates_in.items()]:
        polys = getattr(g, "geoms", [g])
        inside = [p for p in polys if Polygon(p.exterior).contains(Point(tuple(Q)))]
        if not inside:
            walls[name] = "no material at Q (MidPlateV2's trigger window, y 3.5-5.5)"
            continue
        poly = inside[0]
        holes = [Polygon(i) for i in poly.interiors]
        walls[name] = {"edge": poly.exterior.distance(Point(tuple(Q))) - R,
                       "nearest_hole": min(h.exterior.distance(Point(tuple(Q))) - R for h in holes)}
    res["plate_walls_mm"] = walls
    # lever: the bolt and its protruding ends against the lever's stowed outline and full sweep
    res["lever"] = {"bolt_to_stowed_outline": bolt.distance(stow), "bolt_to_swept_footprint": bolt.distance(swept),
                    "swept_alpha_deg": [7.0, 139.7]}
    res["other_outside_parts"] = {"bolt_top_to_tensioner_wing_z12.9": TENSIONER_WING_Z - (Q[1] + R),
                                  "bolt_to_handle_front_x": Q[0] - R - HANDLE_X_MAX}
    # latch parts (rest and swept) and pins against the bolt
    S = unary_union([H.sear_B(), H.roller_B()])
    swS = H.sweep(S, "sear", -35.0, 2.6, 0.5)
    swN = H.sweep(H.nut_B(), "nut", -4.6, 51.6, 1.0)
    pins = {k: Point(getattr(TH, k)["c"]).buffer(getattr(TH, k)["d"] / 2, 64)
            for k in ("PIN_C", "PIN_D", "SEAR_STOP", "NUT_STOP")}
    coil = Point(TH.PIN_D["c"]).buffer(1.5 + 1.2, 64)          # sear spring coil Di 3.0, d 1.2 on pin D
    s1 = LineString([(TH.PIN_D["c"][0] + 1.5 * math.cos(math.radians(-18.59)), TH.PIN_D["c"][1] + 1.5 * math.sin(math.radians(-18.59))),
                     (TH.PIN_D["c"][0] + 6.42 * math.cos(math.radians(-18.59)), TH.PIN_D["c"][1] + 6.42 * math.sin(math.radians(-18.59)))]).buffer(0.6, cap_style=2)
    res["bolt_clearances"] = {"sear_and_roller_sweep": bolt.distance(swS), "nut_sweep": bolt.distance(swN),
                              **{k: bolt.distance(g) for k, g in pins.items()}}
    # new trigger material (tooth + blends) swept over the whole travel
    add = unary_union([G["TL"].difference(G["TL0"]), G["TR"].difference(G["TR0"])])
    sw_add = H.sweep(add, "trigger", -1.6, 22.6, 0.25)
    sw_TL = H.sweep(G["TL"], "trigger", -1.6, 22.6, 0.25)
    res["added_trigger_material"] = {
        "area_mm2_TL": G["TL"].area - G["TL0"].area, "area_mm2_TR": G["TR"].area - G["TR0"].area,
        "clear_sear_and_roller_sweep": sw_add.distance(swS), "clear_nut_sweep": sw_add.distance(swN),
        "clear_sear_spring_coil": sw_add.distance(coil), "clear_sear_spring_leg_S1": sw_add.distance(s1),
        **{f"clear_{k}": sw_add.distance(g) for k, g in pins.items()},
        "whole_new_TL_vs_pins_min": min(sw_TL.distance(g) for g in pins.values())}
    # functions
    rest = {}
    for a in (A["rest_lo"], -1.0, 0.0, 0.05, A["rest_hi"]):
        rest[f"{a:+.2f}"] = not place(G["TL"], a).intersects(bolt.buffer(-1e-4))
    res["safe_engages_at_rest_deg"] = rest
    blk = first_contact(G["TL"], bolt, 0.0, 6.0, 0.005)
    res["safe_block_abs_deg_nominal"] = blk
    err = TOL["trigger_features"] + TOL["plate_hole"]
    res["safe_block_abs_deg_worst"] = [blk - math.degrees(err / r), blk + math.degrees(err / r)]
    res["safe_margin_to_break_min_deg"] = BREAK_ABS[0] - res["safe_block_abs_deg_worst"][1]
    res["fire_neck_free_TL_TR_deg"] = [first_contact(G["TL"], neck, A["travel_lo"], 30.0, 0.02),
                                       first_contact(G["TR"], neck, A["travel_lo"], 30.0, 0.02)]
    res["fire_neck_free_back_to_deg"] = [first_contact(G["TL"], neck, 0.0, -3.0, 0.01),
                                         first_contact(G["TR"], neck, 0.0, -3.0, 0.01)]
    blocked = {}
    for a in (2.0, 5.0, 10.0, A["interlock_deg"], 18.0, 20.51, 22.09):
        blocked[f"{a:.2f}"] = place(G["TL"], a).intersection(bolt).area > 0.05
    res["safe_cannot_engage_when_trigger_at_deg"] = blocked
    # machinability of the cut features: every cut region is a union of R1.1 discs (Ø2.2 tool reaches every corner)
    cutL = G["TL0"].union(G["tooth"]).intersection(Point(tuple(Q)).buffer(9)).difference(G["TL"])
    cutR = G["TR0"].union(G["tooth"]).intersection(Point(tuple(Q)).buffer(9)).difference(G["TR"])
    res["machining"] = {
        "TL_keyhole_not_reached_by_R1.1_mm2": cutL.difference(cutL.buffer(-1.1, 64).buffer(1.1, 64)).area,
        "TR_slot_not_reached_by_R1.1_mm2": cutR.difference(cutR.buffer(-1.1, 64).buffer(1.1, 64)).area,
        "note": "residue only at the slot's open mouth where the cut leaves the part (no corner there)"}
    return res, swS


def loads_a(r):
    out = {}
    for tag, F in (("yank_150N", YANK), ("cap_45N", CAP)):
        P = F * ARM_GROOVE[1] / r                       # bolt force, finger at the far end of the groove band
        # Safe: full Ø in TriggerLeft from y 2.95 to 5.25 (2.30 engaged); supports: +y MidPlateV2 layer (y 5.5-7.5,
        # mid 6.5) and -y MidPlate2 where the full Ø returns (y -8.95 .. -10.5, mid -9.7); load at y 4.10
        yA, yB, yP = 6.5, -9.7, 4.10
        L = yA - yB
        RB = P * (yA - yP) / L
        RA = P - RB
        M_load = RB * (yP - yB)
        M_neck = RB * (2.55 - yB)                       # neck root at y 2.55 (Safe)
        Zf, Zn = math.pi * A["d"] ** 3 / 32, math.pi * A["dn"] ** 3 / 32
        eng = 5.25 - 2.95
        out[tag] = {"bolt_force_N": P, "neck_root_nominal_MPa": M_neck / Zn, "neck_root_peak_Kt1.55_MPa": 1.55 * M_neck / Zn,
                    "full_section_MPa": M_load / Zf, "neck_shear_MPa": P / (math.pi * A["dn"] ** 2 / 4),
                    "bearing_TriggerLeft_MPa": P / (eng * A["d"]), "bearing_MidPlateV2_2mm_MPa": RA / (2.0 * A["d"]),
                    "jaw_base_tension_MPa": (P / 2) / (A["wall"] * 5.25),
                    # the trigger pushes the bolt along its CW tangent at Q: 13 deg from straight down, toward the
                    # plates' bottom edge (wall 2.5); shear-out of the 2.0 MidPlateV2 layer alone (conservative)
                    "plate_shear_out_MPa": RA / (2 * 2.5 * 2.0)}
    out["allowables"] = {"bolt_Rm_hardened": 2000.0, "7075_bearing": 250.0, "7075_Sy": 503.0, "6061_shear_yield": 160.0}
    out["engaged_mm"] = 5.25 - 2.95
    return out


def front_arm_section(TL_new, TR_new, Q):
    """Net section of the trigger's front arm through the bolt axis (vertical cut at x = Q_x: the open slot leaves
    the material under the pocket / slot), bending from the latch push N_st (600 N, mu 0.30, simulated) acting at the
    release block dowel B(-198.08, -0.86) (TRIG-MFG), arm taken horizontally to the cut (conservative)."""
    out = {}
    I_tot, c_max = 0.0, 0.0
    for tag, T in (("TriggerLeft", TL_new), ("TriggerRight", TR_new)):
        cut = LineString([(Q[0], -20.0), (Q[0], 20.0)]).intersection(T)
        segs = [g for g in getattr(cut, "geoms", [cut]) if g.length > 0]
        lo = min(min(g.coords[0][1], g.coords[-1][1]) for g in segs)
        hi = max(max(g.coords[0][1], g.coords[-1][1]) for g in segs)
        h = sum(g.length for g in segs)
        out[tag] = {"z_material": [lo, hi], "height": h}
        I_tot += 5.25 * h ** 3 / 12
        c_max = max(c_max, h / 2)
    lever = abs(-198.08 - Q[0])
    M = N_ST_600 * lever
    out.update({"N_st_N": N_ST_600, "arm_mm": lever, "M_Nmm": M, "sigma_MPa": M * c_max / I_tot, "Sy_7075": 503.0})
    return out


def detent(d=0.8, L=12.0, preload=0.5, v_depth=0.5, mu=0.15):
    """Music-wire leg on the +y OutPlateV2 face, cantilever from its anchor, riding a 90 deg V-groove on the bolt."""
    I = math.pi * d ** 4 / 64
    k = 3 * E_STEEL * I / L ** 3
    rb = A["d"] / 2
    c_seat = rb - v_depth + (d / 2) * math.sqrt(2)     # wire centre radius seated in the V
    lift = rb + d / 2 - c_seat                          # lift to ride out onto the Ø4
    F_seat, F_pop = k * preload, k * (preload + lift)
    sigma = F_pop * L / (math.pi * d ** 3 / 32)
    push = F_pop * math.tan(math.radians(45.0) + math.atan(mu)) + mu * F_pop
    return {"wire_d": d, "free_leg_L": L, "k_N_per_mm": k, "preload_mm": preload, "lift_to_pop_mm": lift,
            "wire_force_seated_N": F_seat, "wire_force_pop_N": F_pop, "wire_sigma_MPa": sigma,
            "sigma_over_Rm": sigma / RM_WIRE[d], "push_force_N": push, "travel_mm": A["shift"],
            "wire_centre_from_bolt_axis": c_seat}


def option_b(r):
    """Rotary selector on the same axis: Ø4 shaft with two flats 2.80 across over the trigger band, identical keyholes
    (pocket + 3.0 slot) in both halves; Safe = shaft turned 90 deg, the round blocks in both halves."""
    # double-D section, load along the 2.80 direction (Safe): I about the axis normal to the load
    Rr, hf = 2.0, 1.4
    xs = np.linspace(-hf, hf, 4001)
    w = 2 * np.sqrt(np.maximum(Rr ** 2 - xs ** 2, 0))
    I = np.trapezoid(w * xs ** 2, xs)
    Z = I / hf
    P = YANK * ARM_GROOVE[1] / r
    M = P / 2 * (6.5 - 5.25 / 2)                        # load spread over both halves, supports at y +-6.5
    return {"flats_across": 2.8, "Z_mm3": Z, "bolt_force_150N": P, "sigma_150N_MPa": M / Z,
            "bearing_both_halves_MPa": P / (2 * 5.25 * A["d"]),
            "lever": "thumb lever at |y| 18-20 (outboard of the crank plates' 16.9), 90 deg swing forward <-> down; "
                     "the Tensioner wing (z >= 12.9) bars an upward swing",
            "new_parts": ["shaft (turned, 2 flats, clip groove, hardened)", "thumb lever (7075 flat, D-hole + M2 set screw)",
                          "E-clip DIN 6799 for Ø3.2 groove", "ball-spring detent in the lever (2 notches 90 deg)"]}


def option_c():
    """Top tang slider with a vertical Ø3 plunger down onto the trigger tail ring top B(-222.9, 10.3) (tail rises
    2.4 mm at 22.3 deg). Lever never reaches above z 11, so the whole option is outside its footprint."""
    r_tail = float(np.hypot(-222.9 - PT[0], 10.33 - PT[1]))
    P = YANK * ARM_GROOVE[1] / r_tail
    screw = (-226.39, 17.67)                            # handle / Tensioner cross screw M4x30 (CAD export 11-30)
    wall = math.hypot(-222.9 - screw[0], 0.0) - 1.5 - 2.0
    return {"plunger_force_150N": P, "plunger_stress_MPa": P / (math.pi * 1.5 ** 2),
            "wall_to_M4_cross_screw_at_x-222.9": wall,
            "parts_changed": ["Tensioner rear block + plate (bore Ø3, TENS-ROOT2 part)", "HandleMiddle / TopHandle (slider guide)",
                              "M4x30 cross screw moved (wall 0 today)", "new slider, plunger, spring, detent"],
            "travel_mm": 2.4 + 0.5}


def figure(G, stow, swept, swS, plates, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def pl(ax, g, **k):
        for q in getattr(g, "geoms", [g]):
            if q.is_empty or q.geom_type != "Polygon":
                continue
            ax.plot(*q.exterior.xy, **k)
            for i in q.interiors:
                ax.plot(*i.xy, **{**k, "lw": k.get("lw", 1) * 0.6})
    fig, axs = plt.subplots(1, 2, figsize=(17, 7.5))
    ax = axs[0]
    ax.fill(*swept.exterior.xy, color="tab:blue", alpha=0.12, lw=0) if swept.geom_type == "Polygon" else None
    for q in getattr(swept, "geoms", []):
        ax.fill(*q.exterior.xy, color="tab:blue", alpha=0.12, lw=0)
    pl(ax, stow, color="navy", lw=1.5)
    pl(ax, plates["SliderBody_OutPlateV2"], color="grey")
    pl(ax, Point(tuple(G["Q"])).buffer(2.0), color="red", lw=2)
    pl(ax, Point(-222.8967, 6.5).buffer(2.0), color="k", lw=1)
    ax.axhline(TENSIONER_WING_Z, color="purple", ls="--", lw=0.8)
    ax.axvline(HANDLE_X_MAX, color="orange", ls="--", lw=0.8)
    ax.text(-247, 19, "lever: stowed (navy) and swept 7.0-139.7 deg (blue)\nred: new safety bolt  black: stop bolt (fixed)\n"
            "purple: Tensioner wing bottom  orange: handle front", fontsize=8)
    ax.set_xlim(-250, -180)
    ax.set_ylim(-30, 25)
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.set_title("Frame B side view: the new axis is outside the lever's sweep")
    ax = axs[1]
    pl(ax, swS, color="m", lw=0.5)
    for a, c in ((0.0, "teal"), (1.0, "c"), (15.3, "olive"), (22.09, "green")):
        pl(ax, place(G["TL"], a), color=c, lw=1.2 if a == 0 else 0.7)
    pl(ax, G["pocket"], color="r", lw=0.8)
    pl(ax, Point(tuple(G["Q"])).buffer(2.0), color="red", lw=2)
    pl(ax, Point(tuple(G["Q"])).buffer(1.3), color="red", lw=1, )
    for k in ("PIN_C", "PIN_D", "SEAR_STOP"):
        pl(ax, Point(getattr(TH, k)["c"]).buffer(1.0), color="k")
    pl(ax, Point(TH.PIN_D["c"]).buffer(2.7), color="k", lw=0.5)
    ax.set_xlim(-222, -195)
    ax.set_ylim(-6, 16)
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.set_title("TriggerLeft with tooth + keyhole: rest (teal), Safe stop 1.0 deg (cyan), 15.3 (olive), 22.09 (green)")
    fig.tight_layout()
    fig.savefig(path, dpi=80)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extract", action="store_true")
    a = ap.parse_args()
    if a.extract:
        extract()
        return
    plates, plates_in, TL, TR = outlines()
    stow, swept = lever_sweep()
    G = option_a(TL, TR)
    res, swS = checks_a(G, plates, plates_in, stow, swept)
    out = {"provenance": "outlines and clearances: design values from CAD (12-04 STEP, 11-30 lever mesh); latch angles "
                         "and N_st: simulated (TRIG-HW hw_twin.json); stresses, wire, push force: assumed (hand); nothing measured",
           "design_A": A, "option_A": res, "loads_A": loads_a(G["r"]),
           "front_arm_section_A": front_arm_section(G["TL"], G["TR"], G["Q"]), "detent_A": detent(),
           "detent_A_as_CAD-D5_wire_0.5_leg_4.9": detent(d=0.5, L=4.9, preload=0.41, v_depth=0.3),
           "option_B": option_b(G["r"]), "option_C": option_c()}
    (HERE / "safe_new.json").write_text(json.dumps(rnd(out), indent=1), encoding="utf-8", newline="\n")
    figure(G, stow, swept, swS, plates, HERE / "safe_new.png")
    print(json.dumps(rnd(out), indent=1))


if __name__ == "__main__":
    main()
