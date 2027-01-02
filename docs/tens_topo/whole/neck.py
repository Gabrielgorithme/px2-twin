"""BAR-NECK: the approved cable bar with its neck drawn as one shape: where the mount meets the arms there is one underside, one outline and one pair of edge breaks. Frame B, mm.

    python -m docs.tens_topo.whole.neck [key=value ...]     -> result/Tensioner_neck.step (his part's frame), result/neck_frame_B.step; out=<name> for a trial in scratch/neck

The arms are not drawn again: their two height surfaces and their outline are read out of the approved solid (SRC) and keep every control point ahead of the neck.
In the neck the surfaces themselves are redrawn, nothing is added to or cut from the finished solid:
  underside   across the middle the mount's side view: flat, round, ramp, round, arm flat (LINE); it goes over into the arm's sweep as the calmest surface between the two (least change of curvature)
  outline     the mount's own R8 side runs on and goes over into the arm's round with the same direction and curvature at both ends
  edge breaks the mount's bevels run on along the outline and turn into the arm's rounds
Mount and arms meet at `joint`, where both have the same height, direction and bevels."""
from __future__ import annotations

import sys

import gmsh
import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import smooth as Sm
from docs.tens_topo import tip as T

SRC = B.HERE / "result/flare_frame_B.step"
TRIAL = B.G.REPO / "scratch/neck"
# flat, top: heights; x0: where the first round leaves the mount's flat; r1, a, r2: first round, ramp's angle in degrees, second round
LINE = dict(flat=13.5, top=17.9, x0=-226.81, r1=3.5, a=42.0, r2=12.0)
SIDE = dict(x=-225.687, y=17.5, r=8.0)                            # the mount's side, the handle nose's round (+y hand)
# joint: mount behind, neck ahead; core_x, core_y: the side view holds behind and between these (half width, from x -217 to -214 down to 7.5, where the arms' underside begins to rise); out_x, out_y: the arm is as approved ahead of and outside these; end: where the outline is the arm's again, left and right hand (the approved right hand has a flat and an R7.4 there, so its curve runs further; on the left, ending at -216.5 made R10.9 into R9.7 where the corner carries most: u 0.95 with frequencies 3 % off)
# pull: how hard the underside is asked to lie as low as the arm's sweep or the side view, whichever is lower, between the two: metal at the corner that carries most
# top: bevel as (in from the side, height)
# turn: mm of outline over which they become the arm's round; flare: knob holes' hidden round as radius, from the top (KNOB-ON-FLARE names them)
NECK = dict(joint=-224.5, core_x=-221.5, core_y=9.5, out_x=-212.5, out_y=17.0, end=(-218.0, -216.5), pull=5.0, top=(1.0, 1.0), turn=8.0, fine=4, flare=(10.0, 3.5), out="")


# the mount's own low bevel, read on the solid: way along the side from x -224.5, in from the side, height over the side view. It is still growing at the joint and runs on ahead of it; behind -0.1 only a smooth lead-in, cut away
LOW = np.array([(-1.0, 0.870, 0.400), (-0.5, 0.932, 0.550), (-0.2, 0.970, 0.637), (-0.1, 0.985, 0.664), (0.0, 0.998, 0.684), (0.1, 1.001, 0.695), (0.2, 1.004, 0.703), (0.3, 1.006, 0.7095),
                (0.5, 1.011, 0.715), (1.0, 1.020, 0.717), (1.5, 1.022, 0.716), (60.0, 1.022, 0.716)])


