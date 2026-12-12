"""CAD-SYNC2: TWIN-12 midarm shank scan (f = 1/A + |e| c / I per station) on a STEP of the drawn plate (part frame).
Stations normal to the crank->rear pin line, from R3.5 off the crank pin to R4.75 off the rear pin, step 0.05 mm."""
import sys, json, numpy as np, gmsh, trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union

def mesh_step(path, size=0.25):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(path); gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", size); gmsh.option.setNumber("Mesh.MeshSizeMin", size/4)
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes(); xyz = xyz.reshape(-1, 3)
    idx = {t: i for i, t in enumerate(tags)}
    _, _, en = gmsh.model.mesh.getElements(2)
    tri = np.array([idx[t] for t in en[0]]).reshape(-1, 3)
    gmsh.finalize()
    return trimesh.Trimesh(xyz, tri, process=True)

def scan(m, crank, rear, step=0.05):
    crank, rear = np.array(crank + [0.0]), np.array(rear + [0.0])
    L = np.linalg.norm(rear - crank); u = (rear - crank) / L; t = np.array([-u[1], u[0], 0.0])
    best = None; amin = None
    for s in np.arange(3.5, L - 4.75 + 1e-9, step):
        o = crank + s * u
        sec = m.section(plane_origin=o, plane_normal=u)
        if sec is None: continue
        polys = []
        for ent in sec.discrete:
            P = np.asarray(ent)
            q = np.c_[(P - o) @ t, P[:, 2]]
            if len(q) >= 3: polys.append(Polygon(q).buffer(0))
        # even-odd union: outer loops minus holes
        polys.sort(key=lambda p: -p.area)
        reg = None
        for p in polys:
            if reg is None: reg = p
            elif reg.contains(p.representative_point()) and reg.buffer(-1e-6).contains(p): reg = reg.difference(p)
            else: reg = reg.union(p)
        if reg is None or reg.area < 1e-6: continue
        tri = trimesh.creation.triangulate_polygon if False else None
        from shapely.geometry.polygon import orient
        A = reg.area; tc = reg.centroid.x; I = 0.0
        for g in (reg.geoms if hasattr(reg, "geoms") else [reg]):
            g = orient(g, 1.0)
            for ring in [g.exterior] + list(g.interiors):
                x, y = np.array(ring.coords).T
                cr = x[:-1] * y[1:] - x[1:] * y[:-1]
                I += np.sum(cr * (x[:-1]**2 + x[:-1]*x[1:] + x[1:]**2)) / 12.0
        I_c = I - A * tc**2
        c = max(abs(reg.bounds[0] - tc), abs(reg.bounds[2] - tc))
        f = 1 / A + abs(tc) * c / I_c
        if best is None or f > best["f"]: best = dict(f=f, s=float(s), A=A, e=tc, I=I_c, c=c)
        if amin is None or A < amin["A"]: amin = dict(A=A, s=float(s), f=f)
    return dict(L=float(L), worst=best, least_area=amin)

if __name__ == "__main__":
    out = {}
    for path, crank, rear in json.loads(sys.argv[1]):
        m = mesh_step(path, float(sys.argv[2]) if len(sys.argv) > 2 else 0.25)
        out[path] = dict(volume=float(m.volume), **scan(m, crank, rear))
        print(path, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in out[path].items()}), flush=True)
