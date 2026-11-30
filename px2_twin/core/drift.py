"""Drift detector: compare the CAD as built against the twin's parameters.

Three inputs:

* CAD readings. Values read by code from the CAD snapshots in ``data/cad_snapshots/``
  (kind ``snapshot``), or quoted from the CAD change log / handoff where no snapshot
  carries the value yet (kind ``document``, with file and section). Every reading names
  its source.
* ``FIELD_MAP``: every leaf of ``DesignSpec`` is classified exactly once, either as having a
  CAD counterpart (compared) or as not having one (with the reason). A test enforces that a
  new DesignSpec field cannot be added without a classification.
* ``EXPLAINED``: known, intended differences. Each entry pins both the twin value and the CAD
  value, so if either side moves the difference is no longer explained.

Statuses: ``match`` (within tolerance), ``drift`` (unexplained difference), ``explained``,
``pending`` (a CAD counterpart exists but no source gives its value yet; listed, not compared),
``info`` (rules and limits shown beside the CAD value they refer to; never a drift).

Frame B, mm, deg throughout. No conversion happens here: every reading is already in B
(the envelope snapshot states x_B = x_world in Load, residual 0.0033 mm).
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from px2_twin.core.paths import SNAPSHOTS_DIR
from px2_twin.core.schema import CadSnapshot, DesignSpec

ENVELOPE_FILE = "2026-11-30_trigger_zone_envelope.json"
LATCH_FACES_FILE = "2026-11-30_latch_parts_side_faces_B.json"
POSITIONS_FILE = "2026-11-30_CAD-00_positions.json"  # optional: CAD-00 component transforms (saved Load pose)

# Every file in data/cad_snapshots/ this version knows about, with what it does with it.
# A file not listed here makes the CLI stop with exit 3 (a CAD pass happened that drift has not seen).
KNOWN_SNAPSHOTS = {
    "2026-11-29_baseline.json": "the twin's CadSnapshot layer (frozen); checked beside the preset as cad_snapshot: rows",
    ENVELOPE_FILE: "read: SolidWorks dimensions, pivots, plates, slots, midarm, lever, cable posts",
    LATCH_FACES_FILE: "read: NutV2 side faces",
    POSITIONS_FILE: "read: saved Load pose (rear/front/crank pin, R, L, alpha) as an independent cross-check (CAD-00)",
    "trigger_v3_candidate.json": "not a CAD reading: TRIG design candidate (latch profiles), not as-built",
    "trigger_v3_midarm_keepout.json": "not a CAD reading: TRIG keep-out derived from the envelope",
    "trigger_v3_spec_B.json": "not a CAD reading: TRIG profile spec, not as-built",
}

# Documents quoted for values no snapshot carries yet (OneDrive PX2 folder, read-only).
DOC_CHANGES = "OneDrive PX2/Handoff_2026-11-29/CAD_CHANGES_2026-11-29.md (2026-11-30 06:44 copy, sections 1-10)"
DOC_HANDOFF = "OneDrive PX2/Handoff_2026-11-29/HANDOFF.md"
DOC_TRANSLATION = "OneDrive PX2/Handoff_2026-11-29/TRANSLATION_SHEET.md"

LEN_TOL = 0.01   # mm; the envelope's world-to-B residual is 0.0033 mm
FRAME_RESIDUAL = 0.0035  # mm; largest CAD-vs-B landmark residual (CAD-00 frame_check: sear pivot 0.0035)
ANG_TOL = 0.01   # deg


# --------------------------------------------------------------------------------------
# CAD readings
# --------------------------------------------------------------------------------------

@dataclass
class CadReading:
    key: str
    value: Any
    unit: str
    source: str
    kind: str  # "snapshot" (read by code from a CAD export) | "document" (quoted value)
    note: str = ""
    tol: float | None = None  # overrides the row tolerance (quoted values carry their rounding)


def _sample_segment(seg: dict, n: int = 400) -> list[tuple[float, float]]:
    t = seg["type"]
    if t == "line":
        return [tuple(seg["p0"]), tuple(seg["p1"])]
    if t == "polyline":
        return [tuple(p) for p in seg["pts"]]
    cx, cz = seg["c"]
    r = seg["r"]
    if t == "circle":
        return [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    a0 = math.atan2(seg["p0"][1] - cz, seg["p0"][0] - cx)
    a1 = math.atan2(seg["p1"][1] - cz, seg["p1"][0] - cx)
    if seg["ccw"]:
        while a1 <= a0:
            a1 += 2 * math.pi
    else:
        while a1 >= a0:
            a1 -= 2 * math.pi
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    pm = seg.get("pm")
    if pm is not None and min(math.dist(p, pm) for p in pts) > 0.05:
        raise ValueError(f"arc direction inconsistent with its midpoint: {seg}")
    return pts


def _outer_points(part: dict) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for f in part.get("side_faces_B", []):
        for loop in f["loops"]:
            if loop["outer"]:
                for s in loop["segments"]:
                    pts.extend(_sample_segment(s))
    return pts


def _faces_with_hole_at(part: dict, centre: tuple[float, float], tol: float = 0.02) -> list[float]:
    """y levels of the part's side faces that carry a circular hole centred at `centre` (x_B, z_B)."""
    levels = []
    for f in part.get("side_faces_B", []):
        for loop in f["loops"]:
            if loop["outer"]:
                continue
            for s in loop["segments"]:
                if s["type"] == "circle" and math.dist(s["c"], centre) < tol:
                    levels.append(float(f["level_mm"]))
    return sorted(set(levels))


def _arcs(part: dict, r: float, tol: float = 0.005) -> list[dict]:
    out = []
    for f in part.get("side_faces_B", []):
        for loop in f["loops"]:
            for s in loop["segments"]:
                if s["type"] in ("arc", "circle") and abs(s["r"] - r) < tol:
                    out.append({**s, "level_mm": f["level_mm"]})
    return out


