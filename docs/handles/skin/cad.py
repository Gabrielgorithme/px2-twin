"""For the CAD task: the skin as a solid cutting tool and as a sheet, in each part's own axes, and a trial of docs/handles/skin/CAD.md outside SolidWorks: the changed region drawn from the sizes in CAD.md, cut with the tool, to compare with the target solids.
cad.py HandleStock|HandleCheekLeft|HandleCheekRight|HandleBowPiece OUT -> docs/handles/skin/cad/{Tool,Sheet}_<part>.step, OUT/<part>.step (frame B)
Needs build123d (PYTHONPATH=scratch/ocp), scratch/rear/step (today). Simulated geometry."""
import sys
from pathlib import Path
sys.path.insert(0, "docs/handles/skin")
name, out = sys.argv[1], Path(sys.argv[2])
sys.argv = ["x"]
import build as B
import build123d as b
import numpy as np
import shapes as S
from nanocct.BRepBuilderAPI import BRepBuilderAPI_MakeSolid, BRepBuilderAPI_Sewing
from nanocct.BRepPrimAPI import BRepPrimAPI_MakePrism
from nanocct.STEPControl import STEPControl_AsIs, STEPControl_Writer
import nanocct.TopoDS as TopoDS
from nanocct.gp import gp_Vec

Y0, V = S.Y0, b.Vector
M = B.Master("docs/handles/skin/master.json")
STOCK = b.Location(b.Plane(origin=(-255.887, 10.5, 23.0), x_dir=(0, 1, 0), z_dir=(0, 0, 1)))      # HandleStock's own axes: its x = half-width side - 10.5, its y = -255.887 - x
at = STOCK if name == "HandleStock" else S.loc(name + "-1")


def skin():
    """turn and master in one sheet, left side, frame B, and the solid outside it (45 deep)"""
    X = np.linspace(B.XA, B.XB, 45)
    t = [M.soft_turn(x, B.SIDE_Y, M.soft) for x in X]
    f = [B.face([k for k, _ in t]), B.face([M.below(x, q) for x, (_, q) in zip(X, t)])]
    s = BRepBuilderAPI_Sewing(1e-3)
    for k in f:
        s.Add(k.wrapped)
    s.Perform()
    down = gp_Vec(0, 3.6, -45)                                       # nearly straight down, so that nothing is left standing under the skin's hidden low end
    T = [b.Solid(TopoDS.Solid(BRepPrimAPI_MakePrism(k.wrapped, down).Shape())) for k in f]
    # a strip of the flat side, 2 high, above the turn: without it SolidWorks finds the seam between side and turn by itself, they only touch there, and leaves a sliver 0.07 wide that no bevel passes; only the bow piece needs it (HANDLE-SKIN-CAD)
    e = min(f[0].edges(), key=lambda q: max(abs((q @ k).Y - B.SIDE_Y) for k in (0, .3, .6, 1)))
    p, q, u = e @ 0, e @ 1, b.Vector(0, 0, 2)
    L = b.Edge.make_line
    sheet = b.Shape.cast(s.SewedShape())
    if name != "HandleBowPiece":
        return sheet, T[0].fuse(T[1])
    side = b.Face(b.Wire([e, L(q, q + u), L(q + u, p + u), L(p + u, p)]))
    s = BRepBuilderAPI_Sewing(1e-3)                                  # the whole skin of the tool sewn from its faces: a fuse of bodies that only touch along the seam fails
    for k in (*f, side):
        s.Add(k.wrapped)
    s.Perform()
    shell = b.Shape.cast(s.SewedShape())
    once = [k for k in shell.edges() if sum(k.wrapped.IsSame(w.wrapped) for g in shell.faces() for w in g.edges()) == 1]
    s = BRepBuilderAPI_Sewing(1e-3)
    for k in [*shell.faces(), *shell.moved(b.Location((0, 3.6, -45))).faces()] + [b.Shape.cast(BRepPrimAPI_MakePrism(k.wrapped, down).Shape()) for k in once]:
        s.Add(k.wrapped)
    s.Perform()
    w = b.Shape.cast(s.SewedShape())
    print("   sewn", type(w).__name__, len(shell.faces()), "faces in the skin,", len(once), "walls, free edges", s.NbFreeEdges(), "shells", len(w.shells()))
    t = b.Solid(BRepBuilderAPI_MakeSolid(w.shells()[0].wrapped).Solid())
    return sheet, t if t.volume > 0 else b.Solid(TopoDS.Solid(t.wrapped.Reversed()))


