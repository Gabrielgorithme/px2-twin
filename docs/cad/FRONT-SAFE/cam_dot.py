"""FRONT-SAFE: a cam turned over on the other side of the bow, and the place for the dot on its string side.

1. Fit: the left cam turned over is set on the right axle (and the right one on the left); overlap with every part around it, on the CAD solids
   (export of 25 December; the cam's file is unchanged since). Then where its two grooves run.
2. Dot: on the string face (part z +4.2), what is under and around each point, and the stress there in the solves of the drawn cam
   (docs/cad/CAM-FLOW-CAD/fe.json, two meshes), dry fire and shot.
    python docs/cad/FRONT-SAFE/cam_dot.py      -> cam_dot.json
"""
import json
import sys
from pathlib import Path

import manifold3d as mf
import numpy as np
import trimesh
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
SOLIDS = Path("C:/PX2work/scratch/ahead/BENCH-FRONT/solids")
from docs.cam_dryproof import run_fe  # noqa: E402
from tools import fe  # noqa: E402

REF = json.loads((REPO / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]
R = run_fe.R
DOT_D, DOT_DEEP = 3.0, 0.4          # ball end mill, depth


def mesh(n):
    m = trimesh.load(SOLIDS / (n.replace(" ", "_").replace("@", "_") + ".stl"))
    m.merge_vertices()
    return m


def man(m):
    return mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))


def place(tr):
    M = np.eye(4)
    M[:3, :3] = np.array(tr[:9]).reshape(3, 3).T
    M[:3, 3] = tr[9:12]
    return M


def swap():
    """The right cam part is the left one with z reversed, in the same x and y (CAD record). So the left cam laid on the right side with the outline
    in the right place is the LeftCam solid set with the right cam's own transform: turned over, string side down. Same the other way round."""
    inst = {i["name"]: (p, place(i["transform"])) for p, v in REF.items() for i in v.get("instances", []) if i["name"].startswith(("A. Cam", "MirrorA. Cam", "A. Riser"))}
    side = {"right": ("MirrorA. Cam-3/MirrorLeftCam-1", "LeftCam"), "left": ("A. Cam-1/LeftCam-1", "MirrorLeftCam")}
    out = {}
    for here, (own_name, wrong) in side.items():
        part, M = inst[own_name]
        own, m = mesh(part), mesh(wrong)
        flat = abs(own.bounds[:, :2] - m.bounds[:, :2]).max()
        own.apply_transform(M)
        m.apply_transform(M)
        hits, was = {}, {}
        for n, (p, T) in inst.items():
            if n == own_name or "HK0608" in n:
                continue
            q = mesh(p)
            q.apply_transform(T)
            if (q.bounds[1] < m.bounds[0] - 1).any() or (q.bounds[0] > m.bounds[1] + 1).any():
                continue
            hits[n], was[n] = round((man(q) ^ man(m)).volume(), 3), round((man(q) ^ man(own)).volume(), 3)
        out[f"{wrong} on the {here}"] = dict(outline_differs_mm=round(float(flat), 3), overlap_wrong_cam_mm3=hits, overlap_right_cam_mm3=was, z_wrong=m.bounds[:, 2].round(2).tolist(), z_right=own.bounds[:, 2].round(2).tolist())
    return out