def _part(env: dict, name: str) -> dict:
    for group in (env["midarm_plates"], env["lever_plates_bonus"]["parts"], env["neighbours"]):
        for p in group:
            if p["name"] == name:
                return p
    raise KeyError(f"part {name} not in {ENVELOPE_FILE}")


def read_cad(snapshot_dir: Path | None = None) -> dict[str, CadReading]:
    """Read every CAD value the drift check uses. Snapshot values first, then quoted values."""
    sdir = Path(snapshot_dir) if snapshot_dir else SNAPSHOTS_DIR
    env_path = sdir / ENVELOPE_FILE
    lf_path = sdir / LATCH_FACES_FILE
    env = json.loads(env_path.read_text(encoding="utf-8"))
    lf = json.loads(lf_path.read_text(encoding="utf-8"))
    E = f"data/cad_snapshots/{ENVELOPE_FILE}"
    L = f"data/cad_snapshots/{LATCH_FACES_FILE}"
    R: dict[str, CadReading] = {}

    def put(key, value, unit, source, kind="snapshot", note="", tol=None):
        R[key] = CadReading(key, value, unit, source, kind, note, tol)

    # ---- linkage (read from the SolidWorks dimensions themselves) ----
    sd = env["source_dims"]
    put("crank_R", float(sd["crank_R"]["value_mm"]), "mm", f"{E} source_dims.crank_R = {sd['crank_R']['name']}")
    put("midarm_L", float(sd["midarm_L"]["value_mm"]), "mm", f"{E} source_dims.midarm_L = {sd['midarm_L']['name']}")
    lm = env["frame"]["landmarks"]
    put("lever_pivot", tuple(lm["lever_pivot"]["cad_world_xz"]), "mm", f"{E} frame.landmarks.lever_pivot (PlateArm R1.525 bore centre)")
    put("nut_pivot", tuple(lm["nut_pivot"]["cad_world_xz"]), "mm", f"{E} frame.landmarks.nut_pivot (NutV2 R1.5 bore centre)")
    put("sear_pivot", tuple(lm["sear_pivot"]["cad_world_xz"]), "mm", f"{E} frame.landmarks.sear_pivot (Sear R1.5 bore centre)")
    put("trigger_pivot", tuple(lm["trigger_pivot"]["cad_world_xz"]), "mm", f"{E} frame.landmarks.trigger_pivot (TriggerLeft R1.5 bore centre)")
    lk = env["linkage"]
    put("rear_stop_x", float(lk["rear_pin_x_rear_stop_B"]), "mm", f"{E} linkage.rear_pin_x_rear_stop_B (PinPaths rear line start)")
    put("stow_x", float(lk["rear_pin_x_stow_B"]), "mm", f"{E} linkage.rear_pin_x_stow_B")
    val = lk["validation_vs_saved_assembly"]
    put("stow_x_saved", float(val["cad_slider_pin_B"][0]), "mm", f"{E} linkage.validation_vs_saved_assembly.cad_slider_pin_B (saved Load pose)")
    put("alpha_rear_stop", float(lk["alpha_deg_rear_stop"]), "deg", f"{E} linkage.alpha_deg_rear_stop")
    put("alpha_stow", float(lk["alpha_deg_stow"]), "deg", f"{E} linkage.alpha_deg_stow", tol=0.005)

    # ---- CAD-00 position record (independent read of the saved Load pose), if present ----
    pos_path = sdir / POSITIONS_FILE
    if pos_path.exists():
        pos = json.loads(pos_path.read_text(encoding="utf-8"))
        lp = pos["load_saved_pose"]
        Q = f"data/cad_snapshots/{POSITIONS_FILE} load_saved_pose"
        put("cad00_crank_R", float(lp["crank_R_mm"]), "mm", f"{Q}.crank_R_mm")
        put("cad00_midarm_L", float(lp["midarm_L_mm"]), "mm", f"{Q}.midarm_L_mm")
        put("cad00_alpha_stow", float(lp["crank_alpha_deg"]), "deg", f"{Q}.crank_alpha_deg", tol=0.005)
        put("cad00_rear_pin_stow", tuple(lp["rear_pin_B_xz"]), "mm", f"{Q}.rear_pin_B_xz")
        put("cad00_crank_pin_stow", tuple(lp["crank_pin_B_xz"]), "mm", f"{Q}.crank_pin_B_xz")
        put("cad00_lever_pivot", tuple(lp["lever_pivot_B_xz"]), "mm", f"{Q}.lever_pivot_B_xz")

    # ---- body plates (side-face levels and slot geometry) ----
    mid = _part(env, "SliderBody_MidPlateV2-1")
    out = _part(env, "SliderBody_OutPlateV2-1")
    mid_levels = sorted({f["level_mm"] for f in mid["side_faces_B"] if f["area_mm2"] > 1000})
    # MidPlateV2: faces 3.5 (front, 4 mm zone), 5.5 (rear relief x < -189.5), 7.5 (outer).
    put("mid_inner_y", min(mid_levels), "mm", f"{E} SliderBody_MidPlateV2-1 inner side face (x >= -189.5)")
    put("mid_outer_y", max(mid_levels), "mm", f"{E} SliderBody_MidPlateV2-1 outer side face")
    put("out_inner_y", float(out["y_range_B"][0]), "mm", f"{E} SliderBody_OutPlateV2-1 y_range_B[0]")
    put("out_outer_y", float(out["y_range_B"][1]), "mm", f"{E} SliderBody_OutPlateV2-1 y_range_B[1]")
    put("plates_top_z", float(mid["bbox_B"]["z"][1]), "mm", f"{E} SliderBody_MidPlateV2-1 bbox_B.z max")
    slot_ends = _arcs(mid, 2.1)
    rear_ends = sorted({round(s["c"][0], 4) for s in slot_ends if abs(s["c"][1] - 6.0) < 0.5})
    front_ends = sorted({round(s["c"][1], 4) for s in slot_ends if s["c"][0] < -100 and abs(s["c"][1] - 17.0) < 0.5})
    rear_z = sorted({round(s["c"][1], 4) for s in slot_ends if abs(s["c"][1] - 6.0) < 0.5})
    put("rear_slot_z", rear_z[0], "mm", f"{E} SliderBody_MidPlateV2-1 rear slot R2.1 end-arc centres (x {rear_ends})")
    put("front_slot_z", front_ends[0], "mm", f"{E} SliderBody_MidPlateV2-1 front slot rear R2.1 end-arc centre")
    put("slot_width", 2 * float(slot_ends[0]["r"]), "mm", f"{E} SliderBody_MidPlateV2-1 slot end arcs R2.1")
    put("rear_slot_rear_end_x", rear_ends[0], "mm", f"{E} SliderBody_MidPlateV2-1 rear slot rear end-arc centre")
    inner_arc = [s for s in _arcs(mid, 14.9) if math.dist(s["c"], (-15.21, 0.0)) < 0.05]
    if inner_arc:
        put("front_curve_R", float(inner_arc[0]["r"]) + 2.1, "mm",
            f"{E} SliderBody_MidPlateV2-1 front-curve inner wall R14.9 about c0 (-15.21, 0) + 2.1 inner offset (CAD_CHANGES sec. 2)")
    lin = [n for n in env["neighbours"] if n["name"].startswith("IgliCoating")]
    lin_pos = sorted((tuple(n["y_range_B"]) for n in lin if n["y_range_B"][0] > 0))
    put("carriage_gap", (lin_pos[0][1], lin_pos[1][0]), "mm", f"{E} IgliCoating-5 / IgliCoating-1 y_range_B (liner faces either side of the carriage plate)")

    # ---- midarm plates at the rear pin ----
    pin = tuple(val["cad_slider_pin_B"])
    ma_pos = _faces_with_hole_at(_part(env, "PlateMidarmV2-2"), pin)
    ma_neg = _faces_with_hole_at(_part(env, "PlateMidarmV2_M-1"), pin)
    put("midarm_pos_band", (ma_pos[0], ma_pos[-1]), "mm", f"{E} PlateMidarmV2-2 side faces carrying the rear-pin bore")
    put("midarm_neg_band", (ma_neg[0], ma_neg[-1]), "mm", f"{E} PlateMidarmV2_M-1 side faces carrying the rear-pin bore")
    # midarm rear bore relative to the slider (rear) pin -> attach offset (qx, qz)
    bores = [s for s in _arcs(_part(env, "PlateMidarmV2-2"), 1.55) if s["type"] == "circle" and abs(s["c"][1] - pin[1]) < 1.0]
    if bores:
        put("midarm_attach_offset", (round(bores[0]["c"][0] - pin[0], 4), round(bores[0]["c"][1] - pin[1], 4)), "mm",
            f"{E} PlateMidarmV2-2 rear bore centre minus cad_slider_pin_B")
    crank_bore = [s for s in _arcs(_part(env, "PlateArm-1"), 1.5) if s["type"] == "circle"]
    put("dowel_d", 2 * float(crank_bore[0]["r"]), "mm", f"{E} PlateArm-1 crank-pin bore (3x27 Dowel); rear/front pins are 3x33 Dowels")

    # ---- lever (PlateArm) in the saved stow pose ----
    arm_pts = _outer_points(_part(env, "PlateArm-1"))
    P = lm["lever_pivot"]["cad_world_xz"]
    put("lever_reach", round(max(math.dist(p, P) for p in arm_pts), 3), "mm",
        f"{E} PlateArm-1 outer loops: farthest point from the lever pivot (stow pose)")
    put("lever_tip_x", round(max(p[0] for p in arm_pts), 3), "mm", f"{E} PlateArm-1 outer loops: max x_B (stow pose)")
    put("lever_top_z_front", round(max(p[1] for p in arm_pts if p[0] >= -15.21), 3), "mm",
        f"{E} PlateArm-1 outer loops: max z_B for x_B >= -15.21 (front-curve zone, stow pose)")

    # ---- secondary cable posts (CableKnob, R7.5) ----
    for nm, key in (("CableKnob-1", "post_pos"), ("CableKnob-2", "post_neg")):
        bb = _part(env, nm)
        bx = bb["bbox_B"]["x"]
        by = bb["y_range_B"]
        put(key, (round((bx[0] + bx[1]) / 2, 4), round((by[0] + by[1]) / 2, 4)), "mm", f"{E} {nm} bbox centre (x_B, y_B)")

    # ---- nut (latch side faces) ----
    nut = lf["parts"]["NutV2-1"]
    ys = sorted(f["y"] for f in nut)
    put("nut_thickness", round(ys[-1] - ys[0], 4), "mm", f"{L} NutV2-1 outer side faces y {ys[0]} / {ys[-1]}")
    inner = sorted(f["y"] for f in nut if abs(f["y"]) < abs(ys[-1]) - 0.1)
    if len(inner) == 2:
        put("bolt_groove_width", round(inner[1] - inner[0], 4), "mm", f"{L} NutV2-1 groove side faces y {inner[0]} / {inner[1]}")

    # ---- values only available as quoted text (kind=document) ----
    def doc(key, value, unit, where, note="", tol=None):
        put(key, value, unit, where, kind="document", note=note, tol=tol)

    doc("alpha_catch", 28.2, "deg", f"{DOC_CHANGES} sec. 1 (alpha at catch, rear pin -35.21)", tol=0.05)
    doc("alpha_full_draw", 133.6, "deg", f"{DOC_CHANGES} sec. 1 (alpha at full draw, rear pin -180.8)", tol=0.05)
    doc("crank_margin_stow", 1.09, "mm", f"{DOC_CHANGES} sec. 1 (R + L - 210.71)", tol=0.005)
    doc("front_pin_C", (20.0, 11.0), "mm", f"{DOC_CHANGES} sec. 4 (PlateSliderV3 front-pin arm: R4 boss around C(20, 11))")
    doc("closer_rod_C", (5.32, 11.0), "mm", f"{DOC_TRANSLATION} (closer rod = old D1 hole, PlateSliderV3 Sketch1 D4 = 12.22 pitch); {DOC_CHANGES} sec. 4 (3x7.5 Dowel stubs)")
    doc("closer_rod_present", True, "", f"{DOC_CHANGES} sec. 4 (Closer rods: new Fasteners/3mm/3x7.5 Dowel stubs)")
    doc("string_seat_C", (-2.8, 19.5), "mm", f"{DOC_HANDOFF} sec. 2 (C key points: string seat in the hooks); PlateSliderV3 hooks not changed in {DOC_CHANGES}")
    doc("carriage_plate_t", 1.9, "mm", f"{DOC_TRANSLATION} (PlateSliderV3 Boss-Extrude1 1.9 mm)")
    doc("slider_flat", 3.0, "mm", f"{DOC_HANDOFF} sec. 7 step 2 (flats 1.8 -> 3.0); {DOC_CHANGES} sec. 4 (only the Trimmed closer bushing keeps 1.8)")
    doc("slider_across_flats", 4.1, "mm", f"{DOC_CHANGES} sec. 2 (stadium reach 2.05 = half across-flats) and {DOC_TRANSLATION} (across flats 4.1)")
    doc("slider_bore", 3.0, "mm", f"{DOC_TRANSLATION} (oblong sliders: bore 3)")
    doc("slot_wall_clearance", 0.05, "mm", f"{DOC_CHANGES} sec. 2 (outer wall at sqrt(r^2+1.5^2) + 2.05 + 0.05, straights 2.1 = 2.05 + 0.05)")
    doc("front_curve_arc", 104.0, "deg", f"{DOC_CHANGES} sec. 2 (PinPaths: arc R17 about c0, clockwise over 104 deg, ending at (1.285, -4.113))")
    doc("groove_floor_z", 22.5, "mm", f"{DOC_CHANGES} sec. 10 (NutV2 groove floor at z_B 22.5, latched)")
    doc("limb_width", 25.0, "mm", f"{DOC_TRANSLATION} (25mm Limb-1..4, stadium 25x5); 2026-11-29_baseline.json limb.base_width_mm", note="limb parts not changed in the CAD change log")
    doc("limb_thickness", 5.0, "mm", f"{DOC_TRANSLATION} (25mm Limb, stadium 25x5)")
    doc("limbs_per_cam", 2, "", f"{DOC_TRANSLATION} (25mm Limb-1..4, two per cam); {E} limbs_in_box lists 4 limbs")
    doc("limb_E", 40.0, "GPa", f"{DOC_TRANSLATION} (material 'GFRP UD glass-epoxy (bow limb)' EX 40 GPa, PX2 Materials.sldmat)", note="a material card, not a measurement")
    doc("primary_delta", 0.0, "mm", f"{DOC_TRANSLATION} (LoadPrimaryString^PX2 half-length 166.50 = the twin's zero; the CAD change log does not change the strings)")
    doc("secondary_delta", 0.0, "mm", f"{DOC_TRANSLATION} (LoadSecondaryString^PX2 165.02 = the twin's zero)")
    return R


