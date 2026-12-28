"""MAGNET-DISC: pull on the hand bar's magnet, lever folded, today (6 x 2 under the steel strip) and new (the same 6 x 2 under a 10 x 3 x 2 block magnet).
Hand calculation (magnetostatics: each magnet is two charged faces).    -> pull.json

Today's steel strip is taken as a perfect iron plate of its real size (charges solved on 0.4 mm panels): that flatters today a little. LEVER-MAGNET only gave
the two ends, no help from the strip and an endless iron plate. Also here: how hard each arrangement pulls on the steel pins that pass (soft iron cylinder
lying across the field, an upper estimate)."""
import json
from pathlib import Path

import numpy as np

import block_shape as D

MU, PER_G = 4e-7 * np.pi, 0.54
BAR_X, FACE = -9.906, -1.944                                        # the bar's magnet: middle, upper face, folded
GRADES = {"N52": 1.43, "N45": 1.33, "sold as N52, really N35": 1.19}
LOW = D.POCKET["z"][0] - D.UNDER["t"]                                # the upper disc's lower face, block on its pocket's lower wall


def faces(x, d, z, t, br, n=16, m=32):
    """a magnet as points (x, y, z) with charge br*area, mm: upper face +, lower face -"""
    g, w = np.polynomial.legendre.leggauss(n)
    r, a = (g + 1) * d / 4, (np.arange(m) + 0.5) * 2 * np.pi / m
    P = np.c_[(r[:, None] * np.cos(a)).ravel() + x, (r[:, None] * np.sin(a)).ravel()]
    q = np.repeat(w * d / 4 * r * 2 * np.pi / m, m) * br
    return np.concatenate([np.c_[P, np.full(len(P), z + t)], np.c_[P, np.full(len(P), z)]]), np.concatenate([q, -q])


def block(br, z, n=30):
    g, w = np.polynomial.legendre.leggauss(n)
    X, Y = np.meshgrid(g * D.BLOCK["w"] / 2 + D.BLOCK["x"], g * D.BLOCK["length"] / 2, indexing="ij")
    P, q = np.c_[X.ravel(), Y.ravel()], (w[:, None] * w[None]).ravel() * D.BLOCK["w"] * D.BLOCK["length"] / 4 * br
    return np.concatenate([np.c_[P, np.full(len(P), z + D.BLOCK["t"])], np.c_[P, np.full(len(P), z)]]), np.concatenate([q, -q])


def field(p, P, q):
    """T at points p"""
    d = p[:, None] - P[None]
    return (q[None, :, None] * d / (d * d).sum(2)[..., None] ** 1.5).sum(1) / (4 * np.pi)


def up(src, bar):
    """N, upwards on the bar's magnet"""
    P, q = bar
    return float((q * field(P, *src)[:, 2]).sum() / MU * 1e-6)


def strip(br, bar, h=0.4):
    """charges the strip (4.8 x 9 x 2, magnet's upper face on it) takes on, both magnets in place"""
    c, dims, P, A = np.array([-10.587, 0, 3.4]), (4.8, 9.0, 2.0), [], []
    for k in range(3):
        a, b = [i for i in range(3) if i != k]
        na, nb = round(dims[a] / h), round(dims[b] / h)
        U, V = np.meshgrid((np.arange(na) + 0.5) / na * dims[a] - dims[a] / 2, (np.arange(nb) + 0.5) / nb * dims[b] - dims[b] / 2, indexing="ij")
        for s in (-1, 1):
            f = np.zeros((U.size, 3))
            f[:, a], f[:, b], f[:, k] = U.ravel(), V.ravel(), s * dims[k] / 2
            P.append(f + c)
            A.append(np.full(U.size, dims[a] * dims[b] / na / nb))
    P, A = np.concatenate(P), np.concatenate(A)
    d = np.linalg.norm(P[:, None] - P[None], axis=2)
    np.fill_diagonal(d, 1)
    M = A[None] / d
    np.fill_diagonal(M, 3.5255 * np.sqrt(A))                         # a square panel's own potential at its middle
    S, q = (np.concatenate(v) for v in zip(faces(-9.887, 6, 0.4, 2 - 1e-3, br), bar))
    phi = (q[None] / np.sqrt(((P[:, None] - S[None]) ** 2).sum(2) + 1e-4)).sum(1)
    n = len(P)
    K = np.block([[M, -np.ones((n, 1))], [A[None], np.zeros((1, 1))]])
    return P, np.linalg.solve(K, np.r_[-phi, 0])[:n] * A


