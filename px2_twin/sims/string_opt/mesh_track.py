"""Primary string track of LeftCam past the R6 corner, as the CAD export mesh shows it (cam frame, mm, deg).

Why this file exists (audit STR-02.2 F1): the frozen snapshot 2026-11-29_baseline and HANDOFF 3.1 run the primary
R6 corner (pitch radius 6.0, groove bottom 4.5) from 180 to 61.9 deg about its centre. The LeftCam mesh of export
2026-11-30_v1, cut in the primary string plane, has that groove from 180 to about 131.8 deg only. Then comes a
straight flat about 23 mm long, tangent to the arc, then a corner of bottom radius about 6.5. A string that leaves
the cam past 131.8 deg therefore lies on the flat, not on an R6 arc.

The snapshot is frozen and is not edited. The corrected track lives here, in a new file:
`primary_track_mesh_2026-11-30_v1.json`, written by `python -m px2_twin.sims.string_opt.mesh_track --write`.
Provenance: read from a display tessellation, so `assumed` until the CAD lane reads the sketch (board task CAD-11).
Results solved on it are `simulated` on `assumed` geometry.

draw_force is not modified either. `primary_track("mesh")` swaps the cam polyline builder of draw_force for the
duration of one solve, in the calling process only. Inside the groove (leaving angle >= the arc end) the two tracks
are the same curve, so a solution whose brace and full-draw poses both leave inside the groove has the same energy,
peak, strain and fill on both.

The flat is given a large radius FLAT_RADIUS_MM instead of being exactly straight, so that the tangent point moves
continuously along it for the root finder (sagitta L^2 / 8R = 0.17 mm at 400). The picks are re-solved at 1600 to
show the result does not depend on it (map.md section 6).
"""

from __future__ import annotations

import argparse
import json
import math
from contextlib import contextmanager
from pathlib import Path

import numpy as np

import px2_twin.sims.draw_force.sim as _DF

TRACK_JSON = Path(__file__).with_name("primary_track_mesh_2026-11-30_v1.json")
MESH_STL = Path("data/cad_exports/2026-11-30_v1/meshes/LeftCam__Default.stl")
CORD_R = 1.5  # Ø3 string: pitch curve = groove bottom + 1.5
FLAT_RADIUS_MM = 400.0
_TWIN_BUILDER = _DF._build_cam_polylines


def read_from_mesh(stl: Path = MESH_STL, primary_z_B: float = 25.51, axle_z_B: float = 23.279,
                   c6=(-26.561, 7.372), r6_bottom: float = 4.5) -> dict:
    """Walk the cam outline in the primary string plane from the start of the R6 corner (180 deg) and return the
    end of the R6 groove, the flat that follows and a circle fit of the next corner. Needs trimesh."""
    import trimesh

    c6 = np.array(c6, float)
    m = trimesh.load(stl)
    sec = m.section(plane_origin=[0, 0, primary_z_B - axle_z_B], plane_normal=[0, 0, 1])
    big = max([np.asarray(d)[:, :2] for d in sec.discrete], key=lambda p: np.ptp(p[:, 0]) * np.ptp(p[:, 1]))
    n = len(big) - 1
    start = c6 + r6_bottom * np.array([-1.0, 0.0])
    i0 = int(np.argmin(np.hypot(*(big[:n] - start).T)))
    step = 1 if big[(i0 + 1) % n, 1] > big[i0, 1] else -1
    walk = np.array([big[(i0 + step * k) % n] for k in range(n)])
    d = walk - c6
    r, ang = np.hypot(d[:, 0], d[:, 1]), np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    on = np.where((np.abs(r[:60] - r6_bottom) < 0.03) & (ang[:60] > 90.0))[0]
    iend = int(on.max())  # last vertex on the R6 groove bottom
    # the flat: collinear vertices after the arc end
    k = iend + 1
    e0 = (walk[k] - walk[iend]) / np.hypot(*(walk[k] - walk[iend]))
    while k + 1 < n:
        v = walk[k + 1] - walk[k]
        if abs(e0[0] * v[1] - e0[1] * v[0]) / max(np.hypot(*v), 1e-12) > 0.02:
            break
        k += 1
    flat_a, flat_b = walk[iend], walk[k]
    e = (flat_b - flat_a) / np.hypot(*(flat_b - flat_a))
    # the corner after the flat: vertices while the outline keeps turning the same way by small steps
    # (the tessellation turns about 9 deg per facet); it ends where the outline turns sharply (an inside corner)
    def heading(i):
        v = walk[i + 1] - walk[i]
        return math.degrees(math.atan2(v[1], v[0]))

    seg, j, last = [walk[k]], k, None
    while j + 1 < n:
        if np.hypot(*(walk[j + 1] - walk[j])) > 0.05:  # slivers of the tessellation carry no direction
            h = heading(j)
            if last is not None and not (-20.0 < (h - last + 180.0) % 360.0 - 180.0 < 5.0):
                break
            last = h
        j += 1
        seg.append(walk[j])
    seg = np.array(seg)
    am = np.c_[2 * seg, np.ones(len(seg))]
    sol = np.linalg.lstsq(am, (seg**2).sum(1), rcond=None)[0]
    cc = sol[:2]
    rr = math.sqrt(sol[2] + cc @ cc)
    a0 = math.degrees(math.atan2(*(seg[0] - cc)[::-1]))
    a1 = math.degrees(math.atan2(*(seg[-1] - cc)[::-1]))
    return dict(
        source=f"{stl.as_posix()}, section at z_B {primary_z_B} (cam z {primary_z_B - axle_z_B:.3f})",
        provenance="assumed: read from a display tessellation, not from the sketch (CAD-11 reads the sketch)",
        r6_center=c6.tolist(), r6_bottom_mm=r6_bottom, r6_end_deg=float(ang[iend]),
        flat_from=flat_a.tolist(), flat_to=flat_b.tolist(), flat_len_mm=float(np.hypot(*(flat_b - flat_a))),
        flat_dir_deg=math.degrees(math.atan2(e[1], e[0])), r6_tangent_dir_at_end_deg=float(ang[iend]) - 90.0,
        corner_center=cc.tolist(), corner_bottom_r_mm=rr, corner_fit_points=int(len(seg)),
        corner_fit_residual_mm=float(np.abs(np.hypot(*(seg - cc).T) - rr).max()),
        corner_sweep_deg=float((a0 - a1) % 360.0),
    )