def drawn(sheet, tool):
    """the part as CAD.md says, left side (mirrored at the end for the right), frame B"""
    if name.startswith("HandleCheek"):
        s = 1 if name.endswith("Left") else -1
        p = B.mir(b.import_step(f"scratch/rear/step/{name}.step").solids()[0].moved(at), s)
        # outline as read from today's part, in its own x, z (frame B: -300, -3)
        L, A = b.Edge.make_line, b.Edge.make_three_point_arc
        y = 17.1
        q = lambda x, z: V(x - 300, y, z - 3)

        def arc(c, p0, p1):
            a0, a1 = (np.arctan2(k[1] - c[1], k[0] - c[0]) for k in (p0, p1))
            a1 = a0 + (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
            r, m = np.hypot(p0[0] - c[0], p0[1] - c[1]), (a0 + a1) / 2
            return A(q(*p0), q(c[0] + r * np.cos(m), c[1] + r * np.sin(m)), q(*p1))
        F, R1, R2 = np.array([-31.05, -6.05]), 51.2, 2.3
        bb = np.array([F[0] + np.sqrt(R1 ** 2 - F[1] ** 2), 0])
        ta = np.radians(5.5)                                         # top edge: through (-9.5, 17.55), 5.5 degrees up to the front
        top, n = np.array([-9.4, 17.55]), np.array([-np.sin(ta), np.cos(ta)])
        k = [top - R2 * n + w * np.array([np.cos(ta), np.sin(ta)]) for w in np.linspace(0, 40, 40001)]
        K = min(k, key=lambda v: abs(np.hypot(*(v - F)) - (R1 - R2)))
        c, e = F + R1 * (K - F) / np.hypot(*(K - F)), K + R2 * n
        a = np.array([top[0] - top[1] / np.tan(np.radians(66.8)), 0])
        w = b.Wire([L(q(*a), q(*bb)), arc(F, bb, c), arc(K, c, e), L(q(*e), q(*top)), L(q(*top), q(*a))])
        blk = b.Solid.extrude(b.Face(w), V(0, 6.4, 0))
        cs, rs = np.array([16.316, 6.5]), 2.2                        # the step's front end turns down in an R2.2
        pts = [(-30, 8.7)] + [(cs[0] + rs * np.sin(k), cs[1] + rs * np.cos(k)) for k in np.linspace(0, np.pi / 2, 40)] + [(40, 6.5), (40, 30), (-30, 30)]
        step = S.prism_xz([(x - 300, z - 3) for x, z in pts], 17.0, 20.0)
        blk = B.one(blk - step)
        cove = B.corner_round(-2, -299.0) & b.Solid.extrude(b.Face(w), V(0, 6.4, 0))
        blk = B.one(blk + (cove.solids()[0] if cove.solids() else cove))
        return B.mir(B.one(blk.cut(tool)), s)
    if name == "HandleStock":                                        # shown on HandleLeft, which is its copy plus holes: the block behind without Cut_RearFlow, Cut_Roll as it is
        t = b.import_step("docs/handles/skin/step/HandleLeft.step").solids()[0]                        # the target; here only: does the tool leave one clean piece of each block, and nothing of the target outside it
        for n, k in (("strip", S.prism_xz([(B.back(-3), -3), (B.back(5.6), 5.6), (-292, 5.6), (-292, -3)], 10.5, 17.1)), ("front", S.prism_xz([(-283.5, -3), (-283.5, 2.2), (-268.8, 2.2), (-268.8, -3)], 18.0, B.SIDE_Y))):
            c = k.cut(tool).solids()
            o = [v - t for v in c]
            print("  ", n, "block", round(k.volume, 1), "-> pieces", [round(v.volume, 2) for v in c], "of it not in the target", [round(sum(w.volume for w in v.solids()), 3) for v in o if v])
        return t
    # bow piece: the left end alone, without bevel, foot round and screw pockets, which stay his features
    y = 23.55
    g = lambda h, z: V(*S.P(0, z, h))
    a, e, bt, m = g(19.4, 7.1), g(y, 0), g(y, 5.1), None
    P0, P1, P2, r = np.array([19.4, 7.1]), np.array([y, 5.1]), np.array([y, 0.0]), .3
    w = r / (1 - r)                                              # conic by its bulge: rational quadratic
    k = [((1 - t) ** 2 * P0 + 2 * t * (1 - t) * w * P1 + t * t * P2) / ((1 - t) ** 2 + 2 * t * (1 - t) * w + t * t) for t in np.linspace(0, 1, 41)]
    sp = b.Edge.make_spline([g(*v) for v in k], tangents=[g(1, 0) - g(0, 0), g(0, -1) - g(0, 0)])
    c = [e, g(y, -18), g(9.2, -18), g(9.2, 7.1), a]
    end = b.Solid.extrude(b.Face(b.Wire([sp] + [b.Edge.make_line(i, j) for i, j in zip(c, c[1:])])), V(S.N[0] * 10, 0, S.N[1] * 10))
    return B.one(end.cut(tool))


if __name__ == "__main__":
    sheet, tool = skin()
    Path("docs/handles/skin/cad").mkdir(exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    side = -1 if name in ("HandleCheekRight", "HandleBowPiece") else 1  # bow piece: its +y side is frame B's right
    for k, v in (("Tool", tool), ("Sheet", sheet)):
        v = B.mir(v, side).moved(at.inverse())
        if k == "Tool":                                              # one bare solid: with the exporter's product tree SolidWorks opens it as an assembly
            w = STEPControl_Writer()
            w.Transfer(v.solids()[0].wrapped, STEPControl_AsIs)
            w.Write(f"docs/handles/skin/cad/{k}_{name}.step")
        else:
            b.export_step(v, f"docs/handles/skin/cad/{k}_{name}.step")
        bb = v.bounding_box()
        print(k, name, "valid", v.is_valid, "faces", len(v.faces()), "own axes", [round(c, 2) for c in (*bb.min, *bb.max)])
    p = drawn(sheet, tool)
    print(name, "drawn: valid", p.is_valid, "mm3", round(p.volume, 1), "faces", len(p.faces()), flush=True)
    b.export_step(p, str(out / f"{name}.step"))
