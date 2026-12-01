"""Layer data for the latch panel: the trigger group as 2.5D stacks along y (VIS-07).

Builds ``px2_twin/web/data/latch_layers.json`` from files only, nothing drawn by hand:

* ``cad`` view, the parts as they are in the CAD today:
    - nut, sear and both trigger halves from the per-face outlines of the merged CAD-02 snapshot
      (``data/cad_snapshots/2026-12-01_asbuilt.json``, key ``latch_polygons.parts.*``): every planar y face with
      its level, normal, area and loops, and the y bands of ``stack.bands``. A band's outline is the face named
      by the band. Faces inside a band (counterbore floors) become voids, derived from the face and the bands.
    - the pivot screws and the two screws that join the trigger halves, from the side faces of the trigger-zone
      envelope export (``2026-11-30_trigger_zone_envelope.json``, key ``neighbours``).
    - pose: the saved Load pose of the CAD (nut and sear are free to turn there; not a solved latched pose).
* ``spec`` view, the released v3 spec that is not built yet (``trigger_v3_spec_B.json``): the per-plate polygons
  are regenerated with ``px2_twin.sims.latch_contact.trigger_v3`` and the spec parameters (the union of the
  plates reproduces the spec file's profiles, checked in the test), y ranges from the spec's ``handoff`` text.
  Pose: latched, all parts at sim angle 0.

For each view the contacts between parts are found from the outlines (nearest approach of every pair of
y-overlapping layers of two different parts), so the panel can say which layer carries which contact.

    python -m px2_twin.web.latch_layers            # rebuild the JSON
    python -m px2_twin.web.latch_layers --check    # exit 1 if the committed JSON is stale
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, unary_union

REPO = Path(__file__).resolve().parents[2]
SNAP = REPO / "data" / "cad_snapshots"
ASBUILT = SNAP / "2026-12-01_asbuilt.json"
ENVELOPE = SNAP / "2026-11-30_trigger_zone_envelope.json"
SPEC = SNAP / "trigger_v3_spec_B.json"
OUT = Path(__file__).resolve().parent / "data" / "latch_layers.json"

ARC_STEP_DEG = 1.5          # tessellation of CAD arcs and circles for drawing (chord error < 0.0009 mm at R 10)
ROUND = 4                   # decimals of a mm in the JSON
CONTACT_GAP_MM = 0.25       # display threshold: a nearest approach below this is called a contact in the panel
LATCH_PARTS = {             # CAD part -> group (parts of one group are not checked against each other)
    "NutV2-1": "nut",
    "Sear-1": "sear",
    "TriggerLeft-1": "trigger",
    "TriggerRight-1": "trigger",
}
PIN_ROLES = {               # envelope fastener -> what it is in the trigger group (identified by position below)
    "M3x35-23-1": "pin",
    "M3x35-23-2": "pin",
    "M3x35-23-3": "pin",
    "M3x6-1": "pin",
    "M3x4-1": "pin",
}


# ------------------------------------------------------------------ geometry helpers
def _r(v: float) -> float:
    return round(float(v), ROUND)


def _arc_pts(c, r, p0, p1, ccw: bool) -> list[tuple[float, float]]:
    a0 = math.atan2(p0[1] - c[1], p0[0] - c[0])
    a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    if ccw:
        while a1 <= a0:
            a1 += 2 * math.pi
    else:
        while a1 >= a0:
            a1 -= 2 * math.pi
    n = max(2, int(math.ceil(abs(a1 - a0) / math.radians(ARC_STEP_DEG))))
    return [(c[0] + r * math.cos(a0 + (a1 - a0) * k / n), c[1] + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def _circle_pts(c, r) -> list[tuple[float, float]]:
    n = int(360 / ARC_STEP_DEG)
    return [(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _seg_pts(s: dict) -> list[tuple[float, float]]:
    t = s["type"]
    if t == "line":
        return [tuple(s["p0"]), tuple(s["p1"])]
    if t == "arc":
        return _arc_pts(s["c"], s["r"], s["p0"], s["p1"], bool(s["ccw"]))
    if t == "circle":
        return _circle_pts(s["c"], s["r"])
    if t == "polyline":
        return [tuple(p) for p in s["pts"]]
    raise ValueError(f"unknown segment type {t}")


def _chain(segments: list[dict]) -> list[tuple[float, float]]:
    """Closed ring from a loop of segments. Segments are chained end to start; a segment whose stored direction
    runs the other way is reversed (the CAD loops are not all oriented)."""
    if len(segments) == 1 and segments[0]["type"] == "circle":
        return _circle_pts(segments[0]["c"], segments[0]["r"])
    pieces = [_seg_pts(s) for s in segments]
    ring = list(pieces[0])
    rest = pieces[1:]
    while rest:
        end = np.array(ring[-1])
        best, best_d, rev = 0, 1e9, False
        for i, pc in enumerate(rest):
            d0 = float(np.linalg.norm(np.array(pc[0]) - end))
            d1 = float(np.linalg.norm(np.array(pc[-1]) - end))
            if d0 < best_d:
                best, best_d, rev = i, d0, False
            if d1 < best_d:
                best, best_d, rev = i, d1, True
        pc = rest.pop(best)
        pc = pc[::-1] if rev else pc
        ring.extend(pc[1:] if best_d < 1e-2 else pc)   # keep both ends across a loose spline joint (as build_cad02.chain)
    if np.linalg.norm(np.array(ring[0]) - np.array(ring[-1])) < 1e-6:
        ring = ring[:-1]
    return ring


def _poly_from_loops(loops: list[dict]) -> Polygon:
    outer = [lo for lo in loops if lo.get("outer")]
    inner = [lo for lo in loops if not lo.get("outer")]
    if len(outer) != 1:
        raise ValueError(f"expected one outer loop, got {len(outer)}")
    shell = Polygon(_chain(outer[0]["segments"])).buffer(0)
    holes = [Polygon(_chain(lo["segments"])).buffer(0) for lo in inner]
    return shell.difference(unary_union(holes)) if holes else shell


def _rings(g) -> list[dict]:
    """Polygon(s) -> [{outer: [[x,z]...], holes: [[[x,z]...], ...]}] for the panel."""
    geoms = list(g.geoms) if hasattr(g, "geoms") else [g]
    out = []
    for p in geoms:
        if p.is_empty:
            continue
        out.append({"outer": [[_r(x), _r(z)] for x, z in list(p.exterior.coords)[:-1]],
                    "holes": [[[_r(x), _r(z)] for x, z in list(h.coords)[:-1]] for h in p.interiors]})
    return out


def _extent(g) -> dict:
    x0, z0, x1, z1 = g.bounds
    return {"x": [_r(x0), _r(x1)], "z": [_r(z0), _r(z1)]}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def _rel(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


# ------------------------------------------------------------------ CAD view
def _band_face(part: dict, band: dict) -> dict:
    """The y face a band names in its `outline` text ('... face(s) at y +-3.4 ...'), inside the band's range."""
    m = re.search(r"faces? at y ([+\-]*)\s*([\d.]+)", band["outline"])
    if not m:
        raise ValueError(f"band outline names no face: {band['outline']!r}")
    sign, val = m.group(1), float(m.group(2))
    lo, hi = sorted((band["y_from"], band["y_to"]))
    cands = [f for f in part["layers"] if abs(abs(f["y"]) - val) < 1e-6 and lo - 1e-6 <= f["y"] <= hi + 1e-6]
    if sign == "-":
        cands = [f for f in cands if f["y"] <= 0]
    elif sign == "+":
        cands = [f for f in cands if f["y"] >= 0]
    if not cands:
        raise ValueError(f"no face at y {sign}{val} in band {lo}..{hi}")
    return cands[0]


