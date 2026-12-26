"""HOLDER-SHARE: the runs. Whole holder, whole screws, whole dowels.

    python -m docs.dryfire.holder_share.run <load>:<kind>:<play>:<hw> ...        -> results.json
    python -m docs.dryfire.holder_share.run <case>@<folder in fe_cache>          reads a finished solve again
load dry | shot; kind screws | dowels | d4s | d3 | d4t | m5 | m6 | m8 | m8c | m8l (model.KINDS; play of the m kinds: one number); play: hundredths of a mm left at each screw (front, middle, rear) or dowel (front, rear) when the first
one touches, e.g. 0-2-2; hw: element size (hundredths of a mm) at the holes that carry, L after it = light mesh, R30 after that = 0.30 mm at the chamfers under the heads. play 0s0-5: dowel touching, then 0 left at the front screw and 0.05 at the rear one. Friction 0.1 (worst, assumed) everywhere.
"""
from __future__ import annotations

import json
import sys

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps as frd_steps
from docs.dryfire.holder import model as M
from docs.dryfire.holder import run as R
from docs.dryfire.holder_share import model as S
from tools.fe import ccx

HERE = S.__file__.rsplit("model.py", 1)[0]
OUT = HERE + "results.json"


def scan(X, vm, pe, ids, sy, touch, floor=0.6):
    """Every spot above floor x yield, worst first, 1.2 mm apart."""
    left, rows = ids[np.argsort(-vm[ids])], []
    while len(left) and vm[left[0]] > floor * sy and len(rows) < 14:
        i = left[0]
        near = ids[np.linalg.norm(X[ids] - X[i], axis=1) < 1.2]
        rows.append(dict(at=X[i].round(2).tolist(), MPa=float(vm[i]), u=float(vm[i] / sy), strain_pct=100 * float(max(pe[near].max(), 0)), face="contact" if touch[i] else "free"))
        left = left[np.linalg.norm(X[left] - X[i], axis=1) >= 1.2]
    return rows


def read(d, inp, mesh, kind, gaps, play):
    on = [n for n, g in zip(S.DOWELS, play) if g <= 0.02]                    # the dowels that have a contact pair, in order
    row = R.read(d, inp, mesh, gaps)
    cf = R.contact_forces(inp.with_suffix(".dat").read_text(errors="replace"))
    fr = frd_steps(inp.with_suffix(".frd"), len(mesh.nodes))
    X, T, B = mesh.nodes, mesh.tets, mesh.body
    hold, ris = np.unique(T[B == 0]), np.unique(T[B == 1])
    touch = (np.abs(X[:, 1] - M.JOINT) < 0.02) | (np.abs(X[:, 1] - M.SEATS["front"]) < 0.02)
    for x in M.SCREWS.values():
        touch |= np.abs(np.hypot(X[:, 0] - x, X[:, 2]) - M.R_HOLE) < 0.02
    for x in S.DOWELS.values() if kind != "screws" else ():
        touch |= np.abs(np.hypot(X[:, 0] - x, X[:, 2]) - S.R_DH) < 0.005
    for k, s in enumerate(fr):
        q = row["steps"][R.NAMES[k]]
        vm, pe = ccx.von_mises(s["STRESS"]), s["PE" if "PE" in s else "PEEQ"][:, 0]
        q["holder_scan"] = scan(X, vm, pe, hold, 276.0, touch)
        q["riser_scan"] = scan(X, vm, pe, ris, 460.0, touch)
        if kind != "screws":
            q["dowels"] = {}
            for i, (n, x) in enumerate(S.DOWELS.items()):
                w = 2 * cf.get((k + 1, 2 + 2 * len(M.SCREWS) + on.index(n)), np.zeros(6)) if n in on else np.zeros(6)
                pin = np.unique(T[B == 2 + 3 * len(M.SCREWS) + i])
                r = np.hypot(X[:, 0] - x, X[:, 2])
                hh, rr = hold[(r[hold] < S.R_DH + 0.6)], ris[(r[ris] < S.R_DH + 0.9)]
                q["dowels"][n] = dict(carries_N=float(w[0]), pin_vm=float(vm[pin].max()), hole_vm=float(vm[hh].max()), hole_strain_pct=100 * float(pe[hh].max()),
                                      hole_at=X[hh[np.argmax(vm[hh])]].round(2).tolist(), riser_vm=float(vm[rr].max()), riser_strain_pct=100 * float(pe[rr].max()))
    return row


def main():
    for a in sys.argv[1:]:
        a, _, folder = a.partition("@")
        load, kind, play, size = a.split(":")
        hw, _, rim = size.partition("R")
        lc = M.FT.holder_load(R.LOADS[load])
        play, _, sp = play.partition("s")
        gaps = tuple(int(v) / 100 for v in play.split("-"))
        c, sg = S.case(kind, gaps, 0.1, lc["axial_N"], lc["rear_N"], int(hw.rstrip("L")) / 100, "SH_" + a.replace(":", "_").replace("-", "_"), light=hw.endswith("L"), rim=int(rim) / 100 if rim else None, screw=tuple(int(v) / 100 for v in sp.split("-")) if sp else None)
        if folder:
            d, inp, mesh = M.saved(folder, c["name"])
        else:
            d, inp, mesh = M.solve(c, 0.1, M.ALPHA, mats=[M.AL6061, M.AL7075] + [M.STEEL] * (3 * len(M.SCREWS) + (0 if kind == "screws" else len(S.DOWELS))), balls=[dict(at=[M.SCREWS["rear"] - M.R_HOLE, M.SEATS["rear"], 0.1], r=0.2, h=int(rim) / 100)] if rim else [] if hw.endswith("L") else M.balls(1.0, 0.36), steps=(1.0,))
        r = read(d, inp, mesh, kind, sg, gaps)
        try:
            out = json.loads(open(OUT, encoding="utf-8").read())
        except FileNotFoundError:
            out = {}
        out[a] = r
        with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(out, indent=1, default=lambda v: float(f"{float(v):.5g}")) + "\n")
        f = r["steps"]["fire"]
        print("DONE", a, d.name, r["nodes"], r["solve"], "friction", round(f["joint_friction_N"]), "move", f["move_mm"], flush=True)
        for n, v in {**f["screws"], **f.get("dowels", {})}.items():
            print("  ", n, {k: round(float(x), 2) if isinstance(x, float) else x for k, x in v.items()}, flush=True)
        for w in ("holder_scan", "riser_scan"):
            for v in f[w]:
                print("  ", w, v["at"], round(v["MPa"]), round(v["u"], 2), round(v["strain_pct"], 3), v["face"], flush=True)


if __name__ == "__main__":
    main()
