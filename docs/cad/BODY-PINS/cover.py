"""What stands beyond each end of the body's cross pins over the whole lever travel, and the room round the carriage pins' new heads and clips.
    python docs/cad/BODY-PINS/cover.py  -> cover.json      (about 2 min)"""
import numpy as np
from geo import disc_gap, dump, lever_group, parts, pr, sample

F0 = pr.frames(*pr._PATH[-1])
POSES = pr.poses(3.0)
FR = [pr.frames(*p) for p in POSES]
T = {n: t for n, t in parts().items() if t[..., 0].max() > -345}
G = {n: lever_group(n) for n in T}
# pin: (name in the mesh set, frame, radius, half length as bought)
PINS = {"lever pivot": ("3x33 Dowel#2", "static", 1.5, 16.5), "front carriage pin": ("3x33 Dowel#1", "carriage", 1.5, 16.5),
        "rear carriage pin": ("5x33 Dowel#1", "carriage", 2.5, 16.5), "crank pin": ("3x27 Dowel#1", "lever", 1.5, 13.5),
        "nut pin": ("TriggerPivotPin#1", "static", 1.5, 12), "sear pin": ("TriggerPivotPin#2", "static", 1.5, 12),
        "trigger pin": ("TriggerPivotPin#3", "static", 1.5, 12), "nut stop": ("StopDowel3x24#1", "static", 1.5, 12),
        "pin D (sear spring)": ("StopDowel3x24#2", "static", 1.5, 12), "pin C (spring leg)": ("StopPin2x24#1", "static", 1.0, 12.5),
        "trigger stop bolt": ("SafetyStopBolt#1", "static", 2.0, 12)}


def centre(n):
    p = T[n].reshape(-1, 3)
    return ((p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 2].min() + p[:, 2].max()) / 2)


def way(c0, frame, g):
    """the pin's centre, pose by pose, in the resting place of group g"""
    return np.array([pr.xf(pr.xf(np.array([c0]), F0[frame], F[frame]), F[g], F0[g])[0] for F in FR])


def near_points(n, w, r, y0, y1):
    """points of part n within r of the way w, on the triangles that reach into y0..y1"""
    t = T[n]
    lo, hi = w.min(0) - r, w.max(0) + r
    k = (t[..., 0].max(1) > lo[0]) & (t[..., 0].min(1) < hi[0]) & (t[..., 2].max(1) > lo[1]) & (t[..., 2].min(1) < hi[1]) & (t[..., 1].max(1) > y0) & (t[..., 1].min(1) < y1)
    return sample(t[k], .3, lo[0], hi[0]) if k.any() else np.zeros((0, 3))


def ends(name):
    """each side: share of the travel in which a part faces at least half of the pin's end within 8 mm, and the largest walk outward it allows"""
    n, fr, r, half = PINS[name]
    c0 = centre(n)
    a = np.arange(12) * np.pi / 6
    face = np.r_[[[0, 0]], np.c_[np.cos(a), np.sin(a)] * r * .4, np.c_[np.cos(a), np.sin(a)] * r * .7]
    out = {}
    stop = {s: np.full((len(FR), len(face)), 99.0) for s in (1, -1)}
    who = {s: {} for s in (1, -1)}
    for m in T:
        if m == n or G[m] == "pad" or m.startswith(("M3 4mm", "M5 4mm")):
            continue
        w = way(c0, fr, G[m])
        for s in (1, -1):
            lim = sorted((s * (half - .05), s * (half + 8)))
            q = near_points(m, w, r + 1, *lim)
            k = q[(s * q[:, 1] > half - .05) & (s * q[:, 1] < half + 8)]
            if not len(k):
                continue
            for i, F in enumerate(FR):
                f = pr.xf(pr.xf(np.array([c0]) + face, F0[fr], F[fr]), F[G[m]], F0[G[m]])
                kk = k[np.abs(k[:, [0, 2]] - w[i]).max(1) < r + 1]
                if not len(kk):
                    continue
                d = ((f[:, None] - kk[None][:, :, [0, 2]]) ** 2).sum(2) < .25 ** 2
                y = np.where(d, s * kk[:, 1] - half, 99).min(1)
                stop[s][i] = np.minimum(stop[s][i], y)
                if (y < 98).mean() > .5:
                    who[s][m] = who[s].get(m, 0) + 1
    for s in (1, -1):
        cov = (stop[s] < 98).mean(1) > .5
        walk = np.where(stop[s] < 98, stop[s], np.nan)[cov]
        out["left" if s > 0 else "right"] = dict(
            covered_share_of_travel=round(float(cov.mean()), 2), covered_folded=bool(cov[-1]), covered_at_rear_stop=bool(cov[0]),
            largest_walk_while_covered_mm=round(float(np.nanmax(np.nanmin(walk, 1))), 1) if len(walk) else None,
            by={m: round(v / len(FR), 2) for m, v in who[s].items()})
    return out


def clear(c0, frame, discs, skip=(), near=3.0):
    """least gap over the travel of discs [(r, y0, y1)] on a pin at c0 (stowed) moving with ``frame``"""
    rows = {}
    R = max(d[0] for d in discs)
    y0, y1 = min(d[1] for d in discs), max(d[2] for d in discs)
    for n in T:
        if any(n.startswith(s) for s in skip) or G[n] == "pad":
            continue
        w = way(c0, frame, G[n])
        q = near_points(n, w, R + near, y0 - near, y1 + near)
        q = q[(q[:, 1] > y0 - near) & (q[:, 1] < y1 + near)]
        best = (near, None)
        for i in range(len(FR) if len(q) else 0):
            k = q[np.abs(q[:, [0, 2]] - w[i]).max(1) < R + near]
            for r, a, b in discs if len(k) else ():
                g, at = disc_gap(k, w[i], r, a, b)
                if g < best[0]:
                    best = (g, dict(rear_pin_x=round(float(POSES[i][0]), 1), tilt=round(float(POSES[i][1]), 1), at=at.round(1).tolist()))
        if best[1]:
            rows[n] = dict(gap=round(best[0], 2), **best[1])
    return dict(sorted(rows.items(), key=lambda t: t[1]["gap"]))


if __name__ == "__main__":
    res = dict(label="simulated on CAD geometry of 27 December, nominal, mm, points 0.3 apart", poses=len(FR), pin_end_assumed="plain pin, centred", covered_today={})
    for k in PINS:
        res["covered_today"][k] = ends(k)
        print(k, res["covered_today"][k], flush=True)
    cf, cr = centre("3x33 Dowel#1"), centre("5x33 Dowel#1")
    own = ("3x33 Dowel#1", "5x33", "M3 4mm", "M5 4mm")
    res["new_pins_room"] = {}
    for side in (1, -1):                                     # head on the left (+y), clip on the right, and the other way round
        def d(a, b):
            return (a, b) if side > 0 else (-b, -a)
        lay = {"front": clear(cf, "carriage", [(3.0, *d(14.5, 17.5)), (1.5, *d(-17.0, -14.5)), (3.15, *d(-15.4, -14.6))], own),
               "rear": clear(cr, "carriage", [(5.0, *d(14.5, 17.5)), (2.5, *d(-17.0, -14.5)), (4.65, *d(-15.5, -14.6))], own)}
        res["new_pins_room"]["head left" if side > 0 else "head right"] = lay
        for p, rows in lay.items():
            print("head", side, p, list(rows.items())[:5], flush=True)
    dump("cover.json", res)
