"""R13 envelope check, time-coupled: the midarm plates (posed by the lever linkage at each latch-sim frame's rear-pin
position) and the static neighbours vs the trigger_v3 parts at that frame's angles, per y layer.
Run from DigitalTwin/:  python docs/trigger_v2/envelope_check.py [preset]
Source geometry: data/cad_snapshots/2026-11-30_trigger_zone_envelope.json (tooling agent, read-only CAD export)."""
import json, math, sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely import affinity
from shapely.ops import unary_union
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.latch_contact import trigger_v3 as G

ENV = json.loads((ROOT / "data/cad_snapshots/2026-11-30_trigger_zone_envelope.json").read_text())
LK = ENV["linkage"]
P = np.array(LK["lever_pivot_P_B"]); R = ENV["source_dims"]["crank_R"]["value_mm"]; L = ENV["source_dims"]["midarm_L"]["value_mm"]
# today's trigger group (replaced by the new parts) is not a neighbour; the rear-pin dowel moves with the carriage
SKIP = ("M3x4-1", "M3x6-1", "3x33 Dowel")


def crank_pin(xs):
    d = xs - P[0]
    a = math.acos((R * R + d * d - L * L) / (2 * R * d))
    return P + R * np.array([math.cos(a), -math.sin(a)])


def poly_from(ext):
    out = []
    for g in ext:
        p = Polygon(g["exterior"], g.get("holes", g.get("interiors", [])))
        out.append(p.buffer(0))
    return unary_union(out)


# midarm slabs at the saved pose + saved pin positions
mid = []
for m in ENV["midarm_plates"]:
    pins = {h["which"]: np.array(h["centre_B_xz"]) for h in m["pin_holes"] if "pin" in h["which"] and "not" not in h["which"]}
    C0 = pins["crank pin"]; S0 = pins["slider (rear) pin"]
    for sl in m["y_slabs"]:
        mid.append({"name": m["name"], "y": (sl["y0"], sl["y1"]), "geom": poly_from(sl["section_B"]), "C0": C0, "S0": S0})


def pose_midarm(xs):
    C = crank_pin(xs); S = np.array([xs, LK["rear_pin_z_B"]])
    out = []
    for s in mid:
        th0 = math.atan2(*(s["S0"] - s["C0"])[::-1]); th = math.atan2(*(S - C)[::-1])
        g = affinity.rotate(s["geom"], math.degrees(th - th0), origin=tuple(s["C0"]))
        g = affinity.translate(g, *(C - s["C0"]))
        out.append({**s, "posed": g})
    return out


def y_overlap(a, b):
    return min(a[1], b[1]) - max(a[0], b[0]) > 1e-6


SIDE = json.loads((ROOT / "data/cad_snapshots/2026-11-30_latch_parts_side_faces_B.json").read_text())["parts"]
TRIG_POSE_DEG = 3.0   # saved CAD pose of TriggerLeft/Right vs the twin outline: best fit 3.0 deg CCW about the pivot


def _face(part, y):
    t = [f for f in SIDE[part] if abs(f["y"] - y) < 1e-6][0]["tris"]
    g = unary_union([Polygon(t[i:i + 3]).buffer(1e-6) for i in range(0, len(t), 3) if Polygon(t[i:i + 3]).area > 1e-9]).buffer(0)
    return Polygon(max(getattr(g, "geoms", [g]), key=lambda q: q.area).exterior)


_THICK = {}


def trigger_thick_zone(lc_cad):
    """Where today's trigger plates are full 5.25 thick (y 3.75..5.25 each side), in the twin's rest frame.
    Below it (finger blade) each plate is 3.75 thick (|y| <= 3.75). From the CAD side faces."""
    if "g" not in _THICK:
        g = _face("TriggerLeft-1", 5.25)
        _THICK["g"] = affinity.rotate(g, -TRIG_POSE_DEG, origin=tuple(lc_cad.trigger_pivot_B)).buffer(0.05)
    return _THICK["g"]


_REST = {}


