"""TENS-TOPO: the millable bar. His bar of 1 January with its mount, middle and rear corner as they are; the arms drawn again: outline of lines and tangent arcs, one wall all the way down, a round step behind the knob.

    python -m docs.tens_topo.slim [name]      -> result/Tensioner_<name>.step (whole bar with its knob holes, frame of his Tensioner part)
Frame B, mm; +y half, mirrored about y -0.05."""
from __future__ import annotations

import sys

import gmsh
import numpy as np

from docs.tens_topo import build as B

S, YM = B.S, B.YM
OUTDIR = B.HERE / "result"


def rounded(pts):
    """[(x, y, r)]: a closed outline with each corner rounded by r -> [("line", a, b) | ("arc", a, centre, b)]."""
    P, n, cut = np.array([p[:2] for p in pts], float), len(pts), []
    for i, (_, _, r) in enumerate(pts):
        u, v = P[i - 1] - P[i], P[(i + 1) % n] - P[i]
        lu, lv = np.hypot(*u), np.hypot(*v)
        u, v = u / lu, v / lv
        half = np.arccos(np.clip(u @ v, -1, 1)) / 2
        d = r / np.tan(half)
        c = P[i] + (u + v) / np.hypot(*(u + v)) * r / np.sin(half) if r else None
        cut.append((P[i] + u * d, c, P[i] + v * d, d))
    out = []
    for i in range(n):
        j = (i + 1) % n
        room = np.hypot(*(P[j] - P[i])) - cut[i][3] - cut[j][3]
        if room < -1e-6:
            raise ValueError(f"corners {i} and {j} of the outline overlap by {-room:.2f} mm")
        if cut[i][1] is not None:
            out.append(("arc", *cut[i][:3]))
        if room > 1e-6:
            out.append(("line", cut[i][2], cut[j][0]))
    return out


def prism(occ, seg, z0, z1):
    ids = {}

    def pt(p):
        k = (round(float(p[0]), 7), round(float(p[1]), 7))
        return ids.setdefault(k, None) or ids.__setitem__(k, occ.addPoint(*k, z0)) or ids[k]
    c = [occ.addLine(pt(s[1]), pt(s[2])) if s[0] == "line" else occ.addBSpline([pt(q) for q in s[2]], degree=3) if s[0] == "spline" else occ.addCircleArc(pt(s[1]), occ.addPoint(*map(float, s[2]), z0), pt(s[3])) for s in seg]
    return [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(c)]))], 0, 0, z1 - z0) if e[0] == 3]


def turned(occ, r0, z0, z1, r_in, r_out, lean, far, reach=0.0):
    """Turned about the knob's axis: everything beyond a smooth step from the flat z0 (out to r0) to the flat z1: round r_in, a slope of `lean` degrees, round r_out.
    Above it for the top (z1 > z0), the tool that is milled away; below it for the underside. far: where the body ends in z; reach: how far out the flat z1 goes on."""
    t, up = np.radians(lean), np.sign(z1 - z0)
    h1, h2 = r_in * (1 - np.cos(t)), r_out * (1 - np.cos(t))
    a = (r0, z0)
    b = (r0 + r_in * np.sin(t), z0 + up * h1)
    c = (b[0] + (abs(z1 - z0) - h1 - h2) / np.tan(t), z1 - up * h2)
    d = (c[0] + r_out * np.sin(t), z1)
    pt = lambda q: occ.addPoint(S[0] + q[0], S[1], q[1])  # noqa: E731
    p = [pt((0, z0)), pt(a), pt(b), pt(c), pt(d), pt((reach or d[0], far)), pt((0, far))]
    e = [occ.addLine(p[0], p[1]), occ.addCircleArc(p[1], pt((a[0], z0 + up * r_in)), p[2]), occ.addLine(p[2], p[3]), occ.addCircleArc(p[3], pt((d[0], z1 - up * r_out)), p[4]),
         *([occ.addLine(p[4], q := pt((reach, z1))), occ.addLine(q, p[5])] if reach else [occ.addLine(p[4], p[5])]), occ.addLine(p[5], p[6]), occ.addLine(p[6], p[0])]
    f = occ.addPlaneSurface([occ.addCurveLoop(e)])
    return [v for v in occ.revolve([(2, f)], *S, 0, 0, 0, 1, 2 * np.pi) if v[0] == 3]