# --------------------------------------------------------------------------------------
# Field map: every DesignSpec leaf, classified once
# --------------------------------------------------------------------------------------

@dataclass
class Row:
    field: str           # DesignSpec path, "derived:<name>" or "cad_snapshot:<path>"
    twin: Any
    cad: Any
    unit: str
    status: str          # match | drift | explained | pending | info
    source: str
    kind: str = ""
    delta: Any = None
    note: str = ""


@dataclass
class Cad:
    """A DesignSpec field with a CAD counterpart.

    `get(readings)` returns the CAD value in the twin field's own form (or None if absent).
    `twin(value)` optionally maps the twin value before the comparison (e.g. a band to its width).
    """
    keys: list[str]
    get: Callable[[dict[str, CadReading]], Any]
    tol: float = LEN_TOL
    unit: str = "mm"
    twin: Callable[[Any, DesignSpec], Any] | None = None
    note: str = ""


@dataclass
class NotCad:
    category: str  # assumed | material | model | rule | solver | pending
    reason: str
    cad_ref: str | None = None  # reading key shown beside the twin value (rule/pending), never compared


def _v(k):
    return lambda R: R[k].value if k in R else None


def _first(k, i):
    return lambda R: R[k].value[i] if k in R else None


def _legacy_nut_thickness(_v_, d: DesignSpec):
    if d.latch.nut_thickness_mm is not None:
        return d.latch.nut_thickness_mm
    ps = d.plates_sliders
    return round(2 * (ps.mid_outer_y_mm - ps.t_mid_mm) - 0.5, 6)  # latch_contact legacy rule


