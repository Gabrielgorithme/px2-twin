"""HANDLE-DESIGN-6: the 3D page for Gabriel, before (option 5) against new (this folder): C:/PX2work/scratch/handle_3d/page_v2/.

Reuses the 3D view of option 5 (C:/PX2work/scratch/handle_3d, build/bake.py: mesh clean-up, shading, his knurl, packing). Meshes: bodies.py's .stl.
Run after bodies.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option6/page.py [handle] [bow] [pack]   (no argument: all)
"""
import json
import math
import re
import shutil
import sys

import links as L
import knurl  # noqa: F401  this folder's, before bake.py looks for option 5's
import bodies as S
import numpy as np
import trimesh

sys.path.insert(0, "C:/PX2work/scratch/handle_3d/build")
import bake as B  # noqa: E402

R = B.R
OUT, W = R + "page_v2/", S.I.ROOT / "scratch" / "handle_fold" / "page6"
LABEL = {"body": "bow body", "cheek": "wood cheek", "bow piece": "bow piece", "M6": "black screw", "pin": "steel pin", "short link": "short link", "long link": "long link", "set screw": "set screw", "bone": "metal bone", "core": "middle wood",
         "wood": "wood grip", "spacer": "spacer", "key": "lock key", "lever pin": "steel pin", "lever screw": "black screw", "lever": "thumb lever", "crank pin": "steel pin", "clamp": "black screw"}
MAT = {"al7075": "al", "screw": "screw", "dowel": "pin", "wood": "wood"}
APART = {**B.APART, "wood left": 86, "wood right": -78, "body left": 60, "body right": -60, "cheek left": 84, "cheek right": -84, "set screw B left": 62, "set screw B0 left": 62, "set screw B right": -58, "set screw B0 right": -58}


def handle():
    out = []
    for n, (m, g) in S.PARTS.items():
        q = trimesh.load(S.W / f"{n}.stl")
        q.merge_vertices(digits_vertex=5)
        if n in ("wood left", "wood right"):
            q = B.knurled(q, n.endswith("left"))
        k = B.solid(q)
        assert k.status() == B.mf.Error.NoError, (n, k.status())
        v, f = B.arrays(k.simplify(0.004 if m == "wood" else 0.01))
        label = next(LABEL[k] for k in sorted(LABEL, key=len, reverse=True) if n.startswith(k))
        out.append(B.record(label, MAT[m], g, v, f, id=n, apart=APART.get(n, 0), set="new", **({"body": 1} if n.startswith(("body", "cheek")) else {})))
        print(n, len(f), flush=True)
    W.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(W / "handle.json", "w"))


def bow():
    """The rest of the bow once, today's cut handle halves (before) apart from it."""
    old = {re.sub(r"\W", "_", n): n for n in ("HandleLeft#1", "HandleMiddle#1", "HandleRight#1")}
    halves = [np.load(R + f"build/bow_{k}.npz") for k in old]
    o = np.cumsum([0] + [len(h["v"]) for h in halves])
    out = [B.record("bow body", "al", "bow", np.vstack([h["v"] for h in halves]), np.vstack([h["f"] + k for h, k in zip(halves, o)]), id="", apart=0, set="before", body=1)]
    out += [r for r in json.load(open(R + "build/bow.json")) if r["name"] != "bow body"]
    json.dump(out, open(W / "bow.json", "w"))


def way(t):
    """slider 0..1 -> (place on the solved path, how far the key is pulled)"""
    T, e = L.D["travel"], lambda x: x * x * (3 - 2 * x)
    if t < 0.10:
        return 0.0, T * e(t / 0.10)
    if t < 0.88:
        s = 0.97 * (t - 0.10) / 0.78
    else:
        k = (t - 0.88) / 0.12
        s = 1 - 0.03 * (1 - k) ** 2
    if s >= 1:
        return 1.0, 0.0
    lo = min(T, L.lift(s) + (0.05 if s < 0.999 else 0.03))
    k = min(1, max(0, (s - 0.13) / 0.10))                          # held until the bar is clear of the tongue
    return s, max(lo, T * (1 - e(k)) + lo * e(k))