def seen(q, solids, M):
    """share of cam angles, and the angles (deg from the cocked pose), at which the dot is not under a clamp, cap, limb or screw, looking down"""
    a = np.radians(np.arange(0, 360, 5))
    n = 8
    ring = [(q[0] + 1.1 * np.cos(t), q[1] + 1.1 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    ok = []
    for k in a:
        p = np.array([[np.cos(k) * x - np.sin(k) * y, np.sin(k) * x + np.cos(k) * y, 4.3] for x, y in ring]) @ M[:3, :3].T + M[:3, 3]
        up = np.tile([0, 0, 1.0], (n, 1))
        ok.append(not any(s.ray.intersects_any(p, up).any() for s in solids))
    return np.array(ok)


def grooves():
    """height of the string's and the cable's groove above the cam's middle, from the exported cords"""
    r = {}
    zc = 23.4
    for n in ("LoadPrimaryString_ext", "LoadCableP_ext"):
        p = REF[n]["instances"][0]
        m = mesh(n)
        m.apply_transform(place(p["transform"]))
        r[n] = m.bounds[:, 2].round(2).tolist()
    return r


def dot():
    m = mesh("LeftCam")
    f = json.loads((REPO / "docs/cad/CAM-FLOW-CAD/fe.json").read_text(encoding="utf-8"))
    u = {}
    for k in ("cf1_cable_mid", "cf1_cable_fine", "cf1_neck_mid", "cf1_neck_fine", "cf1_shot_mid", "cf1_shot_fine"):
        r = fe.load(f[k]["key"])
        F = r.fields()
        X = R.B_to_part(F["nodes"])
        used = np.unique(F["tets"][F["body"] == 0])
        u[k] = (X[used], F["vm"][used], f[k]["limit_MPa"])
    g = np.arange(-33, 30, 0.5)
    P = np.array([[x, y] for x in g for y in g])
    up = np.c_[P, np.full(len(P), 50.0)]
    loc, ray, _ = m.ray.intersects_location(up, np.tile([0, 0, -1.0], (len(P), 1)))
    metal = {}
    for i in np.unique(ray):
        z = np.unique(loc[ray == i][:, 2].round(3))[::-1]
        if abs(z[0] - 4.2) < 0.01 and len(z) > 1:
            metal[i] = float(z[0] - z[1])
    ok = np.array(sorted(metal))
    thick = np.array([metal[i] for i in ok])
    tree = cKDTree(P[ok[thick > 2.4]])
    bad = np.ones(len(P), bool)
    bad[ok[thick > 2.4]] = False
    edge = cKDTree(P[bad]).query(P[ok])[0]                      # distance to an edge, a groove or thin metal
    rows = []
    c = {k: cKDTree(v[0]) for k, v in u.items()}
    for i, t, e in zip(ok, thick, edge):
        if t < 2.4 or e < 2.5:
            continue
        q = [*P[i], 4.2]
        s = {}
        for k, (X, v, lim) in u.items():
            n = [j for j in c[k].query_ball_point(q, 2.0)]
            n = [j for j in n if X[j, 2] > 2.9] or [c[k].query(q)[1]]
            s[k] = round(float(v[n].max()), 1)
        worst = max(max(s["cf1_cable_mid"], s["cf1_cable_fine"], s["cf1_neck_mid"], s["cf1_neck_fine"]) / 460, max(s["cf1_shot_mid"], s["cf1_shot_fine"]) / 338)
        rows.append(dict(at=P[i].tolist(), metal_mm=round(float(t), 2), to_edge_mm=round(float(e), 2), from_axle_mm=round(float(np.hypot(*P[i])), 1), MPa=s, u=round(worst, 3)))
    rows.sort(key=lambda a: a["u"])
    return rows


if __name__ == "__main__":
    out = {"label": "geometry on CAD solids; stress simulated, two densities", "swap": swap(), "cords_z": grooves()}
    print(json.dumps(out, indent=1))
    rows = dot()
    inst = {i["name"]: (p, place(i["transform"])) for p, v in REF.items() for i in v.get("instances", [])}
    above = []
    for n in ("A. Cam-1/LimbClamp-1", "A. Cam-1/ExtLimbClamp-1", "A. Riser-1/25mm Limb-1", "A. Riser-1/25mm Limb-2", "A. Cam-1/M4 Nut-1", "A. Cam-1/M4 Nut-2"):
        q = mesh(inst[n][0])
        q.apply_transform(inst[n][1])
        above.append(q)
    far = [r for r in rows if r["from_axle_mm"] >= 12.5 and r["u"] < 0.3]
    for r in far:
        s = seen(r["at"], above, inst["A. Cam-1/LeftCam-1"][1])
        r["seen_share"], r["hidden_deg"] = round(float(s.mean()), 2), (5 * np.where(~s)[0]).tolist()
    far.sort(key=lambda r: (-r["seen_share"], r["u"]))
    print(len(rows), len(far))
    for r in far[:25]:
        print(r)
    rows = rows[:40] + far[:60]
    out["places"] = rows
    (HERE / "cam_dot.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
