"""FE-KNOB geometry: CableKnob + M6x16 countersunk screw, revolved in gmsh OCC from the profile measured on the twin
GLB (px2_2026-12-04, CableKnob#1 / M6x16 Countersunk#1), placed on the twin knob axis so the field maps 1:1.

Profile (r from the knob axis, z in frame B), every value read off the twin vertices (docs/handoffs/FE-KNOB.md s1):
- CableKnob: disc R 7.5, z 18.0 .. 22.0; cable groove = torus, centre circle R 7.5 at z 20.0, section R 1.5
  (groove floor R 6.0, the groove meets the rim at z 18.5 / 21.5); bore R 3.2 from z 18.0 to 18.9; 90 deg
  countersink r = z - 15.7 from (3.2, 18.9) to (6.3, 22.0).
- M6x16 countersunk (ISO 10642): shank R 3.0, z 6.5 .. 18.7; head cone r = z - 15.7 from (3.0, 18.7) to (5.95, 21.65);
  rim R 6.1 to z 22.0, top R 5.6 at z 22.5; socket R 2.88 from z 19.2 to 22.5 (the twin draws it round).
The head cone and the countersink are the same cone (r = z - 15.7): the two bodies are fragmented so they share
the cone surface (bonded: the tightened 10.9 screw clamps the head in its seat, decision 2).
Bodies: 0 = CableKnob, 1 = M6 screw.
"""
from __future__ import annotations

import math


def _revolve(occ, pts, cx, cy):
    """Closed (r, z) polyline revolved 360 deg about the vertical axis through (cx, cy). Returns the volume tag."""
    p = [occ.addPoint(cx + r, cy, z) for r, z in pts]
    lines = [occ.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
    loop = occ.addCurveLoop(lines)
    s = occ.addPlaneSurface([loop])
    out = occ.revolve([(2, s)], cx, cy, 0.0, 0.0, 0.0, 1.0, 2 * math.pi)
    return [t for d, t in out if d == 3][0]


def _embed(gmsh, pts, tol: float = 2e-3):
    """Embed points (frame B, on the knob surface: twin GLB vertices) as mesh nodes, so the twin field check finds
    twin vertices that are FE nodes (decision 9). Each point goes on the surface it lies on (closest within tol)."""
    occ = gmsh.model.occ
    surfs = [t for _, t in gmsh.model.getEntities(2)]
    by_surf = {}
    for p in pts:
        best = None
        for t in surfs:
            q = gmsh.model.getClosestPoint(2, t, list(p))[0]
            dd = math.dist(q, p)
            if best is None or dd < best[0]:
                best = (dd, t, q)
        if best[0] <= tol:
            by_surf.setdefault(best[1], []).append(best[2])
    occ.synchronize()
    for t, qs in by_surf.items():
        tags = [occ.addPoint(*q) for q in qs]
        occ.synchronize()
        gmsh.model.mesh.embed(0, tags, 2, t)


def knob_and_screw(gmsh, cx: float = -188.18677, cy: float = 27.67687, screw: bool = True, embed=None):
    occ = gmsh.model.occ
    # knob profile without the groove, then cut the torus
    knob = _revolve(occ, [(3.2, 18.0), (7.5, 18.0), (7.5, 22.0), (6.3, 22.0), (3.2, 18.9)], cx, cy)
    tor = occ.addTorus(cx, cy, 20.0, 7.5, 1.5)
    kv, _ = occ.cut([(3, knob)], [(3, tor)])
    vols = list(kv)
    if screw:
        # screw: shank + cone + rim + top, minus the socket
        sp = [(0.0, 6.5), (3.0, 6.5), (3.0, 18.7), (5.95, 21.65), (6.1, 22.0), (5.6, 22.5), (2.88, 22.5),
              (2.88, 19.2), (0.0, 19.2)]
        sc = _revolve(occ, sp, cx, cy)
        vols.append((3, sc))
        occ.synchronize()
        frag, fmap = occ.fragment(vols[:1], vols[1:])
        occ.synchronize()
        # keep body order knob, screw
        knob_t = [t for d, t in fmap[0] if d == 3]
        screw_t = [t for d, t in fmap[1] if d == 3 and (3, t) not in [(3, k) for k in knob_t]]
        if len(knob_t) != 1 or len(screw_t) != 1:
            raise RuntimeError(f"fragment gave knob {knob_t}, screw {screw_t}")
    occ.synchronize()
    if embed:
        _embed(gmsh, embed)


def screw_only(gmsh, cx: float = -188.18677, cy: float = 27.67687):
    """The M6x16 countersunk screw alone (same profile as above), from OCC primitives (a revolve of a profile that runs
    along the axis gives a degenerate surface that gmsh cannot mesh)."""
    occ = gmsh.model.occ
    parts = [occ.addCylinder(cx, cy, 6.5, 0, 0, 12.2, 3.0),
             occ.addCone(cx, cy, 18.7, 0, 0, 2.95, 3.0, 5.95),
             occ.addCone(cx, cy, 21.65, 0, 0, 0.35, 5.95, 6.1),
             occ.addCone(cx, cy, 22.0, 0, 0, 0.5, 6.1, 5.6)]
    fused, _ = occ.fuse([(3, parts[0])], [(3, t) for t in parts[1:]])
    sock = occ.addCylinder(cx, cy, 19.2, 0, 0, 3.4, 2.88)
    occ.cut(fused, [(3, sock)])
    occ.synchronize()


def part_embedded(gmsh, part: str, embed=None, tol: float = 2e-3):  # noqa: C901
    """A twin part (tools.fe 'part' geometry: the GLB STL classified and re-parametrised) with points embedded as
    mesh nodes: the twin's own vertices, so the field check has twin vertices that are FE nodes (decision 9)."""
    from tools.fe.twin import build_part_geometry
    build_part_geometry(gmsh, {"part": part})
    if not embed:
        return
    surfs = [t for _, t in gmsh.model.getEntities(2)]
    curves = [t for _, t in gmsh.model.getEntities(1)]
    by_surf = {}
    for p in embed:
        # gmsh embeds points only inside a face: skip the twin vertices on (or next to) an edge
        if min(math.dist(gmsh.model.getClosestPoint(1, t, list(p))[0], p) for t in curves) < 0.05:
            continue
        best = None
        for t in surfs:
            q = gmsh.model.getClosestPoint(2, t, list(p))[0]
            dd = math.dist(q, p)
            if best is None or dd < best[0]:
                best = (dd, t, q)
        if best[0] <= tol:
            by_surf.setdefault(best[1], []).append(best[2])
    for t, qs in by_surf.items():
        tags = [gmsh.model.geo.addPoint(*q) for q in qs]
        gmsh.model.geo.synchronize()
        gmsh.model.mesh.embed(0, tags, 2, t)


def part_surface_kept(gmsh, part: str):
    """A twin part whose GLB triangles ARE the FE surface mesh (merged STL, one discrete volume, no
    re-parametrisation): every twin vertex is an FE node, so the field maps 1:1 (decision 9). Only for parts whose
    twin triangles are fine enough where the stress is (checked against the re-parametrised solve)."""
    from tools.fe.twin import part_stl
    gmsh.merge(str(part_stl(part)))
    s = [t for _, t in gmsh.model.getEntities(2)]
    loop = gmsh.model.geo.addSurfaceLoop(s)
    gmsh.model.geo.addVolume([loop])
    gmsh.model.geo.synchronize()
