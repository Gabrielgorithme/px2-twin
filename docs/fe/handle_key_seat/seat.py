"""HANDLE-KEY-SEAT: the handle's key with BOTH sides of the handle in one model, one side's slot off by a milling error -> seat.json (CalculiX, Winder).
The mirrored half models of before (HANDLE-EASY-CAD's saved_fe.py) cannot show one side touching first.
  folded_<tight>_<gap>[_<load>]   both grip halves (his saved STEPs), both long links, the whole key, the short link; 400 N knock at the toe (assumed). The <tight> side's slot sits on
                                  the key, the other side's low flank stands <gap> mm (hundredths) farther off. <load>: percent of the knock
  foldedK_<tight>_<gap>           the same with his saved key instead of the plan's
  downK_<tight>_<gap>             down_ on the saved parts of HANDLE-LIP-CAD: his key, and his HandleMiddle with its round lip (R20 x R200) and Hook_C
  down_<tight>_<gap>              the same with the handle down: the key's hook under the tongue, the other half's slot top <gap> higher
  downA_, downA60b16_             the lip round along only: one arc in the side view, R60, highest 1.6 behind the front end; downA60b16e10_: its long edges round too, R1.0
  downBb11_                       downB_ with its highest point 1.1 behind the front end
  downBr20c200b10_                the barrel with its own radii: R20 along, R200 across, highest 1.0 behind the front end
  downR_, downC_, downB_          the same with the bow tongue's lip shaped: its long edges R1.0; crowned across R100; round both ways (across R100, along R60, highest 1.6 behind the front end)
The body numbers: 0 left half, 1 left long link, 2 key, 3 right half, 4 right long link, 5 short link, 6 the tongue (down only).
Differences from the half models: the short link is a body, so nothing holds the butt and the key carries what the statics say (no x 1.17; `moment_check` = carried / statics);
the grips are cut at z -104 and the knock put there as two forces of the same sum and moment, the key is cut at |y| 30; each half is held sideways at its screws as before; the two halves
are tied to each other in the side view at their three screws (they are screwed together: no slip, the careful side); the key's springs hang on the halves, not on the ground.
Pins without play (careful: play would let the loose side help earlier); no friction (careful).
Run: python docs/fe/handle_key_seat/seat.py case ... [--mesh] [--fine] [--spot] [--spot2] [--plastic]"""
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
_s = importlib.util.spec_from_file_location("saved_fe", ROOT / "docs/cad/HANDLE-EASY-CAD/saved_fe.py")
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)
_s = importlib.util.spec_from_file_location("guard", ROOT / "docs/fe/handle_key_state/guard.py")
GUARD = importlib.util.module_from_spec(_s)
_s.loader.exec_module(GUARD)
G, F, L, fe, Q, S = E.G, E.F, E.G.L, E.fe, E.G.Q, E.G.S
OUT = ROOT / "scratch/key_seat"
OUT.mkdir(parents=True, exist_ok=True)
v3, YI, YB, YL, YO = F.v3, F.YI, F.YB, F.YL, F.YO
SIDES = {"left": 1, "right": -1}


def my(p, s):
    return [p[0], s * p[1], p[2]]


def sel(o, s, body):
    """a selector of the y > 0 side on side s, on another body"""
    if isinstance(o, list):
        return [sel(q, s, body) for q in o]
    o = json.loads(json.dumps(o))
    if s < 0:
        if "box" in o:
            (a, b), o["box"] = o["box"], None
            o["box"] = [[a[0], -b[1], a[2]], [b[0], -a[1], b[2]]]
        if "plane" in o and o["plane"][0] == "y":
            o["plane"] = ["y", -o["plane"][1]]
        if "cyl" in o:
            o["cyl"][0] = my(o["cyl"][0], s)
        if "point" in o:
            o["point"] = my(o["point"], s)
    return o | {"body": body}


def flank(vol, at, like=None):
    """the face of a body nearest a spot, among those facing along `like` (either way; default: flat ones square to the side view): the point on it and its normal"""
    q = []
    for _, t in gmsh.model.getBoundary([vol], oriented=False):
        p, uv = gmsh.model.getClosestPoint(2, t, at)
        n = np.array(gmsh.model.getNormal(t, uv))
        if (gmsh.model.getType(2, t) == "Plane" and abs(n[1]) < 0.1) if like is None else abs(n @ like) > 0.995:
            q.append((float(np.linalg.norm(p - at)), t, p, n))
    d, _, p, n = min(q, key=lambda r: r[0])
    return np.array(p), n


