"""STR-16: the PlateSliderV3 notch with an edge round on its outer, cord-bearing edge (plate FE, TET10, gmsh).

    python -m px2_twin.sims.carriage_statics.plate_notch_round [--workers N] [--quick]

Writes docs/strings/plate_slider_notch_round_metrics.json. Write-up: docs/strings/plate_slider_notch.md section 7.

Why: the sharp 90 deg edge (plate_notch_fe) puts the cord's bearing on a corner; its peak depends on the assumed
footprint (1017 -> 270 MPa for d 0.25 -> 1.9 mm) and does not converge cleanly. STR-15 proposes an edge break
(R1.5 minimum). Here the break is real geometry, so the cord wraps a radius and the load is known:

- Geometry: the same CAD section (plate_notch_geom), extruded 1.9 in gmsh (OpenCASCADE), with the outer edge of the
  notch (s = 1.9) rounded to radius r along the cord-bearing contour: the lower R1.5 arc from THETA_LO deg (about
  c_bottom) through the forward wall to the upper R1.5 arc at THETA_HI deg (about c_top). The round is cut by a
  quarter-round cutter swept along that contour; each end is closed by the same profile turned 180 deg about the
  plate normal at the end point (a blended run-out, as a corner-rounding cutter leaves). The rest of the plate is
  the CAD section unchanged (holes exact circles, other edges the CAD chords).
- Load (STR-12, simulated): the cord wraps the round. A uniform pressure over the wrap phi in [0, phi_w] (phi 0 on
  the notch wall, 90 on the outer face) has its resultant at phi_w / 2, so phi_w = 2 atan(side / x) (83.1 deg at
  E 40, the cord's turn). Its x and -s components are applied as two tractions weighted cos(phi) and sin(phi), each
  scaled to the STR-12 component: together that is exactly the uniform wrap pressure. Along the contour the same
  spread as plate_notch_fe.channel_contact (cos theta over the lower arc, or 1.0 mm of wall at the no-sliding seat).
- Supports, materials, contact iteration, metrics: plate_notch_fe.solve_case unchanged.
- Mesh: free TET10 (gmsh, second order with straight edges, as fe_tet10 is affine; the round is chorded at h). Size h at the round surface (0.4 / 0.2 / 0.1 mm at
  levels 0 / 1 / 2, in every direction, so also through the thickness) growing 0.3 per mm of depth and away from the
  notch, capped at 1.0 mm; 2 h within 0.6 mm of the SliderSpacer outline's rear and lower edges (the pivot).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

from px2_twin.sims.carriage_statics import fe_tet10 as fe
from px2_twin.sims.carriage_statics import plate_notch_fe as pf
from px2_twin.sims.carriage_statics.plate_notch_geom import T_PLATE, channel_contact, plate_geometry

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "strings" / "plate_slider_notch_round_metrics.json"
PARTIAL = ROOT / "audit_out" / "STR-16_plate_notch_round_partial.jsonl"

R_SLOT = 1.5  # the notch's two arcs (CAD-11 Sketch1 D14)
THETA_LO = -70.0  # deg about c_bottom: where the round starts on the lower arc (cord load ends at -60)
THETA_HI = 60.0  # deg about c_top: where it ends on the upper arc
EPS = 0.05  # cutter overlap outside the material, mm
H0 = 0.4
GROW = 0.3
H_FAR = 1.0
RADII = (0.5, 1.0, 1.5)


def stadium(g=None) -> dict:
    g = plate_geometry() if g is None else g
    ch = g["channel"]
    c0 = np.array(ch["axis_from_bottom"], float)
    c1 = np.array(ch["axis_to_top"], float)
    nrm = np.array(ch["forward_wall_normal_C"], float)
    nrm /= np.linalg.norm(nrm)  # given to 5 digits
    ax = (c1 - c0) / np.linalg.norm(c1 - c0)
    return dict(c0=c0, c1=c1, n=nrm, ax=ax, L=float(np.linalg.norm(c1 - c0)),
                th_wall=math.degrees(math.atan2(nrm[1], nrm[0])))


def depth_from_contour(xy: np.ndarray, st: dict) -> np.ndarray:
    """In-plane distance from the notch surface into the material (negative inside the slot): distance to the
    slot's axis segment minus R1.5. Exact on the lower arc, the forward wall and the upper arc."""
    q = np.atleast_2d(xy) - st["c0"]
    tpar = np.clip(q @ st["ax"], 0.0, st["L"])
    foot = st["c0"] + tpar[:, None] * st["ax"]
    return np.linalg.norm(np.atleast_2d(xy) - foot, axis=1) - R_SLOT