def _cad_latch_part(name: str, part: dict) -> tuple[list[dict], list[dict], list[dict]]:
    """Slabs, voids and faces of one latch part from the CAD-02 snapshot."""
    group = LATCH_PARTS[name]
    faces, slabs, voids = [], [], []
    face_poly = {}
    for f in part["layers"]:
        g = _poly_from_loops(f["loops"])
        face_poly[f["y"]] = g
        faces.append({
            "id": f"{name}@y{f['y']:+.2f}", "part": name, "y": _r(f["y"]) + 0.0, "outward_normal_y": f["outward_normal_y"],
            "area_mm2_exact": f["face_area_mm2_net_of_holes_all_faces_at_this_y"],
            "area_mm2_drawn": _r(g.area), "lowest_z_B": f["lowest_z_B"],
            "extent": _extent(g), "rings": _rings(g),
            "source": f"{_rel(ASBUILT)}: latch_polygons.parts.{name}.layers[y={f['y']}]", "provenance": "CAD",
        })
    band_levels = set()
    for i, b in enumerate(part["stack"]["bands"]):
        lo, hi = sorted((b["y_from"], b["y_to"]))
        band_levels.update((round(lo, 4), round(hi, 4)))
        f = _band_face(part, b)
        g = face_poly[f["y"]]
        removed = b["outline"].strip().upper().startswith("REMOVED")
        entry = {
            "id": f"{name}#band{i}", "part": name, "group": group, "kind": "void" if removed else "plate",
            "label": f"{name} {'removed ' if removed else ''}y {lo:+.2f}..{hi:+.2f}",
            "y_from": _r(lo), "y_to": _r(hi), "thickness": _r(hi - lo),
            "outline_face_y": f["y"] + 0.0, "outline": b["outline"],
            "extent": _extent(g), "area_mm2": _r(g.area), "rings": _rings(g),
            "source": f"{_rel(ASBUILT)}: latch_polygons.parts.{name}.stack.bands[{i}] -> layers[y={f['y']}]",
            "provenance": part["stack"].get("provenance", "CAD"),
        }
        if "exception" in b:
            entry["exception"] = b["exception"]
        (voids if removed else slabs).append(entry)
    # faces strictly inside a band: pocket floors (counterbores). The void runs from the floor along the face's
    # outward normal to the far end of the outermost band that holds the pocket centre.
    for f in part["layers"]:
        if round(f["y"], 4) + 0.0 in band_levels:
            continue
        outer = [lo for lo in f["loops"] if lo.get("outer")]
        disc = Polygon(_chain(outer[0]["segments"])).buffer(0)
        c = disc.centroid
        n = f["outward_normal_y"]
        ends = [s["y_from"] if n < 0 else s["y_to"] for s in slabs if Polygon(s["rings"][0]["outer"]).buffer(1e-3).contains(c)]
        far = min(ends) if n < 0 else max(ends)
        lo, hi = sorted((f["y"], far))
        voids.append({
            "id": f"{name}#pocket@y{f['y']:+.2f}", "part": name, "group": group, "kind": "void",
            "label": f"{name} pocket y {lo:+.2f}..{hi:+.2f}", "y_from": _r(lo), "y_to": _r(hi), "thickness": _r(hi - lo),
            "outline_face_y": f["y"] + 0.0,
            "outline": f"outer loop of the pocket floor at y {f['y']:+.2f}; depth to the outer face of the band that holds it",
            "extent": _extent(disc), "area_mm2": _r(disc.area), "rings": _rings(disc),
            "source": f"{_rel(ASBUILT)}: latch_polygons.parts.{name}.layers[y={f['y']}] (floor) + stack.bands (depth)",
            "provenance": "derived from CAD faces",
        })
    return slabs, voids, faces


