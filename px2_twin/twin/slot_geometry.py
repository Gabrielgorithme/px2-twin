"""TWIN-MEAS: the carriage slots of the body plates as the CAD cuts them, for the workstation's 2D sections.

The carriage close-up (``web/3d/ws/mech.js`` CarriageSection) and the linkage section drew the slots as straight bands
from the preset's slot width. The body plates are not straight there: the front slot turns down the stow curve
(walls R 14.9 / R 19.166 about B(-15.2097, 0)) and the MidPlates carry the closer branch the closer rod runs in while
the carriage tilts (TWIN-COCK). The 3D view shows those cuts (the plate meshes) and runs the pins and cushions along
them. This module gives the 2D sections the same cuts, each as a centreline polyline in frame B (x, z), mm, a width and
round ends: the slot is the centreline swept by a disc of half the width (what a cutter of that diameter cuts), so a
canvas stroke of the polyline with round caps draws exactly the slot.

Sources (``from CAD``), nothing tuned:
- ``data/cad_snapshots/2026-12-01_asbuilt_2.json`` ``slots_all_plates`` (MidPlate, the plate with every cut): rear
  slot cap centres and width, front slot rear cap centre and width, stow-curve centre, wall radii and end cap, closer
  branch end cap;
- ``data/cad_snapshots/2026-12-01_asbuilt.json`` ``pin_paths`` (the SolidWorks PinPaths sketch): the pins' paths, used
  for the closer branch (the closer rod's locus with the rear pin on its path and the front pin on the stow arc) and
  as the reference of the deviation check (``tools/twin_motion_check.py`` ``slot_paths`` holds the same numbers);
- the carriage pins in its frame C (rear pin origin): the design's ``carriage.dx``, ``zF - zR`` and ``closer_rod_C``.

The rear slot here is the 12-01 read (width 4.2). CAD-C (12-03) widened it to 6.2 for the D5 rear pin; the close-up
draws that one from the mesh read (``twin/slider_outlines_<mesh>.json`` ``slots.rear_mid``) when it has it, as before.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
SNAP_SLOTS = REPO / "data" / "cad_snapshots" / "2026-12-01_asbuilt_2.json"
SNAP_PATHS = REPO / "data" / "cad_snapshots" / "2026-12-01_asbuilt.json"
PLATE = "SliderBody_MidPlateV2-1"
ARC_STEP_DEG = 1.0  # polyline step on the stow curve: chord sag R (1 - cos 0.5 deg) = 0.0006 mm at R 17.033
LOCUS_N = 400  # closer-branch samples over the stow arc (chord sag below 0.001 mm, checked in the test)


def _closer_locus(front_c: tuple[float, float], closer_c: tuple[float, float], rear_z: float,
                  arc_c: tuple[float, float], arc_r: float, arc_deg: float, n: int = LOCUS_N) -> list[list[float]]:
    """Closer rod (x, z) with the rear pin on its straight path (z = rear_z) and the front pin on the stow arc,
    in the order of forward travel (the carriage tilting down). Same construction as tools/twin_motion_check.py."""
    pitch = math.hypot(*front_c)
    out = []
    for i in range(n + 1):
        ph = math.radians(arc_deg * i / n)
        fx, fz = arc_c[0] + arc_r * math.sin(ph), arc_c[1] + arc_r * math.cos(ph)
        h = fz - rear_z
        rx = fx - math.sqrt(pitch * pitch - h * h)
        th = math.atan2(h, fx - rx) - math.atan2(front_c[1], front_c[0])
        c, s = math.cos(th), math.sin(th)
        out.append([rx + closer_c[0] * c - closer_c[1] * s, rear_z + closer_c[0] * s + closer_c[1] * c])
    return out


def _r(p: list[float]) -> list[float]:
    return [round(float(p[0]), 4), round(float(p[1]), 4)]


def carriage_slots(carriage: Any) -> dict[str, Any] | None:
    """The MidPlate's slot cuts as centrelines (frame B x, z), or None when the CAD reads are missing.

    ``carriage``: the design's carriage block (``dx``, ``zR``, ``zF``, ``closer_rod_C``), a model or a dict."""
    if not (SNAP_SLOTS.exists() and SNAP_PATHS.exists()):
        return None
    cg = carriage if isinstance(carriage, dict) else carriage.model_dump()
    sp = json.loads(SNAP_SLOTS.read_text(encoding="utf-8"))["slots_all_plates"]["plates"][PLATE]
    pp = json.loads(SNAP_PATHS.read_text(encoding="utf-8"))["pin_paths"]
    rs, fs, sc = sp["rear_slot"], sp["front_slot"], sp["stow_curve"]
    (cx, cz), (r_in, r_out) = sc["centre_B_xz"], sc["wall_radii_mm"]
    r_mid, hw_arc = (r_in + r_out) / 2.0, (r_out - r_in) / 2.0
    cap = sc["end_cap"][0]["c"]
    a_end = math.degrees(math.atan2(cap[0] - cx, cap[1] - cz))  # clockwise from the top
    n_arc = max(2, int(math.ceil(a_end / ARC_STEP_DEG)))
    arc = [[cx + r_mid * math.sin(math.radians(a_end * k / n_arc)), cz + r_mid * math.cos(math.radians(a_end * k / n_arc))]
           for k in range(n_arc + 1)]
    fa = pp["front"]["arc"]
    front_c = (float(cg["dx"]), float(cg["zF"]) - float(cg["zR"]))
    closer_c = tuple(float(v) for v in cg["closer_rod_C"])
    loc = _closer_locus(front_c, closer_c, float(pp["rear"]["z"]), tuple(fa["c"]), float(fa["r"]),
                        float(fa["sweep_deg"]))
    cb = sp["closer_branch_end_cap"][0]
    slots = [
        {"id": "rear", "pin": "rear", "centreline_B_xz": [_r([x, rs["z"]]) for x in rs["end_arc_centres_x"]],
         "width_mm": rs["width_mm"], "source": "rear_slot: end-arc centres, width"},
        {"id": "front", "pin": "front", "centreline_B_xz": [_r([fs["rear_end_arc_centre_x"][0], fs["z"]]), _r([cx, fs["z"]])],
         "width_mm": fs["width_mm"], "ends": ["round", "open"],
         "source": "front_slot: rear end-arc centre, width; forward end where the stow curve starts (its centre x)"},
        {"id": "stow_curve", "pin": "front", "centreline_B_xz": [_r(p) for p in arc], "width_mm": round(2 * hw_arc, 4),
         "ends": ["open", "round"],
         "source": f"stow_curve: walls R {r_in} / R {r_out} about ({cx}, {cz}) -> centreline R {r_mid:.4f}, from the top "
                   f"clockwise to the end cap at ({cap[0]}, {cap[1]}) ({a_end:.3f} deg)"},
        {"id": "closer_branch", "pin": "closer", "centreline_B_xz": [_r(p) for p in loc] + [_r(cb["c"])],
         "width_mm": round(2 * cb["r"], 4), "ends": ["open", "round"],
         "source": "closer branch: the closer rod's locus (rear pin on its path, front pin on the stow arc; pin_paths "
                   f"and the carriage's closer_rod_C), then the branch end cap at ({cb['c'][0]}, {cb['c'][1]}) R {cb['r']}"},
    ]
    return {"plate": PLATE, "frame": "B (x, z), mm; the section plane of the plates",
            "slots": slots,
            "draw": "each slot = its centreline swept by a disc of width/2 (stroke with round caps); 'open' ends join "
                    "the next cut",
            "source": "data/cad_snapshots/2026-12-01_asbuilt_2.json slots_all_plates (MidPlate) and "
                      "2026-12-01_asbuilt.json pin_paths; px2_twin/twin/slot_geometry.py",
            "provenance": "from CAD",
            "note": "12-01 read. CAD-C (12-03) widened the rear slot to 6.2 for the D5 rear pin: the close-up draws the "
                    "as-built rear slot from the mesh read (slider_outlines slots.rear_mid) when it has it"}


def polyline_distance(P: list[list[float]], p: tuple[float, float]) -> float:
    """Distance from point p to polyline P."""
    best = math.inf
    for (x0, z0), (x1, z1) in zip(P[:-1], P[1:]):
        ux, uz = x1 - x0, z1 - z0
        L2 = ux * ux + uz * uz
        t = 0.0 if L2 <= 0 else min(1.0, max(0.0, ((p[0] - x0) * ux + (p[1] - z0) * uz) / L2))
        best = min(best, math.hypot(x0 + t * ux - p[0], z0 + t * uz - p[1]))
    return best
