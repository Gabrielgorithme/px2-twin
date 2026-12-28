"""TRIGGER-TOUCH: gap between the cocking lever's mid arms and the trigger at the rear stop and past it, today's shapes against the new ones.
    python docs/cad/TRIGGER-TOUCH/touch.py            -> touch.json       (simulated on CAD shapes and a linear arm; bands assumed)
Gap = least distance over the layers |y| 0.6 to 4.6, at three places: toe (the trigger's lower tip), front (its front edge, upper part), nose (its
front end under the sear). Trigger angles from the frame's zero, pull positive: drawn -0.80, bench rest -1.07, never past -1.10 (bench sheet 3)."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import numpy as np  # noqa: E402
import shapely  # noqa: E402
from shapely import affinity  # noqa: E402

import arm_geo as G  # noqa: E402
import shapes as S  # noqa: E402

# the new sizes, in his own sketches
ARM = dict(Rb=19.9, phi=121., D9=11.1)                              # TriggerPocketSketch: D1 (was 21.5), D9 (12.1), the scallop's new tangent line; D2 5.5, D3 14.1, D10 1.5 stay
FLOOR = 1.0                                                         # new round between the scallop's wall and the pocket's floor, mm
UPTO = 24.                                                          # that round ends here (mm from the eye toward the crank): the trigger's front edge needs the room beyond
SCREW = (-17.5, 17.85)                                              # RearScrew_X, _Y (was -16.5, 17.5)
TOE = -0.35                                                         # TriggerLeft Sketch1: x of the R2 tip's centre (was 1.8), part mm

PIVOT, LEVER, ARM_L = np.array([-229.89, 6.0]), 86.4, 125.4
GRIP, PERP = 214.2, 20.66                                           # ArmSpacer to the lever pivot; pivot to the line of the mid arm's pull, mm
FRONT, REAR = np.array([24.103, 30.072]), np.array([25.342, 9.827])  # centres of the trigger's R26 front and R46 back arcs, part mm
ZONE = {"toe": shapely.box(-219, -46, -200, -36), "front": shapely.box(-219, -36, -200, -10.5), "nose": shapely.box(-205, -10.5, -185, 12)}
RELEASE = {"nominal": 2.62, "worst of 28 latch draws": 2.09, "latch all worst": 1.57}      # deg, 408 N, friction 0.05 (SAFE-REAL; TRIG-TOL-REAL - 0.80)

# what adds up past the drawn rear stop, mm (bands assumed: lock 0.05 mm on machined parts, docs/latch_margin/margin.json)
EX = {"slot end": .05, "pad length": .05, "pad squeezed at the stop": .02, "pad worn": .03, "pin loose in its pad": .02, "mid arm's 5.1 hole on the 5.0 pin": .05, "hole's place": .03}
DL = {"crank hole 3.1 on the 3.0 pin and the eye": .05, "mid arm's length": .05}
OUT = {"arm's edge, trigger's edge, trigger's pivot (three of 0.05, mean square)": .09}


def crank(E, L, r, pv):
    d = E - pv
    D = np.hypot(*d)
    a = (D * D + r * r - L * L) / (2 * D)
    u = d / D
    return pv + a * u + math.sqrt(r * r - a * a) * np.array([u[1], -u[0]])


def toe_points(x0, r=2.):
    c = np.array([x0, REAR[1] + math.sqrt((46 - r) ** 2 - (REAR[0] - x0) ** 2)])
    v = c - FRONT
    a, b = math.atan2(v[1], v[0]), math.acos(min(1., (26 + r) / np.hypot(*v)))
    P, Q = min(((FRONT + 26 * d, c - r * d) for d in (np.array([math.cos(a + s * b), math.sin(a + s * b)]) for s in (1, -1))), key=lambda q: q[0][1])
    return c, P, Q, c + (c - REAR) / np.hypot(*(c - REAR)) * r


def toe_path(x0):
    """What comes off the trigger's tip: tangent line from the front arc (P) to the R2 tip (Q to E), kept tangent to the back arc."""
    c, P, Q, E = toe_points(x0)
    m = c + 2. * (Q + E - 2 * c) / np.hypot(*(Q + E - 2 * c))
    return [tuple(P), tuple(Q), (*m, *c), (*E, *c), (E[0], 54.), (9., 54.), (9., P[1])]


def area(path):
    """polygon of a prism() path"""
    out = []
    for i, q in enumerate(path):
        if len(q) == 4:
            p, c = np.array(path[i - 1][:2]), np.array(q[2:])
            a, b = (math.atan2(*(np.subtract(w, c))[::-1]) for w in (p, q[:2]))
            b = a + (b - a + math.pi) % (2 * math.pi) - math.pi
            r = np.hypot(*(p - c))
            out += [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(a, b, 200)[1:]]
        else:
            out.append(q)
    return shapely.make_valid(shapely.Polygon(out))


def toe_cut(x0):
    return area(toe_path(x0))


