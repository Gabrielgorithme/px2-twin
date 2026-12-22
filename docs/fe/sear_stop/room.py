"""SEAR-STOP-RESOLVE step 3: room for the two proposed additions on the sear's cheeks (no CAD edit).
  corner: the -Y cheek's nose-arm corner R0.75 -> R1.5 (part of the pocket between the nose lug and the stop lug);
  axle:   the axle lugs' outer radius 2.0 -> 2.2 mm (both cheeks).
Each addition (2D, frame B, the sear's export pose) is swept about the pivot over the sear's travel (SEAR-CAD's -3.5 to
+48.5 deg, 0.5 deg steps) and compared with every other part's section at the cheek's own levels |y| 3.55..5.2 in the
active twin mesh set, each part at its latched pose. "now" = the same distance for the present cheek outline.
    python -m docs.fe.sear_stop.room [mesh set]   -> docs/fe/sear_stop/room.json
Labels: geometry measured (CAD read-back outline, twin meshes); clearances simulated 2D (other parts not moved)."""
import json
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from docs.fe.sear_stop.stop import AXLE, PS  # noqa: E402
from tools.fe import twin  # noqa: E402

RIDE = ("Sear#", "SearRoller", "SearNeedle", "SearRollerAxle")   # turn with the sear


def outline():
    J = json.loads((ROOT / "docs" / "sear_cad" / "sear_rb_s20_outlines.json").read_text())
    return Polygon(J["cheek_m"]).buffer(0)


def additions(R=1.5, lug=2.2):
    ck = outline()
    f = ck.buffer(R, 64).buffer(-R, 64).difference(ck).intersection(Point(-192.65, 18.45).buffer(0.75, 64))
    f = max(getattr(f, "geoms", [f]), key=lambda g: g.area)
    a = Point(AXLE).buffer(lug, 96).difference(ck).buffer(-0.002).buffer(0.002)
    return {"corner": f, "axle": max(getattr(a, "geoms", [a]), key=lambda g: g.area)}


def sweep(g):
    return unary_union([affinity.rotate(g, a, origin=tuple(PS)) for a in np.arange(-3.5, 48.51, 0.5)])


def main(ms=None):
    info = twin.mesh_set_info(ms)
    add = additions()
    sw = {k: sweep(g) for k, g in add.items()}
    sw["present cheek"] = sweep(outline())
    rows = []
    for node in sorted(twin._parts(info)):
        if node.startswith(RIDE):
            continue
        m = twin.part_mesh(node, ms)
        lo, hi = m.bounds
        if hi[0] < PS[0] - 16 or lo[0] > PS[0] + 16 or hi[2] < PS[1] - 16 or lo[2] > PS[1] + 16:
            continue
        for side in (-1, 1):
            segs = []
            for y in np.arange(3.55, 5.21, 0.33):
                if lo[1] < side * y < hi[1]:
                    s = m.section([0, 1, 0], [0, side * y, 0])
                    if s is not None:
                        segs += [LineString(np.asarray(p)[:, [0, 2]]) for p in s.discrete]
            if segs:
                g = unary_union(segs)
                d = {k: round(float(s.distance(g)), 3) for k, s in sw.items()}
                if min(d["corner"], d["axle"]) < 3.0:
                    rows.append({"part": node, "side": "+y" if side > 0 else "-y", **d})
    out = {"_labels": " ".join(__doc__.split("Labels: ")[1].split()), "mesh_set": str(info.get("name") or info.get("mesh_set")),
           "added_area_mm2": {k: round(g.area, 3) for k, g in add.items()}, "distance_mm": rows}
    (Path(__file__).parent / "room.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        print(r)
    print(out["mesh_set"], out["added_area_mm2"], add["corner"].bounds, add["axle"].bounds)


if __name__ == "__main__":
    main(*sys.argv[1:2])
