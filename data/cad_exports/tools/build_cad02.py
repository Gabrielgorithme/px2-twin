"""Build data/cad_snapshots/2026-12-01_asbuilt.json from the raw SolidWorks reads of CAD-02.

    python data/cad_exports/tools/build_cad02.py

Inputs: data/cad_exports/2026-12-01_CAD-02_raw/*.json (read-only SolidWorks reads of PX2.SLDASM,
Load opened read-only; Preload switched once and discarded) and data/cad_exports/2026-11-30_v1/
transforms.json + meshes (CAD-01 pack, same saved CAD: Load pose identical to CAD-00 within 5e-6).
Every input is a committed file under data/ (no file outside the repository is read; a missing
input stops the build with an error). Deterministic. Frame B, mm, deg. No SolidWorks needed.

Rework after audit CAD-02.1 (2026-12-01): raw_*_v2.json are second reads of the same saved CAD
(string sketches through ISketch.GetLines2/GetArcs2, cable posts, limb dimensions, materials,
all component transforms, latch part features and faces). handoff_*.json are copies of two
files of Handoff_2026-11-29/data used only for comparisons.

Rework after audit CAD-02.2 (2026-12-01): raw_*_v3.json are third reads of the same saved CAD
(CableKnob faces with the cable groove, the faces of TriggerLeft Cut-Extrude3 and Sear
Cut-Extrude1, the secondary Sketch2 splines with their end points, the relations of the primary
Sketch2). handoff_secondary_model.json is the output of the handoff draw-force model
(tools/read_handoff_secondary_cad02.py), used only for a comparison.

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
SK2 = load("raw_string_sketches_v2.json")
SDIM = load("raw_string_dims_v2.json")
MISC = load("raw_misc_v2.json")
POSP = load("raw_positions_paths_v2.json")
LATF = load("raw_latch_features_v2.json")
CARD = load("raw_limb_material_card.json")
NUTV = load("raw_nut_vertices_v2.json")
HO_LATCH = load("handoff_latch_config_new_carriage_nut_frame.json")
HO_STR = load("handoff_px2_strings_load.json")
KNOB = load("raw_cableknob_v3.json")
CUTS = load("raw_latch_cuts_v3.json")
SECSEG = load("raw_secondary_segments_v3.json")
PRIREL = load("raw_primary_relations_v3.json")
HO_SEC = load("handoff_secondary_model.json")
CAD00 = json.load(open(ROOT / "data/cad_snapshots/2026-11-30_CAD-00_positions.json", encoding="utf-8"))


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
    "mates": "A. Slider FrontPin_PathMate and RearPin_PathMate (2x2 Oblong Slider-1/-2 on SliderBody_OutPlateV2-1 path sketch), RearPin_TravelLimit (limit distance)",
}
# the paths as drawn: OutPlateV2 sketches PinPaths-SliderBody_SlotMaster and PinPathsLocal (rework: read, not only derived)
_ppT = POSP["pin_path_sketches"]["T"]


def _pp_B(q):
    """OutPlateV2 part point (mm) -> B (x, y, z) with the component transform (row vector)."""
    return [round(sum(q[i] * _ppT[3 * i + j] for i in range(3)) + _ppT[9 + j] * 1000, 4) for j in range(3)]


path_sketches = {}
for _n, _sk in POSP["pin_path_sketches"]["part_frame_mm"].items():
    path_sketches[_n] = {"lines": [{"p0_B": _pp_B(l["p0"]), "p1_B": _pp_B(l["p1"])} for l in _sk["lines"]],
                         "arcs": [{"p0_B": _pp_B(a["p0"]), "p1_B": _pp_B(a["p1"]), "c_B": _pp_B(a["c"]),
                                   "r": round(math.dist(a["c"], a["p0"]), 4)} for a in _sk["arcs"]]}
pin_paths["as_drawn"] = {
    "provenance": "CAD: sketch lines and arcs of SliderBody_OutPlateV2-1 (ISketch.GetLines2/GetArcs2), mapped to B with the component transform; B = (x, y, z), the sketches lie in the plate plane",
    "sketches": path_sketches,
    "note": "PinPaths-SliderBody_SlotMaster is the master; PinPathsLocal is a second sketch of the same paths (which of the two the path mates reference was not read). Its rear line runs 1.000 mm further forward than the master (to x -18.1797 instead of -19.1797); the travel limit below uses that extra millimetre.",
}
_tl = POSP["slider_mates"]["RearPin_TravelLimit"]
pin_paths["rear_pin_travel_limit"] = {
    "source": "A. Slider mate RearPin_TravelLimit (limit distance): D1 = current value, IMate2.MaximumVariation / MinimumVariation",
    "current_mm": _tl["dimension"][1], "max_variation_mm": _tl["MaximumVariation_mm"], "min_variation_mm": _tl["MinimumVariation_mm"],
    "range_mm": [round(_tl["dimension"][1] + _tl["MinimumVariation_mm"], 4), round(_tl["dimension"][1] + _tl["MaximumVariation_mm"], 4)],
    "reading": "distance of the rear pin from the rear end of its path: 0 at x -183.5197, 164.342 at the saved stow pose, upper limit 165.340 = the PinPathsLocal line length (217.707 - 52.367)",
    "provenance": "CAD",
}
_m = path_sketches["PinPaths-SliderBody_SlotMaster"]
_rear = [l for l in _m["lines"] if abs(l["p0_B"][2] - 6.0) < 1e-3][0]
_front = [l for l in _m["lines"] if abs(l["p0_B"][2] - 17.0) < 1e-3][0]
_arc = _m["arcs"][0]
CHECKS += [
    check("rear_path_derived_vs_drawn", abs(min(_rear["p0_B"][0], _rear["p1_B"][0]) - pin_paths["rear"]["x_from"]) < 1e-3
          and abs(max(_rear["p0_B"][0], _rear["p1_B"][0]) - pin_paths["rear"]["x_to"]) < 1e-3, f'{_rear}'),
    check("front_path_derived_vs_drawn", abs(min(_front["p0_B"][0], _front["p1_B"][0]) - pin_paths["front"]["straight"]["x_from"]) < 1e-3
          and math.dist((_arc["c_B"][0], _arc["c_B"][2]), c0) < 1e-3 and abs(_arc["r"] - 17.0) < 1e-3, f'{_front} {_arc}'),
]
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
sim_nut = HO_LATCH["nut"]["poly"]


def circle_fit(pts):
    """Algebraic least-squares circle through pts (x, z): returns centre, radius, max residual."""
    n = len(pts)
    sx = sum(q[0] for q in pts); sz = sum(q[1] for q in pts)
    sxx = sum(q[0] ** 2 for q in pts); szz = sum(q[1] ** 2 for q in pts); sxz = sum(q[0] * q[1] for q in pts)
    b = [sum((q[0] ** 2 + q[1] ** 2) * q[0] for q in pts), sum((q[0] ** 2 + q[1] ** 2) * q[1] for q in pts), sum(q[0] ** 2 + q[1] ** 2 for q in pts)]
    A = [[2 * sxx, 2 * sxz, sx], [2 * sxz, 2 * szz, sz], [2 * sx, 2 * sz, n]]

    def det(M):
        return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))

    D = det(A)
    sol = []
    for k in range(3):
        M = [row[:] for row in A]
        for i in range(3):
            M[i][k] = b[i]
        sol.append(det(M) / D)
    c = (sol[0], sol[1]); r = math.sqrt(sol[2] + c[0] ** 2 + c[1] ** 2)
    return c, r, max(abs(math.dist(q, c) - r) for q in pts)


def pt_line(q, a, b):
    d = (b[0] - a[0], b[1] - a[1])
    return abs(d[0] * (q[1] - a[1]) - d[1] * (q[0] - a[0])) / math.hypot(*d)


def to_N(q):
    """B (x, z) -> nut frame N of the handoff latch config (x rearward, origin B(-185.99, 17.0))."""
    return (-185.99 - q[0], q[1] - 17.0)


pts = loop_pts(nut_outline)
nut_cmp = {}
for dz in (0.0, 1.0):
    cad = [(-185.99 - q[0], q[1] - 17.0 + dz) for q in pts]
    dd = [min(math.dist(q, c) for c in cad) for q in sim_nut]
    nut_cmp[f"cad_outline_shifted_up_{dz}mm"] = {"sim_to_cad_mean_mm": round(sum(dd) / len(dd), 3), "sim_to_cad_max_mm": round(max(dd), 3)}
_sc, _sr, _sres = circle_fit([tuple(q) for q in sim_nut[6:31]])
_cad_arc = [sg for sg in nut_outline if sg["type"] == "arc" and sg["r"] > 4.9 and math.dist(sg["c"], nutp) < 0.01][0]
_cad_shelf = [sg for sg in nut_outline if sg["type"] == "line" and abs(sg["p0"][1] - 16.93) < 0.02][0]
nut_shape = {
    "simulator_lower_flank": {"points": "nut.poly[6..30]", "circle_centre_N": r4(_sc), "r": round(_sr, 4), "max_residual_mm": round(_sres, 4)},
    "cad_lower_flank": {"segment": "NutV2-1 outer loop arc", "centre_N": r4(to_N(_cad_arc["c"])), "r": _cad_arc["r"], "span_deg": _cad_arc["span_deg"]},
    "simulator_pivot_to_its_shelf_line_mm": round(pt_line((0.0, 0.0), sim_nut[30], sim_nut[31]), 4),
    "cad_bore_to_cad_shelf_line_mm": round(pt_line(nutp, _cad_shelf["p0"], _cad_shelf["p1"]), 4),
    "cad_shelf_line_B": {"p0": _cad_shelf["p0"], "p1": _cad_shelf["p1"]},
}
CHECKS.append(check("sim_nut_is_not_NutV2_outline", abs(_sr - _cad_arc["r"]) > 1.0, f"sim flank R {_sr:.4f} vs CAD {_cad_arc['r']}"))
nut_pivot = {
    "value_B": nutp,
    "source": "NutV2-1 d3.0 bore; the M3x35-23-1 screw and the d3.0 holes of SliderBody_MidPlateV2-1, MirrorSliderBody_MidPlateV2-2, SliderBody_OutPlateV2-1 and both SliderBody_MidPlate2 are coaxial with it",
    "provenance": "CAD",
    "discrepancy_1mm": {
        "status": "explained",
        "cad": "z 16.0 (N(0, -1.0)): bore, screw and five plate holes",
        "simulator": "the latch simulator (Handoff_2026-11-29/data/latch_config_new_carriage_nut_frame.json, copied to the raw folder) pivots the nut at N(0,0) = B z 17.0",
        "finding": "the simulator's nut polygon is NOT the CAD NutV2 outline. It is a different nut shape: its lower flank is an exact arc R 6.750 about N(-1.249, -0.028), where NutV2 has R 5.4652 about its bore N(-0.003, -1.000). The mean outline distance (0.25 mm as placed, 0.52 mm with the CAD outline moved up 1 mm) does not tell 'same outline, wrong pivot' from 'older nut' and is kept only as a number. What holds: in the simulator the pivot lies on the sear-shelf line (0.002 mm off it); in the CAD the bore is 1.000 mm below the shelf line; both shelves are at z about 17 in B. So the simulator and the CAD agree on the shelf height and differ on the nut: the simulator nut turns about a point on its shelf line, NutV2 turns about a bore 1 mm below it.",
        "resolution": "the CAD value stands: nut pivot B(-185.9867, 16.00) = N(0, -1.0). The 17.0 belongs to a simulator nut that is not NutV2 (outline up to 0.6 mm away, pivot 1 mm away). A latch result computed with that polygon is not a result for NutV2: the outline must be replaced by latch_polygons.parts.NutV2-1 together with the pivot, not the pivot alone.",
        "comparison": nut_cmp,
        "shape_comparison": nut_shape,
        "correction": "the first issue of this snapshot (commit 6c13c72) said the simulator outline 'sits where the CAD nut is' and that only the pivot was wrong. Audit CAD-02.1 finding 5 showed that is not supported; this text replaces it.",
    },
}

# ------------------------------------------------------------------ latch polygons
SEAR, TRL, TRR = "A. Slider-1/Sear-1", "A. Slider-1/TriggerLeft-1", "A. Slider-1/TriggerRight-1"
for _c, _y in [(NUT, 3.4), (SEAR, 5.25), (TRL, 5.25), (TRR, -5.25), (TRL, 0.0), (TRR, 0.0),
               ("A. Slider-1/PlateSliderV3-4", 10.0), ("A. Arm-1/ArmSpacer-1", 4.5)]:
    CHECKS.append(check(f"closed_loop_{_c.split('/')[-1]}_y{_y}", not bad_polylines(outer_loop(_c, _y)), "spline edges with loose ends"))


def chain(segs, n=200):
    """Order the segments of a loop head to tail and return the sampled closed polygon and its largest joint gap."""
    rem = [sample(sg, n) for sg in segs]
    out = list(rem.pop(0))
    gap = 0.0
    while rem:
        e = out[-1]
        d, i, rev = min((math.dist(e, (q[-1] if r else q[0])), i, r) for i, q in enumerate(rem) for r in (0, 1))
        q = rem.pop(i)
        q = q[::-1] if rev else q
        gap = max(gap, d)
        out += list(q[1:]) if d < 1e-2 else list(q)
    return out, max(gap, math.dist(out[0], out[-1]) if len(segs) > 1 else 0.0)


def poly_area(pts):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def inside(q, pts):
    c = False
    for a, b in zip(pts, pts[1:] + pts[:1]):
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < a[0] + (q[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


def sw_face_area(comp, y, outward):
    """Exact area (SolidWorks IFace2.GetArea, net of holes) of the planar faces of comp at level y.

    The raw face boxes are in the part frame: both box corners are mapped to B with the component transform."""
    T = LATF[comp]["T"]
    tot, n = 0.0, 0
    for f in LATF[comp]["faces"]:
        nv = f.get("plane_normal_world")
        if not nv or abs(abs(nv[1]) - 1) > 1e-4:
            continue
        b = f["box_world_mm"]
        ys = [sum(c[i] * T[3 * i + 1] for i in range(3)) + T[10] * 1000 for c in (b[0:3], b[3:6])]
        if all(abs(v - y) < 6e-3 for v in ys):
            tot += f["area_mm2"]; n += 1
    return round(tot, 3), n


def edge_treatments(comp):
    seen, out = set(), []
    for name, val, ftype in LATF[comp]["dimensions"]:
        if ftype in ("Fillet", "Chamfer", "VarFillet") and name not in seen:
            seen.add(name)
            is_angle = ftype == "Chamfer" and name.startswith("D2@")
            out.append({"dimension": name, "value": round(math.degrees(val / 1000), 3) if is_angle else val, "unit": "deg" if is_angle else "mm"})
    return out


def layer_list(comp, pivot):
    """Every planar face normal to y of a latch part: level, outward normal, exact area, loops (true lines/arcs; splines as polylines)."""
    rows = []
    for f in faces(comp):
        outward = -f["ny"]  # raw 'ny' is the surface normal pointing into the material: checked below on the outermost faces
        loops = []
        zmin = rmax = None
        for lp in f["loops"]:
            ent = {"outer": lp["outer"], "segments": lp["segments"], "unreliable_spline_edges": len(bad_polylines(lp["segments"])),
                   "spline_edges": sum(1 for sg in lp["segments"] if sg["type"] == "polyline")}
            if lp["outer"]:
                pts, gap = chain(lp["segments"])
                ent["polygon_area_mm2"] = round(poly_area(pts), 3)
                ent["max_joint_gap_mm"] = round(gap, 4)
                zmin = round(min(q[1] for q in pts), 4)
                rmax = round(max(math.dist(q, pivot) for q in pts), 4)
            loops.append(ent)
        area, nf = sw_face_area(comp, f["y"], outward)
        rows.append({"y": f["y"] + 0.0, "outward_normal_y": outward, "face_area_mm2_net_of_holes_all_faces_at_this_y": area, "faces_at_this_y": nf,
                     "lowest_z_B": zmin, "max_radius_from_pivot_mm": rmax, "loops": loops})
    rows.sort(key=lambda r: (r["y"], r["outward_normal_y"]))
    return rows


spv = one(SEAR, 3.0, (-195.09, 14.31))
tpv = one(TRL, 3.0, (-215.89, 6.0))
_layers = {NUT: layer_list(NUT, nutp), SEAR: layer_list(SEAR, spv), TRL: layer_list(TRL, tpv), TRR: layer_list(TRR, tpv)}
for _c, _lvs in _layers.items():
    ymax = max(r["y"] for r in _lvs); ymin = min(r["y"] for r in _lvs)
    CHECKS.append(check(f"outward_normal_sign_{_c.split('/')[-1]}",
                        all(r["outward_normal_y"] > 0 for r in _lvs if r["y"] == ymax and ymax > 0.1) and
                        all(r["outward_normal_y"] < 0 for r in _lvs if r["y"] == ymin and ymin < -0.1), f"y {ymin}..{ymax}"))
    CHECKS.append(check(f"face_areas_matched_{_c.split('/')[-1]}", all(r["faces_at_this_y"] >= 1 for r in _lvs),
                        str([(r["y"], r["faces_at_this_y"]) for r in _lvs])))


def _lv(comp, y):
    return [r for r in _layers[comp] if abs(r["y"] - y) < 1e-3][0]


def _fd(comp, name):
    return [v for n, v, _ in LATF[comp]["dimensions"] if n.startswith(name + "@")][0]


def pt_seg(q, a, b):
    """Distance from point q to the segment a-b (2D)."""
    vx, vz = b[0] - a[0], b[1] - a[1]
    L2 = vx * vx + vz * vz
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((q[0] - a[0]) * vx + (q[1] - a[1]) * vz) / L2))
    return math.dist(q, (a[0] + t * vx, a[1] + t * vz))


def pt_poly(q, pts):
    return min(pt_seg(q, a, b) for a, b in zip(pts, pts[1:] + pts[:1]))


def outside_of(inner_segs, outer_segs, tol=0.01):
    """Sampled points of one outline that lie outside another outline by more than tol: [(depth, point)]."""
    outer, _ = chain(outer_segs)
    rows = []
    probe = []
    for sg in inner_segs:   # straight edges are sampled along their length too (sample() gives their two ends only)
        if sg["type"] == "line":
            probe += [(sg["p0"][0] + (sg["p1"][0] - sg["p0"][0]) * i / 60, sg["p0"][1] + (sg["p1"][1] - sg["p0"][1]) * i / 60) for i in range(61)]
        else:
            probe += sample(sg, 60)
    for q in probe:
        if not inside(q, outer):
            d = pt_poly(q, outer)
            if d > tol:
                rows.append((d, q))
    return rows


def _xz(q):
    return [q[0], q[2]]


def spot_face(comp, sgn):
    """Cut-Extrude3 of TriggerLeft (mirrored in TriggerRight): a d4.2 spot face on the rear tab, centred on the mid-plane."""
    key = "A. Slider-1/TriggerLeft-1" if sgn > 0 else "A. Slider-1/TriggerRight-1"
    cyl = [f for f in CUTS[key]["faces"] if f["kind"] == "cylinder" and abs(f["r_mm"] - 2.1) < 1e-3][0]
    L = CUTS["A. Slider-1/TriggerLeft-1"]
    floor = [f for f in L["faces"] if f["kind"] == "plane"][0]
    dd = {d[0].split("@")[0] + "@" + d[0].split("@")[1]: d[1] for d in L["dimensions"]}
    circ = [e for e in cyl["edges"] if e["circle"]]
    mouth = max(circ, key=lambda e: e["c_B"][2]); bottom = min(circ, key=lambda e: e["c_B"][2])
    ylo, yhi = sorted([cyl["box_B_lo"][1] + 0.0, cyl["box_B_hi"][1] + 0.0])
    corners = sorted({tuple(_xz(e[k])) for e in cyl["edges"] for k in ("p0_B", "p1_B")})
    tab_a, tab_b = _xz(mouth["p0_B"]), _xz(mouth["p1_B"])
    lobe = outer_loop(comp, sgn * 5.25)
    on_lobe = max(min(pt_seg(q, sg["p0"], sg["p1"]) for sg in lobe if sg["type"] == "line") for q in (tab_a, tab_b))
    CHECKS.append(check(f"spot_face_mouth_on_tab_edge_of_lobe_face_{comp.split('/')[-1]}", on_lobe < 2e-3, f"{on_lobe:.5f} mm"))
    CHECKS.append(check(f"spot_face_floor_is_half_disc_{comp.split('/')[-1]}", abs(floor["area_mm2"] - math.pi * 2.1 ** 2 / 2) < 2e-3 and abs(dd["D1@Sketch8"] - 4.2) < 1e-6,
                        f'{floor["area_mm2"]} vs {math.pi * 2.1 ** 2 / 2:.4f}'))
    return {
        "feature": "Cut-Extrude3 of TriggerLeft (TriggerRight carries it through Mirror1)",
        "what": "a d%.1f spot face %.1f deep on top of the rear tab, 8 to 10 mm behind the trigger pivot, axis in the mid-plane and normal to the tab top face. Each half holds half of it" % (dd["D1@Sketch8"], dd["D1@Cut-Extrude3"]),
        "dimensions": {"D1@Sketch8@TriggerLeft": dd["D1@Sketch8"], "D1@Cut-Extrude3@TriggerLeft": dd["D1@Cut-Extrude3"], "end_condition": "blind, one direction"},
        "cylinder": {"r": cyl["r_mm"], "axis_point_B": cyl["axis_point_B"], "axis_B": cyl["axis_B"], "area_mm2": cyl["area_mm2"]},
        "floor_centre_B_xz": _xz(bottom["c_B"]), "mouth_centre_B_xz": _xz(mouth["c_B"]),
        "floor_plane": {"normal_B": floor["normal_B"], "area_mm2_per_half": floor["area_mm2"]},
        "y_band_this_half": [ylo, yhi],
        "y_band_both_halves": [-2.1, 2.1],
        "notch_on_y0_outline_B_xz": [list(c) for c in corners],
        "notch_length_along_tab_at_y": "2 * sqrt(2.1^2 - y^2): 4.2 at y 0, 0 at |y| 2.1 (derived from the cylinder)",
        "tab_top_edge_without_the_notch_B_xz": [tab_a, tab_b],
        "tab_top_edge_note": "from |y| 2.1 to 5.25 the tab top is this straight line (it lies on a line of the y %+.2f face outline to %.4f mm)" % (sgn * 5.25, on_lobe),
        "what_bears_there": "not established (a spring seat by its shape: assumed)",
        "provenance": "CAD (raw_latch_cuts_v3.json: faces and edges of the feature, feature dimensions); the notch length law is derived",
    }


def sear_hole():
    S_ = CUTS["A. Slider-1/Sear-1"]
    cyl = [f for f in S_["faces"] if f["kind"] == "cylinder"][0]
    floor = [f for f in S_["faces"] if f["kind"] == "plane"][0]
    dd = {d[0].split("@")[0] + "@" + d[0].split("@")[1]: d[1] for d in S_["dimensions"]}
    cs = sorted((e["c_B"] for e in cyl["edges"]), key=lambda c: c[2])
    fl, mo = _xz(cs[0]), _xz(cs[1])
    ax = [(fl[0] - mo[0]) / math.dist(fl, mo), (fl[1] - mo[1]) / math.dist(fl, mo)]   # into the material
    outl, _ = chain(outer_loop(SEAR, 5.25))
    # material left behind the floor: march from the floor centre along the hole axis until the sear outline is left
    t = 0.0
    while inside((fl[0] + ax[0] * t, fl[1] + ax[1] * t), outl) and t < 20:
        t += 1e-3
    perp = (-ax[1], ax[0])
    wall = min(pt_poly((fl[0] + perp[0] * u, fl[1] + perp[1] * u), outl) for u in [-0.8 + 0.01 * i for i in range(161)])
    CHECKS.append(check("sear_hole_depth_matches_dimension", abs(math.dist(fl, mo) - dd["D1@Cut-Extrude1"]) < 2e-3 and abs(cyl["r_mm"] * 2 - dd["D1@Sketch2"]) < 1e-6,
                        f'{math.dist(fl, mo):.4f} vs {dd["D1@Cut-Extrude1"]}'))
    return {
        "feature": "Cut-Extrude1 of Sear",
        "what": "a d%.1f blind hole %.1f deep on the mid-plane, drilled into the sloped top face of the sear tail. It makes no face normal to y and changes no y-face outline" % (dd["D1@Sketch2"], dd["D1@Cut-Extrude1"]),
        "dimensions": {"D1@Sketch2@Sear": dd["D1@Sketch2"], "D2@Sketch2@Sear": dd["D2@Sketch2"], "D1@Cut-Extrude1@Sear": dd["D1@Cut-Extrude1"], "end_condition": "blind, one direction"},
        "r": cyl["r_mm"], "y_band": [-cyl["r_mm"], cyl["r_mm"]],
        "mouth_centre_B_xz": mo, "floor_centre_B_xz": fl, "axis_into_material_B_xz": [round(ax[0], 5), round(ax[1], 5)],
        "floor_area_mm2": floor["area_mm2"],
        "box_B": {"x": [cyl["box_B_lo"][0], cyl["box_B_hi"][0]], "z": [cyl["box_B_lo"][2], cyl["box_B_hi"][2]]},
        "material_behind_the_floor": {"along_the_hole_axis_mm": round(t, 3), "least_distance_floor_to_sear_outline_mm": round(wall, 3),
                                      "provenance": "derived: floor centre and floor edge (CAD) against the sear outline of the y +-5.25 faces; a section under 2 mm in a loaded part, for TRIG to judge"},
        "what_goes_in_it": "not established (a spring seat by its shape: assumed)",
        "provenance": "CAD (raw_latch_cuts_v3.json)",
    }


def trigger_stack(comp, sgn):
    a0, a375, a525 = _lv(comp, 0.0), _lv(comp, sgn * 3.75), _lv(comp, sgn * 5.25)
    sf = spot_face(comp, sgn)
    # where is the y 0 outline NOT the largest section? every point of the other y-face outlines that lies outside it
    exc = []
    for yy in (sgn * 5.25, sgn * 3.75):
        for f in faces(comp):
            if abs(f["y"] - yy) < 1e-3:
                for lp in f["loops"]:
                    if lp["outer"]:
                        exc += [(d, q, yy) for d, q in outside_of(lp["segments"], outer_loop(comp, 0.0))]
    in_notch = [e for e in exc if -226.45 < e[1][0] < -221.95 and 5.75 < e[1][1] < 7.70]
    CHECKS.append(check(f"y0_outline_contains_other_faces_except_spot_face_{comp.split('/')[-1]}", len(exc) > 0 and len(in_notch) == len(exc),
                        f"{len(exc)} sampled points outside the y 0 outline, {len(in_notch)} of them in the spot-face notch, deepest {max([e[0] for e in exc], default=0):.4f} mm"))
    g0 = [l for l in a0["loops"] if l["outer"]][0]["polygon_area_mm2"]
    g525 = [l for l in a525["loops"] if l["outer"]][0]["polygon_area_mm2"]
    return {
        "bands": [
            {"y_from": 0.0, "y_to": sgn * 3.75, "outline": "outer loop of the face at y 0 (the whole part, finger blade included)",
             "lowest_z_B": a0["lowest_z_B"], "max_radius_from_pivot_mm": a0["max_radius_from_pivot_mm"], "outline_area_mm2": g0,
             "exception": "the rectangular notch of the y 0 outline on the rear tab, corners B(x, z) %s, is the spot face Cut-Extrude3 and exists for |y| < 2.1 only, narrowing to nothing at |y| 2.1. From |y| 2.1 to 3.75 use the y 0 outline with the notch closed by the straight tab edge %s -> %s. See `spot_face`."
                          % (sf["notch_on_y0_outline_B_xz"], sf["tab_top_edge_without_the_notch_B_xz"][0], sf["tab_top_edge_without_the_notch_B_xz"][1])},
            {"y_from": sgn * 3.75, "y_to": sgn * 5.25, "outline": f"outer loop of the face at y {sgn * 5.25:+.2f} (upper lobe only)",
             "lowest_z_B": a525["lowest_z_B"], "max_radius_from_pivot_mm": a525["max_radius_from_pivot_mm"], "outline_area_mm2": g525},
        ],
        "spot_face": sf,
        "y0_outline_vs_other_faces": {"sampled_points_of_the_y_3.75_and_y_5.25_outlines_outside_the_y0_outline": len(exc), "of_which_in_the_spot_face_notch": len(in_notch),
                                      "deepest_mm": round(max([e[0] for e in exc], default=0.0), 4),
                                      "meaning": "apart from the spot-face notch, the y 0 outline contains the outlines of the other planar y faces (sampled, tolerance 0.01 mm)", "provenance": "derived"},
        "source": "TriggerLeft: D1@Boss-Extrude1 = %.2f (mid-plane y 0 to the outer face), D1@Cut-Extrude5 = %.2f (blade lowered to |y| 3.75), Cut-Extrude3 (spot face, D1@Sketch8 = 4.2, D1 = 1.0). TriggerRight is the mirrored TriggerLeft body (features Stock 'TriggerLeft1', Mirror1) with two counterbores D1@Sketch7 = 5.8 / D2@Sketch7 = 3.1"
                  % (_fd(TRL, "D1@Boss-Extrude1"), _fd(TRL, "D1@Cut-Extrude5")),
        "not_prismatic": "the blade is not a plain 3.75 mm slab. Its edges carry VarFillet1 (radii 0 to 5 mm), Fillet7 R20 and 0.5 mm chamfers, so the flat at |y| 3.75 is much smaller than the blade outline: flat %.1f mm2 (exact face area), against outline at y 0 minus lobe outline = %.1f mm2. The band outline above is the mid-plane section. It is the largest section everywhere except at the spot face on the rear tab (`spot_face`: the notch belongs to |y| < 2.1 only); the blade section narrows toward |y| 3.75. The rounded surfaces themselves are not in this file (the CAD-01 mesh has them)."
                         % (a375["face_area_mm2_net_of_holes_all_faces_at_this_y"], g0 - g525),
        "provenance": "CAD (faces, feature dimensions); band limits derived from the two extrusion depths",
    }


latch = {
    "provenance": "CAD: every planar face normal to y of each latch part, with its y level, outward normal, exact area and loops as true lines and arcs in B (x, z); arcs carry c, r, p0, p1, pm, ccw, span_deg. Spline edges (fillet run-outs) are polylines from the API tessellation and are counted per loop",
    "how_to_use": "these parts are 2.5D stacks, not single outlines. Use `stack` for the y band each outline is valid in. `outer_loop` (kept from the first issue) is the outline of the mid-plane face y 0 for the trigger halves, NOT the outer face. It is the largest section except at the spot face on the rear tab: its notch there is valid for |y| < 2.1 only (`stack.spot_face`, audit CAD-02.2 finding 3). Local cuts that make no y face are listed with their part: trigger `stack.spot_face`, sear `stack.blind_hole`.",
    "correction": "the first issue (commit 6c13c72) gave the trigger halves by their outer face y +-5.25 only. That face is the upper lobe and stops at z -17.67; the finger blade reaches z -42.94 (audit CAD-02.1 finding 1).",
    "parts": {},
}
latch["parts"]["NutV2-1"] = {
    "role": "nut", "pivot_B": nutp, "face_y": 3.4, "y_levels": ylevels(NUT), "outer_loop": outer_loop(NUT, 3.4),
    "layers": _layers[NUT],
    "stack": {"bands": [{"y_from": -3.4, "y_to": 3.4, "outline": "outer loop of the faces at y +-3.4"},
                        {"y_from": -1.5, "y_to": 1.5, "outline": "REMOVED region: outer loop of the faces at y +-1.5 (a 3.0 mm wide slot through the nut head; these faces look inward)"}],
              "source": "D1@Boss-Extrude1@NutV2 = %.1f (mid-plane), Cut-Extrude1 with D1@Sketch2 = %.1f, D2@Sketch2 = %.3f" % (_fd(NUT, "D1@Boss-Extrude1"), _fd(NUT, "D1@Sketch2"), _fd(NUT, "D2@Sketch2")),
              "provenance": "CAD"},
    "edge_treatments": edge_treatments(NUT),
}
latch["parts"]["Sear-1"] = {
    "role": "sear", "pivot_B": spv, "face_y": 5.25, "y_levels": ylevels(SEAR), "outer_loop": outer_loop(SEAR, 5.25),
    "layers": _layers[SEAR],
    "stack": {"bands": [{"y_from": -5.25, "y_to": 5.25, "outline": "outer loop of the faces at y +-5.25"}],
              "source": "D1@Boss-Extrude1@Sear = %.1f (mid-plane)" % _fd(SEAR, "D1@Boss-Extrude1"),
              "blind_hole": sear_hole(),
              "provenance": "CAD"},
    "edge_treatments": edge_treatments(SEAR),
}
latch["parts"]["TriggerLeft-1"] = {
    "role": "trigger, +y half (y 0 .. +5.25)", "pivot_B": tpv, "face_y": 0.0, "y_levels": ylevels(TRL), "outer_loop": outer_loop(TRL, 0.0),
    "layers": _layers[TRL], "stack": trigger_stack(TRL, 1.0), "edge_treatments": edge_treatments(TRL),
}
latch["parts"]["TriggerRight-1"] = {
    "role": "trigger, -y half (y -5.25 .. 0)", "pivot_B": tpv, "face_y": 0.0, "y_levels": ylevels(TRR), "outer_loop": outer_loop(TRR, 0.0),
    "layers": _layers[TRR], "stack": trigger_stack(TRR, -1.0),
    "edge_treatments": "as TriggerLeft (mirrored body); own features: counterbores only",
    "counterbores": "annular faces at y -2.25 (about B(-218.6227, -12.12)) and y -0.75 (about B(-218.5814, -34.0865)): d5.8 screw-head counterbores over d3.1 holes; TriggerLeft has d2.5 tap-drill holes on the same axes (M3). The two halves are screwed together there.",
}
CHECKS += [
    check("trigger_blade_below_lobe", _lv(TRL, 0.0)["lowest_z_B"] < -42.0 and _lv(TRL, 5.25)["lowest_z_B"] > -18.0,
          f'{_lv(TRL, 0.0)["lowest_z_B"]} / {_lv(TRL, 5.25)["lowest_z_B"]}'),
    check("trigger_halves_mirror", abs(_lv(TRL, 0.0)["lowest_z_B"] - _lv(TRR, 0.0)["lowest_z_B"]) < 1e-3 and
          abs(_lv(TRL, 0.0)["max_radius_from_pivot_mm"] - _lv(TRR, 0.0)["max_radius_from_pivot_mm"]) < 1e-3, "y 0 faces of both halves"),
]

# ------------------------------------------------------------------ contact and radius readings
sear_pts = loop_pts(outer_loop(SEAR, 5.25), 400)
nut_pts = loop_pts(nut_outline, 400)
best = min(((math.dist(a, b), a, b) for a in nut_pts for b in sear_pts), key=lambda t: t[0])
_slot, _ = chain(outer_loop(NUT, 1.5))
_in_slot = inside(best[1], _slot)
nut_sear = {
    "min_gap_mm_in_saved_pose": round(best[0], 4),
    "nut_point_B": r4(best[1]), "sear_point_B": r4(best[2]),
    "radius_from_nut_pivot_mm": round(math.dist(best[1], nutp), 4),
    "radius_from_sear_pivot_mm": round(math.dist(best[2], spv), 4),
    "y_overlap": {"nut": "y -3.4 .. 3.4" + (" less the slot -1.5 .. 1.5" if _in_slot else " (the 3 mm slot of the nut head does not reach this point)"),
                  "sear": "y -5.25 .. 5.25", "contact_width_mm": round(6.8 - (3.0 if _in_slot else 0.0), 3),
                  "edge_breaks_not_in_this_width": "nut Fillet1/Fillet4 R0.5, Fillet5 R1.5; sear Chamfer1 0.2 x 45 deg: which edges carry them was not read by the CAD lane. The auditor located them (ops/audits/CAD-02.2.md, AUD-M read, not repeated here): the nut fillets are on the head around the string slot (z 19.6 and above) and the sear chamfer is at the nose and the tail across the full width, already in the outline; none shortens the contact in y"},
    "provenance": "derived from CAD outlines in the saved Load pose. Nut and sear are rotationally free in the CAD (CAD-01): this is the contact in the pose as saved, not a solved latched pose",
}
# trigger finger: the blade is on the mid-plane face (y 0); the outer face y +-5.25 is the upper lobe only
trig = outer_loop(TRL, 0.0)
trig_pts = loop_pts(trig, 400)
_front = [sg for sg in trig if sg["type"] == "arc" and abs(sg["r"] - 26.0) < 1e-3][0]
_back = [sg for sg in trig if sg["type"] == "arc" and abs(sg["r"] - 46.0) < 1e-3][0]
_tip = [sg for sg in trig if sg["type"] == "arc" and abs(sg["r"] - 2.0) < 1e-3 and sg["c"][1] < -30][0]
_fp = sample(_front, 400)
_table = []
for _z in (-5.0, -10.0, -15.0, -20.0, -25.0, -30.0, -35.0, -39.0):
    q = min(_fp, key=lambda t: abs(t[1] - _z))
    nrm = ((q[0] - _front["c"][0]) / _front["r"], (q[1] - _front["c"][1]) / _front["r"])
    arm = abs((q[0] - tpv[0]) * nrm[1] - (q[1] - tpv[1]) * nrm[0])
    _table.append({"point_B": r4(q), "radius_from_pivot_mm": round(math.dist(q, tpv), 3),
                   "moment_arm_of_a_force_normal_to_the_edge_mm": round(arm, 3),
                   "moment_arm_of_a_force_along_x_mm": round(abs(q[1] - tpv[1]), 3)})
finger = {
    "pivot_B": tpv,
    "face": "TriggerLeft-1 / TriggerRight-1 mid-plane face y 0 (the blade exists for |y| <= 3.75; both halves together 7.5 mm wide at the flats, edges rounded by VarFillet1)",
    "front_edge": {"segment": _front, "source": "arc of radius D2@Sketch1@TriggerLeft = 26.0", "what": "the +x edge of the blade, concave toward +x: the edge a finger pulls rearward on",
                   "radius_from_pivot_range_mm": [round(min(math.dist(q, tpv) for q in _fp), 3), round(max(math.dist(q, tpv) for q in _fp), 3)]},
    "back_edge": {"segment": _back, "source": "arc of radius D3@Sketch1@TriggerLeft = 46.0"},
    "tip": {"segment": _tip, "source": "R 2.0 arc joining the two edges"},
    "lowest_point_B": r4(min(trig_pts, key=lambda q: q[1])),
    "max_radius_from_pivot_mm": round(max(math.dist(q, tpv) for q in trig_pts), 4),
    "along_the_front_edge": _table,
    "finger_pad_radius_mm": None,
    "status": "partial",
    "note": "the CAD has no feature that marks a finger pad, so no single pad radius is read. The front edge of the blade is given with, at eight heights, the distance from the pivot and the two moment arms a pull would have there. Where the finger sits on that edge is an assumption for TRIG to state (assumed), not a CAD value. Trigger v3.1 (CAD-05) will replace this part.",
    "correction": "the first issue gave lowest point (-218.91, -17.67) and max radius 23.61: those were the upper lobe (face y +-5.25), not the blade. A pull computed over 23.6 mm overstates the finger force by 1.7 to 1.9 if the finger sits 40 to 46 mm from the pivot.",
    "provenance": "derived from CAD outline (face y 0)",
}
CHECKS.append(check("finger_front_edge_R26_reaches_blade", finger["front_edge"]["radius_from_pivot_range_mm"][1] > 45.0 and finger["max_radius_from_pivot_mm"] > 49.0,
                    f'{finger["front_edge"]["radius_from_pivot_range_mm"]} max {finger["max_radius_from_pivot_mm"]}'))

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
materials = {
    "provenance": "CAD material assignment (IPartDoc.GetMaterialPropertyName2 on the referenced configuration, raw_misc_v2.json), reported as assigned, not corrected",
    "assigned": {k: {"material": v["material"], "database": v["database"], "file": v["file"], "configuration": v["configuration"]}
                 for k, v in sorted(MISC["materials"].items())},
    "twin_differs": "twin: nut 7075-T6, sear 4140 steel. CAD: both 6061-T6 (SS). Not corrected here (Nut/Sear are off limits until TRIG-10).",
}
CHECKS.append(check("materials_read_for_latch_and_midarm", all(k in MISC["materials"] and MISC["materials"][k].get("material")
                                                                for k in ("NutV2", "Sear", "TriggerLeft", "TriggerRight", "PlateMidarmV2", "PlateMidarmV2_M")), ""))

# limb: section from the sweep profile dimensions; the CAD-01 mesh is only a cross-check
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


_ld = {}
for _n, _v, _t in MISC["limb_dims"]["A. Riser-1/25mm Limb-1"]:
    _ld[_n.replace("@25mm Limb.Part", "")] = _v
limb_mesh = PACK / TR["components"]["A. Riser-1/25mm Limb-1"]["mesh"]
lo, hi = stl_extents(limb_mesh)
ext = sorted(round(hi[j] - lo[j], 3) for j in range(3))
_flat, _rad = _ld["D2@Sketch3"], _ld["D1@Sketch3"]
_cp = CARD["physicalproperties_SI"]
limb = {
    "section": "stadium (flat with two round edges), swept along Sketch1",
    "width_mm": {"value": round(_flat + 2 * _rad, 4), "source": "D2@Sketch3@25mm Limb = %.1f (flat) + 2 x D1@Sketch3@25mm Limb = %.1f (edge radius)" % (_flat, _rad)},
    "thickness_mm": {"value": round(2 * _rad, 4), "source": "2 x D1@Sketch3@25mm Limb = %.1f (edge radius = half thickness)" % _rad},
    "sweep_path_dimensions": {"D1@Sketch1_mm": _ld["D1@Sketch1"], "D2@Sketch1_mm": _ld["D2@Sketch1"], "D3@Sketch1_mm": _ld["D3@Sketch1"],
                              "D5@Sketch1_mm": _ld["D5@Sketch1"], "D4@Sketch1_deg": round(math.degrees(_ld["D4@Sketch1"] / 1000), 4),
                              "note": "values only: which entity each one dimensions was not read here (audit CAD-02.1 reads D3 58.0 and D5 50.0 as the straight ends of the path)"},
    "fillet": {"D1@Fillet1_mm": _ld["D1@Fillet1"]},
    "mesh_cross_check": {"smallest_extent_of_CAD01_mesh_mm": ext[0], "mesh": limb_mesh.name, "note": "part-frame bounding box of the CAD-01 STL; the width must equal the dimension"},
    "build_width_note": "the CAD limb is 25 mm wide. The target build of HANDOFF 3.1 uses 20 mm (ripped) limbs: this value is the CAD, not the build.",
    "material": CARD["material"] + ", PX2 Materials.sldmat",
    "material_card": {"EX_GPa": _cp["EX"] / 1e9, "NUXY": _cp["NUXY"], "DENS_kg_m3": _cp["DENS"], "SIGXT_MPa": _cp["SIGXT"] / 1e6,
                      "card_source_text": CARD["source_text"], "raw": "raw_limb_material_card.json"},
    "provenance": "width and thickness: CAD (sketch dimensions). E and strength: assumed (a typical-value card typed into the CAD material, not a measurement of the strip)",
}
CHECKS += [check("limb_section_25x5", abs(limb["width_mm"]["value"] - 25.0) < 1e-6 and abs(limb["thickness_mm"]["value"] - 5.0) < 1e-6,
                 f'{limb["width_mm"]["value"]} x {limb["thickness_mm"]["value"]}'),
           check("limb_width_dimension_vs_mesh", abs(limb["width_mm"]["value"] - ext[0]) < 0.05, f'{limb["width_mm"]["value"]} vs {ext[0]}')]

# ------------------------------------------------------------------ strings, cams
AREA = math.pi * 1.5 ** 2
PERIM = 2 * math.pi * 1.5


def body_rows(bodies):
    return [{"volume_mm3": b["vol_mm3"], "lateral_area_mm2": b["area_mm2"], "volume_over_section_mm": round(b["vol_mm3"] / AREA, 3),
             "area_over_perimeter_mm": round(b["area_mm2"] / PERIM, 3)} for b in bodies]


def box_B_from_part(box, R=None):
    # string parts: world = (-y_part, x_part, z_part) (R rows [0,1,0],[-1,0,0],[0,0,1]), T = 0
    x0, y0, z0, x1, y1, z1 = box
    return {"x": r4([-y1, -y0]), "y": r4([x0, x1]), "z": r4([z0, z1])}


def part_to_B(q, T):
    return [round(sum(q[i] * T[3 * i + j] for i in range(3)) + T[9 + j] * 1000, 4) for j in range(3)]


def sketch_rows(comp, name):
    """Lines, arcs, spline end points (B) and the segment table of one string sketch, from raw_string_sketches_v2.json."""
    T = SK2[comp]["T"]
    sk = SK2[comp]["sketches"][name]
    segs = sk["segments"]
    used = [False] * len(segs)

    def flag(kind, length):
        for i, g in enumerate(segs):
            if not used[i] and g["type"] == kind and abs(g["length"] - length) < 2e-3:
                used[i] = True
                return g["construction"], g["length"]
        FAILS.append(f"{comp} {name}: no segment of type {kind} and length {length}")
        return None, length

    lines = []
    for l in sk["lines"]:
        c, ln = flag(0, math.dist(l["p0"], l["p1"]))
        lines.append({"p0_B": part_to_B(l["p0"], T), "p1_B": part_to_B(l["p1"], T), "length": round(ln, 4), "construction": c})
    arcs = []
    for a in sk["arcs"]:
        r = math.dist(a["c"], a["p0"])
        a0 = math.atan2(a["p0"][1] - a["c"][1], a["p0"][0] - a["c"][0]); a1 = math.atan2(a["p1"][1] - a["c"][1], a["p1"][0] - a["c"][0])
        sw = (a1 - a0) * a["dir"] % (2 * math.pi)
        c, ln = flag(1, sw * r)
        arcs.append({"c_B": part_to_B(a["c"], T), "p0_B": part_to_B(a["p0"], T), "p1_B": part_to_B(a["p1"], T), "r": round(r, 4),
                     "sweep_deg": round(math.degrees(sw), 3), "length": round(ln, 4), "construction": c})
    A = sk["sketch_to_model"]
    si = sk["splines_interpolate_raw_sketch_m"]
    spl = []
    for i in range(0, len(si), 7):
        e = []
        for q in (si[i + 1:i + 4], si[i + 4:i + 7]):
            m = [(q[0] * A[0 + j] + q[1] * A[3 + j] + q[2] * A[6 + j] + A[9 + j]) * 1000 for j in range(3)]
            e.append(part_to_B(m, T))
        spl.append({"p0_B": e[0], "p1_B": e[1], "chord": round(math.dist(e[0], e[1]), 4)})
    return {"lines": lines, "arcs": arcs, "spline_end_points": spl,
            "spline_lengths": [{"length": round(g["length"], 4), "construction": g["construction"]} for g in segs if g["type"] == 3],
            "solid_total_mm": round(sum(g["length"] for g in segs if not g["construction"]), 4)}


PRI, SEC = "LoadPrimaryString^PX2-1", "LoadSecondaryString^PX2-1"
pri = sketch_rows(PRI, "Sketch2")
sec2, sec3, sec3d = sketch_rows(SEC, "Sketch2"), sketch_rows(SEC, "Sketch3"), sketch_rows(SEC, "3DSketch1")
# primary, per half (+y side; Mirror1 makes the -y side)
_kink = [a for a in pri["arcs"] if not a["construction"]][0]
_straight = [l for l in pri["lines"] if abs(l["p1_B"][1]) < 1e-6 or abs(l["p0_B"][1]) < 1e-6][0]
_span = max(pri["lines"], key=lambda l: l["length"])
_span_cam_end = max((_span["p0_B"], _span["p1_B"]), key=lambda q: q[0])
_span_nut_end = min((_span["p0_B"], _span["p1_B"]), key=lambda q: q[0])
_wrap = [sp for sp in pri["spline_end_points"] if min(math.dist(sp["p0_B"], _span_cam_end), math.dist(sp["p1_B"], _span_cam_end)) < 1e-2][0]
_wrap_len = [g["length"] for g in pri["spline_lengths"] if not g["construction"] and g["length"] >= _wrap["chord"]]
if len(_wrap_len) != 1:
    FAILS.append(f"primary cam-wrap spline not unique: chord {_wrap['chord']}, candidates {_wrap_len}")
_wrap_len = _wrap_len[0]
_solid_spl = sorted(g["length"] for g in pri["spline_lengths"] if not g["construction"])
_legs = [l for l in pri["lines"] if not l["construction"] and abs(l["length"] - 10.1192) < 2e-3]
_fork = [q for q in (_legs[0]["p0_B"], _legs[0]["p1_B"]) if any(math.dist(q, w) < 1e-3 for w in (_legs[1]["p0_B"], _legs[1]["p1_B"]))][0]
_tail = [l for l in pri["lines"] if not l["construction"] and l is not _span and l is not _straight and l not in _legs][0]
_ho = HO_STR["LoadPrimaryString^PX2-1"]["Sketch2"]
_ho_arc = [e for e in _ho if e[0] == "A"][0]
_ho_span = max((e for e in _ho if e[0] == "L"), key=lambda e: math.dist(e[1], e[2]))
_ho_straight = [e for e in _ho if e[0] == "L" and abs(e[2][1]) < 1e-6][0]
_ho_spl = [e[2] for e in _ho if e[0] == "type"]
_ho_sweep = abs(math.atan2(_ho_arc[1][1] - _ho_arc[3][1], _ho_arc[1][0] - _ho_arc[3][0]) - math.atan2(_ho_arc[2][1] - _ho_arc[3][1], _ho_arc[2][0] - _ho_arc[3][0]))
_ho_parts = {"straight": round(math.dist(_ho_straight[1], _ho_straight[2]), 3), "pin_arc": round(_ho_sweep * _ho_arc[4], 3),
             "span": round(math.dist(_ho_span[1][:2], _ho_span[2][:2]), 3), "cam_spline": max(_ho_spl)}
_now_parts = {"straight": _straight["length"], "pin_arc": _kink["length"], "span": _span["length"], "cam_spline": round(_wrap_len, 4)}
_half_now = round(sum(_now_parts.values()), 3)
_half_ho = round(sum(_ho_parts.values()), 3)
_to_fork = round(_half_now + min(_solid_spl) + _tail["length"], 3)
_loop = round(2 * _legs[0]["length"] + max(x for x in _solid_spl if x != _wrap_len), 3)
_knobs = {}
_kd = {d[0].split("@CableKnob")[0]: d[1] for d in KNOB["CableKnob_part"]["dimensions"]}
for _k, _v in MISC["cable_knobs"].items():
    _c = [c for c in _v["cylinders"] if abs(c["rayon"] - 0.0075) < 1e-6][0]
    _kf = KNOB[_k]["faces"]
    _tor = [f for f in _kf if f["kind"] == "torus"]
    if len(_tor) != 1:
        FAILS.append(f"{_k}: {len(_tor)} torus faces")
    _tor = _tor[0]
    _lips = sorted(([f["box_B_lo"][2], f["box_B_hi"][2]] for f in _kf if f["kind"] == "cylinder" and abs(f["r_mm"] - 7.5) < 1e-6), key=lambda z: z[0])
    _knobs[_k.split("/")[-1]] = {
        "axis_B_xy": [round(_c["origine"][0], 4), round(_c["origine"][1], 4)], "r": round(_c["rayon"] * 1000, 4),
        "z_range_B": [round(_v["box_world_mm"][2], 4), round(_v["box_world_mm"][5], 4)],
        "shape": "revolved part (Revolve1 of Sketch1), NOT a plain R 7.5 post: an R %.1f cable groove on the R %.1f circle at mid-height, between two lips" % (_tor["minor_r_mm"], _tor["major_r_mm"]),
        "groove": {"surface": "torus about the knob axis", "centre_B": _tor["centre_B"], "axis_B": _tor["axis_B"], "major_r": _tor["major_r_mm"], "minor_r": _tor["minor_r_mm"],
                   "floor_r": round(_tor["major_r_mm"] - _tor["minor_r_mm"], 4), "face_z_range_B": [_tor["box_B_lo"][2], _tor["box_B_hi"][2]], "face_area_mm2": _tor["area_mm2"],
                   "dimensions": {"D1@Sketch1@CableKnob": _kd["D1@Sketch1"], "D2@Sketch1@CableKnob": _kd["D2@Sketch1"], "D3@Sketch1@CableKnob": _kd["D3@Sketch1"], "D4@Sketch1@CableKnob": _kd["D4@Sketch1"]}},
        "lips_R7.5_cylinders_z_B": _lips,
        "lip_height_mm": round(_lips[0][1] - _lips[0][0], 4),
        "groove_edge_chamfer": {"D1@Chamfer1@CableKnob": _kd["D1@Chamfer1"], "angle_deg": round(math.degrees(_kd["D2@Chamfer1"] / 1000), 3)},
        "screw_hole": "countersunk hole for M6: through d%.1f, countersink d%.1f" % (_kd["Thru Hole Dia.@Sketch3"], _kd["Near C'Sink Dia.@Sketch3"]),
        "source": "raw_cableknob_v3.json: every face of the component (torus, two R 7.5 cylinders, chamfer cones, end planes, screw hole) and the part dimensions; axis from the R 7.5 cylinders (raw_misc_v2.json)"}
_post = [a for a in sec3["arcs"] if not a["construction"]][0]
_J = sec3d["lines"][0]["p0_B"] if sec3d["lines"][0]["p0_B"][0] < sec3d["lines"][0]["p1_B"][0] else sec3d["lines"][0]["p1_B"]
_camend = sec3d["lines"][0]["p1_B"] if _J == sec3d["lines"][0]["p0_B"] else sec3d["lines"][0]["p0_B"]
_ho_sec = HO_STR["LoadSecondarySpring^PX2-1"]
_ho_sec_pts = [q[:2] for sk in _ho_sec.values() for e in sk if e[0] in ("L", "A") for q in e[1:4] if isinstance(q, list)]
_now_sec_pts = [q[:2] for row in (sec2, sec3) for l in row["lines"] for q in (l["p0_B"], l["p1_B"])] + \
               [q[:2] for a in sec3["arcs"] for q in (a["p0_B"], a["p1_B"], a["c_B"])]
_sec_dev = max(min(math.dist(q, w) for w in _now_sec_pts) for q in _ho_sec_pts)
_k1 = _knobs["CableKnob-1"]; _k2 = _knobs["CableKnob-2"]

# secondary length in the handoff convention (strings.py secondary(): span from the post centre + wrap to the fixed point)
_ssk = SECSEG["sketches"]["Sketch2"]
_sA, _sT = _ssk["sketch_to_model"], SECSEG["T"]


def _sk_to_B(q):
    m = [(q[0] * _sA[0 + j] + q[1] * _sA[3 + j] + q[2] * _sA[6 + j] + _sA[9 + j]) * 1000 for j in range(3)]
    return part_to_B(m, _sT)


_sspl = [{"p0_B": _sk_to_B(g["p0_sketch_m"]), "p1_B": _sk_to_B(g["p1_sketch_m"]), "length": round(g["length_mm"], 4), "construction": g["construction"]}
         for g in _ssk["segments"] if g["type"] == 3]
_cline = [l for l in sec2["lines"] if l["construction"] and l["length"] > 100][0]
_c_post, _c_cam = sorted((_cline["p0_B"], _cline["p1_B"]), key=lambda q: q[0])
_sec_chain = [{"part": "straight from the post centre to the cam end point", "from_B": _c_post, "to_B": _c_cam, "length": _cline["length"], "construction": True, "kind": "line"}]
_sec_chain_gap = math.dist(_c_post[:2], _post["c_B"][:2])
_at = _c_cam
for _want_constr, _label in [(False, "wrap on the cam, first spline"), (False, "wrap on the cam, second spline"), (True, "last piece of the wrap to the fixed end")]:
    _cand = [g for g in _sspl if g["construction"] == _want_constr and min(math.dist(g["p0_B"], _at), math.dist(g["p1_B"], _at)) < 2e-3
             and not any(abs(g["length"] - c["length"]) < 1e-6 for c in _sec_chain)]
    if len(_cand) != 1:
        FAILS.append(f"secondary handoff chain: {len(_cand)} candidates for '{_label}' at {_at}")
    _g = _cand[0]
    _nxt = _g["p1_B"] if math.dist(_g["p0_B"], _at) < 2e-3 else _g["p0_B"]
    _sec_chain_gap = max(_sec_chain_gap, min(math.dist(_g["p0_B"], _at), math.dist(_g["p1_B"], _at)))
    _sec_chain.append({"part": _label, "from_B": _at, "to_B": _nxt, "length": _g["length"], "construction": _g["construction"], "kind": "spline"})
    _at = _nxt
_sec_ho_sum = round(sum(c["length"] for c in _sec_chain), 4)

# what places the primary kink: relations of Sketch2 (raw_primary_relations_v3.json)
_rels = PRIREL["relations"]
_d3 = [r for r in _rels if r.get("dimension") and r["dimension"][0].startswith("D3@Sketch2")][0]
_corner_sk = [e["point_sketch_mm"] for e in _d3["entities"] if "point_sketch_mm" in e][0]
_corner_B = [round(-_corner_sk[1], 4), round(_corner_sk[0], 4)]          # B = (-y, x) of the part
_kink_y_pred = _corner_B[1] - _kink["r"] * math.tan(math.radians(_kink["sweep_deg"]) / 2)
_fixed_rel = [r for r in _rels if r["type_name"].endswith("FIXED")]
# the same corner in the 2026-11-29 read: the span line produced to the straight (x of the string at the nut)
_hs0, _hs1 = _ho_span[1][:2], _ho_span[2][:2]
_ho_corner_y = _hs0[1] + (_ho_straight[1][0] - _hs0[0]) * (_hs1[1] - _hs0[1]) / (_hs1[0] - _hs0[0])

strings = {
    "provenance": "CAD: sketch lines, arcs and spline lengths of the in-context Load string parts (ISketch.GetLines2 / GetArcs2 / GetSketchSegments, raw_string_sketches_v2.json), mapped to B with the component transform (B = (-y, x, z) of the part). Cable posts from the CableKnob cylinders. Sums are derived and say which segments they contain",
    "correction": "the first issue (commit 6c13c72) said the sketch segments could not be read and gave body volume / area figures as bounds of the string length. Both were wrong: the sketches read as plain numbers, and the body figures bound nothing (audit CAD-02.1 findings 2 and 3). The 460.0..461.3 and 288.0..289.3 mm figures must not be used as string lengths.",
    "Load": {
        "primary": {
            "what": "one string across both cams; the sketch is the +y half, feature Mirror1 makes the -y half. z of the centreline %.4f" % _kink["c_B"][2],
            "sketch": {"Sketch2": pri},
            "path_per_half": [
                {"part": "straight from the centreline to the kink arc", "from_B": _straight["p1_B"] if abs(_straight["p1_B"][1]) < 1e-6 else _straight["p0_B"],
                 "length": _straight["length"]},
                {"part": "kink arc at the nut (the handoff's 'hook pin')", "c_B": _kink["c_B"], "r": _kink["r"], "sweep_deg": _kink["sweep_deg"], "length": _kink["length"]},
                {"part": "span to the cam", "from_B": _span_nut_end, "to_B": _span_cam_end, "length": _span["length"]},
                {"part": "wrap on the cam (spline on a LeftCam edge)", "from_B": _span_cam_end, "chord": _wrap["chord"], "length": round(_wrap_len, 4)},
                {"part": "second spline on the cam, then a straight tail to the fork", "lengths": [min(_solid_spl), _tail["length"]]},
                {"part": "end loop: two straight legs from the fork and a closing spline", "fork_B": _fork, "lengths": [_legs[0]["length"], _legs[1]["length"], max(x for x in _solid_spl if x != _wrap_len)]},
            ],
            "length_mm": {
                "handoff_convention_per_half": {"value": _half_now, "contains": "straight + kink arc + span + cam wrap spline", "parts": _now_parts},
                "to_the_fork_per_half": {"value": _to_fork, "contains": "the above + second cam spline + tail"},
                "end_loop": {"value": _loop, "contains": "two legs + closing spline"},
                "all_solid_segments_per_half": {"value": pri["solid_total_mm"], "contains": "every non-construction segment of Sketch2"},
                "provenance": "derived: sums of CAD sketch segment lengths",
            },
            "vs_handoff_2026-11-29": {
                "handoff_read": {"file": "Handoff_2026-11-29/data/cad_temp/px2_strings_load.json (copied to the raw folder)", "parts": _ho_parts, "half": _half_ho,
                                 "kink_arc_centre_B": _ho_arc[3], "z": _ho_arc[3][2], "HANDOFF_3.1_value": 166.50},
                "today": {"parts": _now_parts, "half": _half_now, "kink_arc_centre_B": _kink["c_B"]},
                "difference_per_half_mm": round(_half_now - _half_ho, 3),
                "what_changed": "the kink arc centre moved from y %.3f to y %.4f (x unchanged at %.3f), so the straight is %.3f shorter, the span %.3f longer and the cam wrap %.3f shorter. The cam-end tail and loop are unchanged. z dropped %.3f (the Load cam z error, see cam_and_string_z)."
                                % (_ho_arc[3][1], _kink["c_B"][1], _kink["c_B"][0], _ho_parts["straight"] - _now_parts["straight"],
                                   _now_parts["span"] - _ho_parts["span"], _ho_parts["cam_spline"] - _now_parts["cam_spline"], _ho_arc[3][2] - _kink["c_B"][2]),
                "why": {
                    "today": "read from the sketch relations (raw_primary_relations_v3.json). The straight and the span meet at a sketch corner point B(%.4f, %.4f) (relation AtIntersect). D3@Sketch2 = 1.5 is a distance between that corner and an entity outside the sketch; the only point reference of the sketch is a NutV2 vertex, and NutV2's side faces are at y +-3.4: 3.4 + 1.5 = %.1f. So the string centreline turns one string radius outboard of the nut's side face. D4@Sketch2 = 1.5 is the radius of the kink arc, tangent to both lines. The arc centre y follows: corner y - R tan(sweep / 2) = %.4f - 1.5 tan(%.3f / 2) = %.4f (read %.4f). The straight also carries Horizontal and Fixed relations (%d Fixed relations in the sketch)."
                             % (_corner_B[0], _corner_B[1], _corner_B[1], _corner_B[1], _kink["sweep_deg"], _kink_y_pred, _kink["c_B"][1], len(_fixed_rel)),
                    "corner_point_B": _corner_B,
                    "which_nut_vertex": "not identified: the relation's outside entity does not give its coordinates through the API. The nearest NutV2 vertex in (x, y) is %s, %.4f mm from the corner, so D3 is not a point-to-point distance to it; it reads as a distance along y from the y 3.4 face." % (PRIREL["nut_vertices_within_1.6mm_xy_of_corner_B(-183.6433,4.9)"][0]["vertex_B"], PRIREL["nut_vertices_within_1.6mm_xy_of_corner_B(-183.6433,4.9)"][0]["dist_xy_to_corner_mm"]),
                    "2026-11-29": "the same construction on the 2026-11-29 read puts the corner at y %.3f, that is %.3f + 1.5. The sear and the trigger are 5.25 wide per side; the sketch relations of that day were not kept, so what the reference was then is not established (derived from the handoff read, not read)." % (_ho_corner_y, _ho_corner_y - 1.5),
                    "reading": "the kink moved because its reference changed from about y 5.25 to the NutV2 side face at y 3.4. The CAD string of today is drawn for the 6.8 mm wide NutV2. Whether the draw-force model should follow is STR's decision (derived reading; request filed).",
                    "provenance": "CAD (relations, dimensions); the 2026-11-29 corner and the reading are derived",
                },
                "consequence": "the Load primary string in the CAD is %.2f mm shorter per half than the 166.50 every draw-force number was built on (draw_force geom.py PIN_Y = CROSS = 5.352). No force was recomputed here. Until STR decides, 166.50 is the draw-force input (simulated chain) and %.3f is what the CAD holds today." % (_half_ho - _half_now, _half_now),
            },
            "positioned_by": {"dimensions": [d[:2] for d in SDIM[PRI]["dimensions"] if d[2] == "ProfileFeature"],
                              "external_references": [{"feature": e["fonction"], "type": e["type"].strip(), "entity": e["entite"], "status": e["statut"]} for e in SDIM[PRI]["external_refs"]],
                              "status_key": "3 in-context, 0 broken"},
            "bodies": body_rows(STRB[PRI]["bodies"]),
            "bodies_note": "raw body figures only. Volume / section and area / perimeter are NOT centreline lengths and do not bound one; they cover both halves and the end loops.",
            "box_B": box_B_from_part(STRB[PRI]["bodies"][0]["box_part_mm"]),
        },
        "secondary": {
            "what": "one cable per side; the sketches are the +y side, feature Mirror2 makes the -y side",
            "sketch": {"Sketch3 (post loop, z %.1f)" % _post["c_B"][2]: sec3, "3DSketch1 (run to the cam)": sec3d, "Sketch2 (cam plane, z %.4f)" % sec2["lines"][0]["p0_B"][2]: sec2},
            "path_per_side": [
                {"part": "loop round the cable post", "c_B": _post["c_B"], "r": _post["r"], "sweep_deg": _post["sweep_deg"], "length": _post["length"]},
                {"part": "two straight legs from the loop to the junction", "junction_B": _J, "lengths": [l["length"] for l in sec3["lines"]]},
                {"part": "straight run from the junction to the cam end (3D line, z rises %.4f)" % (_camend[2] - _J[2]), "from_B": _J, "to_B": _camend, "length": sec3d["lines"][0]["length"]},
                {"part": "on the cam: solid lines and splines of Sketch2", "line_lengths": [l["length"] for l in sec2["lines"] if not l["construction"]],
                 "spline_lengths": [g["length"] for g in sec2["spline_lengths"] if not g["construction"]]},
            ],
            "length_mm": {
                "post_centre_to_cam_end_line": {"value": [l["length"] for l in sec2["lines"] if l["construction"] and l["length"] > 100][0],
                                                "contains": "construction line of Sketch2 from the cam end point to the post centre (the handoff's 'string line through the post centre')"},
                "all_solid_segments_per_side": {"value": round(sec2["solid_total_mm"] + sec3["solid_total_mm"] + sec3d["solid_total_mm"], 4),
                                                "contains": "every non-construction segment of Sketch2, Sketch3 and 3DSketch1"},
                "handoff_convention_per_side": {
                    "value": _sec_ho_sum,
                    "contains": "construction line from the post centre to the cam end point + two solid splines on the cam + one construction spline to the fixed end. Two of the four segments are construction geometry: this is the model's string line (through the post centre, HANDOFF 3.1 and TRANSLATION_SHEET), not the drawn cable, which goes round the post",
                    "segments": _sec_chain,
                    "convention_source": "Handoff_2026-11-29/code/draw_force/strings.py, secondary(): L = span + s, the span from POST to the tangent point on the secondary pitch curve and s along that curve to its fixed end",
                    "handoff_model": {"L": HO_SEC["L"], "span": HO_SEC["span"], "wrap": HO_SEC["wrap"], "tangent_point": HO_SEC["tangent_point"], "fixed_point": HO_SEC["fixed_point"],
                                      "HANDOFF_3.1_value": 165.02, "provenance": "handoff model run 2026-12-01 (tools/read_handoff_secondary_cad02.py), not a CAD read; it uses arcs with rounded centres",
                                      "span_vs_CAD_line": round(HO_SEC["span"] - _cline["length"], 4), "wrap_vs_CAD_splines": round(HO_SEC["wrap"] - (_sec_ho_sum - _cline["length"]), 4)},
                    "difference_CAD_minus_handoff_model_mm": round(_sec_ho_sum - HO_SEC["L"], 4),
                    "unchanged_since_2026-11-29": "every line, arc and spline length of the secondary read on 2026-11-29 is unchanged today (largest plan deviation %.4f mm)" % _sec_dev,
                    "correction": "the second issue (commit ea5f7ac) left this value empty, saying the convention could not be recovered from the number. It is written in the handoff code (audit CAD-02.2 finding 1).",
                },
                "provenance": "derived: sums of CAD sketch segment lengths",
            },
            "positioned_by": {"dimensions": [d[:2] for d in SDIM[SEC]["dimensions"] if d[2] == "ProfileFeature"],
                              "external_references": [{"feature": e["fonction"], "type": e["type"].strip(), "entity": e["entite"], "status": e["statut"]} for e in SDIM[SEC]["external_refs"]],
                              "status_key": "3 in-context, 0 broken",
                              "note": "Plane2 (the post-loop sketch plane) has BROKEN references to the CableKnob and Tensioner faces: the loop no longer follows the knob if the knob moves."},
            "bodies": body_rows(STRB[SEC]["bodies"]),
            "bodies_note": "raw body figures only, not string lengths",
            "box_B": [box_B_from_part(b["box_part_mm"]) for b in STRB[SEC]["bodies"]],
        },
    },
    "Preload_in_B": {
        "note": "Preload string sketches were not read (the Preload parts are suppressed in the saved Load configuration, and the configuration was not switched in the rework session). Only body figures and z bands from the first session's Preload solve are given; they are not string lengths.",
        "primary": {"bodies": body_rows(PREB["PreloadPrimaryString^PX2-1"]["bodies"]),
                    "z": r4([PREB["PreloadPrimaryString^PX2-1"]["box_world_mm"][2], PREB["PreloadPrimaryString^PX2-1"]["box_world_mm"][5]])},
        "secondary": {"bodies": body_rows(PREB["PreloadSecondaryString^PX2-1"]["bodies"]),
                      "z": r4([PREB["PreloadSecondaryString^PX2-1"]["box_world_mm"][2], PREB["PreloadSecondaryString^PX2-1"]["box_world_mm"][5]])},
    },
    "anchors": {
        "status": "read",
        "provenance": "CAD (Load configuration as saved, stow pose)",
        "primary": {
            "on_centreline_at_nut_B": _straight["p1_B"] if abs(_straight["p1_B"][1]) < 1e-6 else _straight["p0_B"],
            "kink_arc": {"c_B": _kink["c_B"], "r": _kink["r"], "mirror": "same at -y", "source": "LoadPrimaryString Sketch2 arc; D3/D4@Sketch2 = 1.5"},
            "leaves_kink_at_B": _span_nut_end, "meets_cam_at_B": _span_cam_end,
            "cam_end_fork_B": _fork,
            "cam_end_note": "past the fork the string closes in a loop (two legs of %.4f and a %.4f spline): the end loop on the cam. The cam-side geometry follows LeftCam edges in context." % (_legs[0]["length"], max(x for x in _solid_spl if x != _wrap_len)),
        },
        "secondary": {
            "post_loop": {"c_B": _post["c_B"], "r": _post["r"], "source": "LoadSecondaryString Sketch3 arc (centreline of the cable)"},
            "cable_posts": _knobs,
            "junction_B": _J, "cam_end_B": _camend,
            "notes": [
                "the loop centre is on the CableKnob-1 axis to %.4f mm in (x, y)" % math.dist(_post["c_B"][:2], _k1["axis_B_xy"]),
                "the -y cable is a mirror of the +y one about y 0, so its loop centre is at y %.4f while CableKnob-2 is at y %.4f: %.4f mm apart. This is the A. Handles 0.05 mm offset (midarm_and_handles_offsets) seen twice."
                % (-_post["c_B"][1], _k2["axis_B_xy"][1], abs(-_post["c_B"][1] - _k2["axis_B_xy"][1])),
                "the cable sits in the knob groove: the cable centreline (R %.1f about the knob axis, z %.4f, section R 1.5) is the centre circle of the groove torus (major R %.1f, minor R %.1f, centre z %.4f). Centre circles %.4f mm apart on CableKnob-1. This is as designed, not an error."
                % (_post["r"], _post["c_B"][2], _k1["groove"]["major_r"], _k1["groove"]["minor_r"], _k1["groove"]["centre_B"][2],
                   math.hypot(math.dist(_post["c_B"][:2], _k1["groove"]["centre_B"][:2]), _post["c_B"][2] - _k1["groove"]["centre_B"][2])),
                "on the -y side the mirrored cable is therefore drawn %.4f mm off its groove in y (first note)." % abs(-_post["c_B"][1] - _k2["groove"]["centre_B"][1]),
            ],
            "correction": "the second issue (commit ea5f7ac) said that half the cable section is inside the R 7.5 knob cylinder and listed it as a CAD error. Only the knob's cylinders had been read. The knob has a groove made for this cable (audit CAD-02.2 finding 2); the statement is withdrawn.",
        },
        "string_at_nut_Load_B_x": round(-STRB[PRI]["bodies"][0]["box_part_mm"][4] + 1.5, 3),
        "secondary_string_rear_end_Load_B_x": round(-STRB[SEC]["bodies"][0]["box_part_mm"][4] + 1.5, 3),
    },
}
CHECKS += [
    check("primary_string_at_nut_sketch_vs_body", abs(strings["anchors"]["primary"]["on_centreline_at_nut_B"][0] - strings["anchors"]["string_at_nut_Load_B_x"]) < 2e-3,
          f'{strings["anchors"]["primary"]["on_centreline_at_nut_B"]} vs {strings["anchors"]["string_at_nut_Load_B_x"]}'),
    check("primary_half_handoff_file_reproduces_166.50", abs(_half_ho - 166.50) < 0.01, str(_half_ho)),
    check("primary_solid_total_is_path_plus_loop", abs(pri["solid_total_mm"] - (_to_fork + _loop)) < 5e-3, f'{pri["solid_total_mm"]} vs {_to_fork} + {_loop}'),
    check("secondary_loop_on_CableKnob1_axis", math.dist(_post["c_B"][:2], _k1["axis_B_xy"]) < 1e-3 and abs(_post["r"] - 7.5) < 1e-3, f'{_post["c_B"]} {_k1["axis_B_xy"]}'),
    check("secondary_unchanged_in_plan_vs_handoff_read", _sec_dev < 2e-3, f"{_sec_dev:.5f}"),
    check("secondary_cable_centreline_is_knob_groove_centre_circle",
          abs(_post["r"] - _k1["groove"]["major_r"]) < 1e-3 and abs(_post["c_B"][2] - _k1["groove"]["centre_B"][2]) < 1e-3 and abs(_k1["groove"]["minor_r"] - 1.5) < 1e-6
          and math.dist(_post["c_B"][:2], _k1["groove"]["centre_B"][:2]) < 1e-3, f'cable {_post["c_B"]} r {_post["r"]} vs groove centre {_k1["groove"]["centre_B"]} major {_k1["groove"]["major_r"]} minor {_k1["groove"]["minor_r"]}'),
    check("knob_R7.5_cylinders_are_two_lips_only", all(len(k["lips_R7.5_cylinders_z_B"]) == 2 and k["lip_height_mm"] < 0.3 for k in _knobs.values()), str(_k1["lips_R7.5_cylinders_z_B"])),
    check("secondary_handoff_convention_sum_vs_handoff_model", abs(_sec_ho_sum - HO_SEC["L"]) < 0.01 and abs(HO_SEC["L"] - 165.02) < 0.005, f'{_sec_ho_sum} vs {HO_SEC["L"]}'),
    check("secondary_handoff_convention_chain_is_continuous", _sec_chain_gap < 2e-3, f"{_sec_chain_gap:.5f}"),
    check("secondary_chain_ends_at_handoff_fixed_point", math.dist(_sec_chain[-1]["to_B"][:2], HO_SEC["fixed_point"]) < 0.01, f'{_sec_chain[-1]["to_B"]} vs {HO_SEC["fixed_point"]}'),
    check("primary_kink_centre_from_corner_and_fillet", abs(_kink_y_pred - _kink["c_B"][1]) < 2e-3 and abs(_corner_B[1] - (3.4 + 1.5)) < 2e-3, f'{_kink_y_pred:.4f} vs {_kink["c_B"][1]}, corner {_corner_B}'),
    check("secondary_run_joins_loop_legs", all(min(math.dist(_J, l["p0_B"]), math.dist(_J, l["p1_B"])) < 1e-3 for l in sec3["lines"]), str(_J)),
]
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
    "why_not_solved_in_SolidWorks": "two things were tried or weighed. (1) A drag in memory (IDragOperator on the read-only assembly, rework session 2026-12-01): tried and it does not move the mechanism. With PlateArm-1, ArmSpacer-1 or PlateSliderV3-4 added to the operator (children of the flexible subassemblies A. Arm and A. Slider), BeginDrag and Drag return True for translation steps of 2 to 4 mm in modes 0 and 2, and no transform changes. With the subassembly component A. Arm-1 itself, three steps of 4.2 mm moved the carriage by 0.0026 mm in total. The document was closed without saving afterwards. (2) A temporary angle or distance mate on the lever would drive it, but that is a mate edit, which this read-only task does not make. The Load mates themselves do not drive the linkage to an angle: the lever has no angle mate, the carriage is on path mates with a limit distance (0..165.34 mm), and Concentric24 (midarm_M to the rear-pin dowel) is the only midarm-carriage joint.",
    "what_is_needed": "one of: (a) a CAD task allowed to add a temporary mate in memory (lever angle 133.6 deg, or rear pin distance 2.725 mm on RearPin_TravelLimit), read the transforms and run the interference check, then close without saving; (b) the operator drags the lever to full draw in the SolidWorks window and leaves it unsaved for a CAD session to read. Filed as a request to SUP (CAD lane judgement: (a) is the practical one; no GUI request was filed because (b) needs the operator and a CAD session at the same time).",
    "pins_B": {"crank_pin": r4(C1), "rear_pin": r4(S1), "front_pin": r4(F1), "closer_rod": r4(K1)},
    "rear_pin_x_vs_handoff": {"handoff": -180.8, "here": round(S1[0], 4)},
    "group_rotation_deg": {g: round(math.degrees(math.atan2(q[0][2], q[0][0])), 4) for g, (q, _) in moves.items()},
    "closer_bushing_warning": f"with Parallel14 the trimmed closer bushing keeps its stow orientation: its stadium is {bush_h:.2f} mm tall in z (end arcs d4.1 centred {abs(ycyl('A. Slider-1/2x1 Oblong Slider Trimmed-1', 4.1)[0][1]-ycyl('A. Slider-1/2x1 Oblong Slider Trimmed-1', 4.1)[1][1]):.2f} apart vertically). In the 4.2 mm straight slot at z 17 it cannot fit in that orientation. Either the bushing turns in service (Parallel14 is a modelling constraint) or the closer branch is wrong. Not resolved here; filed.",
    "transforms": fd_tf,
    "convention": "p_B = p_part . R + T (row vector), as CAD-01 transforms.json",
    "provenance": "derived from CAD geometry (no SolidWorks solve)",
}

# ------------------------------------------------------------------ saved Load pose vs CAD-00
_c00 = CAD00["load_saved_pose"]["components"]
_n = 0
_dR = _dT = 0.0
_missing = []
for _name, _v in POSP["positions_Load"].items():
    if _v["suppression"] != 2 or _v["T"] is None:
        continue
    if _name not in _c00:
        _missing.append(_name)
        continue
    _n += 1
    _dR = max(_dR, max(abs(a - b) for a, b in zip(_v["T"][:9], _c00[_name]["R_rowvec"])))
    _dT = max(_dT, max(abs(a * 1000 - b) for a, b in zip(_v["T"][9:12], _c00[_name]["T_mm"])))
load_pose_check = {"resolved_components_compared": _n, "max_abs_dR": float(f"{_dR:.2e}"), "max_abs_dT_mm": float(f"{_dT:.2e}"),
                   "not_in_CAD00": _missing, "source": "raw_positions_paths_v2.json (rework read) against data/cad_snapshots/2026-11-30_CAD-00_positions.json",
                   "note": "the CAD-00 file is rounded to 5 decimals of a millimetre, which sets the floor of dT"}
CHECKS.append(check("load_pose_identical_to_CAD00", _n >= 200 and not _missing and _dR < 1e-6 and _dT < 1e-4, f"{_n} components, dR {_dR:.1e}, dT {_dT:.1e} mm"))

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
        "opened": "read-only (OpenDoc6 options Silent|ReadOnly), configuration Load as saved; Preload shown once in the first session for the mate states and cam/string z, then CloseAllDocuments(True) and reopened; rework session: three read-only opens, each closed with CloseAllDocuments(True); second rework session (after audit CAD-02.2): one read-only open, whats_wrong empty, save flag False at close, closed with CloseAllDocuments(True); nothing saved. PX2.SLDASM file time 1796018673.264 (2026-11-30 07:04:33) before and after",
        "load_pose_vs_CAD00": load_pose_check,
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
