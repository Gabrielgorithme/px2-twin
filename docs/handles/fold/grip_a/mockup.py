"""HANDLE-GRIP: the grip to hold, two printed halves split down the middle (y 0), each flat on its split face -> C:/PX2work/scratch/grip/mockup/*.stl

The raised handle, grip down, with the bow body, the links, the thumb lever at rest and the knurl, and of the bow in front: the side plates, the trigger at rest and the
end of the cocking arm at rest, all in their real places, so the finger can be tried. Nothing moves. What a printer can't hang in the air is filled: the pockets in the
bones, the slits between the layers, the room between the long links, and the slots where the bow's plates go. Outside as designed.
Screws: his three M5x20 from the left; clear holes 5.3 in the left half, 4.5 in the right one, where the screw cuts its own thread.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/grip_a/mockup.py"""
import json
from pathlib import Path

import manifold3d as mf
import numpy as np
import shapely
import trimesh
from shapely.geometry import box
from shapely.ops import unary_union

import grip_a as A
import grip_p as P
from swing import his_bow, load
from grip_a import D, L, plate, tri

OUT = Path("C:/PX2work/scratch/grip/mockup")
FRONT = -186.0                                                    # the bow is cut off here, in front of the trigger
HIS = ("SliderBody_", "MirrorSliderBody_", "Trigger" + "Left", "TriggerRight", "PlateArm")
SKIP = ("clamp screw", "set screw", "crank pin")
BED = 256.0


def section(k, y):
    """side view of a solid at height y"""
    q = k.transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]], float)).slice(y).to_polygons()      # y up; mirrored inside out, which a slice does not mind
    g = shapely.geometry.Polygon()
    for r in q:
        g = g.symmetric_difference(shapely.geometry.Polygon(r).buffer(0))
    return g


def half(N, s):
    n, no = ("left", "right") if s > 0 else ("right", "left")
    keep = [k for m, k in N.items() if not m.startswith(SKIP) and not m.endswith(no)]
    k = mf.Manifold.batch_boolean(keep, mf.OpType.Add)
    side = lambda g, a, b: plate(g, a, b, s)
    bone = L.bone().buffer(0.0)
    grip = (N["core"] + N[f"bone {n}"]).hull() ^ side(bone, 0, 4.3)
    body = []                                                      # the bow's plates, the lever's pocket and the screws go there: solid under whatever is above
    for y in (11.0, 12.5, 16.0, 19.5):
        b = section(N[f"body {n}"], s * y).buffer(0.8).buffer(-0.8)
        body += [side(unary_union([shapely.geometry.Polygon(q.exterior) for q in P.geoms(b)]), 0, y)]
    fill = [side(bone, 4.1, 9.0) ^ A.big(N[f"bone {n}"]).hull(), grip, *body, side(unary_union([L.long_link(), L.ear_full(), L.short_link(), L.lever()]), 0, 9.6)]
    fill += [side(P.to_xz(g).buffer(0.05), 0, y + 0.05) for gs, y in P.hollows() for g in gs]
    for f in fill:
        k = k + f
    inside = mf.Manifold.cube([400, 60, 400]).translate([-460, 0 if s > 0 else -60, -250])
    k = k ^ inside
    for c in L.screw_at():
        k = k - (side(L.circ(c, 2.65), -1, 40) if s > 0 else side(L.circ(c, 2.25), -1, 11.2))
        if s > 0:
            k = k - side(L.circ(c, D["screw_head_d"] / 2 + 0.3), D["plate_out"], 40)
    for m, q in his_bow()[0].items():                              # the bow in front: each part, solid down to the split
        if not m.startswith(HIS):
            continue
        y0, y1 = sorted(abs(v) for v in (q.bounding_box()[1], q.bounding_box()[4]))
        if (q.bounding_box()[1] + q.bounding_box()[4]) * s < 0:
            continue
        g = section(q, s * (y0 + y1) / 2).buffer(0.4).buffer(-0.4)
        g = unary_union([shapely.geometry.Polygon(r.exterior) for r in P.geoms(g)]).intersection(box(-400, -200, FRONT, 60))
        k = k + ((q + side(g, 0, (y0 + y1) / 2)) ^ side(box(-400, -200, FRONT, 60), 0, 60))
    # sealed bubbles inside are filled: only the outermost shell stays
    m = tri(A.big(k).simplify(0.01))
    shells = m.split(only_watertight=True)
    m = max(shells, key=lambda q: abs(q.volume)) if len(shells) else m
    return A.big(A.man(m))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    N, o = load(), {}
    for s, n in ((1, "left"), (-1, "right")):
        k = half(N, s)
        # split face down on the bed: y -> up; the grip along the bed
        m = tri(k)
        v = np.asarray(m.vertices)
        m.vertices = np.c_[v[:, 0], -s * v[:, 2], s * v[:, 1]]      # a turn about x, no mirror image
        m.vertices -= [m.bounds[:, 0].mean(), m.bounds[:, 1].mean(), m.bounds[0, 2]]
        f = OUT / f"grip_{n}_half.stl"
        m.export(f)
        q = trimesh.load(f)
        q.merge_vertices(digits_vertex=5)
        nz, c, a = q.face_normals[:, 2], q.triangles_center[:, 2], q.area_faces
        o[n] = {"file": f.as_posix(), "closed": bool(A.man(q).volume() > 0), "pieces": sum(p.volume() > 0.01 for p in A.man(q).decompose()), "size_mm": np.ptp(q.bounds, axis=0).round(1).tolist(), "fits_the_bed": bool((np.ptp(q.bounds, axis=0) <= BED).all()),
                "on_the_bed_mm2": round(float(a[(nz < -0.99) & (c < 0.01)].sum())), "hanging_steeper_than_45_deg_mm2": round(float(a[(nz < -0.75) & (c > 0.3)].sum())), "cm3": round(q.volume / 1e3, 1)}
        h = (nz < -0.75) & (c > 0.3)
        o[n]["hanging_at_height_mm2"] = {str(z): round(float(a[h & (c >= z) & (c < z + 2)].sum())) for z in range(0, 24, 2) if a[h & (c >= z) & (c < z + 2)].sum() > 5}
    Path(__file__).with_name("mockup.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=1))


if __name__ == "__main__":
    main()
