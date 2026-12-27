"""Room round the new stop screw and tongue: the nut's and the sear's whole swing, and every part near by. Rigid, sampled surfaces: simulated.
    python docs/cad/SMALL-PARTS/stop_screw_room.py     -> stop_screw_room.json"""
import json
from pathlib import Path

import numpy as np
import trimesh

from sections import M

NUT, SEAR = (-185.9867, 16.0), (-195.4327, 9.5901)
XS, YS = -199.497, 0.95                                  # part (21.65, 1.0)
NEW = {"tongue": ("box", (-203.0, -196.997, -2.05, 3.95, 23.0, 25.5)), "shank": ("cyl", (1.5, 22.3, 30.3)), "head": ("cyl", (2.75, 30.3, 33.3))}


def gaps(p):
    out = {}
    for k, (kind, v) in NEW.items():
        if kind == "box":
            lo, hi = np.array(v[::2]), np.array(v[1::2])
            d = np.linalg.norm(np.maximum(np.maximum(lo - p, p - hi), 0), axis=1)
        else:
            r, z0, z1 = v
            d = np.hypot(np.maximum(np.hypot(p[:, 0] - XS, p[:, 1] - YS) - r, 0), np.maximum(np.maximum(z0 - p[:, 2], p[:, 2] - z1), 0))
        out[k] = round(float(d.min()), 2)
    return out


def pts(m, n=150000):
    return np.vstack([trimesh.sample.sample_surface(m, n, seed=1)[0], m.vertices])


def rot(p, deg, c):
    a = np.radians(deg)
    x, z = p[:, 0] - c[0], p[:, 2] - c[1]
    return np.c_[x * np.cos(a) - z * np.sin(a) + c[0], p[:, 1], x * np.sin(a) + z * np.cos(a) + c[1]]


def worst(p, c, angles):
    best = {}
    for a in angles:
        for k, g in gaps(rot(p, a, c)).items():
            if g < best.get(k, (99,))[0]:
                best[k] = (g, round(float(a), 1))
    return best


if __name__ == "__main__":
    nut, sear = pts(M["NutV2#1"]), pts(M["Sear#1"])
    out = {"nut, 10 closed to 55 open": worst(nut, NUT, -np.arange(-10, 55.5, 1) - 1.34), "nut, any angle (its stops prevent it)": worst(nut, NUT, np.arange(0, 360, 2)),
           "sear, whole swing": worst(sear, SEAR, np.arange(-3.5, 49, 1))}
    skip = ("NutV2", "Sear#1", "M2x4 SetScrew", "2x10 Dowel", "BoltHoldBracket", "BoltHoldArm", "BoltFletch", "Bolt_")
    for n, m in M.items():
        b = m.bounds
        if not n.startswith(skip) and (b[0] < [-190, 8, 41]).all() and (b[1] > [-210, -8, 17]).all():
            g = gaps(pts(m, 80000))
            if min(g.values()) < 6:
                out[n] = g
    Path(__file__).with_name("stop_screw_room.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, v in out.items():
        print(k, v)