def pin(src, at, d, length):
    """N on a soft iron pin lying along y with its middle at ``at``: M = 2B/mu0 across, force = grad(B2) V/mu0"""
    y = np.linspace(-length / 2, length / 2, 25)
    B2 = lambda dx, dz: float((field(np.c_[np.full(25, at[0] + dx), at[1] + y, np.full(25, at[2] + dz)], *src) ** 2).sum(1).mean())  # noqa: E731
    g = np.array([B2(.05, 0) - B2(-.05, 0), B2(0, .05) - B2(0, -.05)]) / 1e-4
    return round(float(np.hypot(*g)) * np.pi * d * d / 4 * length * 1e-9 / MU, 2)


out = dict(label="hand calculation", opening_N_per_g=PER_G, folded_gap_mm=dict(today=2.34, new=round(LOW - FACE, 2)), rows={})
for name, br in GRADES.items():
    bar = faces(BAR_X, 6, FACE - 2, 2, br)
    old, plate = up(faces(-9.887, 6, 0.4, 2, br), bar), up(strip(br, bar), bar)
    disc, blk = up(faces(D.UNDER["x"], 6, LOW, 2, br), bar), up(block(br, LOW + 2), bar)
    loose = up(block(br, LOW + 2), tuple(np.concatenate(v) for v in zip(bar, faces(BAR_X, 6, FACE, 2, br))))
    # how hard the disc clings to the block (hand-tight, 0.05 of plating and dirt between) against the bar's pull on it at the lever's hard stop
    under = faces(D.UNDER["x"], 6, LOW, 2, br, 24, 48)
    cling = up(block(br, LOW + 2.05, 50), under)
    stop = up(faces(D.UNDER["x"], 6, LOW, 2, br), faces(BAR_X, 6, LOW - 0.6 - 2, 2, br))
    out["rows"][name] = dict(today_N=round(old + plate, 2), of_it_strip_N=round(plate, 2), new_N=round(disc + blk, 2), of_it_block_N=round(blk, 2), new_holds_g=round((disc + blk) / PER_G, 1),
                             disc_clings_to_block_N=round(cling, 1), bar_pulls_disc_at_stop_N=round(stop, 1), folded_if_disc_came_off_onto_the_bar_N=round(loose, 2))
bar = faces(BAR_X, 6, FACE - 2, 2, 1.33)
out["rows"]["known grades of one shop: block 44H (1.33 T), both 6 x 2 N45"] = dict(new_N=round(up(faces(D.UNDER["x"], 6, LOW, 2, 1.33), bar) + up(block(1.33, LOW + 2), bar), 2))
new = tuple(np.concatenate(v) for v in zip(faces(D.UNDER["x"], 6, LOW, 2, 1.43), block(1.43, LOW + 2)))
now = tuple(np.concatenate(v) for v in zip(faces(-9.887, 6, 0.4, 2, 1.43), strip(1.43, (np.zeros((1, 3)) + 99, np.zeros(1)))))
at = {"5x33 dowel (rear pin of the carriage), folded": ((-19.18, 0, 6.0), 5, 33), "3x7.5 dowel (closer), folded": ((-6.0, 6.25, 7.5), 3, 7.5), "M3x25 screw under the lever": ((-8.74, 0, -6.8), 3, 25)}
out["steel_pins_N_upper_estimate"] = {n: dict(today=pin(now, *a), new=pin(new, *a)) for n, a in at.items()}
Path(__file__).with_name("pull.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))