FIELD_MAP: dict[str, Cad | NotCad] = {
    # ---- limbs and strings ----
    "limbs_strings.limb_width_mm": Cad(["limb_width"], _v("limb_width")),
    "limbs_strings.limb_thickness_mm": Cad(["limb_thickness"], _v("limb_thickness")),
    "limbs_strings.limbs_per_cam": Cad(["limbs_per_cam"], _v("limbs_per_cam"), tol=0, unit=""),
    "limbs_strings.E_GPa": Cad(["limb_E"], _v("limb_E"), tol=0.0, unit="GPa"),
    "limbs_strings.E_provenance": NotCad("model", "provenance label of E, not a geometric value"),
    "limbs_strings.section_mode": NotCad("model", "choice of section formula; the CAD limb is a 25x5 stadium (TRANSLATION_SHEET)"),
    "limbs_strings.delta_Lp_mm": Cad(["primary_delta"], _v("primary_delta")),
    "limbs_strings.delta_Ls_mm": Cad(["secondary_delta"], _v("secondary_delta")),
    "limbs_strings.secondary_post_B": Cad(["post_pos"], _v("post_pos")),
    # ---- carriage ----
    "carriage.zR": Cad(["rear_slot_z"], _v("rear_slot_z")),
    "carriage.zF": Cad(["front_slot_z"], _v("front_slot_z")),
    "carriage.dx": Cad(["front_pin_C"], _first("front_pin_C", 0)),
    "carriage.hx": Cad(["string_seat_C"], _first("string_seat_C", 0)),
    "carriage.zs": Cad(["string_seat_C", "rear_slot_z"], lambda R: R["string_seat_C"].value[1] + R["rear_slot_z"].value,
                       note="zs = rear-pin z + string seat z_C"),
    "carriage.qx": Cad(["midarm_attach_offset"], _first("midarm_attach_offset", 0)),
    "carriage.qz": Cad(["midarm_attach_offset"], _first("midarm_attach_offset", 1)),
    "carriage.has_closer_rod": Cad(["closer_rod_present"], _v("closer_rod_present"), tol=0, unit=""),
    "carriage.closer_rod_C": Cad(["closer_rod_C"], _v("closer_rod_C")),
    "carriage.rear_stop_x_B": Cad(["rear_stop_x"], _v("rear_stop_x")),
    # ---- plates and sliders ----
    "plates_sliders.t_mid_mm": Cad(["mid_outer_y", "mid_inner_y"], lambda R: R["mid_outer_y"].value - R["mid_inner_y"].value,
                                   note="4 mm only for x >= -189.5 (Cut-MidRearRelief); the slot zone is inside it"),
    "plates_sliders.t_out_mm": Cad(["out_outer_y", "out_inner_y"], lambda R: R["out_outer_y"].value - R["out_inner_y"].value),
    "plates_sliders.mid_outer_y_mm": Cad(["mid_outer_y"], _v("mid_outer_y")),
    "plates_sliders.out_inner_y_mm": Cad(["out_inner_y"], _v("out_inner_y")),
    "plates_sliders.out_bore_outer_y_mm": NotCad("pending", "2x2 Oblong Slider outer end; pre-change value 14.5 (TRANSLATION_SHEET), the sliders were changed in CAD_CHANGES sec. 4 and no source gives the new y extent. CAD-02."),
    "plates_sliders.mid_bore_inner_y_mm": NotCad("pending", "inner end of the rear-pin MidPlate slider; CAD_CHANGES sec. 4 replaced it by a 4.3x0 Oblong Slider (0.3 stand-off) whose y extent no source gives. CAD-02."),
    "plates_sliders.plate_y_band": Cad(["carriage_plate_t", "carriage_gap"], lambda R: R["carriage_plate_t"].value,
                                       twin=lambda v, d: round(v[1] - v[0], 6),
                                       note="compared: band width = PlateSliderV3 thickness; also checked inside the liner gap (see derived row)"),
    "plates_sliders.t_midarm_mm": Cad(["midarm_pos_band"], lambda R: R["midarm_pos_band"].value[1] - R["midarm_pos_band"].value[0],
                                      note="midarm plate thickness where it carries the rear pin"),
    "plates_sliders.midarm_gap_half_mm": Cad(["midarm_pos_band"], lambda R: R["midarm_pos_band"].value[0],
                                             note="+y plate inner face; the -y plate is a separate derived row"),
    "plates_sliders.slider_flat_mm": Cad(["slider_flat"], _v("slider_flat")),
    "plates_sliders.slider_across_flats_mm": Cad(["slider_across_flats"], _v("slider_across_flats")),
    "plates_sliders.slider_bore_mm": Cad(["slider_bore"], _v("slider_bore")),
    "plates_sliders.slot_width_mm": Cad(["slot_width"], _v("slot_width")),
    "plates_sliders.slot_wall_clearance_mm": Cad(["slot_wall_clearance"], _v("slot_wall_clearance")),
    "plates_sliders.E_slider_MPa": NotCad("material", "iglidur W300 modulus, a material constant (assumed)"),
    "plates_sliders.dowel_d_mm": Cad(["dowel_d"], _v("dowel_d")),
    "plates_sliders.dowel_E_MPa": NotCad("material", "steel dowel modulus (assumed)"),
    "plates_sliders.K_uneven": NotCad("model", "flank load unevenness factor (assumed)"),
    "plates_sliders.pin_bending_a_mm": NotCad("model", "pin bending lever arm calibrated on the detailed beam model (HANDOFF sec. 3.2)"),
    "plates_sliders.mu": NotCad("assumed", "slot friction coefficient"),
    "plates_sliders.use_legacy_y_stations": NotCad("model", "switch between y-station sources"),
    # ---- lever ----
    "lever.pivot_B": Cad(["lever_pivot"], _v("lever_pivot")),
    "lever.crank_radius_mm": Cad(["crank_R"], _v("crank_R")),
    "lever.midarm_length_mm": Cad(["midarm_L"], _v("midarm_L")),
    "lever.grip_radius_mm": Cad(["lever_reach"], _v("lever_reach"),
                                note="farthest point of the lever from its pivot, the definition of the 2026-11-29 value 228.96 (grip point B(-1.24, -5.86))"),
    "lever.usable_angle_deg": NotCad("rule", "lever angle limit used by carriage_statics (handle clearance); a limit, not a CAD dimension", cad_ref="alpha_full_draw"),
    "lever.max_cad_angle_deg": NotCad("rule", "Gabriel's 135 deg maximum (CAD_CHANGES sec. 6); a limit, not a CAD dimension", cad_ref="alpha_rear_stop"),
    # ---- stow ----
    "stow.Rc_mm": Cad(["front_curve_R"], _v("front_curve_R")),
    "stow.arc_deg": Cad(["front_curve_arc"], _v("front_curve_arc"), tol=ANG_TOL, unit="deg"),
    "stow.overshoot_zone_mm": NotCad("rule", "stowed-height rule zone (HANDOFF sec. 3.3, strict rule)"),
    "stow.zmax_mm": NotCad("rule", "stowed-height limit; refers to the plates' top / string underside", cad_ref="plates_top_z"),
    "stow.lever_tip_x_B": NotCad("rule", "lever-space rule for the front slot (HANDOFF sec. 3.3 req. 4); the CAD lever has since been cut to follow the plates (CAD_CHANGES sec. 5)", cad_ref="lever_tip_x"),
    "stow.lever_top_z_B": NotCad("rule", "lever-space rule for the front slot (HANDOFF sec. 3.3 req. 4)", cad_ref="lever_top_z_front"),
    "stow.cad_lever_tip_x_B": Cad(["lever_tip_x"], _v("lever_tip_x")),
    "stow.cad_lever_top_z_B": Cad(["lever_top_z_front"], _v("lever_top_z_front")),
    # ---- latch ----
    "latch.nut_pivot_B": Cad(["nut_pivot"], _v("nut_pivot")),
    "latch.mu": NotCad("assumed", "latch friction coefficient"),
    "latch.travel_max_mm": NotCad("solver", "simulated travel window"),
    "latch.rear_curve_enabled": NotCad("model", "switch for the old rear-curve closing (STEP 2)"),
    "latch.nut_th_min_deg": NotCad("pending", "nut closing stop; 'assumed in STEP 2' (HANDOFF sec. 2); the CAD stop face is not read by any snapshot yet. CAD-02."),
    "latch.nut_th_max_deg": NotCad("pending", "nut open stop; no snapshot reads the CAD stop yet. CAD-02."),
    "latch.closer_offset_B": NotCad("model", "tolerance-study offset of the closer rod, zero = nominal"),
    "latch.trigger_finger_radius_mm": NotCad("pending", "finger pad radius from the trigger pivot; trigger parts are being redesigned (TRIG lane), not read from the CAD. CAD-02 / CAD-05."),
    "latch.trigger_spring_torque_Nmm": NotCad("assumed", "spring torque"),
    "latch.sear_spring_torque_Nmm": NotCad("assumed", "spring torque"),
    "latch.nut_material_E_MPa": NotCad("material", "7075 modulus"),
    "latch.nut_sear_contact_radius_mm": NotCad("pending", "nut/sear contact edge radius; latch polygons come from the STEP study, not re-read. CAD-02."),
    "latch.nut_thickness_mm": Cad(["nut_thickness"], _v("nut_thickness"), twin=_legacy_nut_thickness,
                                  note="None in a preset means the latch_contact legacy rule 2*(mid_outer - t_mid) - 0.5"),
    "latch.profile_spec_file": NotCad("model", "selects generated trigger profiles instead of the CAD snapshot polygons"),
    "latch.bolt_groove_width_mm": Cad(["bolt_groove_width"], _v("bolt_groove_width")),
    "latch.bolt_nock_tang_width_mm": NotCad("model", "bolt nock: there is no bolt part in the CAD (CAD_CHANGES sec. 10: the 2.5 x 12.0 flat-tang nock is not modelled)"),
    "latch.bolt_groove_floor_z_B": Cad(["groove_floor_z"], _v("groove_floor_z")),
    "latch.nut_yield_MPa": NotCad("material", "7075-T6 yield"),
    "latch.nut_material_name": NotCad("material", "material name; CAD materials not read by any snapshot yet"),
    "latch.sear_material_name": NotCad("material", "material name; CAD materials not read by any snapshot yet"),
}
for _sec in ("limits", "solver"):
    for _k in DesignSpec.model_fields[_sec].annotation.model_fields:
        FIELD_MAP[f"{_sec}.{_k}"] = NotCad("rule" if _sec == "limits" else "solver", f"{_sec} setting, no CAD counterpart")
