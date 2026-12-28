"""AXLE-CAP-FLUSH: room round the two new feet in his whole CAD (27 December export, 266 parts), and the way off the limbs for a whole tip.

Distances are from sampled surface points of the new solid to the other part's triangles (points 0.5 apart or closer), mm; the string and cables as drawn there.
Way off: cam, bearing, axle, both clamps, both cross pins out of the way, moved together along the limbs in 0.5 steps.
    python -m docs.axle_cap_flush.fit      -> fit.json"""
import json
import pickle
from pathlib import Path

import gmsh
import numpy as np
import trimesh
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
CAD = pickle.load(open("C:/PX2work/scratch/handle_pics/cad.pkl", "rb"))
REF = json.loads((HERE.parents[1] / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]
T = np.array(REF["LimbClamp"]["instances"][0]["transform"], float)
R, O = T[:9].reshape(3, 3), T[9:12]
ZM = 23.4                                        # middle of the cam: both clamps 0.4 from it
SET = ("LimbClamp", "ExtLimbClamp", "LimbClampSpacer", "M3x8 Countersunk", "M4x14", "M4 Nut", "M4 Washer", "6X25", "HK0608", "LeftCam", "3x10 Dowel")


def tess(f):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(f))
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.5)
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    tri = gmsh.model.mesh.getElementsByType(2)[1].reshape(-1, 3)
    gmsh.finalize()
    v = xyz.reshape(-1, 3)
    m = dict(zip(tags.astype(int), range(len(tags))))
    return v, np.array([[m[int(a)] for a in t] for t in tri])


def gap(c, P):
    """least distance from the points to a part: the part's own vertices and surface samples 0.15 apart find the near ones, triangles settle it"""
    m = trimesh.Trimesh(c["v"].astype(float), c["f"], process=False)
    tri = m.triangles
    lo, hi = P.min(0) - 12, P.max(0) + 12
    k = ((tri.min(1) < hi) & (tri.max(1) > lo)).all(1)
    if not k.any():
        return 99.0
    q = trimesh.Trimesh(tri[k].reshape(-1, 3), np.arange(3 * k.sum()).reshape(-1, 3), process=False)
    s = np.vstack([q.vertices, trimesh.sample.sample_surface(q, int(min(4e5, 200 + 40 * q.area)), seed=1)[0]])
    d = cKDTree(s).query(P)[0]
    n = P[np.argsort(d)[:300]]
    t = q.triangles[np.unique(np.concatenate(cKDTree(q.triangles_center).query(n, k=min(60, len(q.faces)))[1].reshape(len(n), -1)))]
    a = np.repeat(n, len(t), 0)
    b = np.tile(t, (len(n), 1, 1))
    return min(float(d.min()), float(np.linalg.norm(trimesh.triangles.closest_point(b, a) - a, axis=1).min()))


def main():
    side = [c for c in CAD if c["asm"] == "A. Cam" or c["product"].startswith(SET) and c["v"][:, 1].min() > 0]
    names = {c["name"] for c in side}
    others = [c for c in CAD if c["name"] not in names]
    mine = {}
    for n, fs in (("closed", ["closed_clamp.step"]), ("keyed", ["keyed_clamp.step", "keyed_insert.step"]), ("sunk", ["sunk_clamp.step", "sunk_cap.step"])):
        up = np.vstack([tess(HERE / f)[0] @ R + O for f in fs])
        mine[n] = {"upper": up, "lower": up * [1, 1, -1] + [0, 0, 2 * ZM]}
    out = {"label": "from his CAD, pose as exported", "clamp_axis_x_in_B": R[0].round(4).tolist()}
    cam = next(c for c in side if c["product"].startswith("LeftCam"))
    out["cam_z_mm"] = [round(float(x), 2) for x in (cam["v"][:, 2].min(), cam["v"][:, 2].max())]
    for n, d in mine.items():
        rows = {}
        for k, v in d.items():
            box = np.array([v.min(0) - 12, v.max(0) + 12])
            for c in others + [cam]:
                if (c["v"].min(0) > box[1]).any() or (c["v"].max(0) < box[0]).any():
                    continue
                foot = v[((v - O) @ R.T)[:, 1] < -5.0] if k == "upper" else v[((v * [1, 1, -1] + [0, 0, 2 * ZM] - O) @ R.T)[:, 1] < -5.0]
                g = gap(c, foot)
                rows[f"{k}: {c['name']}"] = round(g, 2)
        out[f"{n}: foot to"] = dict(sorted(rows.items(), key=lambda t: t[1])[:12])
        out[f"{n}: z of the feet"] = [round(float(d["upper"][:, 2].min()), 2), round(float(d["lower"][:, 2].max()), 2)]
    out["today: caps to"] = {}
    for c in [*others, cam]:
        g = min(gap(c, trimesh.Trimesh(e["v"].astype(float), e["f"], process=False).sample(6000)) for e in side if e["product"].startswith("ExtLimbClamp"))
        if g < 5:
            out["today: caps to"][c["name"]] = round(g, 2)
    cords = [c for c in CAD if c["cls"] == "dyneema"]
    out["cords near the tip, z range"] = {c["name"]: [round(float(x), 2) for x in (lambda q: (q.min(), q.max()) if len(q) else (0, 0))(c["v"][np.hypot(*(c["v"][:, :2] - cam["v"][:, :2].mean(0)).T) < 60][:, 2])] for c in cords}
    # way off the limbs
    keep = [c for c in others if c["cls"] != "dyneema"]
    P = np.vstack([mine["closed"]["upper"], mine["closed"]["lower"], cam["v"].astype(float)])
    lim = [c for c in keep if (c["v"].max(0) > P.min(0) - 25).all() and (c["v"].min(0) < P.max(0) + 25).all()]
    out["parts within 25 mm of the tip"] = [c["name"] for c in lim]
    out["way off, least gap to anything but the limbs"] = {}
    step = -R[0]
    for s in np.arange(0, 24.1, 3.0):
        g = {c["name"]: round(gap(c, P + s * step), 2) for c in lim if c["cls"] != "gfrp"}
        out["way off, least gap to anything but the limbs"][f"{s:g} mm"] = min(g.items(), key=lambda t: t[1]) if g else "nothing within 25 mm"
    (HERE / "fit.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


main()
