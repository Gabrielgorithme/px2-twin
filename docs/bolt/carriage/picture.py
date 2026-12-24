"""BOLT-CARRIAGE: the picture that goes with the question to Gabriel (docs/cards/BOLT-CARRIAGE_hang.png).
Drawn CAD sections (mesh of p2_sized), side view; the carriage where it first meets the bolt.

    python docs/bolt/carriage/picture.py
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely import affinity
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "px2_twin/web/3d/checks"), str(HERE)]
import small_movers as sm  # noqa: E402
from stroke import MESH, outline  # noqa: E402

from px2_twin.core.bolt_carriage import clearance_mm  # noqa: E402


def main():
    G = sm.Geo(MESH)
    c = G.map["parts"]["carriage"]
    o = c["cad_pose"]
    R = json.loads((HERE / "stroke.json").read_text(encoding="utf-8"))
    rows = R["meet_pose"]
    x, tilt = rows["rear_pin_x"], rows["tilt_deg"]
    assert abs(clearance_mm(x, 6.0, tilt)) < 0.05
    car = unary_union([G.section(n, y) for n in c["nodes"] for y in (-9.5, -5.1, 0.0, 5.1, 9.5)])
    car = affinity.rotate(affinity.translate(car, x - o["origin_B"][0], 6.0 - o["origin_B"][2]), tilt - o["angle_deg"], origin=(x, 6.0))
    body = G.section("SliderBody_MidPlateV2#1", 5.0)
    nut = unary_union([G.section(n, 2.2) for n in G.map["parts"]["nut"]["nodes"]])
    bolt = unary_union(list(outline(193.3).values()))
    fig, ax = plt.subplots(figsize=(12, 5.2), dpi=100)

    def fill(g, **k):
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon":
                ax.fill(*p.exterior.xy, **k)
                for h in p.interiors:
                    ax.fill(*h.xy, color="white", zorder=k.get("zorder", 1) + 0.1, lw=0)
    fill(body, color="#e4e7ea", zorder=1)
    fill(nut, color="#9aa3ab", zorder=3)
    fill(car, color="#e07b39", zorder=4, alpha=0.95)
    fill(bolt, color="#2f6db3", zorder=5)
    ax.plot([-183.2], [25.0], "o", ms=9, color="#111", zorder=6)
    kw = dict(fontsize=15, ha="center", arrowprops=dict(arrowstyle="-|>", lw=2, color="#333"))
    ax.annotate("string, still pulled back", (-183.2, 26), (-165, 52), **kw)
    ax.annotate("the bolt", (-95, 28.6), (-95, 43), color="#2f6db3", **kw)
    ax.annotate("the carriage\nhits the bolt here", (rows["touch_x"], 23.5), (-30, 47), color="#b3541a", fontweight="bold", **kw)
    ax.annotate("", (-178, -22), (-20, -22), arrowprops=dict(arrowstyle="-|>", lw=3, color="#b3541a"))
    ax.text(-99, -33, "it has to come all the way back here to hold the string", fontsize=15, ha="center", color="#b3541a")
    ax.set_title("With a bolt on, the lever cannot take the string back", fontsize=21, fontweight="bold", pad=12)
    ax.set_xlim(-222, 28)
    ax.set_ylim(-38, 63)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(REPO / "docs/cards/BOLT-CARRIAGE_hang.png", facecolor="white")


if __name__ == "__main__":
    main()
