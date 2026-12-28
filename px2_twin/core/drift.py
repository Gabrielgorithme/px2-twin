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
``pending`` (a CAD counterpart is meant but the CAD has no feature for it or no read gives it; the reason says which; listed, not compared),
``unread`` (a value this tool is built to read from the snapshots could not be read: the snapshot
changed shape or a file is missing; counted like a drift, the exit code is 1),
``info`` (rules and limits shown beside the CAD value they refer to; never a drift).

Tolerances: positions 0.01 mm (LEN_TOL), sizes 0.001 mm (SIZE_TOL), angles 0.01 deg; a quoted value carries its rounding.

Frame B, mm, deg throughout: every snapshot reading is already in B (the envelope states x_B = x_world in Load,
residual 0.0033 mm). The one conversion, the closer rod into the carriage frame C, goes through core/frames.py.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from px2_twin.core.frames import b_to_c
from px2_twin.core.paths import EXPORTS_DIR, SNAPSHOTS_DIR
from px2_twin.core.schema import CadSnapshot, DesignSpec

ENVELOPE_FILE = "2026-11-30_trigger_zone_envelope.json"
LATCH_FACES_FILE = "2026-11-30_latch_parts_side_faces_B.json"
POSITIONS_FILE = "2026-11-30_CAD-00_positions.json"  # CAD-00 component transforms (saved Load pose); without it its rows are `unread`
ASBUILT_FILE = "2026-12-01_asbuilt.json"  # CAD-02 as-built snapshot; without it its rows are `unread`
PACK_DIR = "2026-11-30_v1"  # CAD-01 export pack in data/cad_exports/; without it its rows are `unread`

# Classification of the CAD lane's folders (CORE-28). Every *.json in data/cad_snapshots/ and every entry of
# data/cad_exports/ must have an entry in data/cad_snapshots/classification.json saying what drift does with it
# ("read: ...", "not read yet: ...", "not a CAD reading: ..."). A file or entry with no classification makes the CLI
# stop with exit 3 (a CAD pass drift has not seen). A missing or malformed classification file is an error
# (ClassificationError, CLI exit 2), never an empty classification.
#
# Ownership: data/cad_snapshots/ is the CAD lane's path, so a CAD task that adds a snapshot or an export adds its own
# entry to classification.json on its own branch; it does not need a CORE task. Reading a value from the new file
# (a reader in read_cad and a FIELD_MAP / EXPLAINED change) is still a CORE task; until then the entry says
# "not read yet". The files read by code below (READ_BY_CODE) must stay classified with an entry starting "read".
CLASSIFICATION_FILE = SNAPSHOTS_DIR / "classification.json"
CLASSIFICATION_KEYS = {"about", "version", "snapshots", "exports"}
READ_BY_CODE = {"snapshots": (ENVELOPE_FILE, LATCH_FACES_FILE, POSITIONS_FILE, ASBUILT_FILE), "exports": (PACK_DIR,)}


class ClassificationError(ValueError):
    """data/cad_snapshots/classification.json is missing, not JSON, or not of the required shape."""


def _no_duplicates(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ClassificationError(f"duplicate key {k!r}")
        out[k] = v
    return out


def load_classification(path: Path | None = None) -> tuple[dict[str, str], dict[str, str]]:
    """(KNOWN_SNAPSHOTS, KNOWN_EXPORTS) from the classification file; raises ClassificationError on any defect.

    Required shape: {"about": str, "version": 1, "snapshots": {name: description}, "exports": {name: description}},
    names and descriptions non-empty strings, no duplicate keys, no other top-level key, and every file read by code
    (READ_BY_CODE) classified with a description starting "read".
    """
    f = Path(path) if path is not None else CLASSIFICATION_FILE
    try:
        text = f.read_text(encoding="utf-8")
    except OSError as exc:
        raise ClassificationError(f"{f}: cannot read the drift classification file ({type(exc).__name__}: {exc})") from exc
    try:
        raw = json.loads(text, object_pairs_hook=_no_duplicates)
    except ClassificationError as exc:
        raise ClassificationError(f"{f}: {exc}") from exc
    except ValueError as exc:
        raise ClassificationError(f"{f}: not valid JSON ({exc})") from exc
    if not isinstance(raw, dict):
        raise ClassificationError(f"{f}: top level must be an object")
    if set(raw) != CLASSIFICATION_KEYS:
        raise ClassificationError(f"{f}: top-level keys must be exactly {sorted(CLASSIFICATION_KEYS)}, got {sorted(raw)}")
    if raw["version"] != 1:
        raise ClassificationError(f"{f}: version {raw['version']!r} is not 1")
    out = []
    for key in ("snapshots", "exports"):
        table = raw[key]
        if not isinstance(table, dict) or not table:
            raise ClassificationError(f"{f}: {key!r} must be a non-empty object of name: description")
        for name, what in table.items():
            if not name.strip() or not isinstance(what, str) or not what.strip():
                raise ClassificationError(f"{f}: {key}[{name!r}] must be a non-empty description string")
        for name in READ_BY_CODE[key]:
            if not table.get(name, "").startswith("read"):
                raise ClassificationError(f"{f}: {key}[{name!r}] is read by px2_twin/core/drift.py; its entry must exist and "
                                          f"start with 'read', got {table.get(name)!r}")
        out.append(dict(table))
    return out[0], out[1]


def __getattr__(name: str):
    """KNOWN_SNAPSHOTS / KNOWN_EXPORTS: read from the classification file on every access (never cached, never empty)."""
    if name == "KNOWN_SNAPSHOTS":
        return load_classification()[0]
    if name == "KNOWN_EXPORTS":
        return load_classification()[1]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


# Documents quoted for values no snapshot carries yet (OneDrive PX2 folder, read-only).
DOC_CHANGES = "OneDrive PX2/Handoff_2026-11-29/CAD_CHANGES_2026-11-29.md (2026-11-30 06:44 copy, sections 1-10)"
DOC_HANDOFF = "OneDrive PX2/Handoff_2026-11-29/HANDOFF.md"
DOC_TRANSLATION = "OneDrive PX2/Handoff_2026-11-29/TRANSLATION_SHEET.md"

DOC_TOOLING = "TOOLING_AGENT_PROMPT.md step 3 (inputs given to the envelope export)"

LEN_TOL = 0.01   # mm, positions: the twin holds B positions to 2 decimals and the world-to-B residual is 0.0033 mm
SIZE_TOL = 0.001  # mm, sizes (radii, widths, thicknesses, diameters): frame-independent, the snapshots give them to 1e-6.
#                   The stow-curve wall clearance is 0.05 mm in total, so a size row must see a few micrometres.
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


class Readings(dict):
    """key -> CadReading, plus `failed`: key -> why the reader could not produce it.

    A key in `failed` is a CAD value this version is supposed to read and could not (the snapshot
    changed shape, a part or a feature is gone). `compare` turns it into an `unread` row, which fails.
    """

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.failed: dict[str, str] = {}


def _sample_segment(seg: dict, n: int = 400, check_mid: bool = False) -> list[tuple[float, float]]:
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
    if check_mid and pm is not None and min(math.dist(p, pm) for p in pts) > 0.05:
        raise ValueError(f"arc direction inconsistent with its midpoint: {seg}")
    return pts


def _outer_points(part: dict) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for f in part.get("side_faces_B", []):
        for loop in f["loops"]:
            if loop["outer"]:
                for s in loop["segments"]:
                    pts.extend(_sample_segment(s, check_mid=True))  # extremes are taken from these points
    return pts


def _loop_points(loop: dict) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for s in loop["segments"]:
        pts.extend(_sample_segment(s))
    return pts


def _inside(pt, poly: list[tuple[float, float]]) -> bool:
    """Even-odd test of a point against a closed polygon (the sampled loop)."""
    x, z = pt
    hit = False
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0):
            hit = not hit
    return hit


def _holes(part: dict) -> list[dict]:
    """Every circular hole of the part's side faces: {c, r, level_mm}."""
    out = []
    for f in part.get("side_faces_B", []):
        for loop in f["loops"]:
            if not loop["outer"] and len(loop["segments"]) == 1 and loop["segments"][0]["type"] == "circle":
                s = loop["segments"][0]
                out.append({"c": (float(s["c"][0]), float(s["c"][1])), "r": float(s["r"]), "level_mm": float(f["level_mm"])})
    return out


def _hole_nearest(part: dict, where, what: str) -> dict:
    """The hole of `part` closest to `where`: found by position; its size and exact centre are then reported as they are."""
    holes = _holes(part)
    if not holes:
        raise ValueError(f"{part['name']} has no circular hole ({what})")
    return min(holes, key=lambda h: math.dist(h["c"], where))


def _slot_loops(part: dict, pin, what: str) -> list[tuple[float, dict]]:
    """Non-circular openings of the part's side faces that contain the point `pin`: (face level, loop)."""
    out = []
    for f in part.get("side_faces_B", []):
        for loop in f["loops"]:
            if loop["outer"] or (len(loop["segments"]) == 1 and loop["segments"][0]["type"] == "circle"):
                continue
            if _inside(pin, _loop_points(loop)):
                out.append((float(f["level_mm"]), loop))
    if not out:
        raise ValueError(f"no opening of {part['name']} contains the {what} at {tuple(pin)}")
    return out


def _straight_slot(loop: dict, what: str) -> tuple[float, float]:
    """(centre z, width) of a slot's straight run: its two longest edges, which must be parallel to x."""
    lines = sorted((s for s in loop["segments"] if s["type"] == "line"),
                   key=lambda s: -math.dist(s["p0"], s["p1"]))[:2]
    if len(lines) < 2:
        raise ValueError(f"{what}: fewer than two straight edges")
    for s in lines:
        if abs(s["p0"][1] - s["p1"][1]) > SIZE_TOL:
            raise ValueError(f"{what}: long edge {s['p0']} -> {s['p1']} is not parallel to x")
    z0, z1 = (0.5 * (s["p0"][1] + s["p1"][1]) for s in lines)
    if abs(z0 - z1) < LEN_TOL:
        raise ValueError(f"{what}: the two longest edges are on the same wall (z {z0})")
    mid, width = 0.5 * (z0 + z1), abs(z0 - z1)
    # The round end(s) joining the two walls must agree with them, or the snapshot is not one consistent slot.
    ends = [s for s in loop["segments"] if s["type"] == "arc"
            and min(abs(s["p0"][1] - z0) + abs(s["p1"][1] - z1), abs(s["p0"][1] - z1) + abs(s["p1"][1] - z0)) < LEN_TOL]
    if not ends:
        raise ValueError(f"{what}: no round end joins the two walls z {z0} / {z1}")
    for s in ends:
        if abs(2 * s["r"] - width) > SIZE_TOL or abs(s["c"][1] - mid) > SIZE_TOL:
            raise ValueError(f"{what}: end arc R {s['r']} centre z {s['c'][1]} disagrees with the walls z {z0} / {z1} "
                             f"(width {round(width, 4)}, centre line {round(mid, 4)})")
    return round(mid, 4) + 0.0, round(width, 4)


def _same_on_all_faces(values: list, what: str):
    for v in values[1:]:
        if not _close(v, values[0], SIZE_TOL):
            raise ValueError(f"{what} differs between the faces of the plate: {values}")
    return values[0]


def _part(env: dict, name: str) -> dict:
    for group in (env["midarm_plates"], env["lever_plates_bonus"]["parts"], env["neighbours"]):
        for p in group:
            if p["name"] == name:
                return p
    raise KeyError(f"part {name} not in {ENVELOPE_FILE}")


E_SRC = f"data/cad_snapshots/{ENVELOPE_FILE}"
L_SRC = f"data/cad_snapshots/{LATCH_FACES_FILE}"
Q_SRC = f"data/cad_snapshots/{POSITIONS_FILE} load_saved_pose"
MID_PLATE, OUT_PLATE = "SliderBody_MidPlateV2-1", "SliderBody_OutPlateV2-1"
# The four body plates that carry the rear and the front slot. The first is the one the twin's field rows use.
SLOT_PLATES = (MID_PLATE, OUT_PLATE, "MirrorSliderBody_MidPlateV2-2", "MirrorSliderBody_OutPlateV2-2")

# Readers. Each one declares the keys it must produce. A feature is located by WHERE it is (which part,
# which opening holds which pin, which hole is nearest a pin); its size and position are then reported
# whatever they are. A reader that raises, or does not produce a declared key, puts the key in
# Readings.failed. Nothing here selects a feature by the value the twin expects.
_READERS: list[tuple[tuple[str, ...], Callable]] = []


def _reader(*keys):
    def deco(fn):
        _READERS.append((keys, fn))
        return fn
    return deco


@_reader("crank_R", "midarm_L")
def _read_dims(c, put, R):
    sd = c["env"]["source_dims"]
    put("crank_R", float(sd["crank_R"]["value_mm"]), "mm", f"{E_SRC} source_dims.crank_R = {sd['crank_R']['name']}")
    put("midarm_L", float(sd["midarm_L"]["value_mm"]), "mm", f"{E_SRC} source_dims.midarm_L = {sd['midarm_L']['name']}")


@_reader("lever_pivot", "nut_pivot", "sear_pivot", "trigger_pivot")
def _read_pivots(c, put, R):
    lm = c["env"]["frame"]["landmarks"]
    for key, what in (("lever_pivot", "PlateArm R1.525 bore centre"), ("nut_pivot", "NutV2 R1.5 bore centre"),
                      ("sear_pivot", "Sear R1.5 bore centre"), ("trigger_pivot", "TriggerLeft R1.5 bore centre")):
        put(key, tuple(float(v) for v in lm[key]["cad_world_xz"]), "mm", f"{E_SRC} frame.landmarks.{key} ({what})")


@_reader("rear_stop_x_doc", "stow_x_saved", "alpha_rear_stop", "alpha_stow")
def _read_linkage(c, put, R):
    lk = c["env"]["linkage"]
    # Not a CAD read: the export tool was given this number as an input and wrote it back (kind=document).
    # The CAD read of the rear stop is `rear_stop_x` (_read_asb_pin_paths); this quoted value is its cross-check.
    put("rear_stop_x_doc", float(lk["rear_pin_x_rear_stop_B"]), "mm",
        f"an input of the export, echoed in {E_SRC} linkage.rear_pin_x_rear_stop_B ({DOC_TOOLING}); same number as {DOC_CHANGES} sec. 2 "
        "(PinPaths rear line z 6, x -183.52 -> -19.18). A quoted value: the sketch itself is read from the CAD-02 snapshot "
        "(reading rear_stop_x)", kind="document")
    put("stow_x_saved", float(lk["validation_vs_saved_assembly"]["cad_slider_pin_B"][0]), "mm",
        f"{E_SRC} linkage.validation_vs_saved_assembly.cad_slider_pin_B (saved Load pose)")
    put("alpha_rear_stop", float(lk["alpha_deg_rear_stop"]), "deg",
        f"{E_SRC} linkage.alpha_deg_rear_stop (the export's kinematics with the CAD R, L and pivot at the quoted rear-stop x)")
    put("alpha_stow", float(lk["alpha_deg_stow"]), "deg", f"{E_SRC} linkage.alpha_deg_stow", tol=0.005)


@_reader("cad00_crank_R", "cad00_midarm_L", "cad00_alpha_stow", "cad00_rear_pin_stow", "cad00_front_pin_stow",
         "cad00_crank_pin_stow", "cad00_lever_pivot", "pin_spacing")