for _k in ("name", "description"):
    FIELD_MAP[_k] = NotCad("model", "preset metadata")


def design_leaves(model_cls=DesignSpec, prefix: str = "") -> list[str]:
    """All leaf field paths of DesignSpec (sub-models expanded, tuples kept whole)."""
    out = []
    for name, f in model_cls.model_fields.items():
        ann = f.annotation
        path = f"{prefix}{name}"
        if isinstance(ann, type) and hasattr(ann, "model_fields"):
            out.extend(design_leaves(ann, path + "."))
        else:
            out.append(path)
    return out


# --------------------------------------------------------------------------------------
# Explained differences (each pins both values)
# --------------------------------------------------------------------------------------

@dataclass
class Explained:
    field: str
    twin: Any
    cad: Any
    reason: str
    resolves_in: str


EXPLAINED: list[Explained] = [
    Explained("latch.nut_pivot_B", (-185.99, 17.0), (-185.9867, 16.0),
              "Known 1 mm nut pivot discrepancy: the latch simulator pivots the nut at N(0,0) = B z 17.0 (Nut_Slider_study.step), "
              "the CAD NutV2 bore is at z 16.0. Not to be fixed by picking one (CORE lane brief).", "CAD-02"),
    Explained("limbs_strings.limb_width_mm", 20.0, 25.0,
              "Gabriel's decision 2026-11-29 (HANDOFF sec. 3.1): rip the 25 mm strips to 20 mm. The CAD limb parts are still 25 mm.",
              "CAD lane (limb parts not yet updated)"),
    Explained("limbs_strings.E_GPa", 35.0, 40.0,
              "Both assumed. Gabriel's decision (HANDOFF sec. 3.1): assume 35 GPa for the AliExpress pultrusion; the CAD material card says 40. "
              "Fix #33 hang test will measure it.", "CORE-03 (calibration) after fix #33"),
    Explained("limbs_strings.delta_Lp_mm", 20.0, 0.0,
              "Gabriel's decision (HANDOFF sec. 3.1): primary string +20 mm per half. The CAD Load strings are still the 2026-11-29 lengths.",
              "CAD-06"),
]


