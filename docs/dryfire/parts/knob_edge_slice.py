"""KNOB-EDGE: does the peak at the washer's edge settle on finer meshes? A 4 deg slice of nut, washer and arm (washer.py's joint, clamp only), checked against the full model of knob_edge.py.

    python -m docs.dryfire.parts.knob_edge_slice      -> knob_edge_slice.json
Pull 7980 N, the screw's in knob_edge.json "dry". Edge: his 0.5 x 45 deg; the same with its corner broken by a round 0.1 or 0.2 (what a deburred corner may have, assumed).
kind "r", a round R in place of the 45 deg edge, was not run. None of the edges settles: a contact edge, judged by the zone over 391 and 460 MPa."""
import json
from pathlib import Path

import numpy as np

from docs.dryfire.parts.knob_edge import SUB
from tools import fe

OUT, N, A, T = Path(__file__).with_name("knob_edge_slice.json"), 7980.0, np.radians(4.0), 1.8


def build(gmsh, kind="c", R=0.0):
    occ = gmsh.model.occ

    def turn(pts, arcs=()):
        """pts: (r, z) round the outline; arcs: {i: centre} the side from pts[i] to the next is a round."""
        arcs = dict(arcs)
        p = [occ.addPoint(r, 0, z) for r, z in pts]
        s = [occ.addCircleArc(p[i], occ.addPoint(arcs[i][0], 0, arcs[i][1]), p[(i + 1) % len(p)]) if i in arcs else occ.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
        f = occ.addPlaneSurface([occ.addCurveLoop(s)])
        occ.revolve([(2, f)], 0, 0, 0, 0, 0, 1, A)
    if kind == "r":                                      # round R from the wall to the face
        turn([(5.05, -10.0), (14.0, -10.0), (14.0, 0.0), (5.05 + R, 0.0), (5.05, -R)], [(3, (5.05 + R, -R))])
    elif R:                                              # 0.5 x 45 deg, its outer corner broken by a round R
        t, s = R * np.tan(np.radians(22.5)), 2**-0.5
        turn([(5.05, -10.0), (14.0, -10.0), (14.0, 0.0), (5.55 + t, 0.0), (5.55 - t * s, -t * s), (5.05, -0.5)], [(3, (5.55 + t, -R))])
    else:
        turn([(5.05, -10.0), (14.0, -10.0), (14.0, 0.0), (5.55, 0.0), (5.05, -0.5)])
    turn([(4.2, 0.0), (12.0, 0.0), (12.0, T), (4.2, T)])
    turn([(4.575, T), (5.815, T), (5.815, T + 6.8), (3.4, T + 6.8), (3.4, T + 1.175)])
    occ.synchronize()


def case(kind, R, h):
    r0 = 5.05 + R if kind == "r" else 5.55 + R * np.tan(np.radians(22.5))
    side = [-np.sin(A), np.cos(A), 0.0]
    f = f"{h} + 0.3*Max(0, Sqrt((Sqrt(x^2+y^2)-{r0 - 0.05})^2+z^2)-{max(0.12, 4 * h)})"
    steel = {"E": 206000.0, "nu": 0.3, "Sy": 384.0}
    return dict(name=f"KE_slice_{kind}{int(100 * R)}_{int(1000 * h)}", geometry={"py": "docs.dryfire.parts.knob_edge_slice:build", "args": dict(kind=kind, R=R)}, material=["7075-T6", steel, dict(steel, Sy=640.0)],
                h=0.6, h_peak=None, fields=[f], refine=[dict(at=[r0, 0.02, 0.0], r=0.02, h=h)], curvature=0, second_order_linear=1, high_order_optimize=0, converge=False, first_inc=0.5,
                fix=[fe.fix(fe.plane("y", 0.0), "y"), fe.fix({"box": [[-1, 1e-4, -11], [15, 2, 10]], "normal": side}, "y", rect=[[np.cos(A), np.sin(A), 0.0], side]), fe.fix(fe.plane("z", -10.0), "z")],
                loads=[fe.force({"box": [[3.3, -1, T + 1.2], [3.41, 1, T + 6.79]], "body": 2, "centroid": True}, [0, 0, -N * A / (2 * np.pi)])],
                contacts=[fe.contact(fe.plane("z", 0.0, body=0), fe.plane("z", 0.0, body=1), mu=0.2, k=215100.0), fe.contact(fe.plane("z", T, body=2), fe.plane("z", T, body=1), mu=0.2, k=215100.0)])


def main():
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for kind, R, h, where in [("c", 0.0, h, "winder") for h in (0.3, 0.15, 0.07, 0.035)] + [("c", 0.2, 0.05, "local"), ("c", 0.2, 0.025, "winder"), ("c", 0.1, 0.03, "winder")]:
        r = fe.solve(case(kind, R, h), where=where, quiet=True)
        f = r.fields()
        X, tt, b, vm = f["nodes"], f["tets"], f["body"], f["vm"]
        rr = np.hypot(X[:, 0], X[:, 1])
        m = np.isin(np.arange(len(X)), np.unique(tt[b == 0])) & (rr < 7.5) & (X[:, 2] > -2.5)
        i = np.flatnonzero(m)[np.argmax(vm[m])]
        r0 = 5.05 + (R if kind == "r" else 0.5)
        dep = np.hypot(np.maximum(0, rr - r0), X[:, 2])
        st = tt[b == 0][:, SUB].reshape(-1, 4)
        P = X[st]
        vol, v = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6 * 2 * np.pi / A, vm[st].mean(1)
        near = (np.hypot(P[:, :, 0], P[:, :, 1]).mean(1) < 7.5) & (P[:, :, 2].mean(1) > -2.5)
        row = dict(label="simulated", key=r["key"], nodes=len(X), edge_peak_MPa=float(vm[i]), at_r_z=[float(rr[i]), float(X[i, 2])], reactions=r["reactions"], warnings=r["warnings"],
                   highest_deeper_than_MPa={str(d): float(vm[m & (dep >= d)].max()) for d in (0.05, 0.1, 0.2, 0.3, 0.5)},
                   whole_ring_mm3_over={str(int(s)): float(vol[near & (v > s)].sum()) for s in (391.0, 460.0)}, zone_depth_mm_over={str(int(s)): float(-P[near & (v > s)][:, :, 2].min()) if (near & (v > s)).any() else 0.0 for s in (391.0, 460.0)})
        out[f"{kind} {R} h{h}"] = row
        print(kind, R, h, json.dumps(row, default=float), flush=True)
        OUT.write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
