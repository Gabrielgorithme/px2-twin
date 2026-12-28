"""BODY-PINS: one picture old against new per change, drawn to scale from the numbers in cover.json, block_out_sear_in.json and the edit scripts.
    python docs/cad/BODY-PINS/picture.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Poly, Rectangle

HERE = Path(__file__).resolve().parent
ALU, PAD, PIN, NEW, EDGE = "#c9ced6", "#f0d58a", "#6f7f95", "#d9480f", "#39424e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15})


def box(a, x0, x1, z0, z1, c, **k):
    for s in ((1, -1) if k.pop("both", True) else (1,)):
        a.add_patch(Rectangle((min(s * x0, s * x1), z0), abs(x1 - x0), z1 - z0, fc=c, ec=k.get("ec", EDGE), lw=1.1, zorder=k.get("z", 2)))


def layer(a, x0, x1, r, h, c, z=2):
    """a plate or pad cut through its hole: above and below the pin, both sides of the bow"""
    box(a, x0, x1, r, h, c, z=z)
    box(a, x0, x1, -h, -r, c, z=z)


def pair(title, name, h=6.4, span=25):
    f, ax = plt.subplots(2, 1, figsize=(12, h), dpi=100)
    f.suptitle(title, fontsize=23, fontweight="bold", x=.03, ha="left")
    for a, t in zip(ax, ("Before", "After")):
        a.set_aspect("equal")
        a.set_xlim(-span, span)
        a.axis("off")
        a.text(0, 1.0, t, transform=a.transAxes, fontsize=19, fontweight="bold", va="top")
    f.subplots_adjust(left=.03, right=.97, top=.87, bottom=.03, hspace=.08)
    return f, ax, lambda: (f.savefig(HERE / name, facecolor="white"), plt.close(f))


def tell(a, text, at, to, c=EDGE):
    a.annotate(text, at, to, color=c, fontsize=15, ha="center", va="center", arrowprops=dict(arrowstyle="-|>", color=c, lw=2), zorder=9)


def carriage():
    f, ax, save = pair("The two carriage pins can no longer slide out", "carriage_pins.png", 7.6, 27)
    for i, a in enumerate(ax):
        a.set_ylim(-9, 11)
        layer(a, 10.5, 12.5, 3.1, 8, ALU)
        layer(a, 10.5, 12.5, 2.5, 3.0, PAD)
        layer(a, 12.5, 14.5, 2.5, 4.0, PAD)
        layer(a, 3.5, 10.0, 2.5, 4.75, ALU)
        if i == 0:
            box(a, -16.5, 16.5, -2.5, 2.5, PIN, both=False)
            tell(a, "nothing holds\nthe ends", (16.7, 0), (23, 6), NEW)
            tell(a, "", (-16.7, 0), (-21, 5), NEW)
        else:
            box(a, -17.0, 14.5, -2.5, 2.5, PIN, both=False)
            box(a, 14.5, 17.5, -5, 5, NEW, both=False)
            for z0, z1 in ((2.0, 4.65), (-4.65, -2.0)):
                a.add_patch(Rectangle((-15.4, z0), .7, z1 - z0, fc=NEW, ec=EDGE, zorder=5))
            tell(a, "stock pin with a head", (17.6, 4.2), (21, 8.5), NEW)
            tell(a, "clip", (-15.4, 4.4), (-20, 8), NEW)
    save()


def pivot():
    f, ax, save = pair("The lever's pivot pin is shut in by the two arms", "lever_pivot.png", 6.6, 27)
    for i, a in enumerate(ax):
        a.set_ylim(-8, 9)
        layer(a, 3.5, 12.5, 1.5, 6.5, ALU)
        layer(a, 12.6, 16.9, 1.52, 5, "#9fb4cf")
        if i:
            box(a, 15.9, 16.9, -1.6, 1.6, NEW, z=3)
            box(a, -15.7, 15.7, -1.5, 1.5, PIN, both=False, z=4)
            tell(a, "1 mm of metal\nleft outside", (17.0, 0), (22.5, 5.5), NEW)
        else:
            box(a, -16.5, 16.5, -1.5, 1.5, PIN, both=False, z=4)
            tell(a, "open hole", (16.9, 0), (22, 5), NEW)
        a.text(0, 4, "body", ha="center", va="center", zorder=8)
        a.text(14.75, 3.2, "arm", ha="center", va="center", fontsize=12, zorder=8)
    save()


def safety():
    f, ax, save = pair("The safety bolt gets a screwdriver slot at each end", "safety_slot.png", 5.4, 21)
    for i, a in enumerate(ax):
        a.set_ylim(-4, 6)
        for x0, x1 in ((14.1, 16.5), (11.1, 14.1), (4.55, 11.1), (-15.5, -6.55)):
            box(a, x0, x1, -2, 2, "#b9c4d2", both=False)
        box(a, -6.55, 4.55, -1.25, 1.25, PIN, both=False)
        if i:
            box(a, 15.7, 16.5, -.4, .4, "white", both=False, z=6)
            box(a, -15.5, -14.7, -.4, .4, "white", both=False, z=6)
            tell(a, "0.8 mm slot", (16.4, .5), (14.5, 4.6), NEW)
            tell(a, "0.8 mm slot", (-15.4, .5), (-13.5, 4.6), NEW)
        else:
            tell(a, "smooth: nothing to turn it by", (16.6, 0), (10, 4.6), NEW)
    save()


def staked():
    f, ax, save = pair("Dents beside the hole keep the trigger pins in", "staked_pins.png", 6.4, 11)
    for i, a in enumerate(ax):
        a.set_ylim(-3.6, 4)
        for z0, z1 in ((1.5, 3.4), (-3.4, -1.5)):
            a.add_patch(Rectangle((-6, z0), 9, z1 - z0, fc=ALU, ec=EDGE, zorder=2))
        a.add_patch(Rectangle((-6, -1.5), 8.45, 3, fc=PIN, ec=EDGE, zorder=3))
        a.text(-3, 2.4, "plate", ha="center", va="center", zorder=8)
        a.text(-3, 0, "pin", ha="center", va="center", color="white", zorder=8)
        if i:
            for s in (1, -1):
                a.add_patch(Poly([(3.02, s * 1.75), (3.02, s * 2.55), (2.45, s * 2.15)], fc="white", ec=EDGE, zorder=5))
                a.add_patch(Poly([(3.0, s * 1.75), (3.0, s * 1.15), (2.55, s * 1.25), (2.5, s * 1.5), (2.5, s * 1.75)], fc=NEW, ec=NEW, zorder=5))
            tell(a, "centre-punch mark pushes\nthe edge over the pin", (3.05, 1.5), (7.4, 1.9), NEW)
        else:
            tell(a, "only glue", (2.6, 0), (7, 1.5), NEW)
    save()


def block():
    from block_out import cut
    from geo import parts
    from shapely.affinity import translate
    T = parts(handle=False)
    y = -5.0                                                            # the slice that shows the block's hook round the flat, inside the body
    want = {"StopBlock98A#1": NEW, "BackerFlatHSS2x4#1": "#30363d", "Sear#1": "#9fb4cf", "TriggerLeft#1": "#dde2e8", "TriggerRight#1": "#dde2e8", "NutV2#1": "#c3a6d6", "StopPin2x24#1": PIN,
            "MirrorSliderBody_MidPlateV2#1": ALU}
    way = json.loads((HERE / "block_out_sear_in.json").read_text())["way_out_shift_x_z"]
    f, a = plt.subplots(figsize=(12, 8), dpi=100)
    f.suptitle("The worn stop block comes out, glued pins stay in", fontsize=22, fontweight="bold", x=.03, ha="left")

    def draw(g, **k):
        for p in getattr(g, "geoms", [g]):
            if not p.is_empty:
                a.add_patch(Poly(list(p.exterior.coords), **k))
    for n, c in want.items():
        g = cut(T[n], y)
        if n.startswith("StopBlock"):
            for i, (dx, dz) in enumerate(way):
                if i in (0, len(way) - 2, len(way) - 1):
                    draw(translate(g, dx, dz), fc=c, ec=c, alpha=1.0 if i == 0 else .45, lw=1.5, zorder=6)
            cx, cz = g.centroid.x, g.centroid.y
            a.plot([cx + p[0] for p in way], [cz + p[1] for p in way], color=c, lw=3, zorder=7)
            a.annotate("", (cx + way[-1][0], cz + way[-1][1]), (cx + way[-2][0], cz + way[-2][1]), arrowprops=dict(arrowstyle="-|>", color=c, lw=3), zorder=7)
            a.text(cx + way[-1][0] - 7, cz + way[-1][1] - 1, "out", color=c, fontsize=18, fontweight="bold")
        else:
            draw(g, fc=c, ec=EDGE, lw=1.2, zorder=3 if n.startswith("Backer") else 2, alpha=.9)
    a.set_aspect("equal")
    a.set_xlim(-246, -176)
    a.set_ylim(-6, 42)
    a.axis("off")
    a.text(-245, -5, "Side view, cut through the body. Orange: the printed block, in place, slid back, and lifted out.", fontsize=14)
    f.subplots_adjust(left=.02, right=.98, top=.92, bottom=.02)
    f.savefig(HERE / "stop_block_out.png", facecolor="white")


def hub():
    from block_out import cut
    from geo import parts
    from shapely.geometry import Point
    g = cut(parts(handle=False)["PlateArm#1"], 15.0)
    f, ax = plt.subplots(1, 2, figsize=(12, 6.4), dpi=100)
    f.suptitle("A bigger lever hub keeps the trigger's stop bolt in", fontsize=23, fontweight="bold", x=.03, ha="left")
    for i, a in enumerate(ax):
        h = g.union(Point(-229.887, 6).buffer(5.7, 64)) if i else g
        a.add_patch(plt.Circle((-223.08, 6.42), 2, fc=NEW, ec=EDGE, zorder=2))
        for q in getattr(h, "geoms", [h]):
            a.add_patch(Poly(list(q.exterior.coords), fc="#9fb4cf", ec=EDGE, lw=1.5, alpha=.85, zorder=3))
        a.add_patch(plt.Circle((-229.887, 6), 1.5, fc=PIN, ec=EDGE, zorder=4))
        a.set_aspect("equal")
        a.set_xlim(-238, -214)
        a.set_ylim(-5, 17)
        a.axis("off")
        a.text(.02, .97, ("Before", "After")[i], transform=a.transAxes, fontsize=19, fontweight="bold", va="top")
        a.annotate("covers 0.85 mm" if i else "covers 0.15 mm", (-224.7, 7.0), (-222, 14), color=NEW, fontsize=16, ha="center", arrowprops=dict(arrowstyle="-|>", color=NEW, lw=2), zorder=9)
        a.text(-217.5, 7.2, "stop bolt", color=NEW, fontsize=14, ha="center", va="center")
    f.subplots_adjust(left=.02, right=.98, top=.9, bottom=.02)
    f.savefig(HERE / "hub_cover.png", facecolor="white")


if __name__ == "__main__":
    carriage(), pivot(), safety(), staked(), block(), hub()
