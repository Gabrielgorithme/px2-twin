"""HOLDER-SLIP: the runs and what is read from them. Whole holder, whole screws.

    python -m docs.dryfire.holder.run <load>:<gap>:<mu>:<mesh>[:<variant>] ...     -> results.json
    python -m docs.dryfire.holder.run <case>@<folder in fe_cache>     reads a solve that finished after its session ended
load dry | shot; gap all | front | rear | centred (model.GAPS); mesh c (coarse: forces and movement only) | s, s2, s3 (three sizes at the judged corners) | f1, f2 (s2 plus two sizes in the wall ahead of the front screw) | a | b (stresses)
"""
from __future__ import annotations

import json
import re
import sys

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps as frd_steps
from docs.dryfire.holder import model as M
from tools.fe import ccx

OUT = M.HERE / "results.json"
LOADS = {"dry": "dry_5050", "shot": "shot_154gr_E40"}
MESH = {"c": dict(h=3.0), "s": dict(h=3.0, hb=0.26, only=True), "s2": dict(h=3.0, hb=0.26, only=True), "s3": dict(h=3.0, hb=0.18, only=True), "f1": dict(h=3.0, hb=0.26, only=True), "f2": dict(h=3.0, hb=0.26, only=True), "a": dict(h=2.0, hw=0.45, hb=0.30), "b": dict(h=2.0, hw=0.45, hb=0.17)}
WALL = {"f1": 0.36, "f2": 0.24}                                         # s2 plus this element size in the wall ahead of the front screw
NAMES = ("preload", "fire", "after", "fire 2")
AS, DS = 8.78, 3.344                                                    # M4: stress area, its diameter (mm)
SY_BOLT = {"12.9": 1100.0, "8.8": 640.0}
SPOTS = {"slot corner": ((-56.66, 1.46, 7.2), 1.2), "glued corner": ((-56.84, 4.0, 6.61), 1.2), "behind the rear screw": ((-58.2, 6.9, 0.7), 1.2)}


def contact_forces(text):
    """{(step, pair): (force 3, moment about the origin 3)} on the slave faces, half model."""
    out, step = {}, 0
    L = text.splitlines()
    for i, ln in enumerate(L):
        q = re.search(r"S T E P\s+(\d+)", ln)
        if q:
            step = int(q.group(1))
        q = re.search(r"slave set CS(\d+)", ln)
        if q:
            v = next(x.split() for x in L[i + 3:i + 7] if len(x.split()) == 6)
            out[step, int(q.group(1))] = np.array([float(x) for x in v])
    return out


def screws(cf, st, gaps):
    out = {}
    for i, (nm, x) in enumerate(M.SCREWS.items()):
        head, wall = cf[st, 2 + 2 * i], cf.get((st, 3 + 2 * i), np.zeros(6))
        q = 2 * (head - wall)                                           # holder on screw, whole screw
        cx = x + M.R_HOLE - M.R_SHANK - gaps[i]
        V, N = q[0], q[1]
        m4 = q[5] - (cx * q[1] - M.JOINT * q[0])                          # moment about z at the joint plane
        m = m4 - (M.JOINT - M.THREAD0) * V                             # at the first engaged thread
        W = np.pi * DS**3 / 32
        s = N / AS + abs(m) / W
        vm = float(np.hypot(s, np.sqrt(3) * V / AS))
        out[nm] = dict(shear_N=V, tension_N=N, wall_N=-2 * wall[0], bend_Nmm=m, vm_MPa=vm, u_129=vm / 1100, u_88=vm / 640,
                       bend_plastic_ratio=abs(m) / (1.7 * W * 1100))
    return out


def around(X, vm, pe, ids):
    if not len(ids):
        return None
    i, j = ids[np.argmax(vm[ids])], ids[np.argmax(pe[ids])]
    return dict(vm=vm[i], at=X[i].round(2).tolist(), peeq_pct=100 * pe[j], peeq_at=X[j].round(2).tolist())


