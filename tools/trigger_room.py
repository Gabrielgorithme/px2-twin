"""TRIGGER-TOUCH: room between the cocking lever's mid arms and the trigger at the rear stop, from a twin mesh set or his CAD's triangles.

    python -m tools.trigger_room --mesh px2_2027-01-01_trim
    python -m tools.trigger_room --npz C:/PX2work/sw_jobs/<ID>/tess.npz          # {part: triangles}, stowed, as docs/cad/GUIDE-PAD/tess.py

He pulls the lever hard to the rear stop just after the nut has taken the string. An arm that pushes the trigger then can let the full draw go. The
drawn gap was 0.54 mm until 12-16, when SEAR-BUSH turned the trigger's rest 0.80 deg forward, and zero after it.

Both parts are cut at the heights they share and the arms are moved along tools/pad_room.py's path over the last 5 mm to the stop. The trigger
stands as drawn (rest -0.80 deg); the bench rest (-1.07, never past -1.10), play, his pull and tolerances are inside NEED: what the drawn gap must be at the
stop for 0.5 mm to be left in the worst case (docs/cad/TRIGGER-TOUCH/touch.json). Simulated on CAD geometry. Frame B, mm."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import shapely
import trimesh
from shapely import affinity

from tools import pad_room as R

NEED = {"toe": 2.5, "front": 1.9, "nose": 1.25}
ZONE = {"toe": shapely.box(-219, -46, -200, -36), "front": shapely.box(-222, -36, -200, -10.5), "nose": shapely.box(-205, -10.5, -185, 12)}
ARM = ("PlateMidarm",)
TRIGGER = ("TriggerLeft", "TriggerRight", "TriggerReleaseBlock")
LAYERS = [s * y for y in (0.6, 1.6, 2.6, 3.6, 4.6, 5.2) for s in (1, -1)]
BACK = (0.0, 0.1, 0.2, 0.45, 1.0, 2.0, 3.0, 4.0, 5.0)                # mm before the rear stop


def layer(tri, y: float):
    """outline of one part at height y; triangles (n, 3, 3)"""
    m = trimesh.Trimesh(np.asarray(tri, float).reshape(-1, 3), np.arange(len(tri) * 3).reshape(-1, 3), process=False)
    m.merge_vertices(digits_vertex=4)
    if not m.bounds[0][1] < y < m.bounds[1][1]:
        return shapely.Polygon()
    s = trimesh.intersections.mesh_plane(m, [0, 1, 0], [0, y, 0])[:, :, [0, 2]]
    faces = shapely.get_parts(shapely.polygonize([shapely.union_all(shapely.set_precision(shapely.linestrings(s), 1e-3))]))
    a, b = s[:, 0], s[:, 1]

    def solid(p):                                                    # an odd number of outlines to its right
        c = (a[:, 1] > p.y) != (b[:, 1] > p.y)
        return (a[c, 0] + (p.y - a[c, 1]) * (b[c, 0] - a[c, 0]) / (b[c, 1] - a[c, 1]) > p.x).sum() % 2
    return shapely.union_all([f for f in faces if solid(f.representative_point())])


def room(parts: dict) -> dict:
    """{place: {mm before the rear stop: least gap}}; parts: {name: triangles in frame B, stowed}"""
    def of(names):
        return [t for n, t in parts.items() if n.replace("~", "/").split("/")[-1].startswith(names)]
    arms, trig = of(ARM), of(TRIGGER)
    if len(arms) != 2 or len(trig) != 3:
        raise ValueError(f"2 mid arms and 3 trigger parts expected, found {len(arms)} and {len(trig)}")
    F0 = R.frames(*R._PATH[-1])["midarm"]
    out = {z: {b: 9.0 for b in BACK} for z in ZONE}
    for y in LAYERS:
        A, T = (shapely.union_all([layer(t, y) for t in g]) for g in (arms, trig))
        for z, box in ZONE.items():
            t = T.intersection(box)
            if t.is_empty:
                continue
            for b in BACK:
                F = R.frames(R.STOP + b, 0.0)["midarm"]
                a = affinity.translate(affinity.rotate(A, F[2] - F0[2], origin=F0[:2]), F[0] - F0[0], F[1] - F0[1])
                out[z][b] = min(out[z][b], float(a.distance(t)))
    return out


def faults(r: dict) -> list[str]:
    return [f"{z}: {g:.2f} mm at {b:g} mm before the rear stop, {NEED[z]:.2f} needed" for z, row in r.items() for b, g in row.items() if g < NEED[z] - 0.02]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh")
    ap.add_argument("--npz")
    a = ap.parse_args()
    r = room(R.mesh_parts(a.mesh) if a.mesh else dict(np.load(Path(a.npz))))
    for z, row in r.items():
        print(z, "need", NEED[z], {b: round(g, 3) for b, g in row.items()})
    bad = faults(r)
    print("\n".join(bad) or "ok")
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