class Pair:
    def __init__(self, arms, trigs, new):
        cut = shapely.union_all([area(p) for p in G.pocket(**ARM)]) if new else shapely.Polygon()
        tip = toe_cut(TOE) if new else shapely.Polygon()
        self.A = {(k, y): shapely.transform(g.difference(cut), S.arm_to_b) for k in "LR" for y, g in arms[k].items() if y < 5.5}
        self.T = {(k, y): shapely.transform(g.difference(tip), S.trig_to_b) for k in "LR" for y, g in trigs[k].items()}

    def gaps(self, rest=-.80, past=0., dL=0., dR=0., px=0., pz=0., out=0., F=0., bend=None):
        """rest: trigger angle; past: mm of the arm's eye past the drawn stop; F: kN in each arm with its bend per kN; out: outline errors."""
        if bend:
            dL += F * bend["crank_out"]
        E = S.STOP - [past, 0]
        C = crank(E, ARM_L + dL, LEVER + dR, PIVOT + [px, pz])
        a = math.degrees(math.atan2(*(C - E)[::-1]) - math.atan2(*(S.CRANK - S.STOP)[::-1]))
        o0 = S.arm_to_b([[0, 0]])[0]
        r = {}
        for s, box in ZONE.items():
            u = (S.arm_to_b([np.array(bend[s]) * F])[0] - o0) if bend else (0, 0)
            r[s] = 9.
            for ky, g in self.A.items():
                t = affinity.rotate(self.T[ky], -(rest + .80), origin=tuple(S.TPIV)).intersection(box)
                g = affinity.translate(affinity.rotate(g, a, origin=tuple(S.STOP)), *(E - S.STOP + u))
                if not t.is_empty:
                    r[s] = min(r[s], g.distance(t) - out)
        return {s: round(float(v), 3) for s, v in r.items()}


def pull(P):
    """kN in each mid arm for P newtons at the hand bar"""
    return P * GRIP / PERP / 2000


def main():
    L = {k: S.layers(k) for k in S.FILES}
    arms, trigs = {k: L[k] for k in "LR"}, {k: L["T" + k] for k in "LR"}
    fe = json.loads((HERE / "arm_fe.json").read_text())
    worst = dict(past=sum(EX.values()), dL=sum(DL.values()), dR=-.05, px=.05, pz=.05, out=sum(OUT.values()))
    usual = dict(past=.10, dL=.05)
    res = dict(label="simulated on CAD shapes, linear arm; bands assumed; mm, trigger angles in deg from the frame's zero", bands=dict(past=EX, dL=DL, out=OUT, lever_pivot_and_radius=.05),
               worst=worst, usual=usual, release_deg=RELEASE, sizes=dict(ARM, SCREW=SCREW, TOE=TOE, tip={k: np.round(v, 3).tolist() for k, v in zip(("centre", "front_tangent", "tip_front", "tip_back"), toe_points(TOE))}))
    for tag, new in (("today", False), ("new", True)):
        row = fe[[k for k in fe if k.startswith(tag)][-1]]
        bend = dict(crank_out=row["crank_out_mm_per_kN"], **{s: row[s]["u_mm_per_kN"][:2] for s in ZONE})
        # the solve's axes run along eye to crank: back to the part's
        c, s_ = math.cos(G.ANG), math.sin(G.ANG)
        for s in ZONE:
            u = bend[s]
            bend[s] = [u[0] * c - u[1] * s_, u[0] * s_ + u[1] * c]
        p = Pair(arms, trigs, new)
        q = res[tag] = dict(bend_per_kN=bend)
        q["as drawn, by mm before the stop"] = {f"{b:g}": p.gaps(past=-b) for b in (5, 4, 3, 2, 1, .45, .2, 0)}
        q["as drawn, at the stop, by trigger angle"] = {f"{t:g}": p.gaps(rest=t) for t in (-1.10, -1.07, -.8, .49, 1.07, 2.62, 10, 18.6)}
        q["bench rest, at the stop"] = {f"usual, {P} N": p.gaps(rest=-1.07, F=pull(P), bend=bend, **usual) for P in (0, 62, 120)}
        q["worst case"] = {f"{P} N": p.gaps(rest=-1.10, F=pull(P), bend=bend, **worst) for P in (62, 120, 150, 200, 250)}
        q["rear pads lost: carriage on the middle plates, 0.515 past the stop"] = {f"{P} N": p.gaps(rest=-1.07, F=pull(P), bend=bend, past=.565, dL=.05) for P in (62, 120)}
        if not new:                                                # how far the trigger is pushed: least pull that frees it
            for name, r0, kw in (("nominal, no hand", -1.07, {}), ("usual, 62 N", -1.07, dict(usual, F=pull(62), bend=bend)), ("usual, 120 N", -1.07, dict(usual, F=pull(120), bend=bend)),
                                 ("worst, 120 N", -1.10, dict(worst, out=0, F=pull(120), bend=bend)), ("worst, 150 N", -1.10, dict(worst, out=0, F=pull(150), bend=bend))):
                extra = sum(OUT.values()) if "worst" in name else 0.
                a = {}
                for s in ZONE:
                    a[s] = next((round(t, 2) for t in np.arange(r0, 12, .05) if p.gaps(rest=t, **kw)[s] > extra + 1e-3), None)
                first = next(b for b in np.arange(2, -1, -.02) if min(p.gaps(rest=r0, **{**kw, "past": kw.get("past", 0) - b}).values()) <= extra + 1e-3)
                q.setdefault("pushed to", {})[name] = dict(angle=a, first_touch_mm_before_stop=round(float(first), 2))
        print(tag, json.dumps(q, indent=0), flush=True)
    d, w = res["new"]["as drawn, by mm before the stop"]["0"], res["new"]["worst case"]["150 N"]
    res["least nominal gap for 0.5 in the worst case"] = {s: round(d[s] - w[s] + .5, 2) for s in ZONE}
    print(res["least nominal gap for 0.5 in the worst case"])
    (HERE / "touch.json").write_text(json.dumps(res, indent=1, default=float) + "\n", newline="\n")


if __name__ == "__main__":
    main()
