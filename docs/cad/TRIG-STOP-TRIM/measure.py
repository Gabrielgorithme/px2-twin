"""TRIG-STOP-TRIM: stop and rest angles of the trigger on the stop bolt, wall beside the window, clearance over the swing.

Measured on meshes: the trigger halves come from a SolidWorks STEP of each part, put at their place in PX2 (instance
transform in data/cad_sync/reference.json); everything else is the CAD export (px2.glb) in the frame the twin draws
(trigger angle 0 = CAD pose, pull +), the frame of TRIG-INSERT's 20.56 / 19.82 deg.
    python docs/cad/TRIG-STOP-TRIM/measure.py before edited   -> measure.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "docs/trig_selfhold")]
import cad_shape as K  # noqa: E402

CC = K.CC
NEED = 19.82                                            # deg, TRIG-INSERT section 4 (meshes); unchanged by TRIG-SELFHOLD
WORST = 1.06                                            # deg, worst stack, TRIG-INSERT section 4
SC = CC._scene(CC.MESH_SET)
T = tuple(json.loads((ROOT / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))["pivots_B"]["trigger"])
TRIG = {"TriggerLeft#1", "TriggerRight#1", "TriggerReleaseBlock#1", "TriggerBlockDowel#1"}
# parts carried by the trigger (screws, spring) or that move out of its way (plunger, sear group)
MOVING = {"M3x4#1", "M3x6#1", "TriggerSpring#1", "TriggerPlunger#1", "Sear#1", "SearRoller#1", "SearRollerAxle#1",
          "SearSpring#1", "M2 Washer#1", "M2 Washer#2", "NutV2#1"}


REACH = Point(T).buffer(60)                              # the halves reach 52 mm from their pivot


def mesh_B(part, tag):
    import cascadio
    import trimesh
    out = ROOT / "scratch" / "tst" / f"{part}_{tag}.glb"
    out.parent.mkdir(parents=True, exist_ok=True)
    cascadio.step_to_glb(str(HERE / f"{part}_{tag}.step"), str(out), 2e-4, 0.02)
    m = trimesh.load(out, force="mesh")
    m.apply_scale(1000.0)
    t = K._find(json.loads((ROOT / "data/cad_sync/reference.json").read_text(encoding="utf-8")), part)["instances"][0]["transform"]
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = np.reshape(t[:9], (3, 3)).T, t[9:]
    m.apply_transform(M)
    return m


def turn(g, t):
    return affinity.rotate(g, -t, origin=T)             # pulled by t: clockwise in B (x, z)


def cut(m, y):
    s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    if s is None:
        return None
    out = Polygon()
    for p in sorted((Polygon(np.asarray(d)[:, [0, 2]]).buffer(0) for d in s.discrete if len(d) > 3), key=lambda p: -p.area):
        out = out.symmetric_difference(p)
    return out


def contact(half, bolt, lo, hi):
    """Angle between lo (free) and hi (overlapping) where the bolt first touches."""
    hit = lambda t: turn(half, t).intersection(bolt).area > 1e-7
    assert not hit(lo) and hit(hi), (hit(lo), hit(hi))
    for _ in range(24):
        m = 0.5 * (lo + hi)
        lo, hi = (lo, m) if hit(m) else (m, hi)
    return lo


def window(sec, bolt):
    """The hole of the section that the stop bolt sits in."""
    c = bolt.centroid
    for g in getattr(sec, "geoms", [sec]):
        for r in g.interiors:
            if Polygon(r).contains(c):
                return Polygon(r)
    return None


def run(tag):
    out = {}
    bolt = Point(cut(CC._mesh(SC, "SafetyStopBolt#1"), 3.0).centroid).buffer(2.0, 512)   # exact D4: the export's facets cut it 0.5 % short
    for part, s in (("TriggerLeft", 1), ("TriggerRight", -1)):
        m = mesh_B(part, tag)
        ex = CC._mesh(SC, part + "#1")
        r = {"volume_mm3": round(float(m.volume), 3), "watertight": bool(m.is_watertight),
             "export_volume_mm3": round(float(ex.volume), 3), "bounds_off_export_mm": round(float(np.abs(m.bounds - ex.bounds).max()), 4)}
        stops, rests, walls = [], [], []
        for y in (2.6, 3.0, 4.0, 4.8):                  # above the channel (2.15 deep) and below the outer face
            h, b = cut(m, s * y), bolt
            stops.append(contact(h, b, 10.0, 25.0))
            rests.append(contact(h, b, 10.0, -3.0))
            w = window(h, b)
            others = unary_union([h.convex_hull.buffer(5).difference(h)]).difference(w.buffer(1e-3))
            walls.append(w.distance(others))
            r["window_mm2"] = round(w.area, 4)
        r.update(stop_deg=round(min(stops), 3), rest_deg=round(max(rests), 3), spread_deg=round(max(np.ptp(stops), np.ptp(rests)), 4),
                 wall_min_mm=round(min(walls), 3))
        out[part] = r
    stop = min(v["stop_deg"] for v in out.values())
    out["margin_deg"] = round(stop - NEED, 3)
    out["margin_over_worst_deg"] = round(stop - NEED - WORST, 3)
    out["swing"] = swing(tag, stop)
    print(tag, json.dumps(out, indent=1), flush=True)
    return out


def swing(tag, stop):
    """Least gap of the halves to every part that does not move with them, rest to the new stop, cuts every 0.6 mm in y."""
    M = {p: mesh_B(p, tag) for p in ("TriggerLeft", "TriggerRight")}
    ys = np.arange(-5.1, 5.11, 0.6)
    halves = {y: unary_union([c for m in M.values() if m.bounds[0][1] < y < m.bounds[1][1] and (c := cut(m, y)) is not None]) for y in ys}
    gaps = {}
    for n in SC.graph.nodes_geometry:
        if n in TRIG or n in MOVING:
            continue
        m = CC._mesh(SC, n)
        lo, hi = m.bounds
        if lo[1] > 5.25 or hi[1] < -5.25 or hi[0] < -270 or lo[0] > -165 or lo[2] > 60:
            continue
        for y in ys:
            if not lo[1] < y < hi[1] or halves[y].is_empty or (c := cut(m, y)) is None or c.is_empty:
                continue
            c = c.intersection(REACH)
            if c.is_empty:
                continue
            for t in np.append(np.arange(0.25, stop, 1.0), stop - 0.01):
                d = c.distance(turn(halves[y], t))
                if d < gaps.get(n, (99,))[0]:
                    gaps[n] = (round(d, 3), round(float(t), 2), round(float(y), 2))
    return dict(sorted(((k, v) for k, v in gaps.items() if v[0] < 5), key=lambda kv: kv[1][0]))


if __name__ == "__main__":
    p = HERE / "measure.json"
    res = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {
        "label": "simulated (rigid), geometry measured on SolidWorks STEP meshes; angles deg, twin frame; swing: part -> [least gap mm, trigger deg, y mm]"}
    for tag in sys.argv[1:]:
        res[tag] = run(tag)
    p.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
