"""HANDLE-MILL-PLAN: the FINAL grip halves as one exact solid each, everything CHANGES.md section 1 lists -> scratch/mill_plan/final_bone_<side>.step and .brep (half's place in the handle's frame, both on +y). To compare a drawn half with.
bones.py's solid with the web at 0.82 (run-out 1.55), then: longer crank window, no R1 round on the first slot's edge beside the web, upper hollow gone, the others 5.0 deep, head seats 10.2, holes 5.3, taps 7.8, the stop face's outer edge R0.5.
Not in it: the R0.5 at the foot of the stub behind the lever pocket (left), threads (tap holes 4.2 wide), the knurl.
Run: python exact.py left right (about 10 minutes each); python exact.py --check left right: against halves.py's meshes bone_<side>.stl"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import bones as Q  # noqa: E402
import gmsh  # noqa: E402

M, OUT, occ, S, Z, U = Q.M, Q.OUT, Q.occ, Q.S, Q.Z, Q.U
M.OUT_BY = 1.55
M.relief.cache_clear()
_s = importlib.util.spec_from_file_location("geo1", HERE.parent / "bones_1/geo.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)
K.WORK = OUT / "mb1"
place = lambda g: shapely.transform(g, lambda p: M.O + p[:, :1] * M.X + p[:, 1:] * M.Zv)      # the half's own side view -> the solver's frame
TOP = -21.0                                                        # the face that stops the handle under the bow body


def disc(p, d, y0, y1):
    return S.cyl(M.O + p[0] * M.X + p[1] * M.Zv, d / 2, y0, y1)


def broken(b, r=0.5):
    """the stop face's outer edge (|y| 6.9), sharp and pressed on the bow body's flat underside, broken by a round r: along the flat (x -318 forward to -292.89) and round its front end (arc to (-291.27, -21.28)). Cut with a tool: gmsh's own fillet fails on this solid"""
    y, x0, dx, dz, e = 6.9, -292.89, 1.62, 0.28, 0.3
    R = (dx * dx + dz * dz) / (2 * dz)                             # the arc leaves the flat without a corner

    def profile():
        q = [occ.addPoint(x0, *a) for a in ((y - r, TOP), (y, TOP - r), (y + e, TOP - r), (y + e, TOP + e), (y - r, TOP + e), (y - r, TOP - r))]
        n = [occ.addCircleArc(q[0], q[5], q[1])] + [occ.addLine(q[k], q[(k + 1) % 5]) for k in range(1, 5)]
        return [(2, occ.addPlaneSurface([occ.addCurveLoop(n)]))]
    a = occ.extrude(profile(), -318.0 - x0, 0, 0)
    c = occ.revolve(profile(), x0, 0, TOP - R, 0, 1, 0, float(np.arcsin(dx / R)) + 0.02)
    for t in (a, c):
        b = S.cut(b, [q for q in t if q[0] == 3])
    return b


def finish(b, side):
    import reserve as V                                             # its longer slots are in the outlines since Q.longer
    old = K.solid("HandleBone" + side.capitalize())
    vol = lambda: round(sum(occ.getMass(3, e[1]) for e in b), 2)
    log = [("bones.py, web 0.82", vol())]
    slot, room = U.L.key_slot(), M.relief(0)
    web = slot.buffer(1.1, 32).difference(slot).difference(room).intersection(room.buffer(2.2, 32)).buffer(-0.01)
    web = max(getattr(web, "geoms", [web]), key=lambda g: g.area)
    b = S.fuse(b, Z.exact(web, 8.0, 9.2))
    log.append(("web's edge square", vol()))
    if side == "left":
        b = S.cut(b, Z.exact(V.window(), 3.0, 9.3))
        log.append(("crank window", vol()))
    H = K.hollows(old)
    assert len(H) == 3
    for i, p in enumerate(H):
        b = S.fuse(b, Z.exact(place(p.buffer(0.1).simplify(0.01)), 4.2 if i == 0 else 9.2, 10.1))
    log.append(("hollows", vol()))
    for p in K.SCREWS:
        if side == "left":
            b = S.cut(S.fuse(b, disc(p, 9.2, 9.1, 10.2)), disc(p, 5.3, 0, 11.2))
        else:
            b = S.cut(b, disc(p, 4.2, 3.2, 12.0))
    log.append(("screws", vol()))
    b = broken(b)
    log.append(("stop edge R0.5", vol()))
    return b, log


def save(b, name):
    occ.synchronize()
    v = [occ.getMass(3, e[1]) for e in b]
    k = b[int(np.argmax(v))]
    occ.remove([e for e in occ.getEntities(3) if e != k], recursive=True)
    occ.synchronize()
    print(name, "mm3", round(max(v), 1), "pieces", np.round(sorted(v)[::-1], 3)[:5], "faces", len(gmsh.model.getEntities(2)), flush=True)
    gmsh.write(str(OUT / f"{name}.brep"))
    if not name.startswith("base"):
        gmsh.write(str(OUT / f"{name}.step"))
    gmsh.finalize()


def check(side):
    """distance from the mesh's corners to the exact solid's faces' triangles and back, sampled; where they differ by more than 0.05"""
    import trimesh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(OUT / f"final_bone_{side}.brep"))
    gmsh.model.occ.synchronize()
    vol = gmsh.model.occ.getMass(*gmsh.model.getEntities(3)[0])
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 40)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 2.0)
    gmsh.model.mesh.generate(2)
    f = OUT / f"final_bone_{side}.stl"
    gmsh.write(str(f))
    gmsh.finalize()
    a = trimesh.load(f)
    v = a.vertices
    a = trimesh.Trimesh(np.c_[(v[:, [0, 2]] - M.O) @ M.X, (v[:, [0, 2]] - M.O) @ M.Zv, v[:, 1]], a.faces)
    b = trimesh.load(OUT / f"bone_{side}.stl")
    o = {"exact_mm3": round(vol, 1), "mesh_mm3": round(abs(b.volume), 1)}
    rng = np.random.default_rng(1)
    for k, (p, q) in {"exact_to_mesh": (a, b), "mesh_to_exact": (b, a)}.items():
        s, _ = trimesh.sample.sample_surface(p, 60000, seed=1)
        s = np.concatenate([trimesh.proximity.closest_point(q, c)[1] for c in np.array_split(s, 60)]), s
        d, s = s
        far = s[d > 0.05]
        spots = []
        while len(far) and len(spots) < 12:
            m = np.linalg.norm(far - far[0], axis=1) < 4
            spots.append({"about_x_z_y": np.round(far[m].mean(0), 1).tolist(), "points": int(m.sum())})
            far = far[~m]
        o[k] = {"median": round(float(np.median(d)), 3), "over_0.05_pct": round(100 * float((d > 0.05).mean()), 2), "largest": round(float(d.max()), 2), "where_over_0.05": sorted(spots, key=lambda r: -r["points"])}
    print(side, json.dumps(o), flush=True)
    return o


if __name__ == "__main__":
    sides = [a for a in sys.argv[1:] if not a.startswith("--")] or ["left", "right"]
    if "--check" in sys.argv:
        f = HERE / "exact.json"
        o = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        o |= {s: check(s) for s in sides}
        f.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
        sys.exit()
    for side in sides:
        if not (OUT / f"base_final_{side}.brep").exists():
            S.begin(side)
            save(Q.bone(side), f"base_final_{side}")
        import reserve as V
        b = Q.longer(f"final_{side}")
        b, log = finish(b, side)
        for r in log:
            print("  ", *r, flush=True)
        save(b, f"final_bone_{side}")
