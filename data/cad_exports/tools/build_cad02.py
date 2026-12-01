"""Build data/cad_snapshots/2026-12-01_asbuilt.json from the raw SolidWorks reads of CAD-02.

    python data/cad_exports/tools/build_cad02.py

Inputs: data/cad_exports/2026-12-01_CAD-02_raw/*.json (read-only SolidWorks reads of PX2.SLDASM,
Load opened read-only; Preload switched once and discarded) and data/cad_exports/2026-11-30_v1/
transforms.json + meshes (CAD-01 pack, same saved CAD: Load pose identical to CAD-00 within 5e-6).
Deterministic. Frame B, mm, deg. No SolidWorks needed.

Provenance vocabulary (same as the CAD-01 pack): geometry "CAD" (nominal design geometry read
from the model, nothing measured); "derived" (computed here from CAD geometry, method stated);
"assumed" (a value in the CAD that is itself an assumption, e.g. a material card).
"""

from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data/cad_exports/2026-12-01_CAD-02_raw"
PACK = ROOT / "data/cad_exports/2026-11-30_v1"
OUT = ROOT / "data/cad_snapshots/2026-12-01_asbuilt.json"

FAILS: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> dict:
    if not ok:
        FAILS.append(f"{name}: {detail}")
    return {"check": name, "pass": bool(ok), "detail": detail}


def r4(x):
    if isinstance(x, (list, tuple)):
        return [r4(v) for v in x]
    return round(float(x), 4)


def load(name):
    return json.load(open(RAW / name, encoding="utf-8"))


SA = load("raw_slider_arm.json")
SF = load("raw_side_faces.json")
ML = load("raw_mates_load.json")
PRE = load("raw_preload.json")
PREB = load("raw_preload_bodies.json")
STRB = load("raw_string_bodies.json")
DIMS = load("raw_dims.json")
TR = json.load(open(PACK / "transforms.json", encoding="utf-8"))


def ycyl(comp, d, near=None, tol=0.01):
    """y-axis cylinder centres (x, z) of `comp` with diameter d (B, mm)."""
    out = []
    for c in SA[comp]["cyl"]:
        if abs(abs(c["a"][1]) - 1) < 1e-4 and abs(c["d"] - d) < tol:
            p = (c["o"][0], c["o"][2])
            if near is None or math.dist(p, near) < 1.0:
                out.append(p)
    uniq = []
    for p in out:
        if all(math.dist(p, q) > 1e-3 for q in uniq):
            uniq.append(p)
    return uniq


def one(comp, d, near):
    c = ycyl(comp, d, near)
    if len(c) != 1:
        FAILS.append(f"cylinder d{d} near {near} on {comp}: found {c}")
        return list(near)
    return [round(c[0][0], 4), round(c[0][1], 4)]


def faces(comp):
    return SF[comp]


def sample(seg, n=200):
    if seg["type"] == "line":
        return [tuple(seg["p0"]), tuple(seg["p1"])]
    if seg["type"] == "polyline":
        return [tuple(p) for p in seg["pts"]]
    c, r = seg["c"], seg["r"]
    if seg["type"] == "circle":
        return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    a0 = math.atan2(seg["p0"][1] - c[1], seg["p0"][0] - c[0])
    sp = math.radians(seg["span_deg"]) * (1 if seg["ccw"] else -1)
    return [(c[0] + r * math.cos(a0 + sp * i / n), c[1] + r * math.sin(a0 + sp * i / n)) for i in range(n + 1)]


def outer_loop(comp, y):
    for f in faces(comp):
        if abs(f["y"] - y) < 1e-3:
            for lp in f["loops"]:
                if lp["outer"]:
                    return lp["segments"]
    FAILS.append(f"no outer loop on {comp} at y {y}")
    return []


def loop_pts(segs, n=200):
    pts = []
    for s in segs:
        pts.extend(sample(s, n))
    return pts


def bad_polylines(segs):
    """Spline edges whose tessellated ends do not meet a neighbouring vertex (the API tessellation went astray)."""
    ends = []
    for s in segs:
        if s["type"] in ("line", "arc"):
            ends += [s["p0"], s["p1"]]
        elif s["type"] == "polyline":
            ends += [s["pts"][0], s["pts"][-1]]
    bad = []
    for s in segs:
        if s["type"] == "polyline":
            for e in (s["pts"][0], s["pts"][-1]):
                if sorted(math.dist(e, q) for q in ends)[1] > 1e-3:
                    bad.append(s)
                    break
    return bad


def ylevels(comp):
    return sorted({f["y"] for f in faces(comp)})


# ------------------------------------------------------------------ frame check
LANDMARKS = {
    "nut pivot": ("A. Slider-1/NutV2-1", 3.0, (-185.99, 16.0)),
    "sear pivot": ("A. Slider-1/Sear-1", 3.0, (-195.09, 14.31)),
    "trigger pivot": ("A. Slider-1/TriggerLeft-1", 3.0, (-215.89, 6.0)),
    "lever pivot": ("A. Arm-1/PlateArm-1", 3.05, (-229.89, 6.0)),
}
frame_rows = {}
for k, (comp, d, ref) in LANDMARKS.items():
    p = one(comp, d, ref)
    frame_rows[k] = {"component": comp, "feature": f"cylindrical face d{d}, axis along y", "cad_B": p,
                     "reference_B": list(ref), "residual_mm": round(math.dist(p, ref), 4)}
frame = {
    "claim": "PX2 world in the Load configuration = frame B (identity); Preload world = B shifted in x",
    "landmarks_Load": frame_rows,
    "max_residual_mm": max(v["residual_mm"] for v in frame_rows.values()),
    "note": "residual is the 2-decimal rounding of the reference values (CAD x = -x.x867); same as CAD-00/CAD-01",
}
# Preload -> B from the body plate
tl = TR["components"]["A. Slider-1/SliderBody_MidPlateV2-1"]["Load"]["T_mm"]
tp = [x * 1000 for x in PRE["T"]["A. Slider-1/SliderBody_MidPlateV2-1"][9:12]]
pre_dx = round(tl[0] - tp[0], 4)
frame["preload_to_B"] = {"x_B": f"x_preload + {pre_dx}", "y, z": "unchanged",
                         "from": "SliderBody_MidPlateV2-1 origin, Load vs Preload solve (this read)",
                         "dy_dz_mm": [round(tl[1] - tp[1], 6), round(tl[2] - tp[2], 6)]}
