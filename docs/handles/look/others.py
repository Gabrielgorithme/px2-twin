"""HANDLE-LOOK: 45-degree bevels on the other parts of the folding handle, where a square edge shows and no set-up is added.

Each bevel is a wedge swept along its edge (straight for a line, turned about the arc's centre for an arc) and cut away: this kernel's own chamfer refuses these faces.
Writes docs/handles/look/<part>_look.step and scratch/look/<part>_new.stl."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from occ import G, begin, edges, gmsh, keep, near, occ, view  # noqa: E402

S = HERE.parents[2] / "scratch" / "look"
# part: [name for the CAD, size, one point on each edge]  part axes, mm
ARM_OUT = [(-61.72, -16.99), (-47.93, -8.05), (-39.11, -5.18), (-37.37, -2.97), (-34.36, -1.70)]
ARM_IN = [(-61.85, -17.78), (-47.93, -8.05), (-39.11, -5.18), (-37.37, -2.97), (-21.62, 2.44), (-6.15, 7.39), (-5.08, 7.46), (-0.86, 7.28)]
LEVER = [(-5.20, -10.67), (-5.83, -3.65), (-2.88, 4.69), (9.22, 2.20), (16.79, -0.81), (10.36, -9.41), (9.52, -7.49), (6.44, -6.59), (3.23, -6.49), (1.61, -8.66), (-0.45, -11.36)]
JOB = {
    "HandleBoneLeft": [("ArmTopOut_C", 1.0, [(x, 9.2, z) for x, z in ARM_OUT]), ("ArmTopIn_C", 0.5, [(x, 4.2, z) for x, z in ARM_IN])],
    "HandleBoneRight": [("ArmTopOut_C", 1.0, [(x, -9.2, z) for x, z in ARM_OUT]), ("ArmTopIn_C", 0.5, [(x, -4.2, z) for x, z in ARM_IN])],
    "HandleLever": [("LeverFace_C", 0.5, [(x, 3.0, z) for x, z in LEVER]), ("LeverLip_C", 0.5, [(19.43, 5.8, -2.74), (13.17, 5.8, -2.89)])],
    "HandleKey": [("KeyEnd_C", 0.3, [(27.2, s * 7, 13.1) for s in (1, -1)] + [(9.2, s * 14.4, 0) for s in (1, -1)])],
}


def wedge(v, e, s):
    """the metal a 45-degree cutter takes along one edge: its section at the edge's start, swept"""
    lo, hi = G.getParametrizationBounds(1, e)
    p = np.array(G.getValue(1, e, [lo[0]]))
    t = np.array(G.getDerivative(1, e, [lo[0]]))
    t /= np.linalg.norm(t)
    d = []
    for f in G.getAdjacencies(1, e)[0]:
        n = np.array(G.getNormal(f, G.getParametrization(2, f, p)))
        a = np.cross(n, t)
        m = np.array(G.getValue(1, e, [(lo[0] + hi[0]) / 2]))
        tm = np.array(G.getDerivative(1, e, [(lo[0] + hi[0]) / 2]))
        am = np.cross(np.array(G.getNormal(f, G.getParametrization(2, f, m))), tm / np.linalg.norm(tm))
        k = 1 if G.isInside(2, f, list(m + 0.05 * am)) else -1                # into the face, away from the edge
        d.append(k * a)
    a, b = p + s * d[0], p + s * d[1]
    o = p - 0.6 * s * (d[0] + d[1])                                       # outside the metal
    u = (b - a) / np.linalg.norm(b - a)
    q = [a - 0.6 * s * u, b + 0.6 * s * u, o]
    P = [occ.addPoint(*x) for x in q]
    F = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(P[i], P[(i + 1) % 3]) for i in range(3)])])
    if G.getType(1, e) == "Line":
        r = occ.extrude([(2, F)], *(np.array(G.getValue(1, e, [hi[0]])) - p))
    else:
        x = np.array(G.getValue(1, e, np.linspace(lo[0], hi[0], 3))).reshape(3, 3)
        A, B = x[1] - x[0], x[2] - x[0]
        N = np.cross(A, B)
        c = x[0] + np.cross((A @ A) * B - (B @ B) * A, N) / (2 * N @ N)
        assert max(abs(np.linalg.norm(x - c, axis=1) - np.linalg.norm(x[0] - c))) < 1e-6, "not an arc"
        N /= np.linalg.norm(N)
        g = 2 * np.arcsin(min(1, np.linalg.norm(A) / 2 / np.linalg.norm(x[0] - c)))
        r = occ.revolve([(2, F)], *c, *N, 2 * g)
    return [i for i in r if i[0] == 3]


def main(which):
    out = json.loads((HERE / "others.json").read_text()) if (HERE / "others.json").exists() else {}
    for part in which or JOB:
        v = begin(S / f"{part}.step")
        m0, out[part] = occ.getMass(3, v), []
        try:
            for name, s, pts in JOB[part]:
                es = near(v, *pts, tol=0.35)
                E, m = edges(v), occ.getMass(3, v)
                L = sum(E[e][2] for e in es)
                tools = [w for e in es for w in wedge(v, e, s)]
                for w in tools:                                             # one after the other: neighbours meet on a shared end face
                    v = keep(occ.cut([(3, v)], [w])[0])
                took = m - occ.getMass(3, v)
                out[part].append({"name": name, "mm": s, "edges": len(es), "length": round(L, 1), "took_mm3": round(took, 2), "a_45_bevel_takes_mm3": round(L * s * s / 2, 2)})
                print(part, out[part][-1], flush=True)
            G.occ.remove([x for x in occ.getEntities(3) if x[1] != v], True)
            occ.synchronize()
            gmsh.write(str(HERE / f"{part}_look.step"))
            gmsh.write(str(S / f"{part}_new.brep"))
        finally:
            gmsh.finalize()
        try:
            v = begin(S / f"{part}_new.brep")
            view(v, S / f"{part}_new.stl")
            import trimesh
            t = trimesh.load(S / f"{part}_new.stl")
            print(part, "watertight", t.is_watertight, "mesh", round(float(t.volume), 1), "solid", round(occ.getMass(3, v), 1), "was", round(m0, 1), flush=True)
        except Exception as x:
            print(part, "mesh:", str(x)[:90], flush=True)
        finally:
            gmsh.finalize()
    (HERE / "others.json").write_text(json.dumps(out, indent=1) + "\n", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
