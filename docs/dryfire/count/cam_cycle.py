"""DRYFIRE-COUNT step 1: the cam t5 under repeated dry fires, elastic-plastic with kinematic hardening, on Winder.

The decks are DRYFIRE-SETTLE's (same mesh and supports); only the material and the steps change. One dry fire is five steps (string / cable):
cable peak 150 / 5050 N, string peak 2630 / 2170 N, no load, the second swing's string peak 3130 / 130 N (ring.json), no load.
The nodal loads of any pair come from the two decks by addition (the load model is linear in the two pulls).
NLGEOM is on: `check` showed that this CalculiX gets the kinematic rule wrong without it (252 instead of 650 MPa on a cube).
Materials (kinematic, straight hardening line; sources in README):
  cyc   453 MPa + 18000 MPa x strain: the measured cyclic curve K' 787, n' 0.07 (Meggiolaro & Castro 2004, 7075-T6) at 0.05 and 0.5 % plastic
  soft  376 MPa + 5000 MPa x strain: Agius 2018's cyclic yield, hardening set far below theirs: a pessimistic bound for the growth
    python -m docs.dryfire.count.cam_cycle check                    one cube pulled and pushed: is the solver's kinematic rule right
    python -m docs.dryfire.count.cam_cycle mid:cyc:2 fine:cyc:2 mid:soft:2:local      -> cam_cycle.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.cam_stronger import run_fe as R
from docs.dryfire.clamp_bore.cycle import steps
from tools.fe import ccx
from tools.fe.case import settings
from tools.fe.memgate import wait_for_memory

HERE = Path(__file__).resolve().parent
OUT = HERE / "cam_cycle.json"
MAT = {"cyc": (453.0, 18000.0), "soft": (376.0, 5000.0)}
DECK = {"fine": ("b4a9456b05fb2ee0", "4551b995e1baa49c", (2630.0, 2170.0)), "mid": ("f6859821b779bdd3", "6d19173ddbddb65d", (2500.0, 2000.0))}
FIRE = (("cable peak", 150.0, 5050.0), ("string peak", 2630.0, 2170.0), ("no load", 0.0, 0.0), ("second swing, string peak", 3130.0, 130.0), ("no load, after the ringing", 0.0, 0.0))
# spots on t5, part frame (DRYFIRE-SETTLE parts_fe.json)
SPOT = {"string post neck": (12.41, 11.06, 1.93), "hub foot, by the cable groove": (-1.40, 11.86, -0.71), "cable post foot": (-7.78, 12.46, -0.735)}


def plastic(name: str) -> str:
    s, h = MAT[name]
    return f"*PLASTIC, HARDENING=KINEMATIC\n{s:g},0\n{s + 0.1 * h:g},0.1\n"


def split(key: str) -> tuple[str, str]:
    p = next((settings()["cache"] / key).glob("*.inp"))
    t = p.read_text(encoding="ascii")
    i = t.index("*STEP")
    return t[t.index("*NODE"):i], t[i:]


def cloads(s: str, n: int) -> np.ndarray:
    i = s.index("*CLOAD\n") + 7
    a = np.array([x.split(",") for x in s[i:s.index("*", i)].split()], float)
    f = np.zeros((n + 1, 4))
    np.add.at(f, (a[:, 0].astype(int), a[:, 1].astype(int)), a[:, 2])
    return f


def deck(mesh: str, mat: str, n: int) -> str:
    ka, kb, sb = DECK[mesh]
    (ha, a), (hb, b) = split(ka), split(kb)
    assert ha == hb, "the two load cases are not on one mesh"
    i = ha.index("*PLASTIC") if "*PLASTIC" in ha else ha.index("*SOLID SECTION")
    ha = ha[:i] + plastic(mat) + ha[ha.index("*SOLID SECTION"):]
    nn = len(nodes_of(ha))
    fa, fb = cloads(a, nn), cloads(b, nn)
    out = "*HEADING\nDRYFIRE-COUNT\n" + ha
    for _ in range(n):
        for _name, tp, ts in FIRE:
            x, y = np.linalg.solve(np.array([[150.0, sb[0]], [5050.0, sb[1]]]), [tp, ts])
            f = x * fa + y * fb
            q = "".join(f"{i},{d},{f[i, d]:.8g}\n" for i, d in zip(*np.nonzero(f))) or "1,1,0.\n"
            out += (f"*STEP, INC=1000, NLGEOM\n*STATIC, SOLVER=PARDISO\n0.5,1.0\n*CLOAD, OP=NEW\n{q}"
                    "*NODE FILE, FREQUENCY=1000\nU\n*EL FILE, FREQUENCY=1000\nS,E,PEEQ\n*NODE PRINT, NSET=FIXALL, TOTALS=ONLY, FREQUENCY=1000\nRF\n*END STEP\n")
    return out


def nodes_of(t: str) -> np.ndarray:
    i = t.index("\n", t.index("*NODE")) + 1
    return np.array([x.split(",")[1:] for x in t[i:t.index("*", i)].split()], float)


def rigid(X: np.ndarray, U: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Best small rigid motion (shift, turn) of points X moved by U."""
    A = np.zeros((3 * len(X), 6))
    for i in range(3):
        A[i::3, i] = 1
    A[0::3, 4], A[0::3, 5] = X[:, 2], -X[:, 1]
    A[1::3, 3], A[1::3, 5] = -X[:, 2], X[:, 0]
    A[2::3, 3], A[2::3, 4] = X[:, 1], -X[:, 0]
    q = np.linalg.lstsq(A, U.ravel(), rcond=None)[0]
    return q, (A @ q).reshape(-1, 3)


