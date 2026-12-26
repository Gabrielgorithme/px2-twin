"""DRYFIRE-HITS: what stands behind the string, for docs/dryfire/swing/model.py with `behind` on.

    python -m docs.dryfire.hits.behind        prints the outlines' check and the arm's numbers

arm      BoltHoldArm on its hinge (B -206.0, 35.5), a stiff body that the string can lift against its spring: 66 N mm on its stop, 3.7 N mm/deg
         (docs/cad/BOLT-G_design.md 3.3, assumed). Outline: his CAD's, by px2_twin/cad_outline.py. Turns until its body meets the stop dowel.
fixed    every other part that stands behind x -178 at a few places y across the bow, cut from the same CAD export at that y.
Left out: the nut and the sear (they turn when the bow is fired) and the bracket's upright ear (y -6 to -3.5, one side only). Without them the
string gets as far back as it can or further. The bolt is absent. Frame B, m here."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from px2_twin import cad_outline
from px2_twin.sims.bolt import guide_real

SET = guide_real.MESH_SET
CACHE = Path(__file__).resolve().parents[3] / "scratch" / "settle" / f"behind_{SET}.npz"
Y = (0.75e-3, 0.75e-3, 4.5e-3, 11.5e-3, 17.5e-3, 30e-3, 45e-3)  # the arm (middle of its half), then the fixed parts
STEP = 2e-4
PIVOT = (-206.0e-3, 35.5e-3)
ARM = "BoltHoldArm#1"
SKIP = ("Bolt", "NutV2", "Sear", "Load", "Preload", "BoltGuide")  # BoltHoldBracket is put back below
DECK = ("SliderBody_MidPlateV2#1", "IgliCoating#1", "SliderBody_OutPlateV2#1")
SPRING, RATE = 66e-3, 3.7e-3 * 180 / math.pi  # N m, N m/rad
K_STOP, R_STOP, ZETA = 5e6, 2.5e-3, 0.1  # set screw on the stop dowel (assumed)


def scene():
    import trimesh

    return trimesh.load(cad_outline.REPO / "data" / "meshes" / SET / "px2.glb", force="scene")


def part(sc, n: str):
    T, g = sc.graph[n]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    return m


def cut(m, y: float):
    """Area of the part in the plane y (mm)."""
    import shapely

    s = m.section([0, 1, 0], [0, y, 0])
    if s is None:
        return shapely.Polygon()
    g = shapely.Polygon()
    for loop in s.discrete:  # holes filled: the string can't get into them
        if len(loop) > 3:
            g = g.union(shapely.Polygon(loop[:, [0, 2]]).buffer(0))
    return g


def arm_numbers() -> dict:
    m = part(scene(), ARM)
    m.density = 2810e-9  # kg/mm3
    c, I = m.center_mass, m.moment_inertia
    J = float(I[1, 1] + m.mass * ((c[0] - PIVOT[0] * 1e3)**2 + (c[2] - PIVOT[1] * 1e3)**2)) * 1e-6
    # its body's top (z 36.3, 0.8 over the hinge) meets the 2 mm stop dowel at B (-209, 38)
    d = np.array([-209.0 + 206.0, 38.0 - 35.5])
    top = math.atan2(d[1], d[0]) - math.asin((0.8 + 1.0) / float(np.hypot(*d)))
    return dict(mass_g=float(m.mass * 1e3), J_kgm2=J, largest_angle_deg=math.degrees(top))


def places(with_arm: bool = True):
    if CACHE.exists():
        k = np.load(CACHE)
        d, g, a = k["d"].astype(float), k["g"], k["a"]
    else:
        import shapely
        from scipy.spatial import cKDTree

        sc = scene()
        x, z = np.arange(-390e-3, -150e-3, STEP), np.arange(5e-3, 110e-3, STEP)
        X, Z = (q.ravel() * 1e3 for q in np.meshgrid(x, z, indexing="ij"))
        areas = [shapely.Polygon(cad_outline.silhouette(SET, [ARM])).buffer(0)]
        parts = {n: part(sc, n) for n in sc.graph.nodes_geometry if not n.startswith(SKIP) or n.startswith("BoltHoldBracket")}
        for y in Y[1:]:
            u = [cut(m, y * 1e3).intersection(shapely.box(-1e3, -1e3, -199.5 if n in DECK else -178, 1e3))
                 for n, m in parts.items() if m.bounds[0, 0] < -178 and m.bounds[0, 1] < y * 1e3 < m.bounds[1, 1]]
            areas.append(shapely.union_all(u))
        out = []
        for u in areas:
            edge = np.vstack([shapely.get_coordinates(b.segmentize(0.02)) for b in shapely.get_parts(shapely.get_parts(u.boundary))])
            shapely.prepare(u)
            q = cKDTree(edge).query(np.c_[X, Z], workers=2)[0] * 1e-3
            q[shapely.contains_xy(u, X, Z)] *= -1
            out.append(q.reshape(len(x), len(z)))
        n = arm_numbers()
        d, g = np.stack(out), np.array([x[0], z[0], STEP])
        k = K_STOP * R_STOP**2
        a = np.array([-SPRING / k, 0, 0, *PIVOT, 1, n["J_kgm2"], SPRING, RATE, k, 2 * ZETA * math.sqrt(k * n["J_kgm2"]), math.radians(n["largest_angle_deg"])])
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        np.savez(CACHE, d=d.astype(np.float32), g=g, a=a)
    a = a.copy()
    a[5] = float(with_arm)
    return d, g, Y, a


if __name__ == "__main__":
    print(arm_numbers())
    d, g, ys, a = places()
    for i, y in enumerate(ys):  # top of what is there, from the grid
        z = g[1] + g[2] * np.arange(d.shape[2])
        xs = np.arange(-380e-3, -155e-3, 12e-3)
        top = [round(float(z[np.flatnonzero(d[i, int((q - g[0]) / g[2])] < 0)[-1]] * 1e3), 1) if (d[i, int((q - g[0]) / g[2])] < 0).any() else None for q in xs]
        print("arm" if i == 0 else f"y {1e3 * y:.1f}", dict(zip((xs * 1e3).round().astype(int).tolist(), top)))