def creases(w, least=10.0):
    """Hollow edges under the rear corner, where the ramp leaves his middle's curved underside."""
    own, out = {}, []
    for _, f in gmsh.model.getBoundary([(3, w)], oriented=False):
        for _, e in gmsh.model.getBoundary([(2, f)], oriented=False):
            own.setdefault(e, []).append(f)
    for e, q in own.items():
        if len(q) != 2:
            continue
        x = gmsh.model.getValue(1, e, [np.mean(gmsh.model.getParametrizationBounds(1, e))])
        n = [np.array(gmsh.model.getNormal(f, gmsh.model.getParametrization(2, f, x))) for f in q]
        if max(v[2] for v in n) < -0.5 and n[0] @ n[1] < np.cos(np.radians(least)) and x[2] > 14.5:
            out.append((e, np.round(x, 2).tolist(), round(float(np.degrees(np.arccos(min(1, n[0] @ n[1])))), 1)))
    print("creases", out)
    return [q[0] for q in out]


def ramp(occ, y0, z, r1, r2, lean):
    """Below the strut: flat at his middle's underside up to y0, round r1, a slope, round r2, flat at z. Same section all along x."""
    t = np.radians(lean)
    h1, h2 = r1 * (1 - np.cos(t)), r2 * (1 - np.cos(t))
    k = (Z_MID - z - h1 - h2) / np.tan(t)
    if k < 0:
        raise ValueError("ramp: rounds too large for its height")
    b = (y0 + r1 * np.sin(t), Z_MID - h1)
    c = (b[0] + k, z + h2)
    d = (c[0] + r2 * np.sin(t), z)
    pt = lambda y, h: occ.addPoint(-232.0, y, h)  # noqa: E731
    p = [pt(y0 - 20, Z_MID), pt(y0, Z_MID), pt(*b), pt(*c), pt(*d), pt(d[0], 0.0), pt(y0 - 20, 0.0)]
    e = [occ.addLine(p[0], p[1]), occ.addCircleArc(p[1], pt(y0, Z_MID - r1), p[2]), occ.addLine(p[2], p[3]), occ.addCircleArc(p[3], pt(d[0], z + r2), p[4]), occ.addLine(p[4], p[5]), occ.addLine(p[5], p[6]), occ.addLine(p[6], p[0])]
    return [v for v in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(e)]))], 75.0, 0, 0) if v[0] == 3]


def rims(w, top):
    """Edges between the new outline's upright walls and the faces above (top) or below it."""
    own, out = {}, []
    for _, f in gmsh.model.getBoundary([(3, w)], oriented=False):
        for _, e in gmsh.model.getBoundary([(2, f)], oriented=False):
            own.setdefault(e, []).append(f)

    def nz(f, e):
        x = gmsh.model.getValue(1, e, [np.mean(gmsh.model.getParametrizationBounds(1, e))])
        return gmsh.model.getNormal(f, gmsh.model.getParametrization(2, f, x))[2]
    for e, q in own.items():
        if len(q) != 2:
            continue
        x = np.array(gmsh.model.getValue(1, e, [np.mean(gmsh.model.getParametrizationBounds(1, e))]))
        n = [nz(f, e) for f in q]
        k = int(abs(n[0]) < abs(n[1]))                            # the flatter of the two
        if abs(n[1 - k]) > 1e-3 or abs(n[k]) < 0.05 or x[1] < YS + 1e-3 or x[0] < XS + 1e-3 or (n[k] > 0) != top:
            continue
        out.append((e, q[1 - k], q[k], x.round(3).tolist()))
    return out


