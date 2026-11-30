"""Scene geometry for the PX2 latch visuals. Everything drawn comes from files in the repo:

  parts          generator (px2_twin.sims.latch_contact.trigger_v3) run on a spec's parameters, split into
                 7075 bodies and hardened steel (blade inserts, dowels, lock pin)
  today's parts  CAD snapshot 2026-11-29_baseline (NutV2 / Sear / Trigger outlines)
  carriage       CAD snapshot slider outline, closer-rod bushing, rear bushing (C frame, origin = rear pin)
  midarm         2026-11-30_trigger_zone_envelope.json: midarm plate sections, posed by the lever linkage
  plates         same export: SliderBody_MidPlateV2 section (static), TriggerSpringSupport

Placement convention (= px2_twin latch_contact._place_b): a part at sim angle a is its rest outline (B) turned by -a
about its pivot.
"""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

STEEL_KEYS = ("nut_blade", "trigger_blade", "nose_dowel", "tail_dowel", "lock_pin")
PART_OF = {"nut_body": "nut", "nut_blade": "nut", "sear_cheek": "sear", "sear_centre": "sear", "nose_dowel": "sear",
           "tail_dowel": "sear", "lock_pin": "sear", "trigger_body": "trigger", "trigger_blade": "trigger"}


def _xy(g) -> list[np.ndarray]:
    gs = getattr(g, "geoms", [g])
    return [np.asarray(q.exterior.coords) for q in gs if not q.is_empty]