def _contour_angle_ok(xy: np.ndarray, st: dict) -> np.ndarray:
    """True where the point lies over the rounded stretch of contour (between THETA_LO and THETA_HI)."""
    xy = np.atleast_2d(xy)
    q = xy - st["c0"]
    tpar = q @ st["ax"]
    th0 = np.degrees(np.arctan2(q[:, 1], q[:, 0]))
    q1 = xy - st["c1"]
    th1 = np.degrees(np.arctan2(q1[:, 1], q1[:, 0]))
    fwd = (xy - st["c0"]) @ st["n"] > 0
    lower = (tpar < 0) & (th0 >= THETA_LO)
    mid = (tpar >= 0) & (tpar <= st["L"]) & fwd
    upper = (tpar > st["L"]) & (th1 <= THETA_HI)
    return lower | mid | upper


# ------------------------------------------------------------------------------------------------ geometry


def _occ_plate(gmsh, g, st):
    """The CAD section as an OCC face, with the notch's arcs and wall exact. Returns the extruded volume tag."""
    occ = gmsh.model.occ
    poly = g["poly"]
    ring = np.array(poly.exterior.coords)[:-1]
    d0 = np.hypot(*(ring - st["c0"]).T)
    d1 = np.hypot(*(ring - st["c1"]).T)
    on_lo = np.abs(d0 - R_SLOT) < 1e-3
    on_hi = np.abs(d1 - R_SLOT) < 1e-3
    on_wall = np.abs((ring - st["c0"]) @ st["n"] - R_SLOT) < 1e-3
    proj = (ring - st["c0"]) @ st["ax"]
    on_wall &= (proj > -1e-3) & (proj < st["L"] + 1e-3)
    notch = on_lo | on_hi | on_wall
    n = len(ring)
    # roll the ring so that the notch run is contiguous and not at the ends
    idx = np.where(notch)[0]
    start = idx[0]
    gaps = np.where(np.diff(idx) > 1)[0]
    if len(gaps):  # run wraps round the ring end
        start = idx[gaps[-1] + 1]
    ring = np.roll(ring, -start, axis=0)
    notch = np.roll(notch, -start)
    on_lo, on_hi, on_wall = (np.roll(a, -start) for a in (on_lo, on_hi, on_wall))
    k_end = int(np.where(notch)[0].max())
    if not notch[: k_end + 1].all():
        raise ValueError("notch run is not contiguous")
    lo_pts = ring[: k_end + 1][on_lo[: k_end + 1]]
    hi_pts = ring[: k_end + 1][on_hi[: k_end + 1]]
    # ends of the exact pieces (CAD ring order)
    first, last = ring[0].copy(), ring[k_end].copy()
    # put the run's two ends exactly on their circles (the CAD chords are within 1e-3 of them)
    for i, q in ((0, first), (k_end, last)):
        c = st["c0"] if on_lo[i] else st["c1"]
        q[:] = c + R_SLOT * (q - c) / np.linalg.norm(q - c)
    rest = ring[k_end + 1:]
    from shapely.geometry import LineString

    rest_s = np.array(LineString(np.vstack([last, rest, first])).simplify(0.002).coords)
    pts = []

    def P(xy):
        pts.append(occ.addPoint(float(xy[0]), float(xy[1]), 0.0))
        return pts[-1]

    lines = []
    # exact notch: decide order (ring may go lower -> wall -> upper or the reverse)
    th = lambda c, p: math.atan2(p[1] - c[1], p[0] - c[0])  # noqa: E731
    w_lo = st["c0"] + R_SLOT * st["n"]
    w_hi = st["c1"] + R_SLOT * st["n"]
    lo_first = np.linalg.norm(first - st["c0"]) < np.linalg.norm(first - st["c1"])
    pc0, pc1 = occ.addPoint(*st["c0"], 0.0), occ.addPoint(*st["c1"], 0.0)
    if lo_first:
        a, b, c, d = P(first), P(w_lo), P(w_hi), P(last)
        lines += [occ.addCircleArc(a, pc0, b), occ.addLine(b, c), occ.addCircleArc(c, pc1, d)]
    else:
        a, b, c, d = P(first), P(w_hi), P(w_lo), P(last)
        lines += [occ.addCircleArc(a, pc1, b), occ.addLine(b, c), occ.addCircleArc(c, pc0, d)]
    prev = d
    for q in rest_s[1:-1]:
        cur = P(q)
        lines.append(occ.addLine(prev, cur))
        prev = cur
    lines.append(occ.addLine(prev, a))
    surf = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    vol = occ.extrude([(2, surf)], 0, 0, T_PLATE)
    v = [t for d_, t in vol if d_ == 3][0]
    # the holes as cylinders cut through (a multi-loop plane surface came out with its holes filled)
    cyls = [(3, occ.addCylinder(h["centre_C"][0], h["centre_C"][1], -0.1, 0, 0, T_PLATE + 0.2, h["r"]))
            for h in g["holes"]]
    res, _ = occ.cut([(3, v)], cyls)
    v = [t for d_, t in res if d_ == 3][0]
    info = dict(lower_arc_from_deg=round(math.degrees(th(st["c0"], lo_pts[0] if lo_first else lo_pts[-1])), 2),
                upper_arc_to_deg=round(math.degrees(th(st["c1"], hi_pts[-1] if lo_first else hi_pts[0])), 2),
                n_outline_segments=len(lines))
    return v, info


