"""HANDLE-GRIP: the whole fold of the raised handle on the final solids (final.py; exact meshes, knurl included): every pair of parts that moves against each other, 47 positions,
also against his bow's own parts (side plates, riser, limbs, arm at rest), least gaps to them, the lever's stroke, clearances, sections and mass -> check.json.
Run after final.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/grip_a/swing.py"""
import json
from pathlib import Path

import manifold3d as mf
import numpy as np
import shapely
import trimesh

import grip_a as A
import grip_p as P
import bodies as S
from grip_a import D, I, L

HERE, NEW = Path(__file__).resolve().parent, Path(P.OUT) / "final"
FILE = {n: NEW / f"{n}.stl" for n in S.PARTS}
GONE = ("TopHandle", "HandleSwivel", "HandleLeft", "HandleRight", "HandleMiddle", "M4x30#1", "M4x30#3", "M4x30#5", "M6x16")      # replaced, or left out of the shorter bow body
KIND = {n: k for n, (_, k) in S.PARTS.items()}


def load():
    """in the handle's own frame: LIFT lower than the files"""
    return {n: A.man(trimesh.load(f)).translate([0, 0, -I.LIFT]) for n, f in FILE.items()}


def his_bow():
    """the bow's own parts near the handle, same frame; what does not close is taken as its hull"""
    out, hulls = {}, []
    for n, m in I.bow().items():
        if n.startswith(GONE) or m.bounds[0][0] > -190:
            continue
        m = m.copy()
        m.merge_vertices(digits_vertex=4)
        try:
            k = A.man(m)
            assert k.volume() > 1
        except Exception:                                          # noqa: BLE001
            k = mf.Manifold.hull_points(np.asarray(m.vertices))
            hulls.append(n)
        out[n] = k.translate([0, 0, -I.LIFT])
    return out, hulls


def near(p, q, d):
    p, q = p.bounding_box(), q.bounding_box()
    return not any(p[k] > q[k + 3] + d or q[k] > p[k + 3] + d for k in range(3))


def against_bow(N, E, poses):
    """overlaps over 0.05 mm3 and least gaps under 3 mm, over all poses, handle down (way 0) included"""
    bad, gap = {}, {}
    for s, d in poses:
        for n, m in N.items():
            if KIND[n] == "bow" and s > 0:
                continue
            k = m.transform(np.asarray(S.where(KIND[n], s, d))[:3, :4])
            for e, q in E.items():
                if near(k, q, 0) and (v := (k ^ q).volume()) > 0.05 and v > bad.get(f"{n} / {e}", [0])[0]:
                    bad[f"{n} / {e}"] = [round(v, 2), round(s, 3)]
                if KIND[n] != "bow" and (s < 0.03 or s in (0.5, 1)) and near(k, q, 3.0) and (g := k.min_gap(q, 3.0)) < gap.get(f"{n} / {e}", [3.0])[0]:
                    gap[f"{n} / {e}"] = [round(g, 2), round(s, 3)]
    return bad, dict(sorted(gap.items(), key=lambda t: t[1][0]))


def touches_when_off(N, E, off):
    """handle down, the whole handle `off` mm out of place in 8 directions of the side view and 2 sideways: overlap with the bow's own parts, mm3"""
    w = {}
    for v in [(off * np.cos(t), 0, off * np.sin(t)) for t in np.radians(range(0, 360, 45))] + [(0, off, 0), (0, -off, 0)]:
        for n, m in N.items():
            if KIND[n] == "bow":
                continue
            k = m.translate(v)
            for e, q in E.items():
                if near(k, q, 0) and (x := (k ^ q).volume()) > w.get(f"{n} / {e}", 0.05):
                    w[f"{n} / {e}"] = round(x, 2)
    return w


def clashes(N, s, pull, same=False, least=0.05):
    pos, out, names = {n: m.transform(np.asarray(S.where(KIND[n], s, pull))[:3, :4]) for n, m in N.items()}, {}, list(N)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (KIND[a] == KIND[b]) != same or {a, b} == {"crank pin", "key"}:
                continue
            p, q = pos[a].bounding_box(), pos[b].bounding_box()
            if any(p[k] > q[k + 3] or q[k] > p[k + 3] for k in range(3)):
                continue
            v = (pos[a] ^ pos[b]).volume()
            if v > least:
                out[f"{a} / {b}"] = round(v, 2)
    return out