CHECKS = [check("frame_residual_below_0.004mm", frame["max_residual_mm"] < 0.004, str(frame["max_residual_mm"])),
          check("preload_rigid_shift_only", max(abs(v) for v in frame["preload_to_B"]["dy_dz_mm"]) < 1e-6,
                str(frame["preload_to_B"]["dy_dz_mm"]))]

# ------------------------------------------------------------------ linkage
P = one("A. Arm-1/PlateArm-1", 3.05, (-229.89, 6.0))
Cp = one("A. Arm-1/PlateArm-1", 3.0, (-144.13, -4.55))
S = one("A. Arm-1/PlateMidarmV2-2", 3.1, (-19.18, 6.0))
F = one("A. Slider-1/PlateSliderV3-4", 3.0, (1.285, -4.113))
K = one("A. Slider-1/PlateSliderV3-4", 3.0, (-7.11, 7.93))
Cm = one("A. Arm-1/PlateMidarmV2-2", 3.1, (-144.13, -4.55))
d6 = DIMS["PlateArm_D6"][0][3]
d14 = DIMS["PlateMidarmV2_D14"][0][3]
R_geo = math.dist(P, Cp)
L_geo = math.dist(Cm, S)
alpha_stow = -math.degrees(math.atan2(Cp[1] - P[1], Cp[0] - P[0]))
CHECKS += [check("crank_R_dim_vs_geometry", abs(R_geo - d6) < 0.002, f"{R_geo:.4f} vs {d6}"),
           check("midarm_L_dim_vs_geometry", abs(L_geo - d14) < 0.002, f"{L_geo:.4f} vs {d14}"),
           check("crank_pin_shared_by_lever_and_midarm", math.dist(Cp, Cm) < 1e-3, f"{math.dist(Cp, Cm):.5f}")]

# carriage frame C at stow
v = (F[0] - S[0], F[1] - S[1])
tilt = math.degrees(math.atan2(v[1], v[0]) - math.atan2(11.0, math.sqrt(v[0] ** 2 + v[1] ** 2 - 121.0)))


def to_C(p, rear=S, th=tilt):
    t = math.radians(th)
    dx, dz = p[0] - rear[0], p[1] - rear[1]
    return (dx * math.cos(t) + dz * math.sin(t), -dx * math.sin(t) + dz * math.cos(t))


linkage = {
    "provenance": "CAD (dimensions and hole axes read from the model, Load = saved stow pose)",
    "crank_R_mm": {"value": d6, "source": "D6@Sketch1@PlateArm", "geometry_check": round(R_geo, 4)},
    "midarm_L_mm": {"value": d14, "source": "D14@Sketch1@PlateMidarmV2", "geometry_check": round(L_geo, 4)},
    "lever_pivot_B": {"value": P, "source": "PlateArm-1 d3.05 bore; 3x33 Dowel-1 (A. Arm); PX2 mate Concentric1 to OutPlateV2"},
    "pins_at_stow_B": {
        "crank_pin": {"value": Cp, "source": "PlateArm-1 d3.0 / PlateMidarmV2 d3.1 bores, 3x27 Dowel-1"},
        "rear_pin": {"value": S, "source": "PlateMidarmV2-2 d3.1 bore, PlateSliderV3-4 d3.0 bore, 3x33 Dowel-2 (A. Slider)"},
        "front_pin": {"value": F, "source": "PlateSliderV3-4 d3.0 bore, 3x33 Dowel-1 (A. Slider)"},
        "closer_rod": {"value": K, "source": "PlateSliderV3-4 d3.0 bore, 3x7.5 Dowel-1/-2"},
    },
    "alpha_stow_deg": {"value": round(alpha_stow, 4), "source": "derived: angle at the lever pivot between crank and +x (rear pin line z 6)"},
    "carriage_tilt_stow_deg": {"value": round(tilt, 4), "source": "derived: rear->front pin vector vs its upright direction (20, 11)"},
    "pin_pitch_mm": {"value": round(math.dist(S, F), 4), "source": "derived: |front - rear pin|"},
    "front_pin_C": {"value": r4(to_C(F)), "source": "derived: front pin in carriage frame C"},
    "closer_rod_C": {"value": r4(to_C(K)), "source": "derived: closer rod in carriage frame C"},
}

# ------------------------------------------------------------------ slots and pin paths
MID, OUTP = "A. Slider-1/SliderBody_MidPlateV2-1", "A. Slider-1/SliderBody_OutPlateV2-1"
slot_ends = {
    "rear_slot_rear_end": one(OUTP, 4.2, (-184.97, 6.0)),
    "rear_slot_front_end": one(OUTP, 4.2, (-17.73, 6.0)),
    "front_slot_rear_end_OutPlate": one(OUTP, 4.2, (-164.97, 17.0)),
    "front_slot_rear_end_MidPlate": one(MID, 4.2, (-179.65, 17.0)),
    "front_curve_end_cap": one(OUTP, 4.266, (0.906, -5.514)),
    "closer_branch_end_cap_MidPlate": one(MID, 4.287, (-6.351, 6.684)),
}
mid_faces = faces(MID)
slot_loops = []
for f in mid_faces:
    for lp in f["loops"]:
        if not lp["outer"]:
            xs = [p[0] for s in lp["segments"] for p in sample(s, 20)]
            if max(xs) - min(xs) > 50:
                slot_loops.append({"face_y": f["y"], "x_range": r4([min(xs), max(xs)]), "segments": lp["segments"],
                                   "unreliable_spline_edges": len(bad_polylines(lp["segments"]))})