def _profile(gmsh, origin, radial, r, eps):
    """Cutter section (square corner minus the round) in the plane spanned by `radial` (in-plane unit vector, into
    the material) and the plate normal, at the contour point `origin` (s = 0 plane)."""
    occ = gmsh.model.occ
    t = T_PLATE
    o = np.array([origin[0], origin[1]])
    u = np.array([radial[0], radial[1]])

    def P(rho, s):
        p = o + rho * u
        return occ.addPoint(float(p[0]), float(p[1]), float(s))

    A = P(-eps, t - r)
    B = P(-eps, t + eps)
    C = P(r, t + eps)
    D = P(r, t)
    Cc = P(r, t - r)
    E_ = P(0.0, t - r)
    l1 = occ.addLine(A, B)
    l2 = occ.addLine(B, C)
    l3 = occ.addLine(C, D)
    a4 = occ.addCircleArc(D, Cc, E_)
    l5 = occ.addLine(E_, A)
    return occ.addPlaneSurface([occ.addCurveLoop([l1, l2, l3, a4, l5])])


def _cap_profile(gmsh, origin, radial, r, delta=0.02):
    """Run-out section: the cutter section with its turning axis `delta` inside the slot (in the air), so that the
    revolved cap's degenerate axis edge is not on the plate."""
    occ = gmsh.model.occ
    t = T_PLATE
    o = np.array(origin[:2]) - delta * np.array(radial[:2])
    u = np.array(radial[:2])

    def P(rho, s):
        p = o + rho * u
        return occ.addPoint(float(p[0]), float(p[1]), float(s))

    A = P(0.0, t - r)
    B = P(0.0, t + EPS)
    C = P(r + delta, t + EPS)
    D = P(r + delta, t)
    Cc = P(r + delta, t - r)
    E_ = P(delta, t - r)
    l1 = occ.addLine(A, B)
    l2 = occ.addLine(B, C)
    l3 = occ.addLine(C, D)
    a4 = occ.addCircleArc(D, Cc, E_)
    l5 = occ.addLine(E_, A)
    return occ.addPlaneSurface([occ.addCurveLoop([l1, l2, l3, a4, l5])]), o


def _cutter(gmsh, st, r, theta_lo=THETA_LO):
    occ = gmsh.model.occ
    th_w = math.radians(st["th_wall"])
    tlo, thi = math.radians(theta_lo), math.radians(THETA_HI)
    vols = []
    # lower arc: from THETA_LO up to the wall
    e = np.array([math.cos(tlo), math.sin(tlo)])
    prof = _profile(gmsh, st["c0"] + R_SLOT * e, e, r, EPS)
    out = occ.revolve([(2, prof)], st["c0"][0], st["c0"][1], 0.0, 0, 0, 1, th_w - tlo)
    vols += [x for x in out if x[0] == 3]
    # wall
    prof = _profile(gmsh, st["c0"] + R_SLOT * st["n"], st["n"], r, EPS)
    dv = st["c1"] - st["c0"]
    out = occ.extrude([(2, prof)], dv[0], dv[1], 0.0)
    vols += [x for x in out if x[0] == 3]
    # upper arc: from the wall to THETA_HI
    prof = _profile(gmsh, st["c1"] + R_SLOT * st["n"], st["n"], r, EPS)
    out = occ.revolve([(2, prof)], st["c1"][0], st["c1"][1], 0.0, 0, 0, 1, thi - th_w)
    vols += [x for x in out if x[0] == 3]
    # run-out caps: the profile turned 180 deg about the plate normal at each end, away from the sweep
    for c, ang, sgn in ((st["c0"], tlo, -1.0), (st["c1"], thi, 1.0)):
        e = np.array([math.cos(ang), math.sin(ang)])
        p0 = c + R_SLOT * e
        prof, ax = _cap_profile(gmsh, p0, e, r)
        out = occ.revolve([(2, prof)], ax[0], ax[1], 0.0, 0, 0, 1, sgn * math.pi)
        vols += [x for x in out if x[0] == 3]
    fused, _ = occ.fuse(vols[:1], vols[1:])
    return fused