def moved(X: np.ndarray, U: np.ndarray) -> dict:
    """What stays, um and mrad, seen from the hub (material within 4.5 mm of the bore's axis)."""
    r = np.hypot(X[:, 0], X[:, 1])
    hub = r < 4.5
    q, _ = rigid(X[hub], U[hub])
    A = np.cross(np.broadcast_to(q[3:], X.shape), X) + q[:3]
    W = U - A
    out = {"hub, out of round, um": round(1e3 * float(np.linalg.norm(W[hub], axis=1).max()), 2)}
    for name, p, rad in (("string post", (12.41, 10.5), 2.6), ("cable post", (-7.8, 12.5), 3.0)):
        m = np.hypot(X[:, 0] - p[0], X[:, 1] - p[1]) < rad
        out[name + ", mean shift, um"] = [round(1e3 * float(v), 2) for v in W[m].mean(0)]
    for name, m in (("string groove side (z > 0.5)", X[:, 2] > 0.5), ("cable groove side (z < -0.5)", X[:, 2] < -0.5)):
        out[name + ", largest, um"] = round(1e3 * float(np.linalg.norm(W[m], axis=1).max()), 2)
    return out


def main(arg: str) -> None:
    mesh, mat, n = arg.split(":")[:3]
    where = "local" if arg.endswith(":local") else "winder"
    arg = f"{mesh}:{mat}:{n}"
    w = settings()["cache"] / f"dryfire_count_{mesh}_{mat}_{n}"
    w.mkdir(exist_ok=True)
    inp = w / f"dfc_{mesh}_{mat}_{n}.inp"
    t = deck(mesh, mat, int(n))
    if not inp.with_suffix(".frd").exists():
        inp.write_text(t, encoding="ascii", newline="\n")
        if where == "local":
            wait_for_memory(3.0)
        print(arg, ccx.run_ccx(inp, where, 10800, hint=dict(n_nodes=len(nodes_of(t)), nonlinear=True, expect_s=3600)), flush=True)
    B = nodes_of(t)
    X = R.B_to_part(B)
    # displacement directions into the part frame: the map is rigid, so take it from three unit steps
    o = R.B_to_part(np.zeros((1, 3)))[0]
    Q = np.array([R.B_to_part(np.eye(3)[i:i + 1])[0] - o for i in range(3)])
    S = steps(inp.with_suffix(".frd"), len(B))
    assert len(S) == len(FIRE) * int(n), len(S)
    rows, keep = [], {}
    near = {k: np.nonzero(np.linalg.norm(X - np.array(p), axis=1) < 0.45)[0] for k, p in SPOT.items()}
    pe = [s["PE"][:, 0] if "PE" in s else s["PEEQ"][:, 0] for s in S]
    at = {k: int(j[np.argmax(pe[-1][j])]) for k, j in near.items()}
    for i, s in enumerate(S):
        r = dict(fire=i // len(FIRE) + 1, state=FIRE[i % len(FIRE)][0])
        dp = pe[i] - (pe[i - 1] if i else 0)
        r["plastic strain added in this step, largest anywhere, %"] = round(100 * float(dp.max()), 4)
        r["nodes that flowed"] = int((dp > 1e-6).sum())
        r["whole cam, total, %"] = [round(100 * float(pe[i].max()), 4), X[int(pe[i].argmax())].round(2).tolist()]
        r["spots"] = {k: dict(total_pct=round(100 * float(pe[i][j]), 4), added_pct=round(100 * float(dp[j]), 5), stress_B_MPa=s["STRESS"][j].round(1).tolist(),
                              strain_B=[round(float(v), 7) for v in s["TOSTRAIN"][j]] if "TOSTRAIN" in s else None) for k, j in at.items()}
        if FIRE[i % len(FIRE)][1] == 0:
            r["stays"] = moved(X, s["DISP"] @ Q)
        rows.append(r)
    np.savez_compressed(w / "steps.npz", stress=np.array([q["STRESS"] for q in S], np.float32), peeq=np.array(pe, np.float32), disp=np.array([q["DISP"] for q in S], np.float32))
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    db[arg] = dict(label=f"simulated, elastic-plastic, {mesh} mesh", material=dict(name=mat, yield_MPa=MAT[mat][0], hardening_MPa=MAT[mat][1], rule="kinematic"),
                   folder=str(w.name), fields="steps.npz", n_nodes=len(B), spot_nodes={k: [j, X[j].round(3).tolist()] for k, j in at.items()}, steps=rows)
    OUT.write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(arg, json.dumps(rows, default=float)[:3000], flush=True)


def check() -> None:
    """A unit cube, one C3D8, uniaxial: +2 %, -2 %, +2 % ... total strain against the hand answer of the straight kinematic rule."""
    w = settings()["cache"] / "dryfire_count_cube"
    w.mkdir(exist_ok=True)
    s0, h = MAT["cyc"]
    nd = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    t = "*NODE, NSET=N\n" + "".join(f"{i + 1},{a},{b},{c}\n" for i, (a, b, c) in enumerate(nd)) + "*ELEMENT, TYPE=C3D8, ELSET=B\n1,1,2,3,4,5,6,7,8\n"
    t += "*MATERIAL, NAME=M\n*ELASTIC\n71700,0.33\n" + plastic("cyc") + "*SOLID SECTION, ELSET=B, MATERIAL=M\n"
    t += "*BOUNDARY\n1,3,3\n2,3,3\n3,3,3\n4,3,3\n1,1,2\n4,1,1\n2,2,2\n5,1,1\n8,1,1\n5,2,2\n6,2,2\n"
    path = (0.02, -0.02, 0.02, 0.0, 0.02)
    for e in path:
        t += f"*STEP, INC=1000, NLGEOM\n*STATIC\n0.1,1.0,1e-6,0.1\n*BOUNDARY\n5,3,3,{e}\n6,3,3,{e}\n7,3,3,{e}\n8,3,3,{e}\n*NODE FILE, FREQUENCY=1000\nU\n*EL FILE, FREQUENCY=1000\nS,PEEQ\n*END STEP\n"
    p = w / "cube.inp"
    p.write_text(t, encoding="ascii", newline="\n")
    ccx.run_ccx(p, "local", 300)
    E, ep, a, rows = 71700.0, 0.0, 0.0, []
    for e, s in zip(path, steps(p.with_suffix(".frd"), 8)):
        tr = E * (e - ep) - h * ep
        if abs(tr) > s0:
            ep += np.sign(tr) * (abs(tr) - s0) / (E + h)
        rows.append(dict(strain=e, ccx_MPa=round(float(s["STRESS"][0, 2]), 1), hand_MPa=round(E * (e - ep), 1)))
    print(rows)
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    db["check"] = dict(what="one cube, kinematic rule, solver against the hand answer", rows=rows)
    OUT.write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        check() if a == "check" else main(a)