def _read_positions(c, put, R):
    """CAD-00 position record: an independent read of the saved Load pose (mechanism stowed)."""
    if c["pos"] is None:
        raise FileNotFoundError(f"{POSITIONS_FILE} is not in the snapshot folder")
    lp = c["pos"]["load_saved_pose"]
    put("cad00_crank_R", float(lp["crank_R_mm"]), "mm", f"{Q_SRC}.crank_R_mm")
    put("cad00_midarm_L", float(lp["midarm_L_mm"]), "mm", f"{Q_SRC}.midarm_L_mm")
    put("cad00_alpha_stow", float(lp["crank_alpha_deg"]), "deg", f"{Q_SRC}.crank_alpha_deg", tol=0.005)
    for key, name in (("cad00_rear_pin_stow", "rear_pin_B_xz"), ("cad00_front_pin_stow", "front_pin_B_xz"),
                      ("cad00_crank_pin_stow", "crank_pin_B_xz"), ("cad00_lever_pivot", "lever_pivot_B_xz")):
        put(key, tuple(float(v) for v in lp[name]), "mm", f"{Q_SRC}.{name}")
    put("pin_spacing", round(math.dist(lp["front_pin_B_xz"], lp["rear_pin_B_xz"]), 4), "mm",
        f"{Q_SRC}: |front_pin_B_xz - rear_pin_B_xz| (rigid carriage, any pose)")


@_reader("crank_margin_cad")
def _read_crank_margin(c, put, R):
    """Crank margin at stow from the CAD itself: R + L - |rear pin (saved pose) - lever pivot|."""
    need = ("crank_R", "midarm_L", "lever_pivot")
    miss = [k for k in need if k not in R]
    if miss:
        raise ValueError(f"needs the readings {miss}")
    S, P = _rear_pin_saved(c), R["lever_pivot"].value
    put("crank_margin_cad", round(R["crank_R"].value + R["midarm_L"].value - math.dist(S, P), 4), "mm",
        f"{E_SRC}: source_dims crank_R + midarm_L - |cad_slider_pin_B {tuple(S)} - lever pivot bore {P}| (saved Load pose = stow)")


@_reader("mid_inner_y", "mid_outer_y", "out_inner_y", "out_outer_y", "plates_top_z", "body_plates_y", "body_plates_y_mirror")
def _read_plate_levels(c, put, R):
    mid, out = _part(c["env"], MID_PLATE), _part(c["env"], OUT_PLATE)
    put("mid_inner_y", float(mid["y_range_B"][0]), "mm", f"{E_SRC} {MID_PLATE} y_range_B[0] (inner side face)")
    put("mid_outer_y", float(mid["y_range_B"][1]), "mm", f"{E_SRC} {MID_PLATE} y_range_B[1] (outer side face)")
    put("out_inner_y", float(out["y_range_B"][0]), "mm", f"{E_SRC} {OUT_PLATE} y_range_B[0]")
    put("out_outer_y", float(out["y_range_B"][1]), "mm", f"{E_SRC} {OUT_PLATE} y_range_B[1]")
    put("plates_top_z", float(mid["bbox_B"]["z"][1]), "mm", f"{E_SRC} {MID_PLATE} bbox_B.z max")
    put("body_plates_y", tuple(float(v) for v in (*mid["y_range_B"], *out["y_range_B"])), "mm",
        f"{E_SRC} {MID_PLATE} and {OUT_PLATE} y_range_B (mid inner, mid outer, out inner, out outer)")
    mm, mo = _part(c["env"], SLOT_PLATES[2]), _part(c["env"], SLOT_PLATES[3])
    put("body_plates_y_mirror", tuple(-float(v) for v in (mm["y_range_B"][1], mm["y_range_B"][0], mo["y_range_B"][1], mo["y_range_B"][0])), "mm",
        f"{E_SRC} {SLOT_PLATES[2]} and {SLOT_PLATES[3]} y_range_B, mirrored about y = 0 (mid inner, mid outer, out inner, out outer)")


def _rear_pin_saved(c) -> list[float]:
    return c["env"]["linkage"]["validation_vs_saved_assembly"]["cad_slider_pin_B"]


def _front_pin_saved(c) -> list[float]:
    if c["pos"] is None:
        raise FileNotFoundError(f"{POSITIONS_FILE} (front pin position) is not in the snapshot folder")
    return c["pos"]["load_saved_pose"]["front_pin_B_xz"]


def _rear_slot_of(c, plate: str) -> dict:
    """Rear slot of `plate` = its opening that holds the rear pin in the saved pose."""
    pin = _rear_pin_saved(c)
    loops = _slot_loops(_part(c["env"], plate), pin, "rear pin (saved pose)")
    z, w = _same_on_all_faces([_straight_slot(lp, f"{plate} rear slot") for _, lp in loops], f"{plate} rear slot z / width")
    x_min = _same_on_all_faces([round(min(q[0] for q in _loop_points(lp)), 4) for _, lp in loops], f"{plate} rear slot rear end")
    x_max = _same_on_all_faces([round(max(q[0] for q in _loop_points(lp)), 4) for _, lp in loops], f"{plate} rear slot front end")
    return {"z": z, "w": w, "rear_end_x": round(x_min + w / 2, 4), "front_end_x": round(x_max - w / 2, 4),
            "where": f"{E_SRC} {plate}: opening holding the rear pin {tuple(pin)} (faces y {[lv for lv, _ in loops]})"}


def _stow_curve(loop: dict, what: str):
    """The stow curve of a front slot: the one centre that carries two arcs of different radius (inner and outer wall)."""
    groups: list[tuple[tuple[float, float], list[float]]] = []
    for s in loop["segments"]:
        if s["type"] != "arc":
            continue
        for cen, radii in groups:
            if math.dist(cen, s["c"]) < LEN_TOL:
                radii.append(float(s["r"]))
                break
        else:
            groups.append(((float(s["c"][0]), float(s["c"][1])), [float(s["r"])]))
    pairs = [(cen, sorted(r)) for cen, r in groups if max(r) - min(r) > LEN_TOL]
    if len(pairs) != 1:
        raise ValueError(f"{what}: expected one pair of concentric walls, found {len(pairs)}")
    cen, radii = pairs[0]
    return (round(cen[0], 4) + 0.0, round(cen[1], 4) + 0.0), round(radii[0], 6), round(radii[-1], 6)


def _front_slot_of(c, plate: str) -> dict:
    """Front slot of `plate` = its opening that holds the front pin in the saved pose (CAD-00)."""
    pin = _front_pin_saved(c)
    loops = _slot_loops(_part(c["env"], plate), pin, "front pin (saved pose)")
    z, w = _same_on_all_faces([_straight_slot(lp, f"{plate} front slot") for _, lp in loops], f"{plate} front slot z / width")
    cen, r_in, r_out = _same_on_all_faces([_stow_curve(lp, f"{plate} front slot") for _, lp in loops], f"{plate} front curve walls")
    return {"z": z, "w": w, "centre": cen, "r_in": r_in, "r_out": r_out,
            "where": f"{E_SRC} {plate}: opening holding the front pin {tuple(pin)} (faces y {[lv for lv, _ in loops]})"}


@_reader("rear_slot_z", "slot_width", "rear_slot_rear_end_x")
def _read_rear_slot(c, put, R):
    """Rear slot of the +y mid plate (the twin's field rows); the other three plates are cross-checked against it."""
    v = _rear_slot_of(c, MID_PLATE)
    put("rear_slot_z", v["z"], "mm", f"{v['where']}, its two long straight edges: centre line z")
    put("slot_width", v["w"], "mm", f"{v['where']}, its two long straight edges: distance between them")
    put("rear_slot_rear_end_x", v["rear_end_x"], "mm",
        f"{v['where']}: rearmost point + half the width = centre of the rear round end (the rear pin axis cannot go further back)")


@_reader("front_slot_z", "front_slot_width", "front_curve_centre", "front_curve_R_in", "front_curve_R_out", "front_curve_R")
def _read_front_slot(c, put, R):
    """Front slot of the +y mid plate (the twin's field rows); the other three plates are cross-checked against it."""
    v = _front_slot_of(c, MID_PLATE)
    where = v["where"]
    put("front_slot_z", v["z"], "mm", f"{where}, its two long straight edges: centre line z")
    put("front_slot_width", v["w"], "mm", f"{where}, its two long straight edges: distance between them")
    put("front_curve_centre", v["centre"], "mm", f"{where}: common centre of its two concentric walls")
    put("front_curve_R_in", v["r_in"], "mm", f"{where}: inner concentric wall radius")
    put("front_curve_R_out", v["r_out"], "mm", f"{where}: outer concentric wall radius")
    put("front_curve_R", round(v["r_in"] + v["w"] / 2, 6), "mm",
        f"{where}: inner concentric wall radius {v['r_in']} + half the slot width {v['w']} "
        "(pin path = inner wall offset by half a slot, CAD_CHANGES sec. 2)")


SLOT_ORDER = "(rear slot z, rear slot width, rear end x, front end x | front slot z, front slot width, curve centre x, curve centre z, inner wall R, outer wall R)"


@_reader(*(f"slots:{pl}" for pl in SLOT_PLATES))
def _read_slot_plates(c, put, R):
    """Both slots of each of the four body plates that carry them, as one tuple per plate (order: SLOT_ORDER).

    The twin has one zR, zF, slot width and Rc for every plate, so the plates must agree with each other.
    A plate whose slots cannot be read fails alone (its key goes to Readings.failed with the reason).
    """
    for plate in SLOT_PLATES:
        try:
            r, f = _rear_slot_of(c, plate), _front_slot_of(c, plate)
        except Exception as exc:  # noqa: BLE001 - one unreadable plate must not hide the others
            R.failed[f"slots:{plate}"] = f"reader _read_slot_plates: {type(exc).__name__}: {exc}"
            continue
        put(f"slots:{plate}", (r["z"], r["w"], r["rear_end_x"], r["front_end_x"], f["z"], f["w"],
                               f["centre"][0], f["centre"][1], f["r_in"], f["r_out"]), "mm",
            f"{E_SRC} {plate}: the openings holding the rear and the front pin of the saved pose {SLOT_ORDER}")


@_reader("carriage_dx", "front_curve_arc", "front_curve_R_pin")
def _read_front_pin_path(c, put, R):
    """What the CAD-00 front pin gives: carriage pin offset, stow radius and stow arc angle."""
    need = ("pin_spacing", "front_slot_z", "rear_slot_z", "front_curve_centre", "cad00_front_pin_stow")
    miss = [k for k in need if k not in R]
    if miss:
        raise ValueError(f"needs the readings {miss}")
    dz = R["front_slot_z"].value - R["rear_slot_z"].value
    sp = R["pin_spacing"].value
    if sp <= abs(dz):
        raise ValueError(f"pin spacing {sp} is not larger than the slot z offset {dz}")
    put("carriage_dx", round(math.sqrt(sp * sp - dz * dz), 4), "mm",
        f"{Q_SRC}: sqrt(|front pin - rear pin|^2 - (front slot z - rear slot z)^2) = sqrt({sp}^2 - {round(dz, 4)}^2); "
        f"slot z from {E_SRC} {MID_PLATE}")
    F, c0 = R["cad00_front_pin_stow"].value, R["front_curve_centre"].value
    put("front_curve_R_pin", round(math.dist(F, c0), 4), "mm", f"{Q_SRC}.front_pin_B_xz: distance to the front-curve centre {c0}")
    put("front_curve_arc", round(90.0 - math.degrees(math.atan2(F[1] - c0[1], F[0] - c0[0])), 3), "deg",
        f"{Q_SRC}.front_pin_B_xz {F}: angle from +z, clockwise, about the front-curve centre {c0} ({E_SRC}); "
        "the saved pose is the stow end")


@_reader("carriage_gap", "carriage_gap_mirror")
def _read_liners(c, put, R):
    lin = sorted(tuple(n["y_range_B"]) for n in c["env"]["neighbours"]
                 if n["name"].startswith("IgliCoating") and n["y_range_B"][0] > 0)
    if len(lin) != 2:
        raise ValueError(f"expected 2 slot liners at y > 0, found {len(lin)}")
    put("carriage_gap", (float(lin[0][1]), float(lin[1][0])), "mm",
        f"{E_SRC} IgliCoating y_range_B at y > 0 (liner faces either side of the carriage plate)")
    neg = sorted(tuple(n["y_range_B"]) for n in c["env"]["neighbours"]
                 if n["name"].startswith("IgliCoating") and n["y_range_B"][1] < 0)
    if len(neg) != 2:
        raise ValueError(f"expected 2 slot liners at y < 0, found {len(neg)}")
    put("carriage_gap_mirror", (-float(neg[1][0]), -float(neg[0][1])), "mm",
        f"{E_SRC} IgliCoating y_range_B at y < 0, mirrored about y = 0 (liner faces either side of the -y carriage plate)")


@_reader("midarm_attach_offset", "midarm_rear_bore_d", "midarm_pos_band", "midarm_neg_band", "midarm_attach_offset_neg")
def _read_midarm(c, put, R):
    """Midarm rear bore = the hole of each midarm plate nearest the rear pin; then the faces that carry it."""
    pin = tuple(c["env"]["linkage"]["validation_vs_saved_assembly"]["cad_slider_pin_B"])

    def band(name):
        part = _part(c["env"], name)
        bore = _hole_nearest(part, pin, "rear bore")
        levels = sorted({h["level_mm"] for h in _holes(part) if math.dist(h["c"], bore["c"]) < LEN_TOL})
        return bore, (levels[0], levels[-1])

    bore, pos = band("PlateMidarmV2-2")
    put("midarm_attach_offset", (round(bore["c"][0] - pin[0], 4), round(bore["c"][1] - pin[1], 4)), "mm",
        f"{E_SRC} PlateMidarmV2-2: centre of the hole nearest the rear pin (R {bore['r']}) minus cad_slider_pin_B {pin}; "
        "B components in the saved pose")
    put("midarm_rear_bore_d", round(2 * bore["r"], 4), "mm",
        f"{E_SRC} PlateMidarmV2-2: diameter of the hole nearest the rear pin {pin} (the bore the rear pin passes through)")
    put("midarm_pos_band", pos, "mm", f"{E_SRC} PlateMidarmV2-2 side faces carrying its rear bore")
    nbore, neg = band("PlateMidarmV2_M-1")
    put("midarm_neg_band", neg, "mm", f"{E_SRC} PlateMidarmV2_M-1 side faces carrying its rear bore")
    put("midarm_attach_offset_neg", (round(nbore["c"][0] - pin[0], 4), round(nbore["c"][1] - pin[1], 4)), "mm",
        f"{E_SRC} PlateMidarmV2_M-1: centre of the hole nearest the rear pin (R {nbore['r']}) minus cad_slider_pin_B {pin}")


def _shank_d(part: dict) -> float:
    """Shank diameter of a dowel part: its smallest circular end face (the other end carries the R 2.0 head)."""
    ends = [lp["segments"][0] for f in part["side_faces_B"] for lp in f["loops"]
            if lp["outer"] and len(lp["segments"]) == 1 and lp["segments"][0]["type"] == "circle"]
    if not ends:
        raise ValueError(f"{part['name']} has no circular end face")
    return round(2 * min(float(s["r"]) for s in ends), 4)