arcs_front = sorted({(s["r"], tuple(s["c"])) for L in slot_loops for s in L["segments"] if s["type"] == "arc" and s["r"] > 10},
                    key=lambda t: t[0])
c0 = None
for r, c in arcs_front:
    if abs(r - 14.9) < 1e-3:
        c0 = list(c)
CHECKS.append(check("front_curve_inner_wall_R14.9_found", c0 is not None, str(arcs_front)))
c0 = c0 or [-15.21, 0.0]
pin_paths = {
    "provenance": "derived from CAD slot geometry: pin-centre travel = slot end-cap centre -/+ 1.45 (7.1 slider in 4.2 slot); arc centre from the R14.9 inner wall",
    "rear": {"type": "line", "z": 6.0, "x_from": round(slot_ends["rear_slot_rear_end"][0] + 1.45, 4),
             "x_to": round(slot_ends["rear_slot_front_end"][0] - 1.45, 4),
             "source": "OutPlateV2 rear slot end caps d4.2"},
    "front": {"straight": {"z": 17.0, "x_from": round(slot_ends["front_slot_rear_end_OutPlate"][0] + 1.45, 4), "x_to": c0[0]},
              "arc": {"c": r4(c0), "r": round(math.dist(c0, F), 4), "end_B": F,
                      "sweep_deg": round(math.degrees(math.atan2(17.0 - c0[1], 0) - math.atan2(F[1] - c0[1], F[0] - c0[0])), 4)},
              "source": "OutPlateV2 front slot rear cap d4.2; MidPlateV2 inner wall R14.9 centre; stow front pin = path end (FrontPin_PathMate on SketchPinPaths)"},
    "closer_rod_rear_extension_MidPlate_x_from": round(slot_ends["front_slot_rear_end_MidPlate"][0] + 1.45, 4),
    "mates": "A. Slider FrontPin_PathMate and RearPin_PathMate (2x2 Oblong Slider-1/-2 on SliderBody_OutPlateV2-1 path sketch), RearPin_TravelLimit (limit distance, current 164.342 mm, limits not read)",
}
slots = {
    "provenance": "CAD: inner loops of SliderBody_MidPlateV2-1 side faces (true lines/arcs, B x,z) and slot end-cap cylinders",
    "slot_width_mm": 4.2,
    "end_caps_B": slot_ends,
    "front_curve_walls": [{"r": r, "c": list(c)} for r, c in arcs_front],
    "midplate_slot_loops": slot_loops,
}
CHECKS.append(check("rear_path_matches_handoff", abs(pin_paths["rear"]["x_from"] + 183.52) < 0.01 and abs(pin_paths["rear"]["x_to"] + 19.18) < 0.01,
                    f'{pin_paths["rear"]["x_from"]} {pin_paths["rear"]["x_to"]}'))
CHECKS.append(check("front_arc_R17", abs(pin_paths["front"]["arc"]["r"] - 17.0) < 0.01, str(pin_paths["front"]["arc"]["r"])))

# ------------------------------------------------------------------ nut pivot discrepancy
NUT = "A. Slider-1/NutV2-1"
nutp = one(NUT, 3.0, (-185.99, 16.0))
nut_outline = outer_loop(NUT, 3.4)
sim_nut = None
try:
    sim_nut = json.load(open(Path.home() / "OneDrive/PX2/Handoff_2026-11-29/data/latch_config_new_carriage_nut_frame.json"))["nut"]["poly"]
except OSError:
    pass
nut_cmp = None
if sim_nut:
    pts = loop_pts(nut_outline)
    res = {}
    for dz in (0.0, 1.0):
        cad = [(-185.99 - p[0], p[1] - 17.0 + dz) for p in pts]
        dd = [min(math.dist(q, c) for c in cad) for q in sim_nut]
        res[f"cad_outline_shifted_up_{dz}mm"] = {"sim_to_cad_mean_mm": round(sum(dd) / len(dd), 3), "sim_to_cad_max_mm": round(max(dd), 3)}
    nut_cmp = res
nut_pivot = {
    "value_B": nutp,
    "source": "NutV2-1 d3.0 bore; the M3x35-23-1 screw and the d3.0 holes of SliderBody_MidPlateV2-1, MirrorSliderBody_MidPlateV2-2, SliderBody_OutPlateV2-1 and both SliderBody_MidPlate2 are coaxial with it",
    "provenance": "CAD",
    "discrepancy_1mm": {
        "status": "explained",
        "cad": "z 16.0 (N(0, -1.0))",
        "simulator": "the latch simulator (Handoff data/latch_config_*_nut_frame.json) pivots the nut at N(0,0) = B z 17.0",
        "finding": "the simulator's nut polygon sits where the CAD nut is: in N, its points lie on average 0.25 mm (max 0.61) from the CAD outline at the CAD position, and 0.50 (max 1.53) if the CAD outline is moved up 1 mm to put its bore at N(0,0). So the outline was taken at the right place and only the pivot point was set to the N-frame origin instead of the bore. The sear and trigger pivots convert exactly, so the frame itself is right.",
        "resolution": "use the CAD bore B(-185.99, 16.00) = N(0, -1.0) as the nut pivot. The 17.0 value is a simulator configuration error, not a CAD error. Latch results computed about N(0,0) rotate the right outline about the wrong point.",
        "comparison": nut_cmp,
    },
}

# ------------------------------------------------------------------ latch polygons
for _c, _y in [(NUT, 3.4), ("A. Slider-1/Sear-1", 5.25), ("A. Slider-1/TriggerLeft-1", 5.25), ("A. Slider-1/TriggerRight-1", -5.25), ("A. Slider-1/PlateSliderV3-4", 10.0), ("A. Arm-1/ArmSpacer-1", 4.5)]:
    CHECKS.append(check(f"closed_loop_{_c.split('/')[-1]}_y{_y}", not bad_polylines(outer_loop(_c, _y)), "spline edges with loose ends"))