def main():
    N, T, o, worst = load(), D["travel"], {}, {}
    poses = [(0, 0), (1, 0), (0, 0.6), (1, T / 2), (0, T), (1, T)] + [(float(s), min(T, max(L.lift(float(s)), T if s < 0.13 else 0) + 0.05)) for s in np.r_[0.004, np.linspace(0, 1, 41)[1:-1], 0.996]]
    for s, d in poses:
        for k, v in clashes(N, s, d).items():
            if v > worst.get(k, [0])[0]:
                worst[k] = [v, round(s, 3), round(d, 2)]
    E, hulls = his_bow()
    o["his_bow_overlaps_mm3_at_way"], o["his_bow_least_gaps_mm_at_way"] = against_bow(N, E, [(0, 0.0), (0.0025, T), *poses])
    o["his_bow_parts_taken_as_hull"] = hulls
    o["his_bow_overlaps_mm3_when_the_handle_sits_off_by_mm"] = {str(q): touches_when_off(N, E, q) for q in (0.25, 0.45)}
    o["lever_stroke_overlaps_mm3"] = {f"way {s}, key out {d}": clashes(N, s, d) for s in (0, 1) for d in (0, 1.5, 2.7, 4.0, 5.4)}
    o["positions"], o["overlaps_moving_worst_mm3_at_way_at_pull"] = len(poses), worst
    o["overlaps_of_parts_that_stay_together_mm3"] = clashes(N, 0, 0, True, 0.5)
    sw, side = I.sweep(), A.side_at(0)
    low = side.intersection(L.O2.below(-24))
    still = [L.long_at(L.long_link(), 1), L.short_at(L.short_link(), 1), L.ear_full()]
    allf = shapely.union_all([L.on_bow(low, 1), L.on_bow(L.bone(), 1), L.on_bow(L.lever_way(0.0), 1), *still, L.seat_block(), L.base(), L.tongue()])
    hz, bow = I.hand_zone(), I.body(46)
    grip = side.intersection(shapely.transform(shapely.box(40, -60, 150, 90), A.xz))
    o["side_view_mm"] = {"everything_folded_to_arm_sweep": round(allf.distance(sw), 1), "folded_grip_below_u40_to_bow": round(L.on_bow(grip, 1).distance(shapely.union_all([bow, I.body(24)])), 1),
                         "large_hand_folded_to_links_and_bow_piece": round(L.on_bow(hz, 1).distance(shapely.union_all(still)), 1), "large_hand_folded_to_bow": round(L.on_bow(hz, 1).distance(bow), 1), "large_hand_folded_to_arm_sweep": round(L.on_bow(hz, 1).distance(sw), 1),
                         "large_hand_down_overlap_with_the_cam_mm2": round(hz.intersection(L.long_link()).area, 1)}
    o["grip_mm"] = {u: {"girth": round(A.girth(u), 1), "width": round(2 * float(A.HB(u)), 1)} for u in (25, 45, 65, 85, 105)}
    g = lambda m, n: round(m.volume() * S.RHO[S.PARTS[n][0]], 1)
    o["mass_g"] = {n: g(m, n) for n, m in N.items()}
    o["mass_today_g"] = {n: g(A.old(n), n) for n in N}
    o["mass_grip_A_lower_g"] = json.loads((HERE / "check_first_height.json").read_text(encoding="utf-8"))["mass_sum_g"]
    bow_body = ("body left", "body right", "body middle")
    o["mass_sum_g"] = {k: round(sum(v for n, v in o[q].items() if n not in bow_body)) for k, q in (("new, bow body left out", "mass_g"), ("option 6, bow body left out", "mass_today_g"))} | {k: round(sum(o[q].values())) for k, q in (("new, all", "mass_g"), ("option 6, all", "mass_today_g"))}
    (HERE / "check.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in o.items() if k not in ("mass_g", "mass_today_g")}, indent=1))


if __name__ == "__main__":
    main()