def _restore_process_env(saved: dict) -> None:
    """Put the OS-level process environment back to `saved` (a copy of os.environ taken before gmsh.initialize).

    On Windows gmsh.initialize rewrites the process PATH and adds PYTHONPATH through the C runtime, behind
    os.environ's back; CreateProcess then searches the rewritten PATH and later subprocess.run(['git', ...]) fails
    with WinError 2. os.environ itself is untouched, so it is the reference to restore from. On Windows the Win32
    block is written directly: the C runtime's putenv/unsetenv skip a key its own copy never held (PYTHONPATH).
    """
    if os.name == "nt":
        import ctypes

        setenv = ctypes.windll.kernel32.SetEnvironmentVariableW
        for k, v in saved.items():
            setenv(k, v)
            os.putenv(k, v)
        for k in ("PYTHONPATH", "PYTHONHOME"):
            if k not in saved:
                setenv(k, None)
        return
    for k, v in saved.items():
        os.putenv(k, v)
    for k in ("PYTHONPATH", "PYTHONHOME"):
        if k not in saved:
            os.unsetenv(k)


def build_round_mesh(r: float, level: int, verbose: bool = False, theta_lo: float = THETA_LO):
    """(g, fe.Mesh, info) for the plate with an outer-edge round of radius r (mm) at mesh level `level`."""
    import gmsh

    g = plate_geometry()
    st = stadium(g)
    hz = H0 / 2**level
    env0 = dict(os.environ)
    gmsh.initialize(["-nt", "1"])
    try:
        gmsh.option.setNumber("General.Terminal", 1 if verbose else 0)
        gmsh.model.add("plate")
        v, info = _occ_plate(gmsh, g, st)
        vol0 = None
        gmsh.model.occ.synchronize()
        vol0 = gmsh.model.occ.getMass(3, v)
        if r > 0:
            cut = _cutter(gmsh, st, r, theta_lo)
            res, _ = gmsh.model.occ.cut([(3, v)], cut)
            gmsh.model.occ.synchronize()
            vs = [t for d_, t in res if d_ == 3]
            if len(vs) != 1:
                raise RuntimeError(f"round r {r}: cut gave {len(vs)} volumes")
            v = vs[0]
        gmsh.model.occ.synchronize()
        vol1 = gmsh.model.occ.getMass(3, v)

        fp_edge = g["spacer_footprint"].boundary
        from shapely.geometry import Point as _Pt

        def size_spacer(x, y):
            """The strut's rear-lower edges, where the plate pivots on it: 2 h, halved with the levels."""
            if x > 6.5 or y > 24.5:
                return H_FAR
            dd = fp_edge.distance(_Pt(x, y))
            return min(H_FAR, 2 * hz + GROW * max(dd - 0.6, 0.0))

        def size(dim, tag, x, y, z, lc):
            return min(size_notch(dim, tag, x, y, z, lc), size_spacer(x, y))

        def size_notch(dim, tag, x, y, z, lc):
            xy = np.array([[x, y]])
            nd = float(depth_from_contour(xy, st)[0])
            ok = bool(_contour_angle_ok(xy, st)[0])
            # distance to the rounded corner region (n in [0, r], s in [t - r, t]) or to the sharp corner line
            dn = max(nd - r, 0.0) if nd > 0 else 0.0
            ds = max((T_PLATE - r) - z, 0.0)
            d = math.hypot(dn, ds)
            if not ok:  # away along the contour: distance to the nearest round end, roughly
                dc = min(np.linalg.norm(np.array([x, y]) - st["c0"]), np.linalg.norm(np.array([x, y]) - st["c1"]))
                d = max(d, 0.0) + max(dc - R_SLOT - r - 0.5, 0.0)
            return min(H_FAR, hz + GROW * max(d - 0.1, 0.0))

        gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
        gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
        gmsh.option.setNumber("Mesh.MeshSizeMax", H_FAR)
        gmsh.option.setNumber("Mesh.MeshSizeMin", hz * 0.5)
        gmsh.option.setNumber("Mesh.Algorithm", 6)
        gmsh.option.setNumber("Mesh.Algorithm3D", 1)
        gmsh.option.setNumber("Mesh.Optimize", 1)
        gmsh.option.setNumber("Mesh.ElementOrder", 2)
        gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)  # fe_tet10 is affine: straight edges
        gmsh.option.setNumber("Mesh.HighOrderOptimize", 0)
        gmsh.model.mesh.setSizeCallback(size)
        gmsh.model.mesh.generate(3)
        tags, coords, _ = gmsh.model.mesh.getNodes()
        X = coords.reshape(-1, 3)
        et, etags, enodes = gmsh.model.mesh.getElements(3)
        k = list(et).index(11)  # 10-node tetrahedron
        conn = np.asarray(enodes[k], dtype=np.int64).reshape(-1, 10)
    finally:
        gmsh.finalize()
        _restore_process_env(env0)
    tag2i = np.full(int(tags.max()) + 1, -1, np.int64)
    tag2i[tags] = np.arange(len(tags))
    C = tag2i[conn]
    # gmsh TET10 edge order: 01 12 20 30 32 31 (corners 0..3) -> fe_tet10: 01 12 20 03 13 23
    C = C[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
    # renumber: corners first, unused nodes dropped
    corner = np.unique(C[:, :4])
    mid = np.setdiff1d(np.unique(C[:, 4:]), corner)
    order = np.concatenate([corner, mid])
    new = np.full(len(X), -1, np.int64)
    new[order] = np.arange(len(order))
    C = new[C]
    X = X[order]
    # orientation
    x = X[C[:, :4]]
    vol = np.einsum("ij,ij->i", np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), x[:, 3] - x[:, 0])
    neg = vol < 0
    if neg.any():  # swap corners 1, 2 and the edges that follow them: 01<->20 (02), 13<->23
        C[neg] = C[neg][:, [0, 2, 1, 3, 6, 5, 4, 7, 9, 8]]
    m = fe.Mesh(nodes=X, tets=C, n_corner=len(corner),
                info=dict(generator="gmsh TET10", h_round_mm=hz, r_mm=r, n_layers=None))
    # check the mid-edge convention on straight interior edges
    err = max(float(np.abs(X[C[:, 4 + k]] - 0.5 * (X[C[:, a]] + X[C[:, b]])).max())
              for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))))
    if err > 1e-9:
        raise RuntimeError(f"TET10 node order mismatch ({err:.2e} mm)")
    info |= dict(volume_sharp_mm3=round(vol0, 5), volume_mm3=round(vol1, 5),
                 removed_mm3=round(vol0 - vol1, 5), n_neg_flipped=int(neg.sum()))
    m.info |= info
    return g, m, st