@_reader("crank_pin_d", "crank_bore_d")
def _read_crank_pin(c, put, R):
    put("crank_pin_d", _shank_d(_part(c["env"], "3x27 Dowel-1")), "mm",
        f"{E_SRC} 3x27 Dowel-1 (crank pin): smallest circular end face = shank")
    cp = c["env"]["linkage"]["validation_vs_saved_assembly"]["cad_crank_pin_B_midarm_bore"]
    bore = _hole_nearest(_part(c["env"], "PlateArm-1"), cp, "crank-pin bore")
    put("crank_bore_d", round(2 * bore["r"], 4), "mm",
        f"{E_SRC} PlateArm-1: hole nearest the crank pin {tuple(cp)} (found {round(math.dist(bore['c'], cp), 4)} mm from it)")


def _basename(path: str) -> str:
    return path.replace("/", "\\").rsplit("\\", 1)[-1]


def _children(c, assembly: str) -> dict[str, dict]:
    """Direct children of an assembly instance in the CAD-00 component list: name -> record."""
    if c["pos"] is None:
        raise FileNotFoundError(f"{POSITIONS_FILE} (component list) is not in the snapshot folder")
    comps = c["pos"]["load_saved_pose"]["components"]
    pre = assembly + "/"
    return {k: v for k, v in comps.items() if k.startswith(pre) and "/" not in k[len(pre):]}


def _xz(comp: dict) -> tuple[float, float]:
    return (float(comp["T_mm"][0]), float(comp["T_mm"][2]))


C_SRC = f"{Q_SRC}.components"
SLIDER_ASM, RISER_ASM = "A. Slider-1", "A. Riser-1"
CLOSER_ROD_FILE, LIMB_FILE, CARRIAGE_PLATE_FILE = "3x7.5 Dowel.SLDPRT", "25mm Limb.SLDPRT", "PlateSliderV3.SLDPRT"


@_reader("closer_rod_present", "closer_rod_C")
def _read_closer_rod(c, put, R):
    """Closer rod = the two 3x7.5 Dowel stubs of A. Slider (CAD_CHANGES sec. 4): presence, suppression, position."""
    rods = {k: v for k, v in _children(c, SLIDER_ASM).items() if _basename(v["file"]) == CLOSER_ROD_FILE}
    live = {k: v for k, v in rods.items() if not v["suppressed"]}
    listing = ", ".join(f"{k}{' (suppressed)' if v['suppressed'] else ''}" for k, v in sorted(rods.items())) or "none"
    if len(live) not in (0, 2):
        raise ValueError(f"expected the two {CLOSER_ROD_FILE} stubs of {SLIDER_ASM} both present or both absent; found: {listing}")
    put("closer_rod_present", len(live) == 2, "",
        f"{C_SRC}: unsuppressed instances of {CLOSER_ROD_FILE} in {SLIDER_ASM}: {listing}")
    if not live:
        raise ValueError(f"no unsuppressed {CLOSER_ROD_FILE} in {SLIDER_ASM} (found: {listing}), so there is no closer rod position")
    (n1, d1), (n2, d2) = sorted(live.items())
    if math.dist(_xz(d1), _xz(d2)) > LEN_TOL:
        raise ValueError(f"the two closer-rod stubs are not on one axis: {n1} at {_xz(d1)}, {n2} at {_xz(d2)}")
    need = ("carriage_dx", "front_slot_z", "rear_slot_z", "cad00_rear_pin_stow", "cad00_front_pin_stow")
    miss = [k for k in need if k not in R]
    if miss:
        raise ValueError(f"needs the readings {miss} (carriage pose)")
    S, F = R["cad00_rear_pin_stow"].value, R["cad00_front_pin_stow"].value
    dx, dz = R["carriage_dx"].value, R["front_slot_z"].value - R["rear_slot_z"].value
    # Carriage frame C: origin at the rear pin, front pin at C(dx, zF - zR). The saved pose is stowed, so C is tilted in B.
    tilt = math.atan2(F[1] - S[1], F[0] - S[0]) - math.atan2(dz, dx)
    pc = b_to_c(_xz(d1), S[0], S[1], tilt)
    put("closer_rod_C", (round(float(pc[0]), 4), round(float(pc[1]), 4)), "mm",
        f"{C_SRC} '{n1}' T_mm (x, z) = {_xz(d1)} (and '{n2}', same axis), expressed in the carriage frame: origin = CAD-00 rear pin {S}, "
        f"front pin {F} at C({dx}, {round(dz, 4)}), tilt {round(math.degrees(tilt), 3)} deg in the saved (stowed) pose")


@_reader("limbs_pos", "limbs_neg")
def _read_limbs(c, put, R):
    """Limb count per side: unsuppressed instances of the limb part in A. Riser, by the sign of their y. One cam per side."""
    limbs = {k: v for k, v in _children(c, RISER_ASM).items() if _basename(v["file"]) == LIMB_FILE and not v["suppressed"]}
    for key, sign, side in (("limbs_pos", 1, "+y"), ("limbs_neg", -1, "-y")):
        names = sorted(k for k, v in limbs.items() if sign * float(v["T_mm"][1]) > 0)
        put(key, len(names), "", f"{C_SRC}: unsuppressed instances of {LIMB_FILE} in {RISER_ASM} on the {side} side (one cam per side): {names}")


@_reader("rear_pin_d", "front_pin_d")
def _read_carriage_pins(c, put, R):
    """Carriage pins = the dowel components of A. Slider that sit on the rear and the front pin axis of the saved pose.

    No snapshot holds the geometry of these two instances. Their diameter is read on another instance of the same
    part file and configuration that the envelope does hold; if the envelope has none, the value is unread.
    """
    kids = _children(c, SLIDER_ASM)
    lp = c["pos"]["load_saved_pose"]
    for key, pin_key, what in (("rear_pin_d", "rear_pin_B_xz", "rear pin"), ("front_pin_d", "front_pin_B_xz", "front pin")):
        try:
            pin = tuple(float(v) for v in lp[pin_key])
            at = {k: v for k, v in kids.items() if "Dowel" in _basename(v["file"]) and not v["suppressed"]
                  and math.dist(_xz(v), pin) < LEN_TOL}
            if len(at) != 1:
                raise ValueError(f"expected one unsuppressed dowel of {SLIDER_ASM} on the {what} axis {pin}, found {sorted(at)}")
            (name, comp), = at.items()
            twins = [q for g in (c["env"]["lever_plates_bonus"]["parts"], c["env"]["neighbours"]) for q in g
                     if _basename(q.get("file", "")) == _basename(comp["file"]) and q.get("config") == comp["ref_config"]
                     and q.get("side_faces_B")]
            if not twins:
                raise ValueError(f"'{name}' is {comp['file']} ({comp['ref_config']}); the envelope holds no geometry of that part file")
            put(key, _shank_d(twins[0]), "mm",
                f"{C_SRC} '{name}' = the dowel on the {what} axis {pin}: file {comp['file']}, config {comp['ref_config']}, not suppressed. "
                f"Diameter read on {E_SRC} '{twins[0]['name']}' (instance {twins[0].get('instance')}, same part file and configuration): "
                "smallest circular end face = shank. The carriage pin instance itself has no geometry in any snapshot")
        except Exception as exc:  # noqa: BLE001 - one pin failing must not hide the other
            R.failed[key] = f"reader _read_carriage_pins: {type(exc).__name__}: {exc}"


@_reader("carriage_plate_origin_y")
def _read_carriage_plate(c, put, R):
    plates = {k: v for k, v in _children(c, SLIDER_ASM).items() if _basename(v["file"]) == CARRIAGE_PLATE_FILE and not v["suppressed"]}
    if len(plates) != 1:
        raise ValueError(f"expected one unsuppressed {CARRIAGE_PLATE_FILE} in {SLIDER_ASM}, found {sorted(plates)}")
    (name, comp), = plates.items()
    put("carriage_plate_origin_y", round(float(comp["T_mm"][1]), 4), "mm",
        f"{C_SRC} '{name}' T_mm y: the y of the part's origin plane (its sketch plane). Which face of the 1.9 mm plate that plane is "
        "is not stated in the snapshot")


@_reader("lever_reach_tip_mirror")
def _read_lever_mirror(c, put, R):
    """The -y lever plate, PlateArm_ M-1: same two extremes as the +y plate (CAD against CAD)."""
    pts = _outer_points(_part(c["env"], "PlateArm_ M-1"))
    P = c["env"]["frame"]["landmarks"]["lever_pivot"]["cad_world_xz"]
    put("lever_reach_tip_mirror", (round(max(math.dist(q, P) for q in pts), 3), round(max(q[0] for q in pts), 3)), "mm",
        f"{E_SRC} PlateArm_ M-1 outer loops: (farthest point from the lever pivot, max x_B), stow pose")


@_reader("lever_reach", "lever_tip_x", "lever_top_z_front", "lever_reach_tip")
def _read_lever(c, put, R):
    arm_pts = _outer_points(_part(c["env"], "PlateArm-1"))
    P = c["env"]["frame"]["landmarks"]["lever_pivot"]["cad_world_xz"]
    put("lever_reach_tip", (round(max(math.dist(p, P) for p in arm_pts), 3), round(max(p[0] for p in arm_pts), 3)), "mm",
        f"{E_SRC} PlateArm-1 outer loops: (farthest point from the lever pivot, max x_B), stow pose")
    put("lever_reach", round(max(math.dist(p, P) for p in arm_pts), 3), "mm",
        f"{E_SRC} PlateArm-1 outer loops: farthest point from the lever pivot (stow pose)")
    put("lever_tip_x", round(max(p[0] for p in arm_pts), 3), "mm", f"{E_SRC} PlateArm-1 outer loops: max x_B (stow pose)")
    if "front_curve_centre" not in R:
        raise ValueError("needs the reading front_curve_centre (start of the front-curve zone)")
    x0 = R["front_curve_centre"].value[0]
    zone = [p[1] for p in arm_pts if p[0] >= x0]
    if not zone:
        raise ValueError(f"PlateArm-1 has no outline point at x >= {x0}")
    put("lever_top_z_front", round(max(zone), 3), "mm",
        f"{E_SRC} PlateArm-1 outer loops: max z_B for x_B >= {x0} (front-curve zone, stow pose)")


@_reader("post_pos", "post_neg")
def _read_posts(c, put, R):
    for nm, key in (("CableKnob-1", "post_pos"), ("CableKnob-2", "post_neg")):
        bb = _part(c["env"], nm)
        bx, by = bb["bbox_B"]["x"], bb["y_range_B"]
        put(key, (round((bx[0] + bx[1]) / 2, 4), round((by[0] + by[1]) / 2, 4)), "mm", f"{E_SRC} {nm} bbox centre (x_B, y_B)")


@_reader("nut_thickness", "bolt_groove_width")
def _read_nut(c, put, R):
    ys = sorted(float(f["y"]) for f in c["lf"]["parts"]["NutV2-1"])
    put("nut_thickness", round(ys[-1] - ys[0], 4), "mm", f"{L_SRC} NutV2-1 outermost side faces y {ys[0]} / {ys[-1]}")
    inner = [y for y in ys if ys[0] + LEN_TOL < y < ys[-1] - LEN_TOL]
    if len(inner) != 2:
        raise ValueError(f"NutV2-1: expected 2 groove side faces between the outer faces, found y {inner}")
    put("bolt_groove_width", round(inner[1] - inner[0], 4), "mm",
        f"{L_SRC} NutV2-1 side faces between the outer two: y {inner[0]} / {inner[1]}")


# ---- CAD-02 as-built snapshot (2026-12-01_asbuilt.json), read as merged ----

A_SRC = f"data/cad_snapshots/{ASBUILT_FILE}"
P_SRC = f"data/cad_exports/{PACK_DIR}"


def _asb(c) -> dict:
    if c["asb"] is None:
        raise FileNotFoundError(f"{ASBUILT_FILE} is not in the snapshot folder")
    return c["asb"]


def _pair(v, what: str) -> tuple[float, float]:
    if not isinstance(v, (list, tuple)) or len(v) != 2:
        raise ValueError(f"{what}: expected [low, high], found {v}")
    lo, hi = float(v[0]), float(v[1])
    if hi <= lo:
        raise ValueError(f"{what}: [{lo}, {hi}] is not increasing")
    return (lo, hi)


@_reader("asb_out_bore_outer_y", "asb_mid_bore_inner_y", "asb_slider_y", "asb_slider_y_mirror",
         "asb_carriage_plate_band", "asb_carriage_plate_t", "asb_carriage_plate_band_mirror", "asb_midarm_levels")
def _read_asb_y_extents(c, put, R):
    """y_extents: slider ends, carriage plates and midarm face levels (planar faces normal to y, CAD-02)."""
    ye = _asb(c)["y_extents"]
    f2, r2 = _pair(ye["2x2_Oblong_Slider_front_pin_+y"]["y"], "2x2 front"), _pair(ye["2x2_Oblong_Slider_rear_pin_+y"]["y"], "2x2 rear")
    if not _close(f2, r2, SIZE_TOL):
        raise ValueError(f"the two +y 2x2 Oblong Sliders disagree in y: front {f2}, rear {r2}")
    for k, v in (("2x2 front outer_end_y", ye["2x2_Oblong_Slider_front_pin_+y"]["outer_end_y"]),
                 ("2x2 rear outer_end_y", ye["2x2_Oblong_Slider_rear_pin_+y"]["outer_end_y"])):
        if abs(float(v) - r2[1]) > SIZE_TOL:
            raise ValueError(f"{k} {v} is not the slider's outer face y {r2[1]}")
    put("asb_out_bore_outer_y", r2[1], "mm",
        f"{A_SRC} y_extents.2x2_Oblong_Slider_rear_pin_+y.outer_end_y (front-pin slider gives the same)")
    i43 = _pair(ye["4.3x0_Oblong_Slider_rear_pin_+y"]["y"], "4.3x0")
    if abs(float(ye["4.3x0_Oblong_Slider_rear_pin_+y"]["inner_end_y"]) - i43[0]) > SIZE_TOL:
        raise ValueError("4.3x0 inner_end_y is not the slider's inner face y")
    put("asb_mid_bore_inner_y", i43[0], "mm", f"{A_SRC} y_extents.4.3x0_Oblong_Slider_rear_pin_+y.inner_end_y "
        "(the rear-pin slider in the mid plate since CAD_CHANGES sec. 4)")
    put("asb_slider_y", (r2[0], r2[1], f2[0], f2[1], i43[0], i43[1]), "mm",
        f"{A_SRC} y_extents: (2x2 rear-pin y0, y1, 2x2 front-pin y0, y1, 4.3x0 rear-pin y0, y1), +y side")
    mb = ye["mirror_side_from_boxes"]
    m3, m4, m43 = (_pair(mb[k], k) for k in ("2x2 Oblong Slider-3", "2x2 Oblong Slider-4", "4.3x0 Oblong Slider-3"))
    put("asb_slider_y_mirror", (-m4[1], -m4[0], -m3[1], -m3[0], -m43[1], -m43[0]), "mm",
        f"{A_SRC} y_extents.mirror_side_from_boxes (2x2 Oblong Slider-4 rear, -3 front, 4.3x0 Oblong Slider-3), mirrored about y = 0")
    band = _pair(ye["PlateSliderV3-4"]["y"], "PlateSliderV3-4")
    put("asb_carriage_plate_band", band, "mm", f"{A_SRC} y_extents.PlateSliderV3-4.y (both side faces of the +y carriage plate)")
    put("asb_carriage_plate_t", round(float(ye["PlateSliderV3-4"]["thickness"]), 4), "mm", f"{A_SRC} y_extents.PlateSliderV3-4.thickness")
    mband = _pair(ye["PlateSliderV3_M-2"]["y"], "PlateSliderV3_M-2")
    put("asb_carriage_plate_band_mirror", (-mband[1], -mband[0]), "mm", f"{A_SRC} y_extents.PlateSliderV3_M-2.y, mirrored about y = 0")
    put("asb_midarm_levels", (tuple(float(v) for v in ye["PlateMidarmV2-2"]["y_levels"]),
                              tuple(float(v) for v in ye["PlateMidarmV2_M-1"]["y_levels"])), "mm",
        f"{A_SRC} y_extents.PlateMidarmV2-2 / PlateMidarmV2_M-1 .y_levels")