latch = {"provenance": "CAD: outer loop of one y-face per part, true lines and arcs in B (x, z); arcs carry c, r, p0, p1, pm, ccw, span_deg",
         "parts": {}}
for comp, y, role in [(NUT, 3.4, "nut, face at y +3.4 (boss 6.8, MidPlane)"),
                      ("A. Slider-1/Sear-1", 5.25, "sear, face at y +5.25"),
                      ("A. Slider-1/TriggerLeft-1", 5.25, "trigger left half, outer face y +5.25"),
                      ("A. Slider-1/TriggerRight-1", -5.25, "trigger right half, outer face y -5.25")]:
    latch["parts"][comp.split("/")[-1]] = {"role": role, "face_y": y, "y_levels": ylevels(comp), "outer_loop": outer_loop(comp, y)}

# ------------------------------------------------------------------ contact and radius readings
sear_pts = loop_pts(outer_loop("A. Slider-1/Sear-1", 5.25), 400)
nut_pts = loop_pts(nut_outline, 400)
best = min(((math.dist(a, b), a, b) for a in nut_pts for b in sear_pts), key=lambda t: t[0])
spv = one("A. Slider-1/Sear-1", 3.0, (-195.09, 14.31))
nut_sear = {
    "min_gap_mm_in_saved_pose": round(best[0], 4),
    "nut_point_B": r4(best[1]), "sear_point_B": r4(best[2]),
    "radius_from_nut_pivot_mm": round(math.dist(best[1], nutp), 4),
    "radius_from_sear_pivot_mm": round(math.dist(best[2], spv), 4),
    "provenance": "derived from CAD outlines in the saved Load pose. Nut and sear are rotationally free in the CAD (CAD-01): this is the contact in the pose as saved, not a solved latched pose",
}
# trigger finger pad: lowest-front region of the trigger outline; report the radius span of the front face below the pivot
tpv = one("A. Slider-1/TriggerLeft-1", 3.0, (-215.89, 6.0))
trig = outer_loop("A. Slider-1/TriggerLeft-1", 5.25)
pad = []
for s in trig:
    pts = sample(s, 40)
    if all(p[1] < tpv[1] - 10 for p in pts) and s["type"] in ("arc", "line"):
        pad.append((s, [math.dist(p, tpv) for p in pts]))
trig_ext = max((max(r) for _, r in pad), default=None)
finger = {
    "pivot_B": tpv,
    "lowest_point_B": r4(min(loop_pts(trig), key=lambda p: p[1])),
    "max_radius_below_pivot_mm": round(trig_ext, 4) if trig_ext else None,
    "segments_below_pivot_minus_10": [{"seg": s, "radius_range_mm": [round(min(r), 3), round(max(r), 3)]} for s, r in pad],
    "status": "partial",
    "note": "the CAD has no feature named as finger pad; the trigger outline below the pivot is listed with each segment's radius range from the pivot. Which segment the finger bears on is a TRIG decision. Trigger v3.1 (CAD-05) will replace this part.",
    "provenance": "derived from CAD outline",
}

# string seat in the carriage hooks: concave arcs of PlateSliderV3 above the upright z 15 in C
psv = outer_loop("A. Slider-1/PlateSliderV3-4", 10.0)
hook_arcs = []
for s in psv:
    if s["type"] == "arc":
        cC = to_C(s["c"])
        if cC[1] > 15 and cC[0] < 2:
            hook_arcs.append({"r": s["r"], "c_C": r4(cC), "c_B_stow": s["c"], "ccw": s["ccw"], "span_deg": s["span_deg"]})
string_seat = {
    "handoff_value_C": [-2.8, 19.5],
    "hook_arcs_in_C": hook_arcs,
    "provenance": "derived: PlateSliderV3-4 outer loop (face y 10.0) mapped into carriage frame C with the stow rear pin and tilt above",
    "note": "the seat is the hook arc the Ø3 string bears on; its centre in C is the string centre when seated. The arc nearest the handoff value is reported as `value_C`.",
}
seat_arcs = [a for a in hook_arcs if abs(a["r"] - 1.5) < 1e-3]
if len(seat_arcs) == 2:
    a, b = seat_arcs[0]["c_C"], seat_arcs[1]["c_C"]
    h = (-2.8, 19.5)
    ux, uz = b[0] - a[0], b[1] - a[1]
    t = ((h[0] - a[0]) * ux + (h[1] - a[1]) * uz) / (ux * ux + uz * uz)
    foot = (a[0] + t * ux, a[1] + t * uz)
    string_seat["seat_channel_C"] = {"axis_from": a, "axis_to": b, "width_mm": 3.0,
                                     "description": "two R1.5 quarter arcs joined by straight walls: a 3 mm channel; a seated Ø3 string centre lies on this axis"}
    string_seat["handoff_point_on_axis_t"] = round(t, 4)
    string_seat["handoff_point_distance_from_axis_mm"] = round(math.dist(h, foot), 4)
    string_seat["value_C"] = r4(foot)
    string_seat["note"] = "value_C is the point of the channel axis nearest the handoff value; where along the channel the string bears depends on the string angle, not fixed by the CAD"
else:
    FAILS.append(f"string seat: expected two R1.5 hook arcs, found {seat_arcs}")

# ------------------------------------------------------------------ y extents
def yr(comp):
    lv = ylevels(comp)
    return [min(lv), max(lv)]