def side_view(x, g=LINE):
    """Height of the mount's underside along the bar, and the corners of its pieces."""
    a = np.radians(g["a"])
    x1, z1 = g["x0"] + g["r1"] * np.sin(a), g["flat"] + g["r1"] * (1 - np.cos(a))
    run = (g["top"] - z1 - g["r2"] * (1 - np.cos(a))) / np.sin(a)      # the ramp's length
    x2, z2 = x1 + run * np.cos(a), z1 + run * np.sin(a)
    x3 = x2 + g["r2"] * np.sin(a)
    x = np.asarray(x, float)
    z = np.select([x < g["x0"], x < x1, x < x2, x < x3], [np.full(x.shape, g["flat"]), g["flat"] + g["r1"] - np.sqrt(np.maximum(g["r1"] ** 2 - (x - g["x0"]) ** 2, 0)),
                  z1 + (x - x1) * np.tan(a), g["top"] - g["r2"] + np.sqrt(np.maximum(g["r2"] ** 2 - (x - x3) ** 2, 0))], g["top"])
    return z, dict(ramp=round(float(run), 3), corners=[[round(float(v), 3) for v in p] for p in ((g["x0"], g["flat"]), (x1, z1), (x2, z2), (x3, g["top"]))])


def source():
    """Height surfaces (knots, control heights) and outline strips (points on the outline by Bezier section) of the approved solid."""
    Sm.ocp()
    from nanocct import TopoDS
    from nanocct.BRep import BRep_Tool
    from nanocct.STEPControl import STEPControl_Reader
    from nanocct.TopAbs import TopAbs_ShapeEnum
    from nanocct.TopExp import TopExp_Explorer
    r = STEPControl_Reader()
    r.ReadFile(str(SRC)), r.TransferRoots()
    x, sheets, strips = TopExp_Explorer(r.OneShape(), TopAbs_ShapeEnum.TopAbs_FACE), [], {}
    at = lambda p: (p.X(), p.Y(), p.Z())  # noqa: E731
    bez = np.linalg.inv(np.array([[1, 0, 0, 0], [8 / 27, 12 / 27, 6 / 27, 1 / 27], [1 / 27, 6 / 27, 12 / 27, 8 / 27], [0, 0, 0, 1]]))
    while x.More():
        s = BRep_Tool.Surface_s(TopoDS.Face(x.Current()))
        x.Next()
        if "BSpline" not in type(s).__name__ or s.NbUPoles() < 90:
            continue
        k = lambda n, K, M: np.repeat([K(j) for j in range(1, n + 1)], [M(j) for j in range(1, n + 1)])  # noqa: E731
        if s.NbVPoles() > 90:
            P = np.array([[at(s.Pole(i, j)) for j in range(1, s.NbVPoles() + 1)] for i in range(1, s.NbUPoles() + 1)])
            sheets.append(dict(tx=k(s.NbUKnots(), s.UKnot, s.UMultiplicity), ty=k(s.NbVKnots(), s.VKnot, s.VMultiplicity), C=P[..., 2], G=P[..., :2]))
        else:
            t = [s.UKnot(j) for j in range(1, s.NbUKnots() + 1)]
            n = s.NbVPoles()
            P = np.array([[at(s.Value(a, b)) for b in np.linspace(0, 1, n)] for a in t])
            P = P if n == 2 else np.einsum("ij,njk->nik", bez, P)
            kind = "wall" if n == 2 else "hi" if P[:, 0, 2].mean() > P[:, 3, 2].mean() else "lo"
            strips.setdefault(len(t), {})[kind] = P
    lo, hi = sorted(sheets, key=lambda s: np.median(s["C"]))
    return dict(lo=lo, hi=hi), [strips[n] for n in sorted(strips, reverse=True)]


