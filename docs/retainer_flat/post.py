"""RETAINER-FLAT: the limb's post on the riser web, today and new: stress in the post, its pins, the flange and the web. Half model.

Frame: x = s (along the limb, forward), y = n (towards the limb), z = B z - 23.4 (middle of the 5 mm web); origin on the post's axis.
The upper and the lower post push the same way at the same time, so z = 0 is a plane of symmetry.
- today: his part, cut from the 25 December export (the live CAD files still have the same hash); no step contact, the three M3 are forces
  on their seats and their holes hold the flange sideways; 10 mm hole in the web.
- new: drawn from the same crown, flat underside, two steel pins, 6 mm hole; options: flat edge, thicker back, root fillet.
Friction is left out on purpose: the pins take the whole push (worst case for them; the clamp still squeezes the flange on the web).
The M5's clamp force is a constant force on its head's seat (the real screw is far softer than the post).
Labels: geometry measured (CAD export); push simulated on assumed inputs; clamp force assumed; results simulated.
"""
from __future__ import annotations

import math

from tools import fe

STEP = "C:/PX2work/scratch/mill_all/frame/solids/TopCylLimbRetainer.step"      # cut from PX2_2026-12-25.STEP (frame/extract.py)
AX = (7.6398, -20.1509)                     # post axis in the part's own axes; part x -> n, part y -> s
WEB, TOP, SEAT, END = 2.5, 6.5, 31.6, 36.6  # z: web face, flange top, M5 head's seat, post's end
M3 = [(-8.5, 0.0), (8.5, 0.0), (0.0, -8.5)]
FLAT = 9.5
RING_R = 0.25                               # half width of the refined band round a contact edge
PIN_END = 6.0                               # 3 x 12 pin, middle of its length on z = 0
TIGHT = 0.0005                              # flange hole drawn 0.5 um tight on the pin (radius): contact from the first iteration
PRESS = 0.0005                              # drawn overlap of touching faces, so contact holds from the first iteration
K = 3.0e5
AL6061 = {"name": "6061-T6", "E": 68900.0, "nu": 0.33, "Sy": 276.0}
AL7075 = {"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0}
STEEL = {"name": "steel", "E": 210000.0, "nu": 0.30, "Sy": None}


def corners(db=0.0, rb=4.85):
    """Right half of the post's outline (s >= 0): his crown R10, R300, R15, R0.6, then the straight side down to the back's round
    (radius rb, centre n -db). Returns the points and centres by name."""
    d = math.radians
    a = (10 * math.sin(d(2)), -5.15 + 10 * math.cos(d(2)))
    c3 = (a[0] - 300 * math.sin(d(2)), a[1] - 300 * math.cos(d(2)))
    b = (c3[0] + 300 * math.sin(d(4)), c3[1] + 300 * math.cos(d(4)))
    c15 = (b[0] - 15 * math.sin(d(4)), b[1] - 15 * math.cos(d(4)))
    e = (c15[0] + 15 * math.sin(d(5.938)), c15[1] + 15 * math.cos(d(5.938)))
    c06 = (e[0] - 0.6 * math.sin(d(5.938)), e[1] - 0.6 * math.cos(d(5.938)))
    v = (c06[0], c06[1] + db)
    th = math.atan2(v[1], v[0]) - math.acos((rb - 0.6) / math.hypot(*v))
    u = (math.cos(th), math.sin(th))
    return dict(a=a, b=b, e=e, f=(c06[0] + 0.6 * u[0], c06[1] + 0.6 * u[1]), g=(rb * u[0], -db + rb * u[1]), c3=c3, c15=c15, c06=c06)


def outline(occ, z, db, rb):
    q = corners(db, rb)
    P = {(k, s): occ.addPoint(s * v[0], v[1], z) for s in (1, -1) for k, v in q.items()}
    mid, n10 = occ.addPoint(0, -db, z), occ.addPoint(0, -5.15, z)
    arc, ln = occ.addCircleArc, occ.addLine
    r = [arc(P["a", 1], P["c3", 1], P["b", 1]), arc(P["b", 1], P["c15", 1], P["e", 1]), arc(P["e", 1], P["c06", 1], P["f", 1]), ln(P["f", 1], P["g", 1])]
    low = occ.addPoint(0, -db - rb, z)
    m = [arc(P["g", 1], mid, low), arc(low, mid, P["g", -1])]
    l = [ln(P["g", -1], P["f", -1]), arc(P["f", -1], P["c06", -1], P["e", -1]), arc(P["e", -1], P["c15", -1], P["b", -1]), arc(P["b", -1], P["c3", -1], P["a", -1])]
    return occ.addPlaneSurface([occ.addCurveLoop(r + m + l + [arc(P["a", -1], n10, P["a", 1])])])


def places(px, py, px2=None):
    return [(px, py), (-(px if px2 is None else px2), py)]


def seated(x, y, sl, off=0.0):
    """Centre of a post's hole that touches its pin (at x, y) on the pushed side, the hole sitting `off` to one side along s (at most sl)."""
    return x + off, y - math.sqrt(max(0.0, sl * sl - off * off))


def build(gmsh, kind="new", flat=True, db=0.0, rb=4.85, rf=2.6, dhole=6.0, cham=0.0, px=7.0, py=-5.7, pr=1.5, dep=None, swap=False, slack=0.0, pe=PIN_END, lead=0.0, fr=0.0, brk=0.0, pround=0.0, px2=None, slack2=None, off=0.0, off2=0.0):
    """db: the back's round moved this far away from the limb. cham: 45 degree break on the flange's pin holes, at the web.
    px, py, pr: the pins' places (s +-px, n py) and radius; dep: depth of the flange's holes from below (None: right through).
    slack: the post's holes this much bigger than the pins (radius), pushed up against them on the side that loads them.
    pe: the pins' end (z). lead: length of the 15 degree taper on that end (0: sharp cut end); the taper itself is left out of the contact.
    fr: radius of the blind hole's floor corner (0: sharp). brk: 45 degree break on the pin's end, out of the contact too. pround: the pin's end edge rounded to this radius instead, tangent to its side, in the contact. swap: the pins glued in the post and loose in the riser, to read the riser's hole in contact.
    px2, slack2: the second pin's own place (s -px2) and slack (None: like the first). off, off2: each hole of the post drawn this far along s from its pin, still touching it (a spacing error between post and riser)."""
    occ = gmsh.model.occ
    pins_at, r_hole = places(px, py, px2), pr - TIGHT
    slacks = [slack, slack if slack2 is None else slack2]
    holes_at = [seated(x, y, sl, o) for (x, y), sl, o in zip(pins_at, slacks, (off, off2))]

    def cyl(x, y, z0, z1, r):
        return (3, occ.addCylinder(x, y, z0, 0, 0, z1 - z0, r))
    if kind == "today":
        post = occ.importShapes(STEP)
        occ.affineTransform(post, [0, 1, 0, -AX[1], 1, 0, 0, -AX[0], 0, 0, 1, 20.244 - 23.4, 0, 0, 0, 1])
    else:
        body = [v for v in occ.extrude([(2, outline(occ, TOP - 1, db, rb))], 0, 0, END - TOP + 1) if v[0] == 3]
        fus, _ = occ.fuse(body, [cyl(0, 0, TOP - 1, TOP, 25)])
        occ.synchronize()
        root = []
        for _, c in gmsh.model.getEntities(1):
            b = gmsh.model.getBoundingBox(1, c)
            if abs(b[2] - TOP) < 1e-3 and abs(b[5] - TOP) < 1e-3 and max(map(abs, (b[0], b[1], b[3], b[4]))) < 16:
                root.append(c)
        fus = occ.fillet([v[1] for v in fus], root, [rf])
        post, _ = occ.intersect(fus, [cyl(0, 0, TOP - 1, END, 12.35)])
        post, _ = occ.fuse(post, [cyl(0, 0, WEB, TOP, 12.35)])
        drill = [cyl(x, y, 0, WEB + dep if dep else 20, r_hole + sl) for (x, y), sl in zip(holes_at, slacks)]
        if fr:
            occ.synchronize()
            rim = [[c for _, c in gmsh.model.getBoundary(gmsh.model.getBoundary([v], oriented=False), combined=False, oriented=False)
                    if gmsh.model.getBoundingBox(1, c)[2] > WEB + dep - 0.01] for v in drill]
            drill = [occ.fillet([v[1]], sorted(set(c)), [fr])[0] for v, c in zip(drill, rim)]
        cut = [cyl(0, 0, 0, END + 1, 2.55), cyl(0, 0, SEAT, END + 1, 4.425)] + drill
        if cham:
            cut += [(3, occ.addCone(x, y, WEB - 0.1, 0, 0, cham + 0.1, r_hole + sl + cham + 0.1, r_hole + sl)) for (x, y), sl in zip(holes_at, slacks)]
        if flat:                            # his flange cut flat towards the limb, its two corners R3
            slab = occ.addBox(-14, -14, WEB, 28, 14 + FLAT, END - WEB + 1)
            occ.synchronize()
            post, _ = occ.intersect(post, [(3, slab)])
        post, _ = occ.cut(post, cut)
    occ.translate(post, 0, 0, -PRESS)
    web = [cyl(0, 0, 0, WEB, 16)]
    web, _ = occ.cut(web, [cyl(0, 0, -1, 4, 5.0 if kind == "today" else dhole / 2)] + ([cyl(x, y, -1, 4, 1.55) for x, y in M3] if kind == "today" else []))
    if kind != "today":
        pins = [cyl(x, y, 0, pe - lead - brk, pr) for x, y in pins_at]
        if brk:
            pins = [occ.fuse([c], [(3, occ.addCone(x, y, pe - brk, 0, 0, brk, pr, pr - brk))])[0][0] for c, (x, y) in zip(pins, pins_at)]
        if pround:
            occ.synchronize()
            pins = [occ.fillet([c[1]], sorted({e for _, e in gmsh.model.getBoundary(gmsh.model.getBoundary([c], oriented=False), combined=False, oriented=False)
                                               if gmsh.model.getBoundingBox(1, e)[2] > pe - 0.01}), [pround])[0] for c in pins]
        if lead:
            pins = [occ.fuse([c], [(3, occ.addCone(x, y, pe - lead, 0, 0, lead, pr, pr - lead * math.tan(math.radians(15))))])[0][0] for c, (x, y) in zip(pins, pins_at)]
        if swap:
            hole = [cyl(x, y, -1, WEB, r_hole) for x, y in pins_at] + [(3, occ.addCone(x, y, WEB + 0.1, 0, 0, -cham - 0.1, r_hole + cham + 0.1, r_hole)) for x, y in pins_at if cham]
            occ.cut(web, hole)
            occ.synchronize()
            post = [v for v in gmsh.model.getEntities(3) if gmsh.model.getBoundingBox(*v)[5] > 20]
            post, _ = occ.cut(post, pins, removeTool=False)
            occ.fragment(post, pins)
        else:
            web, _ = occ.cut(web, pins, removeTool=False)
            occ.fragment(web, pins)              # glued in the web: one mesh across the joint
    occ.synchronize()


def sizes(kind, h, root, mouth, pins, pr, ring=0.0, cham=0.0, pe=PIN_END, swap=False, arc=False):
    out = [f"{2.2 * h}+0.4*Max(0,Max(z-3.2,Sqrt(x^2+y^2)-12.4))",           # the flange's seat stays coarse: every face pair there costs time
           f"{root}+0.5*Max(0,Max(Abs(z-{TOP + 1.3})-1.4,Abs(x)-8))"]
    if kind != "today":
        out += [f"{0.6 * h}+0.8*Max(0,Max(z-{TOP - 0.8},Sqrt((x-({x}))^2+(y-({y}))^2)-{pr + 0.1}))" for x, y in pins]
    if mouth:                               # the loaded hole's mouth, on the side that presses the pin
        x, y = pins[0]
        out.append(f"{mouth}+0.5*Max(0,Sqrt((x-{x})^2+(y-({y + pr}))^2+(z-{WEB + 0.3})^2)-1.0)")
    if ring:                                # both edges of the pin's contact in the loaded hole (chamfer's top, pin's end), all the way round the side that presses
        x, y = pins[0]
        away = f"y-({y})-0.8" if swap else f"{y}-0.8-y"                    # the web is pressed on the other side of the pin
        for z in ((WEB - cham,) if swap else (WEB + cham, pe)):
            fine = ring if z != pe else max(ring, 0.3)          # the pin's end never governs
            out.append(f"{fine}+0.7*Max(0,Sqrt((Sqrt((x-({x}))^2+(y-({y}))^2)-{pr})^2+(z-{z})^2)-{RING_R})+0.5*Max(0,{away})" + (f"+0.5*Max(0,x-({x})-0.5)" if arc else ""))
    return out


def case(kind, F, sc, clamp, h=1.0, root=0.6, m3=2000.0, mouth=0.0, ring=0.0, arc=False, wide=False, tip=0.0, spots=0.0, few=False, floor=0.0, span=30, end=0.0, plastic=False, peak=None, name=None, **geo):
    """F: push of one limb (N) at s = sc; clamp: the M5's force (N, whole screw). ring: element size at the loaded hole's contact edges (arc: only the quarter towards the M5 and a bit past it, where the peak sits; wide: fine balls all along the pressed side, for a loose hole; tip: element size of three balls at the pin's far end instead;
    spots: element size of balls at every place where the loose holes peak, mouth and far end; few: only the governing ones, 0 degrees at the mouth and the far end;
    floor: element size of balls along the rounded floor corner on the pressed side, 90 degrees +- span; end: the same on the wall where the pin's straight side ends, 78 to 102 degrees; the far end needs none of its own then).
    The mesher refuses sizes under a tenth of its global size (0.3 mm here) unless a `refine` ball asks for them: `mouth` under 0.3 never took effect."""
    pr = geo.get("pr", 1.5)
    grip = geo.get("pe", PIN_END) - geo.get("lead", 0.0) - geo.get("brk", 0.0) - geo.get("pround", 0.0)     # where the pin's straight side ends
    pins = places(geo.get("px", 7.0), geo.get("py", -5.7), geo.get("px2"))
    near = [[-13, -13, 0], [13, 13, 3]]
    con = [fe.contact({"plane": ["z", WEB], "tol": 0.01, "body": 0, "normal": [0, 0, -1], "box": near}, {"plane": ["z", WEB], "tol": 0.01, "body": 1, "normal": [0, 0, 1], "box": [[-16, -16, 0], [16, 16, 3]]}, 0.0, K)]
    load = {"box": [[sc - 1.3, 3.5, 9.4], [sc + 1.3, 5.2, 36.3]], "normal": [0, 1, 0], "body": 0, "tol": 0.01, "centroid": True}
    loads = [fe.force(load, [0, -F, 0]), fe.force({"plane": ["z", SEAT], "tol": 0.01, "body": 0, "normal": [0, 0, 1]}, [0, 0, -clamp])]
    fix = [fe.fix({"plane": ["z", 0.0], "tol": 0.001}, "z"), fe.fix({"cyl": [[0, 0, 0], [0, 0, 1], 16.0], "tol": 0.01, "body": 1}, "xy")]
    if kind == "today":
        for x, y in M3:
            loads.append(fe.force({"plane": ["z", TOP], "tol": 0.01, "body": 0, "normal": [0, 0, 1], "box": [[x - 3.0, y - 3.0, 6], [x + 3.0, y + 3.0, 7]], "centroid": True}, [0, 0, -m3]))
        fix.append(fe.fix([{"cyl": [[x, y, 0], [0, 0, 1], 1.55], "tol": 0.005, "body": 0, "box": [[x - 2, y - 2, 2], [x + 2, y + 2, 4.5]]} for x, y in M3], "xy"))
    else:
        for i, (x, y) in enumerate(pins):
            b = [[x - pr - 0.5, y - pr - 0.5, WEB - 0.01], [x + pr + 0.5, y + pr + 0.5, geo.get("pe", PIN_END) - geo.get("brk", 0.0) + 0.02]]
            if geo.get("swap"):
                b = [[x - pr - 0.5, y - pr - 0.5, -0.1], [x + pr + 0.5, y + pr + 0.5, WEB + 0.01]]
                con.append(fe.contact({"cyl": [[x, y, 0], [0, 0, 1], pr - TIGHT], "tol": 0.003, "body": 1, "box": b}, {"cyl": [[x, y, 0], [0, 0, 1], pr], "tol": 0.003, "body": 2 + i, "box": b}, 0.0, K))
                continue
            sl = geo.get("slack", 0.0) if i == 0 or geo.get("slack2") is None else geo["slack2"]
            hx, hy = seated(x, y, sl, geo.get("off2" if i else "off", 0.0))
            if geo.get("pround"):               # the wall down to where the floor's round starts, against the pin's side and its rounded edge
                top = WEB + geo["dep"] - geo.get("fr", 0.0) + 0.01
                con.append(fe.contact({"cyl": [[hx, hy, 0], [0, 0, 1], pr - TIGHT + sl], "tol": 0.003, "body": 0, "box": [b[0], [*b[1][:2], top]]},
                                      {"body": 2 + i, "box": [b[0], [*b[1][:2], geo.get("pe", PIN_END) - 0.01]]}, 0.0, K))
                continue
            con.append(fe.contact({"cyl": [[hx, hy, 0], [0, 0, 1], pr - TIGHT + sl], "tol": 0.003, "body": 0, "box": b}, {"cyl": [[x, y, 0], [0, 0, 1], pr], "tol": 0.003, "body": 2 + i, "box": b}, 0.0, K))
    soft = {**AL6061, "name": "6061-T6 ep", "plastic": [[276.0, 0.0], [310.0, 0.08]]} if plastic else AL6061      # curve assumed
    mats = [soft, AL7075] + ([] if kind == "today" else [STEEL, STEEL])
    cham, swap = geo.get("cham", 0.0), geo.get("swap", False)
    extra = {"refine": [{"at": [pins[0][0] - 0.86 * pr, pins[0][1] + (-0.5 if swap else 0.5) * pr, WEB + (-cham if swap else cham)], "r": 0.3, "h": ring}]} if ring else {}
    if ring and wide:                       # loose hole: the contact narrows and its peak can move, so balls along the whole pressed arc (60 to 165 degrees)
        extra["refine"] = [{"at": [pins[0][0] + pr * math.cos(math.radians(a)), pins[0][1] + pr * math.sin(math.radians(a)), WEB + cham], "r": 0.35, "h": ring} for a in range(60, 166, 15)]
    if ring and tip:                        # where the loose hole peaks (e97c2e78): near the pin's far end on the pressed side
        at = [(a, grip - 0.2) for a in (75, 90, 105)]
        extra["refine"] = [{"at": [pins[0][0] + pr * math.cos(math.radians(a)), pins[0][1] + pr * math.sin(math.radians(a)), z], "r": 0.35, "h": tip} for a, z in at]
    if ring and spots:                      # read off b8d9f21d, e97c2e78, 8e6428b2: the mouth at 0, 150 and 180 degrees, the far end at 90
        far = grip - 0.1
        extra["refine"] = [{"at": [pins[0][0] + pr * math.cos(math.radians(a)), pins[0][1] + pr * math.sin(math.radians(a)), z], "r": 0.4, "h": spots}
                           for a, z in ((0, WEB + cham), (150, WEB + cham), (180, WEB + cham), (82, far), (98, far)) if (not few or a < 120) and not (floor and z == far)]
    if floor:
        a0, rs, m = geo["fr"] * (1 - math.sqrt(0.5)), pr - TIGHT + geo.get("slack", 0.0), extra.setdefault("refine", [])
        m += [{"at": [pins[0][0] + (rs - a0) * math.cos(math.radians(a)), pins[0][1] - geo.get("slack", 0.0) + (rs - a0) * math.sin(math.radians(a)), WEB + geo["dep"] - a0], "r": 0.25, "h": floor} for a in range(90 - int(span), 91 + int(span), 12 if span >= 12 else 6)]
    if end:
        extra.setdefault("refine", []).extend({"at": [pins[0][0] + pr * math.cos(math.radians(a)), pins[0][1] + pr * math.sin(math.radians(a)), grip], "r": 0.3, "h": end} for a in (78, 90, 102))
    return dict(name=name or f"retflat_{kind}", geometry={"py": "docs.retainer_flat.post:build", "args": {"kind": kind, **geo}, "cache_tag": "g1"}, material=mats,
                h=3.0 * h, fields=sizes(kind, h, root, mouth, pins, pr, ring, cham, grip, swap, arc), curvature=8, high_order_optimize=0, fix=fix, contacts=con, loads=loads, first_inc=0.5, converge=False, straighten_bad=True,
                peak_in=peak or {"box": [[-12, -12, TOP + 0.05], [12, 9, 14]]}, **extra)