y_ext = {
    "provenance": "CAD: levels of the planar faces normal to y",
    "2x2_Oblong_Slider_front_pin_+y": {"y": yr("A. Slider-1/2x2 Oblong Slider-1"), "outer_end_y": max(yr("A. Slider-1/2x2 Oblong Slider-1"))},
    "2x2_Oblong_Slider_rear_pin_+y": {"y": yr("A. Slider-1/2x2 Oblong Slider-2"), "outer_end_y": max(yr("A. Slider-1/2x2 Oblong Slider-2"))},
    "4.3x0_Oblong_Slider_rear_pin_+y": {"y": yr("A. Slider-1/4.3x0 Oblong Slider-2"), "inner_end_y": min(yr("A. Slider-1/4.3x0 Oblong Slider-2"))},
    "PlateSliderV3-4": {"y": yr("A. Slider-1/PlateSliderV3-4"), "thickness": round(max(yr("A. Slider-1/PlateSliderV3-4")) - min(yr("A. Slider-1/PlateSliderV3-4")), 4)},
    "PlateSliderV3_M-2": {"y": yr("A. Slider-1/PlateSliderV3_M-2")},
    "PlateMidarmV2-2": {"y_levels": ylevels("A. Arm-1/PlateMidarmV2-2")},
    "PlateMidarmV2_M-1": {"y_levels": ylevels("A. Arm-1/PlateMidarmV2_M-1")},
    "PlateArm-1": {"y_levels": ylevels("A. Arm-1/PlateArm-1")},
    "NutV2-1": {"y_levels": ylevels(NUT)},
    "BoltGuide-1": {"y_levels": ylevels("A. Slider-1/BoltGuide-1")},
    "mirror_side_from_boxes": {k.split("/")[-1]: [SA[k]["box_mm"][1], SA[k]["box_mm"][4]] for k in
                               ["A. Slider-1/2x2 Oblong Slider-3", "A. Slider-1/2x2 Oblong Slider-4", "A. Slider-1/4.3x0 Oblong Slider-3"]},
}

# ------------------------------------------------------------------ lever grip
arm_sp = outer_loop("A. Arm-1/ArmSpacer-1", 4.5)
asp = loop_pts(arm_sp, 100)
# polygon centroid (shoelace on the sampled loop)
A = cx = cz = 0.0
for (x0, z0), (x1, z1) in zip(asp, asp[1:] + asp[:1]):
    cr = x0 * z1 - x1 * z0
    A += cr; cx += (x0 + x1) * cr; cz += (z0 + z1) * cr
A /= 2; cx /= 6 * A; cz /= 6 * A
arm_pts = []
arm_bad = 0
for f in faces("A. Arm-1/PlateArm-1"):
    for lp in f["loops"]:
        if lp["outer"]:
            bad = bad_polylines(lp["segments"])
            arm_bad += len(bad)
            arm_pts += loop_pts([sg for sg in lp["segments"] if sg not in bad], 100)
grip = {
    "proposed_grip_point_B": [round(cx, 4), round(cz, 4)],
    "definition": "centroid of the ArmSpacer-1 side profile (face y +4.5): the only cross-member between the two lever plates at the tip, i.e. where a hand pulling the lever closes on it",
    "radius_from_lever_pivot_mm": round(math.dist((cx, cz), P), 4),
    "armspacer_radius_range_mm": [round(min(math.dist(p, P) for p in asp), 4), round(max(math.dist(p, P) for p in asp), 4)],
    "plate_arm_farthest_point_mm": round(max(math.dist(p, P) for p in arm_pts), 4),
    "plate_arm_farthest_note": f"from the line/arc/spline edges of all PlateArm-1 outer loops; {arm_bad} spline edges whose API tessellation did not close the loop were left out (the CORE value 227.462 is the farthest vertex)",
    "armspacer_screw_axes_B": [one("A. Arm-1/ArmSpacer-1", 3.1, (-8.70, -6.76)), one("A. Arm-1/ArmSpacer-1", 3.1, (-14.90, -6.80))],
    "pose": "stow (saved Load pose)",
    "provenance": "derived from CAD geometry; the choice of ArmSpacer centroid as the hand's line of action is an assumption (no grip feature exists in the CAD)",
}

# ------------------------------------------------------------------ materials
MAT_RAW = {
    "NutV2": "6061-T6 (SS)", "Sear": "6061-T6 (SS)", "TriggerLeft": "6061-T6 (SS)", "TriggerRight": "6061-T6 (SS)",
    "PlateMidarmV2": "7075-T6 (SN)", "PlateMidarmV2_M": "7075-T6 (SN)", "PlateArm": "6061-T6 (SS)", "ArmSpacer": "6061-T6 (SS)",
    "PlateSliderV3": "6061-T6 (SS)", "LeftCam": "6061-T6 (SS)", "25mm Limb": "GFRP UD glass-epoxy (bow limb)",
}
materials = {
    "provenance": "CAD material assignment (IPartDoc.GetMaterialPropertyName2, configuration Default), reported as assigned, not corrected",
    "assigned": {k: {"material": v, "database": "PX2 Materials" if "GFRP" in v else "SOLIDWORKS Materials"} for k, v in MAT_RAW.items()},
    "twin_differs": "twin: nut 7075-T6, sear 4140 steel. CAD: both 6061-T6 (SS). Not corrected here (Nut/Sear are off limits until TRIG-10).",
}

# limb: width from the CAD-01 mesh in the part frame, E from the material card
def stl_extents(path):
    b = path.read_bytes()
    n = struct.unpack_from("<I", b, 80)[0]
    lo = [1e9] * 3; hi = [-1e9] * 3
    for i in range(n):
        off = 84 + i * 50 + 12
        for k in range(3):
            v3 = struct.unpack_from("<3f", b, off + 12 * k)
            for j in range(3):
                lo[j] = min(lo[j], v3[j]); hi[j] = max(hi[j], v3[j])
    return lo, hi


limb_mesh = PACK / TR["components"]["A. Riser-1/25mm Limb-1"]["mesh"]
lo, hi = stl_extents(limb_mesh)
ext = sorted(round(hi[j] - lo[j], 3) for j in range(3))
limb = {
    "part_frame_extents_mm_sorted": ext,
    "width_mm": ext[0], "thickness_mm": None,
    "thickness_note": "not readable from the bounding box of a bent limb (the two larger extents are the curved length and its sagitta); TRANSLATION_SHEET gives a 25 x 5 stadium",
    "source": f"CAD-01 mesh {limb_mesh.name} (part frame bounding box; tessellation 0.1 mm class)",
    "material": "GFRP UD glass-epoxy (bow limb), PX2 Materials.sldmat",
    "material_card": {"EX_GPa": 40.0, "NUXY": 0.28, "DENS_kg_m3": 1900, "SIGXT_MPa": 900,
                      "card_source_text": "Typical unidirectional E-glass/epoxy bow laminate, fibre direction"},
    "provenance": "width/thickness: CAD; E and strength: assumed (a typical-value card typed into the CAD material, not a measurement of the strip)",
}

