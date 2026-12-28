"""HANDLE-EASY-CAD: two pictures for Gabriel, old parts against the saved ones, from the exports (no SolidWorks).
old: scratch/cad/Handle*.stl (HANDLE-CAD-PARTS, 12-27; volumes as in CHANGE_LOG "before"); new: scratch/easy_cad/*.step. Places: A. Handles, places_new.json; the old piece behind the bow in its own old place.
-> docs/cards/HANDLE-EASY-CAD_handle.png, HANDLE-EASY-CAD_halves.png"""
import importlib.util
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
_s = importlib.util.spec_from_file_location("plan_picture", ROOT / "docs/handles/fold/mill/plan/picture.py")
Q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Q)
NEW, OLD = ROOT / "scratch/easy_cad", ROOT / "scratch/cad"
PLACE = json.loads((NEW / "places_new.json").read_text())
WAS = json.loads((NEW / "places_r1_before.json").read_text())
METAL, STEEL, WOOD, ORANGE = (.36, .55, .78), (.5, .55, .62), (.62, .40, .24), (.95, .62, .2)
SHOW = {"HandleMiddle-1": STEEL, "HandleLeft-1": (.80, .82, .85), "HandleRight-1": (.80, .82, .85), "HandleCheekLeft-1": WOOD, "HandleCheekRight-1": WOOD, "HandleBowPiece-1": STEEL, "HandleKey-1": ORANGE, "HandleLever-1": ORANGE, "HandleLinkLong-1": METAL, "HandleLinkLong-2": METAL, "HandleLinkShort-1": METAL,
        "HandleBoneLeft-1": METAL, "HandleBoneRight-1": METAL, "HandleWoodLeft-1": WOOD, "HandleWoodRight-1": WOOD, "HandleWoodMiddle-1": WOOD, "HandlePinLong-1": STEEL, "HandlePinLong-2": STEEL, "HandlePinShort-1": STEEL, "HandlePinShort-2": STEEL}


def new(n):
    f = NEW / f"{n}.view.stl"
    if not f.exists():
        gmsh.initialize(["gmsh", "-nopopup"])
        for k, v in (("General.Terminal", 0), ("Mesh.MeshSizeFromCurvature", 24), ("Mesh.MeshSizeMax", 4.0), ("Mesh.MeshSizeMin", 0.15), ("Mesh.Binary", 1), ("Mesh.Algorithm", 5)):
            gmsh.option.setNumber(k, v)
        gmsh.model.occ.importShapes(str(NEW / f"{n}.step"))
        gmsh.model.occ.synchronize()
        gmsh.model.mesh.generate(2)
        gmsh.write(str(f))
        gmsh.finalize()
        print(n, "meshed", flush=True)
    return trimesh.load(f)


def old(n):
    f = next((OLD / f"{n}{e}" for e in (".STL", ".stl") if (OLD / f"{n}{e}").exists()), None)
    return trimesh.load(f) if f else new(n)                        # the bow body's halves: no export of the old ones, same from outside


name = lambda k: {"HandleLinkLong-1": "HandleLinkLong_Left", "HandleLinkLong-2": "HandleLinkLong_Right"}.get(k, k.rsplit("-", 1)[0])


def at(t):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = np.array(t[:9]).reshape(3, 3).T, np.array(t[9:12]) * 1e3
    return m


