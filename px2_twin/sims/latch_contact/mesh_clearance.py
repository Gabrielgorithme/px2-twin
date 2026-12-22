"""TRIG-INSERT: sear / trigger interpenetration measured on the CAD meshes, posed as the twin draws them.

For each state (sear angle, trigger angle, in the latch sim's degrees: the twin shows -deg about -y, the sear mesh at
reference -2.7905 deg (cad_contact.sear_ref_deg, from the CAD nose dowel; 0.2902 before CAD-RESYNC-NEXT), the trigger mesh at reference 0), the meshes of the sear (Sear + SearRoller) and of
the trigger (TriggerLeft + TriggerRight + TriggerReleaseBlock) are cut at y layers across the roller's width and the
trigger's thickness, turned about their pivots, and the deepest penetration of one section into the other is measured
(largest distance of a vertex of one, inside the other, to the other's boundary). Geometry only, from the export.

    python -m px2_twin.sims.latch_contact.mesh_clearance <build json with lc.frames> [--pack trigger_pack.json]
"""

from __future__ import annotations

import json
import math
import sys
from typing import Any

import numpy as np

from px2_twin.sims.latch_contact import cad_contact as CC

SEAR_GROUP = ("Sear#1", "SearRoller#1")
TRIG_GROUP = CC.TRIGGER_NODES
Y_LAYERS = tuple(np.round(np.arange(-5.0, 5.01, 0.5), 3))


def _sections(sc, nodes, ys):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    out = {}
    for y in ys:
        parts = []
        for n in nodes:
            m = CC._mesh(sc, n)
            if not (m.bounds[0][1] < y < m.bounds[1][1]):
                continue
            s = m.section(plane_origin=[0.0, y, 0.0], plane_normal=[0.0, 1.0, 0.0])
            if s is None:
                continue
            ps = sorted([Polygon(np.asarray(l)[:, [0, 2]]).buffer(0) for l in s.discrete], key=lambda p: -p.area)
            g = Polygon()
            for p in ps:
                g = g.difference(p) if (not g.is_empty and g.contains(p.representative_point())) else g.union(p)
            parts.append(g)
        if parts:
            out[y] = unary_union(parts)
    return out


def _depth(a, b) -> float:
    """Deepest vertex of a inside b (distance to b's boundary) or of b inside a; 0 when they do not overlap."""
    from shapely import contains_xy, distance
    from shapely.geometry import Point

    if not a.intersects(b) or a.intersection(b).area < 1e-9:
        return 0.0
    d = 0.0
    for p, q in ((a, b), (b, a)):
        rings = [p] if not hasattr(p, "geoms") else list(p.geoms)
        V = np.vstack([np.asarray(r.exterior.coords) for r in rings] +
                      [np.asarray(i.coords) for r in rings for i in r.interiors])
        inside = contains_xy(q, V[:, 0], V[:, 1])
        if inside.any():
            bd = q.boundary
            d = max(d, max(bd.distance(Point(v)) for v in V[inside]))
    return d


class Meshes:
    def __init__(self, mesh_set: str = CC.MESH_SET, pivots_B: dict[str, Any] | None = None):
        spec = json.loads((CC.REPO / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))
        piv = pivots_B or spec["pivots_B"]
        pm = json.loads((CC.REPO / "px2_twin/web/3d/twin" / f"partmap_{mesh_set}.json").read_text(encoding="utf-8"))
        self.sear_ref = float(pm["parts"]["sear"]["cad_pose"]["angle_deg"])
        self.trig_ref = CC.TRIGGER_REF_DEG
        self.S = tuple(piv["sear"])
        self.T = tuple(piv["trigger"])
        sc = CC._scene(mesh_set)
        self.sear = _sections(sc, SEAR_GROUP, Y_LAYERS)
        self.trig = _sections(sc, TRIG_GROUP, Y_LAYERS)

    def depth(self, sear_deg: float, trigger_deg: float) -> tuple[float, float | None]:
        """(deepest penetration mm, its y) with the sear at sear_deg and the trigger at trigger_deg (sim degrees)."""
        from shapely import affinity

        # sim deg d is turned clockwise in (x, z) by d; the CAD body lies at sim deg -ref (sear), 0 (trigger)
        a_s = -(sear_deg + self.sear_ref)
        a_t = -(trigger_deg + self.trig_ref)
        best, at = 0.0, None
        for y, s in self.sear.items():
            t = self.trig.get(y)
            if t is None:
                continue
            dd = _depth(affinity.rotate(s, a_s, origin=self.S), affinity.rotate(t, a_t, origin=self.T))
            if dd > best:
                best, at = dd, y
        return best, at


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    d = json.loads(open(argv[0], encoding="utf-8").read())
    M = Meshes()
    rows = []
    for f in d["lc"]["frames"]:
        dep, y = M.depth(f["sear_deg"], f["trigger_deg"])
        rows.append((f["phase"], f["t_mm"], f["sear_deg"], f["trigger_deg"], dep, y))
    worst = max(rows, key=lambda r: r[4])
    by = {}
    for r in rows:
        by[r[0]] = max(by.get(r[0], 0.0), r[4])
    print(json.dumps({"frames": len(rows), "worst": worst, "worst_by_phase_mm": by}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
