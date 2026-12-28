"""AXLE-PLAY: how far the limb's end turns in the clamp's pocket under a couple, for every load, from LIMB-PRESS's contact model (press.py) without friction.

Same bodies, gaps and load paths as press.json; only the limb's grid is coarser (k 1.6: the turn needs no fine pressures) and the couple is swept.
Turn: limb's section at the mouth against the clamp's pocket, the elastic give of the 13 mm of limb outside the clamp taken off (dyn.py's limb has it).
y: about the limb's flat normal (its play in the 30.1 length); x: about the limb's own length (its play in the 5.1 width).

    python -m docs.axle_play.curves        -> curves.json (F: axle force of one side, N; ratio: couple / F, mm; turns in mrad)"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.axle_bend import model as M
from docs.limb_press import press as S
from docs.limbclamp_one import pocket as P

HERE = Path(__file__).resolve().parent
OUT = HERE / "curves.json"
K = 1.6
SHAPES = {"today": ("old", {}), "one-piece": ("new", {}), "opened 0.05": ("new", dict(crown=(11.0, 0.05), wrap="ends")), "opened 0.10": ("new", dict(crown=(11.0, 0.10), wrap="ends"))}
FS = {"brace": (300.0, 700.0, 1200.0, 1815.0, 2800.0, 4750.0), "full draw": (823.0,)}
RY = (-12.0, -8.0, -6.0, -4.5, -3.0, -1.5, 0.0, 1.5, 3.0, 4.0, 4.5, 5.0, 5.7, 6.5, 8.0, 12.0)
RX = (-6.0, -3.0, -1.0, 0.0, 1.0, 3.0, 6.0)


def limb(k=K, mat="nom"):
    """press.build_limb, with the two load directions (at rest / at full draw) and a couple about the limb's length added."""
    f = S.WORK / f"limbplay_{mat}_{int(100 * k)}.npz"
    base = S.build_limb(k, mat)
    if not f.exists():
        X, hexa, xs, sec, Q = S.limb_mesh(k)
        near = lambda q: int(np.argmin(np.linalg.norm(X - q, axis=1)))  # noqa: E731
        a, b, c = near([S.XL, 0, -10]), near([S.XL, 0, 10]), near([26, 0, 0])
        s = S.Solver(S.assemble(X, hexa, S.stiffness(S.LIMB[mat]), "hex"), [3 * a, 3 * a + 1, 3 * a + 2, 3 * b, 3 * b + 1, 3 * c + 1])
        keep, cols = S.TIP_DIRS["brace"], []
        try:
            for d in ("brace", "full draw"):
                S.TIP_DIRS["brace"] = S.TIP_DIRS[d] if d != "brace" else keep
                q = S.limb_loads(X, xs, sec, Q, "shot")[0]
                cols.append(q[:, 0] / P.STATES["shot"][1])
        finally:
            S.TIP_DIRS["brace"] = keep
        cols.append(q[:, 1])
        n2, t = len(sec), np.zeros(3 * len(X))                # couple about x on the end face: shear that turns, y = -z, z = +y
        i = (len(xs) - 1) * n2 + np.arange(n2)
        t[3 * i + 1], t[3 * i + 2] = -sec[:, 1], sec[:, 0]
        cols.append(t / (sec**2).sum())
        W = np.column_stack(cols)
        n = 3 * base["node"][:, None] + np.arange(3)
        U = s(W)
        s.close()
        np.savez(f, u=np.einsum("ij,ijk->ik", base["n"], U[n]), r=S.rigid(X).T @ W)
    z = np.load(f)
    return base, z["u"], z["r"]


def turn(L, C, g, u, r, d, F, my, mx):
    w = np.zeros(4)
    w[d], w[2], w[3] = F, my, mx
    p, q, _ = S._solve(L, C, g, u @ w, r @ w)
    qc = np.linalg.lstsq(L["R"], C["C"] @ p, rcond=None)[0]
    e = 13.0 * np.array([mx / (3800.0 * M.SEC["J"]), my / (M.E_LIMB * M.SEC["I_edge"])])
    return [round(1e3 * float(v), 3) for v in (q[3:5] - qc[3:5] - e)]


def main():
    L, u, r = limb()
    out = {"label": "simulated, one density", "limb_grid": K, "turn_mrad": {}, "check_against_press_json_deg": {}}
    ref = json.loads((S.HERE / "press.json").read_text(encoding="utf-8"))["cases"]
    cl = {b: S.on_limb(L, S.build_clamp(b, 1.4)) for b in ("old", "new")}
    for n, (b, gk) in SHAPES.items():
        g = S.gap(L, old=b == "old", **gk)
        for st, F, my in (("shot", 1814.5, 10361.0), ("shot", 1814.5, 5180.0), ("dry", 4750.0, 22370.0), ("dry", 4750.0, 11185.0)):
            k = ("opened|{}|mu 0.0|depth 0.05" if n == "opened 0.05" else ("opened" if n == "opened 0.10" else n) + "|{}|mu 0.0").format(st)
            if my < 1.2e4 and my not in (10361.0,):
                k = k.replace("mu 0.0", "half the twist")
            if k in ref and not ("depth" in k and "half" in k):
                here = turn(L, cl[b], g, u, r, 0, F, my, 0.0)[1]
                out["check_against_press_json_deg"][k] = [round(float(np.degrees(here * 1e-3 + 13 * my / (M.E_LIMB * M.SEC["I_edge"]))), 3), ref[k]["limb_turn_in_clamp_deg"][1]]
        print(n, out["check_against_press_json_deg"], flush=True)
        o = out["turn_mrad"][n] = {}
        for d, fs in FS.items():
            o[d] = dict(F=list(fs), ratio_y=list(RY), turn_y=[[turn(L, cl[b], g, u, r, int(d != "brace"), F, a * F, 0.0)[1] for a in RY] for F in fs],
                        ratio_x=list(RX), turn_x=[[turn(L, cl[b], g, u, r, int(d != "brace"), F, 0.0, a * F)[0] for a in RX] for F in fs])
            print(n, d, json.dumps(o[d]), flush=True)
        o["turn_x_with_5.7_about_y"] = [turn(L, cl[b], g, u, r, 0, 1815.0, 5.7 * 1815, a * 1815.0) for a in RX]
        print(o["turn_x_with_5.7_about_y"], flush=True)
        OUT.write_text(json.dumps(out) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.exit(main())
