"""CAM-STRONGER: the trial shapes, built with OpenCASCADE (gmsh) on the STEP of Gabriel's current LeftCam.

Base: docs/fe/inputs/LeftCam_FLOOR_rampdown.step, proved equal to his saved LeftCam (sha ff360b5a...) face for face by
GAB-CAM-EDIT. Part frame, mm, axle at (0, 0), +z = string side.

Cable pad (`pad`): the plate's cable-side face, z 0 today, comes down to z_pad between the hub and the H1 boss. At -0.6
it is flush with the upper wall of the two cable grooves, so the 0.6 mm steps at the H1 root and at the hub vanish. Its
two open ends (x_end toward the big window, y_end beside the hub) run out in an arc r_end (a ball or a round mill).
String floor (`post`): "flat" fills the string-side pocket, z 0.1 today, to z 0.6 (the track floor's plane); "blend"
leaves it and puts a wide low blend R4 + R0.2 round the string post.

  python docs/cam_stronger/shapes.py            writes the STEPs of SHAPES to docs/fe/inputs/LeftCam_STRONGER_<tag>.step
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BASE = "docs/fe/inputs/LeftCam_FLOOR_rampdown.step"
H1 = (-8.1149, 21.3320)
POST = (12.5805, 8.5594)

SHAPES: dict[str, dict] = {
    "s1": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0), post="flat"),
    "s2": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0), post="blend"),
    "s3": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0), post="flat", y_flat=-12.5),
    "s5": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0), post="blend"),
    # s5 + the lower end of the string floor filled to z 0.6 (y <= -6, clear of the string's leg): the 0.1 mm thin edge there
    "s6": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0), post="blend", low=dict(y_end=-6.0, r_end=3.0)),
    # s6 with the pad running out over R3 toward the string post (full height up to x 0.4), so that it does not end in a
    # sharp inside corner against the plate's deep part at (1.6, 11.3): 490 MPa there on s5's fine mesh
    "s7": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0, x_right=0.4), post="blend", low=dict(y_end=-6.0, r_end=3.0)),
    # s7 with the post blend at R8 instead of R4 (same 0.5 mm height): the post foot was s7's highest spot
    "s8": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0, x_right=0.4), post="blend", R_post=8.0, low=dict(y_end=-6.0, r_end=3.0)),
    # s8 with the raised floor's R0.5 round against the lobe wall opened to R1.5 where the wall curls round the hub (y 8.5 to
    # 13.5, far from the string), fading back to R0.5 at both ends: stiffens the neck over s8's highest spot, the hub step
    "s9": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0, x_right=0.4), post="blend", R_post=8.0, low=dict(y_end=-6.0, r_end=3.0), lobe=1.5),
    # s9 with the pad running out 0.4 mm later and today's R4 + R0.2 hub blend carried on along the hub to the window's tip:
    # the run-out of s7 to s9 uncovered a sharp 0.15-0.25 mm step at the hub (337 MPa at (0.58, 11.17, -0.48) once refined)
    "s10": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0, x_right=0.8), post="blend", R_post=8.0, low=dict(y_end=-6.0, r_end=3.0), lobe=1.5, toe=0.2),
    # s10 with a gentler run-out toward the window's tip (R10) and R4 + R0.4 at the hub there: s10 read 222 then 262 MPa at
    # (0.91, 11.20, -0.52) on the two meshes, where its steep R3 run-out crosses the R0.2
    "s11": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0, x_right=0.8, r_right=10.0), post="blend", R_post=8.0, low=dict(y_end=-6.0, r_end=3.0), lobe=1.5, toe=0.4),
    # s11 with a plain R4 at the hub there (r 0: it leaves the hub's edge at 32 deg, not square): s11 kept climbing with the mesh
    # at (0.95, 11.2, -0.55), 207 / 242 / 266 MPa at h 0.06 / 0.04 / 0.025: a sharp valley between the run-out and the small round
    "s12": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0, x_right=0.8, r_right=10.0), post="blend", R_post=8.0, low=dict(y_end=-6.0, r_end=3.0), lobe=1.5, toe=0.0),
    # s12 put 499 MPa into the square end of the cable groove at (1.61, 11.27, -0.6), like s5: the metal must be off z -0.6 there.
    # s13 = s11's R4 + R0.4 foot, R3 run-out, starting at x 1.15, nearer the window's tip where less load passes
    "s13": dict(pad=dict(z=-0.6, x_end=-15.5, y_end=5.6, r_end=3.0, x_right=1.15), post="blend", R_post=8.0, low=dict(y_end=-6.0, r_end=3.0), lobe=1.5, toe=0.4),
    "s4": dict(pad=dict(z=-0.5, x_end=-15.5, y_end=5.6, r_end=3.0), post="flat", y_flat=-12.5),
}


SHAPES["cad"] = SHAPES["cad_r03"] = SHAPES["cad_r02"] = SHAPES["cad_r02g"] = dict(SHAPES["s13"])          # CAM-STRONGER-CAD: s13 as SolidWorks features; its file is the export of his LeftCam


def step_of(tag: str) -> str:
    """The trial's file; s5 to s13 are .brep (gmsh's STEP writer crashes on those unions; same solid, OpenCASCADE's own format).
    tools/fe hashes the path, not the content: a changed shape needs a new tag."""
    if tag == "cad":                                    # the SolidWorks export of CAM-STRONGER-CAD, not built here
        return "docs/fe/inputs/LeftCam_2026-12-23.step"
    if tag in ("cad_r03", "cad_r02", "cad_r02g"):       # the same with a R0.3 / R0.2 round on the run-out's sharp inside corner; g: + R0.1 at the cable groove's end corner (study only)
        return f"docs/fe/inputs/LeftCam_2026-12-23_{tag[4:]}.step"
    ext = "brep" if tag in ("s5", "s6", "s7", "s8", "s9", "s10", "s11", "s12", "s13") else "step"
    return BASE if tag == "today" else f"docs/fe/inputs/LeftCam_STRONGER_{tag}.{ext}"


def _section(occ, cam, z, x0, y0, x1, y1):
    """The plate's own cross-section at height z inside a rectangle: planar faces with the exact CAD outline."""
    r = occ.addRectangle(x0, y0, z, x1 - x0, y1 - y0)
    out, _ = occ.intersect([(2, r)], [cam], removeObject=True, removeTool=False)
    return [d for d in out if d[0] == 2]