def _local_cuts(name: str, part: dict) -> list[dict]:
    out = []
    st = part["stack"]
    if "spot_face" in st:
        sf = st["spot_face"]
        yb = sf.get("y_band_this_half")
        out.append({"part": name, "what": "spot face d4.2, 1.0 deep (Cut-Extrude3), no y face", "y_band": yb,
                    "at_B": sf["floor_centre_B_xz"], "r": sf["cylinder"]["r"],
                    "source": f"{_rel(ASBUILT)}: latch_polygons.parts.{name}.stack.spot_face", "provenance": "CAD"})
    if "blind_hole" in st:
        bh = st["blind_hole"]
        out.append({"part": name, "what": "blind hole d1.6, 2.5 deep (Cut-Extrude1), no y face", "y_band": bh["y_band"],
                    "at_B": bh["mouth_centre_B_xz"], "r": bh["r"], "box_B": bh["box_B"],
                    "source": f"{_rel(ASBUILT)}: latch_polygons.parts.{name}.stack.blind_hole", "provenance": "CAD"})
    return out


def _fastener_sections(nb: dict) -> list[tuple[float, float, Polygon, str]]:
    """Slabs of a turned fastener from its y faces: the section over [a, b] is the largest outer loop among the
    faces at a facing -y and the faces at b facing +y (both bound material inside [a, b])."""
    faces = nb["side_faces_B"]
    levels = sorted({round(f["level_mm"], 4) for f in faces})
    out = []
    for a, b in zip(levels[:-1], levels[1:]):
        cands = []
        for f in faces:
            lv = round(f["level_mm"], 4)
            if (lv == a and f["normal_sign"] < 0) or (lv == b and f["normal_sign"] > 0):
                outer = [lo for lo in f["loops"] if lo.get("outer")]
                if outer:
                    cands.append((Polygon(_chain(outer[0]["segments"])).buffer(0), lv))
        if not cands and out:
            cands = [(out[-1][2], out[-1][3])]
        if not cands:
            continue
        g, lv = max(cands, key=lambda t: t[0].area)
        out.append((a, b, g, lv))
    return out