def _explained(field: str, twin: Any, cad: Any, tol: float) -> Explained | None:
    for e in EXPLAINED:
        if e.field == field and _close(e.twin, twin, LEN_TOL) and _close(e.cad, cad, max(tol, LEN_TOL)):
            return e
    return None


# --------------------------------------------------------------------------------------
# Comparison
# --------------------------------------------------------------------------------------

def _close(a: Any, b: Any, tol: float) -> bool:
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_close(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str):
        return a == b
    if a is None or b is None:
        return a is b
    return abs(float(a) - float(b)) <= tol + 1e-9


def _delta(a: Any, b: Any) -> Any:
    try:
        if isinstance(a, (list, tuple)):
            return tuple(round(float(x) - float(y), 4) for x, y in zip(a, b))
        if isinstance(a, bool):
            return None
        return round(float(a) - float(b), 4)
    except (TypeError, ValueError):
        return None


def _get_path(obj: Any, path: str) -> Any:
    cur = obj
    for p in path.split("."):
        cur = getattr(cur, p)
    if isinstance(cur, list):
        cur = tuple(cur)
    return cur


def _alpha(R_: float, L_: float, P: tuple[float, float], x_s: float, z_s: float = 6.0) -> float:
    d = math.hypot(x_s - P[0], z_s - P[1])
    c = (R_ * R_ + d * d - L_ * L_) / (2 * R_ * d)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def compare(design: DesignSpec, readings: dict[str, CadReading], cad_snapshot: CadSnapshot | None = None) -> list[Row]:
    rows: list[Row] = []
    for path, spec in FIELD_MAP.items():
        twin_raw = _get_path(design, path)
        if isinstance(spec, NotCad):
            if spec.category in ("pending",) or spec.cad_ref:
                ref = readings.get(spec.cad_ref) if spec.cad_ref else None
                rows.append(Row(path, twin_raw, ref.value if ref else None, ref.unit if ref else "",
                                "pending" if spec.category == "pending" else "info",
                                ref.source if ref else "", ref.kind if ref else "", None, spec.reason))
            continue
        missing = [k for k in spec.keys if k not in readings]
        if missing:
            rows.append(Row(path, twin_raw, None, spec.unit, "pending", f"no reading for {missing}", "", None, spec.note))
            continue
        cad_val = spec.get(readings)
        twin_val = spec.twin(twin_raw, design) if spec.twin else twin_raw
        tol = spec.tol
        for k in spec.keys:
            if readings[k].tol is not None:
                tol = max(tol, readings[k].tol)
        src = " + ".join(readings[k].source for k in spec.keys)
        kind = "/".join(sorted({readings[k].kind for k in spec.keys}))
        if _close(twin_val, cad_val, tol):
            status, note = "match", spec.note
        else:
            e = _explained(path, twin_val, cad_val, tol)
            status = "explained" if e else "drift"
            note = (f"{e.reason} Resolves in: {e.resolves_in}." if e else spec.note)
        rows.append(Row(path, twin_val, cad_val, spec.unit, status, src, kind, _delta(twin_val, cad_val), note))

    rows.extend(_derived_rows(design, readings))
    rows.extend(_cross_check_rows(readings))
    if cad_snapshot is not None:
        rows.extend(_snapshot_rows(cad_snapshot, readings))
    return rows


