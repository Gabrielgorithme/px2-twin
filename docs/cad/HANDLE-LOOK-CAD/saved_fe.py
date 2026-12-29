"""HANDLE-LOOK-CAD: two knocks solved once on the SAVED parts (STEP exports) -> saved_fe.json. CalculiX on Winder; loads, contacts and holds are the earlier studies' own, only the solids are new.
  tongue_down       knocked with the handle down, left grip half (docs/cad/HANDLE-EASY-CAD/saved_fe.py). slot_bevel: highest stress round the end of the top edge's bevel at the key slot
  bow_folded_back   knocked backwards with the handle folded, bow piece (docs/fe/handle_look/solve.py)
  tongue_pair       tongue_down twice on one recipe of mesh, 0.2 mm elements where it peaks (key's edge in its pocket) and coarser far away: the saved half with its bevels, and the same half before them
The STEPs must be in scratch/easy_cad (halves) and scratch/cad (bow piece). Run: python docs/cad/HANDLE-LOOK-CAD/saved_fe.py <case> [--fine] [--mesh]"""
import importlib.util
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))


def module(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def write(name, row):
    f = HERE / "saved_fe.json"
    out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"label": "simulated; limit 460 MPa (7075-T6 yield), once"}
    out[name] = row
    f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(name, json.dumps(row), flush=True)


PEAK = [-302.6, 5.9, -25.3]                                        # solver's frame


def pair():
    """does the bevel, or the mesh, make the difference to the earlier solves?"""
    S = module("easy_cad_fe", ROOT / "docs/cad/HANDLE-EASY-CAD/saved_fe.py")
    for tag, folder in (("with_bevels", "easy_cad"), ("without_bevels", "easy_cad_old")):
        S.CAD = ROOT / "scratch" / folder
        c = S.case("tongue_down", 0.2, 1.0)
        near = lambda q: np.linalg.norm(np.array(q["at"]) - PEAK) < 6
        c["h"] *= 1.25
        c["refine"] = [q if near(q) else q | {"h": 1.3 * q["h"]} for q in c["refine"]] + [{"at": PEAK, "r": 0.9, "h": 0.2}]
        c["name"] = "saved_tongue_" + tag
        if "--mesh" in sys.argv:
            from tools.fe import mesh
            from tools.fe.case import normalise
            q = normalise(c)
            print(tag, "nodes", len(mesh.build_mesh(q, q["h"], q["refine"])[0].nodes), flush=True)
            continue
        S.F.declare(290.0, 5.0)                                    # smaller than the usual mesh: Winder's short lane
        r = S.fe.solve(c, timeout_s=3000.0)
        z = r.fields()
        X, vm, T = np.asarray(z["nodes"]), np.asarray(z["vm"]), np.asarray(z["tets"])
        T = T[np.asarray(z["body"]) == 0]
        p = np.unique(T)
        p = p[np.linalg.norm(X[p] - PEAK, axis=1) < 2]
        i = p[vm[p].argmax()]
        away = np.linalg.norm(X[p] - X[i], axis=1)
        write("tongue_" + tag, {"key": r["key"], "nodes": r["n_nodes"], "contact_MPa": round(r["peak_cpress"]), "half_peak_MPa": round(float(vm[i])), "u": round(float(vm[i]) / 460, 3), "at": X[i].round(2).tolist(),
              "highest_farther_than_mm": {str(k): round(float(vm[p[away > k]].max())) for k in (.1, .2, .3, .5)}, "nodes_within_2mm": len(p), "parts": S.F.peaks(r, S.G.PART["tongue"])})


def halves(fine):
    S = module("easy_cad_fe", ROOT / "docs/cad/HANDLE-EASY-CAD/saved_fe.py")
    solve = S.fe.solve

    def keep(c, **k):                                              # the same solve, and the bevel's end read from its field
        r = solve(c, **k)
        z = r.fields()
        X, vm = np.asarray(z["nodes"]), np.asarray(z["vm"])
        p = np.unique(np.asarray(z["tets"])[np.asarray(z["body"]) == 0])
        import bones as Q                                          # part axes -> the solver's: as saved() does it
        a, b, o = np.array(Q.M.X), np.array(Q.M.Zv), np.array(Q.M.O)
        q = np.array([X[p][:, 0] - o[0], X[p][:, 2] - o[1]]).T
        part = np.c_[q @ a, X[p][:, 1], q @ b]
        near = (np.abs(part[:, 0] + 32.2) < 1.5) & (part[:, 1] > 7.5) & (np.abs(part[:, 2] + 1.0) < 1.6)
        i = np.nonzero(near)[0]
        j = i[vm[p][i].argmax()]
        keep.spot = {"MPa": round(float(vm[p][j]), 1), "u": round(float(vm[p][j]) / 460, 2), "at_part_axes": part[j].round(2).tolist(), "nodes_there": len(i)}
        return r
    S.fe.solve = keep
    S.HERE = ROOT / "scratch/easy_cad"                              # its own json is written there, not over HANDLE-EASY-CAD's
    (S.HERE / "saved_fe.json").unlink(missing_ok=True)
    sys.argv = ["x", "tongue_down"] + [a for a in sys.argv if a in ("--fine", "--mesh")]
    S.main()
    if "--mesh" not in sys.argv:
        r = json.loads((S.HERE / "saved_fe.json").read_text(encoding="utf-8"))["tongue_down" + "_fine" * fine]
        write("tongue_down" + "_fine" * fine, r | {"slot_bevel": keep.spot})


def bow(fine):
    (ROOT / "scratch/look").mkdir(exist_ok=True)
    gmsh.initialize(["g", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    b = [e for e in gmsh.model.occ.importShapes(str(ROOT / "scratch/cad/HandleBowPiece.step")) if e[0] == 3]
    assert len(b) == 1, b
    gmsh.model.occ.synchronize()
    gmsh.write(str(ROOT / "scratch/look/bow_new.brep"))
    gmsh.finalize()
    S = module("look_fe", ROOT / "docs/fe/handle_look/solve.py")
    c = S.outer(S.CASES["bow_folded_back"](S.M.G.FINE if fine else 1.0)) | {"high_order_optimize": 0, "straighten_bad": True}
    c["name"] = "saved_bow_folded_back" + "_fine" * fine
    if "--mesh" in sys.argv:
        from tools.fe import mesh
        from tools.fe.case import normalise
        q = normalise(c)
        m, _ = mesh.build_mesh(q, q["h"], q["refine"])
        area = lambda s, w: round(float(m.bf_area[mesh.faces_or_fail(m, s, w)].sum()), 1)
        print("nodes", len(m.nodes), "ties", [area(t["a"], "tie") for t in c["ties"]], "loads", [area(t["on"], "load") for t in c["loads"]], "holds", [area(t["on"], "fix") for t in c["fix"] if "point" not in t["on"] and "nodes_in" not in t["on"]], flush=True)
        return
    r = S.fe.solve(c, timeout_s=5400.0)
    write("bow_folded_back" + "_fine" * fine, {"key": r["key"], "nodes": r["n_nodes"], **S.read(r), "reactions_N": {a: np.round(v).tolist() for a, v in r["reactions"].items()}, "warnings": [str(w)[:200] for w in (r.warnings or [])]})


if __name__ == "__main__":
    for n in [a for a in sys.argv[1:] if not a.startswith("--")]:
        pair() if n == "tongue_pair" else {"tongue_down": halves, "bow_folded_back": bow}[n]("--fine" in sys.argv)