def motion(n=360):
    rows = []
    for i in range(n + 1):
        s, p = way(i / n)
        x, th, a, b = L.pose(s)
        rows.append([round(float(q), 7) for q in (x[0], x[1], th, a, b, p, math.radians(L.lever_turn(p)))])
    z = lambda q: [float(k) for k in q]
    return {"A": z(L.A), "A0": z(L.A0), "B0": z(L.B0), "U": z(L.U), "PV": z(L.PV), "rows": rows}


def sizes():
    """(name, value before, value new): measured on the solids that bodies.py wrote, the handle and its links without the bow body above it."""
    was = {"Grip": "29.6 mm wide, 140 long", "Widest": "38.5 mm, at its top", "Down": "184 mm high, 115 long", "Folded": "142 mm high, 130 long", "Behind the bow": "38.7 mm"}
    ours = [n for n, (_, g) in S.PARTS.items() if not n.startswith(("body", "cheek", "M6"))]
    m = {n: trimesh.load(S.W / f"{n}.stl") for n in ours}
    box = lambda s: np.array([f(np.vstack([q.copy().apply_transform(S.where(S.PARTS[n][1], s)).bounds for n, q in m.items()]), axis=0) for f in (np.min, np.max)])
    d, f = np.ptp(box(0), axis=0), np.ptp(box(1), axis=0)
    u = lambda v: (v[:, [0, 2]] - np.array(L.I.g(0, 0))) @ np.array((np.array(L.I.g(1, 0)) - L.I.g(0, 0)))                    # along the grip from its top
    v = np.vstack([m[n].vertices for n in ("wood left", "wood right")])
    grip = np.ptp(v[(u(v) > 12) & (u(v) < 105)][:, 1])                   # where the hand is, below the flare
    wide = np.ptp(np.vstack([q.bounds for n, q in m.items() if S.PARTS[n][1] != "bow"])[:, 1])      # what swings, without the bow piece (46.6 in both)
    new = {"Grip": f"{grip:.1f} mm wide, 140 long", "Widest": f"{wide:.1f} mm, at its top", "Down": f"{d[2]:.0f} mm high, {d[0]:.0f} long", "Folded": f"{f[2]:.0f} mm high, {f[0]:.0f} long", "Behind the bow": f"{L.seen()['behind_the_bow_face_mm']:.1f} mm"}
    return [(k, was[k], new[k]) for k in new]


def pack():
    old = [{**r, "set": "before"} for r in json.load(open(R + "build/handle.json"))]
    recs = json.load(open(W / "handle.json")) + json.load(open(W / "bow.json")) + old
    t = "[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in recs) + "\n]\n"
    from pathlib import Path
    Path(OUT, "lib").mkdir(parents=True, exist_ok=True)
    open(OUT + "parts.json", "w", newline="\n").write(t)
    json.dump({"bytes": len(t), "new": motion(), "before": json.load(open(R + "build/motion.json"))}, open(OUT + "motion.json", "w", newline="\n"), separators=(",", ":"))
    for f in Path(R, "page", "lib").iterdir():
        shutil.copy(f, OUT + "lib/" + f.name)
    shutil.copy(S.HERE / "page_src" / "viewer.js", OUT + "viewer.js")
    rows = sizes()
    print(rows)
    h = (S.HERE / "page_src" / "index.html").read_text(encoding="utf-8")
    assert "<!--sizes-->" in h
    h = h.replace("<!--sizes-->", "".join(f'<dt>{k}</dt><dd data-before="{a}" data-new="{b}">{b}</dd>' for k, a, b in rows))
    open(OUT + "index.html", "w", encoding="utf-8", newline="\n").write(h)
    print(round(len(t) / 1e6, 1), "MB")


if __name__ == "__main__":
    for a in sys.argv[1:] or ("handle", "bow", "pack"):
        globals()[a]()
