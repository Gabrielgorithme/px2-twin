"""BOLTGUIDE-WALLS: the guide before and after the slopes, from the two STEP exports (part frame, mm: X along the bar,
z above the trough bottom). Writes slope.json and the card.

    python docs/cad/BOLTGUIDE-WALLS/check_slope.py scratch/guide_old.step scratch/guide_new.step      (1 min, no SolidWorks)

1. metal: new minus old must be nothing; what was removed, and where;
2. hold: BOLT-G's check (`guide_g.lateral_escape`: side force over weight that starts the shaft over the wall) at every
   section of the cradle, and the length of cradle that still stops the roll;
3. string: the slope a straight string (across y, at the dry fire's height, height.json) meets and has to climb.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
from height import hold  # noqa: E402

X_B0 = -173.096  # frame B x of the part's origin: front face X 161.46 is B x -11.636 (mesh set px2_2026-12-21)
Y_WALL = 3.1
XS = np.arange(146.0, 161.45, 0.02)


def solids(old: str, new: str) -> tuple[dict, dict]:
    import gmsh

    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setNumber("Geometry.ToleranceBoolean", 5e-3)  # the two zone A planes differ by 0.002
        occ, vol = gmsh.model.occ, {}
        a, b = occ.importShapes(old), occ.importShapes(new)
        occ.synchronize()
        vol["old"], vol["new"] = occ.getMass(*a[0]), occ.getMass(*b[0])
        for k, p, q in (("added", b, a), ("removed", a, b)):
            r, _ = occ.cut(p, q, removeObject=False, removeTool=False)
            vol[k] = sum(occ.getMass(*t) for t in r)
            occ.synchronize()
            if r and k == "removed":
                bb = [occ.getBoundingBox(*t) for t in r]
                vol["removed_X"] = [round(min(t[0] for t in bb), 2), round(max(t[3] for t in bb), 2)]
        prof = {}
        for tag, s in (("old", a), ("new", b)):
            # the wall's top along X: the section of the solid with the plane y = Y_WALL, meshed as curves
            pl = occ.addRectangle(140, -4, 0, 25, 8)
            occ.rotate([(2, pl)], 140, 0, 0, 1, 0, 0, math.pi / 2)
            occ.translate([(2, pl)], 0, Y_WALL, 0)
            sec, _ = occ.intersect([(2, pl)], s, removeTool=False)
            occ.synchronize()
            seg = []
            for _, c in gmsh.model.getBoundary(sec, oriented=False):
                lo, hi = gmsh.model.getParametrizationBounds(1, c)
                seg.append(np.array(gmsh.model.getValue(1, c, np.linspace(lo[0], hi[0], 400))).reshape(-1, 3)[:, [0, 2]])
            z = np.full(len(XS), -np.inf)
            for p in seg:
                p = p[np.argsort(p[:, 0])]
                if np.ptp(p[:, 0]) > 1e-6:
                    z = np.maximum(z, np.where((XS >= p[0, 0]) & (XS <= p[-1, 0]), np.interp(XS, p[:, 0], p[:, 1]), -np.inf))
            prof[tag] = z
        return vol, prof
    finally:
        gmsh.finalize()


def climb(z: np.ndarray, zc: float, r: float, forward: bool) -> dict:
    """Slope of the string centre's path when it is pushed over the profile: at first contact, and the steepest after."""
    off = np.linspace(-r, r, 201)
    c = np.array([np.max(np.interp(x + off, XS, z, left=-9, right=-9) + np.sqrt(r * r - off ** 2)) for x in XS])
    if not forward:
        c = c[::-1]
    i = int(np.argmax(c > zc))
    top = int(np.argmax(c >= c.max() - 0.01))
    s = np.degrees(np.arctan(np.diff(c) / 0.02))
    return {"slope_at_first_touch_deg": round(float(np.median(s[i:i + 5])), 0), "steepest_deg": round(float(s[i:top].max()), 0),
            "rise_mm": round(float(c.max() - zc), 2)}


def card(prof: dict, zs: float, r: float) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(12, 8), dpi=100)
    for ax, k, name in zip(axes, ("old", "new"), ("Before", "After")):
        ax.fill_between(XS, -2.68, prof[k], color="#aab4be", ec="#44505c", lw=2)
        if k == "new":
            ax.plot(XS, prof["old"], color="#c0392b", lw=2, ls="--")
            ax.text(153.9, 2.15, "old shape (dashed)", color="#c0392b", ha="center", fontsize=15)
        for x, dx in ((144.6, 1.3), (163.2, -1.3)):
            ax.add_patch(plt.Circle((x, zs), r, color="#2e86de"))
            ax.annotate("", (x + 2 * dx, zs), (x + 0.8 * dx, zs), arrowprops=dict(arrowstyle="-|>", color="#2e86de", lw=3))
        ax.text(144.6, zs + 1.3, "string", color="#1b5fa8", ha="center", fontsize=17)
        ax.text(153.9, -1.2, "bolt guide, front end", ha="center", fontsize=17)
        ax.text(142.2, 3.6, name, fontsize=24, weight="bold")
        ax.set_xlim(142, 165)
        ax.set_ylim(-2.9, 4.6)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.suptitle("Both ends now slope, so the string of a dry fire\nslides over instead of hitting a step", fontsize=25)
    fig.tight_layout()
    fig.savefig(REPO / "docs/cards/BOLTGUIDE-WALLS_done.png", facecolor="white")


def main() -> None:
    vol, prof = solids(*sys.argv[1:3])
    h = json.loads((HERE / "height.json").read_text(encoding="utf-8"))
    r = h["string_d_mm"] / 2
    zs = h["paths"]["dry_fire"]["z_min"] - h["trough_bottom_z"]
    need = 1.35  # height.json: lowest wall that passes BOLT-G's check
    out = {"label": "CAD geometry (STEP), string height simulated", "volumes_mm3": {k: v if isinstance(v, list) else round(v, 3) for k, v in vol.items()},
           "highest_new_minus_old_mm": round(float(np.max(prof["new"] - prof["old"])), 4), "string_centre_z": round(zs, 3)}
    for k, z in prof.items():
        ok = XS[z >= need]
        full = XS[z >= z.max() - 0.01]
        out[k] = {"wall_top_mm": round(float(z.max()), 2), "hold_at_full_height": hold(round(float(z.max()), 3)),
                  "cradle_that_stops_the_roll_X": [round(float(ok[0]), 2), round(float(ok[-1]), 2)],
                  "its_length_mm": round(float(ok[-1] - ok[0]), 2), "its_middle_B_x": round(float(ok.mean()) + X_B0, 2),
                  "full_height_length_mm": round(float(full[-1] - full[0]), 2),
                  "string_going_forward": climb(z, zs, r, True), "string_coming_back": climb(z, zs, r, False)}
    out["hold_passes"] = bool(out["new"]["hold_at_full_height"]["bolt_g_F_over_W"] is None and out["new"]["its_length_mm"] > 0)
    (HERE / "slope.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
    card(prof, zs, r)


if __name__ == "__main__":
    main()
