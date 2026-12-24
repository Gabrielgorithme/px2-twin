"""The one picture for Gabriel: the three mechanisms side by side, cut through the middle, down and folded.
Run: python docs/handles/fold/picture.py -> docs/cards/HANDLE-CONCEPT_three.png"""
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import interface as I
import mechanisms as M

C = {"fixed": "#8b97a3", "moving": "#3f7fc4", "latch": "#d9482b", "wood": "#d9a066", "bow": "#e6e8ea", "arm": "#f5a623", "hand": "#b8705a"}
TITLE = {"pin": "1  Button", "rocker": "2  Hook", "key": "3  Pull and turn"}
HOW = {"pin": "Press the button 4 mm, swing, it locks", "rocker": "Lift the thumb tab, swing, it clicks",
       "key": "Press the pad, pull 8 mm, swing, let go"}
NOTE = {   # (text, point down or folded, text position)
    "pin": [[("8 mm steel pin\nlocks the grip", (-308, -31), (-366, -72)), ("Thumb button,\nmoves the pin", (-274, -41), (-253, 8)), ("Folding pin\n8 mm steel", (-334, -16), (-376, 30)),
             ("Bone inside the wood\n12 mm aluminium", (-279, -60), (-256, -112))],
            [("Same red pin, second hole:\ntakes the cocking pull", (-364, -16), (-352, -62)), ("Shoulder stops it\ngoing too far", (-325, 5), (-330, 62))]],
    "rocker": [[("14 mm wide hook\nlocks the grip", (-330, -36), (-366, -72)), ("Folding pin\n8 mm steel", (-334, -16), (-376, 30)),
                ("Two side plates\n5 mm aluminium", (-279, -60), (-256, -112)), ("Thumb tab: the design gets\na pad that a sliding\nhand cannot open", (-277, -38), (-256, 8))],
               [("Same hook, second notch:\ntakes the cocking pull", (-343, 3), (-352, -62)), ("Shoulder stops it\ngoing too far", (-325, 5), (-330, 62))]],
    "key": [[("14 mm wide key\nlocks the grip", (-330, -33), (-366, -72)), ("Folding pin\n8 mm steel", (-334, -16), (-376, 30)), ("Thumb pad frees\na small catch", (-274, -41), (-253, 8)),
             ("Two side plates, 6.5 mm\naluminium at the neck", (-303, -37), (-256, -112))],
            [("Same key, second slot:\ntakes the cocking pull", (-345, -5), (-352, -62)), ("Your push drives\nthe key deeper", (-352, 0), (-330, 62))]],
}


def draw(ax, geom, color, alpha=1.0, z=2, lw=0.8, edge="#333333"):
    for p in getattr(geom, "geoms", [geom]):
        if p.geom_type != "Polygon" or p.is_empty:
            continue
        from matplotlib.path import Path
        from matplotlib.patches import PathPatch
        rings = [p.exterior, *p.interiors]
        v = np.vstack([np.asarray(r.coords) for r in rings])
        k = np.concatenate([[Path.MOVETO] + [Path.LINETO] * (len(r.coords) - 2) + [Path.CLOSEPOLY] for r in rings])
        ax.add_patch(PathPatch(Path(v, k), fc=color, ec=edge, lw=lw, alpha=alpha, zorder=z))


def main():
    fig, axs = plt.subplots(2, 3, figsize=(15, 12.2), gridspec_kw=dict(wspace=0.02, hspace=0.03, left=0.045, right=0.995, top=0.87, bottom=0.05))
    bow, arm0, arm1 = I.body(24), I.arm_at(I.ARM_CAD_DEG), I.arm_at(I.ARM_STOP_DEG)
    for c, name in enumerate(M.BUILD):
        parts, _ = M.BUILD[name]()
        for r, deg in enumerate((0, I.FOLD)):
            ax = axs[r][c]
            draw(ax, bow, C["bow"], z=1, edge="#9aa0a6")
            draw(ax, I.side(I.bow()["TriggerLeft#1"]), C["bow"], z=1, edge="#9aa0a6")
            draw(ax, arm1 if r else arm0, C["arm"], 0.85 if r else 0.5, z=1, edge="#a86f00")
            if r:
                draw(ax, I.sweep(), C["arm"], 0.13, z=0, lw=0)
            for p, g, y0, y1 in M.shapes(name, parts, deg):
                if p.name in ("ear right", "spring right", "spring left", "spring post", "catch post"):
                    continue
                if p.name in ("plate right", "grip right", "spacer", "base foot left"):
                    continue
                wood = p.loft
                order = {"fixed": 3, "moving": 5, "latch": 7}[p.group]
                if p.name == "folding pin":
                    order = 8
                draw(ax, g, C["wood"] if wood else C[p.group], 0.75 if wood else 0.45 if p.name.startswith("plate") else 0.92, z=4 if wood else order)
            h = I.hand_zone()
            h = I.fold(h) if r else h
            ax.plot(*h.exterior.xy, color=C["hand"], lw=2, ls=(0, (5, 3)), zorder=9)
            for txt, pt, at in NOTE[name][r]:
                ax.annotate(txt, pt, at, fontsize=13, ha="center", va="center", zorder=20, linespacing=1.15,
                            bbox=dict(fc="white", ec="#999999", lw=0.6, boxstyle="round,pad=0.25"),
                            arrowprops=dict(arrowstyle="-|>", lw=1.3, color="#222222", shrinkA=0, shrinkB=1))
            ax.set_aspect("equal")
            ax.set_xlim((-402, -218) if not r else (-455, -271))
            ax.set_ylim((-157, 43) if not r else (-85, 115))
            ax.set_xticks([]), ax.set_yticks([])
            for s in ax.spines.values():
                s.set_color("#cccccc")
            if not r:
                ax.set_title(f"{TITLE[name]}\n", fontsize=22, fontweight="bold", loc="center", pad=2)
                ax.text(0.5, 1.018, HOW[name], transform=ax.transAxes, ha="center", fontsize=15)
        axs[0][0].set_ylabel("Down: pistol grip", fontsize=18, labelpad=8)
        axs[1][0].set_ylabel("Folded up: cocking handle", fontsize=18, labelpad=8)
    fig.suptitle("Three ways to lock the folding handle", fontsize=27, fontweight="bold", y=0.985)
    fig.legend(handles=[Patch(fc=C["fixed"], label="new part on the bow"), Patch(fc=C["moving"], label="metal in the handle"),
                        Patch(fc=C["wood"], label="wood"), Patch(fc=C["latch"], label="lock"), Patch(fc=C["arm"], label="cocking arm and its path"),
                        Line2D([], [], color=C["hand"], ls="--", lw=2, label="room for a large hand")], loc="lower center", ncol=6, fontsize=13.5, frameon=False)
    out = I.ROOT / "docs/cards/HANDLE-CONCEPT_three.png"
    fig.savefig(out, dpi=85, facecolor="white")


if __name__ == "__main__":
    main()
