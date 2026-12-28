"""HANDLE-EASY-CAD: the two places where the handle stops, on the saved parts (STEP) in their places in A. Handles (places_new.json) -> stops.json. simulated, geometry.
down: how deep each half's stop flat stands in the bow body's underside, and what turning the handle out of it does to the angle and to the key (four-bar: half on pins A and B, links to A0 and B0 of the bow piece).
folded: gap of the short link's flat to the bow piece's nose, drawn, and with the 0.2 of stock the part's note asks for."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, fsolve

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import compare as K  # noqa: E402
import trimesh  # noqa: E402

P = json.loads((K.CAD / "places_new.json").read_text())


def T(pose, c):
    t = P[pose][c]
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = np.array(t[:9]).reshape(3, 3).T, np.array(t[9:12]) * 1e3
    return m


at = lambda pose, c, p: (T(pose, c) @ [*p, 1])[:3]
A, B = (-53.01, 0, -18.8), (-36.73, 0, -15.83)                      # pin bores in the half (compare_bone.py)
A0, B0 = (19.59, 0, -18.14), (33.70, 0, -15.71)                    # in the bow piece
o = {"label": "simulated, geometry (saved parts)"}


def flat(m, z, tol):
    """the largest level plane of a mesh near a height: height at its middle, slope along x (degrees), reach in x; from the triangles, so rounds stay out"""
    n, c, w = m.face_normals, m.triangles_center, m.area_faces
    k = (np.abs(c[:, 2] - z) < tol) & (np.abs(n[:, 2]) > 0.99)
    d = np.round(n[k] * np.sign(n[k][:, 2:]), 5)
    u, i = np.unique(d, axis=0, return_inverse=True)
    j = np.argmax(np.bincount(i.ravel(), w[k]))
    f = np.flatnonzero(k)[i.ravel() == j]
    v = m.vertices[np.unique(m.faces[f])]
    A_ = np.c_[v[:, 0], np.ones(len(v))]
    g, h = np.linalg.lstsq(A_, v[:, 2], rcond=None)[0]
    return {"area_mm2": round(float(w[f].sum()), 2), "x": [round(float(v[:, 0].min()), 2), round(float(v[:, 0].max()), 2)], "slope_deg": round(float(np.degrees(np.arctan(g))), 4), "z_at_ends": [round(float(g * x + h), 4) for x in (v[:, 0].min(), v[:, 0].max())]}


mid = K.solid(K.CAD / "HandleMiddle.step")[0].apply_transform(T("Down", "HandleMiddle-1"))
UNDER = flat(mid, -23.0, 0.05)
o["down, body's underside"] = UNDER
for s in ("Left", "Right"):
    b = K.solid(K.CAD / f"HandleBone{s}.step")[0].apply_transform(T("Down", f"HandleBone{s}-1"))
    o[f"down, stop flat of the {s.lower()} half"] = flat(b, -23.0, 0.15)
pts = {k: v[[0, 2]] for k, v in dict(A=at("Down", "HandleBoneLeft-1", A), B=at("Down", "HandleBoneLeft-1", B), A0=at("Down", "HandleBowPiece-1", A0), B0=at("Down", "HandleBowPiece-1", B0), Af=at("Folded", "HandleBoneLeft-1", A), Bf=at("Folded", "HandleBoneLeft-1", B)).items()}
o["pins_x_z"] = {k: v.round(3).tolist() for k, v in pts.items()}
rot = lambda a: np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


def pose(a, start="Down"):
    """the half turned by a from its place, its pins on the two links: where B goes"""
    p, q = (pts["A"], pts["B"]) if start == "Down" else (pts["Af"], pts["Bf"])
    lA, lB = np.linalg.norm(p - pts["A0"]), np.linalg.norm(q - pts["B0"])
    f = lambda x: [np.linalg.norm(x - pts["A0"]) - lA, np.linalg.norm(x + rot(a) @ (q - p) - pts["B0"]) - lB]
    x = fsolve(f, p, xtol=1e-13)
    return x, p


R, under = o["down, stop flat of the right half"], UNDER["z_at_ends"][0]
xs = [max(R["x"][0], UNDER["x"][0]), min(R["x"][1], UNDER["x"][1])]      # where the two lie on each other
zz = np.interp(xs, R["x"], R["z_at_ends"])
deep = lambda a, i: (pose(a)[0] + rot(a) @ (np.array([xs[i], zz[i]]) - pose(a)[1]))[1] - under
o["down, half stands in the body, mm at x"] = {str(round(x, 1)): round(float(deep(0.0, i)), 4) for i, x in enumerate(xs)}
sg = 1 if deep(1e-3, 0) < deep(0.0, 0) else -1
w = lambda a: max(deep(sg * a, x) for x in (0, 1))
if w(0.0) > 0:
    a = brentq(w, 0, 0.02)
    o["down, turned_out_deg"] = round(float(np.degrees(a)), 4)
    c, p = pose(sg * a)
    o["down, handle_moves_at_pin_A_B_and_120_mm_below"] = [round(float(np.linalg.norm(c + rot(sg * a) @ (q - p) - q)), 4) for q in (pts["A"], pts["B"], pts["B"] + rot(0) @ np.array([0, -120.0]))]
    # the key lies in the half, its wedge against the long link (turning about B0): relative turn half to link at pin B
    lk = lambda a: np.arctan2(*((c_ := pose(a)[0]) + rot(a) @ (pts["B"] - pose(a)[1]) - pts["B0"])[::-1])
    o["down, half_against_long_link_deg"] = round(float(np.degrees((sg * a) - (lk(sg * a) - lk(0.0)))), 4)
nose = K.solid(K.CAD / "HandleBowPiece.step")[0].apply_transform(T("Folded", "HandleBowPiece-1"))
short = K.solid(K.CAD / "HandleLinkShort.step")[0].apply_transform(T("Folded", "HandleLinkShort-1"))
d = K.near(nose, 0.4)
q = np.vstack([trimesh.sample.sample_surface_even(short, 120000, seed=1)[0], short.vertices])
i = T("Folded", "HandleBowPiece-1")
own = (q - i[:3, 3]) @ i[:3, :3]                                    # in the bow piece's frame
q = q[(own[:, 2] < -20) & (own[:, 0] > 8)]
g = d(q)
k = int(np.argmin(g))
o["folded, short link to bow piece"] = {"least_gap_mm": round(float(g[k]), 4), "at_bow_piece_x_y_z": np.round((q[k] - i[:3, 3]) @ i[:3, :3], 2).tolist(), "area_within_0.03_mm_share": round(float((g < 0.03).mean()), 4)}
(HERE / "stops.json").write_text(json.dumps(o, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(o, indent=1, default=float))