def _cad_pins(env: dict, parts: dict[str, dict]) -> list[dict]:
    pivots = {LATCH_PARTS[n]: tuple(p["pivot_B"]) for n, p in parts.items()}
    out = []
    for nb in env["neighbours"]:
        if nb["name"] not in PIN_ROLES:
            continue
        secs = _fastener_sections(nb)
        c = unary_union([s[2] for s in secs]).centroid
        where = "joins the trigger halves"
        for grp, pv in pivots.items():
            if math.hypot(c.x - pv[0], c.y - pv[1]) < 0.05:
                where = f"{grp} pivot"
        for k, (a, b, g, lv) in enumerate(secs):
            out.append({
                "id": f"{nb['name']}#s{k}", "part": nb["name"], "group": f"pin:{nb['name']}", "kind": "pin",
                "label": f"{nb['name']} ({where}) y {a:+.2f}..{b:+.2f}",
                "y_from": _r(a), "y_to": _r(b), "thickness": _r(b - a), "outline_face_y": lv,
                "outline": f"largest outer loop of the faces bounding y {a:+.2f}..{b:+.2f} (d {2 * math.sqrt(g.area / math.pi):.2f})",
                "role": where, "centre_B": [_r(c.x), _r(c.y)],
                "extent": _extent(g), "area_mm2": _r(g.area), "rings": _rings(g),
                "source": f"{_rel(ENVELOPE)}: neighbours[{nb['name']}].side_faces_B", "provenance": "CAD",
            })
    return out


def build_cad() -> dict:
    snap = json.loads(ASBUILT.read_text(encoding="utf-8"))
    env = json.loads(ENVELOPE.read_text(encoding="utf-8"))
    parts = snap["latch_polygons"]["parts"]
    layers, faces, cuts = [], [], []
    part_meta = []
    for name, p in parts.items():
        s, v, f = _cad_latch_part(name, p)
        layers += s + v
        faces += f
        cuts += _local_cuts(name, p)
        part_meta.append({"part": name, "group": LATCH_PARTS[name], "role": p["role"], "pivot_B": p["pivot_B"],
                          "y_levels": p["y_levels"], "stack_source": p["stack"].get("source", "")})
    layers += _cad_pins(env, parts)
    return {
        "label": "CAD as built (PX2.SLDASM, merged CAD-02 snapshot)",
        "pose": "saved Load pose of the CAD. Nut and sear turn freely in the CAD: this is not a solved latched pose.",
        "status": "CAD geometry, nominal; nothing measured",
        "sources": {"snapshot": {"file": _rel(ASBUILT), "sha256_16": _sha(ASBUILT)},
                    "envelope": {"file": _rel(ENVELOPE), "sha256_16": _sha(ENVELOPE)}},
        "parts": part_meta, "layers": layers, "faces": faces, "local_cuts": cuts,
        "missing_vs_spec": "The CAD has no sear cheeks (Sear-1 is one 10.5 mm plate), no hardened inserts and no sear dowels: those exist only in the v3 spec (switch the source).",
        "snapshot_contact_check": snap.get("nut_sear_contact", {}).get("min_gap_mm_in_saved_pose"),
    }


# ------------------------------------------------------------------ spec view
def _spec_layer(lid, part, group, kind, label, y0, y1, g, outline, source, prov="spec (generated)", **extra) -> dict:
    return {"id": lid, "part": part, "group": group, "kind": kind, "label": label, "y_from": _r(y0), "y_to": _r(y1),
            "thickness": _r(y1 - y0), "outline": outline, "extent": _extent(g), "area_mm2": _r(g.area),
            "rings": _rings(g), "source": source, "provenance": prov, **extra}


