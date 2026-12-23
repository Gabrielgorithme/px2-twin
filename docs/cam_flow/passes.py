"""CAM-FLOW step 2b: the cam against his real groove cutter (head D6, edge R1.5, 3.0 thick, shank D2.7) moved along its three centre paths.
Independent of how shape.py cut the solid: a surface point's depth inside the tool needs only its distance to the path and its height.
  cable        shape.cable_path: round the cable post, nose, hub, round end, out (one line, cutter from the cable side)
  string       closed line round the whole string side (cutter from the string side; enters and leaves on the straight at x -34, over air)
  string post  full circle round the string post, same side
Reports, per path: deepest metal inside head and shank (must be about 0); his old floor line against the new one, where they part;
and old groove against cutter-made one: volumes both ways and largest distance (f2 keeps his groove and its flat ends, f4 is the same cam cut).
  python -m docs.cam_flow.passes f4 [other tags]     -> passes.json"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from docs.cam_dryproof.clear import surf
from docs.cam_flow.run import step_of
from docs.cam_flow.shape import (BASE, C_WAIST, DEAD, G_HUB, H1, O, POST, R_POST, R_WAIST, REPO, SHAPES, TH_D, TH_H, TH_N, TH_W, U, cable_path, deg)

G, HEAD, SHANK = G_HUB, 3.0, 1.35


def string_path():
    k = HEAD - G                                                        # flange edge to cutter axis
    C5, LOBE = (-26.5606, 7.372), (DEAD[0], DEAD[1] + 23.0)
    t = deg(H1, C5) - math.degrees(math.acos((8.0 - 6.0) / math.dist(H1, C5)))       # normal of the straight rim edge
    t %= 360
    return [("line", U(TH_N + 180, R_POST - k, POST), U(TH_N, 8.0 + k, H1)), ("arc", H1, 8.0 + k, TH_N, t), ("line", U(t, 8.0 + k, H1), U(t, 6.0 + k, C5)),
            ("arc", C5, 6.0 + k, t, 180.0), ("line", U(180, 6.0 + k, C5), U(180, 33.0 + k, LOBE)), ("arc", LOBE, 33.0 + k, 180.0, 270.0),
            ("arc", DEAD, 10.0 + k, 270.0, 360 + TH_D % 360 if TH_D % 360 < 90 else TH_D % 360), ("arc", C_WAIST, R_WAIST - k, TH_D % 360 + 180, TH_W % 360 + 180),
            ("arc", O, 7.5 + k, TH_W, TH_H), ("arc", POST, R_POST - k, TH_H + 180, TH_N + 180)]


def points(path, h=0.02):
    out = []
    for e in path:
        if e[0] == "arc":
            _, c, r, a, b = e
            w = np.radians(np.linspace(a, b, int(abs(math.radians(b - a)) * r / h) + 2))
            out.append(np.c_[c[0] + r * np.cos(w), c[1] + r * np.sin(w)])
        else:
            out.append(np.linspace(e[1], e[2], int(math.dist(e[1], e[2]) / h) + 2))
    joint = max(float(np.linalg.norm(a[-1] - b[0])) for a, b in zip(out, out[1:])) if len(out) > 1 else 0.0
    turn = [abs((math.degrees(math.atan2(*(b[1] - b[0])[::-1]) - math.atan2(*(a[-1] - a[-2])[::-1])) + 180) % 360 - 180) for a, b in zip(out, out[1:])]
    return np.vstack(out), joint, turn


def bites(X, P, side):
    """Depth of surface points X inside the tool on path P; side +1: shank towards +z."""
    rho, zm = cKDTree(P).query(X[:, :2])[0], side * 2.1
    head = 1.5 - np.hypot(np.maximum(rho - 1.5, 0), X[:, 2] - zm)
    shank = np.where(side * X[:, 2] > 3.6, SHANK - rho, -9)
    f = lambda d: dict(mm=round(float(d.max()), 3), at=X[int(d.argmax())].round(2).tolist())  # noqa: E731
    return dict(metal_inside_head=f(head), metal_inside_shank=f(shank))


def floor(P, side, keep):
    """His floor line (flat of the groove, |z| 2.1) against the one the cutter leaves: where they are over 0.05 mm apart."""
    N = surf(BASE, 0.15)[0]
    N = N[(np.abs(N[:, 2] - side * 2.1) < 0.0125)]
    N = N[keep(N)]
    g = cKDTree(P).query(N[:, :2])[0] - HEAD
    m = np.abs(g) > 0.05
    r = dict(points=len(N), max_gap_mm_elsewhere=round(float(np.abs(g[~m]).max()), 4) if (~m).any() else None, differs=[])
    left = N[m]
    while len(left):                                                    # lumps 1 mm apart
        grp, k = left[:1], 0
        while k != len(grp):
            k = len(grp)
            grp = left[cKDTree(grp).query(left)[0] < 1.0]
        rest = cKDTree(grp).query(left)[0] > 1e-9
        gg = cKDTree(P).query(grp[:, :2])[0] - HEAD
        r["differs"].append(dict(box=[*grp[:, :2].min(0).round(2).tolist(), *grp[:, :2].max(0).round(2).tolist()], gap_mm=[round(float(gg.min()), 2), round(float(gg.max()), 2)]))
        left = left[rest]
    return r


def his_string_floor(N):
    """True on his string-side floor line (its arcs and straights, read from the export), False on the windows cut through the same height."""
    m = np.zeros(len(N), bool)
    for c, r in ((H1, 6.503), ((-26.5606, 7.372), 4.503), ((0.4394, 0.4932), 31.503), (DEAD, 8.503), (O, 6.003), ((8.5255, -7.7178), 5.497)):
        m |= np.abs(np.hypot(N[:, 0] - c[0], N[:, 1] - c[1]) - r) < 0.01
    for a, b in (((-12.4581, 26.1721), (-29.5635, 10.7276)), ((-31.0636, 7.3919), (-31.0636, 0.5131)), ((3.6585, -10.2731), (7.9915, -18.5993))):
        a, b = np.array(a), np.array(b)
        t = (N[:, :2] - a) @ (b - a) / ((b - a) @ (b - a))
        m |= (np.linalg.norm(N[:, :2] - a - np.outer(t, b - a), axis=1) < 0.01) & (t > -0.01) & (t < 1.01)
    return m


def groove_change(a, b):
    import gmsh
    out = {}
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        o = gmsh.model.occ
        for k, p, q in (("metal the cutter leaves that the old groove had not", b, a), ("metal the cutter takes that the old groove left", a, b)):
            gmsh.clear()
            r, _ = o.cut(o.importShapes(str(REPO / step_of(p))), o.importShapes(str(REPO / step_of(q))))
            L = sorted(([round(o.getMass(*d), 3), [round(v, 2) for v in o.getBoundingBox(*d)]] for d in r if d[0] == 3), reverse=True)
            out[k] = dict(mm3=round(sum(x[0] for x in L), 2), lumps=[dict(mm3=m, box=x) for m, x in L if m > 0.02])
    finally:
        gmsh.finalize()
    import trimesh
    S = {}
    for t in (a, b):
        P, T = surf(step_of(t), 0.3)
        S[t] = P, trimesh.Trimesh(T.reshape(-1, 3), np.arange(3 * len(T)).reshape(-1, 3)).sample(3000000, seed=0)
    for p, q in ((a, b), (b, a)):
        d = cKDTree(S[q][1]).query(S[p][0])[0]
        out[f"largest distance {p} to {q}"] = dict(mm=round(float(d.max()), 2), at=S[p][0][int(d.argmax())].round(2).tolist())
    return out


if __name__ == "__main__":
    f = Path(__file__).with_name("passes.json")
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    cab, js = points(cable_path(SHAPES["f4"]))[0], {}
    paths = {"cable": (cab, -1), "string": (points(string_path())[0], 1), "string post": (points([("arc", POST, 5.5, 0, 360)])[0], 1)}
    for k, q in (("cable", cable_path(SHAPES["f4"])), ("string", string_path())):
        _, j, t = points(q)
        js[k] = dict(largest_step_between_elements_mm=round(j, 5), turn_at_joints_deg=[round(v, 1) for v in t])
    res["paths"] = js
    for t in sys.argv[1:]:
        X = surf(step_of(t), 0.15)[0]
        res[t] = dict(label="geometry", **{k: bites(X, P, s) for k, (P, s) in paths.items()})
        print(t, json.dumps(res[t], indent=0), flush=True)
    r = lambda N: np.hypot(N[:, 0], N[:, 1])  # noqa: E731
    res["his floor line against the cutter's"] = {
        "cable post": floor(cab, -1, lambda N: np.abs(np.hypot(N[:, 0] - H1[0], N[:, 1] - H1[1]) - 6.5) < 0.02),
        "hub, cable side": floor(cab, -1, lambda N: np.abs(r(N) - 9.5) < 0.02),
        "string line": floor(paths["string"][0], 1, his_string_floor)}
    res["old groove against cutter-made"] = groove_change("f2", "f4")
    f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in res.items() if k not in SHAPES}, indent=1))