def scene(get, pose, box, n):
    r, u, d = np.array([-1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0])      # as in his CAD: front of the bow to the right, left side towards us
    h = None
    for k, c in SHOW.items():
        t = WAS[k] if get is old and k == "HandleBowPiece-1" else PLACE[pose][k]
        m = get(name(k)).copy().apply_transform(at(t))
        Z, N = Q.depth((m.vertices, m.faces), r, u, d, box, n)
        if h is None:
            h, col, nn = Z, np.ones((*Z.shape, 3)), N
        else:
            s = Z > h
            h, nn = np.where(s, Z, h), np.where(s[..., None], N, nn)
            col = np.where(s[..., None], c, col)
            continue
        col[Z > -1e8] = c
    li = Q.U3(d + 0.55 * u - 0.6 * r)
    on = h > -1e8
    g = 0.42 + 0.62 * np.clip(nn @ li, 0, 1)
    e = np.zeros_like(on)
    for s in ((1, 0), (0, 1)):
        e |= np.abs(h - np.roll(h, s, (0, 1))) > 0.5
    c = col * g[..., None]
    c[e & on] *= 0.5
    c[~on] = 1
    return np.clip(c, 0, 1)[::-1]


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    RED, GREEN = "#8a3b2a", "#1f6b3a"
    tag = lambda a, t, xy, to: a.annotate(t, xy, to, fontsize=13, ha="center", va="center", arrowprops={"arrowstyle": "-", "color": "#333", "lw": 1.2}, bbox={"fc": "white", "ec": "#999", "pad": 3})
    if "halves" not in sys.argv:
        px = 5
        fig = plt.figure(figsize=(12, 11.4), dpi=100, facecolor="white")
        for i, (pose, word, y0, hh) in enumerate((("Down", "down", 0.40, 0.45), ("Folded", "folded", 0.02, 0.32))):
            P = np.vstack([trimesh.bounds.corners(new(name(k)).copy().apply_transform(at(PLACE[pose][k])).bounds) for k in SHOW])
            box = -P[:, 0].max() - 2, P[:, 2].min() - 2, -P[:, 0].min() + 2, P[:, 2].max() + 2
            for j, (get, w, c) in enumerate(((old, "old", RED), (new, "new", GREEN))):
                a = fig.add_axes([0.02 + 0.49 * j, y0, 0.47, hh])
                q = scene(get, pose, box, px)
                a.imshow(q)
                a.axis("off")
                a.set_title(f"{word}, {w}", fontsize=20, color=c)
                if j and not i:
                    H, W = q.shape[:2]
                    tag(a, "piece behind the bow\n(holds the hinge)", (.27 * W, .06 * H), (.02 * W, .47 * H))
                    tag(a, "thumb lever\n(opens the lock)", (.68 * W, .30 * H), (.95 * W, .42 * H))
                    tag(a, "grip half (metal side)", (.50 * W, .62 * H), (.90 * W, .66 * H))
                    tag(a, "side wood\n(glued on the metal)", (.33 * W, .72 * H), (.0 * W, .72 * H))
                if j and i:
                    H, W = q.shape[:2]
                    tag(a, "long link\n(hinge arm)", (.46 * W, .60 * H), (.40 * W, .17 * H))
                    tag(a, "key\n(locks the handle)", (.32 * W, .85 * H), (.45 * W, .97 * H))
                    tag(a, "cheek\n(small wood)", (.65 * W, .53 * H), (.68 * W, .17 * H))
                    tag(a, "bow body\n(fixed under the bow)", (.75 * W, .60 * H), (.84 * W, .84 * H))
        fig.text(0.5, 0.905, "Changed outside: the piece behind the bow, one flat shape now", fontsize=17, ha="center")
        fig.suptitle("The handle looks almost the same, and is easier to mill", fontsize=25, y=0.98)
        fig.savefig(ROOT / "docs/cards/HANDLE-EASY-CAD_handle.png")
        plt.close(fig)
    if "handle" not in sys.argv:
        fig = plt.figure(figsize=(12, 6.4), dpi=100, facecolor="white")
        for i, (look, w) in enumerate((((0, -1, 0), "inside"), ((0, 1, 0), "outside"))):
            g = lambda m: (m.vertices, m.faces)
            p = Q.shot(g(old("HandleBoneLeft")), g(new("HandleBoneLeft")), look, (0, 0, 1), 6)
            for j, (q, t, c) in enumerate(zip(p, ("old", "new"), (RED, GREEN))):
                a = fig.add_axes([0.005 + 0.25 * (2 * i + j), 0.02, 0.24, 0.66])
                a.imshow(q)
                a.axis("off")
                a.set_title(f"{w}, {t}", fontsize=18, color=c)
                H, W = q.shape[:2]
                if j and not i:
                    tag(a, "no hollow\nhere any more", (.70 * W, .41 * H), (.20 * W, .54 * H))
                if j and i:
                    tag(a, "flat bed\n(wood glued on)", (.40 * W, .60 * H), (.72 * W, .74 * H))
        fig.suptitle("Left grip half (metal side of the handle): fewer steps to mill\norange = where old and new differ", fontsize=22, y=0.97)
        fig.savefig(ROOT / "docs/cards/HANDLE-EASY-CAD_halves.png")


if __name__ == "__main__":
    main()