@_reader("string_seat_axis", "string_seat_handoff_C")
def _read_asb_string_seat(c, put, R):
    ss = _asb(c)["string_seat"]
    ch = ss["seat_channel_C"]
    a, b = tuple(float(v) for v in ch["axis_from"]), tuple(float(v) for v in ch["axis_to"])
    if len(a) != 2 or len(b) != 2 or math.dist(a, b) < LEN_TOL:
        raise ValueError(f"string seat channel axis {a} -> {b} is not a segment")
    put("string_seat_axis", (a, b), "mm",
        f"{A_SRC} string_seat.seat_channel_C axis_from / axis_to (centres of the two R1.5 quarter arcs of the PlateSliderV3-4 hook, "
        f"channel width {ch.get('width_mm')}): a seated string centre lies on this axis, carriage frame C")
    put("string_seat_handoff_C", tuple(float(v) for v in ss["handoff_value_C"]), "mm", f"{A_SRC} string_seat.handoff_value_C")


@_reader("grip_armspacer_R", "grip_armspacer_range", "asb_lever_reach")
def _read_asb_grip(c, put, R):
    g = _asb(c)["lever_grip"]
    put("grip_armspacer_R", round(float(g["radius_from_lever_pivot_mm"]), 4), "mm",
        f"{A_SRC} lever_grip.radius_from_lever_pivot_mm (ArmSpacer-1 side-profile centroid at stow). The point is CAD geometry; "
        "that the hand acts there is an assumption (CAD-02: no grip feature exists in the CAD)", note="assumed grip point")
    put("grip_armspacer_range", _pair(g["armspacer_radius_range_mm"], "armspacer range"), "mm",
        f"{A_SRC} lever_grip.armspacer_radius_range_mm (nearest and farthest ArmSpacer-1 point from the lever pivot)")
    put("asb_lever_reach", round(float(g["plate_arm_farthest_point_mm"]), 3), "mm", f"{A_SRC} lever_grip.plate_arm_farthest_point_mm")


@_reader("nut_material", "sear_material")
def _read_asb_materials(c, put, R):
    m = _asb(c)["materials"]["assigned"]
    for key, part in (("nut_material", "NutV2"), ("sear_material", "Sear")):
        rec = m[part]
        put(key, str(rec["material"]), "", f"{A_SRC} materials.assigned.{part} ({rec.get('database')}, {rec.get('file')} "
            f"config {rec.get('configuration')}): the material the CAD assigns, reported as assigned")


@_reader("limb_width", "limb_thickness", "limb_E", "limb_density", "asb_limb_material")
def _read_asb_limb(c, put, R):
    lb = _asb(c)["limb"]
    put("limb_width", float(lb["width_mm"]["value"]), "mm", f"{A_SRC} limb.width_mm ({lb['width_mm']['source']})",
        note="the CAD limb is the 25 mm strip; the target build (HANDOFF 3.1) uses 20 mm ripped strips")
    put("limb_thickness", float(lb["thickness_mm"]["value"]), "mm", f"{A_SRC} limb.thickness_mm ({lb['thickness_mm']['source']})")
    card = lb["material_card"]
    put("limb_E", float(card["EX_GPa"]), "GPa", f"{A_SRC} limb.material_card.EX_GPa ('{lb.get('material')}')",
        note="a typical-value card typed into the CAD material: assumed, not a measurement of the strip")
    put("limb_density", round(float(card["DENS_kg_m3"]) / 1000.0, 4), "g/cm3", f"{A_SRC} limb.material_card.DENS_kg_m3 / 1000")
    put("asb_limb_material", str(_asb(c)["materials"]["assigned"]["25mm Limb"]["material"]), "",
        f"{A_SRC} materials.assigned['25mm Limb'].material")


STRING_ORDER = "(straight, kink arc, span, cam wrap spline)"


@_reader("cad_string_parts", "cad_string_half", "cad_string_kink_centre", "cad_string_z", "cad_string_cam_point")
def _read_asb_strings(c, put, R):
    """Load primary string, +y half, in the handoff convention: straight + kink arc + span + cam wrap spline (CAD-02 sketch read).

    The four segments are found by their role in path_per_half and checked against the sketch segment list and the stated sum.
    """
    p = _asb(c)["strings"]["Load"]["primary"]
    path = p["path_per_half"]
    by = {}
    for seg in path:
        name = seg["part"]
        for role, start in (("straight", "straight from the centreline"), ("arc", "kink arc"), ("span", "span to the cam"),
                            ("wrap", "wrap on the cam")):
            if name.startswith(start):
                by[role] = seg
    miss = [r for r in ("straight", "arc", "span", "wrap") if r not in by]
    if miss:
        raise ValueError(f"strings.Load.primary.path_per_half: no segment for {miss}")
    parts = tuple(round(float(by[r]["length"]), 4) for r in ("straight", "arc", "span", "wrap"))
    sk = p["sketch"]["Sketch2"]
    solid_lines = [round(float(l["length"]), 4) for l in sk["lines"] if not l["construction"]]
    solid_arcs = [a for a in sk["arcs"] if not a["construction"]]
    solid_splines = [round(float(s["length"]), 4) for s in sk["spline_lengths"] if not s["construction"]]
    if parts[0] not in solid_lines or parts[2] not in solid_lines or parts[3] not in solid_splines \
            or round(float(solid_arcs[0]["length"]), 4) != parts[1]:
        raise ValueError(f"path_per_half {parts} is not made of Sketch2 segments (lines {solid_lines}, splines {solid_splines})")
    half = round(sum(parts), 4)
    stated = float(p["length_mm"]["handoff_convention_per_half"]["value"])
    if abs(half - stated) > 0.005:
        raise ValueError(f"segments sum to {half}, the snapshot states {stated}")
    put("cad_string_parts", parts, "mm", f"{A_SRC} strings.Load.primary.path_per_half {STRING_ORDER}, LoadPrimaryString Sketch2")
    put("cad_string_half", half, "mm", f"{A_SRC} strings.Load.primary: sum of {STRING_ORDER} (stated {stated})")
    arc = by["arc"]
    put("cad_string_kink_centre", (round(float(arc["c_B"][0]), 4), round(float(arc["c_B"][1]), 4)), "mm",
        f"{A_SRC} strings.Load.primary.path_per_half kink arc c_B (x_B, y_B), R {arc['r']}")
    put("cad_string_z", round(float(arc["c_B"][2]), 4), "mm", f"{A_SRC} strings.Load.primary kink arc c_B z (centreline z)")
    put("cad_string_cam_point", (round(float(by["span"]["to_B"][0]), 4), round(float(by["span"]["to_B"][1]), 4)), "mm",
        f"{A_SRC} strings.Load.primary.path_per_half span to_B (where the span meets the cam), (x_B, y_B)")


@_reader("asb_post_pos", "asb_post_neg", "asb_post_loop")
def _read_asb_posts(c, put, R):
    sec = _asb(c)["strings"]["anchors"]["secondary"]
    cp = sec["cable_posts"]
    for key, nm in (("asb_post_pos", "CableKnob-1"), ("asb_post_neg", "CableKnob-2")):
        put(key, tuple(round(float(v), 4) for v in cp[nm]["axis_B_xy"]), "mm",
            f"{A_SRC} strings.anchors.secondary.cable_posts.{nm}.axis_B_xy (axis of its R 7.5 cylinders)")
    put("asb_post_loop", tuple(round(float(v), 4) for v in sec["post_loop"]["c_B"][:2]), "mm",
        f"{A_SRC} strings.anchors.secondary.post_loop.c_B (x_B, y_B): centre of the cable loop arc, LoadSecondaryString Sketch3")


@_reader("asb_nut_pivot")
def _read_asb_nut_pivot(c, put, R):
    npv = _asb(c)["nut_pivot"]
    put("asb_nut_pivot", tuple(round(float(v), 4) for v in npv["value_B"]), "mm", f"{A_SRC} nut_pivot.value_B ({npv['source']})")


PIN_PATHS_MASTER = "PinPaths-SliderBody_SlotMaster"


def _rear_path_line(sketch: dict, pin, what: str) -> tuple[float, float, float]:
    """(rear end x, front end x, z) of the sketch line that carries the rear pin of the saved pose.

    Found by where it is: the one line parallel to x, at the pin's z, whose x range holds the pin. Its ends are then
    reported whatever they are.
    """
    hits = []
    for ln in sketch["lines"]:
        p0, p1 = [float(v) for v in ln["p0_B"]], [float(v) for v in ln["p1_B"]]
        if abs(p0[2] - p1[2]) > SIZE_TOL or abs(p0[2] - pin[1]) > LEN_TOL:
            continue
        lo, hi = min(p0[0], p1[0]), max(p0[0], p1[0])
        if lo - LEN_TOL <= pin[0] <= hi + LEN_TOL:
            hits.append((round(lo, 4), round(hi, 4), round(p0[2], 4) + 0.0))
    if len(hits) != 1:
        raise ValueError(f"{what}: expected one line parallel to x holding the rear pin {tuple(pin)}, found {len(hits)}")
    return hits[0]


@_reader("rear_stop_x", "asb_rear_path_z", "asb_rear_stop_x_slot", "asb_rear_stop_x_local")
def _read_asb_pin_paths(c, put, R):
    """Rear stop = rear end of the rear-pin path line of the PinPaths sketch (CAD-02 as_drawn: ISketch.GetLines2 mapped to B).

    Audit CORE-09.1 finding 1: until this reader the rear stop was compared with a quoted value only.
    """
    pp = _asb(c)["pin_paths"]
    pin = _rear_pin_saved(c)
    sk = pp["as_drawn"]["sketches"]
    where = f"{A_SRC} pin_paths.as_drawn.sketches['{PIN_PATHS_MASTER}'].lines"
    x_rear, _x_front, z = _rear_path_line(sk[PIN_PATHS_MASTER], pin, PIN_PATHS_MASTER)
    put("rear_stop_x", x_rear, "mm",
        f"{where}: rear end of the line that holds the rear pin of the saved pose {tuple(pin)} (sketch of SliderBody_OutPlateV2-1 read "
        "with ISketch.GetLines2, mapped to B; mate RearPin_TravelLimit counts its 0 from this end)")
    put("asb_rear_path_z", z, "mm", f"{where}: z of the line that holds the rear pin of the saved pose")
    put("asb_rear_stop_x_slot", round(float(pp["rear"]["x_from"]), 4), "mm",
        f"{A_SRC} pin_paths.rear.x_from ({pp['rear']['source']}; {pp.get('provenance')})")
    put("asb_rear_stop_x_local", _rear_path_line(sk["PinPathsLocal"], pin, "PinPathsLocal")[0], "mm",
        f"{A_SRC} pin_paths.as_drawn.sketches['PinPathsLocal'].lines: rear end of the line that holds the rear pin of the saved pose")


@_reader("trigger_blade_R_range")
def _read_asb_trigger_blade(c, put, R):
    fe = _asb(c)["trigger_finger"]["front_edge"]
    put("trigger_blade_R_range", _pair(fe["radius_from_pivot_range_mm"], "front edge radius range"), "mm",
        f"{A_SRC} trigger_finger.front_edge.radius_from_pivot_range_mm (the blade's +x edge, arc {fe['source']}, face y 0)")


# ---- CAD-01 export pack (data/cad_exports/2026-11-30_v1): transforms + meshes + mass properties ----

_STL_DT = None


def _stl_vertices(path: Path):
    import numpy as np  # local: only this reader needs numpy
    global _STL_DT
    if _STL_DT is None:
        _STL_DT = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    b = path.read_bytes()
    n = int.from_bytes(b[80:84], "little")
    if len(b) != 84 + 50 * n:
        raise ValueError(f"{path.name} is not a binary STL of {n} triangles")
    return np.frombuffer(b, dtype=_STL_DT, count=n, offset=84)["v"].reshape(-1, 3).astype(float)


def _pack(c) -> dict:
    if c["pack"] is None:
        raise FileNotFoundError(f"data/cad_exports/{PACK_DIR} is not there")
    return c["pack"]


def _pack_comp(c, name: str) -> dict:
    comp = _pack(c)["transforms"]["components"].get(name)
    if comp is None:
        raise KeyError(f"{name} not in {PACK_DIR}/transforms.json")
    if comp["Load"].get("suppressed"):
        raise ValueError(f"{name} is suppressed in Load")
    return comp


def _pack_mesh_B(c, name: str):
    """Mesh vertices of a pack component in B (Load pose): p_B = p_part @ R + T (pack README)."""
    import numpy as np
    comp = _pack_comp(c, name)
    v = _stl_vertices(c["pack"]["dir"] / comp["mesh"])
    R_ = np.array(comp["Load"]["R_rowvec"], dtype=float).reshape(3, 3)
    return v, R_, v @ R_ + np.array(comp["Load"]["T_mm"], dtype=float)


def _y_range(c, name: str) -> tuple[float, float]:
    _v, _R, B = _pack_mesh_B(c, name)
    return (round(float(B[:, 1].min()), 4), round(float(B[:, 1].max()), 4))


@_reader("pack_slider_y", "pack_carriage_plate_band", "pack_carriage_plate_band_mirror")
def _read_pack_y(c, put, R):
    src = f"{P_SRC} transforms.json Load pose applied to the component's mesh (meshes/*.stl), y_B extremes"
    r2, f2, i43 = (_y_range(c, f"A. Slider-1/{n}") for n in ("2x2 Oblong Slider-2", "2x2 Oblong Slider-1", "4.3x0 Oblong Slider-2"))
    put("pack_slider_y", (*r2, *f2, *i43), "mm", f"{src}: 2x2 Oblong Slider-2 (rear pin, +y), -1 (front pin, +y), 4.3x0 Oblong Slider-2")
    put("pack_carriage_plate_band", _y_range(c, "A. Slider-1/PlateSliderV3-4"), "mm", f"{src}: PlateSliderV3-4")
    m = _y_range(c, "A. Slider-1/PlateSliderV3_M-2")
    put("pack_carriage_plate_band_mirror", (-m[1], -m[0]), "mm", f"{src}: PlateSliderV3_M-2, mirrored about y = 0")


@_reader("pack_slider_across_flats", "pack_limb_width")
def _read_pack_sections(c, put, R):
    """Across flats of the rear-pin 4.3x0 slider and width of the limb, from the part-frame mesh.

    The slider's across flats is its smaller in-plane extent (the part axes not mapped onto B y); flat faces are exact in
    a tessellation, the round ends are not, so the flat length itself is not read here. The limb width is the part's
    extent along the part axis that maps onto B z (the sweep profile's 25 mm side lies along z in the riser).
    """
    import numpy as np
    v, R_, _B = _pack_mesh_B(c, "A. Slider-1/4.3x0 Oblong Slider-2")
    ext = v.max(0) - v.min(0)
    ax_y = int(np.argmax(np.abs(R_[:, 1])))
    inplane = sorted(float(ext[i]) for i in range(3) if i != ax_y)
    put("pack_slider_across_flats", round(inplane[0], 4), "mm",
        f"{P_SRC} meshes/{Path(_pack_comp(c, 'A. Slider-1/4.3x0 Oblong Slider-2')['mesh']).name}: smaller part-frame extent "
        f"normal to the slider axis (in-plane extents {[round(x, 4) for x in inplane]})")
    v, R_, _B = _pack_mesh_B(c, "A. Riser-1/25mm Limb-1")
    ax_z = int(np.argmax(np.abs(R_[:, 2])))
    ext = v.max(0) - v.min(0)
    put("pack_limb_width", round(float(ext[ax_z]), 4), "mm",
        f"{P_SRC} meshes/{Path(_pack_comp(c, 'A. Riser-1/25mm Limb-1')['mesh']).name}: part-frame extent along the axis mapped onto B z")