def short_whole(folded):
    f = OUT / f"short_{'folded' if folded else 'down'}.brep"
    if not f.exists():
        S.begin("short")
        q = S.short_link(True)
        if folded:
            S.occ.rotate(q, F.A[0], 0, F.A[1], 0, 1, 0, -F.REL_A)
        S.occ.synchronize()
        S.occ.remove([e for e in S.occ.getEntities(3) if e not in q], recursive=True)
        print("short link", len(q), "box", np.round(S.occ.getBoundingBox(*q[0]), 2), flush=True)
        assert len(q) == 1
        gmsh.write(str(f))
        gmsh.finalize()
    return f


CUT_Z = -104.0
BARREL, BACK, OWN = 60.0, 1.6, False                                # OWN: a barrel with its own radii (downBr20c200b10_)
ROUND, CROWN = 1.0, 100.0                                         # mm: the tongue's lip with round edges (downR_), or crowned across (downC_)
LIP = ((-305.4, -30.59), (-303.18, -31.23))                      # x, z of the lip's flat: where the round starts, its front end
KEY_END = 30.0
LIGHT = 1.7
TRIM = {"folded": (9.5, 9.1), "down": (9.7, 8.6)}                   # u from pin B, |y|
SPOT = {"folded": (12.0, -3.5, 7.0), "down": (23.6, 13.2, 6.0)}      # u, t from pin B and |y| where the key presses in a half's slot


def saved_key():
    """the y > 0 half of his saved key (HandleKey.step, its own axes: u, y, t from pin B), placed as drawn. The plan's key has a sharp 0.2 mm step at the foot of the first bar where his has an R1.0"""
    k = [e for e in gmsh.model.occ.importShapes(str(ROOT / "scratch/easy_cad/HandleKey.step")) if e[0] == 3]
    o, u, t = (np.array(L.loc(*q)) for q in ((0, 0), (1, 0), (0, 1)))
    u, t = u - o, t - o
    gmsh.model.occ.affineTransform(k, [u[0], 0, t[0], o[0], 0, 1, 0, 0, u[1], 0, t[1], o[1]])
    far = gmsh.model.occ.addBox(-600, -60, -300, 600, 60, 500)
    return [q for q in gmsh.model.occ.cut(k, [(3, far)])[0] if q[0] == 3][0]


MIDDLE = np.array([[0.0, -1.0, 0.00028, -236.79349], [1.0, 0.0, 0.0, 28.6024], [0.0, 0.00028, 1.0, -7.03521]])      # HandleMiddle's own axes -> the solver's: its place against the left half in A. Handles, Down


def saved_tongue(plan):
    """the hook of his saved HandleMiddle (scratch/easy_cad/HandleMiddle.step), cut out like the plan's. His hook stands 0.044 lower than the plan's; it is raised by that, so the solve starts from the same touch as the others (the handle only stops 0.1 degree later)"""
    occ = gmsh.model.occ
    k = [e for e in occ.importShapes(str(ROOT / "scratch/easy_cad/HandleMiddle.step")) if e[0] == 3]
    occ.affineTransform(k, MIDDLE.ravel().tolist())
    x0, _, _, x1, _, z1 = occ.getBoundingBox(*plan)
    k = [q for q in occ.intersect(k, [(3, occ.addBox(x0 - 0.5, -4.2, -60, x1 - x0 + 0.5, 8.4, z1 + 60 - 0.045))])[0] if q[0] == 3]
    assert len(k) == 1, k
    occ.translate(k, 0, 0, 0.045)
    return k


def high_line():
    """x, z of the lip's highest line"""
    p0, p1 = np.array(LIP[0]), np.array(LIP[1])
    return (p1 - BACK * (p1 - p0) / np.linalg.norm(p1 - p0)).tolist()


