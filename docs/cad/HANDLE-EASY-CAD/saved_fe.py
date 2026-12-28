"""HANDLE-EASY-CAD: HANDLE-MILL-PLAN's solves on the SAVED parts (STEP exports of his files) -> saved_fe.json. CalculiX, Winder; loads, contacts and holds are plan/fe.py's own.
Bodies from the saved files: both grip halves; key, bow piece and the body's middle as the plan has them (compare.json: carrying faces within 0.09 mm).
  edge_<right|left>_<N>   the grip bent by N newton across it at the toe, one half takes all of it, stop face on a real block. 120: his hand limit, 25 000 times, against 338. 200: once, against 460 (coordinator, 12-28)
  the others: plan/fe.py's cases of the same name
Meshes at the stop edge: element size at the peak is --at 0.2, 0.1 ... (mm), the rest of the mesh alike.
Run: python docs/cad/HANDLE-EASY-CAD/saved_fe.py case ... [--at 0.1] [--fine] [--mesh] [--seated]   (--seated: lock_folded with the key slid in until it touches both sides)"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "docs/handles/fold/mill/plan")]
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location("plan_fe", ROOT / "docs/handles/fold/mill/plan/fe.py")
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
G, F, fe, M = P.G, P.F, P.fe, P.G.L.M
CAD = ROOT / "scratch/easy_cad"


def saved(side):
    """the half's STEP in the solver's frame (side view of the handle, |y| up) -> brep, once"""
    f = CAD / f"fe_bone_{side}.brep"
    if not f.exists():
        import bones as Q
        X, Z, O = Q.M.X, Q.M.Zv, Q.M.O
        s = 1 if side == "left" else -1
        gmsh.initialize(["gmsh", "-nopopup"])
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        b = [e for e in occ.importShapes(str(CAD / f"HandleBone{side.capitalize()}.step")) if e[0] == 3]
        assert len(b) == 1, b
        v = occ.getMass(*b[0])
        if s < 0:
            occ.mirror(b, 0, 1, 0, 0)
        occ.affineTransform(b, [X[0], 0, Z[0], O[0], 0, 1, 0, 0, X[1], 0, Z[1], O[1]])
        occ.synchronize()
        print(side, "mm3", round(v, 1), "->", round(occ.getMass(*b[0]), 1), "box", np.round(occ.getBoundingBox(*b[0]), 2), "faces", len(gmsh.model.getEntities(2)), flush=True)
        gmsh.write(str(f))
        gmsh.finalize()
    return f


G.bone_file = lambda: saved(G.SIDE["left"])
G.W = F.W = P.WORK = CAD / "fe"
G.W.mkdir(parents=True, exist_ok=True)

SPOT = [-292.9, 6.5, G.L.TOP_Z]                                    # where the flat ends in its front round and its R0.5: the peak of all eight planned solves


def edge(side, n, at):
    """the plan's stop case (sharp-edge branch: the saved half has its R0.5 already), the load n, elements of `at` at the peak"""
    c = P.stop_case(side, 1.0)
    f = np.array(c["loads"][0]["force"])
    c["loads"][0]["force"] = (f * n / np.linalg.norm(f)).tolist()
    c["refine"] = [q for q in c["refine"] if np.linalg.norm(np.array(q["at"]) - SPOT) > 1.5] + P.POCKET + [{"at": SPOT, "r": 2.0, "h": 0.4}, {"at": SPOT, "r": 1.1, "h": max(at, 0.2)}, {"at": SPOT, "r": 0.6, "h": max(at, 0.08)}]
    if at < 0.08:                                                  # third mesh: only round the peak node of the second one, or it goes over Winder's cap
        c["refine"] += [{"at": [-293.03, 6.42, -21.09], "r": 0.25, "h": at}]
    return c


