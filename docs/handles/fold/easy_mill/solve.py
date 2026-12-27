"""HANDLE-EASY-MILL: grip_a's solves again with the new key and bow piece (CalculiX on Winder) -> fe.json. Loads, contacts, supports and limits are grip_a/fe.py's own;
its bones, links and tongue too. Changed: the two solids (easy.py) and what follows from them:
  bow_*    the M6 heads press on rings of 10 mm at x 10 (three flat seats); the plate's pressed edge ends at its lower edge; mesh fine at the slot's floor, ear foot, middle bore
  bow_side_down, bow_side_folded   new: 150 N sideways at mid-grip, the bow piece itself. Half, the other side moves the opposite way; pin forces from grip_a's side solves;
           held under the outer M6's head alone, no help of the bow's face: careful side. "old_" in front: the same on today's piece
  bow_seat the knock that presses the short link hardest on its seat (all of it on the nose)
  tongue_down, lock_folded   real contact, the whole key; second mesh with --fine
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/easy_mill/solve.py [case ...] [--fine] [--mesh]"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

import easy as E                                                   # first: paths
from grip_a import D, L
from tools import fe

_s = importlib.util.spec_from_file_location("fe_grip", E.HERE.parent / "grip_a" / "fe.py")      # grip_a's solves
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)

HERE = Path(__file__).resolve().parent
F, S = G.F, G.S
D["lip_root_r"] = 2.1                                              # HANDLE-MILL-REST grows the tongue's hollow corner from R1.2; the hook's low edge follows (bar2_low_r 2.4)
TODAY = S.bow_piece
tag = hashlib.sha256((E.OUT / "key.brep").read_bytes() + (E.OUT / "bow.brep").read_bytes()).hexdigest()[:8]
G.W = F.W = E.OUT / f"fe_{tag}"                                      # grip_a names its solids by its own sizes only: another folder per shape
F.W.mkdir(parents=True, exist_ok=True)
read = lambda n: [e for e in S.occ.importShapes(str(E.OUT / f"{n}.brep")) if e[0] == 3]
S.key, S.bow_piece = (lambda: read("key")), (lambda *a: read("bow"))
P = lambda x, z, y=0.0: [float(q) for q in (E.pB(x, z)[0], y, E.pB(x, z)[1])]
N3 = [float(E.FN[0]), 0.0, float(E.FN[1])]
Y = E.BOW["ear_half"]
Q = G.Q
L.SEAT = Q.SEAT = [np.array(E.pB(*E.sl(q, -E.BOW["seat"]))) for q in (E.BOW["seat_s"][0], E.BOW["seat_s"][1] + 0.7)]      # statics again with the new seat: farther from pin A0, so the push is smaller
SEAT_CASE = max(Q.table().items(), key=lambda t: np.linalg.norm(t[1]["seat"]))      # the knock that presses the seat hardest: a case of its own


def spots(z):
    """where the new bow piece can be high: slot floor's corners, the slot's round end, ear foot, middle bore's floor, plate under the outer head"""
    s = lambda a, d, y: P(*E.sl(a, d), y)
    return ([{"at": s(a, -6.3, 3.4), "r": 2.4, "h": 0.4 * z} for a in (-7.0, -10.0)] + [{"at": P(E.BOW["slot_floor"] + 0.3, k, 3.6), "r": 2.0, "h": 0.4 * z} for k in (-13.0, -16.5, -20.0)] + [{"at": P(E.BOW["slot_floor"] + 0.4, -11.5, q), "r": 2.0, "h": 0.4 * z} for q in (0.5, 3.6)] + [{"at": P(33.7, -9.5, 1.0), "r": 3.0, "h": 0.6 * z}]
            + [{"at": P(E.BOW["t"] + 0.8, q, Y + 0.8), "r": 3.0, "h": 0.6 * z} for q in (6.0, 1.0, -4.0, -9.0, -15.5)]
            + [{"at": P(E.BOW["t"] - 0.2, q, y), "r": 1.6, "h": 0.5 * z} for q, y in ((-3.5, 0.5), (3.5, 0.5), (-5.3, 0.5), (5.3, 0.5), (0.0, 5.3), (3.8, 3.8), (-3.8, 3.8), (0.0, 11.6))])


def bow(b, z):
    keep = G.bow_key
    if b == "bow_seat":
        G.bow_key = lambda _: SEAT_CASE[0]
        c = G.bow("bow_folded_turn" if Q.foot(SEAT_CASE[1]) > 0 else "bow_folded_back", z)
        G.bow_key = keep
    else:
        c = G.bow(b, z)
    c["name"] = f"easy_{b}"
    for t, y in zip(c["ties"], (0.0, 15.0)):
        t["a"] = {**fe.ball(P(E.BOW["t"], 0, y), 5.0), "centroid": True, "normal": N3, "body": 0}
    on = c["fix"][-1]["on"]["box"]
    on[0][2] = max(on[0][2], P(0, E.BOW["z"][0])[2])                 # not the seat block's front, 0.3 behind the bow's face
    c["refine"] = c["refine"][:-6] + spots(z)
    return c