def solids(how, tight, gap, r=0.0, along=None, cad=False):
    """along = (radius along the lip, mm the highest line stands behind the flat's front end, round of the long edges or 0): one arc in the side view, straight across (downA_)"""
    f = OUT / f"{how}{'A' + '_'.join('%g' % q for q in along if q) if along else ('B' if BACK == 1.6 else f'B{BACK:g}') + (f'r{BARREL:g}c{CROWN:g}' if OWN else '') if r == BARREL else 'C' if r > 5 else 'R' if r else ''}{'K' * cad}_{tight}_{round(gap * 1000):03d}.brep"
    half = E.case("lock_folded" if how == "folded" else "tongue_down", 0.2, 1.0)["geometry"]["brep"]
    right, short = E.saved("right"), short_whole(how == "folded")
    if f.exists():
        return f, json.loads(f.with_suffix(".json").read_text())
    gmsh.initialize(["gmsh", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    vol = lambda p: [e for e in occ.importShapes(str(p)) if e[0] == 3]
    b = vol(half)
    keep = [b[0], b[1]]
    br, sh = vol(right), vol(short)
    hk = b[2] if how == "folded" else b[3]                         # the solved half key and its mirror: the key file's own far side meshes with flat elements
    if cad:
        hk = saved_key()
    c, w = np.array(L.loc(TRIM[how][0], 0.0)), 12.0                      # the wedge's tip 0.3 shorter, outside the halves: 1.5 mm in front of where it presses, and it takes away a sliver no mesh gets round
    t = occ.addBox(c[0] - w, TRIM[how][1], c[1] - w, w, 20.0, 2 * w)
    occ.rotate([(3, t)], c[0], 0, c[1], 0, 1, 0, -math.radians(L.D["key_deg"]))
    hk, = [q for q in occ.cut([hk], [(3, t)])[0] if q[0] == 3]
    if how == "down":                                              # the first bar carries nothing when the handle is down
        c = np.array(L.loc(18.5, 0.0))
        q = occ.addBox(c[0] - 40, -1.0, c[1] - 40, 40.0, 20.0, 80.0)
        occ.rotate([(3, q)], c[0], 0, c[1], 0, 1, 0, -math.radians(L.D["key_deg"]))
        hk, = [e for e in occ.cut([hk], [(3, q)])[0] if e[0] == 3]
    if how == "folded":                                            # behind the first bar only the springs' push runs through the rod
        for (u, t), (du, dt) in (((KEY_END, -30.0), (60.0, 80.0)), ((16.5, 1.8), (80.0, 40.0))):
            c = np.array(L.loc(u, t))
            q = occ.addBox(c[0], -1.0, c[1], du, 20.0, dt)
            occ.rotate([(3, q)], c[0], 0, c[1], 0, 1, 0, -math.radians(L.D["key_deg"]))
            hk, = [e for e in occ.cut([hk], [(3, q)])[0] if e[0] == 3]
    m = occ.copy([hk])
    occ.mirror(m, 0, 1, 0, 0)
    key = [q for q in occ.fuse([hk], m)[0] if q[0] == 3]
    assert len(key) == 1
    lr = occ.copy([b[1]])
    occ.mirror(br + lr, 0, 1, 0, 0)
    tongue = []
    if how == "down":
        m = occ.copy([b[4]])
        occ.mirror(m, 0, 1, 0, 0)
        tongue = saved_tongue(b[4]) if cad else [q for q in occ.fuse([b[4]], m)[0] if q[0] == 3]
        assert len(tongue) == 1
        if cad:
            print("saved hook", np.round(occ.getBoundingBox(*tongue[0]), 3), "mm3", round(occ.getMass(*tongue[0]), 1), "plan's half", round(occ.getMass(*b[4]), 1), flush=True)
        elif r or along:                                             # both long edges of the lip rounded, from its tip back to behind the hook's flat (a ball cutter along the edge)
            p0, p1 = np.array(LIP[0]), np.array(LIP[1])
            d = (p1 - p0) / np.linalg.norm(p1 - p0)
            n = np.array([-d[1], d[0]])                            # out of the lip's flat
            tool = []
            at = lambda y, dn: occ.addPoint(p0[0] + dn * n[0], y, p0[1] + dn * n[1])
            if r == BARREL or along:                               # round both ways: along the lip R60 (part of the outline), across R100, highest BACK behind the flat's front end
                BARREL_, back, e = along or (BARREL, BACK, 0.0)
                w, m = 4.3, p1 - back * d - 0.005 * OWN * n         # OWN: 0.005 deep, else the outline's own 0.003 leaves a flat band along the high line
                at = lambda y, dn: occ.addPoint(m[0] + dn * n[0], y, m[1] + dn * n[1])
                q = [at(-w, (CROWN ** 2 - w * w) ** 0.5 - CROWN), at(0, 0), at(w, (CROWN ** 2 - w * w) ** 0.5 - CROWN), at(w, 1), at(-w, 1)]
                if along:
                    q = [at(-w, 0), at(0, 0), at(w, 0), at(w, 1), at(-w, 1)]
                if e:                                              # the same arc with its long edges round
                    q = [at(*p) for p in ((-4 + e, 0), (4 - e, 0), (4, -e), (5, -e), (5, 1), (-5, 1), (-5, -e), (-4, -e))]
                    w = [occ.addLine(q[0], q[1]), occ.addCircleArc(q[1], at(4 - e, -e), q[2])] + [occ.addLine(q[i], q[i + 1]) for i in range(2, 7)] + [occ.addCircleArc(q[7], at(-4 + e, -e), q[0])]
                else:
                    w = [occ.addLine(q[i], q[i + 1]) for i in (0, 1)] + [occ.addLine(q[i], q[j]) for i, j in ((2, 3), (3, 4), (4, 0))] if along else [occ.addCircleArc(q[0], at(0, -CROWN), q[1]), occ.addCircleArc(q[1], at(0, -CROWN), q[2])] + [occ.addLine(q[i], q[j]) for i, j in ((2, 3), (3, 4), (4, 0))]
                f0 = occ.addPlaneSurface([occ.addCurveLoop(w)])
                c = m - BARREL_ * n
                sgn = 1 if np.cross([0, 1, 0], [n[0], 0, n[1]]) @ [d[0], 0, d[1]] > 0 else -1      # turning about +y carries the top forward or back
                for way, far in ((1, 3.0), (-1, float(np.linalg.norm(m - p0)))):
                    tool += [e for e in occ.revolve(occ.copy([(2, f0)]), c[0], 0, c[1], 0, 1, 0, sgn * way * far / BARREL_) if e[0] == 3]
            elif r > 5:                                            # crown: the flat highest in the middle, round across with radius r
                w = 4.3
                q = [at(-w, -w * w / 2 / r), at(0, 0), at(w, -w * w / 2 / r), at(w, 1), at(-w, 1)]
                arc = [occ.addCircleArc(q[0], q[1], q[2], center=False)] if "center" in occ.addCircleArc.__code__.co_varnames else [occ.addCircleArc(q[0], at(0, -r), q[1]), occ.addCircleArc(q[1], at(0, -r), q[2])]
                w = arc + [occ.addLine(q[i], q[j]) for i, j in ((2, 3), (3, 4), (4, 0))]
                tool += [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(w)]))], 6 * d[0], 0, 6 * d[1]) if e[0] == 3]
            else:                                                  # tried first, no help: both edges round
                for s in (1, -1):
                    q = [at(s * (4 - r + a), e) for a, e in ((0, 0), (0, -r), (r, -r), (r + 1, -r), (r + 1, 1), (0, 1))]
                    w = [occ.addCircleArc(q[0], q[1], q[2])] + [occ.addLine(q[i], q[j]) for i, j in ((2, 3), (3, 4), (4, 5), (5, 0))]
                    tool += [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(w)]))], 6 * d[0], 0, 6 * d[1]) if e[0] == 3]
            v0 = occ.getMass(*tongue[0])
            tongue = [q for q in occ.cut(tongue, tool)[0] if q[0] == 3]
            print("lip shaped: mm3 off", round(v0 - occ.getMass(*tongue[0]), 3), "pieces", len(tongue), flush=True)
            assert len(tongue) == 1
    order = [b[0], b[1], key[0], br[0], lr[0], sh[0], *tongue]
    occ.remove([q for q in b if q not in order], recursive=True)
    occ.synchronize()
    u, t, y = SPOT[how]
    at = np.array(v3(L.loc(u, t), y))
    info = {"how": how, "tight": tight, "gap": gap}
    pk, nk = flank(order[2], at)
    gaps = {}
    for n, s, i in (("left", 1, 0), ("right", -1, 3)):
        p, _ = flank(order[i], at * [1, s, 1], nk)
        gaps[n] = float((p - pk) @ nk)                             # room between the key's flank and the slot's, as drawn
    info["drawn_gap_mm"] = {k: round(v, 4) for k, v in gaps.items()}
    if how == "folded":                                            # slide the key in along its wedge's face until the tight side has the 0.011 of the plan's solve
        pw, nw = flank(order[2], np.array([-316.06, 11.55, -33.0]))
        if cad:                                                    # his key's wedge is not a plain flat for gmsh: the same direction as the plan's
            nw = np.array([0.1392, 0.0, 0.9903])
        a, w = nk[[0, 2]] / np.linalg.norm(nk[[0, 2]]), nw[[0, 2]] / np.linalg.norm(nw[[0, 2]])
        v = np.linalg.solve(np.array([a, w]), [gaps[tight] - 0.011, 0.0])
        occ.translate([order[2]], v[0], 0, v[1])
        info["key_slides_mm"] = round(float(np.linalg.norm(v)), 3)
    else:                                                          # the hook's round top touches both halves' slots as drawn
        nk, nw, v, gaps = np.array(v3(L.V)), np.zeros(3), np.zeros(2), {n: 0.0 for n in gaps}
        info |= {"drawn_gap_mm": None, "key_slides_mm": 0.0}
    now = {n: gaps[n] - float(v @ nk[[0, 2]]) for n in gaps}       # after the slide
    for n, s, i in (("left", 1, 0), ("right", -1, 3)):
        want = (0.011 if how == "folded" else gaps[tight]) + (gap if n != tight else 0.0)
        d = want - now[n]
        occ.translate([order[i]], *(nk * d))
        info[f"{n}_half_moved_mm"] = round(float(d), 4)
    info |= {"normal_key_flank": nk.round(4).tolist(), "normal_wedge": nw.round(4).tolist(), "v": [round(float(q), 4) for q in v]}
    occ.synchronize()
    print(json.dumps(info), "volumes", [round(occ.getMass(*q), 1) for q in order], flush=True)
    # the grips end below the second screw: the knock at the toe goes on that face as two forces, front and rear part, with the same sum and moment
    ends = {}
    for n, i in (("left", 0), ("right", 3)):
        x0, y0, z0, x1, y1, z1 = occ.getBoundingBox(*order[i])
        r = occ.cut([order[i]], [(3, occ.addBox(x0 - 5, y0 - 5, z0 - 5, x1 - x0 + 10, y1 - y0 + 10, CUT_Z - z0 + 5))])[0]
        order[i], = [q for q in r if q[0] == 3]
        occ.synchronize()
        x0, y0, _, x1, y1, _ = occ.getBoundingBox(*order[i])
        face = [e for e in gmsh.model.getBoundary([order[i]], oriented=False) if abs(occ.getBoundingBox(*e)[5] - CUT_Z) < 0.01]
        fx = [occ.getBoundingBox(*e) for e in face]
        xm = (min(q[0] for q in fx) + max(q[3] for q in fx)) / 2
        ends[n] = {"x_split": xm}
        for part, a, b in (("rear", x0 - 5, xm), ("front", xm, x1 + 5)):
            got = [q for q in occ.intersect(occ.copy(face), [(3, occ.addBox(a, y0 - 5, CUT_Z - 1, b - a, y1 - y0 + 10, 2))])[0] if q[0] == 2]
            w = np.array([occ.getMass(*q) for q in got])
            ends[n][part] = np.average([occ.getCenterOfMass(*q) for q in got], axis=0, weights=w).tolist()
            occ.remove(got, recursive=True)
        occ.synchronize()
    info["ends"] = ends
    occ.remove([q for q in occ.getEntities(3) if q not in order], recursive=True)
    occ.remove(occ.getEntities(2))
    occ.synchronize()
    com = [np.array(occ.getCenterOfMass(*q)) for q in order]
    whole = OUT / f"_{f.name}"                                     # a file keeps the bodies by gmsh's own numbers, not in our order: each alone, then all again
    gmsh.write(str(whole))
    for j, m in enumerate(com):
        gmsh.clear()
        got = vol(whole)
        e = min(got, key=lambda q: np.linalg.norm(np.array(occ.getCenterOfMass(*q)) - m))
        occ.remove([q for q in got if q != e], recursive=True)
        occ.synchronize()
        gmsh.write(str(OUT / f"_{f.stem}_{j}.brep"))
    gmsh.clear()
    for j, m in enumerate(com):
        e, = vol(OUT / f"_{f.stem}_{j}.brep")
        assert e[1] == j + 1 and np.linalg.norm(np.array(occ.getCenterOfMass(*e)) - m) < 1e-3, (j, e)
    occ.synchronize()
    gmsh.write(str(f))
    gmsh.finalize()
    f.with_suffix(".json").write_text(json.dumps(info))
    return f, info


