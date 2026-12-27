"""What stands beyond each end of the four cross pins, over the whole lever travel, today; and the room round the new pin ends.
    python docs/cad/BODY-PINS/cover.py  -> cover.json"""
import numpy as np
from geo import disc_gap, dump, lever_group, parts, pr, sample

F0 = pr.frames(*pr._PATH[-1])
POSES = pr.poses(2.0)
FR = [(p, pr.frames(*p)) for p in POSES]
P = {n: sample(t) for n, t in parts().items() if t[..., 0].max() > -345}
P = {n: p for n, p in P.items() if len(p) and np.abs(p[:, 1]).min() < 32}
print(len(P), 'parts', sum(map(len, P.values())), 'points', flush=True)
G = {n: lever_group(n) for n in P}
# pin: (name in the mesh set, frame, axis place stowed, radius)
PINS = {"lever pivot": ("3x33 Dowel#2", "static", (-229.89, 6.0), 1.5), "front carriage pin": ("3x33 Dowel#1", "carriage", None, 1.5),
        "rear carriage pin": ("5x33 Dowel#1", "carriage", None, 2.5), "crank pin": ("3x27 Dowel#1", "lever", None, 1.5)}


def centre(n):
    p = P[n]
    return ((p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 2].min() + p[:, 2].max()) / 2)


def moved(q, frm, to):
    out = q.copy()
    out[:, [0, 2]] = pr.xf(q[:, [0, 2]], frm, to)
    return out


def clear(c0, frame, discs, skip=(), near=3.0, only=None):
    """least gap over the travel of discs [(r, y0, y1)] on a pin at c0 (stowed) moving with ``frame``"""
    rows = {}
    R = max(r for r, *_ in discs)
    y0, y1 = min(d[1] for d in discs), max(d[2] for d in discs)
    for n, q in P.items():
        if any(n.startswith(s) for s in skip) or G[n] in ("pad",) or (only and not only(n)):
            continue
        q = q[(q[:, 1] > y0 - near) & (q[:, 1] < y1 + near)]
        if not len(q):
            continue
        best = (near, None)
        for (rx, tilt), F in FR:
            w = pr.xf(pr.xf(np.array([c0]), F0[frame], F[frame]), F[G[n]], F0[G[n]])[0]
            k = q[(np.abs(q[:, 0] - w[0]) < R + near) & (np.abs(q[:, 2] - w[1]) < R + near)]
            if not len(k):
                continue
            for r, a, b in discs:
                g, at = disc_gap(k, w, r, a, b)
                if g < best[0]:
                    best = (g, dict(rear_pin_x=round(float(rx), 1), tilt=round(tilt, 1), at=at.round(1).tolist()))
        if best[1]:
            rows[n] = dict(gap=round(best[0], 2), **best[1])
    return dict(sorted(rows.items(), key=lambda t: t[1]["gap"]))


def ends(name):
    """for each side: how much of the travel something stands within 5 mm beyond the pin's end, over at least half its face"""
    n, fr, c0, r = PINS[name]
    c0 = c0 or centre(n)
    out = {}
    rr = np.concatenate([[0], np.full(8, r * .5), np.full(12, r * .9)])
    aa = np.concatenate([[0], np.arange(8) * np.pi / 4, np.arange(12) * np.pi / 6])
    face = np.c_[rr * np.cos(aa), rr * np.sin(aa)]
    half = {"lever pivot": 16.5, "front carriage pin": 16.5, "rear carriage pin": 16.5, "crank pin": 13.5}[name]
    for s in (1, -1):
        near = {m: q[(s * q[:, 1] > half - .05) & (s * q[:, 1] < half + 8)] for m, q in P.items() if m != n and G[m] != "pad" and not m.startswith(("M3 4mm", "M5 4mm"))}
        near = {m: q for m, q in near.items() if len(q)}
        cov, who = 0, {}
        for _, F in FR:
            c = pr.xf(np.array([c0]), F0[fr], F[fr])[0]
            hit = np.zeros(len(face), bool)
            for m, q in near.items():
                w = pr.xf(np.array([c]) + face, F[G[m]], F0[G[m]])
                k = q[(np.abs(q[:, 0] - w[0, 0]) < r + 1) & (np.abs(q[:, 2] - w[0, 1]) < r + 1)]
                if len(k):
                    d = np.sqrt(((w[:, None] - k[None][:, :, [0, 2]]) ** 2).sum(2)).min(1) < .35
                    hit |= d
                    if d.mean() > .5:
                        who[m] = round(min(who.get(m, 99), float((s * k[:, 1]).min() - half)), 2)
            cov += hit.mean() > .5
        out["left" if s > 0 else "right"] = dict(covered_share_of_travel=round(cov / len(FR), 2), by=who)
    return out


if __name__ == "__main__":
    res = dict(label="simulated on CAD geometry of 27 December, nominal, mm", poses=len(FR), pin_end_assumed="plain pin, centred",
               covered_today={k: ends(k) for k in PINS})
    for k, v in res["covered_today"].items():
        print(k, v, flush=True)
    cf, cr = centre("3x33 Dowel#1"), centre("5x33 Dowel#1")
    own = ("3x33 Dowel#1", "5x33", "M3 4mm", "M5 4mm")
    LAY = {}
    for side in (1, -1):                                     # head on the left (+y), clip on the right, and the other way round
        def d(a, b):
            return (a, b) if side > 0 else (-b, -a)
        LAY["head left" if side > 0 else "head right"] = {
            "front": clear(cf, "carriage", [(3.0, *d(14.5, 17.5)), (1.5, *d(-16.5, 14.5)), (3.0, *d(-15.5, -14.5))], own),
            "rear": clear(cr, "carriage", [(5.0, *d(14.5, 17.5)), (2.5, *d(-17.0, 14.5)), (4.65, *d(-15.5, -14.5))], own)}
    res["new_pins_room"] = LAY
    for k, v in LAY.items():
        for p, rows in v.items():
            print(k, p, list(rows.items())[:7])
    dump("cover.json", res)