def load_track() -> dict:
    return json.loads(TRACK_JSON.read_text(encoding="utf-8"))


def mesh_primary_points(cam, step: float, flat_radius: float | None = None) -> np.ndarray:
    """The twin's primary polyline up to the mesh end of the R6 groove, then the flat and the next corner."""
    t = load_track()
    flat_radius = FLAT_RADIUS_MM if flat_radius is None else flat_radius
    (p1, s1, _), _ = _TWIN_BUILDER(cam, step)
    a2 = cam.primary_arcs[1]
    c6, r6, a_end = np.array(a2.center, float), float(a2.radius), float(t["r6_end_deg"])
    d = p1 - c6
    ang = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360.0
    arc_len_before = s1[-1] - abs(math.radians(a2.a1_deg - a2.a0_deg)) * r6  # path length where the R6 corner starts
    on6 = (np.abs(np.hypot(d[:, 0], d[:, 1]) - r6) < 1e-6) & (s1 > arc_len_before + 1e-9)
    q = p1[~(on6 & (ang < a_end))]
    n_a = np.array([math.cos(math.radians(a_end)), math.sin(math.radians(a_end))])
    e = np.array([n_a[1], -n_a[0]])  # tangent, toward decreasing angle
    pa = c6 + r6 * n_a
    rp = float(t["corner_bottom_r_mm"]) + CORD_R
    cc = np.array(t["corner_center"], float)
    length = float((cc + rp * n_a - pa) @ e)  # pitch flat, up to the tangency with the corner pitch circle
    cb = pa - flat_radius * n_a
    aa = math.radians(a_end) - np.linspace(0.0, length / flat_radius, max(2, int(length / step)))
    flat = np.c_[cb[0] + flat_radius * np.cos(aa), cb[1] + flat_radius * np.sin(aa)]
    n_e = np.array([math.cos(aa[-1]), math.sin(aa[-1])])
    c2 = flat[-1] - rp * n_e
    sweep = math.radians(min(float(t["corner_sweep_deg"]), 128.0))  # 128: past any direction a string can leave in
    ab = aa[-1] - np.linspace(0.0, sweep, max(2, int(sweep * rp / step)))
    arc = np.c_[c2[0] + rp * np.cos(ab), c2[1] + rp * np.sin(ab)]
    pts = np.vstack([q, pa[None, :], flat[1:], arc[1:]])
    ln = np.hypot(*np.diff(pts, axis=0).T)
    return pts[np.r_[True, ln > 1e-9]]


def build_mesh_polylines(cam, step: float = 0.05, flat_radius: float | None = None):
    """Same return shape as draw_force._build_cam_polylines; the cable track is the twin's, unchanged."""
    _, sec = _TWIN_BUILDER(cam, step)
    pts = mesh_primary_points(cam, step, flat_radius)
    dd = np.diff(pts, axis=0)
    ln = np.hypot(dd[:, 0], dd[:, 1])
    return (pts, np.r_[0.0, np.cumsum(ln)], -dd / ln[:, None]), sec


@contextmanager
def primary_track(name: str = "twin", flat_radius: float | None = None):
    """Use the named primary track ('twin' = frozen snapshot, 'mesh' = this file) for the solves inside the block."""
    if name == "twin":
        yield
        return
    if name != "mesh":
        raise ValueError(f"unknown primary track: {name}")
    _DF._build_cam_polylines = lambda cam, step=0.05: build_mesh_polylines(cam, step, flat_radius)
    try:
        yield
    finally:
        _DF._build_cam_polylines = _TWIN_BUILDER


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="write the json (refuses to overwrite)")
    a = ap.parse_args(argv)
    t = read_from_mesh()
    print(json.dumps(t, indent=1))
    if a.write:
        if TRACK_JSON.exists():
            raise SystemExit(f"{TRACK_JSON} exists; a new read goes in a new file")
        TRACK_JSON.write_text(json.dumps(t, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