def case(name, z=1.0):
    how, tight, gap, *load = name.split("_")
    cad, how = how in ("foldedK", "downK"), how.replace("foldedK", "folded").replace("downK", "down")
    global BACK, BARREL, CROWN, OWN
    along, BACK, BARREL, CROWN, OWN = None, 1.6, 60.0, 100.0, False
    if q := re.fullmatch(r"downBr(\d+)c(\d+)b(\d+)", how):
        how, OWN, BARREL, CROWN, BACK = "downB", True, float(q[1]), float(q[2]), float(q[3]) / 10
    if how.startswith("downBb"):                                   # downBb11: the barrel's highest point 1.1 behind the front end instead of 1.6 (a setting-up error)
        how, BACK = "downB", float(how[6:]) / 10
    if how.startswith("downA"):                                    # downA, or downA60b16: radius, tenths behind the front end
        a, b, e = ((how[5:] or "60b16") + "e0").replace("b", "e").split("e")[:3]
        how, along = "down", (float(a), float(b) / 10, float(e) / 10)
    r = {"R": ROUND, "C": CROWN, "B": BARREL}.get(how[-1], 0.0)
    how = how.rstrip("RCB")
    f, info = solids(how, tight, float(gap) / 100, r, along, cad)
    if cad and how == "down":                                      # the lip is round in the file already: only its fine elements
        OWN, BARREL, CROWN, BACK, r = True, 20.0, 200.0, 1.2, 20.0
    c = E.case("lock_folded" if how == "folded" else "tongue_down", 0.2, z)
    fold, t = how == "folded", SIDES[tight]
    bone, link = {1: 0, -1: 3}, {1: 1, -1: 4}
    old = c["fix"]
    link_y = next(q["on"] for q in old if isinstance(q["on"], list) and q["on"][0]["body"] == 1)
    bone_y = next(q["on"] for q in old if isinstance(q["on"], list) and q["on"][0]["body"] == 0)
    b0 = L.B + L.R(math.radians(L.REL)) @ (L.B0 - L.B) if fold else L.B0
    a0 = L.A + L.R(F.REL_A) @ (L.A0 - L.A) if fold else L.A0
    half = lambda q, y0, y1: {**fe.cyl(v3(q), [0, 1, 0], F.P8 / 2, tol=0.05, body=5), **fe.box([q[0] - 5, y0, q[1] - 5], [q[0] + 5, y1, q[1] + 5], centroid=True)}
    fix, ties, con = [], [], []
    off = {s: (np.array(info["normal_key_flank"])[[0, 2]] * float(gap) / 100 if s != t else np.zeros(2)) for s in (1, -1)}      # the loose half was moved by the gap: so are its bores
    for s in (1, -1):
        fix += [fe.fix(F.hole(b0, F.P8, link[s], s * F.YK), "x", cyl=[v3(b0), [0, 1, 0]], label=f"B0_{s}"), fe.fix(sel(link_y, s, link[s]), "y"), fe.fix(sel(bone_y, s, bone[s]), "y")]
        ties += [fe.tie(F.hole(L.B + off[s], F.P8, bone[s], s * F.YM), F.hole(L.B, F.P8, link[s], s * F.YK), "xz", by_area=True), fe.tie(F.hole(L.A + off[s], F.P8, bone[s], s * F.YM), half(L.A, *sorted((s * 0.3, s * 4.1))), "xz", by_area=True)]
    ring = lambda q, s: {**fe.plane("y", s * YI), **fe.box([q[0] - 5.5, -YI - 0.1, q[1] - 5.5], [q[0] + 5.5, YI + 0.1, q[1] + 5.5]), "body": bone[s]}
    ties += [fe.tie(ring(q, 1), ring(q, -1), "xz", by_area=True) for q in L.screw_at()[:2]]      # the halves are screwed together
    v = np.array(info["v"])
    fix += [fe.fix(half(a0, -4.1, 4.1), "x", cyl=[v3(a0), [0, 1, 0]], label="A0"), *[fe.stabilize(v3(q, y), "y", body=5) for q, y in ((L.A + L.unit(L.A - a0) * L.D["short_r"], 0.0), (a0 + L.unit(a0 - L.A) * L.D["short_top_r"], 0.0), (L.A + L.unit(L.A - a0) * L.D["short_r"], 4.0))],
            *[fe.stabilize(v3(np.array(L.loc(q, 0.0)) + v), "y", body=2, label=f"key_y_{j}") for j, q in enumerate((9.2 if fold else 18.5, KEY_END if fold else L.UP - L.D["travel"] / 2 + 3.9))]]
    # springs and friction keep the key from sliding out: they push off the halves, so the key's rod is held along x by both halves beside it (mean), not by the ground
    o = np.array(L.loc(26.5 if fold else 36.0, 0.0)) + v
    for s in (1, -1):
        k = [[o[0] - 2.2, -4.3, o[1] - 2.2], [o[0] + 2.2, 4.3, o[1] + 2.2]]
        ties.append(fe.tie({**fe.plane("y", s * 4.05), **fe.box(*k, centroid=True), "body": 2}, {**fe.plane("y", s * YI), **fe.box(*k, centroid=True), "body": bone[s]}, "x", by_area=True))
    for q in c["contacts"]:
        a, b = q["slave"], q["master"]
        k = {"mu": q["mu"], "k": q["k"]}
        if not fold and 4 in (a["body"], b["body"]):                # tongue and hook, over the middle
            wide = lambda o, body: o | {"box": [[o["box"][0][0], -4.2, o["box"][0][2]], [o["box"][1][0], 4.2, o["box"][1][2]]], "body": body}
            con.append(dict(slave=wide(a, 6), master=wide(b, 2), **k))
            continue
        for s in (1, -1):
            con.append(dict(slave=sel(a, s, 2), master=sel(b, s, bone[s] if b["body"] == 0 else link[s]), **k))
    if not fold:
        fix.append(fe.fix({**fe.box([-330, -5.0, -20.0], [-285, 5.0, -10.0], centroid=True), "body": 6}, "xyz", label="tongue"))
    push = float(load[0]) / 100 if load else 1.0
    F_ = push * np.array(c["loads"][0]["force"])[[0, 2]]           # half the knock on each half
    loads = []
    for n, s in SIDES.items():
        e = info["ends"][n]
        p, q = np.array(e["front"])[[0, 2]], np.array(e["rear"])[[0, 2]]
        k = L.cr(Q.END - (p + q) / 2, F_) / (p - q)[0]              # the couple, as upright forces
        for part, f0, on in (("front", F_ / 2 + [0, k], [e["x_split"], 400.0]), ("rear", F_ / 2 - [0, k], [-600.0, e["x_split"]])):
            loads.append(fe.force({**fe.plane("z", CUT_Z), **fe.box([on[0], -60, CUT_Z - 1], [on[1], 60, CUT_Z + 1], centroid=True), "body": bone[s]}, v3(f0)))
    fine, coarse = [], []                                          # LIGHT: the pressed spots keep the half models' sizes on the tight side; the metal between them coarser
    for q in c["refine"]:
        h = q["h"]
        small = h <= 0.36
        fine.append(q | {"at": my(q["at"], t), "h": h if small or q["at"][1] > 14.3 else LIGHT * h})
        coarse.append(q | {"at": my(q["at"], -t), "h": 2.0 * h if small else h if q["at"][1] > 14.3 else 1.3 * LIGHT * h})
    if fold:
        fine += [{"at": v3(L.loc(12.2, 3.2), s * y), "r": 0.9, "h": 0.35 if s == t else 0.5} for s in (1, -1) for y in (10.3, 11.8, 13.3)]      # the end of the link's flat, where it leans on the wedge
    if not fold:                                                   # the lip's two edges, where a tilted hook presses
        fine += [{"at": [x, s * 3.7, z], "r": 0.9, "h": 0.3 if s == t else 0.5} for s in (1, -1) for x, z in ((-303.2, -31.3), (-304.6, -30.9))] if r != BARREL and not along else [{"at": [-304.6, y, -30.8], "r": 0.9, "h": 0.22} for y in (0.0, 0.8 * t)] + [{"at": [-303.6, 0.5 * t, -31.1], "r": 0.6, "h": 0.25}]
    if along:                                                      # straight across: a tilted hook presses toward the edges too
        fine += [{"at": [-304.6, y * t, -30.8], "r": 0.9, "h": 0.22} for y in ((-3.7, -2.4, 2.4, 3.7) if not along[2] else (2.4, 3.2))] + [{"at": [-303.6, y * t, -31.1], "r": 0.6, "h": 0.25} for y in ((-3.7, 3.7) if not along[2] else (3.2,))]
    if OWN:                                                        # a narrower band: evenly fine along the high line, both ways from the middle
        hx, hz = high_line()
        fine += [{"at": [hx, y, hz], "r": 1.0, "h": 0.18 if "--spot" in sys.argv else 0.24} for y in (-2.1, -0.7, 0.7, 2.1)]
    fine += [{"at": v3(q, 0.0), "r": 6.0, "h": 1.2} for q in (L.A, a0)]      # the short link's bores, else too coarse to be found
    c |= {"name": f"seat_{name}", "geometry": {"brep": str(f)}, "material": ["7075-T6"] * (6 if fold else 7), "fix": fix, "ties": ties, "contacts": con, "loads": loads, "refine": fine + coarse, "h": (3.6 if fold else 2.4) * z, "curvature": 5}
    return c