def refined(s, g, corners):
    """The same surface with its knots `fine` times closer in the neck, and double knots where a round of the side view ends: curvature may jump there, direction not."""
    from scipy.interpolate import BSpline
    f = BSpline(s["tx"], s["C"], 3)
    for v in corners:
        f = f.insert_knot(v, m=2)
    s = dict(s, tx=f.t, C=f.c[:len(f.t) - 4])
    for ax, (a, b), k in ((0, (g["joint"] - 4, g["out_x"] + 1.5), "tx"), (1, (-g["out_y"] - 2, g["out_y"] + 2), "ty")):
        C = np.moveaxis(s["C"], ax, 0)
        f = BSpline(s[k], C, 3)
        u = np.unique(s[k])
        for p, q in zip(u[:-1], u[1:]):
            if q > a and p < b:
                for v in np.linspace(p, q, g["fine"] + 1)[1:-1]:
                    f = f.insert_knot(v)
        s = dict(s, **{k: f.t, "C": np.moveaxis(f.c[:len(f.t) - 4], 0, ax)})
    m = [np.array([t[i + 1:i + 4].mean() for i in range(len(t) - 4)]) for t in (s["tx"], s["ty"])]
    return dict(s, G=np.stack(np.meshgrid(*m, indexing="ij"), -1))


def calm(s, line, pull, g, edge, corners, deep=False):
    """Control heights in the neck set anew: `line(x)` in the core, the arm's own ahead and outside, the least change of curvature between; `pull`: weight of the old surface there, with `deep` of the lower of the two; `edge`: the outline, half width over x: 1 mm outside it nothing is asked."""
    import scipy.sparse as sp
    from scipy.interpolate import BSpline
    from scipy.sparse.linalg import spsolve
    s = refined(s, g, corners)
    x, y = np.arange(g["joint"] - 1.2, g["out_x"] + 0.8, 0.12), np.arange(-g["out_y"] - 1, g["out_y"] + 1, 0.15)
    X, Y = (v.ravel() for v in np.meshgrid(x, y, indexing="ij"))
    A = Sm.row_kron(BSpline.design_matrix(X, s["tx"], 3).tocsr(), BSpline.design_matrix(Y, s["ty"], 3).tocsr())
    old, y_ = A @ s["C"].ravel(), abs(Y - B.YM)
    metal = y_ < edge(X) + 1.0
    core = metal & (X < g["out_x"]) & ((X < g["core_x"]) | (y_ < np.interp(X, [-217, -214], [g["core_y"], 7.5])))
    arm = metal & ((X > g["out_x"]) | (y_ > g["out_y"])) & ~core
    w = np.where(core, 1e7, np.where(arm, 1e4, pull(X, y_) * metal))
    t = np.clip((-216.0 - X) / 2.5, 0, 1) * deep                # at the corner only: further on the arm keeps its relief over the outer plates
    z = np.where(core, line(X), np.where(arm, old, old + t * (np.minimum(old, line(X)) - old)))
    G = s["G"]
    free = ((G[..., 0] < g["out_x"] + 0.1) & (G[..., 0] > g["joint"] - 3.5) & ((abs(G[..., 1] - B.YM) < g["out_y"] + 0.1) | (abs(G[..., 1] - B.YM) > edge(G[..., 0]) + 2.5))).ravel()

    def D(t, k):
        d, m = np.unique(t), np.array([t[i + 1:i + 4].mean() for i in range(len(t) - 4)])
        M = np.eye(len(m))
        for j in range(1, k + 1):
            M = np.diff(M, axis=0) * (j / (m[j:] - m[:-j]))[:, None]
        q = (m[k:] - m[:-k]) / k
        return sp.csr_matrix(M.T @ (np.maximum(q, 1e-6)[:, None] * M)) if len(d) else None
    I = lambda t: sp.diags(np.gradient([t[i + 1:i + 4].mean() for i in range(len(t) - 4)]))  # noqa: E731,E741
    tx, ty = s["tx"], s["ty"]
    P = sp.kron(D(tx, 3), I(ty)) + sp.kron(I(tx), D(ty, 3)) + 3 * sp.kron(D(tx, 2), D(ty, 1)) + 3 * sp.kron(D(tx, 1), D(ty, 2))
    K = (A.T @ A.multiply(w[:, None]).tocsr()) * 0.018 + P
    c = s["C"].ravel().copy()
    F, H = np.flatnonzero(free), np.flatnonzero(~free)
    b = (A.T @ (w * z))[F] * 0.018 - K.tocsr()[F][:, H] @ c[H]
    c[F] = spsolve(K.tocsr()[F][:, F].tocsc(), b)
    new = A @ c
    print("core off its line, mm: most", abs(new - z)[core].max().round(4), "| arm off the approved one: most", abs(new - old)[arm].max().round(4), flush=True)
    return dict(s, C=c.reshape(s["C"].shape))