def removed_volume_closed_form(r: float, st: dict) -> float:
    """Pappus: the corner section (square minus quarter disc), area (1 - pi/4) r^2, centroid 0.2234 r from the notch
    surface, swept along the contour (arcs at radius 1.5 + n_bar); each run-out cap removes a quarter turn of the
    section in the material (pi/2 * area * n_bar), the rest of its half turn is in the slot or in the sweep.
    Approximate at the caps (the slot is curved there)."""
    a = (1 - math.pi / 4) * r * r
    n_bar = r * (5.0 / 6.0 - math.pi / 4) / (1 - math.pi / 4)
    lo = math.radians(st["th_wall"] - THETA_LO) * (R_SLOT + n_bar)
    hi = math.radians(THETA_HI - st["th_wall"]) * (R_SLOT + n_bar)
    return a * (lo + st["L"] + hi) + 2 * (math.pi / 2) * a * n_bar


# ---------------------------------------------------------------------------------------------------- load


def round_load_sets(r: float, seat: str, side_N: float, x_N: float, g, st, wall_half_w: float | None = None):
    """Uniform wrap pressure on the round: x part weighted cos(phi), side part weighted sin(phi), phi in
    [0, phi_w], phi_w = 2 atan(side / x); spread along the contour as channel_contact(seat)."""
    t = T_PLATE
    phi_w = 2.0 * math.atan2(side_N, x_N) if x_N > 0 else math.pi / 2
    cc = channel_contact(seat, g)
    if wall_half_w is not None and cc["kind"] == "wall":
        cc["half_w"] = wall_half_w

    def phi_of(xg):
        n = depth_from_contour(xg[:, :2], st)
        return np.arctan2(xg[:, 2] - (t - r), r - n)

    if cc["kind"] == "arc":
        c = cc["centre"]

        def along(xg):
            th = np.arctan2(xg[:, 1] - c[1], xg[:, 0] - c[0])
            below = ((xg[:, :2] - st["c0"]) @ st["ax"]) <= 1e-9
            return np.where(below & (th >= cc["th_lo"]) & (th <= cc["th_hi"]),
                            np.clip(np.cos(th - cc["th_peak"]), 0, None), 0.0)
    else:
        p, tg = cc["point"], cc["tangent"]

        def along(xg):
            return (np.abs((xg[:, :2] - p) @ tg) <= cc["half_w"]).astype(float)

    def on_wrap(xg):
        ph = phi_of(xg)
        return (ph >= -1e-9) & (ph <= phi_w + 1e-9)

    def w_x(xg):
        return along(xg) * on_wrap(xg) * np.clip(np.cos(phi_of(xg)), 0, None)

    def w_s(xg):
        return along(xg) * on_wrap(xg) * np.clip(np.sin(phi_of(xg)), 0, None)

    def fn(m, faces):
        X = m.nodes[faces][:, :3]
        n = depth_from_contour(X.reshape(-1, 3)[:, :2], st).reshape(-1, 3)
        rr = np.hypot(r - n, X[:, :, 2] - (t - r))
        on = np.all((np.abs(rr - r) < 2e-3) & (n > -1e-3) & (n < r + 1e-3) & (X[:, :, 2] > t - r - 1e-3), axis=1)
        sel = faces[on]
        if not len(sel):
            raise ValueError(f"no round faces for r {r}")
        return [(sel, w_x), (sel, w_s)]

    return fn, math.degrees(phi_w)