def _profile(occ, pts_lines, axis_vec):
    """Solid from a closed (points, segments) profile extruded along axis_vec; a segment is a line or (centre) arc."""
    P = [occ.addPoint(*p) for p in pts_lines["p"]]
    cu = []
    for a, b, c in pts_lines["s"]:
        cu.append(occ.addLine(P[a], P[b]) if c is None else occ.addCircleArc(P[a], occ.addPoint(*c), P[b]))
    f = occ.addPlaneSurface([occ.addCurveLoop(cu)])
    return [d for d in occ.extrude([(2, f)], *axis_vec) if d[0] == 3]


def _pad(occ, cam, p):
    z, r = p["z"], p["r_end"]
    h = -z
    run = math.sqrt(2 * r * h - h * h)     # the arc is tangent to z 0 and rises to the pad's face over this length
    x0, y0 = p["x_end"], p["y_end"]         # where the full-height pad starts
    # the plate's outline: at z 0.25 on the string window's side (raised floor), at z 1.2 on the big window's side, whose
    # R1 edge round (z 0..1) is filled there; the CAD puts the same round on the pad's edge
    top = 1.2
    s1 = _section(occ, cam, 0.25, x0 - run, y0 - run, 6.0, 24.0)
    s2 = _section(occ, cam, top, x0 - run, y0 - run, -5.0, 24.0)
    prism = [d for d in occ.extrude(s1, 0, 0, z - 0.25) + occ.extrude(s2, 0, 0, z - top) if d[0] == 3]
    def prof(c, far, along):
        def pt(s, zz, o):
            return (s, o, zz) if along == "y" else (o, s, zz)
        o = -10.0 if along == "y" else -30.0
        p_ = [pt(c - run, 0, o), pt(c, z, o), pt(far, z, o), pt(far, top + 1, o), pt(c - run, top + 1, o)]
        s_ = [(0, 1, pt(c - run, -r, o)), (1, 2, None), (2, 3, None), (3, 4, None), (4, 0, None)]
        return _profile(occ, dict(p=p_, s=s_), (0, 60, 0) if along == "y" else (60, 0, 0))
    if p.get("x_right") is None:
        a = prof(x0, 20.0, "y")
    else:                                    # third run-out, toward +x
        xr = p["x_right"]
        rr = p.get("r_right", r)
        run_r = math.sqrt(2 * rr * h - h * h)
        q = lambda x, zz: (x, -10.0, zz)  # noqa: E731
        a = _profile(occ, dict(p=[q(x0 - run, 0), q(x0, z), q(xr, z), q(xr + run_r, 0), q(xr + run_r, top + 1), q(x0 - run, top + 1)],
                               s=[(0, 1, q(x0 - run, -r)), (1, 2, None), (2, 3, q(xr + run_r, -rr)), (3, 4, None), (4, 5, None), (5, 0, None)]),
                     (0, 60, 0))
    b = prof(y0, 40.0, "x")
    if len(prism) > 1:
        prism = occ.fuse(prism[:1], prism[1:])[0]
    out, _ = occ.intersect(prism, a)
    out, _ = occ.intersect(out, b)
    return [d for d in out if d[0] == 3]