def build_spec() -> dict:
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as tv

    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    snap = json.loads(ASBUILT.read_text(encoding="utf-8"))
    p = {**tv.DEFAULTS, **spec["parameters"]}
    lc = load_snapshot().latch
    L = tv.derive(p)
    nut, _ = tv._nut(p, L, lc.nut_poly_rel)
    sear_full, _, _ = tv._sear(p, L)
    trig, _ = tv._trigger(p, L, lc.trigger_poly_rel, L["_sear_no_tail_dowel"])
    h = spec["handoff"]
    src = f"{_rel(SPEC)} (regenerated by {spec['generator']})"
    gen = "generated outline"
    N, S, T = (tuple(L[k]) for k in ("N", "S", "T"))
    bore = lambda c: Point(*c).buffer(1.5, 64)  # Ø3 H7 pivot bore, spec text 'Ø3 H7 reamed in nut, sear and trigger'
    nut_blade = L["_nut_blade"]
    trig_blade = L["_trig_blade"]
    nose, tail = L["_dowels"]
    lock = Point(*L["_sear_lock_pin"]).buffer(p["sear_lock_pin"]["d"] / 2, 64)
    nt = h["nut"]["thickness"]                                     # 6.6
    layers = [
        _spec_layer("nut#body", "Nut", "nut", "plate", f"Nut 7075 y {-nt/2:+.2f}..{+nt/2:+.2f}", -nt / 2, nt / 2,
                    nut.difference(nut_blade).difference(bore(N)), "nut outline minus the insert pocket and the Ø3 bore",
                    src + ": handoff.nut.thickness 6.6"),
        _spec_layer("nut#insert", "Nut catch insert", "nut", "insert", f"Nut catch insert SK5 y {-nt/2:+.2f}..{+nt/2:+.2f}",
                    -nt / 2, nt / 2, nut_blade, h["nut"]["catch_insert"]["insert"], src + ": handoff.nut.catch_insert (0.65 x 3.05 x 6.6)"),
    ]
    # sear: centre 7.0 (y +-3.45), cheeks 1.75 (|y| 3.55..5.30), from the handoff text
    m = re.search(r"centre ([\d.]+) \(y \+-([\d.]+)\) \+ two cheeks ([\d.]+) \(\|y\| ([\d.]+)\.\.([\d.]+)\)", h["sear"]["plates"])
    if not m:
        raise ValueError("sear plate text changed: " + h["sear"]["plates"])
    c_half, k_in, k_out = float(m.group(2)), float(m.group(4)), float(m.group(5))
    c_stated = float(m.group(1))
    c_note = "" if abs(c_stated - 2 * c_half) < 1e-6 else (
        f"spec text says centre {c_stated:g} thick and y +-{c_half:g}; +-{c_half:g} is {2 * c_half:g}. Drawn with the y range; "
        f"the {c_stated - 2 * c_half:.2f} mm difference is a question for TRIG")
    centre = L["_sear_centre"].difference(bore(S)).difference(Point(*L["_sear_lock_pin"]).buffer(0.75, 64))
    cheek = L["_sear_cheek"].difference(bore(S)).difference(nose).difference(Point(*L["_sear_lock_pin"]).buffer(0.75, 64))
    centre = centre.difference(tail)
    layers += [
        _spec_layer("sear#centre", "Sear centre plate", "sear", "plate", f"Sear centre plate y {-c_half:+.2f}..{c_half:+.2f}",
                    -c_half, c_half, centre, "centre plate: boss, tail arm, tail-dowel seat, lock lobe", src + ": handoff.sear.plates",
                    stated_thickness=c_stated, note=c_note),
        _spec_layer("sear#cheek-", "Sear cheek -y", "sear", "plate", f"Sear cheek y {-k_out:+.2f}..{-k_in:+.2f}",
                    -k_out, -k_in, cheek, "cheek: boss, nose arm with the cross-dowel hole, lock lobe", src + ": handoff.sear.plates"),
        _spec_layer("sear#cheek+", "Sear cheek +y", "sear", "plate", f"Sear cheek y {k_in:+.2f}..{k_out:+.2f}",
                    k_in, k_out, cheek, "cheek: boss, nose arm with the cross-dowel hole, lock lobe", src + ": handoff.sear.plates"),
    ]

    def _len(txt):  # 'ISO 8734 Ø3x10 ...' -> (3.0, 10.0)
        mm = re.search(r"Ø([\d.]+)x([\d.]+)", txt)
        return float(mm.group(1)), float(mm.group(2))

    for lid, name, g, txt, key in [("sear#nose", "Sear nose dowel", nose, h["sear"]["nose_dowel"], "nose_dowel"),
                                   ("sear#tail", "Sear tail dowel", tail, h["sear"]["tail_dowel"], "tail_dowel"),
                                   ("sear#lock", "Sear lock pin", lock, h["sear"]["lock_pin"]["part"], "lock_pin.part")]:
        d, ln = _len(txt)
        layers.append(_spec_layer(lid, name, "sear", "dowel", f"{name} Ø{d:g}x{ln:g} y {-ln/2:+.2f}..{ln/2:+.2f}", -ln / 2, ln / 2, g,
                                  txt, src + f": handoff.sear.{key}", prov="spec; y range assumed centred on y 0 (the spec gives the length only)"))
    # trigger: halves with the 3.75 step kept (spec text); the generated outline is the whole part; the lobe band
    # is the generated outline clipped to the CAD lobe face (y 5.25) because the spec keeps the step without
    # drawing it.
    lobe_cad = _poly_from_loops([lo for f in snap["latch_polygons"]["parts"]["TriggerLeft-1"]["layers"] if abs(f["y"] - 5.25) < 1e-6 for lo in f["loops"]])
    lobe_cad = Polygon(lobe_cad.exterior)  # outline only, holes come from the spec bore
    tbody = trig.difference(trig_blade).difference(bore(T))
    lobe = tbody.intersection(lobe_cad)
    for side, sgn in (("Right", -1), ("Left", 1)):
        layers.append(_spec_layer(f"trig{side}#y0", f"Trigger{side}", "trigger", "plate",
                                  f"Trigger{side} y {min(0, sgn*3.75):+.2f}..{max(0, sgn*3.75):+.2f}", min(0, sgn * 3.75), max(0, sgn * 3.75), tbody,
                                  "generated trigger outline (whole part, finger blade included)", src + ": handoff.trigger.outline"))
        layers.append(_spec_layer(f"trig{side}#lobe", f"Trigger{side}", "trigger", "plate",
                                  f"Trigger{side} lobe y {min(sgn*3.75, sgn*5.25):+.2f}..{max(sgn*3.75, sgn*5.25):+.2f}",
                                  min(sgn * 3.75, sgn * 5.25), max(sgn * 3.75, sgn * 5.25), lobe,
                                  "generated outline clipped to the CAD upper-lobe face (y 5.25): the spec keeps the 5.25/3.75 step, it does not redraw the lobe",
                                  src + " + " + _rel(ASBUILT) + ": TriggerLeft-1.layers[y=5.25]", prov="derived (spec outline x CAD lobe face)"))
    bw = re.search(r"≥ ?([\d.]+) wide", json.dumps(h, ensure_ascii=False))
    bw = 6.5 if bw is None else float(bw.group(1))
    layers.append(_spec_layer("trig#insert", "Trigger blade insert", "trigger", "insert",
                              f"Trigger blade insert SK5 y {-bw/2:+.2f}..{bw/2:+.2f}", -bw / 2, bw / 2, trig_blade,
                              h["trigger"]["blade_insert"]["insert"], src + ": handoff.trigger.blade_insert",
                              prov="spec; width = the spec minimum 6.5 (handoff: '≥ 6.5 wide, centred on y 0')"))
    # pivot pins: Ø3 h6, position from the spec; the spec gives no length, so the y range is the CAD pivot screw's
    env = json.loads(ENVELOPE.read_text(encoding="utf-8"))
    shank = {}
    for nb in env["neighbours"]:
        if nb["name"].startswith("M3x35"):
            yr = nb["y_range_B"]
            shank = {"y": yr, "src": f"{_rel(ENVELOPE)}: neighbours[{nb['name']}].y_range_B"}
            break
    for grp, c in (("nut", N), ("sear", S), ("trigger", T)):
        layers.append(_spec_layer(f"pin#{grp}", f"{grp} pivot pin", f"pin:{grp}", "pin", f"{grp} pivot pin Ø3 h6 y {shank['y'][0]:+.2f}..{shank['y'][1]:+.2f}",
                                  shank["y"][0], shank["y"][1], Point(*c).buffer(1.5, 64), "Ø3 h6 hardened ground pin held in the plates",
                                  src + ": handoff.pivots_B; y range from " + shank["src"],
                                  prov="spec position; y range assumed = CAD pivot screw (the spec gives no pin length)"))
    return {
        "label": "v3 spec, released Gate 4 but not built (trigger_v3_spec_B)",
        "pose": "latched, every part at sim angle 0 (the pose the spec is drawn in)",
        "status": "spec geometry; not in the CAD; independent review 05 blocked v3 release (v3.1 pending)",
        "sources": {"spec": {"file": _rel(SPEC), "sha256_16": _sha(SPEC)},
                    "snapshot": {"file": _rel(ASBUILT), "sha256_16": _sha(ASBUILT)}},
        "parts": [{"part": k, "pivot_B": [_r(v[0]), _r(v[1])]} for k, v in (("nut", N), ("sear", S), ("trigger", T))],
        "layers": layers, "faces": [], "local_cuts": [],
        "spec_contact_points_B": {"nut_sear": h["nut"]["catch_insert"]["face_contact_point_B"],
                                  "sear_trigger": h["trigger"]["blade_insert"]["face_contact_point_B"]},
        "not_in_spec": "The CAD NutV2 has a 3.0 mm slot through the head (|y| < 1.5); the spec text does not say whether the 6.6 mm nut keeps it, so it is not drawn here.",
    }