def notch_mask_fn(st, r):
    def fn(nodes):
        n = depth_from_contour(nodes[:, :2], st)
        return (n > -1e-3) & (n <= r + 1.5) & (np.hypot(*(nodes[:, :2] - 0.5 * (st["c0"] + st["c1"])).T) < 5.0)
    return fn


def solve_round(level: int, r: float, seat: str, side_N: float, x_N: float, support: str = "contact",
                material: str = "7075-T6", theta_lo: float = THETA_LO, wall_half_w: float | None = None) -> dict:
    t0 = time.time()
    g, m, st = build_round_mesh(r, level, theta_lo=theta_lo)
    tmesh = time.time() - t0
    lfn, phi_w = round_load_sets(r, seat, side_N, x_N, g, st, wall_half_w)
    res = pf.solve_case(level, side_N, x_N, seat=seat, support=support, material=material, mesh=(g, m),
                        load_sets_fn=lfn, notch_fn=notch_mask_fn(st, r))
    res |= dict(r_mm=r, phi_wrap_deg=round(phi_w, 2), h_round_mm=H0 / 2**level, mesh_seconds=round(tmesh, 1),
                d_mm=None)
    res.pop("h_zone_mm", None)
    return res


def _job(a):
    n = os.environ.get("PX2_THREADS_PER_WORKER", "1")  # PARDISO threads; workers x threads <= 4 (CPU rule)
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = n
    level, r, seat, side, x, *opt = a
    kw = dict(opt[0]) if opt else {}
    return solve_round(level, r, seat, side, x, **kw)