def _row(field, twin, cad, unit, tol, source, kind, note="", explain_field=None):
    if _close(twin, cad, tol):
        return Row(field, twin, cad, unit, "match", source, kind, _delta(twin, cad), note)
    e = _explained(explain_field or field, twin, cad, tol)
    if e:
        return Row(field, twin, cad, unit, "explained", source, kind, _delta(twin, cad), f"{e.reason} Resolves in: {e.resolves_in}.")
    return Row(field, twin, cad, unit, "drift", source, kind, _delta(twin, cad), note)


def _derived_rows(d: DesignSpec, R: dict[str, CadReading]) -> list[Row]:
    """Consequences of the twin parameters compared with CAD-stated results (linkage angles, symmetry)."""
    rows: list[Row] = []
    lv = d.lever
    P = tuple(lv.pivot_B)
    kin = "alpha = acos((R^2 + d^2 - L^2) / (2 R d)), d = |S - P|, with the twin's R, L and pivot"
    for key, x_key, x_fixed in (("alpha_stow", "stow_x_saved", None), ("alpha_catch", None, -35.21),
                                ("alpha_full_draw", None, -180.8), ("alpha_rear_stop", "rear_stop_x", None)):
        if key not in R:
            continue
        x_s = R[x_key].value if x_key else x_fixed
        a = round(_alpha(lv.crank_radius_mm, lv.midarm_length_mm, P, x_s), 3)
        rd = R[key]
        tol = max(ANG_TOL, rd.tol or 0.0)
        rows.append(_row(f"derived:{key}", a, rd.value, "deg", tol, rd.source, rd.kind,
                         f"rear pin at x {x_s}; {kin}"))
    if "crank_margin_stow" in R and "stow_x" in R:
        m = round(lv.crank_radius_mm + lv.midarm_length_mm - abs(R["stow_x"].value - P[0]), 3)
        rd = R["crank_margin_stow"]
        rows.append(_row("derived:crank_margin_stow", m, rd.value, "mm", max(LEN_TOL, rd.tol or 0), rd.source, rd.kind,
                         "R + L - |S_stow - P|"))
    # Crank pin at stow: the twin's R, L and pivot with the CAD rear pin, against the CAD-00 crank pin position.
    if "cad00_crank_pin_stow" in R and "cad00_rear_pin_stow" in R:
        S = R["cad00_rear_pin_stow"].value

        def crank_pin(Pv):
            a = math.radians(_alpha(lv.crank_radius_mm, lv.midarm_length_mm, Pv, S[0], S[1]))
            ux, uz = S[0] - Pv[0], S[1] - Pv[1]
            n = math.hypot(ux, uz)
            ux, uz = ux / n, uz / n
            # crank below the pivot-to-slider line (CAD stow pose: crank pin z -4.55 < pivot z 6.0)
            return (Pv[0] + lv.crank_radius_mm * (ux * math.cos(a) + uz * math.sin(a)),
                    Pv[1] + lv.crank_radius_mm * (uz * math.cos(a) - ux * math.sin(a)))

        cp = crank_pin(P)
        # Near stow the linkage magnifies a pivot error (alpha 7 deg, close to the dead point). The twin's pivot
        # is the 2-decimal B value; the CAD bore is FRAME_RESIDUAL away. Propagate that residual into the tolerance.
        spread = max(math.dist(cp, crank_pin((P[0] + dx, P[1] + dz)))
                     for dx, dz in ((FRAME_RESIDUAL, 0), (-FRAME_RESIDUAL, 0), (0, FRAME_RESIDUAL), (0, -FRAME_RESIDUAL)))
        tol = round(LEN_TOL + spread, 4)
        cp = (round(cp[0], 4), round(cp[1], 4))
        rd = R["cad00_crank_pin_stow"]
        rows.append(_row("derived:crank_pin_stow_B", cp, rd.value, "mm", tol, rd.source, rd.kind,
                         f"P + R(cos, -sin) of alpha from the twin's R, L, pivot and the CAD rear pin {S}; "
                         f"tol {tol} = {LEN_TOL} + pivot residual {FRAME_RESIDUAL} propagated"))
    # -y midarm plate: the twin mirrors the +y plate about y = 0.
    if "midarm_neg_band" in R:
        ps = d.plates_sliders
        twin_band = (round(-(ps.midarm_gap_half_mm + ps.t_midarm_mm), 6), round(-ps.midarm_gap_half_mm, 6))
        rd = R["midarm_neg_band"]
        rows.append(_row("derived:midarm_neg_band_y", twin_band, rd.value, "mm", LEN_TOL, rd.source, rd.kind,
                         "slider_beam loads the rear pin over the mirror of the +y midarm band; the CAD -y plate band differs"))
    if "post_neg" in R:
        sp = d.limbs_strings.secondary_post_B
        rd = R["post_neg"]
        rows.append(_row("derived:secondary_post_neg_B", (sp[0], -sp[1]), rd.value, "mm", LEN_TOL, rd.source, rd.kind,
                         "draw_force models one side and assumes the -y post is the mirror of the +y post"))
    if "carriage_gap" in R:
        b = d.plates_sliders.plate_y_band
        g = R["carriage_gap"].value
        inside = b[0] >= g[0] - LEN_TOL and b[1] <= g[1] + LEN_TOL
        rows.append(Row("derived:plate_y_band_in_liner_gap", tuple(b), g, "mm", "match" if inside else "drift",
                        R["carriage_gap"].source, R["carriage_gap"].kind, None,
                        "carriage plate band must lie between the liner faces; its exact y position is not in any snapshot"))
    return rows


