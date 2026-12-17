"""SEAR-7075C: outline pictures of each route's 7075 sear against today's sear (2D, frame B, schematic where noted).

Today's sear = SEAR-CHK's read-back of Sear.SLDPRT (SEAR-BUSH save): centre plate (grey) and the two cheeks.
  R1: today's plates without the tooth + the pad/cap pocket (schematic, sized in routes.json R1) + the bare Ø3 dowel;
  R2: centre plate with SEAR-CHK's T1 full tooth, lock pin moved to option A, TRIG-STOPS2's eccentric sleeve;
  R3: no tooth, no lobe step, cheeks with the head grown 1.0 mm (cheek_fe "deep"); the trigger hook and TPU liner
      (routes.json R3) shown in frame B with the sear at first contact (-34 deg) and latched (ghost);
  R4: today's tooth with the 0.6 mm skin (OD 4.2) on the dowel and the TPU grommet bore (OD from routes.json R4)
      the frame plates would need.
    python docs/sear_7075c/outlines.py   -> docs/sear_7075c/outlines.png
Labels: today's outlines measured (CAD read-back); route outlines simulated (2D) or schematic (R1 pocket, R4 grommet).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT, ROOT / "docs" / "trig_stops2", ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402

PS = (-195.43266, 9.59015)
PT = (-215.89, 6.0)
AXLE = (-201.8449, 0.6459)


def plates():
    P = json.loads((ROOT / "docs/sear_chk/cad_profiles.json").read_text())["plates"]
    return {k: Polygon(v["exterior"], v["holes"]) for k, v in P.items()}


def draw(ax, g, **kw):
    fill = kw.pop("fill", None)
    for p in getattr(g, "geoms", [g]):
        if p.is_empty:
            continue
        x, y = p.exterior.xy
        if fill:
            ax.fill(x, y, color=fill, alpha=kw.pop("alpha", 0.35), lw=0)
        ax.plot(x, y, **kw)
        for r in p.interiors:
            x, y = r.xy
            ax.plot(x, y, **{**kw, "lw": kw.get("lw", 1.0) * 0.6})


def today(ax):
    P = plates()
    draw(ax, P["centre"], color="0.55", lw=0.8, ls="--")
    draw(ax, P["cheek_p"], color="0.55", lw=0.8, ls="--")


def main():
    R = json.loads((HERE / "routes.json").read_text())
    s2 = json.loads((ROOT / "docs/trig_stops2/stops2.json").read_text())
    P = plates()
    tooth_c = Polygon(s2["tooth"]["centre"]["outline_B_latch_pose"]).buffer(0.05)
    fig, axs = plt.subplots(2, 2, figsize=(13, 13))
    # R1
    ax = axs[0, 0]
    today(ax)
    centre = P["centre"].difference(tooth_c)
    draw(ax, centre, color="C0", lw=1.3)
    draw(ax, P["cheek_p"], color="C0", lw=1.0)
    a_c = -40.0                                 # bare dowel in the sear frame near its contact (schematic)
    d = affinity.rotate(Point(-202.50, 14.18), a_c, origin=PS)
    dowel = Point(d.x, d.y).buffer(1.5, 64)
    pad = Point(d.x, d.y).buffer(1.6 + 1.4 + R["R1"]["pad"]["t_pad_mm"], 64).difference(Point(d.x, d.y).buffer(1.6, 64))
    pad = pad.intersection(Point(PS).buffer(12, 64)).difference(Point(PS).buffer(6.0, 64))
    draw(ax, pad, color="C3", lw=1.0, fill="C3")
    draw(ax, dowel, color="k", lw=1.0)
    ax.set_title("R1 inverted stop: cap + TPU pad (red, schematic) in the centre band, bare Ø3 dowel\n"
                 "lock pin must hand 0.91 of the stop torque to the cheeks", fontsize=9)
    # R2
    ax = axs[0, 1]
    today(ax)
    full = P["centre"].union(Polygon(s2["tooth"]["centre"]["outline_B_latch_pose"]).buffer(0))
    draw(ax, full, color="C1", lw=1.3)
    draw(ax, P["cheek_m"], color="C1", lw=1.0)
    draw(ax, Point(-197.939, 6.613).buffer(0.75, 32), color="C1", lw=1.3)
    sl = affinity.rotate(Point(-202.50, 14.18).buffer(3.25, 64), -33.6, origin=PS)
    draw(ax, affinity.rotate(Point(-202.50, 14.18).buffer(3.25, 64), 33.6, origin=PS), color="C3", lw=0.8)
    ax.set_title("R2 refinement suite: T1 full tooth, lock pin at option A (B(-197.94, 6.61)),\n"
                 "TRIG-STOPS2 sleeve (red, sear frame at first contact)", fontsize=9)
    # R3 (frame B)
    ax = axs[1, 0]
    import hw_geom as H
    deep = None
    try:
        from docs.sear_7075c import cheek_fe as CF
        deep = CF.profile("deep")
    except Exception as e:  # noqa: BLE001
        print("deep profile not drawn:", e)
    for a, ls, col in ((0.0, "--", "0.6"), (-34.0, "-", "C2")):
        g_c = affinity.rotate(P["centre"].difference(tooth_c), -a, origin=PS)
        draw(ax, g_c, color=col, lw=1.0, ls=ls)
        if deep is not None:
            draw(ax, affinity.rotate(deep, -a, origin=PS), color=col, lw=1.2, ls=ls)
        draw(ax, affinity.rotate(Point(AXLE).buffer(3.5, 64), -a, origin=PS), color=col, lw=1.0, ls=ls)
    hook = Polygon(R["R3"]["hook_outline_trigger_rest_frame"])
    Rs, t = R["R3"]["R_s_liner_mm"], R["R3"]["t_liner_mm"]
    for th, col in ((3.2, "C3"), (19.871, "0.7")):
        hk = affinity.rotate(hook, -th, origin=PT)
        liner = hk.intersection(Point(PT).buffer(Rs + t, 128))
        draw(ax, hk, color=col, lw=0.9)
        draw(ax, liner, color=col, lw=0.6, fill=col if th < 10 else None)
    draw(ax, H.place(H.trigger_B(), "trigger", 3.2), color="0.75", lw=0.6)
    ax.plot(*PT, "k+")
    ax.set_title("R3 trigger-pocket stop (frame B): bush caught by a TPU liner (red) on a trigger hook,\n"
                 "concentric with the trigger pivot; trigger at 3.2 deg (red) and 19.9 deg (grey); head grown 1.0", fontsize=9)
    ax.set_xlim(-206, -182)
    ax.set_ylim(-9, 21)
    # R4
    ax = axs[1, 1]
    today(ax)
    draw(ax, P["centre"], color="C4", lw=1.3)
    draw(ax, P["cheek_m"], color="C4", lw=1.0)
    od = R["R4"]["grommet_OD_mm"]
    c4 = affinity.rotate(Point(-202.50, 14.18), 33.6, origin=PS)
    draw(ax, Point(c4.x, c4.y).buffer(2.1, 64), color="C3", lw=1.0, fill="C3")
    draw(ax, Point(c4.x, c4.y).buffer(1.5, 64), color="k", lw=1.0)
    draw(ax, Point(c4.x, c4.y).buffer(od / 2, 64), color="C3", lw=0.8, ls=":")
    ax.set_title(f"R4 thin sleeve: 0.6 mm skin (OD 4.2) on the dowel, grommet bore OD {od:.1f} needed\n"
                 "in the frame plates (dotted; plate edge 3.42 from the dowel)", fontsize=9)
    for ax in axs.ravel():
        ax.set_aspect("equal")
        ax.grid(lw=0.3)
        if ax is not axs[1, 0]:
            ax.set_xlim(-207, -186)
            ax.set_ylim(-4, 22)
    fig.suptitle("SEAR-7075C: route outlines (colour) vs today's sear (grey dashed), frame B mm, latch pose unless noted",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(HERE / "outlines.png", dpi=110)


if __name__ == "__main__":
    main()