def run(workers: int, quick: bool = False, only_levels=None, only_radii=None) -> dict:
    loads = pf._str12_loads()
    L = loads["E40_rear_stop"]
    levels = (0, 1) if quick else (0, 1, 2)
    jobs = {}
    for r in RADII:
        for seat in ("channel_bottom", "no_sliding"):
            for lv in levels:
                jobs[f"conv|r{r}|{seat}|L{lv}"] = (lv, r, seat, L["side_N"], L["x_N"])
    # direction check at the finest level: full draw has the most different side / x ratio
    F = loads["E35_full_draw"]
    jobs[f"case|E35_full_draw|r1.5|no_sliding"] = (levels[-1], 1.5, "no_sliding", F["side_N"], F["x_N"])
    # sensitivity of the R1.5 result (level 1, compared with the level-1 row): the cord's contact length on the wall
    # (1.0 mm nominal, assumed) and where the round runs out on the lower arc (-70 deg nominal)
    for hw in (0.25, 1.0):
        jobs[f"sens|wall_contact_{2 * hw}mm|r1.5|no_sliding"] = (1, 1.5, "no_sliding", L["side_N"], L["x_N"],
                                                                 (("wall_half_w", hw),))
    for tl in (-60.0, -80.0):
        jobs[f"sens|theta_lo_{tl}|r1.5|channel_bottom"] = (1, 1.5, "channel_bottom", L["side_N"], L["x_N"],
                                                           (("theta_lo", tl),))
    # support model: the strut bonded over its whole outline (a joint clamped hard by the M3), against contact only
    jobs["sens|support_bonded|r1.5|channel_bottom"] = (1, 1.5, "channel_bottom", L["side_N"], L["x_N"],
                                                       (("support", "bonded"),))
    done = {}
    if PARTIAL.exists():
        for line in PARTIAL.read_text(encoding="utf-8").splitlines():
            j = json.loads(line)
            done[j["key"]] = j["result"]
    todo = {k: a for k, a in jobs.items() if k not in done and (only_levels is None or a[0] in only_levels)
            and (only_radii is None or a[1] in only_radii)}
    PARTIAL.parent.mkdir(parents=True, exist_ok=True)
    order = sorted(todo, key=lambda k: -todo[k][0])
    with ProcessPoolExecutor(max_workers=workers) as ex, PARTIAL.open("a", encoding="utf-8") as fp:
        futs = {ex.submit(_job, todo[k]): k for k in order}
        for fu in as_completed(futs):
            k = futs[fu]
            res = fu.result()
            done[k] = res
            fp.write(json.dumps({"key": k, "result": res}, default=float) + "\n")
            fp.flush()
            print(k, round(res["vm_notch_peak_MPa"], 1), res["dofs"], res["seconds"], flush=True)
    return dict(loads=loads, results={k: done[k] for k in jobs if k in done}, missing=[k for k in jobs if k not in done])


METRICS = pf.METRICS


