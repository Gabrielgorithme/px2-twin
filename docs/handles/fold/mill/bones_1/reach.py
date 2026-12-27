"""HANDLE-MILL-BONES-1: can each cutter reach every surface in the set-up the plan gives it? Both bones as they lie in the plate, plate edges and scrap included -> reach.json
Method: height maps on a 0.2 mm grid (a first shape at 0.125: same answer). A cutter's tip goes as low as part, scrap and bed let it (widening of the map by the cutter's shape); what it leaves is the lowest its shape gets to from there.
A cell counts as not reached when more than TOL is left after one cell of play in the side view (walls). Heights are over the bed. python reach.py [new] [old]"""
import json
import sys

import numpy as np
from scipy import ndimage as nd

import geo as K
from geo import G, HERE, IN, RAW

MARGIN = (7.8, 6.25)                                                # nest box to plate edge
NX, NY = round(K.SIZE[0] / G), round(K.SIZE[1] / G)
TOP = RAW - IN                                                     # plate thickness after the skim
CH = 5.0                                                           # width of the channel round each part: the 4 mm cutter and 0.5 for each wall
CH_GRIP, CH_NECK, THROUGH = 14.2, 8.7, 10.7                        # |y| the inside set-up goes down to: channel round the part, the same round the rear pin only (leaves the holding skin), holes that the outside set-up opens
SKIM_FEED = 1500.0                                                 # mm/min, his last pass on faces
TOL = 0.10
HOLDER_R = 9.5                                                     # ER11 nut 19 mm across (assumed)
TOOLS = {"flat 4": (2.0, 0.0), "flat 4, corner 0.5": (2.0, 0.5), "ball 4": (2.0, 2.0), "flat 3": (1.5, 0.0), "ball 3": (1.5, 1.5), "ball 2": (1.0, 1.0), "drill 4.2": (2.1, 0.0)}


def place(M, side, lay):
    """solid (x, z, |y|) -> (u, v, |y|) in the plate"""
    s, t = (-1 if side == "right" else 1), np.radians(lay[side]["turn_deg"])
    c, q = np.cos(t), np.sin(t)
    d = np.array(lay[side]["shift"]) + MARGIN
    return M.transform(np.array([[s * c, -q, 0, d[0]], [s * q, c, 0, d[1]], [0, 0, 1, 0]]))


def back(side, lay, u, v):
    """plate -> side view (x, z)"""
    s, t = (-1 if side == "right" else 1), np.radians(lay[side]["turn_deg"])
    d = np.array(lay[side]["shift"]) + MARGIN
    a, b = u - d[0], v - d[1]
    return s * (a * np.cos(t) + b * np.sin(t)), -a * np.sin(t) + b * np.cos(t)


def ball(r, c, g=G):
    """offsets (cells) and height of the cutter's face over its tip there; c: corner radius"""
    n = int(r / g + 1e-6)
    j, i = np.mgrid[-n:n + 1, -n:n + 1]
    d = np.hypot(i, j) * g
    k = d <= r + 1e-9
    h = np.where(d > r - c, c - np.sqrt(np.maximum(c * c - np.maximum(d - (r - c), 0) ** 2, 0)), 0.0)
    return j[k], i[k], h[k]


def shift(H, j, i, fill):
    o = np.full_like(H, fill)
    a, b = H.shape
    o[max(-j, 0):a - max(j, 0), max(-i, 0):b - max(i, 0)] = H[max(j, 0):a - max(-j, 0), max(i, 0):b - max(-i, 0)]
    return o


def pair(j, i, a, b):
    """the two windows of a map shifted by (j, i)"""
    return (slice(max(-j, 0), a - max(j, 0)), slice(max(-i, 0), b - max(i, 0))), (slice(max(j, 0), a - max(-j, 0)), slice(max(i, 0), b - max(-i, 0)))


def tip(H, shape):
    H = H.astype(np.float32)
    T = np.full_like(H, -1e3)
    for j, i, h in zip(*shape):
        p, q = pair(j, i, *H.shape)
        np.maximum(T[p], H[q] - np.float32(h), out=T[p])
    return T


def left(T, shape):
    R = np.full_like(T, 1e3)
    for j, i, h in zip(*shape):
        p, q = pair(j, i, *T.shape)
        np.minimum(R[p], T[q] + np.float32(h), out=R[p])
    return R