def outline(p, hand, g):
    """The outline's points of one hand: the mount's round, then a curve that takes over its place, direction and curvature at the joint and the arm's at `end`. Points keep their x."""
    from scipy.interpolate import BPoly, CubicSpline
    y = hand * (p[:, 1] - B.YM)
    b = g["end"][hand < 0]
    k = np.flatnonzero((p[:, 0] > g["joint"] - 5) & (p[:, 0] < b + 4) & (y > 8) & (y < 19))
    k = k[np.argsort(p[k, 0])]
    old = CubicSpline(p[k, 0], y[k])
    c = SIDE["y"] - B.YM                                         # both hands are measured from the bar's middle
    arc = lambda x: c - np.sqrt(SIDE["r"] ** 2 - (x - SIDE["x"]) ** 2)  # noqa: E731
    a, h = g["joint"] + 0.3, 1e-3
    d = lambda f, x: [float(f(x)), float((f(x + h) - f(x - h)) / 2 / h), float((f(x + h) - 2 * f(x) + f(x - h)) / h**2)]  # noqa: E731
    new = BPoly.from_derivatives([a, b], [d(arc, a), [float(old(b)), float(old(b, 1)), float(old(b, 2))]])
    q = p.copy()
    for i in k:
        x = p[i, 0]
        if x < b and x > SIDE["x"] - 2:
            q[i, 1] = B.YM + hand * float(arc(x) if x < a else new(x))
    s = np.linspace(a, b, 60)
    r = (1 + new(s, 1) ** 2) ** 1.5 / new(s, 2)
    print("outline", "left" if hand > 0 else "right", "moved most", abs(q - p)[k][p[k, 0] > B.CUT].max().round(3), "mm; its round R", r.min().round(2), "to", r.max().round(2), flush=True)
    return q


def twice(P):
    """The same closed line with a point more between every two: the bevel's start at the joint is short."""
    from scipy.interpolate import BSpline
    t, c = Sm.through(P.reshape(len(P), -1))
    return BSpline(t, c, 3)(np.linspace(0, 1, 2 * len(P) - 1)).reshape(-1, *P.shape[1:])


