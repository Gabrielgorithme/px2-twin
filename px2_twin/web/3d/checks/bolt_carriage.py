"""BOLT-CARRIAGE: the carriage's own outline under the bolt, cut from the CAD export, for the rule "a bolt is on the rail
only where the carriage is clear of it" (px2_twin/core/bolt_carriage.py, read by the timeline and by Play).

At heights y across the bolt (vanes included) every part of the drawn carriage is cut in x-z; the convex hull of the cut
is stored in the carriage's frame (rear pin at 0, 0; upright). The rule needs only the highest point of the turned
carriage at each y, and a set's highest point is its hull's, so nothing is lost. CAD geometry, no simulation.

    python px2_twin/web/3d/checks/bolt_carriage.py --mesh px2_2027-01-01_rear          # writes px2_twin/core/bolt_carriage.json
    python px2_twin/web/3d/checks/bolt_carriage.py --mesh px2_2027-01-01_rear --check  # exit 1 if the committed file is stale
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.ops import unary_union

sys.path[:0] = [str(Path(__file__).resolve().parents[4]), str(Path(__file__).resolve().parent)]
import small_movers as sm  # noqa: E402

from px2_twin.core.bolt_carriage import DATA, HALF_WIDTH_MM  # noqa: E402

STEP_MM = 0.25
CHECK_MM = 2e-3


def build(mesh_id: str) -> dict:
    G = sm.Geo(mesh_id)
    c = G.map["parts"]["carriage"]
    o, a = c["cad_pose"]["origin_B"], c["cad_pose"]["angle_deg"]
    layers = []
    for y in np.arange(-HALF_WIDTH_MM, HALF_WIDTH_MM + 1e-9, STEP_MM):
        g = unary_union([G.section(n, float(y)) for n in c["nodes"]])
        if g.is_empty:
            continue
        h = affinity.translate(affinity.rotate(g, -a, origin=(o[0], o[2])), -o[0], -o[2]).convex_hull
        layers.append({"y": round(float(y), 3), "xz": [[round(float(v), 4) for v in p] for p in h.exterior.coords[:-1]]})
    return {"mesh": mesh_id, "source": G.mesh.manifest["source"], "frame": "carriage: rear pin at (0, 0), upright (tilt 0), x forward, z up, mm",
            "what": "convex hull of the drawn carriage's x-z cut at each y (px2_twin/web/3d/checks/bolt_carriage.py)",
            "provenance": "cad_read", "nodes": list(c["nodes"]), "layers": layers}


def same(a: dict, b: dict) -> bool:
    if a["mesh"] != b["mesh"] or a["nodes"] != b["nodes"] or [q["y"] for q in a["layers"]] != [q["y"] for q in b["layers"]]:
        return False
    # the hulls' reach in 72 directions: vertices may come in another order or split differently
    t = np.radians(np.arange(0, 360, 5))
    d = np.array([np.cos(t), np.sin(t)])
    return all(np.abs((np.array(p["xz"]) @ d).max(0) - (np.array(q["xz"]) @ d).max(0)).max() <= CHECK_MM
               for p, q in zip(a["layers"], b["layers"]))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    r = build(a.mesh)
    if a.check:
        ok = DATA.exists() and same(r, json.loads(DATA.read_text(encoding="utf-8")))
        print("up to date" if ok else "STALE")
        return 0 if ok else 1
    DATA.write_text(json.dumps(r, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {DATA} ({len(r['layers'])} layers); DATA_SHA256 in px2_twin/core/bolt_carriage.py must be "
          f"{hashlib.sha256(DATA.read_bytes()).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