# ------------------------------------------------------------------ strings, cams
AREA = math.pi * 1.5 ** 2
PERIM = 2 * math.pi * 1.5


def string_rows(bodies, T=None):
    rows = []
    for b in bodies:
        rows.append({"volume_mm3": b["vol_mm3"], "length_from_volume_mm": round(b["vol_mm3"] / AREA, 3),
                     "length_from_lateral_area_mm": round(b["area_mm2"] / PERIM, 3)})
    return rows


def box_B_from_part(box, R=None):
    # string parts: world = (-y_part, x_part, z_part) (R rows [0,1,0],[-1,0,0],[0,0,1]), T = 0
    x0, y0, z0, x1, y1, z1 = box
    return {"x": r4([-y1, -y0]), "y": r4([x0, x1]), "z": r4([z0, z1])}


strings = {
    "provenance": "CAD: in-context string bodies (Ø3 sweep). Lengths derived as volume / (pi 1.5^2) and as lateral area / (2 pi 1.5); the two bound the centreline length (the sweep ends are not planar caps)",
    "Load": {
        "primary": {"bodies": string_rows(STRB["LoadPrimaryString^PX2-1"]["bodies"]),
                    "box_B": box_B_from_part(STRB["LoadPrimaryString^PX2-1"]["bodies"][0]["box_part_mm"])},
        "secondary": {"bodies": string_rows(STRB["LoadSecondaryString^PX2-1"]["bodies"]),
                      "box_B": [box_B_from_part(b["box_part_mm"]) for b in STRB["LoadSecondaryString^PX2-1"]["bodies"]]},
    },
    "Preload_in_B": {
        "primary": {"bodies": string_rows(PREB["PreloadPrimaryString^PX2-1"]["bodies"]),
                    "z": r4([PREB["PreloadPrimaryString^PX2-1"]["box_world_mm"][2], PREB["PreloadPrimaryString^PX2-1"]["box_world_mm"][5]])},
        "secondary": {"bodies": string_rows(PREB["PreloadSecondaryString^PX2-1"]["bodies"]),
                      "z": r4([PREB["PreloadSecondaryString^PX2-1"]["box_world_mm"][2], PREB["PreloadSecondaryString^PX2-1"]["box_world_mm"][5]])},
    },
    "anchors": {
        "string_at_nut_Load_B_x": round(-STRB["LoadPrimaryString^PX2-1"]["bodies"][0]["box_part_mm"][4] + 1.5, 3),
        "secondary_string_rear_end_Load_B_x": round(-STRB["LoadSecondaryString^PX2-1"]["bodies"][0]["box_part_mm"][4] + 1.5, 3),
        "status": "partial",
        "note": "the anchor points are defined in the in-context string sketches (LoadPrimaryString Sketch2, LoadSecondaryString Sketch2/Sketch3/3DSketch1). Their segments could not be read through this API binding (ISketchLine cast: 'Member not found'); only segment lengths and the 3D sketch line were read. Extents above are the body boxes (string centre = box edge -/+ 1.5). The cable posts are in 2026-11-30_trigger_zone_envelope.json.",
        "secondary_3DSketch1_line_B": {"p0": [-175.1242, 32.7136, 20.0], "p1": [-79.589, 69.5503, 21.1689],
                                       "source": "LoadSecondaryString 3DSketch1 (part coords mapped with world = (-y, x, z))"},
    },
}
cam_load_T = TR["components"]["A. Cam-1/LeftCam-1"]["Load"]["T_mm"]
cam_pre_T = [x * 1000 for x in PRE["T"]["A. Cam-1/LeftCam-1"][9:12]]
cam_z = {
    "LeftCam_origin_z": {"Load": round(cam_load_T[2], 4), "Preload": round(cam_pre_T[2], 4), "delta": round(cam_pre_T[2] - cam_load_T[2], 4)},
    "string_z_band": {"Load_primary": strings["Load"]["primary"]["box_B"]["z"], "Preload_primary": strings["Preload_in_B"]["primary"]["z"]},
    "cause": {
        "Load": "PX2 mate Parallel2 (25mm Limb-2 face z 14.3003 parallel to LimbClamp-2 face z 14.1790, 0.1213 mm apart, no contact); the cam-tip z is set by Concentric19 (25mm Limb-1 hole on LimbClampSpacer-1)",
        "Preload": "PX2 mate Coincident18 (25mm Limb Preload-3 face on LimbClamp-2 face, contact); Concentric10 (Limb Preload-1 hole on LimbClamp-1)",
        "gap_mm": 0.1213,
        "reading": "error, not design: in Load the limb clamp floats 0.12 mm off the limb face it clamps. The Load limb hole and the Load limb face disagree by 0.12 mm in z relative to the clamp; a physical clamp sits on the face, as Preload models it. The Preload values (string z 24.0..27.0, centre 25.5) are the consistent ones.",
    },
    "provenance": "CAD (mates and transforms read; Preload solve discarded)",
}