def strips(r, ring, g, neck):
    """smooth.py's edge sections again with the new surfaces; in the neck the two breaks start as the mount's bevels."""
    p, e0 = ring["wall"][:, 0, :2].copy(), np.hypot(*(ring["hi"][:, 0, :2] - ring["wall"][:, 0, :2]).T)
    if neck:
        e0[(p[:, 0] < -214.5) & (abs(p[:, 1]) > 8)] = 0.7
        for h in (1, -1):
            p = outline(p, h, g)
    from scipy.interpolate import BSpline, PchipInterpolator
    t, c = Sm.through(p)
    n = len(p) - 1
    d = BSpline(t, c, 3)(np.linspace(0, 1, n + 1), 1)
    d /= np.hypot(*d.T)[:, None]
    inward = np.stack([-d[:, 1], d[:, 0]], -1)
    inward *= np.sign(((ring["hi"][:, 0, :2] - ring["wall"][:, 0, :2]) * inward).sum())
    s, way = np.zeros(n + 1), np.full(n + 1, -1.0)
    if neck:                                                     # way along the outline from the joint, each hand
        for h in (1, -1):
            k = np.flatnonzero((p[:, 0] < -205) & (h * (p[:, 1] - B.YM) > 8.5) & (p[:, 0] > g["joint"] - 1.5))
            k = k[np.argsort(p[k, 0])]
            L = np.r_[0, np.cumsum(np.hypot(*np.diff(p[k], axis=0).T))]
            L -= np.interp(g["joint"], p[k, 0], L)
            u = np.clip(1 - L / g["turn"], 0, 1)
            way[k] = L
            s[k] = u**3 * (10 - 15 * u + 6 * u * u)
        s[(p[:, 0] <= g["joint"] - 1.5)] = 1.0
    rim, f = {}, 0.55
    for k, up, (ein, rise) in (("hi", -1, g["top"]), ("lo", 1, (PchipInterpolator(LOW[:, 0], LOW[:, i])(np.maximum(way, -1)) for i in (1, 2)))):
        e = e0 + s * (ein - e0)
        q = p + inward * e[:, None]
        z = Sm.value(r[k], q)
        m = np.clip(-(Sm.grad(r[k], q) * inward).sum(1), -1.2, 1.2)
        v = lambda xy, z: np.c_[xy, z]  # noqa: E731
        zr = z + m * e * f + up * e
        zb = Sm.value(r[k], p) + up * rise
        zw = zr + s * (zb - zr)
        a = np.stack([v(q, z), v(q - inward * (f * e)[:, None], z + m * f * e), v(p, zw - up * f * e), v(p, zw)], 1)
        b = a[:, :1] + np.linspace(0, 1, 4)[None, :, None] * (a[:, 3:] - a[:, :1])
        rim[k] = a + s[:, None, None] * (b - a)
        rim["in_" + k] = q
        far = np.linalg.norm(rim[k] - ring[k], axis=2).max(1)
        arm = (p[:, 0] > g["out_x"]) | (abs(p[:, 1] - B.YM) > g["out_y"])
        print("edge", k, "off the approved one outside the neck, most", far[arm].max().round(4), flush=True)
        rim[k][arm], rim["in_" + k][arm] = ring[k][arm], ring[k][arm][:, 0, :2]
    return rim


def body(r, rims, plain=False):
    Sm.ocp()
    from nanocct import TopoDS
    from nanocct.BRepBuilderAPI import BRepBuilderAPI_MakeSolid, BRepBuilderAPI_Sewing
    from nanocct.BRepCheck import BRepCheck_Analyzer
    from nanocct.BRepLib import BRepLib
    from nanocct.TopAbs import TopAbs_ShapeEnum
    from nanocct.TopExp import TopExp_Explorer
    sew = BRepBuilderAPI_Sewing(0.01)
    for q in rims:
        for f in (q["hi"], q["lo"], np.stack([q["hi"][:, 3], q["lo"][:, 3]], 1)):
            sew.Add(Sm.natural(f))
    for k in ("hi", "lo"):
        sew.Add(Sm.trimmed(r[k], [q["in_" + k] for q in rims]))
    sew.Perform()
    x = TopExp_Explorer(sew.SewedShape(), TopAbs_ShapeEnum.TopAbs_SHELL)
    v = BRepBuilderAPI_MakeSolid(TopoDS.Shell(x.Current())).Solid()
    BRepLib.OrientClosedSolid_s(v)
    from nanocct.BRepAlgoAPI import BRepAlgoAPI_Cut
    from nanocct.BRepPrimAPI import BRepPrimAPI_MakeCylinder
    from nanocct.gp import gp_Ax2, gp_Dir, gp_Pnt
    (x, z), r0 = B.CROSS                                         # the cross screw's hole reaches 0.16 past the joint
    v = v if plain else BRepAlgoAPI_Cut(v, BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, -30, z), gp_Dir(0, 1, 0)), r0, 60).Shape()).Shape()
    print("sewn: open edges", sew.NbFreeEdges(), "valid", BRepCheck_Analyzer(v).IsValid(), flush=True)
    return v


