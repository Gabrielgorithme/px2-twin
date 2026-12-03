"""CAD-C: does the R4.75 rear-pin eye change the v3 midarm keep-out (data/cad_snapshots/trigger_v3_midarm_keepout.json)?
Same frames and margins as docs/trigger_v2/build_midarm_keepout.py; the eye-layer midarm polygons get the union with
a R4.75 disc about the rear pin (TRIG-CHK2's eye475 variant). Prints old / new keep-out area and the added area."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "docs/trigger_v2"))
import build_midarm_keepout as K
import envelope_check as E
from shapely import affinity
from shapely.geometry import Point
from shapely.ops import unary_union
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.latch_contact import trigger_v3 as G

def run(preset="trigger_v3_candidate"):
    d = load_preset(preset); d.solver.latch_convergence_check = False
    lc = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
    spec = json.loads((ROOT / "data/cad_snapshots" / d.latch.profile_spec_file).read_text())
    p = {**G.DEFAULTS, **spec["parameters"]}; L = G.derive(p)
    frames = [f for f in lc["frames"] if f["rear_pin_B"][0] < K.X_MAX]
    acc_old = {k: [] for k in K.LAYERS}; acc_new = {k: [] for k in K.LAYERS}
    for f in frames:
        x0 = f["rear_pin_B"][0]
        for xs in sorted({max(x0 - K.DX, K.REAR_STOP), x0, min(x0 + K.DX, K.X_MAX)}):
            S = (xs, E.LK["rear_pin_z_B"])
            for m in E.pose_midarm(xs):
                g_old = m["posed"]
                g_new = unary_union([g_old, Point(S).buffer(4.75, quad_segs=64)]) if g_old.distance(Point(S)) < 1e-6 else g_old
                for k, (ang, piv, ys) in K.LAYERS.items():
                    if not any(E.y_overlap(y, m["y"]) for y in ys):
                        continue
                    a0, P = f[ang], L[piv]
                    for a in (a0 - K.DA, a0, a0 + K.DA):
                        if k == "trigger":
                            a = max(a, 0.0)
                        for g, acc in ((g_old, acc_old), (g_new, acc_new)):
                            gg = affinity.rotate(g, a, origin=tuple(P))
                            acc[k].append(affinity.translate(gg, -P[0], -P[1]))
    out = {}
    for k in K.LAYERS:
        uo, un = unary_union(acc_old[k]), unary_union(acc_new[k])
        add = un.difference(uo)
        out[k] = dict(old_area=round(uo.area, 3), new_area=round(un.area, 3), added_area=round(add.area, 4),
                      added_bounds=[round(v, 3) for v in add.bounds] if not add.is_empty else None)
    print(json.dumps(out, indent=1))
    Path(ROOT / "scratch/cadc_keepout_eye475.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    return out

if __name__ == "__main__":
    run(*(sys.argv[1:] or []))


def clearance(preset="trigger_v3_candidate"):
    """Least distance from TRIG-FIX's sear and trigger outlines (trigfix_spec.json, rest pose, rel. pivot) to the
    midarm sweep, with the CAD R4.0 eye (old) and the R4.75 eye (new). Negative = overlap depth not computed (0)."""
    from shapely.geometry import Polygon
    spec = json.loads((ROOT / "docs/trigger_fix/trigfix_spec.json").read_text())
    prof = {k: Polygon(spec["profiles_rel_B"][k]) for k in ("sear", "trigger")}
    d = load_preset(preset); d.solver.latch_convergence_check = False
    lc = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
    p = {**G.DEFAULTS, **json.loads((ROOT / "data/cad_snapshots" / d.latch.profile_spec_file).read_text())["parameters"]}
    L = G.derive(p)
    frames = [f for f in lc["frames"] if f["rear_pin_B"][0] < K.X_MAX]
    res = {}
    for k, (ang, piv, ys) in K.LAYERS.items():
        part = prof["sear" if k.startswith("sear") else "trigger"]
        best = {"old": 1e9, "new": 1e9}
        for f in frames:
            xs = f["rear_pin_B"][0]; S = (xs, E.LK["rear_pin_z_B"])
            a = f[ang]; a = max(a, 0.0) if k == "trigger" else a
            P = L[piv]
            for m in E.pose_midarm(xs):
                if not any(E.y_overlap(y, m["y"]) for y in ys):
                    continue
                g_old = m["posed"]
                g_new = unary_union([g_old, Point(S).buffer(4.75, quad_segs=64)]) if g_old.distance(Point(S)) < 1e-6 else g_old
                for tag, g in (("old", g_old), ("new", g_new)):
                    gg = affinity.translate(affinity.rotate(g, a, origin=tuple(P)), -P[0], -P[1])
                    best[tag] = min(best[tag], gg.distance(part) if not gg.intersects(part) else -gg.intersection(part).area)
        res[k] = {t: round(v, 4) for t, v in best.items()}
    print(json.dumps(res, indent=1))
    return res


def added_vs_parts(preset="trigger_v3_candidate"):
    """Area of (new sweep - old sweep) that lands inside TRIG-FIX's sear / trigger outline, and inside it +0.3 mm."""
    from shapely.geometry import Polygon
    spec = json.loads((ROOT / "docs/trigger_fix/trigfix_spec.json").read_text())
    prof = {k: Polygon(spec["profiles_rel_B"][k]) for k in ("sear", "trigger")}
    d = load_preset(preset); d.solver.latch_convergence_check = False
    lc = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
    p = {**G.DEFAULTS, **json.loads((ROOT / "data/cad_snapshots" / d.latch.profile_spec_file).read_text())["parameters"]}
    L = G.derive(p)
    frames = [f for f in lc["frames"] if f["rear_pin_B"][0] < K.X_MAX]
    out = {}
    for k, (ang, piv, ys) in K.LAYERS.items():
        part = prof["sear" if k.startswith("sear") else "trigger"]
        o, n = [], []
        for f in frames:
            xs = f["rear_pin_B"][0]; S = (xs, E.LK["rear_pin_z_B"]); a = f[ang]; a = max(a, 0.0) if k == "trigger" else a; P = L[piv]
            for m in E.pose_midarm(xs):
                if not any(E.y_overlap(y, m["y"]) for y in ys):
                    continue
                g_old = m["posed"]
                g_new = unary_union([g_old, Point(S).buffer(4.75, quad_segs=64)]) if g_old.distance(Point(S)) < 1e-6 else g_old
                o.append(affinity.translate(affinity.rotate(g_old, a, origin=tuple(P)), -P[0], -P[1]))
                n.append(affinity.translate(affinity.rotate(g_new, a, origin=tuple(P)), -P[0], -P[1]))
        add = unary_union(n).difference(unary_union(o))
        out[k] = {"added_mm2": round(add.area, 4), "in_part_mm2": round(add.intersection(part).area, 4),
                  "in_part_plus_0.3_mm2": round(add.intersection(part.buffer(0.3)).area, 4)}
    print(json.dumps(out, indent=1))
    return out
