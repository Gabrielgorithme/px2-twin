"""HOLDER-SHARE: the proposed holder `t1r2e` (docs/dryfire/holder/variants.py) with its three screws drilled together, or with stock dowels.

Everything not named here (bodies, contact, friction, preload, loads, axes) is docs/dryfire/holder/model.py, unchanged.
Dowels: ISO 8734 4 m6 x 10 between the screws (s -37.25, -48.75), one metal with the riser below the joint, drilled and reamed through
holder and riser together. In the holder 0.01 mm loose (radius); 0.3 mm chamfer on both mouths at the joint; an open pocket O5 x 1.1 above, so
no razor edge is left against the counterbores (O7.5 at 5.75 mm). The three screws then only clamp: holder holes O4.3, screws centred.
Labels: geometry from the CAD export, loads simulated, friction, preload, fits and yield curves assumed, results simulated.
"""
from __future__ import annotations

import numpy as np

from docs.dryfire.holder import model as M
from docs.dryfire.holder import variants as V
from tools import fe

DOWELS = {"dowel front": -37.25, "dowel rear": -48.75}
TOP, END, FLOOR = 7.3, -2.7, 7.4                # dowel's ends; FLOOR: bottom of the pocket, 0.1 below the seats (no 1 um step in the mesh)
KINDS = {"dowels": dict(d=4.0, shift=0.0, ch=0.3, pocket=True), "d4s": dict(d=4.0, shift=-0.5, ch=0.1, pocket=False),
         "d3": dict(d=3.0, shift=0.0, ch=0.1, pocket=False),
         "d4t": dict(d=4.0, shift=-0.5, ch=0.1, pocket=False, clear=2.05),
         "m5": dict(d=5.0, at=-43.0, ch=0.1, pocket=False, clear=2.05), "m6": dict(d=6.0, at=-43.0, ch=0.1, pocket=False, clear=2.05),
         "m8": dict(d=8.0, at=-43.0, ch=0.1, pocket=False, clear=2.05), "m8c": dict(d=8.0, at=-43.0, ch=0.1, pocket=False, clear=2.05, rim=0.3),
         "m8l": dict(d=8.0, at=-43.0, ch=0.1, pocket=False, clear=2.15, rim=0.2)}
# d: dowel diameter; shift: place along the limb from mid-way between screws; ch: chamfer of both mouths; pocket: the O5 pocket above;
# clear: radius of the screws' holes; at: ONE dowel there INSTEAD of the middle screw, whose hole and counterbore are gone
# rim: chamfer on the screw holes' edge under the heads (0.3 on O4.1, 0.2 on O4.3 -> O4.7, which also clears the fillet a stock M4 head has there); meshed at 0.6 x hw, or at case(rim=)
R_D, R_DH, CH, POCKET, MID, RIM = 2.0, 2.01, 0.3, True, False, 0.0    # set by use()
R_CLEAR = 2.15                                  # holder's screw holes beside dowels (O4.3, ISO 273 fine)
SHAPE = dict(r_out=2.0, thick=1.0, front=1.0)


def use(kind):
    global R_D, R_DH, CH, POCKET, MID, R_CLEAR, TOP, END, RIM
    k = KINDS[kind]
    R_CLEAR, MID = k.get("clear", 2.15), "at" in k
    M.R_HOLE, RIM = R_CLEAR, k.get("rim", 0.0)
    R_D, R_DH, CH, POCKET = k["d"] / 2, k["d"] / 2 + 0.01, k["ch"], k["pocket"]
    DOWELS.clear()
    if MID:
        DOWELS["dowel middle"], TOP, END = k["at"], 8.0, -3.0
        M.SCREWS.pop("middle", None)
        M.SEATS.pop("middle", None)
    else:
        DOWELS.update({"dowel front": -37.25 + k["shift"], "dowel rear": -48.75 + k["shift"]})


def build(gmsh, gaps, dgaps, kind="dowels"):
    """dgaps: play left at each dowel when the load starts (0 = touching, 0.01 centred, 0.02 touching on the far side)."""
    use(kind)
    occ = gmsh.model.occ
    V.build_round(gmsh, gaps, **SHAPE)
    vols = sorted(gmsh.model.getEntities(3), key=lambda v: -occ.getMass(*v))
    span = lambda v: occ.getBoundingBox(*v)  # noqa: E731
    hold = [v for v in vols if span(v)[5] > 20]
    ris = [v for v in vols if v not in hold and span(v)[3] - span(v)[0] > 20]
    assert len(hold) == len(ris) == 1
    bars = [v for v in vols if v not in hold and v not in ris and span(v)[3] - span(v)[0] < 10]
    cyl = lambda x, y, h, r: (3, occ.addCylinder(x, y, 0, 0, h, 0, r))  # noqa: E731
    J = M.JOINT
    tools = [cyl(x, 3.0, 4.55, R_CLEAR) for n, x in M.SCREWS.items() if n != "rear" and R_CLEAR > 2.051]        # the rear one is drawn at R_CLEAR already
    tools.append((3, occ.addBox(-75, 8.49, -2, 70, 6, 45)))      # skims 0.01 mm: one flat outer face, no 1e-5 step where V.build_round joins its two parts
    if RIM:
        tools += [(3, occ.addCone(x, M.SEATS[n] - RIM - 0.2, 0, 0, RIM + 0.4, 0, R_CLEAR - 0.2, R_CLEAR + RIM + 0.2)) for n, x in M.SCREWS.items()]
    if MID:
        hold, _ = occ.fuse(hold, occ.intersect([cyl(DOWELS["dowel middle"], 7.45, 1.2, 3.8)], [(3, occ.addBox(-50, 7, 0, 14, 3, 9))])[0])
    for x in DOWELS.values():
        tools += [cyl(x, 3.0, 7.0, R_DH)] + ([cyl(x, FLOOR, 3.0, 2.5)] if POCKET else []) + [(3, occ.addCone(x, J - 0.2, 0, 0, CH + 0.2, 0, R_DH + CH + 0.2, R_DH))]
    hold, _ = occ.cut(hold, tools)
    pins = []
    for x, g in zip(DOWELS.values(), dgaps):
        cx = x + (R_DH - R_D) - g
        ris, _ = occ.cut(ris, [(3, occ.addCone(cx, J - CH, 0, 0, CH + 0.2, 0, R_D, R_D + CH + 0.2))])
        pins += occ.intersect([cyl(cx, END, TOP - END, R_D)], [(3, occ.addBox(cx - 9, END - 1, 0, 18, 14, 9))])[0]
    ris, _ = occ.cut(ris, pins, removeTool=False)
    occ.fragment(ris, pins + bars)
    occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == (9 if MID else 13), len(gmsh.model.getEntities(3))