def share(r, how):
    """what the key passes on each side, N: from the forces at the long links' upper pins (moment about pin B over the key's 14.0 mm)"""
    if how != "folded":
        return None
    b0 = L.B + L.R(math.radians(L.REL)) @ (L.B0 - L.B)
    o = {}
    for n, i in (("left", 0), ("right", 3)):
        q = r["reactions"][[k for k in r["reactions"]][i]]
        o[n] = round(abs(float(L.cr(b0 - L.B, np.array([q[0], q[2]])))) / Q.key_r())
    return o


def check(r, how):
    """folded: the moment both keys' ends pass, over the statics of rigid parts (1 = all of it)"""
    if how != "folded":
        return None
    return round(sum(share(r, how).values()) / abs(Q.solve(*Q.cases()[f"knock folded {G.DEG['lock']}"])["key"]), 3)


def main():
    f, fine, bad = HERE / "seat.json", "--fine" in sys.argv, []
    for n in [a for a in sys.argv[1:] if not a.startswith("--")]:
        F.declare(*((3300.0, 10.0) if fine else (1200.0, 6.5)))
        c = case(n, G.FINE if fine else 1.0)
        if "--spot" in sys.argv or "--spot2" in sys.argv:                                   # finer only where the tight side peaks: the lip's edge, or folded key, half and link (not for downC: its peak is near the middle)
            s = SIDES[n.split("_")[1]]
            spots = [(x, y, z) for y in (3.1, 3.7) for x, z in ((-303.2, -31.25), (-303.9, -31.0))] if n[0] == "d" else [(-317.1, 3.8, -34.3), (-315.3, 5.0, -39.4), (-321.0, 6.2, -38.1), (-321.4, 10.2, -33.8), (-321.2, 13.0, -33.4)]
            if n.startswith("downB"):                              # the barrel lip's top, its root, the halves' and the key's hot spots
                spots = [(-303.3, 0.2, -31.4), (-303.7, 5.7, -25.3), (-303.6, -6.0, -25.8), (-307.5, 0.3, -29.4)]
            if n.startswith("downK"):                              # and the root of the key's hook, both sides (0.35 and 0.6 without)
                c["refine"] += [{"at": [-303.55, y, -25.9], "r": 0.9, "h": 0.2} for y in (5.5, -5.8)]
            if OWN:                                                # the second mesh: the whole pressed band at 0.18 instead of 0.24 (case()), not one spot
                spots = []
            c["refine"] += [{"at": [x, s * y, z], "r": 0.5 if n[0] == "d" else 0.8, "h": 0.15} for x, y, z in spots]
            if "--spot2" in sys.argv:                              # third mesh, only where the folded key peaks, or the lip
                c["refine"].append({"at": [-315.3, 5.0 * s, -39.4], "r": 0.45, "h": 0.09} if n[0] == "f" else {"at": [-303.3, 0.2 * s, -31.4], "r": 0.4, "h": 0.1})
        if "--plastic" in sys.argv:                                # key and tongue may yield (the project's curve for 7075-T6, handbook, assumed)
            soft = {"E": 71700., "nu": .33, "Sy": 460., "plastic": [[460., 0.], [480., .02], [530., .08]], "name": "7075-T6 plastic"}
            c["material"] = [soft if i in (2, 6) else m for i, m in enumerate(c["material"])]
        if "--mesh" in sys.argv:
            from tools.fe import mesh
            from tools.fe.case import normalise
            q = normalise(c)
            m, _ = mesh.build_mesh(q, q["h"], q["refine"])
            i = lambda s, w: round(float(m.bf_area[mesh.faces_or_fail(m, s, w)].sum()), 1)
            print(n, "nodes", len(m.nodes), "ties mm2", [(i(t["a"], "tie"), i(t["b"], "tie")) for t in c["ties"]], "contacts", [(i(t["slave"], "con"), i(t["master"], "con")) for t in c["contacts"]], "loads", [i(t["on"], "load") for t in c["loads"]], flush=True)
            b = np.asarray(m.body)
            print("nodes per body", [len(np.unique(m.tets[b == k])) for k in range(b.max() + 1)], flush=True)
            continue
        try:
            r = fe.solve(c, timeout_s=7200.0)
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:1500], flush=True)
            continue
        how = "folded" if n.startswith("folded") else "down"
        z = r.fields()
        state = GUARD.check(*(np.asarray(z[k]) for k in ("nodes", "tets", "body", "disp", "copen", "cpress")), how)
        if state["wrong_state"]:                                   # never into the results (HANDLE-KEY-STATE)
            print(n, "REFUSED, wrong contact state:", "; ".join(state["wrong_state"]), json.dumps(state), "key", r["key"], "- put the load on in steps: docs/fe/handle_key_state/steps.py", flush=True)
            bad.append(n)
            continue
        row = {"key": r["key"], "nodes": r["n_nodes"], "max_disp_mm": round(float(r["max_disp"]), 3), "contact_MPa": r.get("peak_cpress") and round(r["peak_cpress"]), "key_passes_N": share(r, how), "state": {k: v for k, v in state.items() if k != "wrong_state"},
               "reactions_N": {a: np.round(v).tolist() for a, v in r["reactions"].items()}, "moment_check": check(r, how), "warnings": [str(w)[:260] for w in (r.warnings or [])],
               "parts": F.peaks(r, ("left half", "left long link", "key", "right half", "right long link", "short link") + (("tongue",) if how == "down" else ()))}
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        out[n + "_fine" * fine + "_spot" * ("--spot" in sys.argv) + "_spot2" * ("--spot2" in sys.argv) + "_plastic" * ("--plastic" in sys.argv)] = row
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(n, json.dumps(row), flush=True)
    if bad:
        sys.exit("refused: " + ", ".join(bad))


if __name__ == "__main__":
    main()