def _low(occ, cam, p):
    """String floor z 0.1 -> 0.6 for y <= y_end, running out over an R3 arc toward the post."""
    r, h, y1 = p["r_end"], 0.5, p["y_end"]
    run = math.sqrt(2 * r * h - h * h)
    sec = _section(occ, cam, 0.05, 3.0, -12.5, 12.0, y1 + run)
    pr = [d for d in occ.extrude(sec, 0, 0, 0.55) if d[0] == 3]
    def q(y, z):
        return (0.0, y, z)
    a = _profile(occ, dict(p=[q(y1 + run, 0.1), q(y1, 0.6), q(-14, 0.6), q(-14, 0.0), q(y1 + run, 0.0)],
                           s=[(0, 1, q(y1 + run, 0.1 + r)), (1, 2, None), (2, 3, None), (3, 4, None), (4, 0, None)]), (14, 0, 0))
    out, _ = occ.intersect(pr, a)
    return [d for d in out if d[0] == 3]


def _post(occ, cam, kind, y_flat=-11.5, R=4.0):
    z0, z1 = 0.1, 0.6
    if kind == "flat":
        sec = _section(occ, cam, 0.05, 0.0, y_flat, 18.0, 13.5)
        return [d for d in occ.extrude(sec, 0, 0, z1 - 0.05) if d[0] == 3]
    # R (4, s8: 8) tangent to the floor, then R0.2 up to the wall (R4.0 post) at z 0.6, as the hub blend
    r = 0.2
    zc, rc = z1, POST_R + r                                  # small arc's centre (radius from the post axis, z)
    ZC = z0 + R
    dz = ZC - zc
    RC = rc + math.sqrt((R - r) ** 2 - dz ** 2)              # large arc's centre: R - r from the small one (inner tangent)
    ux, uz = (rc - RC) / (R - r), (zc - ZC) / (R - r)
    T = (RC + R * ux, ZC + R * uz)                           # tangent point
    def q(rr, zz):
        return (POST[0] + rr, POST[1], zz)
    prof = dict(p=[q(RC, z0), q(*T), q(POST_R, zc), q(3.6, zc), q(3.6, 0.05), q(RC, 0.05)],
                s=[(0, 1, q(RC, ZC)), (1, 2, q(rc, zc)), (2, 3, None), (3, 4, None), (4, 5, None), (5, 0, None)])
    P = [occ.addPoint(*p) for p in prof["p"]]
    cu = [occ.addLine(P[a], P[b]) if c is None else occ.addCircleArc(P[a], occ.addPoint(*c), P[b]) for a, b, c in prof["s"]]
    f = occ.addPlaneSurface([occ.addCurveLoop(cu)])
    ring = [d for d in occ.revolve([(2, f)], POST[0], POST[1], 0, 0, 0, 1, 2 * math.pi) if d[0] == 3]
    sec = _section(occ, cam, 0.05, 0.0, -11.5, 18.0, 13.5)
    pr = [d for d in occ.extrude(sec, 0, 0, z1 - 0.05) if d[0] == 3]
    out, _ = occ.intersect(ring, pr)
    return [d for d in out if d[0] == 3]


POST_R = 4.0
LOBE_C, LOBE_R = (0.864509, 11.467459), 4.0        # the lobe wall's arc, part frame (from the STEP's own edge)


def _toe(occ, cam, r):
    """R4 (+ r at the hub, 0 = none) from the plate's underside z 0 to the hub's edge at z -0.6, along that edge's straight part."""
    R, z1 = 4.0, -0.6
    p0, u, L = (-1.0, 10.9591), (math.cos(0.119248), math.sin(0.119248)), 3.2           # hub edge (-1.310, 10.922) - (1.636, 11.275)
    RC = r + math.sqrt((R - r) ** 2 - (R + z1) ** 2)              # large arc's centre, distance out of the hub edge
    ux, uz = (r - RC) / (R - r), (z1 + R) / (R - r)
    def q(o, z):
        return occ.addPoint(p0[0] - u[1] * o, p0[1] + u[0] * o, z)
    A, T, D = q(RC, 0), q(RC + R * ux, -R + R * uz), q(0, z1)
    B, C = q(-0.4, z1), q(-0.4, 0.2)
    E = q(RC, 0.2)
    cu = [occ.addCircleArc(A, q(RC, -R), D)] if r == 0 else [occ.addCircleArc(A, q(RC, -R), T), occ.addCircleArc(T, q(r, z1), D)]
    cu += [occ.addLine(D, B), occ.addLine(B, C), occ.addLine(C, E), occ.addLine(E, A)]
    f = occ.addPlaneSurface([occ.addCurveLoop(cu)])
    bar = [d for d in occ.extrude([(2, f)], u[0] * L, u[1] * L, 0) if d[0] == 3]
    sec = _section(occ, cam, 0.25, -2.0, 10.0, 2.3, 13.5)
    pr = [d for d in occ.extrude(sec, 0, 0, z1 - 0.25) if d[0] == 3]
    out, _ = occ.intersect(bar, pr)
    return [d for d in out if d[0] == 3]


