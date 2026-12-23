"""SEAR-ROUNDS-DRAFT step 1: room for the metal the two larger rounds add, over the whole coupled swing.

Added metal = section of the new sear minus section of today's, level by level in y (both from SolidWorks STEP exports, put
in frame B by the pose of the twin's own Sear#1, checked vertex by vertex). States: the sear 3.5 deg closed to 48.5 deg open
(its whole travel, SEAR-CAD), the trigger 0 to 22 deg (its stop is at 21.6 to 21.75), every pair where the roller is not
inside the trigger group; this contains rest, latch, break, over-travel and reset, whatever order they come in. The nut is
taken at every angle from latched to 55 deg open (stop 51.6). The sear spring's leg follows the sear: at each sear angle it is
turned about its coil until it touches today's sear on the spring-side flank. Trigger halves, release block and its dowel turn with the trigger; everything else stands still.
Rows: [least mm, at y, sear open deg, trigger deg]. "today, whole sear" is the same for the whole present sear (parts that
stand still only), so that a contact that is there by design can be told apart.

    python docs/cad/SEAR-ROUNDS-CAD/room.py [new.step]   -> room.json
Labels: geometry measured (SolidWorks STEP, twin mesh set px2_2026-12-22); distances simulated (rigid parts, in-plane).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Point, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "docs/cad/TRIG-STOP-TRIM")]
import measure as M  # noqa: E402  (its cut and turn, unchanged)
from docs.fe.sear_1219 import geom as G0  # noqa: E402

CC, cut, turn = M.CC, M.cut, M.turn
MESH = "px2_2026-12-22"
OLD = ROOT / "docs/fe/inputs/Sear_2026-12-21.step"
NEW = HERE / "Sear_rounds_2026-12-23.step"
S = json.loads((ROOT / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))["pivots_B"]
SEAR, NUT = tuple(S["sear"]), tuple(S["nut"])
WITH_TRIGGER = ("TriggerLeft#1", "TriggerRight#1", "TriggerReleaseBlock#1", "TriggerBlockDowel#1", "M3x6#1")
WITH_SEAR = ("Sear#1", "SearRoller#1", "SearRollerAxle#1", "SearNeedle#", "M2 Washer#", "3x10 Dowel#5", "TriggerPivotPin#2")
COIL = (-210.5, 12.25)                                  # sear spring (both spacers' centre)
YS = [s * y for y in (0.4, 1.5, 2.6, 2.9, 3.2, 3.45, 3.6, 4.0, 4.6, 5.15) for s in (1, -1)]


def sear_mesh(step):
    import cascadio
    import trimesh
    out = ROOT / "scratch" / "srd" / (Path(step).stem + ".glb")
    out.parent.mkdir(parents=True, exist_ok=True)
    cascadio.step_to_glb(str(step), str(out), 1e-3, 0.02)
    m = trimesh.load(out, force="mesh")
    m.apply_scale(1000.0)
    c, s = math.cos(math.radians(G0.FIT_DEG)), math.sin(math.radians(G0.FIT_DEG))
    T = np.eye(4)
    T[:3] = [[-c, -s, 0, G0.FIT_T[0]], [0, 0, -1, G0.FIT_T[1]], [s, -c, 0, G0.FIT_T[2]]]
    m.apply_transform(T)
    return m


def polys(g):
    return list(getattr(g, "geoms", [g]))


def leg_at(leg, sear):
    """The leg turned about its coil, away from the sear, to where it just touches it."""
    hit = lambda a: affinity.rotate(leg, a, origin=COIL).intersection(sear).area > 1e-6
    a = 0.0
    while hit(a) and a > -60:
        a -= 0.5
    lo, hi = a, a + 0.5
    for _ in range(12):
        q = 0.5 * (lo + hi)
        lo, hi = (lo, q) if hit(q) else (q, hi)
    return affinity.rotate(leg, lo, origin=COIL)


def main(new=NEW):
    sc = CC._scene(MESH)
    old, new_m = sear_mesh(OLD), sear_mesh(new)
    twin = CC._mesh(sc, "Sear#1")
    from scipy.spatial import cKDTree
    pose = cKDTree(old.vertices).query(twin.vertices)[0]
    print("twin Sear#1 vertices to the STEP's: median, max mm", np.median(pose), pose.max())
    A, O, less = {}, {}, {}
    for y in YS:
        o, n = cut(old, y), cut(new_m, y)
        O[y] = o
        A[y] = unary_union([g for g in polys(n.difference(o.buffer(0.003))) if g.area > 5e-4])
        O[y] = o.simplify(0.002)
        less[y] = round(o.difference(n.buffer(0.003)).area, 5)
    # the corner is above the pivot, the lugs and their flanks below it
    up = box(-215, SEAR[1] + 5, -175, 40)
    zones = {"corner": {y: a.intersection(up) for y, a in A.items()}, "lugs and flanks": {y: a.difference(up) for y, a in A.items()}}
    ops = np.arange(-3.5, 48.51, 1.0)
    ts = np.arange(0.0, 22.01, 1.0)
    rot = lambda g, a, c=SEAR: affinity.rotate(g, a, origin=c)
    rol = CC._mesh(sc, "SearRoller#1")
    c0 = 0.5 * (rol.bounds[0] + rol.bounds[1])[[0, 2]]
    block = [unary_union([k for n in CC.TRIGGER_NODES if (k := cut(CC._mesh(sc, n), y)) is not None]) for y in (-2.9, -1.5, 0.001, 1.5, 2.9)]
    def is_free(op, t):
        return unary_union([turn(b, t) for b in block]).distance(rot(Point(c0), op)) > 3.5 - 0.03        # 0.03: the facets

    def fine(g, k, b):
        """The least distance within 1.5 deg of the coarse grid's closest state, in 0.1 deg steps, reachable states only."""
        for t in np.arange(max(0.0, b[3] - 1.5), min(22.0, b[3] + 1.5) + 0.01, 0.1):
            kt = turn(k, t)
            for op in np.arange(max(-3.5, b[2] - 1.5), min(48.5, b[2] + 1.5) + 0.01, 0.1):
                d = rot(g, op).distance(kt)
                if d < b[0] and is_free(op, t):
                    b = (d, b[1], float(op), float(t))
        return b

    free = np.zeros((len(ops), len(ts)), bool)
    for j, t in enumerate(ts):
        g = unary_union([turn(b, t) for b in block])
        for i, op in enumerate(ops):
            free[i, j] = g.distance(rot(Point(c0), op)) > 3.5 - 0.03            # 0.03: the facets
    res = {"_labels": " ".join(__doc__.split("Labels: ")[1].split()), "new_step": Path(new).name, "states_reachable": int(free.sum()),
           "twin_pose_check_mm": [round(float(np.median(pose)), 4), round(float(pose.max()), 4)],
           "added_area_mm2_by_y": {k: {str(y): round(a.area, 3) for y, a in z.items() if a.area > 1e-4} for k, z in zones.items()},
           "removed_area_mm2_by_y": {str(y): v for y, v in less.items() if v > 1e-4}, "parts": {}}
    for node in sorted(sc.graph.nodes_geometry):
        if node.startswith(WITH_SEAR) or node.startswith("Sear#"):
            continue
        m = CC._mesh(sc, node)
        lo, hi = m.bounds
        if hi[0] < SEAR[0] - 22 or lo[0] > SEAR[0] + 22 or hi[2] < SEAR[1] - 22 or lo[2] > SEAR[1] + 22:
            if node not in WITH_TRIGGER:
                continue
        row = {}
        for zone, Z in [*zones.items(), *([] if node in WITH_TRIGGER else [("today, whole sear", O)])]:
            best = (99.0,)
            for y in YS:
                if Z[y].is_empty or not lo[1] < y < hi[1]:
                    continue
                k = cut(m, y)
                if k is None or k.is_empty:
                    continue
                k = k.intersection(Point(SEAR).buffer(45 if node in WITH_TRIGGER else 30)).simplify(0.002)
                if k.is_empty:
                    continue
                if node.startswith("NutV2"):        # the string pulls its top to +x: clockwise in B (x, z)
                    k = unary_union([rot(k, -a, NUT) for a in np.arange(0, 55.1, 1.0)])
                if node.startswith("SearSpring#"):
                    leg = max(polys(k.difference(Point(COIL).buffer(3.6))), key=lambda g: g.area) if abs(y) > 3.65 else None
                    for op in ops[ops >= 0]:        # closed further than latched the leg is not free
                        g = [k.intersection(Point(COIL).buffer(3.6))] + ([leg_at(leg, rot(O[y], op))] if leg is not None else [])
                        best = min(best, (rot(Z[y], op).distance(unary_union(g)), y, float(op)))
                    continue
                if node in WITH_TRIGGER:
                    for j, t in enumerate(ts):
                        kt = turn(k, t)
                        for i in np.flatnonzero(free[:, j]):
                            best = min(best, (rot(Z[y], ops[i]).distance(kt), y, float(ops[i]), float(t)))
                else:
                    for op in ops:
                        best = min(best, (rot(Z[y], op).distance(k), y, float(op)))
            if node in WITH_TRIGGER and best[0] < 6:
                y = best[1]
                best = fine(Z[y], cut(m, y).intersection(Point(SEAR).buffer(45)), best)
            row[zone] = [round(float(v), 3) for v in best]
        if node in WITH_TRIGGER or min(row["corner"][0], row["lugs and flanks"][0]) < 6:
            res["parts"][node] = row
            print(node, row, flush=True)
    # side by side: the block ends at |y| 3.5, where the cheeks begin. Their in-plane gap, whatever the level:
    kb, z = cut(CC._mesh(sc, CC.BLOCK_NODE), 3.2), zones["lugs and flanks"][4.0]
    b = min((rot(z, ops[i]).distance(turn(kb, t)), 4.0, float(ops[i]), float(t)) for j, t in enumerate(ts) for i in np.flatnonzero(free[:, j]))
    res["cheek_lug_beside_release_block_in_plane_mm"] = [round(float(v), 3) for v in fine(z, kb, b)]
    print("beside the block", res["cheek_lug_beside_release_block_in_plane_mm"])
    (HERE / "room.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(res["states_reachable"], res["added_area_mm2_by_y"], res["removed_area_mm2_by_y"])


if __name__ == "__main__":
    main(*sys.argv[1:2])
