"""Side by side on the CAD's solid: does every face of the bones get a cutter from its two sides, as drawn today and with this task's shape? -> reach.json
"inside": the inside face up. "outside": the grip's outside up, the inside face lying on a flat plate; the cutter never goes below that face.
Per cutter: the lowest places its tip may go without cutting into the part (exact shape of flat, rounded or ball end, 0.2 mm grid), then the surface that leaves. What the last cutter leaves is what nobody reaches.
"covered": metal, air, metal on one straight line: a face no cutter sees from outside, and none from inside while the metal under it stands.
Cutters thinner than 4 mm have a 4 mm shank: "thin_part" is how long the thin end must be before the shank touches the part.
Run after dexel.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/bones_2/reach.py"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

import dexel as X

HERE = Path(__file__).resolve().parent
S = 0.2
TOP = 19.7                                                          # 20 mm plate, 0.3 off the inside face
GROOVE, WIDE = 10.0, 5.0                                            # room round the outline, from the inside: depth, width
NUT, AIR = 9.5, 2.0                                                 # ER11 nut radius (assumed), air kept under it
TODAY = {"inside": (("4 flat", 2.0, 0.0), ("3 flat", 1.5, 0.0), ("2 ball", 1.0, 1.0)),
         "outside": (("4 flat", 2.0, 0.0), ("3 flat", 1.5, 0.0), ("1.5 ball", 0.75, 0.75), ("2 ball", 1.0, 1.0))}
NEW = {"inside": (("4 flat", 2.0, 0.0), ("3 flat", 1.5, 0.0), ("2 ball", 1.0, 1.0)), "outside": (("4 flat", 2.0, 0.0), ("4, R1 corners", 2.0, 1.0), ("3 flat", 1.5, 0.0), ("2 ball", 1.0, 1.0))}
A_ = np.radians(24.8)                                               # the side plates' lower edge in the bone's view (PlateEdge_A, 114.8 - 90)
D_OLD, D_NEW, R_NEW, NOTCH_X = 2.2, 2.0, 1.0, 3.5                   # PlateEdge_D old / new, Floor_R new, rear end of the notch


def cutter(r, c):
    """offsets of the grid under the cutter and the height of its end there over the tip"""
    n = int(np.ceil(r / S))
    q = np.arange(-n, n + 1)
    i, j = np.meshgrid(q, q, indexing="ij")
    d = np.maximum(np.hypot(i, j) * S - 0.7 * S, 0)                 # the grid's own thickness: a cutter just as wide as a slot fits it
    k = d <= r - 0.7 * S + 1e-9
    k |= (i == 0) & (j == 0)
    u = np.maximum(d - (r - c), 0)
    p = c - np.sqrt(np.maximum(c * c - u * u, 0)) if c else np.zeros_like(d)
    return i[k], j[k], p[k]


def shift(a, i, j, fill):
    o = np.full_like(a, fill)
    n, m = a.shape
    o[max(0, -i):n - max(0, i), max(0, -j):m - max(0, j)] = a[max(0, i):n - max(0, -i), max(0, j):m - max(0, -j)]
    return o


def cut(T, r, c):
    """-> lowest tip heights that spare T, surface left"""
    I, J, P = cutter(r, c)
    tip = np.full_like(T, -1e9)
    for i, j, p in zip(I, J, P):
        np.maximum(tip, shift(T, i, j, -1e9) - p, out=tip)
    left = np.full_like(T, 1e9)
    for i, j, p in zip(I, J, P):
        np.minimum(left, shift(tip, -i, -j, 1e9) + p, out=left)
    return tip, left


def disc(r):
    n = int(np.ceil(r / S))
    q = np.arange(-n, n + 1)
    return np.hypot(*np.meshgrid(q, q)) * S <= r


def highest(a, r):
    """highest value within r of each spot"""
    n, o = int(r / S), None
    for i in range(-n, n + 1):
        w = int(np.sqrt(max((r / S) ** 2 - i * i, 0)))
        q = shift(nd.maximum_filter1d(a, 2 * w + 1, axis=1), i, 0, -1e9)
        o = q if o is None else np.maximum(o, q)
    return o


def shape(side, new):
    """-> first metal seen from inside (low), last metal (high), covered places: today's CAD, or with the changes of DESIGN.md"""
    c = dict(np.load(X.ROOT / "scratch" / f"dex_bone_{side}.npz"))
    low, high = c["low"].copy(), c["high"].copy()
    g = c["gaps"]
    w = (g[:, 1] > 2.5) & (g[:, 1] < 3.6) & (g[:, 2] > 6.7) & (g[:, 2] < 6.9)
    lid = np.zeros(high.size, bool)
    lid[g[w, 0].astype(int)] = True
    lid = lid.reshape(high.shape)
    x, z = np.meshgrid(c["X"], c["Z"], indexing="ij")
    if not new:
        return low, high, lid
    u = z * np.cos(A_) - x * np.sin(A_) - D_NEW                     # above the pocket's new lower wall
    front = (u > 0) & (x > -26.5)
    old_floor = high < 3.6
    pocket = front & (high < 5.02) & (old_floor | (u < D_OLD - D_NEW + 0.05)) & np.isfinite(high) & (x < 30)
    v = np.clip(R_NEW - u, 0, R_NEW)
    high[pocket] = np.maximum(high[pocket].clip(None, 2.8), 2.8 + R_NEW - np.sqrt(R_NEW ** 2 - v[pocket] ** 2))
    n = nd.binary_opening((u > 0) & (x > NOTCH_X), disc(2.05)) & (x < 22.5) & np.isfinite(high)
    under = n & (high > 5.05)
    low[under] = np.maximum(low[under], 6.8)
    low[n & ~under] = high[n & ~under] = np.nan
    deep = np.abs(high - 2.0) < 0.03                                # the wood's deeper fields: only where a 4 mm cutter fits, corners R2.1 instead of R1.6
    lab, _ = nd.label(deep)
    deep = np.isin(lab, np.nonzero(np.bincount(lab.ravel())[1:] * S * S > 100)[0] + 1)
    high[deep & ~nd.binary_opening(deep, disc(2.1))] = 5.0
    return low, high, lid & ~n


