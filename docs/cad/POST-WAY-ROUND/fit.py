"""Which posts go on which seat? Hand calculation (rigid parts, flat): a post may slide and turn a little; it goes on when both pins are inside their
holes and its round foot inside the riser's round pocket. Prints and writes fit.json. python docs/cad/POST-WAY-ROUND/fit.py
Seat axes: s towards the limb's tip, n towards the limb, seen from outside the riser, mm. Tolerances of the milled rounds (+-0.05) are assumed."""
import itertools
import json
import math
from pathlib import Path

from scipy.optimize import minimize

N, FOOT_R, FOOT_FLAT, POCKET_R, POCKET_FLAT = 2.0, 12.35, 9.5, 12.5, 9.65
PIN = (5.004, 5.012)                                  # 5 m6
SNUG, LOOSE = (5.02, 5.03), (5.05, 5.07)
FREE = 0.05                                           # how much bigger or smaller a milled round comes out (radius)


def clash(pose, seat, holes, pin, gap):
    """Largest overlap in mm (0 or less: it goes on). holes: (s, n, diameter) in the post's axes; gap: extra room all round the foot."""
    ds, dn, turn = pose[0], pose[1], pose[2] / 10
    c, s = math.cos(turn), math.sin(turn)
    at = lambda x, y: (c * x - s * y + ds, s * x + c * y + dn)
    v = [math.hypot(at(x, y)[0] - p[0], at(x, y)[1] - p[1]) + pin / 2 - d / 2 for p, (x, y, d) in zip(seat, holes)]
    v.append(math.hypot(ds, dn) + FOOT_R - POCKET_R - gap)
    return v


def flat(pose, spun, gap):
    """The foot's flat side against the pocket's: spun, its full round faces the flat."""
    if spun:
        return [FOOT_R + pose[1] - POCKET_FLAT - gap]
    half = math.sqrt(FOOT_R**2 - FOOT_FLAT**2) - 3.0
    return [FOOT_FLAT + pose[1] + half * abs(math.sin(pose[2] / 10)) - POCKET_FLAT - gap]


def best(seat, holes, pin, gap, spun=False):
    """The least overlap over every pose and both pairings of pins and holes."""
    out = []
    for h in itertools.permutations(holes):
        f = lambda q: max(clash(q, seat, h, pin, gap) + flat(q, spun, gap))
        for x0 in ((0, 0, 0), (0.5, 0, 0), (-0.5, 0, 0), (0.2, 0.1, 0.02)):
            r = minimize(f, x0, method="Nelder-Mead", options=dict(xatol=1e-6, fatol=1e-7, maxiter=6000, maxfev=6000))
            out.append((r.fun, [round(float(v), 3) for v in r.x[:2]]))
    return min(out)


def post(loose_s, snug, loose, mirrored=False, spun=False):
    k = (-1 if mirrored else 1) * (-1 if spun else 1)
    n = -N if spun else N
    return [(7.5 * k, n, snug), (-loose_s * k, n, loose)]


if __name__ == "__main__":
    R = {}
    for ls in (7.5, 7.2, 7.0):
        seat = [(7.5, N), (-ls, N)]
        easy = dict(pin=PIN[0] - 0.008, gap=2 * FREE)             # every size as helpful as it can be, the pin loose in the riser too
        row = {"right post, sizes on target": best(seat, post(ls, 5.025, 5.06), 5.008, 0.0),
               "right post, worst sizes": best(seat, post(ls, SNUG[0], LOOSE[0]), PIN[1], -2 * FREE),
               "other hand (other limb, or top for bottom), on target": best(seat, post(ls, 5.025, 5.06, True), 5.008, 0.0),
               "other hand, easiest sizes": best(seat, post(ls, SNUG[1], LOOSE[1], True), **easy),
               "spun half a turn, easiest sizes": best(seat, post(ls, SNUG[1], LOOSE[1], False, True), spun=True, **easy),
               "other hand, spun half a turn, easiest sizes": best(seat, post(ls, SNUG[1], LOOSE[1], True, True), spun=True, **easy),
               "other hand, if the pocket had no rim": best(seat, post(ls, SNUG[1], LOOSE[1], True), pin=PIN[0], gap=99.0)}
        e = 0.0
        while best([(7.5, N), (-ls - e - 0.001, N)], post(ls, SNUG[0], LOOSE[0]), PIN[1], 0.0)[0] <= 1e-5:
            e += 0.001
        g = 0.0
        while ls < 7.5 and best(seat, post(ls, SNUG[1], LOOSE[1], True), PIN[0] - 0.008, g)[0] > 1e-5:
            g += 0.01
        R[f"loose hole at s -{ls}"] = {k: dict(overlap_mm=round(v[0], 3), slid_mm=v[1]) for k, v in row.items()} | {"spacing error it accepts, worst sizes, mm": round(e, 3),
                                                      "room round the foot at which the other hand would go on (drawn 0.15), mm": round(0.15 + g, 2)}
    print(json.dumps(R, indent=1))
    Path(__file__).with_name("fit.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8", newline="\n")
