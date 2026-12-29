"""HANDLE-LOOK: the bow piece with soft edges, solved in HANDLE-EASY-MILL's own cases (docs/handles/fold/easy_mill/solve.py: loads, holds, contacts unchanged) -> fe.json. CalculiX on Winder. simulated.
Different: the solid (docs/handles/look/bow_look.py), and the outer screws press at x 9.15 instead of 10.0. The bow holds the flat face only, not the new 0.5 bevels round it. Added: folded knock at 35 degrees (largest pull on the arm).
MPa_all is the highest anywhere; "away" leaves out where the model holds the plate's edge against the bow (peaks.py's own rule).
Run: python docs/fe/handle_look/solve.py [case ...] [--mesh] [--fine | --light]"""
import importlib.util
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MILL = ROOT / "docs/handles/fold/easy_mill"
sys.path[:0] = [str(ROOT), str(MILL), str(ROOT / "docs/handles/look")]
import easy as E  # noqa: E402

SEAT_X = 9.15


def bring():
    """the drawn solid, part axes -> the solver's frame"""
    gmsh.initialize(["g", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.occ
    b = [e for e in o.importShapes(str(ROOT / "scratch/look/bow_new.brep")) if e[0] == 3]
    v = o.getMass(*b[0])
    N, S, C = E.FN, E.FS, E.C0
    o.rotate(b, 0, 0, 0, np.sqrt((1 + N[0]) / 2), 0, np.sqrt((1 + S[1]) / 2), np.pi)      # half a turn: x -> FN, z -> FS, y -> -y (the part is symmetric)
    o.translate(b, C[0], 0, C[1])
    p = np.array(o.getBoundingBox(*b[0]))
    assert abs(S[0] - N[1]) < 1e-9 and abs(p[1] + p[4]) < 1e-3, p
    o.synchronize()
    print("bow piece mm3", round(v, 1), round(o.getMass(*b[0]), 1), "faces", len(gmsh.model.getEntities(2)), flush=True)
    assert abs(o.getMass(*b[0]) - v) < 2
    f = E.OUT / "bow.brep"
    gmsh.write(str(f) + ".new.brep")
    new = Path(str(f) + ".new.brep")
    if not f.exists() or f.read_bytes() != new.read_bytes():
        new.replace(f)
    gmsh.finalize()


bring()
_s = importlib.util.spec_from_file_location("solve_easy", MILL / "solve.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
fe = M.fe


def outer(c):
    c["ties"][-1]["a"] = {**fe.ball(M.P(SEAT_X, 0, 15.0), 5.0), "centroid": True, "normal": M.N3, "body": 0}      # the outer screw is the last tie in every case
    c["refine"] += [{"at": M.P(SEAT_X + .1, 5.3 * np.sin(q), 15 - 5.3 * np.cos(q)), "r": 1.6, "h": 0.4} for q in (-.9, 0, .9)]
    on = c["fix"][-1]["on"]                                             # the bow's face holds only the flat: the selector takes faces within 60 deg of its direction, so that is leaned 50 deg away from the bevel at the held end (side bevels then fall outside too)
    if "box" in on:                                                     # the sideways cases have no such hold
        mid = np.mean(on["box"], axis=0)
        up = (np.array([mid[0], mid[2]]) - E.C0) @ E.FS > 0
        FN3, FS3 = np.array([E.FN[0], 0, E.FN[1]]), np.array([E.FS[0], 0, E.FS[1]])
        a = np.radians(50)
        on["normal"] = (-np.cos(a) * FN3 + (-1 if up else 1) * np.sin(a) * FS3).tolist()
    return c | {"name": c["name"].replace("easy_", "look_")}


def pull35(z):
    keep, M.G.bow_key = M.G.bow_key, lambda _: "knock folded 35"
    try:
        r = M.Q.table()["knock folded 35"]
        up = M.G.turn(r) > 0
        c = M.bow("bow_folded_turn" if up else "bow_folded_back", z)
    finally:
        M.G.bow_key = keep
    return c | {"name": "easy_bow_folded_35"}


CASES = {**{n: M.CASES[n] for n in M.CASES if n.startswith("bow")}, "bow_folded_35": pull35}


def read(r):
    q = r.fields()
    i = np.unique(q["tets"][np.asarray(q["body"]) == 0] if "body" in q else q["tets"])      # the bow piece, not the small blocks that stand for the screws
    p, v = q["nodes"][i], q["vm"][i]
    x, z = (p[:, [0, 2]] - E.C0) @ E.FN, (p[:, [0, 2]] - E.C0) @ E.FS
    far = ~((x < 1.5) & ((z > 4.5) | (z < -13.5)))
    k = np.nonzero(far)[0][np.argmax(v[far])]
    spots, left = [], far.copy()
    for _ in range(5):
        j = np.nonzero(left)[0][np.argmax(v[left])]
        spots.append([round(float(v[j])), *[round(float(c), 1) for c in (x[j], p[j, 1], z[j])]])
        left &= np.linalg.norm(p - p[j], axis=1) > 2.5
    return {"MPa_all": round(float(v.max())), "MPa_away_from_held_edges": round(float(v[k])), "u": round(float(v[k]) / 460, 2), "u_all": round(float(v.max()) / 460, 2), "highest_MPa_x_y_z_part_axes": spots}


if __name__ == "__main__":
    z, tag = (M.G.FINE, "_fine") if "--fine" in sys.argv else (1.3, "_light") if "--light" in sys.argv else (1.0, "")      # light: elements 1.3 times larger, under 3 GB, runs on Winder beside a long job
    f = HERE / "fe.json"
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or CASES:
        c = outer(CASES[n](z)) | {"high_order_optimize": 0, "straighten_bad": True}
        c["name"] += tag
        if "--mesh" in sys.argv:
            from tools.fe import mesh
            from tools.fe.case import normalise
            q = normalise(c)
            m, _ = mesh.build_mesh(q, q["h"], q["refine"])
            area = lambda s, w: round(float(m.bf_area[mesh.faces_or_fail(m, s, w)].sum()), 1)
            print(n, "nodes", len(m.nodes), "ties mm2", [area(t["a"], "tie") for t in c["ties"]], "loads mm2", [area(t["on"], "load") for t in c["loads"]], "holds mm2", [area(t["on"], "fix") for t in c["fix"] if "point" not in t["on"] and "nodes_in" not in t["on"]], flush=True)
            continue
        try:
            r = fe.solve(c, timeout_s=5400.0)
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:1500], flush=True)
            continue
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"label": "simulated, one density unless _fine; limit 460 MPa (7075-T6 yield) once"}
        out[n + tag] = {"key": r["key"], "nodes": r["n_nodes"], **read(r), "reactions_N": {a: np.round(v).tolist() for a, v in r["reactions"].items()}, "warnings": [str(w)[:200] for w in (r.warnings or [])]}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(n, json.dumps(out[n + tag]), flush=True)