# ------------------------------------------------------------------ midarm and handles offsets
midarm_handles = {
    "midarm_pair": {
        "cad": "PlateMidarmV2-2 y levels " + str(ylevels("A. Arm-1/PlateMidarmV2-2")) + "; PlateMidarmV2_M-1 " + str(ylevels("A. Arm-1/PlateMidarmV2_M-1")),
        "made_by": "A. Arm mate Coincident3 (PlateMidarmV2-2 face at y 0.5 on PlateMidarmV2_M-1 face: the plates are face to face, no gap) and A. Arm mate Distance1 = 0.55 mm (PlateMidarmV2-2 outer face y 6.95 to PlateArm-1 face y 7.5). The lever plates are symmetric (PlateArm-1 y 4.5..16.9, PlateArm_ M-1 mirror). Nothing ties the pair to the centre plane.",
        "per_plate": "Boss-Extrude1 D1 5.5 + Boss-Extrude2 0.95 = 6.45; cut to 2.5 at the rear-pin end (Cut-Extrude8)",
        "reading": "no centre gap: as designed (two plates mated face to face on shared pins). The +0.5 mm offset: reads as an error. It is a by-product of the typed Distance1 0.55; Distance1 = 1.05 would put the joint face at y 0.0. The offset is also why the stow interference with the body mid plates is asymmetric (41.9 mm3 on +y vs 8.5 mm3 on -y, envelope snapshot 2026-11-30).",
        "twin": "two 2.5 mm plates mirrored about y 0 with a 1 mm gap: matches neither side of the CAD (CAD +y plate 0.5..3.0 equals the twin's +y plate; the -y plate is at -2.0..0.5, not -3.0..-0.5)",
    },
    "handles": {
        "cad": "HandleLeft-1 y 10.5..23.5, HandleRight-1 -23.6..-10.6, HandleMiddle-1 -10.6..10.5",
        "made_by": "HandleMiddle D1@Boss-Extrude1 = 21.1 mm (mid-plane in A. Handles, faces at +-10.55), while the body rear plates span 21.0 (SliderBody_MidPlate2 outer faces +-10.5). PX2 mate Coincident5 puts HandleLeft-1's inner face on SliderBody_MidPlate2-1 at y +10.5, so A. Handles sits 0.05 mm toward -y.",
        "reading": "the 0.1 mm extra width of HandleMiddle may be an intended clearance; the one-sided mate that turns it into a 0.05 mm shift is a modelling choice, not a design intent. Physically the handle halves clamp HandleMiddle (21.1) and leave 0.1 mm between them and the body plates. Not significant for any twin value at 0.05 mm, but it should be centred (or HandleMiddle set to 21.0) before a drift tolerance below 0.05 is used.",
    },
    "provenance": "CAD (mates, dimensions); readings are the CAD lane's judgement, no edit made",
}

# ------------------------------------------------------------------ PX2 mate suppression by configuration
mates_cfg = {}
for r in ML["PX2"]:
    mates_cfg[r["name"]] = {"type": r["type_name"], "Load": "suppressed" if r["suppressed"] else "active"}
for r in PRE["mates"]:
    mates_cfg.setdefault(r["name"], {"type": r["type"]})["Preload"] = "suppressed" if r["suppressed"] else "active"

# ------------------------------------------------------------------ full-draw pose
ALPHA_FD = 133.6
G = json.load(open(PACK / "groups.json", encoding="utf-8"))["groups"]


def rot(th_deg):
    t = math.radians(th_deg)
    c, s = math.cos(t), math.sin(t)
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]  # row-vector rotation in the (x, z) plane, ccw (x right, z up)


def ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


def motion(a, a2, th):
    """Rigid motion p' = p.Q + d (row vectors) turning by th about y and taking point a (x,z) to a2."""
    Q = rot(th)
    a3 = [a[0], 0.0, a[1]]
    ap = [sum(a3[i] * Q[i][j] for i in range(3)) for j in range(3)]
    d = [a2[0] - ap[0], 0.0, a2[1] - ap[2]]
    return Q, d


