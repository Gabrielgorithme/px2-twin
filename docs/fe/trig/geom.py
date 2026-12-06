"""Real-radius 3D OCC geometry builders in Frame B (mm) for FE-TRIG sub-models.

Sources:
- Nut: docs/fe/inputs/PX2_TriggerNut_D2-steel.step (ordered STEP, unchanged; SHA-256 26183262...).
- Nose dowel: docs/fe/inputs/3x10 Dowel.step, placed at B(-192.1337, 0, 15.1907) from CAD-D2/CAD-D4.
- Trigger halves: docs/fe/inputs/TriggerLeft.step, TriggerRight.step.
- Sear + roller axle: built as exact OCC solids from data/cad_snapshots/2026-12-03_CAD-D2_sear.json and
  docs/cad/CAD-D2/sear_readback.json (part frame = TRIG-FIX rest pose = latched CAD-D4 pose).
- Release block + Ø1 dowel: built as exact OCC solids from docs/cad/CAD-D3/trigger_d3_entities.json.
- Pivot pins: Ø3 x 24 cylinders at CAD-D4 pivot_B coordinates.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
INPUTS = REPO / "docs" / "fe" / "inputs"

NUT_STEP = INPUTS / "PX2_TriggerNut_D2-steel.step"
NUT_STEP_SHA256 = "26183262b974b765f7555e08bdeffcbc21c23fff48278a43d63b650b4b55c45b"
DOWEL_STEP = INPUTS / "3x10 Dowel.step"
TRIG_L_STEP = INPUTS / "TriggerLeft.step"
TRIG_R_STEP = INPUTS / "TriggerRight.step"

NUT_PIVOT_B = (-185.9867, 16.0000)
SEAR_PIVOT_B = (-195.4327, 9.5901)
TRIG_PIVOT_B = (-215.8867, 6.0000)

NUT_ANGLE_DEG = 0.749
TRIG_ANGLE_DEG = 1.5345558350306845

NOSE_DOWEL_B = (-192.1337, 15.1907)
SEAR_AXLE_B = (-201.86425, 0.65111)
SEAR_LOCK_PIN_B = (-199.47338, 11.06079)

# Catch-face normal (nut -> sear) and tangent (inboard along catch face) in B (x, z)
N_NS_XZ = (-0.0428, 0.9991)
T_NS_XZ = (0.9991, 0.0428)


def nut_step_sha256() -> str:
    return hashlib.sha256(NUT_STEP.read_bytes()).hexdigest()


def _nut_transform() -> list[float]:
    th = math.radians(NUT_ANGLE_DEG)
    c, s = math.cos(th), math.sin(th)
    px, pz = NUT_PIVOT_B
    return [c, -s, 0.0, px,
            0.0, 0.0, -1.0, 0.0,
            s, c, 0.0, pz,
            0.0, 0.0, 0.0, 1.0]


def _trig_transform() -> list[float]:
    phi = math.radians(TRIG_ANGLE_DEG)
    cp, sp = math.cos(phi), math.sin(phi)
    px, pz = TRIG_PIVOT_B
    return [cp, sp, 0.0, px,
            0.0, 0.0, 1.0, 5.25,
            sp, -cp, 0.0, pz,
            0.0, 0.0, 0.0, 1.0]


def _dowel_transform(tilt_mrad: float = 0.0) -> list[float]:
    """Place 3x10 Dowel.step (z in [-5, 5]) at NOSE_DOWEL_B along +y_B.

    For nonzero tilt_mrad, tilt in the (y_B, n_ns) plane about y = +3.3125 (the +y edge of the nut catch face)
    so the +y end remains at zero gap while the -y end opens by 6.625 * tilt_mrad * 1e-3 mm.
    """
    nx, nz = N_NS_XZ
    n_norm = math.hypot(nx, nz)
    nx, nz = nx / n_norm, nz / n_norm
    # Base orientation: x_B = x0 + x_p, y_B = z_p, z_B = z0 - y_p
    R0 = np.array([
        [1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0],
        [0.0, -1.0, 0.0],
    ])
    x0, z0 = NOSE_DOWEL_B
    p0 = np.array([x0, 0.0, z0])
    if abs(tilt_mrad) < 1e-12:
        T = np.eye(4)
        T[:3, :3] = R0
        T[:3, 3] = p0
        return T.ravel().tolist()

    # Rotate y_B axis by +alpha toward +n_ns around axis m = y_hat x n_ns
    # y_hat = [0, 1, 0], n = [nx, 0, nz] -> m = y_hat x n = [nz, 0, -nx]
    # For small alpha > 0: y' = y*cos(a) + n*sin(a), so at y = -3.3125, shift is -3.3125*sin(a) along n.
    # Instead pivot about (x0, +3.3125, z0) so y = +3.3125 stays tangent and y = -3.3125 lifts by +6.625*sin(a)!
    alpha = -tilt_mrad * 1e-3  # so at y=-3.3125, n-displacement is +6.625*|alpha| > 0 (gap opens)
    ca, sa = math.cos(alpha), math.sin(alpha)
    ax = np.array([nz, 0.0, -nx])  # unit axis perpendicular to y_B and n_ns
    K = np.array([[0.0, -ax[2], ax[1]], [ax[2], 0.0, -ax[0]], [-ax[1], ax[0], 0.0]])
    Ra = np.eye(3) + sa * K + (1.0 - ca) * (K @ K)
    piv = np.array([x0, 3.3125, z0])
    R = Ra @ R0
    t = piv + Ra @ (p0 - piv)
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t
    return T.ravel().tolist()


def add_nut(gmsh):
    e = gmsh.model.occ.importShapes(str(NUT_STEP))
    gmsh.model.occ.affineTransform(e, _nut_transform())
    return e


def add_nose_dowel(gmsh, tilt_mrad: float = 0.0):
    e = gmsh.model.occ.importShapes(str(DOWEL_STEP))
    gmsh.model.occ.affineTransform(e, _dowel_transform(tilt_mrad))
    return e


def add_pivot_pin(gmsh, x_b: float, z_b: float, length: float = 24.0, r: float = 1.5):
    return [(3, gmsh.model.occ.addCylinder(x_b, -length / 2.0, z_b, 0.0, length, 0.0, r))]


def _chain_segments(segs: list[dict]) -> list[dict]:
    segs = [dict(s) for s in segs]
    loop = [segs.pop(0)]
    end = np.array(loop[0]["b"], float)
    while segs:
        for i, s in enumerate(segs):
            if np.allclose(s["a"], end, atol=1e-5):
                loop.append(segs.pop(i))
                end = np.array(loop[-1]["b"], float)
                break
            if np.allclose(s["b"], end, atol=1e-5):
                s = segs.pop(i)
                s["a"], s["b"] = s["b"], s["a"]
                s["rev"] = not s.get("rev", False)
                loop.append(s)
                end = np.array(s["b"], float)
                break
        else:
            raise ValueError("Open contour in sear_readback.json")
    return loop


def _add_face_from_uv_loop(occ, loop: list[dict], y0: float, sx: float, sz: float) -> int:
    """Build a planar OCC face at y_B = y0 from sear sketch (u, v) segments (x = sx + v, z = sz - u)."""
    def to_b(uv):
        return (sx + float(uv[1]), y0, sz - float(uv[0]))

    def pt_tag(xyz, pts_cache):
        for p, t in pts_cache:
            if abs(p[0] - xyz[0]) < 1e-6 and abs(p[1] - xyz[1]) < 1e-6 and abs(p[2] - xyz[2]) < 1e-6:
                return t
        t = occ.addPoint(*xyz)
        pts_cache.append((xyz, t))
        return t

    pts_cache: list[tuple[tuple[float, float, float], int]] = []
    curves: list[int] = []
    for seg in loop:
        a_uv = np.array(seg["a"], float)
        b_uv = np.array(seg["b"], float)
        if seg["t"] == "line":
            pa = pt_tag(to_b(a_uv), pts_cache)
            pb = pt_tag(to_b(b_uv), pts_cache)
            curves.append(occ.addLine(pa, pb))
        else:
            c_uv = np.array(seg["c"], float)
            r = float(seg["r"])
            a0 = math.atan2(a_uv[1] - c_uv[1], a_uv[0] - c_uv[0])
            a1 = math.atan2(b_uv[1] - c_uv[1], b_uv[0] - c_uv[0])
            ccw = (seg["dir"] == 1) != seg.get("rev", False)
            sw = (a1 - a0) % (2.0 * math.pi)
            if not ccw:
                sw -= 2.0 * math.pi
            n_sub = max(1, int(math.ceil(abs(sw) / math.radians(120.0))))
            pc = occ.addPoint(*to_b(c_uv))
            prev = pt_tag(to_b(a_uv), pts_cache)
            for k in range(1, n_sub + 1):
                if k == n_sub:
                    nxt = pt_tag(to_b(b_uv), pts_cache)
                else:
                    ang = a0 + sw * (k / n_sub)
                    mid_uv = c_uv + r * np.array([math.cos(ang), math.sin(ang)])
                    nxt = occ.addPoint(*to_b(mid_uv))
                curves.append(occ.addCircleArc(prev, pc, nxt))
                prev = nxt
    wire = occ.addWire(curves)
    return occ.addPlaneSurface([wire])


def add_sear(gmsh, cheek_gap: float = 0.01):
    """Build exact 3-plate CAD-D2 Sear in Frame B, connected via the Ø1.5 lock pin across y in [-5.25, +5.25]."""
    occ = gmsh.model.occ
    rb = json.loads((REPO / "docs" / "cad" / "CAD-D2" / "sear_readback.json").read_text(encoding="utf-8"))
    sx, sz = SEAR_PIVOT_B

    # 1. Centre plate (y in [-3.5, +3.5])
    c_segs = rb["sketches"]["Sketch1"]["segs"]
    c_loop = _chain_segments([s for s in c_segs if s["t"] != "circle"])
    c_face = _add_face_from_uv_loop(occ, c_loop, -3.5, sx, sz)
    c_ext = occ.extrude([(2, c_face)], 0.0, 7.0, 0.0)
    centre = [e for e in c_ext if e[0] == 3]

    # Cut ForkSlotSketch (y in [-2.6, +2.6])
    f_segs = rb["sketches"]["ForkSlotSketch"]["segs"]
    f_loop = _chain_segments(f_segs)
    f_face = _add_face_from_uv_loop(occ, f_loop, -2.6, sx, sz)
    f_ext = occ.extrude([(2, f_face)], 0.0, 5.2, 0.0)
    f_solids = [e for e in f_ext if e[0] == 3]
    centre, _ = occ.cut(centre, f_solids)

    # 2. Cheeks (y in [3.5 + gap, 5.25] and [-5.25, -3.5 - gap])
    k_segs = rb["sketches"]["CheekSketch"]["segs"]
    k_loop = _chain_segments([s for s in k_segs if s["t"] != "circle"])
    cheek_t = 1.75 - cheek_gap
    kp_face = _add_face_from_uv_loop(occ, k_loop, 3.5 + cheek_gap, sx, sz)
    kp_ext = occ.extrude([(2, kp_face)], 0.0, cheek_t, 0.0)
    cheek_p = [e for e in kp_ext if e[0] == 3]

    km_face = _add_face_from_uv_loop(occ, k_loop, -5.25, sx, sz)
    km_ext = occ.extrude([(2, km_face)], 0.0, cheek_t, 0.0)
    cheek_m = [e for e in km_ext if e[0] == 3]

    # 3. Cut pivot (Ø3), nose dowel (Ø3), and axle (Ø2) holes; fuse Ø1.5 lock pin across y in [-5.25, +5.25]
    piv_cyl = [(3, occ.addCylinder(sx, -6.0, sz, 0.0, 12.0, 0.0, 1.5))]
    nose_cyl = [(3, occ.addCylinder(NOSE_DOWEL_B[0], -6.0, NOSE_DOWEL_B[1], 0.0, 12.0, 0.0, 1.5))]
    ax_cyl = [(3, occ.addCylinder(SEAR_AXLE_B[0], -4.0, SEAR_AXLE_B[1], 0.0, 8.0, 0.0, 1.0))]
    lock_pin = [(3, occ.addCylinder(SEAR_LOCK_PIN_B[0], -5.25, SEAR_LOCK_PIN_B[1], 0.0, 10.5, 0.0, 0.75))]

    all_plates, _ = occ.fuse(centre, cheek_p + cheek_m + lock_pin)
    sear_body, _ = occ.cut(all_plates, piv_cyl + nose_cyl + ax_cyl)
    return sear_body


def add_roller_axle(gmsh):
    return [(3, gmsh.model.occ.addCylinder(SEAR_AXLE_B[0], -3.5, SEAR_AXLE_B[1], 0.0, 7.0, 0.0, 1.0))]


def add_trigger_halves(gmsh):
    T = _trig_transform()
    el = gmsh.model.occ.importShapes(str(TRIG_L_STEP))
    gmsh.model.occ.affineTransform(el, T)
    er = gmsh.model.occ.importShapes(str(TRIG_R_STEP))
    gmsh.model.occ.affineTransform(er, T)
    return el, er


def add_release_block(gmsh):
    """Build TriggerReleaseBlock in Frame B from docs/cad/CAD-D3/trigger_d3_entities.json."""
    occ = gmsh.model.occ
    ent = json.loads((REPO / "docs" / "cad" / "CAD-D3" / "trigger_d3_entities.json").read_text(encoding="utf-8"))
    pts_cache: list[tuple[tuple[float, float], int]] = []

    def ptag(xy):
        x, y = float(xy[0]), float(xy[1])
        for (px, py), t in pts_cache:
            if abs(px - x) < 1e-6 and abs(py - y) < 1e-6:
                return t
        t = occ.addPoint(x, y, -8.75)
        pts_cache.append(((x, y), t))
        return t

    curves = []
    for seg in ent["block"]:
        p0 = ptag(seg["p0"])
        p1 = ptag(seg["p1"])
        if seg["t"] == "line":
            curves.append(occ.addLine(p0, p1))
        else:
            cx, cy = float(seg["c"][0]), float(seg["c"][1])
            pc = occ.addPoint(cx, cy, -8.75)
            curves.append(occ.addCircleArc(p0, pc, p1))
    wire = occ.addWire(curves)
    face = occ.addPlaneSurface([wire])
    ext = occ.extrude([(2, face)], 0.0, 0.0, 7.0)  # z_p in [-8.75, -1.75] -> y_B in [-3.5, +3.5]
    blk = [e for e in ext if e[0] == 3]
    px, py = ent["pin_centre"]
    hole = [(3, occ.addCylinder(px, py, -9.0, 0.0, 0.0, 7.5, 0.525))]  # Ø1.05 through hole
    blk, _ = occ.cut(blk, hole)
    # Remove any leftover 0D/1D/2D construction entities before transform
    pts_1d_2d = [e for e in occ.getEntities() if e[0] < 3]
    if pts_1d_2d:
        occ.remove(pts_1d_2d, recursive=False)
    occ.affineTransform(blk, _trig_transform())
    return blk


def add_block_dowel(gmsh):
    # Place directly along y_B in [-4.65, +4.65] at pin_centre_B (TriggerBlockDowel#1 GLB centre (-198.076, -0.856))
    ent = json.loads((REPO / "docs" / "cad" / "CAD-D3" / "trigger_d3_entities.json").read_text(encoding="utf-8"))
    px, pz = ent["pin_centre_B"]
    # TriggerLeft.step uses pivot -215.8867 vs -215.89 in trigger_d3_entities.json (+0.0033 mm in x)
    px = px + (TRIG_PIVOT_B[0] - (-215.89))
    return [(3, gmsh.model.occ.addCylinder(px, -4.65, pz, 0.0, 9.30, 0.0, 0.50))]


def add_contact_nose_block(gmsh, edge_break: float = 0.10):
    """Local 3D catch-nose block matching TRIG-NUT §6 row 4 & §6.1:
    width 6.625 mm (y in [-3.3125, +3.3125]) with 0.10 x 45 deg side chamfers along the catch-face edges,
    leaving a 6.425 mm flat contact width (TRIG-CHK1 used 6.40 mm) tangent to 3x10 Dowel at (-192.0683, y, 13.6922).
    """
    occ = gmsh.model.occ
    # Catch face line from TRIG-NUT §6 row 4: (-193.4123, 13.6335) -> (-190.1701, 13.7751)
    p0 = np.array([-193.4123, 13.6335])
    p1 = np.array([-190.1701, 13.7751])
    t = (p1 - p0) / np.linalg.norm(p1 - p0)
    n = np.array([-t[1], t[0]])
    if n[1] < 0:
        n = -n
    c_xz = NOSE_DOWEL_B - 1.5 * n  # (-192.0683, 13.6922)
    # Build block in (s, n) around c_xz: s in [-1.5, +1.5], depth d in [-3.0, 0.0] along n, extruded y in [-3.3125, +3.3125]
    # Then chamfer the two y-edges along the top catch face by edge_break x 45 deg!
    s0, s1 = -1.3, 1.8
    d_depth = 2.8
    corners_xz = [
        c_xz + s0 * t - d_depth * n,
        c_xz + s1 * t - d_depth * n,
        c_xz + s1 * t,
        c_xz + s0 * t,
    ]
    pts = [occ.addPoint(float(x), -3.3125, float(z)) for x, z in corners_xz]
    lines = [occ.addLine(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    face = occ.addPlaneSurface([occ.addWire(lines)])
    ext = occ.extrude([(2, face)], 0.0, 6.625, 0.0)
    blk = [e for e in ext if e[0] == 3]
    if edge_break > 0:
        # Cut 45-degree edge-break prisms at y = +-3.3125 along the catch face (n = 0)
        eb = edge_break
        for y_sign in (-1.0, 1.0):
            y_face = y_sign * 3.3125
            # Triangle in (y, n) extruded along t
            # At y_face: n from -eb to +0.2; inward eb: n = 0
            q_pts = [
                occ.addPoint(float(c_xz[0] + (s0 - 0.5) * t[0]), float(y_face + y_sign * 0.1), float(c_xz[1] + (s0 - 0.5) * t[1])),
                occ.addPoint(float(c_xz[0] + (s0 - 0.5) * t[0] + 0.2 * n[0]), float(y_face + y_sign * 0.1), float(c_xz[1] + (s0 - 0.5) * t[1] + 0.2 * n[1])),
                occ.addPoint(float(c_xz[0] + (s0 - 0.5) * t[0] - eb * n[0]), float(y_face), float(c_xz[1] + (s0 - 0.5) * t[1] - eb * n[1])),
                occ.addPoint(float(c_xz[0] + (s0 - 0.5) * t[0] + 0.2 * n[0]), float(y_face - y_sign * eb), float(c_xz[1] + (s0 - 0.5) * t[1] + 0.2 * n[1])),
            ]
            # Wait: simplest chamfer cut is triangle (y_face, n=0), (y_face, n=-eb), (y_face - y_sign*eb, n=0) extended slightly outward
            tri = [
                occ.addPoint(float(c_xz[0] + (s0 - 0.5) * t[0] + 0.1 * n[0]), float(y_face + y_sign * 0.1), float(c_xz[1] + (s0 - 0.5) * t[1] + 0.1 * n[1])),
                occ.addPoint(float(c_xz[0] + (s0 - 0.5) * t[0] - eb * n[0]), float(y_face + y_sign * 0.1), float(c_xz[1] + (s0 - 0.5) * t[1] - eb * n[1])),
                occ.addPoint(float(c_xz[0] + (s0 - 0.5) * t[0] + 0.1 * n[0]), float(y_face - y_sign * (eb + 0.1)), float(c_xz[1] + (s0 - 0.5) * t[1] + 0.1 * n[1])),
            ]
            # Wait: line from (y_face, -eb) to (y_face - y_sign*eb, 0) has slope |dn/dy| = 1!
            # Check point (y_face - y_sign*eb, n=0): lies on line between (y_face, -eb) and (y_face - y_sign*(eb+0.1), +0.1)!
            tlines = [occ.addLine(tri[i], tri[(i + 1) % 3]) for i in range(3)]
            tface = occ.addPlaneSurface([occ.addWire(tlines)])
            L_ext = s1 - s0 + 1.0
            prism = [e for e in occ.extrude([(2, tface)], float(L_ext * t[0]), 0.0, float(L_ext * t[1])) if e[0] == 3]
            blk, _ = occ.cut(blk, prism)
    return blk


def verify_geometry() -> dict:
    """Verify nut STEP SHA-256 and check every OCC part's volume and Frame-B box against twin/CAD snapshots."""
    import gmsh
    from tools.fe import twin

    sha = nut_step_sha256()
    assert sha == NUT_STEP_SHA256, f"Nut STEP SHA mismatch: {sha} != {NUT_STEP_SHA256}"

    checks = {}
    specs = [
        ("NutV2#1", add_nut),
        ("Sear#1", add_sear),
        ("TriggerReleaseBlock#1", add_release_block),
        ("TriggerBlockDowel#1", add_block_dowel),
        ("SearRollerAxle#1", add_roller_axle),
        ("TriggerPivotPin#1", lambda g: add_pivot_pin(g, *NUT_PIVOT_B)),
        ("TriggerPivotPin#2", lambda g: add_pivot_pin(g, *SEAR_PIVOT_B)),
        ("TriggerPivotPin#3", lambda g: add_pivot_pin(g, *TRIG_PIVOT_B)),
    ]
    for name, fn in specs:
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        ents = fn(gmsh)
        gmsh.model.occ.synchronize()
        vol = sum(gmsh.model.occ.getMass(3, t) for _, t in ents)
        bbs = np.array([gmsh.model.getBoundingBox(3, t) for _, t in ents])
        bb = np.r_[bbs[:, :3].min(0), bbs[:, 3:].max(0)]
        gmsh.finalize()
        m = twin.part_mesh(name)
        glb_bb = np.r_[m.bounds[0], m.bounds[1]]
        diff_bb = float(np.max(np.abs(bb - glb_bb)))
        checks[name] = {
            "occ_vol_mm3": round(vol, 3),
            "glb_vol_mm3": round(float(m.volume), 3),
            "occ_bb": [round(float(x), 3) for x in bb],
            "glb_bb": [round(float(x), 3) for x in glb_bb],
            "max_bb_diff_mm": round(diff_bb, 4),
        }

    # Trigger halves (check meshed surface vertices to avoid loose rotated OCC B-spline AABB)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    el, er = add_trigger_halves(gmsh)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 2.0)
    gmsh.model.mesh.generate(2)
    for name, ents in (("TriggerLeft#1", el), ("TriggerRight#1", er)):
        vol = sum(gmsh.model.occ.getMass(3, t) for _, t in ents)
        # Collect surface nodes on the volume's boundary faces
        _, bnd = gmsh.model.getAdjacencies(3, ents[0][1])
        pts = np.vstack([gmsh.model.mesh.getNodes(2, s, includeBoundary=True)[1].reshape(-1, 3) for s in bnd])
        bb = np.r_[pts.min(0), pts.max(0)]
        m = twin.part_mesh(name)
        glb_bb = np.r_[m.bounds[0], m.bounds[1]]
        checks[name] = {
            "occ_vol_mm3": round(vol, 3),
            "glb_vol_mm3": round(float(m.volume), 3),
            "occ_bb": [round(float(x), 3) for x in bb],
            "glb_bb": [round(float(x), 3) for x in glb_bb],
            "max_bb_diff_mm": round(float(np.max(np.abs(bb - glb_bb))), 4),
        }
    gmsh.finalize()

    # Contact nose block + dowel check
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    cb = add_contact_nose_block(gmsh)
    gmsh.model.occ.synchronize()
    cb_bb = gmsh.model.getBoundingBox(3, cb[0][1])
    checks["contact_nose_block"] = {"occ_vol_mm3": round(gmsh.model.occ.getMass(3, cb[0][1]), 3),
                                    "occ_bb": [round(float(x), 3) for x in cb_bb]}
    gmsh.finalize()

    for tilt in (0.0, 0.69, 1.3):
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        d_ent = add_nose_dowel(gmsh, tilt_mrad=tilt)
        gmsh.model.occ.synchronize()
        bb_d = gmsh.model.getBoundingBox(3, d_ent[0][1])
        gmsh.finalize()
        checks[f"nose_dowel_tilt_{tilt}"] = {"occ_bb": [round(float(x), 4) for x in bb_d]}

    checks["nut_step_sha256"] = sha
    return checks


if __name__ == "__main__":
    print(json.dumps(verify_geometry(), indent=1))