@lru_cache(maxsize=4)
def v3_layers(spec_file: str = "trigger_v3_spec_B.json") -> dict[str, list[np.ndarray]]:
    """Nominal v3 parts at rest in B, split by material. Bodies have the steel parts cut out."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G
    spec = json.loads((ROOT / "data/cad_snapshots" / spec_file).read_text(encoding="utf-8"))
    p = {**G.DEFAULTS, **spec["parameters"]}
    L = G.derive(p)
    lc = load_snapshot().latch
    nut, _ = G._nut(p, L, lc.nut_poly_rel)
    G._sear(p, L)
    trig, _ = G._trigger(p, L, lc.trigger_poly_rel, L["_sear_no_tail_dowel"])
    from shapely.geometry import Point
    nose, tail = L["_dowels"]
    lock = None
    if p.get("sear_lock_pin"):
        lock = Point(*L["_sear_lock_pin"]).buffer(p["sear_lock_pin"]["d"] / 2.0, 32)
    steel_sear = [g for g in (nose, tail, lock) if g is not None]
    out = {
        "nut_body": _xy(nut.difference(L["_nut_blade"])),
        "nut_blade": _xy(L["_nut_blade"]),
        "sear_cheek": _xy(L["_sear_cheek"].difference(nose.buffer(0))),
        "sear_centre": _xy(L["_sear_centre"]),
        "nose_dowel": _xy(nose), "tail_dowel": _xy(tail),
        "lock_pin": _xy(lock) if lock is not None else [],
        "trigger_body": _xy(trig.difference(L["_trig_blade"])),
        "trigger_blade": _xy(L["_trig_blade"]),
    }
    out["_pivots"] = {"nut": np.asarray(L["N"]), "sear": np.asarray(L["S"]), "trigger": np.asarray(L["T"])}
    return out


@lru_cache(maxsize=1)
def cad_latch():
    from px2_twin.core.cad_import import load_snapshot
    return load_snapshot().latch


def rot(pts: np.ndarray, piv, deg: float) -> np.ndarray:
    a = math.radians(-deg)
    c, s = math.cos(a), math.sin(a)
    r = np.asarray(pts, float) - piv
    return np.column_stack([piv[0] + r[:, 0] * c - r[:, 1] * s, piv[1] + r[:, 0] * s + r[:, 1] * c])


def place_layers(layers: dict, pivots: dict, ang: dict) -> dict[str, list[np.ndarray]]:
    """Layer outlines placed at the frame angles. `pivots` = the run's resolved pivots (as-built), so a perturbed
    run draws its nominal-shaped parts on its own pivots."""
    out = {}
    for k, rings in layers.items():
        if k.startswith("_"):
            continue
        part = PART_OF[k]
        shift = np.asarray(pivots[part]) - layers["_pivots"][part]
        out[k] = [rot(r + shift, pivots[part], ang[part]) for r in rings]
    return out


def carriage(rear_pin) -> dict[str, np.ndarray]:
    """Slider outline, closer-rod bushing and rear bushing in B (the carriage only translates: both tracks are
    horizontal; rear_curve disabled in the preset)."""
    c = cad_latch()
    rp = np.asarray(rear_pin, float)
    closer_pin = np.asarray(c.step_pin_upper_C, float)          # closer rod in C (closer_offset 0, rod at the step pin)
    return {"slider": rp + np.asarray(c.slider_poly_C, float),
            "closer_bushing": rp + closer_pin + np.asarray(c.bush_upper_plate_C, float),
            "rear_bushing": rp + np.asarray(c.bush_lower_track_C, float),
            "closer_pin": rp + closer_pin, "rear_pin": rp}


@lru_cache(maxsize=1)
def envelope() -> dict:
    return json.loads((ROOT / "data/cad_snapshots/2026-11-30_trigger_zone_envelope.json").read_text(encoding="utf-8"))


def _polys(section) -> list[np.ndarray]:
    return [np.asarray(s["exterior"], float) for s in section or []]


@lru_cache(maxsize=1)
def _midarm_slabs():
    env = envelope()
    out = []
    for m in env["midarm_plates"]:
        pins = {h["which"]: np.array(h["centre_B_xz"]) for h in m["pin_holes"]}
        C0, S0 = pins["crank pin"], pins["slider (rear) pin"]
        holes = [np.asarray(h, float) for sl in m["y_slabs"] for s in sl["section_B"] for h in s.get("holes", s.get("interiors", []))]
        for sl in m["y_slabs"]:
            out.append({"name": m["name"], "y": (sl["y0"], sl["y1"]), "rings": _polys(sl["section_B"]), "C0": C0, "S0": S0})
    return out


def midarm(rear_pin_x: float) -> list[dict]:
    """Midarm plate sections posed for a rear-pin x (lever linkage, same model as docs/trigger_v2/envelope_check)."""
    env = envelope()
    lk = env["linkage"]
    P = np.asarray(lk["lever_pivot_P_B"], float)
    R = env["source_dims"]["crank_R"]["value_mm"]
    L = env["source_dims"]["midarm_L"]["value_mm"]
    d = rear_pin_x - P[0]
    a = math.acos(max(-1.0, min(1.0, (R * R + d * d - L * L) / (2 * R * d))))
    C = P + R * np.array([math.cos(a), -math.sin(a)])
    S = np.array([rear_pin_x, lk["rear_pin_z_B"]])
    out = []
    for s in _midarm_slabs():
        th0 = math.atan2(*(s["S0"] - s["C0"])[::-1])
        th = math.atan2(*(S - C)[::-1])
        dth = th - th0
        c_, s_ = math.cos(dth), math.sin(dth)
        rings = []
        for r in s["rings"]:
            q = r - s["C0"]
            rings.append(np.column_stack([C[0] + q[:, 0] * c_ - q[:, 1] * s_, C[1] + q[:, 0] * s_ + q[:, 1] * c_]))
        out.append({"name": s["name"], "y": s["y"], "rings": rings})
    return out


@lru_cache(maxsize=1)
def statics() -> dict[str, list[np.ndarray]]:
    """Static neighbours used as background: one MidPlateV2 layer (the frame plate) and TriggerSpringSupport."""
    env = envelope()
    out = {}
    for nb in env["neighbours"]:
        nm = nb["name"]
        if nm.startswith("SliderBody_MidPlateV2-1") or nm.startswith("TriggerSpringSupport"):
            rings = []
            for sl in nb.get("y_slabs", []):
                rings += _polys(sl.get("section_B") or sl.get("section_B_clipped"))
            out[nm] = rings
    return out


def real_edges(rings, box=None, tol=1e-3):
    """Segments of clipped sections that are not on the export's clip box (those edges aren't geometry)."""
    box = box or envelope().get("trigger_box_B")
    if isinstance(box, dict) and "clip_used_for_silhouettes" in box:
        box = box["clip_used_for_silhouettes"]
    if isinstance(box, dict):
        x0, x1 = box.get("x", box.get("x_B"))
        z0, z1 = box.get("z", box.get("z_B"))
    else:
        (x0, x1), (z0, z1) = box
    segs = []
    for r in rings:
        rr = np.vstack([r, r[:1]])
        for a, b in zip(rr[:-1], rr[1:]):
            on = ((abs(a[0] - b[0]) < tol and min(abs(a[0] - x0), abs(a[0] - x1)) < tol) or
                  (abs(a[1] - b[1]) < tol and min(abs(a[1] - z0), abs(a[1] - z1)) < tol))
            if not on:
                segs.append((a, b))
    return segs


def string_r() -> float:
    from px2_twin.core.cad_import import load_snapshot
    return float(load_snapshot().hook_pin_r_mm)
