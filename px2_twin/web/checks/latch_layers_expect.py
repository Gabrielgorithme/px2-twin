"""What the latch layer view must state, computed from latch_layers.json alone (VIS-07, audit #3).

The render checks compare the page against these values; nothing here reads the page. Each function names the
statement of the view it stands for:

- which contacts are drawn for a set of visible layers, where their marker sits (B x, z), the y intervals and width
  the visible carriers give, the least gap, and the layers named as carrying them (side view, both label lines;
  stack view, label and bar);
- the thickness of every layer (y_to - y_from), the y boundaries of the ruler, the z grid labels;
- the table rows, the contact and bearing lists, the notes.

Number formats follow the page: ``Number.prototype.toFixed`` (exact binary value, ties away from zero) and the
page's signed format (+ / U+2212). The texts are built from the JSON fields, not copied from the page.
"""

from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal

MINUS = "−"
EN_DASH = "–"


def to_fixed(v: float, d: int) -> str:
    """JavaScript ``v.toFixed(d)``."""
    q = Decimal(abs(v)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return ("-" if v < 0 else "") + f"{q:.{d}f}"


def signed(v: float, d: int = 2) -> str:
    """The page's fmt(): '+5.25', '−3.40' (U+2212)."""
    return ("+" if v >= 0 else MINUS) + to_fixed(abs(v), d)


def js_num(v) -> str:
    """JavaScript String(number) for the plain values the JSON holds."""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return repr(v) if isinstance(v, float) else str(v)


def merge(iv):
    out: list[list[float]] = []
    for a, b in sorted(([a, b] for a, b in iv), key=lambda p: p[0]):
        if out and a <= out[-1][1] + 1e-6:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def visible_ids(view, hidden=(), solo=None, show_voids=True):
    if solo:
        return [solo]
    return [l["id"] for l in view["layers"] if l["id"] not in set(hidden) and (show_voids or l["kind"] != "void")]


def visible_contact(view, c, vis):
    """The part of contact summary ``c`` that the visible layers carry: carrier pairs, merged y intervals of those
    pairs (contacts[] per pair), width, least gap and the point of the pair with the least gap."""
    vis = set(vis)
    carried = [p for p in c["carried_by"] if p[0] in vis and p[1] in vis]
    pairs = [p for p in view["contacts"] if p["kind"] == "part contact" and any(p["a"] == a and p["b"] == b for a, b in carried)]
    iv = merge([i for p in pairs for i in p["y_intervals"]]) if pairs else []
    width = 0.0
    for a, b in iv:
        width += b - a
    best = None
    for p in pairs:
        best = best if (best is not None and best["gap_mm"] <= p["gap_mm"]) else p
    return {"carried": carried, "iv": iv, "width": width,
            "gap": best["gap_mm"] if best else c["least_gap_mm"],
            "point": best["point_a_B"] if best else c["point_B"],
            "full": len(carried) == len(c["carried_by"])}


def carrier_names(view, ids) -> str:
    """'Sear-1 y −5.25..+5.25 + ...': the part and y range of each carrying layer, contiguous bands of a part merged."""
    by_id = {l["id"]: l for l in view["layers"]}
    by_part: dict[str, list] = {}
    for i in dict.fromkeys(ids):
        l = by_id.get(i)
        if l is None:
            continue
        by_part.setdefault(l["part"], []).append([l["y_from"], l["y_to"]])
    return " + ".join(f"{part} y " + ", ".join(f"{signed(a)}..{signed(b)}" for a, b in merge(iv)) for part, iv in by_part.items())


def contacts(view, vis):
    """Every contact the view must draw for the visible layers ``vis``, with what it must say."""
    out = []
    for c in view["contact_summary"]:
        vc = visible_contact(view, c, vis)
        if not vc["carried"]:
            continue
        name = EN_DASH.join(c["groups"])
        ys = ", ".join(f"{signed(a)}..{signed(b)}" for a, b in vc["iv"])
        w = to_fixed(vc["width"], 2)
        wtxt = f"{w} mm" if vc["full"] else f"{w} of {to_fixed(c['y_width_mm'], 2)} mm; other carriers hidden"
        out.append({
            "name": "-".join(c["groups"]),
            "contact": bool(c["contact"]),
            "point_B": vc["point"],
            "iv": vc["iv"],
            "side_line1": f"{name}: y {ys} ({wtxt}), gap {to_fixed(vc['gap'], 3)}",
            "side_line2": f"{carrier_names(view, [a for a, _ in vc['carried']])}  ×  {carrier_names(view, [b for _, b in vc['carried']])}",
            "stack_label": f"{name} {w} mm" if vc["full"] else f"{name} {w} of {to_fixed(c['y_width_mm'], 2)} mm",
        })
    return out


def absent_contacts(view, vis):
    drawn = {c["name"] for c in contacts(view, vis)}
    return [c for c in view["contact_summary"] if "-".join(c["groups"]) not in drawn]


def bearing_centres(view, vis):
    """Pin centres (B x, z) that bear in a visible layer pair: the side view marks each with a cross."""
    vis = set(vis)
    out = []
    for b in view["contacts"]:
        if b["kind"] == "pivot bearing" and b["a"] in vis and b["b"] in vis:
            p = tuple(b["centre_B"])
            if p not in out:
                out.append(p)
    return out


def thickness(layer) -> str:
    return to_fixed(layer["y_to"] - layer["y_from"], 2)


def ruler_values(view, vis):
    vis = set(vis)
    ys = sorted({round(v, 3) + 0.0 for l in view["layers"] if l["id"] in vis for v in (l["y_from"], l["y_to"])})
    return [to_fixed(y, 2) for y in ys]


def z_grid(s0: float, s1: float):
    """z values of the stack grid lines (every 10 mm inside the framed z range) and their labels."""
    import math
    z = math.ceil(s0 / 10) * 10
    out = []
    while z <= s1:
        out.append((z, f"z{z}"))
        z += 10
    return out


def table_rows(view, vis, hidden=()):
    """One row per layer, in JSON order: the cells of the layer table as the page must show them."""
    vis, hidden = set(vis), set(hidden)
    rows = []
    for l in view["layers"]:
        rows.append({
            "id": l["id"],
            "label": l["label"],
            "kind": l["kind"],
            "cells": [signed(l["y_from"]), signed(l["y_to"]), thickness(l), to_fixed(l["extent"]["z"][0], 2),
                      to_fixed(l["extent"]["z"][1], 2), to_fixed(l["area_mm2"], 1)],
            "provenance": l["provenance"],
            "checked": l["id"] not in hidden,
            "off": l["id"] not in vis,
        })
    return rows


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def contact_list_items(view):
    """The 'Which layer carries which contact' list."""
    label = {l["id"]: l["label"] for l in view["layers"]}
    out = []
    for c in view["contact_summary"]:
        by = "; ".join(f"{label.get(a, a)} × {label.get(b, b)}" for a, b in c["carried_by"])
        ys = ", ".join(f"{signed(a)}..{signed(b)}" for a, b in c["y_intervals"])
        ov = (f", outlines overlap {js_num(c['overlap_area_mm2'])} mm² ({js_num(c['penetration_mm'])} mm deep)"
              if c["overlap_area_mm2"] > 0 else "")
        out.append(norm(f"{' – '.join(c['groups'])} at B({to_fixed(c['point_B'][0], 2)}, {to_fixed(c['point_B'][1], 2)}): "
                        f"carried by {by}; y {ys} = {to_fixed(c['y_width_mm'], 2)} mm; least gap {to_fixed(c['least_gap_mm'], 3)} mm{ov} "
                        f"({c['provenance']})"))
    return out


def bearing_list_items(view):
    """The 'Pivot and screw bearings' list: y length of each pin in each layer."""
    label = {l["id"]: l["label"] for l in view["layers"]}
    out = []
    for b in view["contacts"]:
        if b["kind"] != "pivot bearing":
            continue
        ys = ", ".join(f"{signed(a)}..{signed(c)}" for a, c in b["y_intervals"])
        cut = f" (minus {', '.join(b['voids_cut'])})" if b["voids_cut"] else ""
        rc = 0.0 if abs(b["radial_clearance_mm"]) < 5e-4 else b["radial_clearance_mm"]
        note = f" — {b['note']}" if b.get("note") else ""
        out.append(norm(f"{b['pin_role']}: {label.get(b['b'], b['b'])} in {label.get(b['a'], b['a'])}: y {ys} = "
                        f"{to_fixed(b['y_width_mm'], 2)} mm{cut}, radial clearance {to_fixed(rc, 3)} mm{note}"))
    return out


def note_items(view, provenance_note):
    out = [view[k] for k in ("missing_vs_spec", "not_in_spec") if view.get(k)]
    out += [f"⚠ {l['label']}: {l['note']}" for l in view["layers"] if l.get("note")]
    out += [f"{c['part']}: {c['what']}, y {'..'.join(signed(y) for y in c['y_band'])} at B({', '.join(to_fixed(x, 2) for x in c['at_B'])})"
            for c in view["local_cuts"]]
    out.append(provenance_note)
    return [norm(t) for t in out]
