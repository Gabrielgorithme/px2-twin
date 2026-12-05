"""TWIN-UI4-C: the HandleSwivel display rule, and the arm / swivel clearance over the cycle.

HandleSwivel turns freely on its pivot bolt M4x30#5 (CAD mates Concentric29 + Coincident159, no limit mate,
data/cad_exports/tools/build_cad01.py). No simulation poses it. The viewer therefore turns it by a stated display rule
(not a sim):

    psi(alpha) = the smallest rearward turn of HandleSwivel about its pivot bolt that keeps the lever (the arm:
                 PlateArm, PlateArm_ M, ArmSpacer, M3x25 x2) at least MARGIN_MM clear of it, at lever angle alpha;
                 never past the swivel's own stop (where it meets the static handle parts); monotone in alpha,
                 so it swings back on the way out. Where no turn reaches the margin, psi takes the turn (between its
                 last value and the stop) with the least interference, then the most clearance, and the collision is
                 reported.

Geometry: the CAD export (mesh set px2_2026-12-04, frame B, mm), every motion here is a rotation about a Y-parallel
axis, so the check is exact on Y sections: each part is cut at Y slabs DY_MM apart, posed in the XZ plane, and the
overlap area x DY_MM gives the interference volume (a slab estimate). Lever and midarm posed as the viewer poses them
(T = pose(u) o cad_pose^-1, px2_twin/web/3d/animate.js), static parts at their CAD pose. Pure geometry, no physics.

    python px2_twin/web/3d/checks/swivel_clearance.py --payload scratch/tl.json
    python px2_twin/web/3d/checks/swivel_clearance.py --url http://127.0.0.1:8795

Writes px2_twin/web/3d/twin/swivel_rule_<mesh>.json (the table the viewer reads) and, with --out, the full report.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import urllib.request
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
WEB = REPO / "px2_twin" / "web" / "3d"

MARGIN_MM = 2.0  # display margin the rule keeps between arm and swivel (assumed, a display choice)
STOP_MARGIN_MM = 0.5  # the swivel's stop: this close to the static handle parts (assumed)
DY_MM = 0.5
SWIVEL = "HandleSwivel#1"
PIN = "M4x30#5"  # the pivot bolt
ALPHA_STEP = 0.5
SKIP_STATIC = ("String", "Cable")  # CAD string bodies are hidden in the viewer


def fetch(url: str) -> dict:
    body = json.dumps({"build": "p2_pick", "bolt_gr": 250, "ea_kN": 300, "n": 241, "include_shapes": False}).encode()
    for _ in range(120):
        r = urllib.request.urlopen(urllib.request.Request(f"{url}/api/twin/timeline", data=body, headers={"Content-Type": "application/json"}), timeout=600)
        if r.status == 200:
            return json.loads(r.read())
        import time

        time.sleep(3)
    raise RuntimeError("timeline still warming")


class Sections:
    """Y-slab sections of the CAD export's parts, in (x, z)."""

    def __init__(self, mesh_id: str):
        import trimesh

        self.scene = trimesh.load(WEB / "meshes" / mesh_id / "px2.glb")
        self.nodes = list(self.scene.graph.nodes_geometry)
        self.cache: dict[str, dict] = {}

    def mesh(self, node: str):
        T, g = self.scene.graph[node]
        m = self.scene.geometry[g].copy()
        m.apply_transform(T)
        return m

    def of(self, node: str, ys: np.ndarray) -> dict:
        from shapely.geometry import Polygon

        if node in self.cache:
            return self.cache[node]
        m = self.mesh(node)
        lo, hi = m.bounds[0][1], m.bounds[1][1]
        out = {}
        to2 = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)  # (x, y, z) -> (x, z)
        for y in ys:
            if y <= lo or y >= hi:
                continue
            s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
            if s is None:
                continue
            P, _ = s.to_2D(to_2D=to2)
            g = Polygon()
            for d in P.discrete:  # even-odd fill of the closed loops (holes included)
                if len(d) >= 3:
                    g = g.symmetric_difference(Polygon(d).buffer(0))
            if not g.is_empty:
                out[float(y)] = g
        self.cache[node] = out
        return out