def stick(T, S, use, r, g2=0.6):
    """length needed below something of radius r (holder nut, thicker shank): tallest stock under it less the tip, over the tip places used"""
    n = max(1, round(g2 / G))
    a, b = (q // n * n for q in T.shape)
    lo = np.where(use, T, 1e3)[:a, :b].reshape(a // n, n, b // n, n).min((1, 3))
    hi = S[:a, :b].reshape(a // n, n, b // n, n).max((1, 3))
    m = np.full_like(hi, -1e3)
    for j, i, _ in zip(*ball(r, 0.0, g2)):
        np.maximum(m, shift(hi, j, i, -1e3), out=m)
    return float((m - lo)[lo < 900].max())


def spots(bad, H, R, lay, own):
    lab, n = nd.label(bad, np.ones((3, 3)))
    o = []
    for k, s in enumerate(nd.find_objects(lab), 1):
        w = lab[s] == k
        if w.sum() * G * G < 0.15:
            continue
        j, i = np.nonzero(w)
        j, i = j + s[0].start, i + s[1].start
        side = "right" if own["right"][j, i].any() else "left"
        x, z = back(side, lay, (i + .5) * G, (j + .5) * G)
        o.append({"bone": side, "x": round(float(x.mean()), 1), "z": round(float(z.mean()), 1), "mm2": round(float(w.sum() * G * G), 2), "left_mm": round(float((R - H)[j, i].max()), 2)})
    return sorted(o, key=lambda q: -q["mm2"])


class Step:
    """one clamping: H what must stay, S what stands round it (for the holder)"""

    def __init__(self, name, H, S, part, lay, own):
        self.name, self.H, self.S, self.part, self.lay, self.own = name, H, S, part, lay, own
        self.best, self.out = np.full_like(H, 1e3), {}

    def cut(self, tool, where=None, least=0.0):
        r, c = TOOLS[tool]
        q = ball(r, c)
        T = np.maximum(tip(self.H, q), least)
        R = left(T, q)
        w = self.part if where is None else self.part & where
        gain = w & (self.best - R > 0.02)
        use = nd.binary_dilation(gain, iterations=int(r / G)) & (T < self.S.max() - 0.05)
        low = use & (T < K.FACE - IN - 0.05)                         # under the plate face: edges of the part down to the bed, light cuts only
        deep = lambda u: round(stick(T, self.S, u, HOLDER_R), 1) if u.any() else 0.0
        self.out[tool] = {"length_out_of_the_nut_mm": deep(use), "the_same_above_the_plate_face_mm": deep(use & ~low)}
        if r < 2:                                                  # sold on a 4 mm shank: how long the thin part must be
            self.out[tool]["thin_part_below_a_4_mm_shank_mm"] = round(stick(T, self.S, use, 1.95, 0.2), 1)
        self.best = np.where(w, np.minimum(self.best, R), self.best)
        return self

    def rest(self, skin=None):
        lo = nd.minimum_filter(np.where(self.part, self.best, 1e3), 3)
        hi = nd.maximum_filter(self.H, 3)
        bad = self.part & (lo - hi > TOL) & (lo < 900)
        if skin is not None:                                       # the drawn knurl: flat grooves 1.5 wide that stand for the 2 mm ball's. Its floor is not judged, the skin around it is
            bad &= skin - self.H < 0.15
        return {"cutters": self.out, "not_reached_mm2": round(float(bad.sum() * G * G), 2), "not_reached": spots(bad, self.H, self.best, self.lay, self.own)[:14]}


def scene(new=True):
    lay = json.loads((HERE / "nest.json").read_text(encoding="utf-8"))["strip"]
    up, down, own, wood = {}, {}, {}, {}
    for s in ("right", "left"):
        M = place(K.bone(s, new), s, lay)
        up[s] = K.heights(M, 0, 0, NX, NY)                          # highest |y|, from outside
        down[s] = -K.heights(M.mirror([0, 0, 1]), 0, 0, NX, NY)     # lowest |y|, from inside
        own[s] = np.isfinite(up[s])
        wood[s] = K.heights(place(K.wood(s, new), s, lay), 0, 0, NX, NY)
    return lay, up, down, own, wood


def main(tag):
    lay, up, down, own, wood = scene(tag == "new")
    part = own["right"] | own["left"]
    U, D = np.maximum(up["right"], up["left"]), np.where(own["right"], down["right"], down["left"])
    full = {s: nd.binary_fill_holes(nd.binary_closing(own[s], iterations=2)) for s in own}
    fill = full["right"] | full["left"]
    yy, xx = np.mgrid[:NY, :NX]
    neck = np.zeros_like(part)
    dist, near = nd.distance_transform_edt(~fill, return_indices=True)
    for s in own:
        x, z = back(s, lay, (xx + .5) * G, (yy + .5) * G)
        neck |= full[s][near[0], near[1]] & (x < -46)
    chan = ~fill & (dist * G <= CH)
    scrap = nd.binary_opening(np.pad(~fill & ~chan, 40, constant_values=True), np.hypot(*np.mgrid[-10:11, -10:11]) <= 10)[40:-40, 40:-40]      # walls thinner than 4 mm between two channels go too
    chan = ~fill & ~scrap
    # what is still in the part's holes and under the lip, seen from both sides: covered from above and below
    o = {"plate_mm": [NX * G, NY * G, K.PLATE], "bones_apart_mm": lay["least_gap_mm"]}
    o["covered_from_both_sides_mm3"] = {s: covered(s, tag == "new") for s in own}
    # 1. from the inside: height over the bed = RAW - |y|
    H1 = np.where(part, RAW - np.where(part, D, 0), np.where(fill, RAW - THROUGH, np.where(chan, np.where(neck, RAW - CH_NECK, RAW - CH_GRIP), TOP)))
    a = Step("inside", H1, np.maximum(H1, TOP * ~chan * ~fill), part, lay, own).cut("flat 4").cut("flat 3").cut("ball 2")
    o["1, inside faces up"] = a.rest()
    # 2. from the outside, bare metal: height = |y| - IN; bed under everything that is open
    H2 = np.where(part, np.where(part, U, 0) - IN, np.where(fill | chan, 0.0, TOP))
    b = Step("outside", H2, H2, part, lay, own).cut("flat 4").cut("ball 4").cut("ball 2")
    o["2a, without the 3 mm cutter"] = {k: v for k, v in b.rest().items() if k != "cutters"}
    o["2a, outside up, metal"] = b.cut("flat 3").rest()
    # 2b. with the walnut glued in
    W = np.maximum(wood["right"], wood["left"])
    both = part | np.isfinite(W)
    H3 = np.where(both, np.maximum(np.where(part, U, -99), np.where(np.isfinite(W), W, -99)) - IN, H2)
    c = Step("wood", H3, H3, both, lay, own)
    c.best = np.where(part & (H3 - H2 < 0.02), b.best, c.best)       # metal the walnut doesn't cover is already cut
    c.cut("flat 4").cut("ball 4").cut("ball 2")
    skin = np.where(both, nd.grey_closing(np.where(both, H3, 0), footprint=np.hypot(*np.mgrid[-6:7, -6:7]) <= 6), H3)
    r = c.rest(skin)
    o["2b, walnut glued in"] = r
    np.savez_compressed(K.WORK / f"maps_{tag}.npz", H1=H1, H2=H2, H3=H3, part=part, both=both, fill=fill, chan=chan, neck=neck, right=own["right"], left=own["left"], fr=full["right"], fl=full["left"])
    if tag == "new":
        print("dowels", pins({"fill": fill, "chan": chan}))
        o["tape_under_each_bone_cm2"] = {s: round(float((part & own[s] & (D < IN + 0.02)).sum() * G * G / 100), 1) for s in own}
    f = HERE / "reach.json"
    q = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    q[tag] = o
    f.write_text(json.dumps(q, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(tag, json.dumps(o, indent=1))


def pins(m):
    """places for the two dowels the plate turns over on: in the scrap, 6 mm holes, 2.5 mm of metal round them, on one line along the plate -> pins.json"""
    scrap = ~m["fill"] & ~m["chan"]
    d = nd.distance_transform_edt(np.pad(scrap, 1))[1:-1, 1:-1] * G
    ok = d >= 3.0 + 2.5
    best = max(((np.ptp(i), j, i.min(), i.max()) for j in range(NY) if len(i := np.nonzero(ok[j])[0])), key=lambda q: q[0])
    lab, n = nd.label(ok)
    o = {"pins_uv_mm": [[round(float(q + .5) * G, 1), round((best[1] + .5) * G, 1)] for q in best[2:]], "apart_mm": round(float(best[0]) * G, 1),
         "room_for_hole_centres_uv_mm": [[round(float(v) * G, 1) for v in (s[1].start, s[1].stop, s[0].start, s[0].stop)] for k, s in enumerate(nd.find_objects(lab), 1) if (lab[s] == k).sum() * G * G > 15]}
    (HERE / "pins.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    return o


def covered(side, new):
    """room inside the bone with metal both above and below it: no straight cutter gets there from either side"""
    M, g = K.bone(side, new), 0.2
    b = M.bounding_box()
    seen = np.zeros((round((b[4] - b[1]) / g) + 2, round((b[3] - b[0]) / g) + 2), bool)
    lay = []
    from PIL import Image, ImageDraw
    for y in np.arange(IN + .05, b[5], g):
        a = np.zeros_like(seen)
        for p in M.slice(float(y)).to_polygons():
            im = Image.new("1", a.shape[::-1])
            ImageDraw.Draw(im).polygon([tuple(q) for q in (np.asarray(p) - [b[0] - g, b[1] - g]) / g - .5], fill=1)
            a ^= np.asarray(im)
        lay.append(a)
    v = np.array(lay)
    u = np.flip(np.logical_or.accumulate(np.flip(v, 0), 0), 0) & np.logical_or.accumulate(v, 0) & ~v
    u = nd.binary_opening(u, np.ones((1, 3, 3)))                     # thin slivers are the grid's
    lab, n = nd.label(u)
    s = nd.sum(u, lab, range(1, n + 1)) * g ** 3 if n else []
    return [round(float(q), 1) for q in s if q > 0.2]


if __name__ == "__main__":
    for t in sys.argv[1:] or ("new", "old"):
        main(t)