def rest_parts(p, Lnom, lc_cad):
    """The new parts as built, at rest, per y layer (built once per parameter set)."""
    key = json.dumps(p, sort_keys=True, default=str)
    if key not in _REST:
        nut, _ = G._nut(p, Lnom, lc_cad.nut_poly_rel)
        sear, rings, _ = G._sear(p, Lnom)
        trig, _ = G._trigger(p, Lnom, lc_cad.trigger_poly_rel, Lnom["_sear_no_tail_dowel"])
        thick = trigger_thick_zone(lc_cad)
        zstep = thick.bounds[1]
        upper = trig.intersection(unary_union([thick, Polygon([(-300, zstep), (-150, zstep), (-150, 60), (-300, 60)])]))
        S, N, T = Lnom["S"], Lnom["N"], Lnom["T"]
        _REST[key] = [("nut", (-3.3, 3.3), nut, "nut_deg", N),
                      ("sear centre plate", (-3.5, 3.5), unary_union([Lnom["_sear_centre"], Lnom["_dowels"][1]]), "sear_deg", S),
                      ("sear cheeks", (3.55, 5.3), Lnom["_sear_cheek"], "sear_deg", S),
                      ("sear cheeks", (-5.3, -3.55), Lnom["_sear_cheek"], "sear_deg", S),
                      ("sear nose cross dowel", (-5.0, 5.0), Lnom["_dowels"][0], "sear_deg", S),
                      ("trigger", (-3.75, 3.75), trig, "trigger_deg", T),
                      # outer 1.5 mm of each plate only where today's trigger is full thickness, plus what the
                      # redesign adds above the finger blade (pad, bridge)
                      ("trigger outer", (3.75, 5.25), upper, "trigger_deg", T),
                      ("trigger outer", (-5.25, -3.75), upper, "trigger_deg", T)]
    return _REST[key]


def parts_at(spec, p, Lnom, f, lc_cad):
    """The new parts as built (layers), placed at the frame's angles."""
    return [(nm, yr, affinity.rotate(g, -f[ang], origin=tuple(piv))) for nm, yr, g, ang, piv in rest_parts(p, Lnom, lc_cad)]


def main(preset="trigger_v3_candidate"):
    d = load_preset(preset); d.solver.latch_convergence_check = False
    lc = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
    spec = json.loads((ROOT / "data/cad_snapshots" / d.latch.profile_spec_file).read_text())
    p = {**G.DEFAULTS, **spec["parameters"]}; Lnom = G.derive(p); cad = load_snapshot().latch
    statics = []
    for nb in ENV["neighbours"]:
        if not nb.get("in_trigger_box") or nb["name"].startswith(SKIP):
            continue
        for sl in nb.get("y_slabs", []):
            g = poly_from(sl.get("section_B_clipped") or sl.get("section_B") or [])
            if not g.is_empty:
                statics.append((nb["name"], (sl["y0"], sl["y1"]), g))
    worst = {}
    frames = [f for f in lc["frames"] if f["phase"] in ("approach", "rear_stop", "pull_away", "trigger_pull", "fire")]
    for f in frames:
        xs = f["rear_pin_B"][0]
        parts = parts_at(spec, p, Lnom, f, cad)
        others = [(s["name"], s["y"], s["posed"]) for s in pose_midarm(xs)] if xs < LK["rear_pin_x_stow_B"] else []
        for nm, yr, g in parts:
            for on, oy, og in others + statics:
                if not y_overlap(yr, oy):
                    continue
                if g.distance(og) > 3.0:
                    continue
                ov = g.intersection(og).area
                dist = 0.0 if ov > 1e-6 else g.distance(og)
                key = (nm, on)
                cur = worst.get(key)
                score = -ov if ov > 1e-6 else dist
                if cur is None or score < cur["score"]:
                    worst[key] = {"score": score, "overlap_mm2": round(ov, 4), "min_gap_mm": round(dist, 3), "phase": f["phase"],
                                  "t_mm": f["t_mm"], "rear_pin_x": round(xs, 2), "y_overlap": [max(yr[0], oy[0]), min(yr[1], oy[1])]}
    rows = sorted(worst.items(), key=lambda kv: kv[1]["score"])
    for (a, b), v in rows:
        print(f"{a:24s} vs {b:32s} gap {v['min_gap_mm']:7.3f} overlap {v['overlap_mm2']:8.4f} mm2  at {v['phase']} t={v['t_mm']} rear pin x={v['rear_pin_x']} y {v['y_overlap']}")
    return rows


if __name__ == "__main__":
    main(*(sys.argv[1:] or []))