# ------------------------------------------------------------------ contacts
def _intervals_minus(base: tuple[float, float], cuts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    out = [base]
    for c0, c1 in cuts:
        nxt = []
        for a, b in out:
            if c1 <= a or c0 >= b:
                nxt.append((a, b))
                continue
            if c0 > a:
                nxt.append((a, c0))
            if c1 < b:
                nxt.append((c1, b))
        out = nxt
    return [(a, b) for a, b in out if b - a > 1e-6]


def _penetration(pa, pb) -> float:
    """Deepest vertex of one outline inside the other (0 when they do not overlap)."""
    best = 0.0
    for p, q in ((pa, pb), (pb, pa)):
        rings = [p.exterior, *p.interiors] if hasattr(p, "exterior") else [r for g in p.geoms for r in (g.exterior, *g.interiors)]
        for ring in rings:
            for x, z in ring.coords:
                pt = Point(x, z)
                if q.contains(pt):
                    best = max(best, float(q.boundary.distance(pt)))
    return best


def find_contacts(view: dict) -> list[dict]:
    """Which layer carries which contact.

    * part contact: nearest approach of every pair of y-overlapping solid layers of two different parts (pins
      excluded). The y width is the overlap of the two layers minus the voids of either part that hold the point.
    * pivot bearing: a pin section and a part layer that has a hole round the pin centre. The y width is the
      overlap minus the voids of the part that hold the pin centre (a screw head in its counterbore bears nowhere).
    """
    solid = [l for l in view["layers"] if l["kind"] != "void"]
    voids = [l for l in view["layers"] if l["kind"] == "void"]
    polys = {l["id"]: unary_union([Polygon(r["outer"], r["holes"]).buffer(0) for r in l["rings"]]) for l in view["layers"]}

    def void_cuts(parts, pt):
        vs = [v for v in voids if v["part"] in parts and polys[v["id"]].buffer(0.05).contains(pt)]
        return [(v["y_from"], v["y_to"]) for v in vs], [v["id"] for v in vs]

    pairs = []
    for i, a in enumerate(solid):
        for b in solid[i + 1:]:
            ga, gb = a["group"], b["group"]
            if ga == gb or (ga.startswith("pin:") and gb.startswith("pin:")):
                continue
            y0, y1 = max(a["y_from"], b["y_from"]), min(a["y_to"], b["y_to"])
            if y1 - y0 <= 1e-6:
                continue
            pa, pb = polys[a["id"]], polys[b["id"]]
            is_pin = ga.startswith("pin:") or gb.startswith("pin:")
            if is_pin:
                pin, part = (a, b) if ga.startswith("pin:") else (b, a)
                c = polys[pin["id"]].centroid
                pp = polys[part["id"]]
                shells = unary_union([Polygon(g.exterior) for g in (pp.geoms if hasattr(pp, "geoms") else [pp])])
                if pp.contains(c) or not shells.contains(c):
                    continue                                            # the pin is not in a bore of this layer
                cuts, cut_ids = void_cuts((part["part"],), c)
                iv = _intervals_minus((y0, y1), cuts)
                if not iv:
                    continue
                bore_r = float(pp.boundary.distance(c))
                pin_r = math.sqrt(polys[pin["id"]].area / math.pi)
                pairs.append({
                    "a": part["id"], "b": pin["id"], "groups": sorted([ga, gb]), "kind": "pivot bearing",
                    "pin_role": pin.get("role", pin["part"]), "centre_B": [_r(c.x), _r(c.y)],
                    "bore_r_mm": _r(bore_r), "pin_r_mm": _r(pin_r), "radial_clearance_mm": _r(bore_r - pin_r),
                    "note": "negative clearance = thread engagement in a tapped hole (the CAD draws the tap-drill bore)" if bore_r < pin_r - 1e-3 else "",
                    "y_intervals": [[_r(p), _r(q)] for p, q in iv], "y_width_mm": _r(sum(q - p for p, q in iv)),
                    "voids_cut": cut_ids,
                })
                continue
            gap = float(pa.distance(pb))
            if gap > 2.0:
                continue
            inter = float(pa.intersection(pb).area)
            qa, qb = nearest_points(pa.boundary, pb.boundary) if inter > 1e-9 else nearest_points(pa, pb)
            mid = Point((qa.x + qb.x) / 2, (qa.y + qb.y) / 2)
            cuts, cut_ids = void_cuts((a["part"], b["part"]), mid)
            iv = _intervals_minus((y0, y1), cuts)
            pairs.append({
                "a": a["id"], "b": b["id"], "groups": sorted([ga, gb]), "kind": "part contact",
                "gap_mm": _r(gap), "overlap_area_mm2": _r(inter), "penetration_mm": _r(_penetration(pa, pb)) if inter > 1e-9 else 0.0,
                "point_a_B": [_r(qa.x), _r(qa.y)], "point_b_B": [_r(qb.x), _r(qb.y)],
                "y_intervals": [[_r(p), _r(q)] for p, q in iv], "y_width_mm": _r(sum(q - p for p, q in iv)),
                "voids_cut": cut_ids, "contact": gap <= CONTACT_GAP_MM,
            })
    return pairs


def summarise_contacts(pairs: list[dict]) -> list[dict]:
    """One line per group pair: the nearest layer pairs (within 0.01 mm of the least gap) and their joint y width."""
    by = {}
    for p in pairs:
        if p["kind"] != "part contact":
            continue
        by.setdefault(tuple(p["groups"]), []).append(p)
    out = []
    for key, ps in sorted(by.items()):
        gmin = min(p["gap_mm"] for p in ps)
        near = [p for p in ps if p["gap_mm"] <= gmin + 0.01]
        ivs = sorted({tuple(i) for p in near for i in p["y_intervals"]})
        merged = []
        for a, b in ivs:
            if merged and a <= merged[-1][1] + 1e-6:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        out.append({"groups": list(key), "least_gap_mm": gmin, "contact": gmin <= CONTACT_GAP_MM,
                    "overlap_area_mm2": max(p["overlap_area_mm2"] for p in near),
                    "penetration_mm": max(p["penetration_mm"] for p in near),
                    "carried_by": [[p["a"], p["b"]] for p in near], "point_B": near[0]["point_a_B"],
                    "y_intervals": merged, "y_width_mm": _r(sum(b - a for a, b in merged)),
                    "provenance": "derived from the outlines in this view's pose"})
    return out


def build() -> dict:
    views = {"cad": build_cad(), "spec": build_spec()}
    for v in views.values():
        v["contacts"] = find_contacts(v)
        v["contact_summary"] = summarise_contacts(v["contacts"])
    return {
        "version": "VIS-07",
        "generated_by": "python -m px2_twin.web.latch_layers",
        "frame": "B (mm): x forward, y lateral (+y = LeftCam side), z up. Outlines are (x, z).",
        "contact_gap_display_threshold_mm": CONTACT_GAP_MM,
        "provenance_note": "Geometry only: CAD = read from the CAD, spec = the released spec file, derived = computed from those. Nothing simulated, nothing measured.",
        "views": views,
    }


def dumps(d: dict) -> str:
    return json.dumps(d, indent=None, separators=(",", ":"), ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if the committed JSON differs from a fresh build")
    a = ap.parse_args(argv)
    txt = dumps(build())
    if a.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == txt
        print("latch_layers.json is " + ("up to date" if ok else "STALE: rerun python -m px2_twin.web.latch_layers"))
        return 0 if ok else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(txt, encoding="utf-8")
    print(f"wrote {OUT} ({len(txt) / 1024:.0f} kB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
