"""CAD-16: read-only CAD read of the dowel material and the carriage rear-pin bore fits (request CAD-1796174679, TRIG-22).

Builds data/cad_snapshots/2026-12-02_dowels_fits.json from the raw SolidWorks reads in
data/cad_exports/2026-12-02_CAD-16_raw/ (made by the calls listed in sw_reads_cad16.py).
Frame B, mm. Every value is read from the CAD model ("from CAD"): nominal design geometry, not a measurement.

    python data/cad_exports/tools/build_cad16.py          # writes the snapshot, prints the headline
    python data/cad_exports/tools/build_cad16.py --check  # rebuilds in memory, compares with the committed file
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data/cad_exports/2026-12-02_CAD-16_raw"
OUT = ROOT / "data/cad_snapshots/2026-12-02_dowels_fits.json"

DOWELS = ["3x33 Dowel", "3x27 Dowel", "3x22 Dowel", "3x7.5 Dowel"]
SLOTTED = ["A. Slider-1/SliderBody_OutPlateV2-1", "A. Slider-1/MirrorSliderBody_OutPlateV2-2",
           "A. Slider-1/SliderBody_MidPlateV2-1", "A. Slider-1/MirrorSliderBody_MidPlateV2-2"]
BORED = {"A. Slider-1/PlateSliderV3-4": 1.5, "A. Slider-1/PlateSliderV3_M-2": 1.5,
         "A. Arm-1/PlateMidarmV2-2": 1.55, "A. Arm-1/PlateMidarmV2_M-1": 1.55}
REAR_PIN = "A. Slider-1/3x33 Dowel-2"
# Library values of the assigned SolidWorks materials, read from
# C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\lang\english\sldmaterials\solidworks materials.sldmat (SIGYLD, SIGXT, EX, DENS).
LIBRARY = {
    "Alloy Steel": {"E_MPa": 210000.0, "yield_MPa": 620.422, "uts_MPa": 723.8256, "density_kg_m3": 7700.0},
    "7075-T6, Plate (SS)": {"E_MPa": 72000.0, "yield_MPa": 505.0, "uts_MPa": 570.0, "density_kg_m3": 2810.0},
    "7075-T6 (SN)": {"E_MPa": 72000.0, "yield_MPa": 505.0, "uts_MPa": 570.0, "density_kg_m3": 2810.0},
    "6061-T6 (SS)": {"E_MPa": 69000.0, "yield_MPa": 275.0, "uts_MPa": 310.0, "density_kg_m3": 2700.0},
}
LANDMARKS = {"nut pivot": (-185.99, 16.0), "trigger pivot": (-215.89, 6.0), "lever pivot": (-229.89, 6.0)}


def load(name):
    return json.loads((RAW / name).read_text(encoding="utf-8"))


def r4(x):
    return round(x, 4)


def pt_seg(p, a, b):
    ax, az = a
    vx, vz = b[0] - ax, b[1] - az
    l2 = vx * vx + vz * vz
    t = max(0.0, min(1.0, ((p[0] - ax) * vx + (p[1] - az) * vz) / l2)) if l2 > 0 else 0.0
    q = (ax + t * vx, az + t * vz)
    return math.hypot(p[0] - q[0], p[1] - q[1]), q


def crosses(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def seg_seg(a, b, c, d):
    """Least distance between axis segment ab and edge segment cd; returns (distance, point on cd)."""
    if crosses(a, b, c, d):
        return 0.0, c
    best = min(((pt_seg(c, a, b)[0], c), (pt_seg(d, a, b)[0], d)), key=lambda t: t[0])
    for p in (a, b):
        x, q = pt_seg(p, c, d)
        if x < best[0]:
            best = (x, q)
    return best


def edge_segments(e):
    if e["t"] == "L":
        return [(e["p0"], e["p1"])]
    pts = e["pts"]
    return [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]


def edge_text(e):
    if e["t"] == "L":
        return "line (%.4f, %.4f)-(%.4f, %.4f)" % (*e["p0"], *e["p1"])
    if e["t"] == "A":
        return "arc R%.4f centre (%.4f, %.4f)" % (e["r"], *e["c"])
    return "spline (tessellated)"


def edge_points(e):
    return [e["p0"], e["p1"]] if e["t"] == "L" else e["pts"]


def nearest_edges(part, a, b, r_own, n=6):
    """Edges of every y-normal planar face of `part`, sorted by least distance to the axis segment ab.
    Edges lying entirely at r_own from the axis (the existing cut itself) are skipped."""
    rows = []
    for f in part["faces"]:
        for loop in f["loops"]:
            for e in loop["edges"]:
                if all(abs(pt_seg(p, a, b)[0] - r_own) < 0.003 for p in edge_points(e)):
                    continue
                d, q = min((seg_seg(a, b, c, dd) for c, dd in edge_segments(e)), key=lambda t: t[0])
                # an arc concentric with the axis point: use its exact radius, not the tessellation
                if e["t"] == "A" and a == b and math.dist(e["c"], a) < 0.005:
                    d = e["r"]
                rows.append({"face_y_B": f["y"], "face_area_mm2": f["area_mm2"], "outer_loop": loop["outer"],
                             "edge": edge_text(e), "least_distance_to_axis_mm": r4(d), "at_B_xz": [r4(q[0]), r4(q[1])]})
    rows.sort(key=lambda r: (r["least_distance_to_axis_mm"], r["face_y_B"]))
    out, seen = [], set()
    for r in rows:
        key = (r["edge"], r["least_distance_to_axis_mm"])
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
        if len(out) == n:
            break
    return out


def slot_caps(part):
    """End-cap centres of the rear slot: the R2.1 arcs whose centre lies on z 6."""
    caps = set()
    for f in part["faces"]:
        for loop in f["loops"]:
            for e in loop["edges"]:
                if e["t"] == "A" and abs(e["r"] - 2.1) < 1e-3 and abs(e["c"][1] - 6.0) < 1e-3:
                    caps.add((round(e["c"][0], 4), round(e["c"][1], 4)))
    xs = sorted(c[0] for c in caps)
    return (xs[0], 6.0), (xs[-1], 6.0)


def arc_centre_near(parts, target, tol=0.05):
    best = None
    for part in parts:
        for f in part["faces"]:
            for loop in f["loops"]:
                for e in loop["edges"]:
                    if e["t"] == "A":
                        d = math.dist(e["c"], target)
                        if d < tol and (best is None or d < best[0]):
                            best = (d, e["c"], e["r"])
    return best


def build():
    dw = load("dowels_raw.json")
    feats = load("plates_feats.json")
    edges = load("plate_edges_B.json")
    cyl = load("cyl_raw.json")
    boxes = load("boxes_B.json")

    # ---------------- dowels
    dowels = {}
    for n in DOWELS:
        d = dw[n]
        mat, db = d["material"]["Default"]
        dims = {x["name"].split("@")[0] + "@" + x["name"].split("@")[1]: x["value"] for x in d["dims"]}
        props = {k: v for k, v in d["custom_props"].items() if v}
        dowels[n] = {
            "file": "Fasteners\\3mm\\%s.SLDPRT" % n,
            "configurations": d["configs"],
            "material_assigned": mat if mat else "none assigned",
            "material_database": db if db else None,
            "density_kg_m3_in_file": r4(d["density_kg_m3"]),
            "mass_g_in_file": r4(d["mass_g"]),
            "library_values_of_assigned_material": (dict(LIBRARY[mat], note="SolidWorks library entry for the material name, not a grade or a certificate") if mat else None),
            "hardness_or_grade": "none in the file (no custom property, no summary comment, material is a generic library name)",
            "bom_or_supplier_note": "none (custom properties empty at file and configuration level; summary title/subject/keywords/comment empty)",
            "summary_info": {k: d["summary"][k] for k in ("author", "comment", "savedby", "created", "saved")},
            "tolerance_on_any_dimension": "none (every dimension tolerance type 0 = none)",
            "body_box_part_mm": d["body_box_mm"],
            "cylinder_diameters_mm": d["cyl_diams_mm"],
            "dimensions_mm": dims,
            "features": [f[0] for f in d["features"][13:]],
        }
    for n in ("3x33 Dowel", "3x27 Dowel"):
        L = dowels[n]["dimensions_mm"]["D7@Sketch1"]
        dowels[n]["geometry_from_Sketch1"] = (
            "revolved profile: head R2.5 x 1.0 (z 0..-1), shank d3.0 x %.1f (z -1..-%.1f), ring R3.0 x 0.5 (z -%.1f..-%.1f) "
            "= the retaining clip modelled as part of the pin, stub d3.0 x 2.5 to z -%.1f. Sketch2 + Cut-Extrude1 trim head and ring "
            "to a clip-like outline (no d5 or d6 full cylinder remains, body box y -2.5..3.0). No ring groove is cut in the shank: "
            "the shank is a plain d3.0 cylinder over its full length. Fillet1 R0.25, Fillet2 R0.5."
            % (L, L + 1, L + 1, L + 1.5, L + 4))
    dowels["3x22 Dowel"]["file_content_note"] = (
        "the file named 3x22 holds the same 27 mm shank as 3x27 (D7@Sketch1 = 27.0, body 31.0 long; an extra D2@Sketch1 = 31.0), "
        "has no material (density 1000 kg/m3 = SolidWorks default) and has no instance in PX2.SLDASM (CAD-01 pack: 0 components)")
    dowels["3x7.5 Dowel"]["geometry_from_Sketch1"] = "plain cylinder d3.0 x 7.5 (Sketch1 circle R1.5, Boss-Extrude1 7.5), no chamfer, no head"

    # ---------------- instances and bore fits
    def bores_on(dowel_key):
        T = cyl[dowel_key]["T"]
        c3 = [c for c in cyl[dowel_key]["cyl"] if c["d"] == 3.0][0]
        o = [sum(c3["o"][i] * T[3 * i + j] for i in range(3)) + T[9 + j] * 1e3 for j in range(3)]
        a = [sum(c3["a"][i] * T[3 * i + j] for i in range(3)) for j in range(3)]
        hits = {}
        for k, v in cyl.items():
            if isinstance(v, str) or "Dowel" in k:
                continue
            Tk = v["T"]
            for c in v["cyl"]:
                ow = [sum(c["o"][i] * Tk[3 * i + j] for i in range(3)) + Tk[9 + j] * 1e3 for j in range(3)]
                aw = [sum(c["a"][i] * Tk[3 * i + j] for i in range(3)) for j in range(3)]
                if abs(sum(aw[i] * a[i] for i in range(3))) < 0.99999:
                    continue
                dv = [ow[i] - o[i] for i in range(3)]
                s = sum(dv[i] * a[i] for i in range(3))
                if math.sqrt(max(0.0, sum(x * x for x in dv) - s * s)) < 0.05:
                    hits.setdefault(k, set()).add(c["d"])
        return [r4(o[0]), r4(o[2])], {k: sorted(v) for k, v in sorted(hits.items())}

    pins = {}
    for key, role in [("A. Slider-1/3x33 Dowel-2", "rear carriage pin (midarm to carriage, runs in the rear straight slot)"),
                      ("A. Slider-1/3x33 Dowel-1", "front carriage pin (runs in the front slot and curve)"),
                      ("A. Slider-1/3x7.5 Dowel-1", "closer rod, left"), ("A. Slider-1/3x7.5 Dowel-2", "closer rod, right"),
                      ("A. Arm-1/3x27 Dowel-1", "crank pin (lever to midarm)"), ("A. Arm-1/3x33 Dowel-1", "lever pivot")]:
        axis, hits = bores_on(key)
        box = boxes.get(key)
        pins[key] = {"role": role, "axis_B_xz_at_saved_Load_pose": axis, "pin_d_mm": 3.0,
                     "y_extent_B": [box[1], box[4]] if box else None,
                     "coaxial_cylinders_d_mm (every cylindrical face on this axis, bores and outer faces)": hits}

    fits = {
        "PlateSliderV3 / PlateSliderV3_M rear-pin bore": {
            "bore_d_mm": 3.0, "pin_d_mm": 3.0, "nominal_diametral_clearance_mm": 0.0,
            "tolerance": "none dimensioned (no dimension of PlateSliderV3 or PlateSliderV3_M carries a tolerance; no hole-wizard fit; no drawing exists)",
            "fit": "not specified: line-to-line nominal. Whether it is a press, transition or slip fit is nowhere in the CAD",
            "sources": "cylinder faces d3.0 coaxial with 3x33 Dowel-2 on PlateSliderV3-4 and PlateSliderV3_M-2; candidate driving dims D2/D15@Sketch1 = 3.0 (face-to-dimension mapping not read)",
            "boss_around_bore": "concentric arc R3.5 (d7.0) on both plate faces: wall 2.0 at d3.0",
            "material": "7075-T6, Plate (SS) (CAD-14)",
        },
        "PlateMidarmV2 / PlateMidarmV2_M rear eye bore": {
            "bore_d_mm": 3.1, "pin_d_mm": 3.0, "nominal_diametral_clearance_mm": 0.1,
            "tolerance": "none dimensioned (no tolerance on any dimension; no hole-wizard fit; no drawing exists)",
            "fit": "clearance 0.1 on diameter, nominal only",
            "sources": "cylinder faces d3.1 coaxial with 3x33 Dowel-2; D3@Sketch1@PlateMidarmV2 = 3.1, D1/D2@Sketch2@PlateMidarmV2_M = 3.1",
            "eye_around_bore": "concentric arc R4.0 (d8.0) on the y 0 and y +-2.5 faces: eye 2.5 thick per half (y 0..2.5 and -2.5..0), wall 2.45 at d3.1",
            "material": "7075-T6 (SN)",
        },
        "PlateMidarmV2 / _M crank-pin bore (3x27 Dowel-1)": {
            "bore_d_mm": 3.1, "pin_d_mm": 3.0, "nominal_diametral_clearance_mm": 0.1, "tolerance": "none dimensioned"},
        "PlateSliderV3 / _M front-pin and closer-rod bores": {
            "bore_d_mm": 3.0, "pin_d_mm": 3.0, "nominal_diametral_clearance_mm": 0.0, "tolerance": "none dimensioned"},
        "oblong sliders on the rear pin (2x2 Oblong Slider-2/-4 in the OutPlates, 4.3x0 Oblong Slider-2/-3 in the MidPlates)": {
            "bore_d_mm": 3.0, "outer_end_d_mm": 4.1, "slot_width_mm": 4.2, "slider_in_slot_clearance_mm": 0.1,
            "material": "iglidur W300 (PX2 Materials)", "tolerance": "none dimensioned"},
        "M3 4mm Thick Spacer on the rear pin": {"bore_d_mm": 3.1, "pin_d_mm": 3.0},
        "drawings": "the only SLDDRW under PX2 is SDSliderTest/Drawings.SLDDRW, which references SDSliderTest/SliderPlatesAssembly.SLDASM only (legacy); no drawing of any PX2 part, so no fit callout exists anywhere",
    }
    part_info = {k: {"file": v["file"].split("OneDrive\\PX2\\")[-1], "material": v["material"][0],
                     "toleranced_dimensions": [d for d in v["dims"] if d["tt"] != 0],
                     "hole_wizard_features": v["holewzd"]} for k, v in feats.items()}

    # ---------------- A3: room for a 6.2 slot in the four slotted plates
    slots = {}
    for k in SLOTTED:
        a, b = slot_caps(edges[k])
        near = nearest_edges(edges[k], a, b, 2.1, n=8)
        for r in near:
            r["wall_now_4.2_slot_mm"] = r4(r["least_distance_to_axis_mm"] - 2.1)
            r["wall_at_6.2_slot_mm"] = r4(r["least_distance_to_axis_mm"] - 3.1)
        ys = sorted({f["y"] for f in edges[k]["faces"]})
        slots[k] = {
            "file": edges[k]["file"].split("OneDrive\\PX2\\")[-1],
            "material": feats[k]["material"][0],
            "y_faces_B": ys,
            "rear_slot_axis_B_xz": [list(a), list(b)],
            "rear_slot_now": "width 4.2, end caps R2.1 at the two axis ends",
            "A3_slot": "width 6.2, same axis and end-cap centres (end caps R3.1): each end grows 1.0 mm, each side 1.0 mm",
            "nearest_edges": near,
            "least_wall_at_6.2_mm": near[0]["wall_at_6.2_slot_mm"],
        }
    # ---------------- A3: room for a d5 pin in the carriage and midarm rear bores
    bores = {}
    P = tuple(pins[REAR_PIN]["axis_B_xz_at_saved_Load_pose"])
    for k, r_own in BORED.items():
        near = nearest_edges(edges[k], P, P, r_own, n=5)
        for r in near:
            r["wall_now_mm"] = r4(r["least_distance_to_axis_mm"] - r_own)
            r["wall_at_d5.0_mm"] = r4(r["least_distance_to_axis_mm"] - 2.5)
            r["wall_at_d5.1_mm"] = r4(r["least_distance_to_axis_mm"] - 2.55)
        bores[k] = {"file": edges[k]["file"].split("OneDrive\\PX2\\")[-1], "material": feats[k]["material"][0],
                    "bore_d_now_mm": 2 * r_own, "y_faces_B": sorted({f["y"] for f in edges[k]["faces"]}),
                    "nearest_edges": near}

    # ---------------- frame check
    plates = [edges[k] for k in SLOTTED]
    lm = {}
    for name, xz in LANDMARKS.items():
        hit = arc_centre_near(plates, xz)
        lm[name] = {"reference_B": list(xz), "cad_hole_centre": [r4(hit[1][0]), r4(hit[1][1])], "hole_r_mm": hit[2],
                    "residual_mm": r4(hit[0])}
    lp = pins["A. Arm-1/3x33 Dowel-1"]["axis_B_xz_at_saved_Load_pose"]
    lm["lever pivot"]["dowel_axis_B"] = lp
    lm["lever pivot"]["dowel_axis_residual_mm"] = r4(math.dist(lp, LANDMARKS["lever pivot"]))

    worst = min(slots.values(), key=lambda s: s["least_wall_at_6.2_mm"])
    snap = {
        "about": "CAD-16 read-only CAD read for TRIG-22 (request CAD-1796174679, boarded per SUP-1796196717): dowel material and file properties, "
                 "fits of the carriage rear-pin bores, and the room for option A3 (d5 rear pin, 6.2 slot) in the four slotted body plates and the rear-pin bores. "
                 "Frame B, mm, MPa.",
        "provenance": {
            "label": "from CAD: nominal design geometry and file data read from the SolidWorks model. Nothing here is measured on a part (North Star sense); "
                     "the library strength values are SolidWorks library entries for the assigned material name, i.e. assumed properties, not a grade.",
            "geometry": "from CAD", "material_assignment": "from CAD (as assigned in the files, not confirmed by a purchase)",
            "library_strength_values": "assumed (SolidWorks library)", "measured_values": 0,
        },
        "source": {
            "assembly": "Assemblies\\PX2.SLDASM, configuration Load (as saved), opened read-only (OpenDoc6 options Silent|ReadOnly) twice, closed with CloseAllDocuments without saving",
            "dowel_parts": "opened read-only one by one, closed without saving",
            "raw_reads": "data/cad_exports/2026-12-02_CAD-16_raw/", "builder": "data/cad_exports/tools/build_cad16.py",
            "sw_calls": "data/cad_exports/tools/sw_reads_cad16.py",
            "read_only_proof": "mtimes of all 159 *.SLD* files under PX2 identical before and after (raw/mtimes_before.txt, raw/mtimes_after.txt); "
                               "GetSaveFlag False on every document before closing; positions of all 211 components identical between open and close (max |dT| 0); What's Wrong empty",
            "date": "2026-12-02", "pc": "MSI", "solidworks": "33.5.0",
        },
        "frame_check": {"world_to_B": "Load world = B (identity), checked on landmarks", "landmarks": lm},
        "headline": {
            "dowel_material": "3x33, 3x27, 3x7.5 Dowel: 'Alloy Steel' (SOLIDWORKS Materials, generic: library yield 620.4, UTS 723.8 MPa). 3x22 Dowel: none assigned (not used in PX2). "
                              "No hardness, grade, standard, supplier or BOM note in any of the four files.",
            "rear_pin_fit": "carriage plates d3.0 on a d3.0 pin, line-to-line, no tolerance; midarm d3.1, 0.1 clearance, no tolerance. No drawing exists.",
            "A3_6.2_slot": "fits in all four slotted plates; least wall %.2f mm (%s, %s)" % (
                worst["least_wall_at_6.2_mm"], [k for k, s in slots.items() if s is worst][0].split("/")[-1], worst["nearest_edges"][0]["edge"]),
            "A3_d5_bores": "carriage plate boss R3.5 leaves 1.00 at d5.0; midarm eye R4.0 leaves 1.50 at d5.0 (1.45 at d5.1)",
        },
        "notes": [
            "Rear slot, all four plates: same axis z 6.0, end-cap centres x -184.9697 and -17.7297 (B). A 6.2 slot on that axis fits every plate (no wall reaches 0).",
            "Least walls at 6.2 (now at 4.2): plate bottom edge z 0 along the whole slot, 2.9 (3.9), all four plates; "
            "MidPlateV2 rear end, 1.43 (2.43) to the step at x -189.4997, which exists only over the inner 2 mm (|y| 3.5..5.5): the outer 2 mm (|y| 5.5..7.5) continues rearward to x -235.9 (bottom edge) / -265.7; "
            "MidPlateV2 front end, 3.71 (4.71) to the front-curve/closer-branch opening at (-14.6, 12.05); "
            "OutPlateV2, 5.45 (6.45) to the nut-pivot hole R1.5 at (-185.99, 16.0) (5.70 on the mirror plate, R1.25), 5.8 (6.8) to the front slot z 14.9.",
            "The rear slot's rear end cap is the rear stop of the carriage (PinPaths rear line x -183.52 = cap centre + 1.45, data/cad_snapshots/2026-12-01_asbuilt.json): "
            "the MidPlateV2 1.43 mm end wall at 6.2 is the wall that takes the slider at the rear stop, over half the plate thickness. Keeping the rear extremity of the slot where it is "
            "(cap centre moved forward 1.0 to x -183.9697) keeps 2.43 there and costs 1.0 mm of carriage travel at the rear stop; not evaluated here.",
            "Sliders on the rear pin are d4.1 ends in the 4.2 slot (iglidur W300, bore d3.0): option A3 needs new sliders as well as new slots; the 2 mm OutPlateV2 is the thin plate (6061-T6).",
            "d5 rear pin: PlateSliderV3/_M boss R3.5 leaves 1.00 mm (7075-T6) and the PlateMidarmV2/_M eye R4.0 leaves 1.50 at d5.0, 1.45 at d5.1 (7075-T6, eye 2.5 thick per half). "
            "Both are under the 2.0 mm investigate line of AUDIT_STANDARD E and the carriage one is under the trigger group's 1.5 bore-wall rule: A3 needs the boss and the eye grown, not just the bore opened.",
            "Retaining clip: the 3x33 / 3x27 files model the clip as a ring of the pin itself and cut no groove. On the rear pin the ring sits at y -18.5..-19.0, outboard of the M3 4mm Thick Spacer-2 (y -18.5..-14.5) "
            "and of the outer plate (y -12.5), so a real groove would be outside the plate supports. Groove size for a clip on d3 is not in the CAD.",
            "No tolerance and no fit is dimensioned on any part read (dowels, carriage plates, midarm plates, slotted plates, sliders); there is no drawing of any PX2 part.",
        ],
        "dowels": dowels,
        "pins": pins,
        "fits": fits,
        "parts_read": part_info,
        "A3_slot_6_2": slots,
        "A3_rear_bores_d5": bores,
    }
    return snap


def dump(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    snap = build()
    text = dump(snap)
    if "--check" in sys.argv:
        same = OUT.read_text(encoding="utf-8") == text
        print("identical" if same else "DIFFERENT")
        sys.exit(0 if same else 1)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps(snap["headline"], indent=1))
    print(json.dumps(snap["frame_check"], indent=1))
    for k, s in snap["A3_slot_6_2"].items():
        print(k, s["rear_slot_axis_B_xz"], [(r["wall_at_6.2_slot_mm"], r["face_y_B"], r["edge"][:50]) for r in s["nearest_edges"][:4]])
    for k, s in snap["A3_rear_bores_d5"].items():
        print(k, [(r["wall_now_mm"], r["wall_at_d5.0_mm"], r["face_y_B"], r["edge"][:50]) for r in s["nearest_edges"][:3]])