_order = M.order


def order(mesh, holder_first=True):
    """M.order for the three screws alone; with dowels, the dowels come last."""
    first = 2 + 3 * len(M.SCREWS)
    if mesh.n_bodies == 11:
        return _order(mesh)
    lab = []
    for b in range(mesh.n_bodies):
        n = mesh.nodes[np.unique(mesh.tets[mesh.body == b])]
        lo, hi = n.min(0), n.max(0)
        x, wide = 0.5 * (lo[0] + hi[0]), hi[0] - lo[0]
        near = [abs(x - d) for d in DOWELS.values()]
        if hi[2] > 20:
            lab.append(0)
        elif wide > 20:
            lab.append(1)
        elif min(near) < 1:
            lab.append(first + int(np.argmin(near)))
        else:
            i = int(np.argmin([abs(x - v) for v in M.SCREWS.values()]))
            lab.append(2 + 3 * i + (1 if lo[1] > 6 else 0 if lo[1] > 3 else 2))
    assert sorted(lab) == list(range(first + len(DOWELS))), lab
    lab = np.array(lab)
    mesh.body = lab[mesh.body]
    if hasattr(mesh, "bf_body"):
        mesh.bf_body = lab[mesh.bf_body]
    return mesh


M.order = order                                  # M.solve looks it up by name


def case(kind, gaps, mu, axial, rear, hw, name, light=False, rim=None, screw=None):
    """light: a mesh of about 23 k nodes for the first look; the slot corners and the edge behind the rear screw are then coarse too.
    kind "screws": gaps = play left at the front, middle, rear screw. Dowel kinds (KINDS): gaps = play left at the front, rear dowel (over 0.02 = that dowel absent)."""
    v = V.VARIANTS["t1r2e"]
    v["prepare"]()
    if kind == "screws":
        M.R_HOLE = 2.05
        return v["apply"](M.case(gaps, mu, axial, rear, h=3.0, hw=hw, hb=0.9 if light else 0.26, only=True, name=name), gaps, mu), gaps
    use(kind)
    centred = screw or (R_CLEAR - M.R_SHANK,) * len(M.SCREWS)     # screw: play left at each screw beside the dowel, instead of centred
    c = M.case(centred, mu, axial, rear, h=3.0, hw=1.8 if light else 0.9, hb=0.9 if light else 0.26, only=True, name=name)
    c["geometry"] = {"py": "docs.dryfire.holder_share.model:build", "args": {"gaps": list(centred), "dgaps": [g if g <= 0.02 else 0.01 for g in gaps], "kind": kind}}
    for i, (x, g) in enumerate(zip(DOWELS.values(), gaps)):
        if g > 2 * (R_DH - R_D) + 1e-6:                 # more play than the fit has: this dowel is left out (not touching), the other one carries alone
            continue
        c["contacts"].append(fe.contact({"cyl": [[x, 0, 0], [0, 1, 0], R_DH], "tol": 0.004, "body": 0, "box": [[x - 5, 4.05, -0.1], [x + 5, 8.6, 5]]},
                                        {"cyl": [[x + R_DH - R_D - g, 0, 0], [0, 1, 0], R_D], "tol": 0.004, "body": 2 + 3 * len(M.SCREWS) + i, "box": [[x - 5, 3.9, -0.1], [x + 5, 8.6, 5]]}, mu, M.K))
        c["fields"].append(f"{hw}+{0.6 if light else 0.35}*Max(0,Max(Sqrt((x-({x}))^2+z^2)-{R_D + (0.1 if light else 0.5)},Max(3.4-y,y-{TOP + 0.3})))")
    if RIM and (rim or not light):
        c["fields"] += [f"{rim or 0.6 * hw}+{0.6 if light else 0.4}*Max(0,Sqrt((Sqrt((x-({x}))^2+z^2)-{R_CLEAR + RIM / 2})^2+(y-({M.SEATS[n] - RIM / 2}))^2)-0.35)" for n, x in M.SCREWS.items()]
    return c, centred
