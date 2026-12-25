"""HOLDER-SLIP: room around the thicker holder (outer face n 8.5, end round R2, front end 1 mm longer, M4 heads to n 11.5), against every other part of the twin mesh
px2_2026-12-25 in its export pose. Distances in mm, geometry only.   python -m docs.dryfire.holder.room"""
import numpy as np
import trimesh

from docs.dryfire.holder import model as M

SKIP = ("M4x8#",)


def main():
    s = trimesh.load(M.ROOT / "data/meshes/px2_2026-12-25/px2.glb")
    R, o = np.array([M.T0, M.N0, [0, 0, 1.0]]), np.array([M.CLAMP_PT[0], M.CLAMP_PT[1], 23.4])
    parts = {}
    for n in s.graph.nodes_geometry:
        T, g = s.graph[n]
        parts[n] = (trimesh.transform_points(s.geometry[g].vertices, T) - o) @ R.T, s.geometry[g].faces
    face = np.array([[x, 8.5, z] for x in np.arange(-59, -26.9, 1.0) for z in np.arange(-34, 34.1, 1.0)])
    end = np.array([[-61.0, y, z] for y in np.arange(2, 6.6, 0.5) for z in np.arange(-34, 34.1, 1.0)])
    front = np.array([[-27.0, y, z] for z in np.arange(-34, 34.1, 0.5) for y in np.arange(4.1 if abs(z) < 6.7 else 6.5, 8.6, 0.4)])
    head = np.array([[x + 3.5 * np.cos(a), 11.5, 3.5 * np.sin(a)] for x in M.SCREWS.values() for a in np.linspace(0, 6.28, 16)])
    for nm, pts in (("outer face", face), ("rear end", end), ("front end, 1 mm longer", front), ("screw heads", head)):
        out = []
        for n, (v, f) in parts.items():
            if n == "RearLimbHolder#1" or n.startswith(SKIP) or (v.min(0) > pts.max(0) + 30).any() or (v.max(0) < pts.min(0) - 30).any():
                continue
            out.append((round(float(trimesh.proximity.closest_point(trimesh.Trimesh(v, f, process=False), pts)[1].min()), 2), n))
        print(nm, sorted(out)[:5])


if __name__ == "__main__":
    main()
