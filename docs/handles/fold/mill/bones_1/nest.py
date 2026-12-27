"""HANDLE-MILL-BONES-1: both bones in the smallest plate, inside faces up, at least GAP apart -> nest.json. Every turn in 5 degree steps, every shift by FFT on a 1 mm grid."""
import json

import numpy as np
from PIL import Image, ImageDraw
from shapely import affinity

from geo import HERE, bone, outline

GAP, N, WIDE = 10.0, 384, 120.0


def ras(p):
    im = Image.new("1", (N, N))
    x0, y0, x1, y1 = p.bounds
    ImageDraw.Draw(im).polygon([(x - x0, y - y0) for x, y in p.exterior.coords], fill=1)
    return np.asarray(im, np.float32), x1 - x0, y1 - y0


def view(side):
    """the outline as the cutter sees it from the inside: one of the two is mirrored"""
    p = outline(bone(side)).simplify(0.05)
    return affinity.scale(p, -1 if side == "right" else 1, 1, origin=(0, 0))


def main():
    A, B = view("right"), view("left")
    wide = A.buffer(GAP)
    fb = {}
    for b in range(0, 360, 5):
        a, w, h = ras(affinity.rotate(B, b, origin=(0, 0)))
        fb[b] = np.fft.rfft2(a), w, h
    d = np.fft.fftfreq(N, 1 / N)
    dy, dx = np.meshgrid(d, d, indexing="ij")
    out = []
    for a in range(0, 360, 5):
        ga, W, H = ras(affinity.rotate(wide, a, origin=(0, 0)))
        fa, W, H = np.fft.rfft2(ga), W - 2 * GAP, H - 2 * GAP
        for b, (f, w, h) in fb.items():
            free = np.fft.irfft2(np.conj(f) * fa, (N, N)) < 0.5        # B shifted by (dx, dy) in A's widened picture
            bw, bh = np.maximum(GAP + W, dx + w) - np.minimum(GAP, dx), np.maximum(GAP + H, dy + h) - np.minimum(GAP, dy)
            s = np.where(free, bw * bh, 1e9)
            i = np.unravel_index(s.argmin(), s.shape)
            t = np.where(free & (bh <= WIDE - 12), bw, 1e9)
            j = np.unravel_index(t.argmin(), t.shape)
            out += [("least area", s[i], bw[i], bh[i], a, b, dx[i] - GAP, dy[i] - GAP), ("strip", t[j], bw[j], bh[j], a, b, dx[j] - GAP, dy[j] - GAP)]
    o = {}
    for k in ("least area", "strip"):
        r = min((q for q in out if q[0] == k), key=lambda q: q[1])
        a, b = affinity.rotate(A, r[4], origin=(0, 0)), affinity.rotate(B, r[5], origin=(0, 0))
        sa = -a.bounds[0], -a.bounds[1]
        sb = r[6] - b.bounds[0], r[7] - b.bounds[1]
        a, b = affinity.translate(a, *sa), affinity.translate(b, *sb)
        u = a.union(b).bounds
        o[k] = {"box_mm": [round(u[2] - u[0], 1), round(u[3] - u[1], 1)], "least_gap_mm": round(a.distance(b), 2),
                "right": {"turn_deg": r[4], "shift": [round(sa[0] - u[0], 3), round(sa[1] - u[1], 3)]}, "left": {"turn_deg": r[5], "shift": [round(float(sb[0] - u[0]), 3), round(float(sb[1] - u[1]), 3)]}}
    (HERE / "nest.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=1))


if __name__ == "__main__":
    main()
