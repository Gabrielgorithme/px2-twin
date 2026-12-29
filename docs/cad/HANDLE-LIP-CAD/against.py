"""HANDLE-LIP-CAD: the lip as drawn in the CAD against the solved one (HANDLE-KEY-SEAT, downBr20c200b12), heights read on a grid of the lip -> compare.json. Simulated, geometry.
Run: python docs/cad/HANDLE-LIP-CAD/against.py <HandleMiddle new STEP> <old STEP> <solved tongue brep>"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
# the drawn flat in each side view: inner end, front end (the plan's tongue in the solver, the part's own sketch); the CAD's hook stands 0.04 mm from the plan's as a whole, so each lip is read from its own flat
FLAT = {"solved": ((-306.3355, -30.3244), (-303.18, -31.2315)), "cad": ((-69.4687, -23.3744), (-66.4098, -24.2515))}


def load(f, cad=False, shift=(0.0, 0.0)):
    """solids in the solver's side view: x = -y of the part + shift, y sideways from the handle's middle, z"""
    e = [q for q in gmsh.model.occ.importShapes(str(f)) if q[0] == 3]
    if cad:
        gmsh.model.occ.affineTransform(e, [0, -1, 0, shift[0], -1, 0, 0, -28.6, 0, 0, 1, shift[1]])
    gmsh.model.occ.synchronize()
    return e


def corners(e):
    return np.array([gmsh.model.getValue(0, t, []) for _, t in gmsh.model.getBoundary(e, recursive=True)])


def height(e, which, S, Y):
    """how far each place of the lip lies under the old flat, mm: a thin needle along the old flat's normal, cut with the solid"""
    back, front = (np.array(q) for q in FLAT[which])
    D = (front - back) / np.linalg.norm(front - back)
    N = np.array([-D[1], D[0]])
    out = np.full((len(S), len(Y)), np.nan)
    for i, s in enumerate(S):
        for j, y in enumerate(Y):
            a, b = front - s * D + 0.6 * N, front - s * D - 0.6 * N
            p = [gmsh.model.occ.addPoint(q[0], y, q[1]) for q in (a, b)]
            ln = gmsh.model.occ.addLine(*p)
            c, _ = gmsh.model.occ.intersect([(1, ln)], e, removeTool=False)
            gmsh.model.occ.synchronize()
            v = corners([q for q in c if q[0] == 1])
            out[i, j] = max((v[:, [0, 2]] - front) @ N + 0.0)
            gmsh.model.occ.remove(c, recursive=True)
    return out


if __name__ == "__main__":
    new, old, solved = sys.argv[1:4]
    gmsh.initialize(["gmsh", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    S, Y = [0.0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1, 2.3, 2.7, 3.1], [-3.9, -3, -2, -1, 0, 1, 2, 3, 3.9]
    H = {}
    for k, f, cad in (("cad_new", new, True), ("cad_old", old, True), ("solved", solved, False)):
        H[k] = height(load(f, cad), "cad" if cad else "solved", S, Y)
        gmsh.clear()
        print(k, "under the drawn flat, um; rows behind the front end, columns sideways", Y)
        for s, r in zip(S, H[k]):
            print(f"{s:5.1f}", (r * 1e3).round(1).tolist())
    gmsh.finalize()
    m = np.array(S) <= 2.3
    q = np.abs(H["cad_new"] - H["solved"])[m]
    out = {"label": "simulated (geometry)", "lip": "0 to 2.3 mm behind the flat's front end, 3.9 each side", "largest_difference_mm": round(float(q.max()), 4), "highest_place_new_mm": round(float(H["cad_new"][m].max()), 4),
           "highest_place_solved_mm": round(float(H["solved"][m].max()), 4), "old_flat_off_its_own_plane_mm": round(float(np.abs(H["cad_old"][m]).max()), 4), "behind_mm": S, "sideways_mm": Y, "cad_new_um": (H["cad_new"] * 1e3).round(1).tolist(), "solved_um": (H["solved"] * 1e3).round(1).tolist()}
    (HERE / "compare.json").write_text(json.dumps(out) + "\n", encoding="utf-8", newline="\n")
    print({k: v for k, v in out.items() if k.endswith("_mm")})