def main(**kw):
    Sm.ocp()
    from nanocct.BRepTools import BRepTools
    g = NECK | {k: v for k, v in kw.items() if k in NECK}
    line = LINE | {k: v for k, v in kw.items() if k in LINE and k != "top"}
    print("underside", side_view(0.0, line)[1], flush=True)
    bends = [c[0] for c in side_view(0.0, line)[1]["corners"][1:]]
    r, rings = source()
    p = rings[0]["wall"][:, 0]
    k = np.flatnonzero((p[:, 0] < -211) & (p[:, 0] > -230) & (p[:, 1] > 8))
    k = k[np.argsort(p[k, 0])]
    edge = lambda x: np.interp(x, p[k, 0], p[k, 1] - B.YM)  # noqa: E731
    r["lo"] = calm(r["lo"], lambda x: side_view(x, line)[0], lambda x, y: g["pull"] * np.clip((y - 9.5) / 2, 0, 1), g, edge, bends, True)
    r["hi"] = calm(r["hi"], lambda x: np.full(x.shape, 23.0), lambda x, y: np.full(x.shape, 50.0), g, edge, ())
    rings[0] = {k: twice(v) for k, v in rings[0].items()}
    rims = [strips(r, q, g, i == 0) for i, q in enumerate(rings)]
    TRIAL.mkdir(parents=True, exist_ok=True)
    name = g["out"] or "neck"
    np.savez(TRIAL / f"{name}.npz", **{f"{k}_{q}": r[k][q] for k in r for q in ("tx", "ty", "C", "G")}, **{f"rim_{k}": v for k, v in rims[0].items()})
    if kw.get("solid", 1) == 0:                                  # the drawing only: a few seconds
        return
    if kw.get("plain"):                                          # the arms without any hole, for his CAD (docs/cad/BAR-NECK/arms.py)
        return BRepTools.Write_s(body(r, rims, True), str(TRIAL / f"{name}_plain.brep"))
    v = body(r, rims)
    raw = TRIAL / f"{name}_raw.brep"
    BRepTools.Write_s(v, str(raw))
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        w = finished(occ, raw, name, g)
        occ.synchronize()
        back = np.linalg.inv(np.array([*B.AFFINE, 0, 0, 0, 1][:16]).reshape(4, 4)).ravel().tolist()
        d = TRIAL if g["out"] else B.HERE / "result"
        for p, turn in ((d / f"{name}_frame_B.step", None), (d / f"Tensioner_{name}.step", back)):
            if turn:
                occ.affineTransform(w, turn)
                occ.synchronize()
            gmsh.write(str(p))
            p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
    finally:
        gmsh.finalize()
    for p in (d / f"{name}_frame_B.step", d / f"Tensioner_{name}.step"):
        sound(p)


def sound(p):
    """The STEP read back: one solid, every face with triangles. A wiggle of 0.02 mm in an edge passed in memory and broke the underside's face in the file."""
    from nanocct.BRepCheck import BRepCheck_Analyzer
    from nanocct.BRepMesh import BRepMesh_IncrementalMesh
    from nanocct.STEPControl import STEPControl_Reader
    r = STEPControl_Reader()
    r.ReadFile(str(p)), r.TransferRoots()
    w = r.OneShape()
    good, flags = BRepCheck_Analyzer(w).IsValid(), BRepMesh_IncrementalMesh(w, 0.05, False, 0.3, True).GetStatusFlags()
    print(p.name, "read back: valid", good, "mesher's complaints", flags, flush=True)
    if not good or flags:
        raise RuntimeError(f"{p.name}: a face is not sound in the file")