@_reader("pack_nut_material", "pack_sear_material", "pack_limb_material", "pack_limb_density")
def _read_pack_materials(c, put, R):
    comps = _pack(c)["mass"]["components"]
    for key, name in (("pack_nut_material", "A. Slider-1/NutV2-1"), ("pack_sear_material", "A. Slider-1/Sear-1"),
                      ("pack_limb_material", "A. Riser-1/25mm Limb-1")):
        put(key, str(comps[name]["material"]), "", f"{P_SRC} mass_properties.json components['{name}'].material")
    put("pack_limb_density", round(float(comps["A. Riser-1/25mm Limb-1"]["density_g_cm3"]), 4), "g/cm3",
        f"{P_SRC} mass_properties.json components['A. Riser-1/25mm Limb-1'].density_g_cm3")


def read_cad(snapshot_dir: Path | None = None, exports_dir: Path | None = None) -> Readings:
    """Read every CAD value the drift check uses. Snapshot values first, then quoted values.

    Raises only if the envelope or latch-faces file is missing or a file is not JSON (the CLI reports
    that as exit 2). Anything a reader cannot find inside the files ends in `Readings.failed`.
    """
    sdir = Path(snapshot_dir) if snapshot_dir else SNAPSHOTS_DIR
    pdir = (Path(exports_dir) if exports_dir else EXPORTS_DIR) / PACK_DIR
    pos_path, asb_path = sdir / POSITIONS_FILE, sdir / ASBUILT_FILE
    ctx = {
        "env": json.loads((sdir / ENVELOPE_FILE).read_text(encoding="utf-8")),
        "lf": json.loads((sdir / LATCH_FACES_FILE).read_text(encoding="utf-8")),
        "pos": json.loads(pos_path.read_text(encoding="utf-8")) if pos_path.exists() else None,
        "asb": json.loads(asb_path.read_text(encoding="utf-8")) if asb_path.exists() else None,
        "pack": ({"dir": pdir, "transforms": json.loads((pdir / "transforms.json").read_text(encoding="utf-8")),
                  "mass": json.loads((pdir / "mass_properties.json").read_text(encoding="utf-8"))}
                 if (pdir / "transforms.json").exists() and (pdir / "mass_properties.json").exists() else None),
    }
    R = Readings()

    def put(key, value, unit, source, kind="snapshot", note="", tol=None):
        R[key] = CadReading(key, value, unit, source, kind, note, tol)

    for keys, fn in _READERS:
        try:
            fn(ctx, put, R)
            why = f"reader {fn.__name__} did not produce it"
        except Exception as exc:  # noqa: BLE001 - a snapshot that changed shape must become a failing row, not a traceback
            why = f"reader {fn.__name__}: {type(exc).__name__}: {exc}"
        for k in keys:
            if k not in R:
                R.failed.setdefault(k, why)

    # ---- values only available as quoted text (kind=document) ----
    def doc(key, value, unit, where, note="", tol=None):
        put(key, value, unit, where, kind="document", note=note, tol=tol)

    doc("alpha_catch", 28.2, "deg", f"{DOC_CHANGES} sec. 1 (alpha at catch, rear pin -35.21)", tol=0.05)
    doc("alpha_full_draw", 133.6, "deg", f"{DOC_CHANGES} sec. 1 (alpha at full draw, rear pin -180.8)", tol=0.05)
    doc("crank_margin_doc", 1.09, "mm", f"{DOC_CHANGES} sec. 1 (R + L - 210.71)", tol=0.005)
    doc("front_pin_C", (20.0, 11.0), "mm", f"{DOC_CHANGES} sec. 4 (PlateSliderV3 front-pin arm: R4 boss around C(20, 11))")
    doc("closer_rod_C_doc", (5.32, 11.0), "mm", f"{DOC_TRANSLATION} (closer rod = old D1 hole, PlateSliderV3 Sketch1 D4 = 12.22 pitch); {DOC_CHANGES} sec. 4 (3x7.5 Dowel stubs)")
    doc("string_seat_C", (-2.8, 19.5), "mm", f"{DOC_HANDOFF} sec. 2 (C key points: string seat in the hooks); PlateSliderV3 hooks not changed in {DOC_CHANGES}")
    doc("carriage_plate_t", 1.9, "mm", f"{DOC_TRANSLATION} (PlateSliderV3 Boss-Extrude1 1.9 mm)")
    doc("slider_flat", 3.0, "mm", f"{DOC_HANDOFF} sec. 7 step 2 (flats 1.8 -> 3.0); {DOC_CHANGES} sec. 4 (only the Trimmed closer bushing keeps 1.8)")
    doc("slider_across_flats", 4.1, "mm", f"{DOC_CHANGES} sec. 2 (stadium reach 2.05 = half across-flats) and {DOC_TRANSLATION} (across flats 4.1)")
    doc("slider_bore", 3.0, "mm", f"{DOC_TRANSLATION} (oblong sliders: bore 3)")
    doc("slot_wall_clearance", 0.05, "mm", f"{DOC_CHANGES} sec. 2 (outer wall at sqrt(r^2+1.5^2) + 2.05 + 0.05, straights 2.1 = 2.05 + 0.05)")
    doc("front_curve_arc_doc", 104.0, "deg", f"{DOC_CHANGES} sec. 2 (PinPaths: arc R17 about c0, clockwise over 104 deg, ending at (1.285, -4.113))", tol=0.05)
    doc("groove_floor_z", 22.5, "mm", f"{DOC_CHANGES} sec. 10 (NutV2 groove floor at z_B 22.5, latched)")
    doc("limb_width_doc", 25.0, "mm", f"{DOC_TRANSLATION} (25mm Limb-1..4, stadium 25x5); 2026-11-29_baseline.json limb.base_width_mm",
        note="the 2026-11-29 CAD limb as quoted (history); CAD-A2 (12-03), exported by CAD-Z (12-07) made it the 30 x 5 stadium of the build, "
             "not yet in the snapshots this tool reads")
    doc("limb_thickness_doc", 5.0, "mm", f"{DOC_TRANSLATION} (25mm Limb, stadium 25x5; the 2026-11-29 quote, thickness unchanged in the 30 x 5 build)")
    doc("limb_E_doc", 40.0, "GPa", f"{DOC_TRANSLATION} (material 'GFRP UD glass-epoxy (bow limb)' EX 40 GPa, PX2 Materials.sldmat)", note="a material card, not a measurement")
    doc("primary_delta", 0.0, "mm", f"{DOC_TRANSLATION} (LoadPrimaryString^PX2 half-length 166.50 = the twin's zero, i.e. the twin's delta is "
        "counted from the 2026-11-29 sketch). The CAD sketch itself has changed since (CAD-02: 164.81 per half); that is compared in the "
        "derived:string_primary_* rows, not here")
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
    status: str          # match | drift | unread | explained | pending | info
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


def _alloy(name: str) -> str:
    """Material name without the SolidWorks database suffix: '6061-T6 (SS)' -> '6061-T6'. Nothing else is normalised."""
    n = str(name).strip()
    if n.endswith(")") and " (" in n:
        n = n[: n.rindex(" (")]
    return n


def _legacy_nut_thickness(_v_, d: DesignSpec):
    if d.latch.nut_thickness_mm is not None:
        return d.latch.nut_thickness_mm
    ps = d.plates_sliders
    return round(2 * (ps.mid_outer_y_mm - ps.t_mid_mm) - 0.5, 6)  # latch_contact legacy rule