def summarise(raw: dict) -> dict:
    r = raw["results"]
    loads = raw["loads"]
    levels = sorted({v["level"] for k, v in r.items() if k.startswith("conv|")})
    fin = levels[-1]
    mag = lambda L: math.hypot(L["side_N"], L["x_N"])  # noqa: E731
    Lref = loads["E40_rear_stop"]
    conv, cases, sf = {}, {}, {}
    for rad in RADII:
        for seat in ("channel_bottom", "no_sliding"):
            rows = [r[f"conv|r{rad}|{seat}|L{lv}"] for lv in levels]
            key = f"r{rad}|{seat}"
            conv[key] = {mm: [round(x[mm], 1) for x in rows] for mm in METRICS} | dict(
                dofs=[x["dofs"] for x in rows], h_round_mm=[x["h_round_mm"] for x in rows],
                peak_at=[x["vm_notch_peak_at"] for x in rows],
                change_last_halving_pct={mm: round(100 * (rows[-1][mm] / rows[-2][mm] - 1), 1) for mm in METRICS},
                spacer_L_fin=rows[-1]["spacer"], u_s_min_mm=rows[-1]["u_s_min_mm"])
            ref = rows[-1]
            for case, L in loads.items():
                k = mag(L) / mag(Lref)
                cases[f"{case}|{key}"] = dict(vm_notch_peak_MPa=round(ref["vm_notch_peak_MPa"] * k, 1),
                                              p1_notch_peak_MPa=round(ref["p1_notch_peak_MPa"] * k, 1),
                                              scale=round(k, 4))
    fd = r.get(f"case|E35_full_draw|r1.5|no_sliding")
    chk = None
    if fd:
        chk = round(100 * (cases["E35_full_draw|r1.5|no_sliding"]["vm_notch_peak_MPa"] / fd["vm_notch_peak_MPa"] - 1),
                    2)
    for mat, y in pf.YIELD.items():
        rows = {}
        for k, v in cases.items():
            rows[k] = dict(SF=round(y["Sy"] / v["vm_notch_peak_MPa"], 3))
            if "Sy_B209_plate_min" in y:
                rows[k]["SF_B209_min"] = round(y["Sy_B209_plate_min"] / v["vm_notch_peak_MPa"], 3)
        sf[mat] = rows
    worst_p1 = {rad: max(v["p1_notch_peak_MPa"] for k, v in cases.items() if f"|r{rad}|" in k) for rad in RADII}
    sens = {}
    for k, v in r.items():
        if not k.startswith("sens|"):
            continue
        ref = r[f"conv|r{v['r_mm']}|{v['seat']}|L{v['level']}"]
        sens[k] = {mm: round(v[mm], 1) for mm in METRICS} | dict(
            change_vs_nominal_pct={mm: round(100 * (v[mm] / ref[mm] - 1), 1) for mm in METRICS},
            spacer_mean_pressure_MPa=round(v["spacer"]["mean_pressure_MPa"], 1))
    # SliderSpacer: what the strut and the M3 carry, and the strut's mean bearing pressure over the faces that stay
    # in contact (the edge's peak face pressure is a rigid-punch corner, singular, and is not judged). Worst load:
    # the largest |F| among the cases, scaled from E 40 like the stresses. Limits: compressive yield taken equal to
    # the tensile yield above (assumed).
    kmax = max(mag(L) for L in loads.values()) / mag(Lref)
    worst_case = max(loads, key=lambda c: mag(loads[c]))
    spacer = {}
    for seat in ("channel_bottom", "no_sliding"):
        rows = [r[f"conv|r1.5|{seat}|L{lv}"]["spacer"] for lv in levels]
        pm = [x["mean_pressure_MPa"] for x in rows]
        spacer[seat] = dict(
            mean_pressure_E40_MPa=[round(v, 1) for v in pm],
            contact_area_mm2=[round(x["contact_area_mm2"], 2) for x in rows],
            reaction_spacer_E40_N=[round(x["reaction_s_spacer_N"], 1) for x in rows],
            reaction_screw_E40_N=[round(x["reaction_s_screw_N"], 1) for x in rows],
            worst_case=worst_case, scale=round(kmax, 4),
            mean_pressure_worst_MPa=round(pm[-1] * kmax, 1),
            screw_tension_worst_N=round(-rows[-1]["reaction_s_screw_N"] * kmax, 1),
            SF_bearing={mat: round(y["Sy"] / (pm[-1] * kmax), 3) for mat, y in pf.YIELD.items()})
    bonded = r.get("sens|support_bonded|r1.5|channel_bottom")
    if bonded:
        spacer["bonded_L1_channel_bottom"] = dict(
            reaction_spacer_N=round(bonded["spacer"]["reaction_s_spacer_N"], 1),
            reaction_screw_N=round(bonded["spacer"]["reaction_s_screw_N"], 1),
            vm_notch_peak_MPa=round(bonded["vm_notch_peak_MPa"], 1))
    return dict(levels=levels, convergence_E40=conv, cases_scaled_from_E40=cases, scaling_check_full_draw_pct=chk,
                slider_spacer_r1_5=spacer,
                sensitivity_level1=sens,
                safety_factors=sf, fatigue_7075={str(rad): pf.fatigue_7075(p) for rad, p in worst_p1.items()})


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--summarise-only", action="store_true")
    ap.add_argument("--levels", type=int, nargs="*", help="solve only these levels (finished jobs are kept in the "
                    "partial file and reused)")
    ap.add_argument("--radii", type=float, nargs="*")
    a = ap.parse_args(argv)
    if a.summarise_only:
        res = json.loads(OUT.read_text(encoding="utf-8"))
        res["summary"] = summarise(res)
        OUT.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8", newline="\n")
        print(json.dumps(res["summary"]["convergence_E40"], indent=1)[:4000])
        return
    t0 = time.time()
    raw = run(a.workers, a.quick, a.levels, a.radii)
    if raw["missing"]:
        print("not all jobs solved yet; partial results in", PARTIAL, raw["missing"])
        return
    res = dict(task="STR-16", provenance=dict(
        geometry="CAD section (plate_notch_geom) with an outer-edge round of radius r cut along the notch contour "
                 f"from {THETA_LO} deg (lower arc) to {THETA_HI} deg (upper arc): proposed geometry, not yet in CAD",
        loads="simulated: docs/strings/carriage_rear_stop_metrics.json (STR-12), E 40 rear stop, scaled by |F|",
        stresses="simulated (linear-elastic FE, TET10, gmsh mesh)", materials="assumed (handbook)",
        wrap="assumed: uniform pressure over the cord's wrap of the round"), model=__doc__, **raw)
    res["wall_s"] = round(time.time() - t0, 1)
    res["summary"] = summarise(raw)
    OUT.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8", newline="\n")
    print(f"wrote {OUT} in {res['wall_s']} s")


if __name__ == "__main__":
    main()