def bow_side(folded, z, old=False):
    r = json.loads((HERE.parent / "grip_a" / "fe.json").read_text(encoding="utf-8"))["side_folded" if folded else "side_down"]["reactions_N"]
    c = G.bow("bow_folded_turn", z) if old else bow("bow_folded_turn", z)
    a0, b0 = (-np.array(r[k]) * [1, 0, 1] for k in ("FIX6", "FIX7"))
    ym = (D["plate_in"] + D["plate_out"]) / 2
    ear = lambda q: {**fe.cyl(G.v3(q, ym), [0, 1, 0], 4.0, tol=0.05), **fe.box([q[0] - 5, D["plate_in"], q[1] - 5], [q[0] + 5, D["plate_out"] + 0.01, q[1] + 5], centroid=True), "body": 0}
    loads = [fe.force(ear(q), f.tolist()) for q, f in ((L.A0, a0), (L.B0, b0 + [0, 75.0, 0])) if np.linalg.norm(f) > 1]
    c["fix"][0]["dofs"] = "xz"                                       # the other half moves the opposite way in the side view, the same way sideways
    c["ties"][0]["dofs"] = "y"                                       # the middle screw: only sideways
    return c | {"name": f"easy_{'old_' * old}bow_side_{'folded' if folded else 'down'}", "loads": loads, "fix": c["fix"][:-1]}


def tongue(z):
    c = G.tongue_case(z)
    s = [{"at": G.v3(L.loc(*q), y), "r": 1.2, "h": 0.35 * z} for q, y in (((27.4, 5.0), 0.0), ((27.0, 2.6), 3.5), ((29.5, 7.0), 4.4))]
    return c | {"name": "easy_tongue_down", "refine": c["refine"][:-1] + s}


def lock(z):
    c = G.lock_case(z)
    s = [{"at": L_, "r": 1.2, "h": 0.3 * z} for L_ in (G.v3(L.loc(12.2, 1.8), 4.0), G.v3(L.loc(15.6, 0.0), 4.5), G.v3(L.loc(15.7, -2.5), 3.9))]
    return c | {"name": "easy_lock_folded", "refine": c["refine"] + s}


CASES = {**{b: lambda z, b=b: bow(b, z) for b in (*G.BOWS, "bow_seat")}, "bow_side_down": lambda z: bow_side(False, z), "bow_side_folded": lambda z: bow_side(True, z),
         "tongue_down": tongue, "lock_folded": lock}
OLD = {"old_bow_side_down": False, "old_bow_side_folded": True}


def main():
    fine = "--fine" in sys.argv
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or CASES:
        z = G.FINE if fine else 1.0
        if n in OLD:
            S.bow_piece, keep = TODAY, F.W
            G.W = F.W = E.OUT / "fe_today"
            F.W.mkdir(exist_ok=True)
            c = bow_side(OLD[n], z, True)
            S.bow_piece, G.W, F.W = (lambda *a: read("bow")), keep, keep
        else:
            c = CASES[n](z)
        c |= {"high_order_optimize": 0, "straighten_bad": True}
        if "--mesh" in sys.argv:
            from tools.fe import mesh
            from tools.fe.case import normalise
            q = normalise(c)
            m, _ = mesh.build_mesh(q, q["h"], q["refine"])
            area = lambda s, w: round(float(m.bf_area[mesh.faces_or_fail(m, s, w)].sum()), 1)
            print(n, "nodes", len(m.nodes), "ties mm2", [area(t["a"], "tie") for t in c["ties"]], "loads mm2", [area(t["on"], "load") for t in c["loads"]], "holds mm2", [area(t["on"], "fix") for t in c["fix"] if "point" not in t["on"] and "nodes_in" not in t["on"]], flush=True)
            continue
        if n.startswith(("tongue", "lock")):
            F.declare(3300.0 if fine else 1500.0, 9.0 if fine else 6.5)
        try:
            r = fe.solve(c, timeout_s=5400.0)
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:1500], flush=True)
            continue
        f = HERE / "fe.json"
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        k = n + "_fine" * fine
        out[k] = {"key": r["key"], "nodes": r["n_nodes"], "max_disp_mm": round(float(r["max_disp"]), 3), "contact_MPa": r.get("peak_cpress") and round(r["peak_cpress"]), "reactions_N": {a: np.round(v).tolist() for a, v in r["reactions"].items()},
                  "warnings": [str(w)[:260] for w in (r.warnings or [])], "parts": F.peaks(r, G.PART[n.replace("old_", "").split("_")[0]])}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(k, json.dumps(out[k]), flush=True)


if __name__ == "__main__":
    main()