FIELD_MAP: dict[str, Cad | NotCad] = {
    # ---- limbs and strings ----
    "limbs_strings.limb_width_mm": Cad(["limb_width"], _v("limb_width"), tol=SIZE_TOL,
                                       note="CAD: the sweep profile of the part '25mm Limb' (a file name; 25 x 5 in the snapshots this tool reads). "
                                            "The build is the 30 x 5 full-width stadium, no rip (str03_pick_camD_30x5), "
                                            "drawn in the CAD by CAD-A2 (12-03), exported by CAD-Z (12-07)"),
    "limbs_strings.limb_thickness_mm": Cad(["limb_thickness"], _v("limb_thickness"), tol=SIZE_TOL),
    "limbs_strings.limbs_per_cam": Cad(["limbs_pos"], _v("limbs_pos"), tol=0, unit="",
                                       note="counted on the +y side; the -y side is the row derived:limbs_per_cam_neg"),
    "limbs_strings.E_GPa": Cad(["limb_E"], _v("limb_E"), tol=0.0, unit="GPa",
                               note="CAD side is the material card typed into the CAD (assumed, not measured)"),
    "limbs_strings.E_provenance": NotCad("model", "provenance label of E, not a geometric value"),
    "limbs_strings.section_mode": NotCad("model", "choice of section formula; the CAD limb is a stadium (25x5 in the TRANSLATION_SHEET "
                                                   "and CAD-02, 30x5 since CAD-A2 12-03, CAD-Z 12-07)"),
    "limbs_strings.root_model": NotCad("model", "LIMB-TWIN: which limb root draw_force solves ('rigid' clamp or 'crown_tpu': "
                                                "f_R300e crown + TPU pad, CAD tip grip); a model choice, not a CAD reading"),
    "limbs_strings.string_ea_draw_N": NotCad("model", "STRETCH-ON: the strings' stiffness while drawn slowly (assumed, "
                                                      "docs/strings/CORD_STIFFNESS_2026-12-22.md); None = fixed lengths"),
    "limbs_strings.delta_Lp_mm": Cad(["primary_delta"], _v("primary_delta")),
    "limbs_strings.delta_Ls_mm": Cad(["secondary_delta"], _v("secondary_delta")),
    "limbs_strings.secondary_post_B": Cad(["post_pos"], _v("post_pos")),
    # ---- carriage ----
    "carriage.zR": Cad(["rear_slot_z"], _v("rear_slot_z")),
    "carriage.zF": Cad(["front_slot_z"], _v("front_slot_z")),
    "carriage.dx": Cad(["carriage_dx"], _v("carriage_dx"),
                       note="from the CAD pin positions and slot heights; the quoted C(20, 11) is a cad_crosscheck row"),
    "carriage.hx": Cad(["string_seat_C"], _first("string_seat_C", 0)),
    "carriage.zs": Cad(["string_seat_C", "rear_slot_z"], lambda R: R["string_seat_C"].value[1] + R["rear_slot_z"].value,
                       note="zs = rear-pin z + string seat z_C"),
    "carriage.qx": Cad(["midarm_attach_offset"], _first("midarm_attach_offset", 0)),
    "carriage.qz": Cad(["midarm_attach_offset"], _first("midarm_attach_offset", 1)),
    "carriage.has_closer_rod": Cad(["closer_rod_present"], _v("closer_rod_present"), tol=0, unit=""),
    "carriage.closer_rod_C": Cad(["closer_rod_C"], _v("closer_rod_C")),
    "carriage.rear_stop_x_B": Cad(["rear_stop_x"], _v("rear_stop_x"),
                                  note="read from the PinPaths sketch line (CAD-02 snapshot); the quoted -183.52 is cad_crosscheck:doc:rear_stop_x "
                                       "and the slot that bounds it is derived:rear_stop_within_rear_slot"),
    # ---- plates and sliders ----
    "plates_sliders.t_mid_mm": Cad(["mid_outer_y", "mid_inner_y"], lambda R: R["mid_outer_y"].value - R["mid_inner_y"].value, tol=SIZE_TOL,
                                   note="4 mm only for x >= -189.5 (Cut-MidRearRelief); the slot zone is inside it"),
    "plates_sliders.t_out_mm": Cad(["out_outer_y", "out_inner_y"], lambda R: R["out_outer_y"].value - R["out_inner_y"].value, tol=SIZE_TOL),
    "plates_sliders.mid_outer_y_mm": Cad(["mid_outer_y"], _v("mid_outer_y")),
    "plates_sliders.out_inner_y_mm": Cad(["out_inner_y"], _v("out_inner_y")),
    "plates_sliders.out_bore_outer_y_mm": Cad(["asb_out_bore_outer_y"], _v("asb_out_bore_outer_y"),
                                              note="outer end of the +y 2x2 Oblong Sliders (rear and front pin); the CAD-01 pack mesh is a cross-check row"),
    "plates_sliders.mid_bore_inner_y_mm": Cad(["asb_mid_bore_inner_y"], _v("asb_mid_bore_inner_y"),
                                              note="inner end of the rear-pin 4.3x0 Oblong Slider in the mid plate (CAD_CHANGES sec. 4). "
                                                   "slider_beam takes min(this, mid plate inner face 3.5), so 3.2 and 4.5 give different loads"),
    "plates_sliders.plate_y_band": Cad(["asb_carriage_plate_band"], _v("asb_carriage_plate_band"),
                                       note="both faces of PlateSliderV3-4. The width against the quoted 1.9 is now the derived row "
                                            "carriage_plate_t_quoted; the derived rows plate_y_band_in_liner_gap and carriage_plate_top_y stay"),
    "plates_sliders.t_midarm_mm": Cad(["midarm_pos_band"], lambda R: R["midarm_pos_band"].value[1] - R["midarm_pos_band"].value[0], tol=SIZE_TOL,
                                      note="midarm plate thickness where it carries the rear pin"),
    "plates_sliders.midarm_gap_half_mm": Cad(["midarm_pos_band"], lambda R: R["midarm_pos_band"].value[0],
                                             note="+y plate inner face; the -y plate is a separate derived row"),
    "plates_sliders.slider_flat_mm": Cad(["slider_flat"], _v("slider_flat")),
    "plates_sliders.slider_across_flats_mm": Cad(["pack_slider_across_flats"], _v("pack_slider_across_flats"), tol=SIZE_TOL,
                                                 note="read on the CAD-01 mesh of the rear-pin 4.3x0 slider; the quoted 4.1 is a cross-check row"),
    "plates_sliders.slider_bore_mm": Cad(["slider_bore"], _v("slider_bore")),
    "plates_sliders.slot_width_mm": Cad(["slot_width"], _v("slot_width"), tol=SIZE_TOL,
                                        note="rear slot of the +y mid plate; front slot and the other three plates are separate rows"),
    "plates_sliders.slot_wall_clearance_mm": Cad(["slot_wall_clearance"], _v("slot_wall_clearance")),
    "plates_sliders.E_slider_MPa": NotCad("material", "iglidur W300 modulus, a material constant (assumed)"),
    "plates_sliders.dowel_d_mm": Cad(["rear_pin_d"], _v("rear_pin_d"), tol=SIZE_TOL,
                                     note="the twin uses it for the two carriage pins (carriage_statics, slider_beam): compared with the rear pin; "
                                          "front pin and crank pin are separate derived rows"),
    "plates_sliders.dowel_E_MPa": NotCad("material", "steel dowel modulus (assumed)"),
    "plates_sliders.K_uneven": NotCad("model", "flank load unevenness factor (assumed)"),
    "plates_sliders.pin_bending_a_mm": NotCad("model", "pin bending lever arm calibrated on the detailed beam model (HANDOFF sec. 3.2)"),
    "plates_sliders.mu": NotCad("assumed", "slot friction coefficient"),
    "plates_sliders.use_legacy_y_stations": NotCad("model", "switch between y-station sources"),
    # ---- lever ----
    "lever.pivot_B": Cad(["lever_pivot"], _v("lever_pivot")),
    "lever.crank_radius_mm": Cad(["crank_R"], _v("crank_R")),
    "lever.midarm_length_mm": Cad(["midarm_L"], _v("midarm_L")),
    "lever.grip_radius_mm": NotCad("pending", "where the hand acts on the lever. The CAD has no grip feature (CAD-02). Shown beside the radius of "
                                   "the ArmSpacer-1 centroid, 216.77, which CAD-02 proposes and labels an assumption; two bounds are compared: "
                                   "derived:grip_radius_within_lever_reach (lever's farthest point) and derived:grip_radius_on_armspacer "
                                   "(ArmSpacer-1 nearest..farthest point from the pivot, 203.21..227.46)", cad_ref="grip_armspacer_R"),
    "lever.usable_angle_deg": NotCad("rule", "lever angle limit used by carriage_statics (handle clearance); a limit, not a CAD dimension", cad_ref="alpha_full_draw"),
    "lever.max_cad_angle_deg": NotCad("rule", "Gabriel's lever maximum: 135 deg (CAD_CHANGES sec. 6, handles as modelled), replaced by 140 deg on "
                                      "2026-12-01 (ops/requests/done/gabriel-answers-2026-12-01.md; preset asbuilt_2026_12_01_gabriel_limits, "
                                      "CORE-20); a limit, not a CAD dimension", cad_ref="alpha_rear_stop"),
    # ---- stow ----
    "stow.Rc_mm": Cad(["front_curve_R"], _v("front_curve_R"), tol=SIZE_TOL),
    "stow.arc_deg": Cad(["front_curve_arc"], _v("front_curve_arc"), tol=ANG_TOL, unit="deg",
                        note="angle of the CAD front pin at stow about the CAD front-curve centre"),
    "stow.overshoot_zone_mm": NotCad("rule", "stowed-height rule zone (HANDOFF sec. 3.3, strict rule)"),
    "stow.zmax_mm": NotCad("rule", "stowed-height limit; refers to the plates' top / string underside", cad_ref="plates_top_z"),
    "stow.lever_tip_x_B": NotCad("rule", "lever-space rule for the front slot (HANDOFF sec. 3.3 req. 4); the CAD lever has since been cut to follow the plates (CAD_CHANGES sec. 5)", cad_ref="lever_tip_x"),
    "stow.lever_top_z_B": NotCad("rule", "lever-space rule for the front slot (HANDOFF sec. 3.3 req. 4)", cad_ref="lever_top_z_front"),
    "stow.cad_lever_tip_x_B": Cad(["lever_tip_x"], _v("lever_tip_x")),
    "stow.cad_lever_top_z_B": Cad(["lever_top_z_front"], _v("lever_top_z_front")),
    "stow.arc_centre_x_B": NotCad("model", "TWIN-COCK: x of the front stow-curve centre the stow sim uses when set (builds p2_pick, p2_pick_strbal: "
                                  "the machined curve, -15.2097); None = the sim's rule (catch + carriage.dx)."),
    # ---- latch ----
    "latch.nut_pivot_B": Cad(["nut_pivot"], _v("nut_pivot")),
    "latch.mu": NotCad("assumed", "latch friction coefficient"),
    "latch.mu_st": NotCad("assumed", "sear-trigger friction coefficient (TRIG-CHK1; None = latch.mu at both contacts)"),
    "latch.travel_max_mm": NotCad("solver", "simulated travel window"),
    "latch.rear_curve_enabled": NotCad("model", "switch for the old rear-curve closing (STEP 2)"),
    "latch.nut_th_min_deg": NotCad("pending", "not in the CAD: no stop feature. CAD-02 (2026-12-01_asbuilt.json nut_stop_angles): NutV2 has one "
                                   "concentric and one lateral mate and nothing limits its rotation; an empty d3.0 hole in SliderBody_MidPlate2 at "
                                   "B(-184.7863, 19.8156), 3.97 mm from the nut pivot, may be a former stop-pin position. The twin's -15 deg is assumed (HANDOFF sec. 2)"),
    "latch.nut_th_max_deg": NotCad("pending", "not in the CAD: no stop feature (CAD-02 nut_stop_angles, see nut_th_min_deg). The twin's 46 deg is assumed"),
    "latch.closer_offset_B": NotCad("model", "tolerance-study offset of the closer rod, zero = nominal"),
    "latch.trigger_finger_radius_mm": NotCad("pending", "partial: no CAD feature marks the finger pad (CAD-02 trigger_finger, status partial). The "
                                             "snapshot gives the blade's front edge (R 26.0 arc, face y 0), 12.54..45.92 mm from the trigger pivot; "
                                             "where the finger sits on it is TRIG's assumption. Bound row: derived:trigger_finger_on_blade. "
                                             "Trigger v3.1 (CAD-05) replaces the part", cad_ref="trigger_blade_R_range"),
    "latch.trigger_spring_torque_Nmm": NotCad("assumed", "spring torque"),
    "latch.sear_spring_torque_Nmm": NotCad("assumed", "spring torque"),
    "latch.nut_material_E_MPa": NotCad("material", "7075 modulus"),
    "latch.nut_sear_contact_radius_mm": NotCad("pending", "edge radius at the nut/sear contact (Hertz input). CAD-02 gives the contact point in the "
                                               "saved pose (5.4653 mm from the nut pivot, gap 0.0949) and lists the edge breaks (nut R0.5 / R1.5 fillets, "
                                               "sear 0.2 x 45 deg chamfer) without saying which edge carries the contact: no edge radius is read"),
    "latch.nut_thickness_mm": Cad(["nut_thickness"], _v("nut_thickness"), twin=_legacy_nut_thickness, tol=SIZE_TOL,
                                  note="None in a preset means the latch_contact legacy rule 2*(mid_outer - t_mid) - 0.5"),
    "latch.profile_spec_file": NotCad("model", "selects generated trigger profiles instead of the CAD snapshot polygons"),
    "latch.bolt_groove_width_mm": Cad(["bolt_groove_width"], _v("bolt_groove_width"), tol=SIZE_TOL),
    "latch.bolt_nock_tang_width_mm": NotCad("model", "bolt nock: there is no bolt part in the CAD (CAD_CHANGES sec. 10: the 2.5 x 12.0 flat-tang nock is not modelled); "
                                            "only bounded by the CAD groove (derived:nock_tang_fits_groove)"),
    "latch.bolt_groove_floor_z_B": Cad(["groove_floor_z"], _v("groove_floor_z")),
    "latch.nut_yield_MPa": NotCad("material", "7075-T6 yield"),
    "latch.nut_material_name": Cad(["nut_material"], lambda R: _alloy(R["nut_material"].value), tol=0, unit="",
                                   twin=lambda v, d: _alloy(v),
                                   note="compared on the alloy name (SolidWorks database suffix such as ' (SS)' dropped). Not explained and not "
                                        "copied into a preset: the nut holds the string; its material is set by the trigger spec (TRIG-09, "
                                        "TRIG-10) and assigned in the CAD by CAD-05. Red until then"),
    "latch.sear_material_name": Cad(["sear_material"], lambda R: _alloy(R["sear_material"].value), tol=0, unit="",
                                    twin=lambda v, d: _alloy(v),
                                    note="compared on the alloy name. Not explained and not copied into a preset: the sear holds the string; "
                                         "its material is set by the trigger spec (TRIG-09, TRIG-10) and assigned in the CAD by CAD-05. Red until then"),
}
for _sec in ("limits", "solver"):
    for _k, _f in DesignSpec.model_fields[_sec].annotation.model_fields.items():
        # A sub-model (CORE-02 DesignTarget: value, unit, provenance, source, note) is a rule leaf per field.
        _subs = list(_f.annotation.model_fields) if hasattr(_f.annotation, "model_fields") else [None]
        for _s in _subs:
            FIELD_MAP[f"{_sec}.{_k}" + (f".{_s}" if _s else "")] = NotCad(
                "rule" if _sec == "limits" else "solver", f"{_sec} setting, no CAD counterpart")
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
              "Known 1 mm nut pivot discrepancy. CAD-02 (data/cad_snapshots/2026-12-01_asbuilt.json nut_pivot): the NutV2-1 d3.0 bore, "
              "the M3x35-23-1 screw and the d3.0 holes of the body plates are coaxial at B(-185.9867, 16.0); the latch config "
              "(latch_config_new_carriage_nut_frame.json) pivots the nut about N(0,0) = B z 17.0, where the bore is N(0,-1). The simulator's "
              "nut polygon is also a different outline from NutV2: its lower flank is R 6.750 about N(-1.249, -0.028), NutV2's is R 5.4652 "
              "about the bore, up to 0.61 mm apart (nut_pivot.discrepancy_1mm.shape_comparison). A latch result computed with that polygon is "
              "not a result for NutV2; outline and pivot must be replaced together. Not to be fixed by picking one (CORE lane brief); "
              "no latch geometry or pivot is changed by the drift tool.", "TRIG-14"),
    Explained("limbs_strings.limb_width_mm", 20.0, 25.0,
              "Gabriel's decision 2026-11-29 (HANDOFF sec. 3.1): rip the 25 mm strips to 20 mm. The CAD limb is the 25 mm strip: "
              "CAD-02 reads the sweep profile D2@Sketch3@25mm Limb 20.0 + 2 x D1@Sketch3 2.5 = 25.0 x 5.0 stadium; the target build was then 20 mm ripped. "
              "History: superseded by STR-03's pick, the 30 x 5 full-width stadium with no rip (str03_pick_camD_30x5), which CAD-A2 (12-03) / "
              "CAD-Z (12-07) drew and exported (D2@Sketch3 25 + 2 x 2.5 = 30 x 5).",
              "CAD lane (limb parts updated by CAD-A2 12-03; not yet in the snapshots this tool reads)"),
    Explained("limbs_strings.E_GPa", 35.0, 40.0,
              "Both assumed when set. Gabriel's decision (HANDOFF sec. 3.1): assume 35 GPa for the AliExpress pultrusion; the CAD material card says 40. "
              "History: his bench test of 12-09 measured 35.5 GPa on a 25 x 5 blank (docs/tests/limb_bending_2026-12-09.md); 35 kept.", "CORE-03 (calibration) after fix #33"),
    Explained("limbs_strings.delta_Lp_mm", 20.0, 0.0,
              "Gabriel's decision (HANDOFF sec. 3.1): primary string +20 mm per half, counted from the twin's zero (the 2026-11-29 sketch, "
              "166.50). The CAD has no +20 string. The CAD sketch itself has moved since (164.81 per half, CAD-02): that is not explained "
              "here, it is red in the derived:string_primary_* rows.", "CAD-06"),
]


@dataclass
class Diagnosed:
    """A drift whose cause the CAD lane has named. The row STAYS red (status drift); the note quotes the cause.

    Like Explained, it pins both values: if either side moves, the quote is no longer attached.
    """
    field: str
    twin: Any
    cad: Any
    cause: str
    owner: str


DIAGNOSED: list[Diagnosed] = [
    Diagnosed("derived:midarm_neg_band_y", (-3.0, -0.5), (-2.0, 0.5),
              "CAD-02 (2026-12-01_asbuilt.json midarm_and_handles_offsets.midarm_pair): 'A. Arm mate Coincident3 (PlateMidarmV2-2 face at y 0.5 "
              "on PlateMidarmV2_M-1 face: the plates are face to face, no gap) and A. Arm mate Distance1 = 0.55 mm (PlateMidarmV2-2 outer face "
              "y 6.95 to PlateArm-1 face y 7.5)... Nothing ties the pair to the centre plane.' CAD-02 reads the +0.5 offset as an error "
              "(Distance1 = 1.05 would centre the joint at y 0.0); the twin's mirrored pair with a 1 mm gap matches neither side.",
              "CAD lane (mate Distance1) / slider_beam owner"),
    Diagnosed("derived:secondary_post_neg_B", (-188.187, -27.677), (-188.187, -27.7769),
              "CAD-02 (2026-12-01_asbuilt.json midarm_and_handles_offsets.handles and strings.anchors.secondary.notes): 'HandleMiddle "
              "D1@Boss-Extrude1 = 21.1 mm ... while the body rear plates span 21.0. PX2 mate Coincident5 puts HandleLeft-1's inner face on "
              "SliderBody_MidPlate2-1 at y +10.5, so A. Handles sits 0.05 mm toward -y'; CableKnob-2 at y -27.7769 is that offset seen twice, "
              "and the mirrored -y cable is drawn 0.1000 mm off its groove. A modelling choice, not design intent (CAD-02).",
              "CAD lane (HandleMiddle 21.0 or centred mate)"),
]


def _diagnosed(field: str, twin: Any, cad: Any) -> Diagnosed | None:
    for g in DIAGNOSED:
        if g.field == field and _close(g.twin, twin, LEN_TOL) and _close(g.cad, cad, LEN_TOL):
            return g
    return None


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
        un = _unread(path, twin_raw, spec.unit, spec.keys, readings, spec.note)
        if un:
            rows.append(un)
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
        rows.extend(_string_rows(cad_snapshot, readings))
    return rows


def _unread(field: str, twin: Any, unit: str, keys, R, note: str = "") -> Row | None:
    """A row that needs CAD readings which are not there: status `unread`, counted like a drift."""
    missing = [k for k in keys if k not in R]
    if not missing:
        return None
    failed = getattr(R, "failed", {})
    why = "; ".join(f"{k}: {failed.get(k, 'no reader produced it')}" for k in missing)
    return Row(field, twin, None, unit, "unread", f"CAD value not read ({why})", "", None, note)


def _row(field, twin, cad, unit, tol, source, kind, note="", explain_field=None):
    if _close(twin, cad, tol):
        return Row(field, twin, cad, unit, "match", source, kind, _delta(twin, cad), note)
    e = _explained(explain_field or field, twin, cad, tol)
    if e:
        return Row(field, twin, cad, unit, "explained", source, kind, _delta(twin, cad), f"{e.reason} Resolves in: {e.resolves_in}.")
    g = _diagnosed(field, twin, cad)
    if g:
        note = f"{note}. Cause named, still red (not an explanation): {g.cause} Owner: {g.owner}."
    return Row(field, twin, cad, unit, "drift", source, kind, _delta(twin, cad), note)