def pose_affine(pose: dict, cad: dict) -> list[float]:
    """T = pose o cad^-1 in the XZ plane (axis_B = (0, -1, 0): +angle turns +x toward +z), shapely affine form."""
    assert abs(abs(pose["axis_B"][1]) - 1) < 1e-9 and abs(abs(cad["axis_B"][1]) - 1) < 1e-9
    s = -pose["axis_B"][1]  # +1 for axis -Y
    d = math.radians(s * (pose["angle_deg"] - cad["angle_deg"]))
    c, n = math.cos(d), math.sin(d)
    ox, oz = cad["origin_B"][0], cad["origin_B"][2]
    px, pz = pose["origin_B"][0], pose["origin_B"][2]
    return [c, -n, n, c, px - (c * ox - n * oz), pz - (n * ox + c * oz)]


def rot_affine(deg: float, pivot: tuple[float, float]) -> list[float]:
    d = math.radians(deg)
    c, n = math.cos(d), math.sin(d)
    return [c, -n, n, c, pivot[0] - (c * pivot[0] - n * pivot[1]), pivot[1] - (n * pivot[0] + c * pivot[1])]


def union_by_y(secs: list[dict]) -> dict:
    from shapely.ops import unary_union

    ys = sorted({y for s in secs for y in s})
    return {y: unary_union([s[y] for s in secs if y in s]) for y in ys}


