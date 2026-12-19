"""SEAR-CAD session 16 (Gabriel 12-19 13:55, route (a)): can ANY stop face on the sear meeting a printed TPU 95A block
stop the sear with real margin, in the room the mechanism has today (spring coil on pin D where it is) or with pin D
moved (session 15's B(-211.00, 11.75))?

An upper bound, not a design: the best stop a rotating sear can make on a rubber block is a FLAT face on the sear
lying along a radius from the sear pivot (its points then move straight into the rubber, no sliding), meeting a flat
TPU block of thickness t(r) backed by a rigid bar. Each point of the face at radius r squeezes the rubber by r*dtheta,
so strain = r*dtheta / t(r) and the energy taken (Winkler layer, bench test 0b's modulus E_c, the same law family as
TRIG-STOPS2's ring law) is U = E_c w dtheta^2 / 2 * integral r^2 / t(r) dr. The face turns at most to the room's end (-48.5 deg). The rubber available at each radius is
the free depth in front of the face, along its motion, inside the slider plates' common outline and clear of their holes, from the face at first contact (-33.4 deg, today's) to the first
neighbour or the sear's own body swept from rest to first contact (the stop face itself may be anywhere: the tooth is
free to reshape) (0.3 mm clearance; pin D's spring set R 3.3 mm with 0.3, Run 1's rule) minus a rigid backer of 1.5 mm
(generous: a Ø3 dowel is 3.0). GENEROUS on purpose: the loaded width is the sear's whole width 9.85 mm (both cheeks
and the centre plate; today 8.1 is loaded), the face may be as long as the room allows, the lug carrying the face is
checked only at the face (its path from +3.5 deg to first contact clears every neighbour by 0.3 mm), not over its
whole outline or against the plates, and the backer's bending is left out. If this bound fails, no
real geometry in that room passes. A neo-Hookean factor (uniaxial, incompressible: strain energy at strain e over
1/2 E e^2, 1.44 at 0.40, 1.33 at 0.52) is shown beside the linear law for TPU's compression stiffening.
Targets (unchanged, SEAR-7075D / TRIG-STOPS): strain <= 0.40 at the 408 N energy (246.7 mJ), <= 0.60 at the 600 N
energy (428.1 mJ), the deepest angle inside the room (-48.5 deg, the spring leg's reach), across printed 95A E_c
16.4-43.1 MPa (tpu95a_band.json). Real margin (Gabriel 12-19): energy capacity >= the need with the strain targets,
at the soft end.
    python docs/sear_cad/flatstop_s16.py   -> docs/sear_cad/flatstop_s16.json
Labels: room simulated (2D, the read-back environment of session 15); the law and its bound are an estimate; the 95A
band sourced / assumed as session 13; energies simulated (TRIG-STOPS2 / SEAR-7075D design energies).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import Point
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pind_s15 as P  # noqa: E402

F_E = 1.0040437560960789
U408, U600 = 0.2457 * F_E * 1e3, 0.4264 * F_E * 1e3       # mJ = N mm
A0, REACH = -33.4, -48.5
ROOM = math.radians(A0 - REACH)
W = 9.85
BACKER, CL = 1.5, 0.3
E_SOFT, E_NOM, E_STIFF = 16.4, 29.9, 43.1


def nh(e):
    lam = 1.0 - e
    return (lam ** 2 + 2.0 / lam - 3.0) / 6.0 / (0.5 * e ** 2)


def room(pin_d, theta_deg, rs, obst, env_only):
    """Free depth in front of the face (radial line at angle theta from the pivot, sear at first contact), per radius."""
    PS = np.array(P.SC_PS)
    th = math.radians(theta_deg)
    er, et = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])   # CCW = opening
    out = []
    for r in rs:
        p0 = PS + r * er
        # the face's own path from the sear's reachable top (+3.5 deg) to first contact must clear the neighbours
        arc = [PS + r * np.array([math.cos(th - math.radians(a)), math.sin(th - math.radians(a))])
               for a in np.arange(A0 - 3.5, 0.01, 0.5)]
        if shapely.distance(Point(p0), obst) < CL or                 min(shapely.distance(shapely.points(np.array(arc)), env_only)) < CL:
            out.append(0.0)
            continue
        s = np.arange(0.05, 12.0, 0.05)
        q = p0[None, :] + s[:, None] * et[None, :]
        d = shapely.distance(shapely.points(q[:, 0], q[:, 1]), obst)
        blocked = np.nonzero(d < CL)[0]
        out.append(float(s[blocked[0]]) if len(blocked) else 12.0)
    return np.array(out)


def capacity(rs, depth, E, eps):
    """Best face span [r1, r2] and rubber t(r) = depth - backer; returns the energy at the strain cap and its state."""
    t = depth - BACKER
    best = None
    n = len(rs)
    dr = rs[1] - rs[0]
    for i in range(n):
        for j in range(i + 2, n + 1):
            tt, rr = t[i:j], rs[i:j]
            if (tt <= 0.3).any():
                break
            tt = np.minimum(tt, rr * ROOM / eps)               # thicker than this only softens a room-capped stop
            dth = min(float(np.min(eps * tt / rr)), ROOM)      # strain cap, or the room, whichever comes first
            U = 0.5 * E * W * dth ** 2 * float(np.sum(rr ** 2 / tt) * dr)
            if best is None or U > best["U_mJ"]:
                best = {"U_mJ": round(U, 1), "r1": round(float(rr[0]), 2), "r2": round(float(rr[-1]), 2),
                        "t_min": round(float(tt.min()), 2), "t_max": round(float(tt.max()), 2),
                        "dtheta_deg": round(math.degrees(dth), 2), "deepest_deg": round(A0 - math.degrees(dth), 2),
                        "volume_mm3": round(float(np.sum(tt) * dr * W), 1)}
    return best


def main():
    E, SC = P.env()
    P.SC_PS = SC.G.PS
    from shapely import affinity
    base = [g for k, g in E.items() if k != "sear_sweep"]
    # the sear's own body before first contact (0 .. -33.0 deg) and at it, minus a thin skin, is no place for rubber
    pre = unary_union([affinity.rotate(SC.poly(n), -a, origin=SC.G.PS) for n in ("centre", "cheek_m")
                       for a in np.arange(0.0, A0 - 0.01, -0.25)]).buffer(-CL + 0.02)
    # the block and its backer live inside the slider plates (read back from his CAD): outside their common outline
    # and inside their holes (pins, screws) is no place for rubber
    from shapely.geometry import Polygon, box
    PLs = P.plates()
    inner = None
    for g in PLs.values():
        sh = Polygon(g.exterior.coords)
        inner = sh if inner is None else inner.intersection(sh)
    holes = unary_union([Polygon(h.coords) for g in PLs.values() for h in g.interiors])
    base.append(box(-240, -20, -170, 40).difference(inner).union(holes))
    base.append(pre)
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "targets": {"U408_mJ": round(U408, 1), "U600_mJ": round(U600, 1),
           "strain_408": 0.40, "strain_600": 0.60, "room_deg": REACH, "first_contact_deg": A0, "W_mm": W, "backer_mm": BACKER},
           "neo_hookean_factor": {"0.40": round(nh(0.40), 3), "0.60": round(nh(0.60), 3)}, "cases": {}}
    rs = np.arange(2.0, 14.01, 0.25)
    for tag, pin in (("today_pinD", P.PIN_D0), ("pinD_moved_s15", (-211.00, 11.75))):
        envo = unary_union(base[:-1] + [Point(pin).buffer(P.R_SET, 64)])
        obst = unary_union([envo, base[-1]])
        cases = []
        for theta in range(30, 181, 5):
            dep = room(pin, theta, rs, obst, envo)
            row = {"theta_deg": theta}
            for E_c, lab in ((E_SOFT, "soft"), (E_NOM, "nominal")):
                c4 = capacity(rs, dep, E_c, 0.40)
                c6 = capacity(rs, dep, E_c, 0.60)
                row[lab] = {"408": c4, "600": c6}
            cases.append(row)
        best = max(cases, key=lambda c: (c["soft"]["408"] or {"U_mJ": 0})["U_mJ"])
        s4, s6 = best["soft"]["408"], best["soft"]["600"]
        need_E = E_SOFT * U408 / s4["U_mJ"]
        summ = {"best_theta_deg": best["theta_deg"], "soft_408": s4, "soft_600": s6,
                "ratio_408_linear": round(s4["U_mJ"] / U408, 3), "ratio_408_neoHookean": round(s4["U_mJ"] * nh(0.40) / U408, 3),
                "ratio_600_linear": round(s6["U_mJ"] / U600, 3), "ratio_600_neoHookean": round(s6["U_mJ"] * nh(0.60) / U600, 3),
                "E_c_needed_408_linear_MPa": round(need_E, 1), "E_c_needed_408_neoHookean_MPa": round(need_E / nh(0.40), 1)}
        out["cases"][tag] = {"pin_D": list(pin), "summary": summ, "per_theta": cases}
        print(tag, json.dumps(summ), flush=True)
    (HERE / "flatstop_s16.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