def read(d, inp, mesh, gaps):
    cf = contact_forces(inp.with_suffix(".dat").read_text(errors="replace"))
    S = frd_steps(inp.with_suffix(".frd"), len(mesh.nodes))
    X, T, B = mesh.nodes, mesh.tets, mesh.body
    P = X[T[:, :4]]
    vol = np.abs(np.einsum("ij,ij->i", P[:, 1] - P[:, 0], np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]))) / 6
    hold, ris = np.unique(T[B == 0]), np.unique(T[B == 1])
    lip = hold[(X[hold, 0] < -60.99)]
    end = ris[(X[ris, 0] < -57.99) & (X[ris, 1] > 0)]
    row = dict(nodes=len(X), folder=d.name, steps={}, solve=json.loads((d / "done.json").read_text()) if (d / "done.json").exists() else None)
    for k, s in enumerate(S):
        vm, pe, U = ccx.von_mises(s["STRESS"]), s["PE" if "PE" in s else "PEEQ"][:, :1].ravel(), s["DISP"]
        joint, lipc = 2 * cf[k + 1, 0], 2 * cf.get((k + 1, 1), np.zeros(6))
        el = lambda b: float(2 * vol[(B == b) & (pe[T].mean(1) > 1e-3)].sum())  # noqa: E731
        q = dict(joint_friction_N=joint[0], joint_press_N=joint[1], lip_N=lipc[0], screws=screws(cf, k + 1, gaps),
                 move_mm=dict(along=float(U[lip, 0].mean() - U[end, 0].mean()), out=float(U[lip, 1].mean() - U[end, 1].mean())),
                 yielded_mm3=dict(holder=el(0), riser=el(1)))
        z = {n: around(X, vm, pe, hold[np.linalg.norm(X[hold] - c, axis=1) < r]) for n, (c, r) in {**SPOTS, "behind the rear screw": ((M.EDGE[0] + 0.05, M.EDGE[1], 0.7), 1.2)}.items()}
        face = X[hold][np.abs(X[hold, 2]) < 0.05][:, 0].max()                # the holder's free front face
        z["front wall, free face"] = around(X, vm, pe, hold[(X[hold, 0] > face - 0.02) & (X[hold, 2] < 5) & (X[hold, 1] > 3.9)])
        for nm, x in M.SCREWS.items():
            z[f"hole {nm}"] = around(X, vm, pe, hold[(np.hypot(X[hold, 0] - x, X[hold, 2]) < 3.8) & (X[hold, 1] > 3.9)])
            z[f"riser thread {nm}"] = around(X, vm, pe, ris[(np.hypot(X[ris, 0] - x, X[ris, 2]) < 3.4) & (X[ris, 1] > -2)])
        away = np.min([np.hypot(X[hold, 0] - x, X[hold, 2]) for x in M.SCREWS.values()], axis=0) > 3.8
        z["holder away from holes"], z["riser anywhere"] = around(X, vm, pe, hold[away]), around(X, vm, pe, ris)
        q["spots"] = z
        row["steps"][NAMES[k]] = q
    return row


def main():
    for a in sys.argv[1:]:
        a, tail = (a.split("@")[0], a) if "@" in a else (a, "")
        q = a.split(":")
        lc = M.FT.holder_load(LOADS[q[0]])
        gaps = M.GAPS[q[1]]
        kw = dict(MESH[q[3]])
        mod = {}
        if len(q) > 4:
            from docs.dryfire.holder import variants as V
            mod = V.VARIANTS[q[4]]
            mod["prepare"]()
        c = M.case(gaps, float(q[2]), lc["axial_N"], lc["rear_N"], name="HS_" + a.replace(":", "_").replace(".", ""), **kw)
        if mod:
            c = mod["apply"](c, gaps, float(q[2]))
        if "@" in tail:                                                  # read a finished folder (the mesher is not repeatable, so a rerun would solve again)
            d, inp, mesh = M.saved(tail.split("@")[1], c["name"])
        else:
            d, inp, mesh = M.solve(c, float(q[2]), M.ALPHA, mats=mod.get("mats"), balls=M.balls(0.7 if q[3] == "s3" else 1.0, WALL.get(q[3])) if q[3] in ("s2", "s3", "f1", "f2") else [], steps=(1.0,) if q[0] == "dry" and (mod or q[3] in ("s2", "s3", "f1", "f2")) else (1.0, 0.02))        # those: no unloading step
        r = read(d, inp, mesh, gaps)
        out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        out[a] = r
        OUT.write_text(json.dumps(out, indent=1, default=lambda v: float(f"{float(v):.5g}")) + "\n", encoding="utf-8", newline="\n")
        f = r["steps"]["fire"]
        print("DONE", a, r["nodes"], r["solve"], "friction", round(f["joint_friction_N"]), "move", f["move_mm"], r["steps"].get("after", {}).get("move_mm"), "yield", f["yielded_mm3"], flush=True)
        for n, v in f["screws"].items():
            print("  ", n, {k: round(float(x), 2) for k, x in v.items()}, flush=True)
        for n, v in f["spots"].items():
            print("  ", n, v and (round(v["vm"]), v["at"], round(v["peeq_pct"], 3)), flush=True)


if __name__ == "__main__":
    main()