def clash(a: dict, A: list[float] | None, b: dict, B: list[float] | None) -> tuple[float, float, list]:
    """(volume mm3, clearance mm, where) of two sectioned bodies under affine maps A, B."""
    from shapely import affinity

    v, d, where = 0.0, math.inf, []
    for y, ga in a.items():
        gb = b.get(y)
        if gb is None:
            continue
        if A:
            ga = affinity.affine_transform(ga, A)
        if B:
            gb = affinity.affine_transform(gb, B)
        if ga.distance(gb) > 50:
            d = min(d, 50.0)
            continue
        I = ga.intersection(gb)
        if I.area > 0:
            v += I.area * DY_MM
            c = I.centroid
            where.append((y, round(I.area, 3), round(c.x, 2), round(c.y, 2)))
        d = min(d, ga.distance(gb))
    return v, d, where


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--payload")
    ap.add_argument("--url")
    ap.add_argument("--mesh", default="px2_2026-12-04")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    P = json.loads(Path(a.payload).read_text()) if a.payload else fetch(a.url)
    pm = json.loads((WEB / "twin" / f"partmap_{a.mesh}.json").read_text())
    parts = json.loads((WEB / "meshes" / a.mesh / "parts.json").read_text())["parts"]
    box = {p["node"]: p["bbox_B"] for p in parts}
    pb = box[PIN]
    pivot = ((pb[0][0] + pb[1][0]) / 2, (pb[0][2] + pb[1][2]) / 2)  # bolt axis (its bbox centre in X, Z)

    S = Sections(a.mesh)
    sw = box[SWIVEL]
    ys = np.arange(math.floor(min(sw[0][1], -17.5)) + DY_MM / 2, max(sw[1][1], 17.5), DY_MM)
    lever_nodes = pm["parts"]["lever"]["nodes"]
    mid_nodes = pm["parts"]["midarm"]["nodes"]
    lever = union_by_y([S.of(n, ys) for n in lever_nodes])
    midarm = union_by_y([S.of(n, ys) for n in mid_nodes])
    swivel = S.of(SWIVEL, ys)
    reach = max(math.hypot(x - pivot[0], z - pivot[1]) for x in (sw[0][0], sw[1][0]) for z in (sw[0][2], sw[1][2])) + 5
    moving = {n for p in pm["parts"].values() for n in p["nodes"]}
    near = []
    for n, b in box.items():
        if n in moving or n in (SWIVEL, PIN) or any(k in n for k in SKIP_STATIC):
            continue
        if b[0][1] > sw[1][1] or b[1][1] < sw[0][1]:
            continue
        cx = min(max(pivot[0], b[0][0]), b[1][0])
        cz = min(max(pivot[1], b[0][2]), b[1][2])
        if math.hypot(cx - pivot[0], cz - pivot[1]) < reach:
            near.append(n)
    static = union_by_y([S.of(n, ys) for n in near])

    # 1. the swivel's own travel against the static parts (rearward = negative about axis -Y)
    def static_clear(psi):
        return clash(swivel, rot_affine(psi, pivot), static, None)

    stop = 0.0
    for psi in np.arange(0, -180.01, -0.5):
        v, d, _ = static_clear(psi)
        if v > 0 or d < STOP_MARGIN_MM:
            break
        stop = float(psi)
    stop_by = sorted((clash(swivel, rot_affine(stop - 0.5, pivot), S.of(n, ys), None)[1], n) for n in near)[:2]
    stop_by = [n for d, n in stop_by if d < STOP_MARGIN_MM]
    fwd = 0.0
    for psi in np.arange(0, 180.01, 0.5):
        v, d, _ = static_clear(psi)
        if v > 0 or d < STOP_MARGIN_MM:
            break
        fwd = float(psi)

    cad_l = pm["parts"]["lever"]["cad_pose"]
    lev = lambda al: pose_affine({**cad_l, "angle_deg": al}, cad_l)  # noqa: E731  the lever turns about its fixed pivot

    # 2. the table psi(alpha), alpha from the most open lever angle of the payload down to the rear stop
    al = [s["poses"]["lever"]["angle_deg"] for s in P["samples"] if s.get("poses", {}).get("lever")]
    a_hi, a_lo = max(al), min(al)
    grid = [float(x) for x in np.arange(math.floor(a_hi / ALPHA_STEP) * ALPHA_STEP, a_lo - 1e-9, -ALPHA_STEP)] + [float(a_lo)]

    def need(alpha, lo_bound):
        """Smallest rearward turn (>= lo_bound in magnitude) with clearance >= MARGIN_MM, or None."""
        A = lev(alpha)
        v, d, _ = clash(lever, A, swivel, rot_affine(lo_bound, pivot))
        if v == 0 and d >= MARGIN_MM:
            return lo_bound
        v, d, _ = clash(lever, A, swivel, rot_affine(stop, pivot))
        if v > 0 or d < MARGIN_MM:
            return None
        hi, lo = lo_bound, stop  # hi fails, lo passes
        while hi - lo > 0.05:
            m = (hi + lo) / 2
            v, d, _ = clash(lever, A, swivel, rot_affine(m, pivot))
            if v == 0 and d >= MARGIN_MM:
                lo = m
            else:
                hi = m
        return round(lo, 2)

    table, psi, reach_end = [], 0.0, None
    for alpha in grid:
        got = need(alpha, psi)
        if got is None:
            # no turn keeps the margin: the turn (between the last one and the stop) with the least interference,
            # then the most clearance; ties (0.5 mm3, 0.05 mm) go to the smaller turn
            reach_end = reach_end if reach_end is not None else alpha
            A = lev(alpha)
            best = None
            for q in np.arange(psi, stop - 1e-9, -0.5):
                v, d, _ = clash(lever, A, swivel, rot_affine(float(q), pivot))
                key = (round(v / 0.5), -round((d if v == 0 else 0) / 0.05))
                if best is None or key < best[0]:
                    best = (key, float(q))
            psi = best[1]
        else:
            psi = got
        A = lev(alpha)
        v, d, _ = clash(lever, A, swivel, rot_affine(psi, pivot))
        table.append({"lever_deg": round(alpha, 3), "swivel_deg": psi, "clearance_mm": round(d, 2) if v == 0 else 0.0, "interference_mm3": round(v, 1)})

    # 3. onset of the unavoidable clash (swivel at its rule angle), and the clash at each payload sample
    def at(alpha):
        p = psi_of(alpha)
        return clash(lever, lev(alpha), swivel, rot_affine(p, pivot))

    def psi_of(alpha):
        xs = [t["lever_deg"] for t in table][::-1]
        ps = [t["swivel_deg"] for t in table][::-1]
        return float(np.interp(alpha, xs, ps))

    onset = None
    hi_a, lo_a = None, None
    for t in table:
        if t["interference_mm3"] > 0:
            lo_a = t["lever_deg"]
            break
        hi_a = t["lever_deg"]
    if lo_a is not None and hi_a is not None:
        h, l = hi_a, lo_a
        while h - l > 0.01:
            m = (h + l) / 2
            if at(m)[0] > 0:
                l = m
            else:
                h = m
        onset = round((h + l) / 2, 2)

    samples = []
    cad_m = pm["parts"]["midarm"]["cad_pose"]
    for i, s in enumerate(P["samples"]):
        pl = s.get("poses", {}).get("lever")
        if not pl or pl["angle_deg"] > -100:
            continue
        p = psi_of(pl["angle_deg"])
        v, d, where = clash(lever, lev(pl["angle_deg"]), swivel, rot_affine(p, pivot))
        pmid = s["poses"].get("midarm")
        vm, dm, _ = clash(midarm, pose_affine(pmid, cad_m), swivel, rot_affine(p, pivot)) if pmid else (0.0, math.inf, [])
        rec = {"i": i, "u": s["u"], "phase": f"{s['phase']}.{s['segment']}", "lever_deg": round(pl["angle_deg"], 3), "swivel_deg": round(p, 2),
               "arm_clearance_mm": round(d, 2) if v == 0 else 0.0, "arm_interference_mm3": round(v, 1),
               "midarm_clearance_mm": round(dm, 2) if vm == 0 else 0.0, "midarm_interference_mm3": round(vm, 1)}
        if where:
            ys_hit = [w[0] for w in where]
            cx = sum(w[2] * w[1] for w in where) / sum(w[1] for w in where)
            cz = sum(w[3] * w[1] for w in where) / sum(w[1] for w in where)
            rec["where"] = {"y_mm": [min(ys_hit) - DY_MM / 2, max(ys_hit) + DY_MM / 2], "centroid_xz_mm": [round(cx, 2), round(cz, 2)],
                            "r_from_pivot_mm": round(math.hypot(cx - pivot[0], cz - pivot[1]), 2)}
        samples.append(rec)

    # the same clash with the swivel left at its CAD pose (what the viewer showed before this rule)
    v0 = clash(lever, lev(a_lo), swivel, None)[0]
    first0 = next((t["lever_deg"] for t in table if clash(lever, lev(t["lever_deg"]), swivel, None)[0] > 0), None)

    rule = {
        "format": "px2-swivel-rule", "version": 1, "tool": "px2_twin/web/3d/checks/swivel_clearance.py",
        "mesh": a.mesh, "frame": "B", "units": "mm, deg",
        "provenance": "display rule (not a simulation): geometry measured from the CAD export, the margin and the stop margin assumed",
        "part": SWIVEL, "nodes": [SWIVEL],
        "pivot": {"node": PIN, "origin_B": [round(pivot[0], 3), 0.0, round(pivot[1], 3)], "axis_B": [0.0, -1.0, 0.0],
                  "source": "M4x30#5 axis (its mesh bbox centre in X, Z); CAD mates Concentric29 + Coincident159, a free hinge with no limit mate"},
        "driver_part": "lever",
        "driver": "poses.lever.angle_deg (the payload's lever pose, the same channel that moves the arm)",
        "rule": (f"swivel turns rearward (negative about axis_B) by the smallest angle that keeps the arm (lever nodes) >= {MARGIN_MM} mm "
                 f"from HandleSwivel at that lever angle; monotone in the lever angle; never past its stop {stop} deg "
                 f"({STOP_MARGIN_MM} mm from the static handle parts); where no turn gives {MARGIN_MM} mm it takes the turn with the least interference (then the most clearance) and the clash is reported"),
        "margin_mm": MARGIN_MM, "stop_margin_mm": STOP_MARGIN_MM, "dy_mm": DY_MM,
        "travel_deg": {"rearward_stop": stop, "rearward_stop_against": stop_by, "forward_stop": fwd, "static_parts": near},
        "margin_lost_below_lever_deg": reach_end, "clash_onset_lever_deg": onset,
        "clash_at_rear_stop": next((r for r in samples if r["lever_deg"] == round(a_lo, 3)), None),
        "clash_if_swivel_static": {"from_lever_deg": first0, "at_rear_stop_mm3": round(v0, 1)},
        "table": table,
    }
    out = WEB / "twin" / f"swivel_rule_{a.mesh}.json"
    out.write_text(json.dumps(rule, indent=1) + "\n", encoding="utf-8", newline="\n")
    rep = {k: v for k, v in rule.items() if k != "table"}
    rep["samples"] = samples
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: rep[k] for k in ("travel_deg", "margin_lost_below_lever_deg", "clash_onset_lever_deg", "clash_at_rear_stop", "clash_if_swivel_static")}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
