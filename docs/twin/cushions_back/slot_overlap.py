"""CUSHIONS-BACK: how far each plastic slider, as drawn, cuts into the plate its slot is in, over the whole timeline.

    python docs/twin/cushions_back/slot_overlap.py <timeline.json> [mesh id]

Independent of the angle check (tools/twin_motion_check.py --cock): it uses no slot centreline and no slider axis, only
sections of the CAD meshes (slider and SliderBody plates) at several y levels, the slider moved by the drawn pose.
Prints, per slider, the greatest depth of a slider point inside a plate (mm) "along the slot" (its own pose) and "rigid
with the carriage" (the fault). The timeline: tools/twin_motion_check.py --save-payload."""
import json
import sys
from pathlib import Path

import numpy as np
import shapely
import trimesh
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools.twin_cushions import PARTS  # noqa: E402


def section(mesh, y):
    s = mesh.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    if s is None:
        return None
    out = Polygon()
    for r in s.discrete:
        if len(r) > 3:
            out = out.symmetric_difference(Polygon(np.asarray(r)[:, [0, 2]]).buffer(0))
    return out


def move(g, pose, cad):
    g = affinity.rotate(g, pose["angle_deg"] - cad["angle_deg"], origin=(cad["origin_B"][0], cad["origin_B"][2]))
    return affinity.translate(g, pose["origin_B"][0] - cad["origin_B"][0], pose["origin_B"][2] - cad["origin_B"][2])


def main(payload, mesh_id="px2_2026-12-22"):
    S = json.loads(Path(payload).read_text(encoding="utf-8"))["samples"]
    P = json.loads((REPO / f"px2_twin/web/3d/twin/partmap_{mesh_id}.json").read_text(encoding="utf-8"))["parts"]
    sc = trimesh.load(str(REPO / "data/meshes" / mesh_id / "px2.glb"), force="scene", process=False)

    def body(n):
        tf, g = sc.graph[n]
        m = sc.geometry[g].copy()
        m.apply_transform(tf)
        m.merge_vertices()
        return m

    plates = [body(n) for n in sc.graph.nodes_geometry if "SliderBody" in n]
    for pid in PARTS:
        for n in P[pid]["nodes"]:
            m = body(n)
            y0, y1 = m.bounds[:, 1]
            worst = {"along the slot": (0.0, "-"), "rigid with the carriage": (0.0, "-")}
            seen = 0
            for y in np.linspace(y0, y1, 12)[1:-1]:
                a = section(m, y)
                b = [q for q in (section(p, y) for p in plates if p.bounds[0, 1] < y < p.bounds[1, 1]) if q is not None]
                if a is None or not b:
                    continue
                seen += 1
                wall = unary_union(b)
                for s in S:
                    for how, part in (("along the slot", pid), ("rigid with the carriage", "carriage")):
                        g = move(a, s["poses"][part], P[part]["cad_pose"])
                        pts = shapely.points(shapely.get_coordinates(g.segmentize(0.2)))
                        ins = pts[shapely.contains(wall, pts)]
                        d = float(shapely.distance(wall.boundary, ins).max()) if len(ins) else 0.0
                        if d > worst[how][0]:
                            worst[how] = (d, f"{s['phase']}.{s['segment']} y {y:.1f}")
            print(f"{n:36s} levels in a plate {seen:2d}  " + "  ".join(f"{k}: {v[0]:.3f} mm ({v[1]})" for k, v in worst.items()), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
