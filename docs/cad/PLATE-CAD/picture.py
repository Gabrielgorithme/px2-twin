"""PLATE-CAD: inner plate, old against new, seen from the inside (relief drawn from the two STEP files). -> old_new.png

    python docs/cad/PLATE-CAD/picture.py <old plate.step> <new plate.step>"""
import sys
from importlib import import_module
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
cad = import_module("docs.cad.PLATE-CAD.check").cad
X0, X1, Z0, Z1, H = -43.0, 9.0, 6.0, 24.0, 0.03


def relief(step: str) -> np.ndarray:
    """|y| of the plate's inner side at each pixel (nan: a hole right through)."""
    import gmsh

    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    cad(step, 7.5)(gmsh)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 60)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 3)
    gmsh.model.mesh.generate(2)
    tag, X, _ = gmsh.model.mesh.getNodes()
    at = np.zeros(int(tag.max()) + 1, int)
    at[tag] = np.arange(len(tag))
    T = X.reshape(-1, 3)[at[gmsh.model.mesh.getElementsByType(2)[1].astype(int)].reshape(-1, 3)]
    gmsh.finalize()
    nx, nz = int((X1 - X0) / H), int((Z1 - Z0) / H)
    out = np.full((nz, nx), np.inf)
    for t in T[(T[:, :, 0].max(1) > X0) & (T[:, :, 0].min(1) < X1) & (T[:, :, 2].max(1) > Z0)]:
        x, z = (t[:, 0] - X0) / H, (t[:, 2] - Z0) / H
        i0, i1, j0, j1 = max(int(x.min()), 0), min(int(x.max()) + 2, nx), max(int(z.min()), 0), min(int(z.max()) + 2, nz)
        d = (x[1] - x[0]) * (z[2] - z[0]) - (x[2] - x[0]) * (z[1] - z[0])
        if i0 >= i1 or j0 >= j1 or abs(d) < 1e-9:
            continue
        I, J = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1))
        a = ((x[1] - I) * (z[2] - J) - (x[2] - I) * (z[1] - J)) / d
        b = ((x[2] - I) * (z[0] - J) - (x[0] - I) * (z[2] - J)) / d
        k = (a > -1e-6) & (b > -1e-6) & (a + b < 1 + 1e-6)
        y = a * t[0, 1] + b * t[1, 1] + (1 - a - b) * t[2, 1]
        v = out[j0:j1, i0:i1]
        v[k] = np.minimum(v[k], y[k])
    return np.where(np.isinf(out), np.nan, out)


def main() -> None:
    f, ax = plt.subplots(2, 1, figsize=(12, 9.6), dpi=100, facecolor="white")
    for a, step, title in zip(ax, sys.argv[1:3], ("Before", "Now")):
        im = a.imshow(relief(step) - 3.5, origin="lower", extent=(X0, X1, Z0, Z1), cmap="Blues", vmin=-0.8, vmax=4.6, interpolation="antialiased")
        a.set_title(title, fontsize=20, weight="bold", loc="left")
        a.axis("off")
    for a, xy, at, s in ((ax[0], (-35.6, 21.9), (-31, 14.6), "pocket open on top:\nthe bolt guide can jump out"), (ax[0], (1.9, 10.0), (-13, 7.6), "sharp corner in the\nthinnest metal"),
                         (ax[1], (-33, 22.4), (-31, 14.6), "metal over the pocket\nkeeps the guide in"), (ax[1], (2.6, 9.0), (-13, 7.6), "rounded, 1.5 mm\nfurther ahead")):
        a.annotate(s, xy, at, fontsize=16, color="#c22020", weight="bold", ha="center", va="center", arrowprops=dict(arrowstyle="-|>", color="#c22020", lw=2.5))
    f.suptitle("The inner plates: guide locked in, thin spot rounded", fontsize=23, weight="bold", y=0.975)
    f.text(0.5, 0.02, "One inner plate seen from the inside, front end at the right. Darker = cut deeper, white = open through.", fontsize=13, ha="center", color="#666666")
    f.subplots_adjust(left=0.02, right=0.98, top=0.89, bottom=0.05, hspace=0.12)
    f.savefig(Path(__file__).with_name("old_new.png"))


if __name__ == "__main__":
    main()
