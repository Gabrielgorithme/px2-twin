"""HANDLE-LOOK: every edge of the handle's metal parts that is still square (faces turn 60 degrees or more, no bevel) or a sharp inside corner (hollow, 60 or more), and whether an eye can see it with the handle on the bow -> edges.json. simulated, geometry.
Seen = from the middle of the edge at least 5 % of 200 directions leave the handle and the bow's body, handle down or folded (saved places). The bow's other parts are not in the way here, so it says "seen" too often, not too rarely.
Run: python docs/handles/look/edges.py [part ...]"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import occ as K  # noqa: E402
from occ import G, gmsh, occ  # noqa: E402

L = ROOT / "scratch/look"
PLACE = json.loads((L / "places_new.json").read_text())
FILES = {"bow piece, old": ("HandleBowPiece-1", "HandleBowPiece"), "bow piece, new": ("HandleBowPiece-1", "bow_new"), "long link left": ("HandleLinkLong-1", "HandleLinkLong_Left"), "long link right": ("HandleLinkLong-2", "HandleLinkLong_Right"), "short link": ("HandleLinkShort-1", "HandleLinkShort"),
         "key": ("HandleKey-1", "HandleKey"), "lever": ("HandleLever-1", "HandleLever"), "half left": ("HandleBoneLeft-1", "HandleBoneLeft"), "half right": ("HandleBoneRight-1", "HandleBoneRight"), "cheek left": ("HandleCheekLeft-1", "HandleCheekLeft"), "cheek right": ("HandleCheekRight-1", "HandleCheekRight"),
         "body middle": ("HandleMiddle-1", "HandleMiddle"), "middle wood": ("HandleWoodMiddle-1", "HandleWoodMiddle")}
SCENE = {k: f for k, f in FILES.values() if f not in ("HandleBowPiece",)} | {"HandleLeft-1": "HandleLeft", "HandleRight-1": "HandleRight", "HandleWoodLeft-1": "HandleWoodLeft", "HandleWoodRight-1": "HandleWoodRight", "HandlePinLong-1": "HandlePinLong", "HandlePinLong-2": "HandlePinLong", "HandlePinShort-1": "HandlePinShort", "HandlePinShort-2": "HandlePinShort"}


LOOK = {f"{n}, new": (c, str(HERE / f"{f}_look")) for n, (c, f) in FILES.items() if f in ("HandleBoneLeft", "HandleBoneRight", "HandleLever", "HandleKey")}


def at(t):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = np.array(t[:9]).reshape(3, 3).T, np.array(t[9:12]) * 1e3
    return m


def scenes():
    o = {}
    for pose in ("Down", "Folded"):
        o[pose] = trimesh.util.concatenate([trimesh.load(L / (f"{f}.stl" if f == "bow_new" else f"{f}.view.stl")).apply_transform(at(PLACE[pose][k])) for k, f in SCENE.items()])
    return o


i = np.arange(200) + 0.5
_p, _t = np.arccos(1 - i / 100), np.pi * (1 + 5 ** .5) * i
DIRS = np.c_[np.cos(_t) * np.sin(_p), np.sin(_t) * np.sin(_p), np.cos(_p)]


def edges(step):
    v = K.begin(step)
    rows = []
    for e, (m, ends, ln, _) in K.edges(v).items():
        a, convex = K.turn(v, e)
        if a < 60 or a > 150 or ln < 0.3:
            continue
        f = G.getAdjacencies(1, e)[0]
        n = sum(np.array(G.getNormal(q, G.getParametrization(2, q, m))) for q in f)
        rows.append({"mm": round(ln, 1), "turn": round(a), "hollow": not convex, "at": np.round(m, 1).tolist(), "between": sorted(G.getType(2, q) for q in f), "_p": m + n / np.linalg.norm(n) * 0.08})
    gmsh.finalize()
    return rows


if __name__ == "__main__":
    S, f = scenes(), HERE / "edges.json"
    o = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"label": "simulated, geometry", "how": "places in each part's own axes, mm"}
    for n in sys.argv[1:] or [*FILES, *LOOK]:
        comp, step = (FILES | LOOK)[n]
        R = edges(L / f"{step}.step")
        for pose, m in S.items():
            if n == "bow piece, old":
                continue
            T = at(PLACE[pose][comp])
            p = np.array([r["_p"] for r in R]) if R else np.zeros((0, 3))
            p = p @ T[:3, :3].T + T[:3, 3]
            for r, q in zip(R, p):
                r[pose] = round(float(1 - m.ray.intersects_any(np.repeat(q[None], 200, 0), DIRS).mean()), 2)
        for r in R:
            r.pop("_p")
            r["seen"] = max(r.get("Down", 1), r.get("Folded", 1)) >= 0.05
        R.sort(key=lambda r: (r["hollow"], -r["mm"]))
        sq, ho = [r for r in R if not r["hollow"]], [r for r in R if r["hollow"]]
        o[n] = {"square edges, mm, seen": round(sum(r["mm"] for r in sq if r["seen"])), "square, hidden": round(sum(r["mm"] for r in sq if not r["seen"])), "sharp inside corners, mm, seen": round(sum(r["mm"] for r in ho if r["seen"])), "hidden": round(sum(r["mm"] for r in ho if not r["seen"])), "edges": R}
        print(n, {k: q for k, q in o[n].items() if k != "edges"}, flush=True)
        f.write_text(json.dumps(o, indent=1).replace("\n    ", "\n ") + "\n", encoding="utf-8", newline="\n")
