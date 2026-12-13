"""REAR-HANDLE-3D: three rear-handle concepts as simple 3D solids on the real bow (study only, nothing applied).

A  rear fold   : the grip swings 130 deg back on a pin in a beavertail ear (REAR-HANDLE's A, made into parts).
C  side fold   : the grip swings 90 deg to the right on a hinge along x (REAR-HANDLE's C, made into parts).
D  split grip  : the grip is cut in two halves down its middle; for cocking each half slides 19 mm outward on two
                 steel pins in a fixed beavertail block behind the arm's path, and the arm passes between them.

Reads the read-only CAD export data/cad_exports/2026-12-07_p2 (frame B: x forward, y left, z up, mm) through
docs/handles/rear_handle_sketches.py (same grip body, arm sweep and hand data), builds the solids, checks them against
the cocking arm's sweep in 3D, and writes docs/handles/3d/rear_handle_3d_numbers.json plus a scene (binary meshes and
scene.json) in scratch/rh3d/ that render_3d.py draws in headless Edge with three.js.

Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/3d/rear_handle_3d.py   (about 1-2 min)
Labels: geometry = CAD; arm sweep = simulated geometry (CAD arm turned about its pivot); hand = sourced (ANSUR II);
loads, densities, hardware masses = assumed.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
import trimesh
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
import rear_handle_sketches as R  # noqa: E402

SCN = ROOT / "scratch" / "rh3d"
MAPLE, AL, STEEL = 0.706e-3, 2.70e-3, 7.85e-3  # g/mm3 (maple: Wood Handbook; others nominal)
BAND = R.ARM_Y  # 16.9 mm: arm plates |y| <= 16.9 (the midarm and dowels sit inside the same band)
CLR = 2.0  # mm, the clearance rule used by REAR-HANDLE / TWIN-UI4-C
G2 = R.grip_body()  # side profile of the common grip (shapely, x-z)
SWEEP = R.SWEEP.simplify(0.02)  # 0.02 mm simplification: same clearances to 0.1 mm, far fewer vertices
# the arm stops where the carriage meets its rear stop (crank 139.7 deg, capped at 140 deg in the linkage): the fixed
# parts of D are kept 2 mm from the sweep extended to 140.2 deg (0.5 deg past the stop)
SWEEP_X = unary_union([SWEEP, R.arm_at(R.ARM_STOP_DEG - 0.5)]).simplify(0.02)

# ------------------------------------------------------------------ mesh helpers
def prism(poly, y0, y1):
    """Extrude an x-z polygon between y0 and y1."""
    poly = poly.buffer(0)
    if poly.geom_type == "MultiPolygon":
        poly = max(poly.geoms, key=lambda p: p.area)
    m = trimesh.creation.extrude_polygon(poly, y1 - y0)  # polygon in (X, Y), height along Z
    v = np.asarray(m.vertices).copy()
    out = np.c_[v[:, 0], y0 + v[:, 2], v[:, 1]]  # (x, z, h) -> (x, y, z)
    mm = trimesh.Trimesh(out, np.asarray(m.faces)[:, ::-1], process=True)
    if mm.volume < 0:
        mm.invert()
    return mm


def cyl_y(x, z, r, y0, y1, n=28):
    c = trimesh.creation.cylinder(radius=r, height=y1 - y0, sections=n)
    c.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
    c.apply_translation([x, (y0 + y1) / 2, z])
    return c


def cyl_x(y, z, r, x0, x1, n=28):
    c = trimesh.creation.cylinder(radius=r, height=x1 - x0, sections=n)
    c.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]))
    c.apply_translation([(x0 + x1) / 2, y, z])
    return c


def capsule(p, q, r):
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = q - p
    L = float(np.linalg.norm(d))
    c = trimesh.creation.capsule(height=max(L, 0.1), radius=r, count=[12, 12])
    z = np.array([0, 0, 1.0])
    T = trimesh.geometry.align_vectors(z, d / L) if L > 1e-6 else np.eye(4)
    c.apply_transform(T)
    c.apply_translation(p + d / 2 - (T[:3, :3] @ np.array([0, 0, 0])))
    # trimesh capsule spans z in [0, L] in recent versions, [-L/2, L/2] in older: recentre on the segment
    c.apply_translation((p + q) / 2 - c.bounds.mean(axis=0))
    return c


# ------------------------------------------------------------------ the common grip as a lofted oval
AX, NRM, W0 = np.array(R.AX), np.array(R.NRM), np.array(R.W0)


def grip_sections(prof=G2, u0=-12.0, u1=None, du=2.0):
    """Fore-aft extent of the profile along NRM at each station u down the grip axis (u = 0 at the web)."""
    u1 = u1 if u1 is not None else R.CLEAR + 12
    out = []
    for u in np.arange(u0, u1 + 1e-9, du):
        c = W0 + AX * u
        ln = LineString([tuple(c - NRM * 80), tuple(c + NRM * 120)])
        s = prof.intersection(ln)
        if s.is_empty:
            continue
        pts = np.array([q for g in getattr(s, "geoms", [s]) for q in g.coords])
        v = (pts - c) @ NRM
        out.append((u, v.min(), v.max()))
    return out


def loft_grip(half_w=R.WIDTH / 2, n=48, ex=2.6, cut_top=-28.0):
    """Superellipse-section loft (|v/a|^ex + |y/b|^ex = 1), closed with caps, then cut flat at z = cut_top."""
    secs = grip_sections()
    rings, last = [], len(secs) - 1
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    cs, sn = np.cos(th), np.sin(th)
    sx = np.sign(cs) * np.abs(cs) ** (2 / ex)
    sy = np.sign(sn) * np.abs(sn) ** (2 / ex)
    for i, (u, v0, v1) in enumerate(secs):
        a, vc = (v1 - v0) / 2, (v1 + v0) / 2
        b = half_w * (0.92 if i >= last - 1 else 1.0)
        c = W0 + AX * u + NRM * vc
        xz = c[None, :] + np.outer(a * sx, NRM)
        rings.append(np.c_[xz[:, 0], b * sy, xz[:, 1]])
    V = np.vstack(rings)
    F = []
    for k in range(len(rings) - 1):
        for j in range(n):
            a0, a1 = k * n + j, k * n + (j + 1) % n
            b0, b1 = a0 + n, a1 + n
            F += [[a0, b0, a1], [a1, b0, b1]]
    c0, c1 = len(V), len(V) + 1
    V = np.vstack([V, rings[0].mean(0), rings[-1].mean(0)])
    for j in range(n):
        F.append([c0, j, (j + 1) % n])
        k = (len(rings) - 1) * n
        F.append([c1, k + (j + 1) % n, k + j])
    m = trimesh.Trimesh(V, np.array(F), process=True)
    if m.volume < 0:
        m.invert()
    m = trimesh.intersections.slice_mesh_plane(m, [0, 0, -1], [0, 0, cut_top], cap=True)
    return m


# ------------------------------------------------------------------ the bow (context) and the arm
SKIP = {"HandleSwivel-1", "HandleStock-1", "M4x30-6", "PlateMidarmV2-2", "PlateMidarmV2_M-1"}
ARM_NAMES = [k.split("/")[-1] for k in R.T["components"] if k.startswith("A. Arm-1/")
             and not k.split("/")[-1].startswith("PlateMidarm") and not k.split("/")[-1].startswith("M3x8")]


def bow_parts():
    stat, arm = {}, {}
    for n in R.all_parts():
        if n in SKIP:
            continue
        m = R.world(n)
        if n in ("HandleLeft-1", "HandleRight-1"):
            m = trimesh.intersections.slice_mesh_plane(m, [0, 0, 1], [0, 0, -28.0], cap=True)  # cheeks cut at z -28
        (arm if n in ARM_NAMES else stat)[n] = m
    return stat, arm


# ------------------------------------------------------------------ sweep keep-out in 3D
def sweep_clear(points, xz_region=SWEEP, band=BAND):
    """3D distance from points to the swept volume (x-z region of the arm's sweep) x (|y| <= band)."""
    p = np.asarray(points)
    d_y = np.maximum(0.0, np.abs(p[:, 1]) - band)
    out = d_y.copy()  # points more than 40 mm outside the band keep d_y (a lower bound, far above every minimum)
    near = d_y < 40.0
    d_xz = shapely.distance(shapely.points(p[near, 0], p[near, 2]), xz_region)
    out[near] = np.sqrt(d_xz ** 2 + d_y[near] ** 2)
    return out


def surf_pts(meshes, n=6000):
    pts = []
    for m in meshes:
        pts.append(np.asarray(m.vertices))
        pts.append(trimesh.sample.sample_surface(m, n, seed=1)[0])
    return np.vstack(pts)


# ------------------------------------------------------------------ motions (applied to point sets)
def rot_y(p, origin_xz, deg):
    """Rotation about the +y axis through origin (x, z); +deg turns a part hanging down towards -x (rearward)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    q = np.array(p, float).copy()
    x0, z0 = q[:, 0] - origin_xz[0], q[:, 2] - origin_xz[1]
    q[:, 0] = origin_xz[0] + c * x0 + s * z0
    q[:, 2] = origin_xz[1] - s * x0 + c * z0
    return q


def rot_x(p, origin_yz, deg):
    """Rotation about +x through origin (y, z); -90 swings a part hanging down to -y (the right side)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    q = np.array(p, float).copy()
    y0, z0 = q[:, 1] - origin_yz[0], q[:, 2] - origin_yz[1]
    q[:, 1] = origin_yz[0] + c * y0 - s * z0
    q[:, 2] = origin_yz[1] + s * y0 + c * z0
    return q


# ------------------------------------------------------------------ concepts
A_PIV, A_FOLD = R.A_PIVOT, 130.0
C_Y, C_Z, C_FOLD = R.C_AXIS_Y, R.C_AXIS_Z, -90.0
LATCH_X, LATCH_Z = R.FRONT_PIN  # (-262, -36): plunger axis along y, in a lug outside the arm band
LUG_Y0 = BAND + CLR  # 18.9: the lug's inner face, 2 mm outside the arm band
LATCH_PULL = 11.0  # mm the plunger is pulled out: its tip then sits at y 19.0, outside the arm band
D_OPEN = BAND + CLR  # each half's inner face moves from y 0 to 18.9 (2 mm outside the band)
D_PINS_L = [(-301.0, -31.0), (-318.0, -52.0)]  # Ø5 steel pins fixed in the left half's ear
D_PINS_R = [(-309.0, -29.5), (-326.0, -50.0)]  # and in the right half's ear
D_BLOCK_Y = 7.0  # the fixed block is |y| <= 7; the halves' ears are 7..20 (13 mm) beside it
D_EAR_Y = 20.0  # the beavertail ears are 40 mm wide (the grip is 32): room for pins that stay in the block when open
D_PIN_Y = (-19.0, 19.0)  # 38 mm pins: 12 mm pressed in their own ear, closed they end in a blind hole 1 mm under the
# other ear's outer face; open (+18.9) their inner end is at y -0.1, still 7.1 mm into the block


def latch_parts():
    """Plunger lug hanging from the left cheek (outside the arm band) + plunger: shared by A and C."""
    lug_poly = Polygon([(LATCH_X - 9, -24.0), (LATCH_X + 9, -24.0), (LATCH_X + 9, LATCH_Z - 2),
                        (LATCH_X, LATCH_Z - 9), (LATCH_X - 9, LATCH_Z - 2)]).buffer(2).buffer(-2)
    lug = prism(lug_poly, LUG_Y0, LUG_Y0 + 5.0)  # 5 mm 6061 lug, screwed to the outer face of HandleLeft above z -28
    knob = cyl_y(LATCH_X, LATCH_Z, 6.0, LUG_Y0 + 5.0, LUG_Y0 + 19.0)
    pin = cyl_y(LATCH_X, LATCH_Z, 3.0, R.WIDTH / 2 - 8.0, LUG_Y0 + 5.0)  # engages 8 mm into a bush in the grip side
    return lug, knob, pin


def a_ear():
    px, pz = A_PIV
    return Polygon([(R.xb(-28.5) + 2, -28.5), (px - 7, -28.5), (px - 10, pz - 2), (px - 4, pz - 9),
                    (R.xb(-55), -55)]).buffer(2).buffer(-2).intersection(box(-400, -200, -150, -29.0))


A_PROF = unary_union([G2, a_ear(), Point(A_PIV).buffer(8).intersection(box(-400, -200, -150, -29.0))])


def concept_A(grip):
    px, pz = A_PIV
    ear2 = a_ear()
    tongue = prism(A_PROF.difference(G2).buffer(3.0).intersection(A_PROF), -9.5, 9.5)  # maple tongue of the grip, 19 thick
    cl_poly = unary_union([Point(A_PIV).buffer(10.0), box(px - 10, pz, px + 12, -21.0)]).convex_hull
    clevis = [prism(cl_poly, 10.0, 16.0), prism(cl_poly, -16.0, -10.0)]  # 6061 ears under TopHandle/cheek rear
    pin = cyl_y(px, pz, 3.0, -17.0, 17.0)
    lug, knob, lpin = latch_parts()
    moving = {"grip": [grip, tongue]}
    fixed = {"bracket": clevis + [lug], "steel": [pin, knob], "latchpin": [lpin]}
    return moving, fixed


def concept_C(grip):
    gC = grip  # the whole grip sits below the hinge axis z -28
    flange = prism(box(-288.4, -32.0, -266.6, -28.0), C_Y, -14.0)  # grip's top-right flange, inboard of the axis only
    kn_fix = [cyl_x(C_Y, C_Z, 4.0, a, b) for a, b in ((-300, -289), (-266, -255))]
    kn_mov = [cyl_x(C_Y, C_Z, 4.0, -288.4, -266.6)]
    plate = prism(box(-302, -24.3, -253, -20.0), C_Y - 4.0, -(BAND + CLR))  # fixed leaf on HandleRight, over the knuckles
    hpin = cyl_x(C_Y, C_Z, 2.5, -301, -254)
    lug, knob, lpin = latch_parts()
    moving = {"grip": [gC, flange], "bracket_m": kn_mov}
    fixed = {"bracket": kn_fix + [plate, lug], "steel": [hpin, knob], "latchpin": [lpin]}
    return moving, fixed


def d_ear_poly():
    pts = D_PINS_L + D_PINS_R
    ear = unary_union([Point(p).buffer(7.5) for p in pts] +
                      [Polygon([(R.xb(-28.0), -28.0), (R.xb(-64), -64), (R.xb(-64) - 6, -64), (-330, -28.0)])])
    return ear.convex_hull.intersection(box(-400, -200, -150, -28.9))  # 0.3 mm under HandleMiddle (z -28.6)


def concept_D(grip):
    ear = d_ear_poly()
    grip = trimesh.intersections.slice_mesh_plane(grip, [0, 0, -1], [0, 0, -28.3], cap=True)  # slides 0.3 under the cheeks
    left = trimesh.intersections.slice_mesh_plane(grip, [0, 1, 0], [0, 0.0, 0], cap=True)
    right = trimesh.intersections.slice_mesh_plane(grip, [0, -1, 0], [0, 0.0, 0], cap=True)
    earL, earR = prism(ear, D_BLOCK_Y, D_EAR_Y), prism(ear, -D_EAR_Y, -D_BLOCK_Y)
    blk_poly = unary_union([ear, box(-322, -40, -300, -28.9)]).difference(SWEEP_X.buffer(CLR))
    blk_poly = max(getattr(blk_poly, "geoms", [blk_poly]), key=lambda p: p.area)
    block = [prism(blk_poly, -D_BLOCK_Y, D_BLOCK_Y)]  # screwed up into HandleMiddle's underside (2 x M4)
    pinsL = [cyl_y(x, z, 2.5, *D_PIN_Y) for x, z in D_PINS_L]  # pressed in the left ear, slide in the block
    pinsR = [cyl_y(x, z, 2.5, *D_PIN_Y) for x, z in D_PINS_R]
    moving = {"halfL": [left, earL] + pinsL, "halfR": [right, earR] + pinsR}
    fixed = {"bracket": block}
    return moving, fixed, ear, blk_poly


# ------------------------------------------------------------------ simple hand (ANSUR II 95th % male), right hand
def hand_meshes(secs):
    fw = R.HAND["hand_breadth_p95"] / 4.0  # 24 mm per finger
    S = {round(u): (v0, v1) for u, v0, v1 in secs}

    def oval_pt(u, phi, off):
        v0, v1 = S.get(round(u / 2) * 2, S[min(S, key=lambda k: abs(k - u))])
        a, vc, b = (v1 - v0) / 2, (v1 + v0) / 2, R.WIDTH / 2
        c = W0 + AX * u + NRM * (vc + (a + off) * math.cos(phi))
        return np.array([c[0], (b + off) * math.sin(phi), c[1]])

    parts = []
    # palm: a band over the right side and the back, u -2..100 (phi: 0 front, +pi/2 left, -pi/2 right, pi back)
    us = np.linspace(-2, 100, 18)
    ph = np.linspace(-1.0, -math.pi - 0.6, 14)
    for th, off in ((0, 11.0),):
        pts = [oval_pt(u, p, off) for u in us for p in ph]
        for p in pts[:: 1]:
            pass
    rows = []
    for u in us:
        rows.append([oval_pt(u, p, 2.0) for p in ph] + [oval_pt(u, p, 22.0) for p in ph[::-1]])
    rows = np.array(rows)  # (nu, 2*nph, 3): closed ring of the palm section
    nu, nr = rows.shape[:2]
    V = rows.reshape(-1, 3)
    F = []
    for i in range(nu - 1):
        for j in range(nr):
            a0, a1 = i * nr + j, i * nr + (j + 1) % nr
            F += [[a0, a0 + nr, a1], [a1, a0 + nr, a1 + nr]]
    parts.append(trimesh.Trimesh(V, F, process=True))
    # fingers 2..4 (middle, ring, little) wrap round the front from the right side to the left
    for i in range(1, 4):
        u = 3.0 + fw * i + fw / 2
        r = 10.5 - 0.6 * i
        phis = [-1.15, -0.35, 0.45, 1.25]
        P = [oval_pt(u + 1.5 * k, p, r) for k, p in enumerate(phis)]
        parts += [capsule(P[k], P[k + 1], r - 0.4 * k) for k in range(3)]
    # index finger: knuckle on the right side to the trigger face
    k0 = oval_pt(6.0, -0.9, 10.0)
    k1 = np.array([R.TRIGGER_FACE[0] - 38, -14.0, R.TRIGGER_FACE[1] + 1])
    k2 = np.array([R.TRIGGER_FACE[0] - 14, -9.0, R.TRIGGER_FACE[1] - 1])
    k3 = np.array([R.TRIGGER_FACE[0] + 3, -3.0, R.TRIGGER_FACE[1] - 3])
    parts += [capsule(k0, k1, 10.0), capsule(k1, k2, 9.0), capsule(k2, k3, 8.0)]
    # thumb along the left side, high
    t0 = oval_pt(4.0, 2.6, 13.0)
    t1 = oval_pt(2.0, 1.9, 12.0)
    t2 = oval_pt(0.0, 1.2, 11.0)
    t3 = t2 + np.array([24.0, -2.0, 4.0])
    parts += [capsule(t0, t1, 13.0), capsule(t1, t2, 11.5), capsule(t2, t3, 10.5)]
    # wrist stub, back and down from the heel of the palm
    w0 = oval_pt(70.0, -2.7, 16.0)
    parts.append(capsule(w0, w0 + np.array([-75.0, -12.0, -30.0]), 27.0))
    return parts


# ------------------------------------------------------------------ checks
def fold_path_hits(moving, fn, angles, stat, prof, half_w=R.WIDTH / 2, keep=None):
    """Vertices of static parts that fall inside the moving grip along the motion: the grip is taken as its side
    profile `prof` (x-z) extruded over |y| <= half_w (a conservative box in y). Returns {part: [angles hit]}."""
    grip = moving[0]
    hits = {}
    for n, m in stat.items():
        v = np.asarray(m.vertices)
        if m.bounds[1][0] < -460 or m.bounds[0][0] > -200 or m.bounds[0][2] > 60:
            continue
        if keep is not None:  # the coordinate along the rotation axis does not change: drop what cannot hit
            v = v[keep(v)]
            if not len(v):
                continue
        for a in angles:
            q = fn(v, -a)  # undo the motion on the static vertices
            sel = (q[:, 0] > grip.bounds[0][0] - 1) & (q[:, 0] < grip.bounds[1][0] + 1) & \
                  (q[:, 2] > grip.bounds[0][2] - 1) & (q[:, 2] < grip.bounds[1][2] + 1) & \
                  (np.abs(q[:, 1]) < 40)
            if not sel.any():
                continue
            qq = q[sel]
            k = int((shapely.contains_xy(prof, qq[:, 0], qq[:, 2]) & (np.abs(qq[:, 1]) <= half_w)).sum())
            if k:
                hits.setdefault(n, []).append(round(a))
    return hits


def mass(meshes, rho):
    return sum(abs(m.volume) for m in meshes) * rho


def main():
    SCN.mkdir(parents=True, exist_ok=True)
    stat, arm = bow_parts()
    grip = loft_grip()
    secs = grip_sections()
    hand = hand_meshes(secs)
    nums = {"provenance": "geometry CAD (export 2026-12-07_p2, frame B, Load pose); arm sweep simulated geometry "
                          "(CAD arm turned about its pivot to the -139.7 deg rear stop); hand sourced (ANSUR II 95th % "
                          "male); loads, densities and hardware masses assumed",
            "arm_band_y_mm": round(BAND, 1), "clearance_rule_mm": CLR,
            "grip_loft": {"volume_cm3": round(grip.volume / 1e3, 1), "mass_g_maple": round(grip.volume * MAPLE, 1),
                          "watertight": bool(grip.is_watertight),
                          "z": [round(grip.bounds[0][2], 1), round(grip.bounds[1][2], 1)],
                          "y": [round(grip.bounds[0][1], 1), round(grip.bounds[1][1], 1)]}}
    arm_rest = R.arm_at(R.ARM_CAD_DEG)

    # ---- A
    mA, fA = concept_A(grip)
    ptsA = surf_pts(mA["grip"])
    parkA = rot_y(ptsA, A_PIV, A_FOLD)
    fixA = surf_pts(fA["bracket"] + fA["steel"])
    lpin_out = surf_pts(fA["latchpin"]) + np.array([0, LATCH_PULL, 0])  # plunger pulled out
    nums["A"] = {
        "pivot_B": A_PIV, "fold_deg": A_FOLD,
        "grip_to_arm_at_rest_mm": round(float(sweep_clear(ptsA, arm_rest).min()), 1),
        "folded_grip_to_sweep_mm": round(float(sweep_clear(parkA).min()), 1),
        "fixed_parts_to_sweep_mm": round(float(sweep_clear(fixA).min()), 1),
        "pulled_latch_pin_to_sweep_mm": round(float(sweep_clear(lpin_out).min()), 1),
        "fold_path_static_vertex_hits": fold_path_hits(mA["grip"], lambda v, a: rot_y(v, A_PIV, a),
                                                       range(0, int(A_FOLD) + 1, 5), stat, A_PROF,
                                                       keep=lambda v: np.abs(v[:, 1]) <= R.WIDTH / 2),
        "folded_y_z_x": [[round(float(parkA[:, i].min()), 1), round(float(parkA[:, i].max()), 1)] for i in (1, 2, 0)],
        "mass_g": {"grip_maple": round(mass(mA["grip"][:1], MAPLE) + mass(mA["grip"][1:], MAPLE) * 0.9, 1),
                   "ears_lug_6061": round(mass(fA["bracket"], AL), 1),
                   "pin_steel": round(mass(fA["steel"][:1], STEEL), 1), "plunger_assumed": 12.0},
        "latch_load_N_at_100N": 85.0,
    }
    # ---- C
    mC, fC = concept_C(grip)
    ptsC = surf_pts(mC["grip"] + mC["bracket_m"])
    parkC = rot_x(ptsC, (C_Y, C_Z), C_FOLD)
    fixC = surf_pts(fC["bracket"] + fC["steel"])
    nums["C"] = {
        "hinge_axis_y_z": [C_Y, C_Z], "fold_deg": C_FOLD,
        "grip_to_arm_at_rest_mm": round(float(sweep_clear(ptsC, arm_rest).min()), 1),
        "folded_grip_to_sweep_mm": round(float(sweep_clear(parkC).min()), 1),
        "fixed_parts_to_sweep_mm": round(float(sweep_clear(fixC).min()), 1),
        "pulled_latch_pin_to_sweep_mm": round(float(sweep_clear(lpin_out).min()), 1),
        "fold_path_static_vertex_hits": fold_path_hits(mC["grip"], lambda v, a: rot_x(v, (C_Y, C_Z), a),
                                                       range(0, -91, -5), stat, G2,
                                                       keep=lambda v: (v[:, 0] >= G2.bounds[0] - 1) & (v[:, 0] <= G2.bounds[2] + 1)),
        "folded_y_z_x": [[round(float(parkC[:, i].min()), 1), round(float(parkC[:, i].max()), 1)] for i in (1, 2, 0)],
        "mass_g": {"grip_maple": round(mass(mC["grip"], MAPLE), 1),
                   "hinge_leaf_knuckles_lug_6061": round(mass(fC["bracket"] + mC["bracket_m"], AL), 1),
                   "hinge_pin_steel": round(mass(fC["steel"][:1], STEEL), 1), "plunger_assumed": 12.0},
        "latch_load_N_at_100N": 154.5,
    }
    # ---- D
    mD, fD, earD, blkD = concept_D(grip)
    ptsL, ptsR = surf_pts(mD["halfL"]), surf_pts(mD["halfR"])
    openL, openR = ptsL + [0, D_OPEN, 0], ptsR - [0, D_OPEN, 0]
    fixD = surf_pts(fD["bracket"])
    # pins in the open position: their part inside the band must be out of the sweep in x-z
    pin_open = np.vstack([surf_pts(mD["halfL"][2:]) + [0, D_OPEN, 0], surf_pts(mD["halfR"][2:]) - [0, D_OPEN, 0]])
    # sliding path of each half against the bow's static parts (vertices inside the half's prism, every 1 mm)
    profD = unary_union([G2.intersection(box(-400, -200, -150, -28.3)), earD])
    d_hits = {}
    for n, m in stat.items():
        v = np.asarray(m.vertices)
        if m.bounds[1][0] < -360 or m.bounds[0][0] > -230 or m.bounds[0][2] > -20:
            continue
        inxz = shapely.contains_xy(profD, v[:, 0], v[:, 2])
        for s_ in np.arange(0.0, D_OPEN + 0.01, 1.0):
            k = int((inxz & (np.abs(v[:, 1]) >= s_) & (np.abs(v[:, 1]) <= s_ + 16.0)).sum())
            if k:
                d_hits.setdefault(n, []).append(float(s_))
    mid = W0 + AX * 60 + NRM * R.DEPTH_N / 2
    pc = np.mean(D_PINS_L, axis=0)
    span = math.dist(*D_PINS_L)
    m_mom = 100.0 * abs(mid[1] - pc[1])  # 100 N fore-aft at mid-grip, carried by one half alone (conservative)
    f_pin = m_mom / span + 50.0
    nums["D"] = {
        "open_travel_each_half_mm": round(D_OPEN, 1), "open_width_mm": round(2 * (D_OPEN + R.WIDTH / 2), 1),
        "pins_left_B": D_PINS_L, "pins_right_B": D_PINS_R, "pin_dia_mm": 5.0, "pin_len_mm": D_PIN_Y[1] - D_PIN_Y[0], "ear_width_mm": 2 * D_EAR_Y,
        "pin_engagement_in_block_open_mm": round(D_BLOCK_Y - (D_PIN_Y[0] + D_OPEN), 1),
        "halves_closed_to_arm_at_rest_mm": round(float(sweep_clear(np.vstack([ptsL, ptsR]), arm_rest).min()), 1),
        "open_halves_to_sweep_mm": round(float(sweep_clear(np.vstack([openL, openR])).min()), 1),
        "fixed_block_to_sweep_mm": round(float(sweep_clear(fixD).min()), 1),
        "slide_path_static_vertex_hits": d_hits,
        "open_pins_to_sweep_mm": round(float(sweep_clear(pin_open).min()), 1),
        "pin_points_to_sweep_xz_mm": [round(Point(p).distance(SWEEP) - 2.5, 1) for p in D_PINS_L + D_PINS_R],
        "mass_g": {"halves_maple": round(mass(mD["halfL"][:2] + mD["halfR"][:2], MAPLE), 1),
                   "block_6061": round(mass(fD["bracket"], AL), 1),
                   "pins_steel": round(mass(mD["halfL"][2:] + mD["halfR"][2:], STEEL), 1),
                   "detents_bushes_assumed": 8.0},
        "pin_load_N_at_100N": round(f_pin, 0),
        "pin_bush_bearing_MPa_8x12": round(f_pin / (8 * 12), 2),
        "pin_bush_bearing_margin_maple": round(R.C_PERP_MAPLE / (f_pin / (8 * 12)), 1),
    }
    # sensitivity: 1 deg of arm overtravel past the rear stop, and the arm band 0.5 mm wider (plate tolerance, wobble)
    sw1 = unary_union([SWEEP, R.arm_at(R.ARM_STOP_DEG - 1.0)]).simplify(0.02)
    sw05 = SWEEP_X
    sets = {"A": {"fixed": fixA, "parked": parkA, "latch": lpin_out}, "C": {"fixed": fixC, "parked": parkC, "latch": lpin_out},
            "D": {"fixed": fixD, "parked": np.vstack([openL, openR]), "pins": pin_open}}
    nums["sensitivity_min_clearance_mm"] = {
        k: {n: {"base": round(float(sweep_clear(v).min()), 1),
                "overtravel_0p5deg": round(float(sweep_clear(v, sw05).min()), 1),
                "overtravel_1deg": round(float(sweep_clear(v, sw1).min()), 1),
                "band_plus_0p5": round(float(sweep_clear(v, SWEEP, BAND + 0.5).min()), 1)} for n, v in d.items()}
        for k, d in sets.items()}
    for k in ("A", "C", "D"):
        nums[k]["mass_g"]["total"] = round(sum(nums[k]["mass_g"].values()), 0)
    nums["today_replaced_6061_g"] = 245.4
    (HERE / "rear_handle_3d_numbers.json").write_text(json.dumps(nums, indent=1) + "\n", encoding="utf-8",
                                                      newline="\n")
    print(json.dumps(nums, indent=1))

    # ---- scene export for render_3d.py
    objs = []

    def add(name, meshes, role, motion=None, flat=True):
        m = trimesh.util.concatenate(meshes) if isinstance(meshes, list) else meshes
        fn = f"{name}.bin"
        v = np.asarray(m.vertices, np.float32)
        f = np.asarray(m.faces, np.uint32)
        (SCN / fn).write_bytes(np.uint32([len(v), len(f)]).tobytes() + v.tobytes() + f.tobytes())
        objs.append({"name": name, "file": fn, "role": role, "motion": motion, "flat": flat})

    near = [m for n, m in stat.items()]
    add("bow", near, "bow")
    add("arm", list(arm.values()), "arm",
        {"kind": "arm", "type": "roty", "origin": [R.ARM_PIVOT[0], 0, R.ARM_PIVOT[1]]})
    add("hand", hand, "hand", None, flat=False)
    A_ = {"type": "roty", "origin": [A_PIV[0], 0, A_PIV[1]], "deg": A_FOLD}
    add("A_grip", mA["grip"], "wood", {"kind": "grip", "concept": "A", **A_}, flat=False)
    add("A_brk", fA["bracket"], "alu", {"kind": "fixed", "concept": "A"})
    add("A_steel", fA["steel"], "steel", {"kind": "fixed", "concept": "A"})
    add("A_lpin", fA["latchpin"], "steel", {"kind": "latch", "concept": "A", "vec": [0, LATCH_PULL, 0]})
    C_ = {"type": "rotx", "origin": [0, C_Y, C_Z], "deg": C_FOLD}
    add("C_grip", mC["grip"], "wood", {"kind": "grip", "concept": "C", **C_}, flat=False)
    add("C_kn", mC["bracket_m"], "alu", {"kind": "grip", "concept": "C", **C_})
    add("C_brk", fC["bracket"], "alu", {"kind": "fixed", "concept": "C"})
    add("C_steel", fC["steel"], "steel", {"kind": "fixed", "concept": "C"})
    add("C_lpin", fC["latchpin"], "steel", {"kind": "latch", "concept": "C", "vec": [0, LATCH_PULL, 0]})
    add("D_halfL", mD["halfL"][:2], "wood", {"kind": "grip", "concept": "D", "type": "trans", "vec": [0, D_OPEN, 0]},
        flat=False)
    add("D_halfR", mD["halfR"][:2], "wood", {"kind": "grip", "concept": "D", "type": "trans", "vec": [0, -D_OPEN, 0]},
        flat=False)
    add("D_pinsL", mD["halfL"][2:], "steel", {"kind": "grip", "concept": "D", "type": "trans", "vec": [0, D_OPEN, 0]})
    add("D_pinsR", mD["halfR"][2:], "steel", {"kind": "grip", "concept": "D", "type": "trans", "vec": [0, -D_OPEN, 0]})
    add("D_blk", fD["bracket"], "alu", {"kind": "fixed", "concept": "D"})
    scene = {"objects": objs, "arm": {"cad_deg": R.ARM_CAD_DEG, "stop_deg": R.ARM_STOP_DEG},
             "trigger_face": R.TRIGGER_FACE}
    (SCN / "scene.json").write_text(json.dumps(scene), encoding="utf-8", newline="\n")
    print("scene objects:", len(objs), "->", SCN)


if __name__ == "__main__":
    main()