C1, R1 = np.array([-225.71, 17.507]), 8.0                        # his round between the mount's side and the arm
Z_MID = 17.9                                                      # his middle's underside
XS, YS = -222.6, 9.0                                              # behind / inside of these his bar is untouched
BASE = dict(nose=13.0, fx=-200.0, fy=14.8, rf=6.0, under=14.0, cone=12.0, step=15.2, ry=12.2, r1=4.0, r2=3.0, lean=45.0, turn=30.0, rx=-213.0, ryt=12.2, s1=4.5, s_lean=50.0, soft=2.5, ch=1.0, cw=0.73, ct=1.05, from_y=16.0, R2=8.0)
A = dict(turn=38.0, rx=-214.5, ryt=11.9)
# the pick; the ones tried on the way are in the handoff
NAMES = {"slim": dict(A, R2=11.0, nose=14.0, soft=4.0, ct=0.73)}


def touch(c, r, p_or_c, r2=0.0, side=1, cross=True):
    """A straight line touching circle c, r and circle p_or_c, r2 (cross: on opposite sides of it): its two touching points."""
    d = np.asarray(p_or_c, float) - c
    L = np.hypot(*d)
    u, n = d / L, np.array([-d[1], d[0]]) / L
    s = (r + (r2 if cross else -r2)) / L
    m = s * u + side * np.sqrt(1 - s * s) * n
    return c + r * m, np.asarray(p_or_c, float) - (r2 if cross else -r2) * m


def outline(g):
    """The new part of the +y half from above: from the mount's side round the knob to the middle's front edge."""
    start = np.array([XS, C1[1] - np.sqrt(R1**2 - (XS - C1[0]) ** 2)])
    c2 = start + (C1 - start) * g["R2"] / R1                      # his round, opened to R2 from here on, same direction where they meet
    a, b = touch(c2, g["R2"], S, g["nose"], side=-1)              # rear edge
    F = np.array([g["fx"], g["fy"]])                              # front corner, rounded by rf
    e, d = touch(S, g["nose"], F, side=1)
    v0, v1 = np.array([-201.44, YS]) - F, d * 0 + e - F
    v0, v1 = v0 / np.hypot(*v0), v1 / np.hypot(*v1)
    h = np.arccos(v0 @ v1) / 2
    k, q = g["rf"] / np.tan(h), F + (v0 + v1) / np.hypot(*(v0 + v1)) * g["rf"] / np.sin(h)
    far = S + g["nose"] * ((b - S) + (e - S)) / np.hypot(*((b - S) + (e - S)))
    if (far - S) @ (S - F) < 0:
        far = 2 * S - far
    return [("arc", start, c2, a), ("line", a, b), ("arc", b, S, far), ("arc", far, S, e), ("line", e, F + k * v1), ("arc", F + k * v1, q, F + k * v0),
            ("line", F + k * v0, np.array([-201.44, YS])), ("line", np.array([-201.44, YS]), np.array([XS, YS])), ("line", np.array([XS, YS]), start)]


def face_at(occ, v, y):
    """The flat face(s) of v that lie in the plane y."""
    occ.synchronize()
    out = []
    for f in gmsh.model.getBoundary(v, oriented=False):
        b = gmsh.model.getBoundingBox(*f)
        if abs(b[1] - y) < 1e-4 and abs(b[4] - y) < 1e-4:
            out.append(f)
    return occ.copy(out)