def seated(c, gap=0.047):
    """the key slid in along its wedge's face until the bar is as near the slot's low flank as in the plan's solve (0.011; drawn on the saved half: 0.058). The model holds the key at one node, so it cannot do that by itself"""
    f = Path(G.W) / "lock_seated.brep"
    gmsh.initialize(["gmsh", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    b = [e for e in occ.importShapes(c["geometry"]["brep"]) if e[0] == 3]
    occ.synchronize()

    def normal(at):                                                # the key's flat face nearest a spot under load
        q = [(np.linalg.norm(np.array(gmsh.model.getClosestPoint(2, t, at)[0]) - at), t) for _, t in gmsh.model.getBoundary([b[2]], oriented=False) if gmsh.model.getType(2, t) == "Plane" and abs(gmsh.model.getNormal(t, [0.0, 0.0])[2]) > 0.9]
        d, t = min(q)
        w = gmsh.model.getClosestPoint(2, t, at)
        v = np.array(gmsh.model.getNormal(t, w[1]))
        print("face", t, "off", round(float(d), 3), "normal", v.round(4))
        return v[[0, 2]] / np.linalg.norm(v[[0, 2]])
    low, wedge = normal([-316.48, 7.0, -39.83]), normal([-316.06, 11.55, -33.0])
    low = -low if low[1] > 0 else low
    v = np.linalg.solve(np.array([low, wedge]), [gap, 0.0])
    print("key slides", v.round(3), "mm", round(float(np.linalg.norm(v)), 2), "angle between the faces", round(float(np.degrees(np.arccos(abs(low @ wedge)))), 2), flush=True)
    occ.translate([b[2]], v[0], 0, v[1])
    occ.synchronize()
    gmsh.write(str(f))
    gmsh.finalize()
    for q in c["fix"]:                                             # what holds the key at a point goes with it
        if isinstance(q["on"], dict) and q["on"].get("body") == 2 and "point" in q["on"]:
            q["on"]["point"] = (np.array(q["on"]["point"]) + [v[0], 0, v[1]]).tolist()
    return c | {"geometry": {"brep": str(f)}}


def case(n, at, z):
    if n.startswith("edge_"):
        _, side, f = n.split("_")
        c = edge(side, float(f), at)
    else:
        c = P.CASES[n](z)
        if n != "lock_folded":
            c["refine"] = c.get("refine", []) + P.POCKET
        if n == "tongue_down":
            c["refine"] = [q | {"h": 1.6 * q["h"]} if q["at"][2] < -60 else q for q in c["refine"]]
        if n == "lock_folded" and "--at" in sys.argv:                # second mesh only round the halves' peak, the start of the second slot's R1 round: --fine leaves flat elements on that round
            c["refine"] = c.get("refine", []) + [{"at": [-316.4, 8.2, -40.0], "r": 1.2, "h": max(at, 0.12)}] + [{"at": [-316.38, 8.22, -39.9], "r": 0.4, "h": at}] * (at < 0.12)
        if n == "lock_folded" and "--seated" in sys.argv:
            c = seated(c)
        if n == "arm_folded":
            c["refine"] = c["refine"] + [{"at": np.mean(q["box"], 0).tolist(), "r": 2.5, "h": 1.5} for q in c["fix"][1]["on"]]
    return c | {"high_order_optimize": 0, "straighten_bad": True, "name": "saved_" + n}


def at_peak(r):
    """highest von Mises stress of the half round the stop edge: value, place, element size there, and the highest farther away"""
    z = r.fields()
    X, vm, T = np.asarray(z["nodes"]), np.asarray(z["vm"]), np.asarray(z["tets"])
    T = T[np.asarray(z["body"]) == 0]
    p = np.unique(T)
    d = np.linalg.norm(X[p] - SPOT, axis=1)
    p, d = p[d < 6], d[d < 6]
    i = p[vm[p].argmax()]
    c = np.unique(T[(T == i).any(1)][:, :4])
    away = np.linalg.norm(X[p] - X[i], axis=1)
    return {"MPa": round(float(vm[i]), 1), "at": X[i].round(3).tolist(), "elements_mm": round(float(np.median(np.linalg.norm(X[c] - X[i], axis=1)[1:])), 3), "farther_than_mm": {str(k): round(float(vm[p[away > k]].max()), 1) for k in (0.1, 0.2, 0.3, 0.5)}}


def main():
    f, fine = HERE / "saved_fe.json", "--fine" in sys.argv
    at = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else 0.2
    for n in [a for a in sys.argv[1:] if not a.startswith("--") and not a.replace(".", "").isdigit()]:
        heavy = n.startswith(("lock", "arm", "tongue"))
        F.declare(*((3300.0, 9.0) if heavy and (fine or "--at" in sys.argv) else (1500.0, 6.5) if heavy or n.startswith("edge") else (280.0, 5.0)))
        try:
            c = case(n, at, G.FINE if fine else 1.0)
            if "--mesh" in sys.argv:
                from tools.fe import mesh
                from tools.fe.case import normalise
                q = normalise(c)
                m, _ = mesh.build_mesh(q, q["h"], q["refine"])
                i = mesh.faces_or_fail(m, c["loads"][0]["on"], "load")
                print(n, "nodes", len(m.nodes), "load mm2", round(float(m.bf_area[i].sum()), 1), "at", np.average(m.bf_centroid[i], axis=0, weights=m.bf_area[i]).round(1), "holds mm2", [round(float(m.bf_area[mesh.faces_or_fail(m, t["on"], "fix")].sum()), 1) for t in c["fix"] if isinstance(t["on"], list) or not {"point", "nodes_in"} & set(t["on"])], flush=True)
                continue
            r = fe.solve(c, timeout_s=7200.0)
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:1500], flush=True)
            continue
        k = n + (f"_at{at}" if n.startswith("edge") else f"_at{at}" if "--at" in sys.argv else "_fine" * fine) + "_seated" * ("--seated" in sys.argv)
        row = {"key": r["key"], "nodes": r["n_nodes"], "max_disp_mm": round(float(r["max_disp"]), 3), "contact_MPa": r.get("peak_cpress") and round(r["peak_cpress"]), "reactions_N": {a: np.round(v).tolist() for a, v in r["reactions"].items()},
               "warnings": [str(w)[:260] for w in (r.warnings or [])], "parts": F.peaks(r, G.PART["grip" if n.startswith("edge") else n.split("_")[0]])}
        if n.startswith("edge"):
            row["stop_edge"] = at_peak(r)
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        out[k] = row
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(k, json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