def _derived_rows(d: DesignSpec, R: dict[str, CadReading]) -> list[Row]:
    """Consequences of the twin parameters compared with CAD-stated results (linkage angles, symmetry, fits).

    A row whose CAD readings are missing is emitted as `unread`; none is skipped silently.
    """
    rows: list[Row] = []
    lv, ps, cg, sw = d.lever, d.plates_sliders, d.carriage, d.stow
    P = tuple(lv.pivot_B)

    def add(field, keys, unit, make):
        un = _unread(field, None, unit, keys, R)
        rows.append(un if un else make())

    kin = "alpha = acos((R^2 + d^2 - L^2) / (2 R d)), d = |S - P|, with the twin's R, L, pivot and rear-pin z"
    for key, x_key, x_fixed in (("alpha_stow", "stow_x_saved", None), ("alpha_catch", None, -35.21),
                                ("alpha_full_draw", None, -180.8), ("alpha_rear_stop", "rear_stop_x_doc", None)):
        def alpha_row(key=key, x_key=x_key, x_fixed=x_fixed):
            x_s = R[x_key].value if x_key else x_fixed
            a = round(_alpha(lv.crank_radius_mm, lv.midarm_length_mm, P, x_s, cg.zR), 3)
            rd = R[key]
            return _row(f"derived:{key}", a, rd.value, "deg", max(ANG_TOL, rd.tol or 0.0), rd.source, rd.kind,
                        f"rear pin at x {x_s}; {kin}")
        add(f"derived:{key}", [key] + ([x_key] if x_key else []), "deg", alpha_row)

    def margin_row():
        S = (R["stow_x_saved"].value, cg.zR)
        m = round(lv.crank_radius_mm + lv.midarm_length_mm - math.dist(S, P), 4)
        rd = R["crank_margin_cad"]
        return _row("derived:crank_margin_stow", m, rd.value, "mm", LEN_TOL, rd.source, rd.kind,
                    f"R + L - |S_stow - P| with the twin's R, L, pivot and rear-pin z at the CAD rear pin x {S[0]} of the saved pose")
    add("derived:crank_margin_stow", ["crank_margin_cad", "stow_x_saved"], "mm", margin_row)

    # Crank pin at stow: the twin's R, L and pivot with the CAD rear pin, against the CAD-00 crank pin position.
    def crank_pin_row():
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
        return _row("derived:crank_pin_stow_B", cp, rd.value, "mm", tol, rd.source, rd.kind,
                    f"P + R(cos, -sin) of alpha from the twin's R, L, pivot and the CAD rear pin {S}; "
                    f"tol {tol} = {LEN_TOL} + pivot residual {FRAME_RESIDUAL} propagated")
    add("derived:crank_pin_stow_B", ["cad00_crank_pin_stow", "cad00_rear_pin_stow"], "mm", crank_pin_row)

    # -y midarm plate: the twin mirrors the +y plate about y = 0.
    def neg_band_row():
        twin_band = (round(-(ps.midarm_gap_half_mm + ps.t_midarm_mm), 6), round(-ps.midarm_gap_half_mm, 6))
        rd = R["midarm_neg_band"]
        return _row("derived:midarm_neg_band_y", twin_band, rd.value, "mm", LEN_TOL, rd.source, rd.kind,
                    "slider_beam loads the rear pin over the mirror of the +y midarm band; the CAD -y plate band differs")
    add("derived:midarm_neg_band_y", ["midarm_neg_band"], "mm", neg_band_row)

    def post_neg_row():
        sp = d.limbs_strings.secondary_post_B
        rd = R["post_neg"]
        return _row("derived:secondary_post_neg_B", (sp[0], -sp[1]), rd.value, "mm", LEN_TOL, rd.source, rd.kind,
                    "draw_force models one side and assumes the -y post is the mirror of the +y post")
    add("derived:secondary_post_neg_B", ["post_neg"], "mm", post_neg_row)

    def gap_row():
        b = ps.plate_y_band
        rd = R["carriage_gap"]
        g = rd.value
        inside = b[0] >= g[0] - LEN_TOL and b[1] <= g[1] + LEN_TOL
        return Row("derived:plate_y_band_in_liner_gap", tuple(b), g, "mm", "match" if inside else "drift", rd.source, rd.kind,
                   None, "carriage plate band must lie between the liner faces")
    add("derived:plate_y_band_in_liner_gap", ["carriage_gap"], "mm", gap_row)

    def plate_top_row():
        rd = R["carriage_plate_origin_y"]
        return _row("derived:carriage_plate_top_y", ps.plate_y_band[1], rd.value, "mm", LEN_TOL, rd.source, rd.kind,
                    "upper edge of the twin's carriage plate band against the y of the CAD plate's origin plane. That the origin plane "
                    "is the plate's +y face is assumed (it coincides with the liner face y 10.0; the snapshot does not give the "
                    "extrusion direction), so this row sees the plate move in y but does not prove the band's lower edge")
    add("derived:carriage_plate_top_y", ["carriage_plate_origin_y"], "mm", plate_top_row)

    # Mirror side of the limb count, and the other dowels: the twin holds one number for each.
    def limbs_neg_row():
        rd = R["limbs_neg"]
        return _row("derived:limbs_per_cam_neg", d.limbs_strings.limbs_per_cam, rd.value, "", 0, rd.source, rd.kind,
                    "the twin has one limbs_per_cam for both cams; this is the -y side")
    add("derived:limbs_per_cam_neg", ["limbs_neg"], "", limbs_neg_row)

    def front_pin_d_row():
        rd = R["front_pin_d"]
        return _row("derived:front_pin_dowel_d", ps.dowel_d_mm, rd.value, "mm", SIZE_TOL, rd.source, rd.kind,
                    "the twin's single dowel diameter against the front carriage pin (carriage_statics N2)")
    add("derived:front_pin_dowel_d", ["front_pin_d"], "mm", front_pin_d_row)

    def crank_pin_d_row():
        rd = R["crank_pin_d"]
        return _row("derived:crank_pin_dowel_d", ps.dowel_d_mm, rd.value, "mm", SIZE_TOL, rd.source, rd.kind,
                    "the twin's single dowel diameter against the crank pin. No simulation uses dowel_d_mm for the crank pin; "
                    "the row is there so that a change of that pin in the CAD is seen")
    add("derived:crank_pin_dowel_d", ["crank_pin_d"], "mm", crank_pin_d_row)

    # The rear pin passes through the midarm rear bore: the bore must not be smaller than the pin. A bound.
    def midarm_bore_row():
        rd = R["midarm_rear_bore_d"]
        ok = ps.dowel_d_mm <= rd.value + SIZE_TOL
        return Row("derived:rear_pin_fits_midarm_bore", ps.dowel_d_mm, rd.value, "mm", "match" if ok else "drift", rd.source, rd.kind,
                   _delta(ps.dowel_d_mm, rd.value),
                   "bound: the twin's dowel diameter must not exceed the midarm bore the rear pin passes through "
                   f"(diametral clearance {round(rd.value - ps.dowel_d_mm, 4)} mm)")
    add("derived:rear_pin_fits_midarm_bore", ["midarm_rear_bore_d"], "mm", midarm_bore_row)

    # The rear pin axis cannot go further back than the centre of the rear slot's round end. A bound. The rear stop itself
    # (carriage.rear_stop_x_B) is compared with the PinPaths sketch line of the CAD-02 snapshot.
    def rear_stop_row():
        rd = R["rear_slot_rear_end_x"]
        ok = cg.rear_stop_x_B >= rd.value - LEN_TOL
        return Row("derived:rear_stop_within_rear_slot", cg.rear_stop_x_B, rd.value, "mm", "match" if ok else "drift", rd.source, rd.kind,
                   _delta(cg.rear_stop_x_B, rd.value),
                   "bound: the twin's rear stop must lie in front of the rear end of the CAD rear slot, or the pin cannot reach it "
                   f"(margin {round(cg.rear_stop_x_B - rd.value, 4)} mm). Full draw (rear pin x -180.8, quoted) is in front of the rear stop, "
                   "so it is covered by the same bound")
    add("derived:rear_stop_within_rear_slot", ["rear_slot_rear_end_x"], "mm", rear_stop_row)

    # No bolt in the CAD, but the nock tang has to enter the CAD groove of the nut. A bound.
    def nock_row():
        rd = R["bolt_groove_width"]
        ok = d.latch.bolt_nock_tang_width_mm <= rd.value + SIZE_TOL
        return Row("derived:nock_tang_fits_groove", d.latch.bolt_nock_tang_width_mm, rd.value, "mm", "match" if ok else "drift",
                   rd.source, rd.kind, _delta(d.latch.bolt_nock_tang_width_mm, rd.value),
                   "bound: the twin's bolt nock tang must not be wider than the CAD nut groove (CAD_CHANGES sec. 10: 2.5 mm flat tang "
                   "in the 3.0 mm groove). No simulation reads the tang width today")
    add("derived:nock_tang_fits_groove", ["bolt_groove_width"], "mm", nock_row)

    # The twin has one slot width; the CAD has two slots. The rear one is the field row, the front one is here.
    def front_width_row():
        rd = R["front_slot_width"]
        return _row("derived:front_slot_width", ps.slot_width_mm, rd.value, "mm", SIZE_TOL, rd.source, rd.kind,
                    "the twin's single slot_width_mm against the front slot (the field row uses the rear slot)")
    add("derived:front_slot_width", ["front_slot_width"], "mm", front_width_row)

    # Outer wall of the stow curve as stow_kinematics computes it, against the CAD wall.
    def outer_wall_row():
        r_out = round(math.hypot(sw.Rc_mm, ps.slider_flat_mm / 2.0) + ps.slider_across_flats_mm / 2.0 + ps.slot_wall_clearance_mm, 6)
        rd = R["front_curve_R_out"]
        return _row("derived:front_curve_outer_wall_R", r_out, rd.value, "mm", SIZE_TOL, rd.source, rd.kind,
                    "sqrt(Rc^2 + (flat/2)^2) + across_flats/2 + wall clearance (stow_kinematics exact widening) "
                    "with the twin's Rc, slider flat, across flats and clearance")
    add("derived:front_curve_outer_wall_R", ["front_curve_R_out"], "mm", outer_wall_row)

    def centre_z_row():
        rd = R["front_curve_centre"]
        return _row("derived:front_curve_centre_z", round(cg.zF - sw.Rc_mm, 6), rd.value[1], "mm", LEN_TOL, rd.source, rd.kind,
                    "stow_kinematics puts the arc centre at z = zF - Rc")
    add("derived:front_curve_centre_z", ["front_curve_centre"], "mm", centre_z_row)

    # The crank pin is a press fit in PlateArm: the bore it sits in must have the dowel's diameter.
    def bore_row():
        rd = R["crank_bore_d"]
        return _row("derived:crank_pin_bore_d", ps.dowel_d_mm, rd.value, "mm", SIZE_TOL, rd.source, rd.kind,
                    "the twin's dowel diameter against the PlateArm bore that holds the crank pin")
    add("derived:crank_pin_bore_d", ["crank_bore_d"], "mm", bore_row)

    # The hand cannot act farther from the pivot than the lever reaches. A bound, not a value for the grip radius.
    def grip_row():
        rd = R["lever_reach"]
        ok = lv.grip_radius_mm <= rd.value + LEN_TOL
        return Row("derived:grip_radius_within_lever_reach", lv.grip_radius_mm, rd.value, "mm", "match" if ok else "drift",
                   rd.source, rd.kind, _delta(lv.grip_radius_mm, rd.value),
                   "grip radius must not exceed the farthest point of the CAD lever from its pivot (upper bound; "
                   "the true grip point is not defined in the CAD, see lever.grip_radius_mm)")
    add("derived:grip_radius_within_lever_reach", ["lever_reach"], "mm", grip_row)

    # Grip radius on the ArmSpacer: the only cross-member at the lever tip (CAD-02). A bound, not a grip point.
    def armspacer_row():
        rd = R["grip_armspacer_range"]
        lo, hi = rd.value
        ok = lo - LEN_TOL <= lv.grip_radius_mm <= hi + LEN_TOL
        return Row("derived:grip_radius_on_armspacer", lv.grip_radius_mm, rd.value, "mm", "match" if ok else "drift", rd.source, rd.kind, None,
                   "bound: the hand closes on ArmSpacer-1, so the grip radius lies between its nearest and farthest point from the lever "
                   "pivot. Which point inside that range is an assumption (CAD-02 proposes the centroid, R 216.77)")
    add("derived:grip_radius_on_armspacer", ["grip_armspacer_range"], "mm", armspacer_row)

    # String seat: the twin's point (hx, zs - zR) in C must lie on the CAD hook channel axis (a seated string centre lies there).
    def seat_row():
        rd = R["string_seat_axis"]
        (ax, az), (bx, bz) = rd.value
        px, pz = cg.hx, cg.zs - cg.zR
        L2 = (bx - ax) ** 2 + (bz - az) ** 2
        t = ((px - ax) * (bx - ax) + (pz - az) * (bz - az)) / L2
        tc = min(1.0, max(0.0, t))
        dist = round(math.hypot(px - (ax + tc * (bx - ax)), pz - (az + tc * (bz - az))), 4)
        ok = dist <= LEN_TOL
        return Row("derived:string_seat_on_channel_axis", (round(px, 4), round(pz, 4)), rd.value, "mm", "match" if ok else "drift",
                   rd.source, rd.kind, dist,
                   f"bound: the twin's string seat C(hx, zs - zR) must lie on the CAD channel axis segment; distance {dist} mm "
                   f"(tolerance {LEN_TOL}), position along the axis t = {round(t, 4)} (0..1 inside the channel). Where along the channel "
                   "the string bears depends on the string angle; the CAD does not fix it (CAD-02)")
    add("derived:string_seat_on_channel_axis", ["string_seat_axis"], "mm", seat_row)

    # Trigger finger radius: must be on the blade's front edge as the merged snapshot gives it (no pad feature).
    def finger_row():
        rd = R["trigger_blade_R_range"]
        lo, hi = rd.value
        f = d.latch.trigger_finger_radius_mm
        ok = lo - LEN_TOL <= f <= hi + LEN_TOL
        return Row("derived:trigger_finger_on_blade", f, rd.value, "mm", "match" if ok else "drift", rd.source, rd.kind, None,
                   "bound: the twin's finger radius must be a point of the blade's front edge (nearest..farthest from the trigger pivot). "
                   "The pad position itself is not in the CAD")
    add("derived:trigger_finger_on_blade", ["trigger_blade_R_range"], "mm", finger_row)

    # Carriage plate thickness quoted from the translation sheet, kept against the twin's band width (was the plate_y_band field row).
    def plate_t_row():
        rd = R["carriage_plate_t"]
        b = ps.plate_y_band
        return _row("derived:carriage_plate_t_quoted", round(b[1] - b[0], 6), rd.value, "mm", LEN_TOL, rd.source, rd.kind,
                    "the twin's carriage plate band width against the quoted PlateSliderV3 thickness (the field row compares the band "
                    "with the CAD-02 faces)")
    add("derived:carriage_plate_t_quoted", ["carriage_plate_t"], "mm", plate_t_row)

    # -y side of the sliders: the twin has one out_bore_outer_y and one mid_bore_inner_y for both sides.
    def slider_neg_row():
        rd = R["asb_slider_y_mirror"]
        twin = (ps.out_bore_outer_y_mm, ps.mid_bore_inner_y_mm)
        cad = (rd.value[1], rd.value[4])
        return _row("derived:slider_ends_neg_y", twin, cad, "mm", LEN_TOL, rd.source, rd.kind,
                    "(2x2 rear-pin slider outer end, 4.3x0 inner end) on the -y side, mirrored; the twin uses the +y values for both sides")
    add("derived:slider_ends_neg_y", ["asb_slider_y_mirror"], "mm", slider_neg_row)
    return rows


