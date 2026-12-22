"""Rows at the four loads (old corner: fillet/results.json's 134.5 MPa/kN) and the picture for Gabriel.
    python -m docs.tens_resolve.corner.report -> results.json, docs/cards/TENSIONER-CORNER_done.png"""
import json
from pathlib import Path

import numpy as np

from docs.tens_resolve.corner.cases import REPO, TS

HERE = Path(__file__).resolve().parent


def main():
    f = json.loads((HERE / "final.json").read_text(encoding="utf-8"))
    root = f["r30_e15 root"]
    corner = root["peak_MPa_per_kN"]
    wing = (f["r30_e15 wing"]["peak_MPa_per_kN"] if "r30_e15 wing" in f
            else max(root["MPa_per_kN"][f"wing {s}"][0] for s in ("+y", "-y")))
    old = 134.5
    rows = [dict(load=k, Ts_N=t, allowable_MPa=a, old_corner_u=round(old * t / 1e3 / a, 3), corner_MPa=round(corner * t / 1e3),
                 corner_u=round(corner * t / 1e3 / a, 3), wing_u=round(wing * t / 1e3 / a, 3)) for k, (t, a) in TS.items()]
    for r in rows:
        print(r)
    (HERE / "results.json").write_text(json.dumps({"label": "simulated (CalculiX, linear per kN); loads simulated; support and knob "
        "load model assumed", "corner_MPa_per_kN": corner, "wing_MPa_per_kN": wing, "old_corner_MPa_per_kN": old,
        "rows": rows}, indent=1) + "\n", encoding="utf-8", newline="\n")
    picture()


def outline(r):
    """plan outline (part X, |Z|): block side z 10.55, tangent arc r (centres read back), arm's rear plane"""
    p = {2: (26.665, 12.55), 3: (25.892, 13.55)}[r]
    th = np.linspace(0, np.radians(75.39), 60)
    arc = np.c_[p[0] + r * np.sin(th), p[1] - r * np.cos(th)]
    return np.r_[[[22.0, 10.55]], arc, [arc[-1] + 9 * np.array([0.252171, 0.967683])]]


def picture():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from shapely.geometry import LineString, Polygon
    a, b = outline(2), outline(3)
    fig = plt.figure(figsize=(12, 7.6), dpi=100)
    ax = fig.add_axes([0.40, 0.03, 0.58, 0.84])
    body = Polygon(np.r_[b, [[36, b[-1, 1]], [36, 6], [22, 6]]])
    ax.fill(*np.array(body.exterior.coords).T, color="#d3d7dd")
    band = LineString(b[2:]).buffer(1.5, cap_style="flat").intersection(body)
    ax.fill(*np.array(band.exterior.coords).T, color="#a9cdec")
    ax.plot(*b.T, color="#1f6fb4", lw=5)
    ax.plot(*a.T, color="#c62828", lw=3, ls="--")
    ax.text(29.6, 13.6, "Tensioner arm", fontsize=14, color="#555")
    ax.text(23.0, 9.0, "block between\nthe handles", fontsize=14, color="#555")
    ax.set_xlim(22.8, 32.2); ax.set_ylim(8.2, 16.2); ax.set_aspect("equal"); ax.axis("off")
    fig.text(0.5, 0.92, "Tensioner: its weakest corner no longer bends in a hard dry fire", fontsize=21, ha="center")
    fig.text(0.03, 0.70, "102 % \u2192 87 %", fontsize=38, weight="bold", color="#222")
    fig.text(0.03, 0.61, "of what the metal can take, in the hardest\ndry fire expected (simulated)", fontsize=14, color="#444")
    fig.text(0.03, 0.42, "Old (red dashes): 2 mm corner,\nsharp lower edge", fontsize=17, color="#c62828")
    fig.text(0.03, 0.25, "New (blue): 3 mm corner,\nlower edge rounded 1.5 mm\n(light blue band)", fontsize=17, color="#1f6fb4")
    fig.savefig(REPO / "docs/cards/TENSIONER-CORNER_done.png", facecolor="white")


if __name__ == "__main__":
    main()
