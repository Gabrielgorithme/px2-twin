"""One picture for Gabriel: the handle down and folded, side view, from the assembly's own places and shapes -> docs/cards/HANDLE-CAD-ASM_down_folded.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from clear import *


def tri(f, T):
    t = np.asarray(solid(f).to_mesh().vert_properties)[:, :3][np.asarray(solid(f).to_mesh().tri_verts)]
    t = t @ T[:3, :3].T + T[:3, 3]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    k = n[:, 1] > 0.02                                             # seen from the left side
    return t[k], n[k]


def show(ax, r, title):
    P, C, D = [], [], []
    def add(f, T, c):
        t, n = tri(f, T)
        s = .45 + .55 * np.clip(n @ np.array([.35, .8, .5]), 0, 1)
        P.append(t[:, :, [0, 2]]), C.append(np.clip(np.array(c) * s[:, None], 0, 1)), D.append(t[:, :, 1].mean(1))
    for k, v in bow["Preload"]["parts"].items():
        if not (k.startswith("A. Handles-1/") and k.split("/", 1)[1] in new) and "HandleStock" not in k:
            add(v["mesh"], PLACE["Preload"][k], (.86, .87, .89))
    for n in new:
        c = (.62, .40, .24) if "Wood" in n or "Cheek" in n else (.36, .55, .78) if "Bone" in n else (.95, .62, .2) if "Lever" in n or "Key" in n else (.5, .55, .62)
        add(mesh[n], THandles["Load"] @ M(r["places"][n]), c)
    P, C, D = np.concatenate(P), np.concatenate(C), np.concatenate(D)
    o = np.argsort(D)
    ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors=C[o], linewidths=.2))
    ax.set_xlim(-480, -150), ax.set_ylim(-160, 110), ax.set_aspect("equal"), ax.axis("off")
    ax.set_title(title, fontsize=22)


if __name__ == "__main__":
    fig, a = plt.subplots(1, 2, figsize=(12, 6.4), dpi=100)
    show(a[0], poses[0], "Down, in your hand")
    show(a[1], poses[13], "Folded up behind the bow")
    fig.suptitle("The new handle is in your crossbow's CAD", fontsize=25, y=.985)
    fig.tight_layout(rect=(0, 0, 1, .93))
    fig.savefig(ROOT / "docs/cards/HANDLE-CAD-ASM_down_folded.png", facecolor="white")