def apply(Rrow, T, Q, d):
    Rm = [Rrow[0:3], Rrow[3:6], Rrow[6:9]]
    R2 = [[sum(Rm[i][k] * Q[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    T2 = [sum(T[k] * Q[k][j] for k in range(3)) + d[j] for j in range(3)]
    return [round(x, 12) for row in R2 for x in row], [round(x, 6) for x in T2]


thC = -ALPHA_FD
C1 = (P[0] + d6 * math.cos(math.radians(thC)), P[1] + d6 * math.sin(math.radians(thC)))
S1 = (C1[0] + math.sqrt(d14 ** 2 - (S[1] - C1[1]) ** 2), S[1])
pitch = math.dist(S, F)
F1 = (S1[0] + math.sqrt(pitch ** 2 - 11.0 ** 2), 17.0)
moves = {}
moves["lever"] = motion(P, P, thC - ang((Cp[0] - P[0], Cp[1] - P[1])))
moves["midarm"] = motion(Cp, C1, ang((S1[0] - C1[0], S1[1] - C1[1])) - ang((S[0] - Cp[0], S[1] - Cp[1])))
thCar = ang((F1[0] - S1[0], F1[1] - S1[1])) - ang((F[0] - S[0], F[1] - S[1]))
moves["carriage"] = motion(S, S1, thCar)
fs = ycyl("A. Slider-1/2x2 Oblong Slider-1", 4.1)
fa = ang((fs[0][0] - fs[1][0], fs[0][1] - fs[1][1]))
fth = -fa
while fth > 90: fth -= 180
while fth < -90: fth += 180
moves["front_pin_sliders"] = motion(F, F1, fth)
moves["rear_pin_sliders"] = motion(S, S1, 0.0)
K1 = None
Qc, dc = moves["carriage"]
K1 = (K[0] * Qc[0][0] + K[1] * Qc[2][0] + dc[0], K[0] * Qc[0][2] + K[1] * Qc[2][2] + dc[2])
moves["closer_bushings"] = motion(K, K1, 0.0)  # Parallel14 keeps them square to A. Slider: translation only
fd_tf = {}
for gname, (Q, d) in moves.items():
    for m in G[gname]["members"]:
        t = TR["components"][m]["Load"]
        R2, T2 = apply(t["R_rowvec"], t["T_mm"], Q, d)
        fd_tf[m] = {"group": gname, "R_rowvec": R2, "T_mm": T2}
# checks: pins land on their paths
CHECKS += [
    check("fd_rear_pin_on_rear_path", pin_paths["rear"]["x_from"] - 1e-6 <= S1[0] <= pin_paths["rear"]["x_to"], f"x {S1[0]:.4f}"),
    check("fd_closer_rod_z17", abs(K1[1] - 17.0) < 0.005, f"{K1}"),
    check("fd_front_pin_on_straight", F1[0] <= c0[0], f"{F1}"),
    check("fd_rear_pin_x_vs_handoff_-180.8", abs(S1[0] + 180.8) < 0.2, f"{S1[0]:.4f}"),
]
bush_h = max(c[1] for c in ycyl("A. Slider-1/2x1 Oblong Slider Trimmed-1", 4.1)) - min(c[1] for c in ycyl("A. Slider-1/2x1 Oblong Slider Trimmed-1", 4.1)) + 4.1
full_draw = {
    "definition": f"crank angle alpha = {ALPHA_FD} deg (CAD_CHANGES_2026-11-29 sec. 1 full draw)",
    "method": "kinematic placement from CAD geometry, NOT a SolidWorks solve: lever turned about its pivot to alpha; rear pin placed on z 6 by closure with R = D6 and L = D14; midarm placed by its two pins; carriage upright (both pins on the straight slots, pitch from the CAD pins); front-pin sliders turned to lie along x; rear-pin sliders translated; closer bushings translated only (A. Slider Parallel14 keeps them square to the body). Other groups keep their Load transform.",
    "why_not_solved_in_SolidWorks": "the Load mates do not drive the linkage to an angle: the lever has no angle mate, the carriage is on path mates with a limit distance, and the midarm-to-carriage concentrics Concentric4/5 are suppressed in Load (Concentric24 midarm_M to the rear-pin dowel is the only joint). Reaching the pose in SolidWorks needs a temporary angle or distance mate on the lever (a mate edit). Placing transforms in memory on subassembly children was not attempted in this session after a SolidWorks hang.",
    "pins_B": {"crank_pin": r4(C1), "rear_pin": r4(S1), "front_pin": r4(F1), "closer_rod": r4(K1)},
    "rear_pin_x_vs_handoff": {"handoff": -180.8, "here": round(S1[0], 4)},
    "group_rotation_deg": {g: round(math.degrees(math.atan2(q[0][2], q[0][0])), 4) for g, (q, _) in moves.items()},
    "closer_bushing_warning": f"with Parallel14 the trimmed closer bushing keeps its stow orientation: its stadium is {bush_h:.2f} mm tall in z (end arcs d4.1 centred {abs(ycyl('A. Slider-1/2x1 Oblong Slider Trimmed-1', 4.1)[0][1]-ycyl('A. Slider-1/2x1 Oblong Slider Trimmed-1', 4.1)[1][1]):.2f} apart vertically). In the 4.2 mm straight slot at z 17 it cannot fit in that orientation. Either the bushing turns in service (Parallel14 is a modelling constraint) or the closer branch is wrong. Not resolved here; filed.",
    "transforms": fd_tf,
    "convention": "p_B = p_part . R + T (row vector), as CAD-01 transforms.json",
    "provenance": "derived from CAD geometry (no SolidWorks solve)",
}

# ------------------------------------------------------------------ assemble
snap = {
    "version": "2026-12-01_asbuilt",
    "task": "CAD-02",
    "provenance": {
        "text": "geometry read from the CAD, nothing measured (CadSnapshot layer). Values marked derived are computed from that geometry; the material card values are assumed.",
        "geometry": "CAD", "derived": "computed from CAD geometry, method given with each value", "material_cards": "assumed",
        "measured_values": 0,
    },
    "source": {
        "assembly": "OneDrive\\PX2\\Assemblies\\PX2.SLDASM (file time 2026-11-30 07:04, unchanged since CAD-00)",
        "opened": "read-only (OpenDoc6 options Silent|ReadOnly), configuration Load as saved; Preload shown once for the mate states and cam/string z, then CloseAllDocuments(True) and reopened; nothing saved",
        "load_pose_vs_CAD00": "202 resolved components, max |dR|,|dT| 5e-6 (identical)",
        "backup_zip": "OneDrive\\PX2\\_backups\\PX2_backup_2026-12-01_CAD-02_SW.zip (157 files, testzip None, sha256 0c6b1d17ae6df78a904ef1d8fa003780ee10b492fc0d9ba4b3b919f8baa5543e)",
        "raw": "data/cad_exports/2026-12-01_CAD-02_raw/",
        "builder": "data/cad_exports/tools/build_cad02.py",
    },
    "units": "mm, deg",
    "frame": frame,
    "linkage": linkage,
    "slots": slots,
    "pin_paths": pin_paths,
    "nut_pivot": nut_pivot,
    "latch_polygons": latch,
    "nut_sear_contact": nut_sear,
    "trigger_finger": finger,
    "string_seat": string_seat,
    "y_extents": y_ext,
    "lever_grip": grip,
    "materials": materials,
    "limb": limb,
    "strings": strings,
    "cam_and_string_z": cam_z,
    "midarm_and_handles_offsets": midarm_handles,
    "px2_mates_by_configuration": mates_cfg,
    "nut_stop_angles": {
        "status": "not read",
        "reason": "the CAD has no nut stop. NutV2 has one concentric and one lateral mate and nothing limits its rotation (CAD-01); no pin or face in the latch zone is placed as a stop. SliderBody_MidPlate2 has an empty d3.0 hole at B(-184.7863, 19.8156), 3.97 mm from the nut pivot, with no part in it: it may be a former stop-pin position. The 46 / -15 deg in the twin are assumed (HANDOFF sec. 2).",
        "empty_hole_B": [-184.7863, 19.8156],
    },
    "full_draw_pose": full_draw,
    "checks": CHECKS,
}

if __name__ == "__main__":
    OUT.write_text(json.dumps(snap, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}  checks {sum(c['pass'] for c in CHECKS)}/{len(CHECKS)}")
    for f in FAILS:
        print("FAIL", f)
    sys.exit(1 if FAILS else 0)