CROSS_CHECKS = (  # (name, envelope reading, CAD-00 reading): two independent reads of the same CAD value
    ("crank_R", "crank_R", "cad00_crank_R"),
    ("midarm_L", "midarm_L", "cad00_midarm_L"),
    ("alpha_stow", "alpha_stow", "cad00_alpha_stow"),
    ("rear_pin_stow_x", "stow_x_saved", "cad00_rear_pin_stow"),
    ("lever_pivot", "lever_pivot", "cad00_lever_pivot"),
)


def _cross_check_rows(R: dict[str, CadReading]) -> list[Row]:
    """CAD against CAD: the envelope snapshot and the CAD-00 position record must agree.

    Here ``twin`` holds the envelope value and ``cad`` the CAD-00 value. A disagreement is a drift:
    one of the two CAD reads is wrong, or the CAD changed between them.
    """
    rows = []
    for name, a_key, b_key in CROSS_CHECKS:
        if a_key not in R or b_key not in R:
            continue
        a, b = R[a_key], R[b_key]
        bv = b.value[0] if name == "rear_pin_stow_x" else b.value
        tol = max(ANG_TOL if a.unit == "deg" else LEN_TOL, a.tol or 0.0, b.tol or 0.0)
        status = "match" if _close(a.value, bv, tol) else "drift"
        rows.append(Row(f"cad_crosscheck:{name}", a.value, bv, a.unit, status, f"{a.source} vs {b.source}", "snapshot",
                        _delta(a.value, bv), "envelope snapshot (left) vs CAD-00 position record (right); not a twin value"))
    return rows


def _snapshot_rows(cad: CadSnapshot, R: dict[str, CadReading]) -> list[Row]:
    """The twin's CAD snapshot layer (default 2026-11-29_baseline) against the newer readings."""
    rows = []
    pairs = [
        ("latch.nut_pivot_cad_B", cad.latch.nut_pivot_cad_B, "nut_pivot"),
        ("latch.sear_pivot_B", cad.latch.sear_pivot_B, "sear_pivot"),
        ("latch.trigger_pivot_B", cad.latch.trigger_pivot_B, "trigger_pivot"),
        ("secondary_post_B", cad.secondary_post_B, "post_pos"),
    ]
    for name, twin, key in pairs:
        if key in R:
            rd = R[key]
            rows.append(_row(f"cad_snapshot:{name}", tuple(round(float(v), 4) for v in twin), rd.value, "mm", LEN_TOL,
                             rd.source, rd.kind, f"CadSnapshot {cad.version}"))
    return rows


# --------------------------------------------------------------------------------------
# Snapshot freshness
# --------------------------------------------------------------------------------------

def newer_unread_snapshots(snapshot_dir: Path | None = None) -> list[str]:
    """Snapshot files this version has not classified in KNOWN_SNAPSHOTS (CAD-02 and later passes)."""
    sdir = Path(snapshot_dir) if snapshot_dir else SNAPSHOTS_DIR
    return sorted(p.name for p in sdir.glob("*.json") if p.name not in KNOWN_SNAPSHOTS)


def summarize(rows: list[Row]) -> dict[str, int]:
    out: dict[str, int] = {}
    for r in rows:
        out[r.status] = out.get(r.status, 0) + 1
    return out