def study(side, new):
    low, high, lid = shape(side, new)
    part = np.isfinite(high)
    body = nd.binary_fill_holes(part)
    chan = nd.binary_dilation(body, iterations=int(WIDE / S)) & ~body
    A = np.where(part, -np.where(low > 0.03, low, 0), 0.0)
    A[body & ~part] = -5.3                                          # slots and holes go through the plate from here
    A[chan] = -GROOVE
    B = np.where(part, high, 0.0)
    B[~body & ~chan] = TOP
    tools = NEW if new else TODAY
    o = {"covered_mm2": round(float(lid.sum()) * S * S, 1), "inside": run(A, part, tools["inside"], new), "outside": run(B, part, tools["outside"], new)}
    return o, {"A": A, "B": B, "part": part, "body": body, "lid": lid}


def run(T, part, tools, new):
    o, best = {}, np.full_like(T, 1e9)
    nut, shank = highest(T, NUT), highest(T, 2.0)
    wall = nd.maximum_filter(T, 3) - nd.minimum_filter(T, 3) > 1.0  # beside an upright wall one grid step says nothing
    for n, r, c in tools:
        tip, left = cut(T, r, c)
        gain = part & (best - left > 0.05)                           # places this cutter is there for
        best = np.minimum(best, left)
        lab, k = nd.label(gain, np.ones((3, 3)))
        big = np.nonzero(np.bincount(lab.ravel())[1:] * S * S > 0.3)[0] + 1      # smaller ones are the grid's
        gain = np.isin(lab, big)
        use = nd.binary_dilation(gain, disc(r))
        bad = part & ~wall & (best - T > 0.10)
        o[n] = {"mm2_that_need_it": round(float(gain.sum()) * S * S, 1)}
        if gain.any():
            o[n]["stands_out_mm"] = round(float((nut - tip)[use].max() + AIR), 1)
            if r < 2:
                o[n]["thin_part_mm"] = round(float((shank - tip)[use].max()), 1)
        o[n]["left_uncut_mm2"] = round(float(bad.sum()) * S * S, 1)
    return o


if __name__ == "__main__":
    out = {"label": "simulated on the CAD's exported solid, 0.2 mm grid", "assumed": {"nut_radius_mm": NUT, "air_under_the_nut_mm": AIR, "plate_mm": 20}}
    for t, new in (("as drawn", False), ("new shape", True)):
        for s in ("right", "left"):
            out.setdefault(t, {})[s], d = study(s, new)
            np.savez_compressed(X.ROOT / "scratch" / f"reach_{s}_{'new' if new else 'old'}.npz", **d)
            print(t, s, json.dumps(out[t][s]), flush=True)
    (HERE / "reach.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
