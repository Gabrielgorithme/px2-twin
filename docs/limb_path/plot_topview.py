"""LIMB-PATH: top view of the limb centreline, 12-12 (CAD-A2/LIMB-CROWN era) / CAD-TOUCH (12-14) / LIMB-PATH (12-17).

Frame B (mm). Old shapes from their Sketch1 dimensions (coordinator's 12-16 read, C:/PX2work/scratch/limb_kink/analytic.py,
tip straight 47 mm); new shape from data/limb_path/sketch1_fit.json as drawn (tip straight 17 mm, decision 5).
Writes docs/limb_path/limb_path_topview.png.
"""
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FIT = json.loads((ROOT / "data/limb_path/sketch1_fit.json").read_text(encoding="utf8"))
TB = np.array(FIT["T_B"]); UB = np.array(FIT["u_B"]); NB = np.array(FIT["n_B"])
# (kind, length, signed radius); negative radius = bends toward the crown (clockwise in B)
OLD = {
    "Load": {"12-12": [("L", 58, 0), ("A", 42.43, -340.1), ("A", 54.66, -429.1), ("A", 51.11, -656), ("A", 33.8, -1401.89), ("L", 47, 0)],
             "CAD-TOUCH 12-14": [("L", 58, 0), ("A", 24.04786, 220.0), ("A", 23.583344, -65.246711), ("L", 50.166879, 0),
                                 ("A", 51.11, -656), ("A", 33.8, -1401.89), ("L", 47, 0)]},
    "Preload": {"12-12": [("L", 58, 0), ("A", 37.41, -1350.4), ("A", 54.38, -1795.9), ("A", 53.77, -2815.4), ("A", 36.44, -5938.93), ("L", 47, 0)],
                "CAD-TOUCH 12-14": [("L", 58, 0), ("A", 22.036833, 220.0), ("A", 22.005082, -124.147893), ("L", 101.707035, 0),
                                    ("A", 36.44, -5938.93), ("L", 47, 0)]},
}


def old_path(segs, ds=0.5):
    p = TB.copy(); th = math.atan2(UB[1], UB[0]); pts = [p.copy()]
    for kind, L, R in segs:
        k = 0.0 if kind == "L" else 1.0 / R
        n = max(1, int(round(L / ds)))
        for _ in range(n):
            h = L / n; tm = th + k * h / 2
            p = p + h * np.array([math.cos(tm), math.sin(tm)]); th += k * h; pts.append(p.copy())
    return np.array(pts)


def new_path(pose, tip_len=17.0, ds=0.5):
    segs = FIT["fits"][pose]["segments"]
    x, y = segs[0]["start"]; y = 0.0; th = math.radians(segs[0]["angle_start_deg"]); pts = [(x, y)]
    for i, s in enumerate(segs):
        L = tip_len if i == len(segs) - 1 else s["len_mm"]
        k = 0.0 if s["type"] == "line" else 1.0 / s["R_mm"]
        n = max(1, int(round(L / ds)))
        for _ in range(n):
            h = L / n; tm = th + k * h / 2
            x += h * math.cos(tm); y += h * math.sin(tm); th += k * h; pts.append((x, y))
    sk = np.array(pts)
    return TB + np.outer(sk[:, 0], NB) + np.outer(sk[:, 1], UB)


def offsets(ref, other):
    """signed offset of `other` from `ref` along +n (toward the TPU pad), against arc length on ref from the butt."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ref, axis=0).T))])
    out = []
    for q in other:
        i = np.argmin(np.hypot(*(ref - q).T)); i = min(max(i, 1), len(ref) - 2)
        t = ref[i + 1] - ref[i - 1]; t /= np.hypot(*t); nrm = np.array([-t[1], t[0]])
        if np.dot(nrm, NB) < 0:
            nrm = -nrm
        out.append((s[i] - 58.0, float(np.dot(q - ref[i], nrm))))
    return np.array(out)


def main():
    fig, ax = plt.subplots(2, 2, figsize=(13, 8.5))
    colours = {"12-12": "#7a7a7a", "CAD-TOUCH 12-14": "#d0482b", "LIMB-PATH 12-17": "#1f6fb4"}
    for j, pose in enumerate(("Load", "Preload")):
        new = new_path(pose)
        a = ax[0, j]
        for lab, segs in OLD[pose].items():
            p = old_path(segs); a.plot(p[:, 0], p[:, 1], color=colours[lab], lw=1.4, label=lab)
            o = offsets(new, p); ax[1, j].plot(o[:, 0], o[:, 1], color=colours[lab], lw=1.4, label=lab)
        a.plot(new[:, 0], new[:, 1], color=colours["LIMB-PATH 12-17"], lw=2.0, label="LIMB-PATH 12-17 (new)")
        a.set_aspect("equal"); a.set_title("%s: limb centreline, top view (frame B, mm, true scale)" % pose, fontsize=10)
        a.grid(alpha=0.3); a.legend(fontsize=8, loc="lower right")
        b = ax[1, j]
        b.axhline(0, color=colours["LIMB-PATH 12-17"], lw=2.0, label="LIMB-PATH 12-17 (new)")
        b.set_xlabel("s, mm (0 = clamp point; butt -58)"); b.set_ylabel("offset from the new line, mm (+ toward the TPU pad)")
        b.set_title("%s: sideways offset of the old shapes from the new one" % pose, fontsize=10)
        b.grid(alpha=0.3); b.legend(fontsize=8)
    fig.tight_layout()
    out = ROOT / "docs/limb_path/limb_path_topview.png"
    fig.savefig(out, dpi=110)
    print("wrote", out)


if __name__ == "__main__":
    main()