def _string_rows(cad: CadSnapshot, R: dict[str, CadReading]) -> list[Row]:
    """Load primary string, +y half, in the handoff convention: the twin's zero against the CAD sketch (CAD-02).

    Twin side: draw_force's own geometry at the Load pose (CadSnapshot cam, hook pin, load pose), i.e. the string every
    draw-force number is built on (simulated). CAD side: the sketch segments. Drift rows, not explained, until STR-11 has
    run the CAD string.
    """
    rows: list[Row] = []
    try:
        import numpy as np
        from px2_twin.sims.draw_force.sim import _build_cam_polylines, _primary_wrap
        (p1, s1, t1), _ = _build_cam_polylines(cad.cam, step=0.025)
        pin_x = cad.load_pose.pin_x_B if cad.load_pose.pin_x_B is not None else -182.143
        w = _primary_wrap(p1, s1, t1, cad.hook_pin_y_B, cad.hook_pin_r_mm, np.array(cad.load_pose.axle_B, dtype=float),
                          cad.load_pose.phi_deg, pin_x)
        arc = cad.hook_pin_r_mm * math.acos(max(-1.0, min(1.0, -float(w["u"][1]))))
        twin_parts = (round(cad.hook_pin_y_B, 4), round(arc, 4), round(float(w["span"]), 4),
                      round(float(w["L"]) - cad.hook_pin_y_B - arc - float(w["span"]), 4))
        twin_half = round(float(w["L"]), 4)
        twin_cam_pt = (round(float(w["t"][0]), 4), round(float(w["t"][1]), 4))
    except Exception as exc:  # noqa: BLE001 - the twin side failing is reported, not hidden
        return [Row("derived:string_primary_half", None, None, "mm", "unread", f"twin side not computed: {type(exc).__name__}: {exc}")]
    tsrc = (f"twin: draw_force _primary_wrap at the Load pose with CadSnapshot {cad.version} (hook pin ({pin_x}, {cad.hook_pin_y_B}) "
            f"R {cad.hook_pin_r_mm}, track z {cad.cam.primary_track_z_B}), simulated")
    stay = "Drift, not explained: the twin's zero is the 2026-11-29 string; it stays red until STR-11 has run the CAD string. "
    why = ("CAD-02 (strings.Load.primary.vs_handoff_2026-11-29.what_changed): the kink arc centre moved from y 5.352 to 3.5236 (x unchanged), "
           "so the straight is 1.828 shorter, the span 0.688 longer and the cam wrap 0.520 shorter; z dropped 0.121 (the Load cam z error "
           "of cam_and_string_z)")
    specs = [
        ("derived:string_primary_half", ["cad_string_half"], lambda: (twin_half, R["cad_string_half"].value), LEN_TOL),
        ("derived:string_primary_parts", ["cad_string_parts"], lambda: (twin_parts, R["cad_string_parts"].value), LEN_TOL),
        ("derived:string_primary_kink_centre", ["cad_string_kink_centre"],
         lambda: ((round(pin_x, 4), round(cad.hook_pin_y_B, 4)), R["cad_string_kink_centre"].value), LEN_TOL),
        ("derived:string_primary_z", ["cad_string_z"], lambda: (round(cad.cam.primary_track_z_B, 4), R["cad_string_z"].value), LEN_TOL),
        ("derived:string_primary_cam_point", ["cad_string_cam_point"], lambda: (twin_cam_pt, R["cad_string_cam_point"].value), 0.05),
    ]
    for field, keys, get, tol in specs:
        un = _unread(field, None, "mm", keys, R)
        if un:
            rows.append(un)
            continue
        tv, cv = get()
        rd = R[keys[0]]
        extra = f" {STRING_ORDER}" if field.endswith("parts") else ""
        tol_note = (" Tolerance 0.05 mm: the twin's tangent point is found on a 0.025 mm cam polyline." if tol != LEN_TOL else "")
        rows.append(_row(field, tv, cv, "mm", tol, f"{rd.source} vs {tsrc}", rd.kind, f"{stay}{why}{extra}.{tol_note}"))
    return rows


# (name, reading A, reading B, index into B or None, note): two independent sources for the same CAD value.
_ENV_VS_CAD00 = "envelope snapshot (left) vs CAD-00 position record (right); not a twin value"
CROSS_CHECKS = (
    ("crank_R", "crank_R", "cad00_crank_R", None, _ENV_VS_CAD00),
    ("midarm_L", "midarm_L", "cad00_midarm_L", None, _ENV_VS_CAD00),
    ("alpha_stow", "alpha_stow", "cad00_alpha_stow", None, _ENV_VS_CAD00),
    ("rear_pin_stow_x", "stow_x_saved", "cad00_rear_pin_stow", 0, _ENV_VS_CAD00),
    ("lever_pivot", "lever_pivot", "cad00_lever_pivot", None, _ENV_VS_CAD00),
    ("front_curve_R", "front_curve_R", "front_curve_R_pin", None,
     "stow radius from the slot walls (left) vs distance of the CAD-00 front pin from the curve centre (right); not a twin value"),
    ("front_curve_arc", "front_curve_arc", "front_curve_arc_doc", None,
     "arc angle from the CAD-00 front pin (left) vs the change log (right); not a twin value"),
    ("carriage_dx", "carriage_dx", "front_pin_C", 0,
     "pin offset from the CAD-00 pins and slot heights (left) vs the change log's C(20, 11) (right); not a twin value"),
    ("crank_margin_stow", "crank_margin_cad", "crank_margin_doc", None,
     "crank margin at stow from the CAD dimensions and pins (left) vs the change log's 1.09 (right); not a twin value"),
    ("mirror:body_plates_y", "body_plates_y", "body_plates_y_mirror", None,
     "+y body plates (left) vs the -y plates mirrored (right): the twin has one t_mid, t_out, mid_outer_y, out_inner_y for both sides"),
    ("mirror:carriage_gap", "carriage_gap", "carriage_gap_mirror", None,
     "liner gap around the +y carriage plate (left) vs the -y one mirrored (right); not a twin value"),
    ("mirror:midarm_attach_offset", "midarm_attach_offset", "midarm_attach_offset_neg", None,
     "midarm rear bore minus rear pin, +y plate (left) vs -y plate (right); not a twin value"),
    ("mirror:lever_reach_tip", "lever_reach_tip", "lever_reach_tip_mirror", None,
     "+y lever plate PlateArm-1 (left) vs -y plate PlateArm_ M-1 (right): (reach from the pivot, tip x); not a twin value"),
    ("closer_rod_C", "closer_rod_C", "closer_rod_C_doc", None,
     "closer rod from the CAD-00 dowel components (left) vs the translation sheet's C(5.32, 11) (right); not a twin value"),
    # ---- CAD-02 as-built snapshot against the CAD-01 pack, the envelope and the quoted documents (CORE-09) ----
    ("pack:slider_y", "asb_slider_y", "pack_slider_y", None,
     "slider y faces, CAD-02 snapshot (left) vs CAD-01 pack mesh + Load transform (right): (2x2 rear y0, y1, 2x2 front y0, y1, 4.3x0 y0, y1)"),
    ("pack:carriage_plate_band", "asb_carriage_plate_band", "pack_carriage_plate_band", None,
     "PlateSliderV3-4 y faces, CAD-02 (left) vs CAD-01 pack mesh (right)"),
    ("pack:carriage_plate_band_mirror", "asb_carriage_plate_band_mirror", "pack_carriage_plate_band_mirror", None,
     "PlateSliderV3_M-2 y faces mirrored, CAD-02 (left) vs CAD-01 pack mesh (right)"),
    ("pack:nut_material", "nut_material", "pack_nut_material", None, "NutV2 material, CAD-02 (left) vs CAD-01 mass_properties (right)"),
    ("pack:sear_material", "sear_material", "pack_sear_material", None, "Sear material, CAD-02 (left) vs CAD-01 mass_properties (right)"),
    ("pack:limb_material", "asb_limb_material", "pack_limb_material", None, "limb material, CAD-02 (left) vs CAD-01 mass_properties (right)"),
    ("pack:limb_density", "limb_density", "pack_limb_density", None, "limb card density, CAD-02 card (left) vs CAD-01 mass_properties (right)"),
    ("pack:limb_width", "limb_width", "pack_limb_width", None, "limb width, CAD-02 sweep-profile dimensions (left) vs CAD-01 mesh extent (right)"),
    ("doc:slider_across_flats", "pack_slider_across_flats", "slider_across_flats", None,
     "slider across flats, CAD-01 mesh (left) vs the quoted 4.1 (right); not a twin value"),
    ("doc:carriage_plate_t", "asb_carriage_plate_t", "carriage_plate_t", None,
     "PlateSliderV3 thickness, CAD-02 (left) vs the quoted 1.9 (right); not a twin value"),
    ("doc:limb_width", "limb_width", "limb_width_doc", None, "limb width, CAD-02 (left) vs the quoted 25 (right); not a twin value"),
    ("doc:limb_thickness", "limb_thickness", "limb_thickness_doc", None, "limb thickness, CAD-02 (left) vs the quoted 5 (right)"),
    ("doc:limb_E", "limb_E", "limb_E_doc", None, "limb card E, CAD-02 (left) vs the quoted 40 GPa (right); both a card, assumed"),
    ("doc:string_seat_C", "string_seat_handoff_C", "string_seat_C", None,
     "handoff string seat as CAD-02 carries it (left) vs HANDOFF sec. 2 (right); not a twin value"),
    ("asb:nut_pivot", "nut_pivot", "asb_nut_pivot", None, "nut pivot, envelope landmark (left) vs CAD-02 nut_pivot (right)"),
    ("asb:post_pos", "post_pos", "asb_post_pos", None, "CableKnob-1, envelope bbox centre (left) vs CAD-02 cylinder axis (right)"),
    ("asb:post_neg", "post_neg", "asb_post_neg", None, "CableKnob-2, envelope bbox centre (left) vs CAD-02 cylinder axis (right)"),
    ("asb:post_loop_on_knob", "asb_post_pos", "asb_post_loop", None,
     "CableKnob-1 axis (left) vs the +y cable loop centre of LoadSecondaryString Sketch3 (right): the cable sits in the knob groove"),
    ("asb:lever_reach", "lever_reach", "asb_lever_reach", None, "PlateArm-1 farthest point, envelope (left) vs CAD-02 lever_grip (right)"),
    ("doc:rear_stop_x", "rear_stop_x", "rear_stop_x_doc", None,
     "rear stop: rear end of the PinPaths rear line, CAD-02 sketch read (left) vs the quoted -183.52 (right: change log sec. 2, "
     "echoed by the envelope export, which computed alpha at the rear stop with it); not a twin value"),
    ("asb:rear_stop_x_slot", "rear_stop_x", "asb_rear_stop_x_slot", None,
     "rear stop: PinPaths sketch line (left) vs CAD-02's pin_paths.rear.x_from, derived from the OutPlateV2 rear slot end cap + 1.45 "
     "(right); not a twin value"),
    ("asb:rear_stop_x_local", "rear_stop_x", "asb_rear_stop_x_local", None,
     "rear stop: master sketch PinPaths-SliderBody_SlotMaster (left) vs the second sketch PinPathsLocal (right); not a twin value"),
    ("asb:rear_path_z", "rear_slot_z", "asb_rear_path_z", None,
     "rear-pin path z: centre line of the mid plate's rear slot, envelope (left) vs the PinPaths rear line, CAD-02 (right); not a twin value"),
    ("mirror:slider_y", "asb_slider_y", "asb_slider_y_mirror", None,
     "+y sliders (left) vs -y sliders mirrored (right), CAD-02; not a twin value"),
    ("mirror:carriage_plate_band", "asb_carriage_plate_band", "asb_carriage_plate_band_mirror", None,
     "+y carriage plate (left) vs -y plate mirrored (right), CAD-02"),
) + tuple(
    (f"slots:{_pl}", f"slots:{MID_PLATE}", f"slots:{_pl}", None,
     f"slots of {MID_PLATE} (left, the plate the twin's field rows are read from) vs {_pl} (right), both from the envelope: "
     f"{SLOT_ORDER}. The twin has one value of each for all four plates; not a twin value")
    for _pl in SLOT_PLATES[1:]
)
# Cross-checks between two reads of the same export share its frame: sizes and positions agree to the printed digits.
_SAME_EXPORT = tuple(f"slots:{_pl}" for _pl in SLOT_PLATES[1:])


def _cross_check_rows(R: dict[str, CadReading]) -> list[Row]:
    """CAD against CAD: two independent sources of the same value must agree.

    Here ``twin`` holds the first source and ``cad`` the second. A disagreement is a drift:
    one of the two is wrong, or the CAD changed between them.
    """
    rows = []
    for name, a_key, b_key, idx, note in CROSS_CHECKS:
        field = f"cad_crosscheck:{name}"
        un = _unread(field, None, "", [a_key, b_key], R, note)
        if un:
            rows.append(un)
            continue
        a, b = R[a_key], R[b_key]
        bv = b.value[idx] if idx is not None else b.value
        tol = max(ANG_TOL if a.unit == "deg" else (SIZE_TOL if name in _SAME_EXPORT else LEN_TOL), a.tol or 0.0, b.tol or 0.0)
        status = "match" if _close(a.value, bv, tol) else "drift"
        rows.append(Row(field, a.value, bv, a.unit, status, f"{a.source} vs {b.source}",
                        "/".join(sorted({a.kind, b.kind})), _delta(a.value, bv), note))
    field = "cad_crosscheck:asb:midarm_levels"
    note = ("midarm rear-bore bands from the envelope (left: +y, -y) must be face levels CAD-02 lists for PlateMidarmV2-2 and "
            "PlateMidarmV2_M-1 (right); the slider_beam input t_midarm / midarm_gap_half rests on them")
    un = _unread(field, None, "mm", ["midarm_pos_band", "midarm_neg_band", "asb_midarm_levels"], R, note)
    if un:
        rows.append(un)
    else:
        pos, neg, lv = R["midarm_pos_band"].value, R["midarm_neg_band"].value, R["asb_midarm_levels"].value
        ok = all(any(abs(y - q) <= SIZE_TOL for q in lv[0]) for y in pos) and all(any(abs(y - q) <= SIZE_TOL for q in lv[1]) for y in neg)
        rows.append(Row(field, (tuple(pos), tuple(neg)), lv, "mm", "match" if ok else "drift",
                        f"{R['midarm_pos_band'].source} vs {R['asb_midarm_levels'].source}", "snapshot", None, note))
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
        tv = tuple(round(float(v), 4) for v in twin)
        un = _unread(f"cad_snapshot:{name}", tv, "mm", [key], R, f"CadSnapshot {cad.version}")
        if un:
            rows.append(un)
            continue
        rd = R[key]
        rows.append(_row(f"cad_snapshot:{name}", tv, rd.value, "mm", LEN_TOL, rd.source, rd.kind, f"CadSnapshot {cad.version}"))
    return rows


# --------------------------------------------------------------------------------------
# Snapshot freshness
# --------------------------------------------------------------------------------------

def newer_unread_snapshots(snapshot_dir: Path | None = None, classification: Path | None = None) -> list[str]:
    """Snapshot files not classified in classification.json "snapshots" (CAD-02 and later passes).

    Raises ClassificationError if the classification file is missing or malformed."""
    known = load_classification(classification)[0]
    sdir = Path(snapshot_dir) if snapshot_dir else SNAPSHOTS_DIR
    return sorted(p.name for p in sdir.glob("*.json") if p.name not in known)


def unclassified_exports(exports_dir: Path | None = None, classification: Path | None = None) -> list[str]:
    """Entries of data/cad_exports/ not classified in classification.json "exports" (a new CAD export pack, say).

    Raises ClassificationError if the classification file is missing or malformed, even when the folder is absent."""
    known = load_classification(classification)[1]
    edir = Path(exports_dir) if exports_dir else EXPORTS_DIR
    if not edir.exists():
        return []
    return sorted(p.name for p in edir.iterdir() if p.name not in known and not p.name.startswith("."))


def summarize(rows: list[Row]) -> dict[str, int]:
    out: dict[str, int] = {}
    for r in rows:
        out[r.status] = out.get(r.status, 0) + 1
    return out