def _lobe(occ, R):
    """Variable round, floor z 0.6 to the lobe wall: R along the arc, R0.45 at the ends (inside today's R0.5 round)."""
    a0, a1, r0, z0 = math.radians(158.2), math.radians(240.0), 0.45, 0.6
    wires = []
    for i in range(13):
        t = i / 12
        f = min(1.0, min(t, 1 - t) / 0.3)
        rr = r0 + (R - r0) * f * f * (3 - 2 * f)
        a = a0 + t * (a1 - a0)
        def q(off, z):                      # off = distance out of the wall, toward the arc's centre
            return occ.addPoint(LOBE_C[0] + (LOBE_R - off) * math.cos(a), LOBE_C[1] + (LOBE_R - off) * math.sin(a), z)
        A, B, C, D, E = q(-0.4, 0.3), q(rr, 0.3), q(rr, z0), q(0.0, z0 + rr), q(-0.4, z0 + rr)
        cu = [occ.addLine(A, B), occ.addLine(B, C), occ.addCircleArc(C, q(rr, z0 + rr), D), occ.addLine(D, E), occ.addLine(E, A)]
        wires.append(occ.addWire(cu))
    return [d for d in occ.addThruSections(wires, makeSolid=True) if d[0] == 3]


def build(tag: str, out: str | None = None, base: str | None = None, parts: str = "pad,post") -> dict:
    import gmsh
    s = SHAPES[tag]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        cam = occ.importShapes(str(REPO / (base or BASE)))[0]
        v0 = occ.getMass(*cam)
        adds = []
        if s.get("pad") and "pad" in parts:
            adds += _pad(occ, cam, s["pad"])
        if s.get("post") and "post" in parts:
            adds += _post(occ, cam, s["post"], s.get("y_flat", -11.5), s.get("R_post", 4.0))
        if s.get("low") and "post" in parts:
            adds += _low(occ, cam, s["low"])
        if s.get("lobe"):
            adds += _lobe(occ, s["lobe"])
        if s.get("toe") is not None:
            adds += _toe(occ, cam, s["toe"])
        av = [round(occ.getMass(*a), 3) for a in adds]
        res, _ = occ.fuse([cam], adds)
        vols = [d for d in res if d[0] == 3]
        occ.synchronize()
        b = {d for k in (2, 1, 0) for d in gmsh.model.getBoundary(vols, oriented=False, combined=False)} if vols else set()
        faces = {abs(t) for _, t in b}
        for d in gmsh.model.getEntities(2):                 # helper faces, curves, points: only the solid is exported
            if d[1] not in faces:
                occ.remove([d], recursive=True)
        occ.synchronize()
        used = {d for d in gmsh.model.getBoundary(gmsh.model.getBoundary(vols, oriented=False, combined=False), oriented=False, combined=False)}
        for d in gmsh.model.getEntities(1):
            if d not in used:
                occ.remove([d], recursive=True)
        pts = set(gmsh.model.getBoundary(vols, oriented=False, combined=False, recursive=True))
        for d in gmsh.model.getEntities(0):
            if d not in pts:
                occ.remove([d])
        occ.synchronize()
        info = dict(tag=tag, bodies=len(vols), volume_mm3=round(sum(occ.getMass(*d) for d in vols), 3), base_mm3=round(v0, 3),
                    added_solids_mm3=av, faces=len(gmsh.model.getBoundary(vols, oriented=False)))
        I = occ.getMatrixOfInertia(*vols[0])
        com = occ.getCenterOfMass(*vols[0])
        rho = 2.81e-3
        m = info["volume_mm3"] * rho
        info.update(mass_g=round(m, 4), Izz_axle_gmm2=round(I[8] * rho + m * (com[0] ** 2 + com[1] ** 2), 2),
                    com_mm=[round(c, 4) for c in com], bbox=[round(v, 3) for v in occ.getBoundingBox(*vols[0])])
        gmsh.write(str(REPO / (out or step_of(tag))))
        return info
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    f = Path(__file__).with_name("shapes.json")
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for t in (sys.argv[1].split(",") if len(sys.argv) > 1 else SHAPES):
        res[t] = build(t)
        print(json.dumps(res[t]), flush=True)
        f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