def joined(raw, name):
    """smooth.py's joined() without its volume sums, which take minutes on these surfaces: judged by validity, one solid and no face left inside at the joint; the volume is read on the mesh afterwards (flarecheck.volume)."""
    from nanocct.BRep import BRep_Builder
    from nanocct.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
    from nanocct.BRepCheck import BRepCheck_Analyzer
    from nanocct.BRepTools import BRepTools
    from nanocct.NCollection import NCollection_List
    from nanocct.TopAbs import TopAbs_ShapeEnum
    from nanocct.TopExp import TopExp_Explorer
    from nanocct.TopoDS import TopoDS_Shape
    occ, p = gmsh.model.occ, [TRIAL / f"{name}_{k}.brep" for k in ("tools", "mount", "whole")]
    for h in (1, -1):
        keep, T.S = T.S, np.array([B.S[0], B.S[1] if h > 0 else 2 * B.YM - B.S[1]])
        try:
            T.bore(occ)
        finally:
            T.S = keep
    for k in ("m3_rear", "m3_front"):
        (x, y), q = B.HOLES[k]
        occ.addCylinder(x, y, 0, 0, 0, 50, q)
    occ.addBox(-270, -60, 0, 270 + B.CUT, 120, 50)
    for q, f in ((p[0], None), (p[1], B.keep_mount)):
        if f:
            f(occ)
        occ.synchronize()
        gmsh.write(str(q))
        gmsh.clear()

    def read(q):
        v = TopoDS_Shape()
        BRepTools.Read_s(v, str(q), BRep_Builder())
        return v

    def op(how, a, b, near):
        x, y, o = NCollection_List[TopoDS_Shape](), NCollection_List[TopoDS_Shape](), how()
        x.Append(a), y.Append(b)
        o.SetArguments(x), o.SetTools(y), o.SetFuzzyValue(near), o.Build()
        return o.Shape()

    def count(v, kind):
        x, n = TopExp_Explorer(v, kind), 0
        while x.More():
            n += 1
            x.Next()
        return n
    c, m = op(BRepAlgoAPI_Cut, read(raw), read(p[0]), 1e-3), read(p[1])
    for near in (1e-2, 1.5e-2, 6e-3, 2.5e-2, 3e-3):
        v = op(BRepAlgoAPI_Fuse, c, m, near)
        if v.IsNull():
            continue
        good, solids, faces = BRepCheck_Analyzer(v).IsValid(), count(v, TopAbs_ShapeEnum.TopAbs_SOLID), count(v, TopAbs_ShapeEnum.TopAbs_FACE)
        print("joined at", near, "sound", good, "solids", solids, "faces", faces, flush=True)
        if good and solids == 1 and faces > 40:
            break
    else:
        raise RuntimeError(f"{name}: the join with the mount is not sound")
    BRepTools.Write_s(v, str(p[2]))
    return occ.importShapes(str(p[2]))


def finished(occ, raw, name, g):
    """Knob holes with their flare, the bolt holder's holes, and the mount behind the joint."""
    old, mount, cut = T.bore, B.keep_mount, B.CUT

    def bore(o):
        R, h = g["flare"]
        s, z, q = T.S, 19.0 - h, T.R_IN + R
        v = old(o)
        t = o.cut([(3, o.addCylinder(*s, z, 0, 0, h + 0.2, q - np.sqrt(max(R**2 - min(h + 0.2, R) ** 2, 0))))], [(3, o.addTorus(*s, z, q, R))])[0]
        return o.fuse(v, t)[0]
    T.bore, B.CUT = bore, g["joint"]

    def block(o):
        """The mount as it is up to the joint: keep_mount cuts it at CUT, which is moved here."""
        return o.intersect(B.bar(o), [(3, o.addBox(-260, -20, 0, g["joint"] + 260, 40, 40))])[0]
    B.keep_mount = block
    try:
        return joined(raw, name)
    finally:
        T.bore, B.keep_mount, B.CUT = old, mount, cut


if __name__ == "__main__":
    def val(v):
        return v if v.isidentifier() else tuple(map(float, v.split(","))) if "," in v else float(v)
    kw = {k: val(v) for k, v in (a.split("=", 1) for a in sys.argv[1:])}
    main(**(kw | ({"fine": int(kw["fine"])} if "fine" in kw else {})))