def body(occ, g):
    """Solids of the +y half before its small edges, holes not in it."""
    box = lambda x0, y0, z0, x1, y1, z1: (3, occ.addBox(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0))  # noqa: E731
    old = occ.intersect(B.bar(occ), [box(-260, YM, 0, -170, 60, 40)])[0]
    old = occ.cut(old, [box(XS, YS, 0, -165, 62, 40)])[0]
    seg = outline(g)
    z = g["under"]
    full = prism(occ, seg, 9.0, 23.0)
    # z 9 round the knob, rising at 45 degrees to the strut's own underside, which rises again in one smooth ramp to the middle's
    arm = occ.cut(occ.intersect(occ.copy(full), [box(XS - 1, YS, 0, -165, 62, 23)])[0], turned(occ, g["cone"], 9.0, z, 2.0, 4.0, 45.0, 0.0, 70.0))[0]
    low = ramp(occ, g["ry"], z, g["r1"], g["r2"], g["lean"])
    if g["turn"]:                                                 # at the rear the same ramp, turned about (rx, ry), starts nearer the middle: no arch under the rear edge
        t = occ.copy(low)
        occ.translate(t, -30, 0, 0)
        occ.translate(t, 0, g["ryt"] - g["ry"], 0)
        occ.rotate(t, g["rx"], g["ryt"], 0, 0, 0, 1, np.radians(g["turn"]))
        low = occ.intersect(low, t)[0]
    arm = occ.cut(arm, low)[0]
    cut = occ.intersect(occ.copy(old), [box(XS, YS - 0.01, 0, -195, YS, 40)])[0]                 # his middle's own section at y 9 (a slice 0.01 thin), carried on outwards: no step where old and new meet
    sec = face_at(occ, cut, YS)
    occ.remove(cut, recursive=True)
    mid = occ.intersect(occ.copy(full), [e for e in occ.extrude(sec, 0, 22.0 - YS, 0) if e[0] == 3])[0]
    front = occ.intersect(full, [box(-204.5, YS - 1, Z_MID, -190, g["ry"] + 0.5, 23)])[0]
    new = B.fuse(occ, arm + mid + front)
    new = occ.cut(new, turned(occ, g["step"], 19.0, 23.0, g["s1"], 2.0, g["s_lean"], 24.0))[0]
    occ.synchronize()
    if len(new) != 1:
        raise RuntimeError(f"new part in {len(new)} pieces")
    # his edges, made before the two parts meet; each run ends on a flat section, the lower one at y from_y, on the ramp, where little is pulled
    r = rims(new[0][1], True)
    new = occ.chamfer([new[0][1]], [q[0] for q in r], [q[2] for q in r], [g["ch"]], removeVolume=True)
    root = lambda: [box(-212.0, 0, 0, -165, g["from_y"], 40)]  # noqa: E731  the front run starts at y from_y; the rear one goes on into his own edge
    far = occ.cut(occ.copy(new), root())[0]
    new = occ.intersect(new, root())[0]
    occ.synchronize()
    c = creases(far[0][1]) if g["soft"] else []
    if c:
        far = occ.fillet([far[0][1]], c, [g["soft"]], removeVolume=True)
        occ.synchronize()
    r = [q for q in rims(far[0][1], False) if abs(q[3][1] - g["from_y"]) > 1e-3 and q[3][0] != -212.0 and q[3][1] > 9.01]
    far = occ.chamfer([far[0][1]], [q[0] for q in r], [q[2] for q in r], [g["cw"], g["ct"]] * len(r), removeVolume=True)     # as wide and as high as his own edge behind x -222.6, so that the two are one run
    w = occ.fuse(old, new + far)[0]
    occ.synchronize()
    return w


def main(name):
    """Half with the knob's hole (knob_b/model.py cuts it), its mirror image, into his part's frame, saved."""
    from docs.dryfire.knob_b import model as K
    from docs.dryfire.knob_look import export as E
    g, old = dict(BASE, **NAMES[name]), K.M.bar
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    K.M.bar = lambda q: body(q.model.occ, g)
    try:
        K.knob(gmsh, **K.PICK)
        occ, ids = gmsh.model.occ, [t for _, t in gmsh.model.getEntities(3)]
        occ.remove([(3, t) for t in ids[1:]], recursive=True)
        occ.synchronize()
        gmsh.write(str(B.G.REPO / f"scratch/tens_topo/{name}_half.brep"))
        half = occ.getMass(3, ids[0])
        E.whole(occ, ids[0])
        occ.synchronize()
        v = gmsh.model.getEntities(3)
        OUTDIR.mkdir(exist_ok=True)
        f = OUTDIR / f"Tensioner_{name}.step"
        gmsh.write(str(f))
        f.write_bytes(f.read_bytes().replace(b"\r\n", b"\n"))
        print(name, "solids", len(v), "g", round(occ.getMass(*v[0]) * 2.81e-3, 2), "half", round(half * 2.81e-3, 2), "faces", len(gmsh.model.getEntities(2)), flush=True)
    finally:
        K.M.bar = old
        gmsh.finalize()


if __name__ == "__main__":
    for q in sys.argv[1:] or ["slim"]:
        main(q)
