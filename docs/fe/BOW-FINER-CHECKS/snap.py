"""BOW-FINER-CHECKS: the lever let go at the click, again and again: does the hinge hole keep opening?  Elastic-plastic, kinematic hardening, contact, on Winder.

The model is docs/cad/BOW-EDITS-CAD/arm_fe.py's (his saved arm, hub R5.7, hole closed outside, mouth R0.3; pin 3 x 31.4; the three body plates as one 9 mm ring
held at r 9). Loads, supports and contact: docs/cad/BODY-PINS/pivot_cases.py. One solve = N slips: load to the full kick, back to 15 %, and again (clamp_bore/cycle.py's way:
nearer to nothing the contact does not settle).
The deck is tools/fe's own; only the material's hardening rule and the load's course in time change (one step, one amplitude: a new *STEP lays the contact out again).
Materials, as docs/dryfire/count/cam_cycle.py (large strains on: this CalculiX gets the kinematic rule wrong without it):
  soft  376 MPa + 5000 MPa x strain, kinematic: pessimistic for growth       cyc  453 MPa + 18000 MPa x strain, kinematic: the measured cyclic curve
  iso   the handbook curve of the first load (460 at 0, 529 at 5 %), isotropic: cannot show growth, only the first dent
  el    never yields: what "let off" reads here is the error of the method, and the full load's stress is the range one slip works through
    python docs/fe/BOW-FINER-CHECKS/snap.py run  <force, both arms>:<material>:<element at the edge>:<slips>[:<largest time increment, 0.5>] ...      -> snap.json
    python docs/fe/BOW-FINER-CHECKS/snap.py read <same> ...                                                          (finished solves only)
    python docs/fe/BOW-FINER-CHECKS/snap.py ball <an el solve> ...                                                   does the hole settle?
ball: Melan's rule for a kinematic material. If all the stress states of the never-yielding solve (full, let off, no load) fit in one ball of radius below the
first yield of the curve, at every point, the metal yields a bounded amount and then stops, however often the load comes back. The rule is proven without friction;
with friction (0.1 here) it is an indication, so it goes beside the slip-by-slip solves, not instead of them.
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "docs/cad/BODY-PINS"), str(ROOT / "docs/cad/BOW-EDITS-CAD")]
import arm_fe as A  # noqa: E402
import pivot_cases as C  # noqa: E402
import pivot_geo as G  # noqa: E402
from docs.dryfire.clamp_bore.cycle import steps as frd_steps  # noqa: E402
from tools.fe import ccx  # noqa: E402
from tools.fe.case import normalise, settings  # noqa: E402
from tools.fe.mesh import build_mesh  # noqa: E402

OUT = HERE / "snap.json"
LOW, FULL = 0.15, 2708.0
RULE = {"soft": ("*PLASTIC, HARDENING=KINEMATIC", [(376., 0.), (876., .1)]), "cyc": ("*PLASTIC, HARDENING=KINEMATIC", [(453., 0.), (2253., .1)]),
        "iso": ("*PLASTIC", [(460., 0.), (529., .05)]), "el": ("*PLASTIC, HARDENING=KINEMATIC", [(9000., 0.), (9100., .1)])}


def deck(text, rule, n, scale, dt="0.5"):
    """tools/fe's one-step deck -> one step over time 0 to 2n: full load at 1, 3, 5 ..., 15 % at 2, 4, 6 ..."""
    head, rows = RULE[rule]
    text, k = re.subn(r"\*PLASTIC\n(?:[\d.,e+-]+\n)+", head + "\n" + "".join(f"{s:g},{e:g}\n" for s, e in rows), text)
    assert k == 2, k
    a = [(0., 0.)] + [(float(t), scale if t % 2 else LOW * scale) for t in range(1, 2 * n + 1)]
    amp = "*AMPLITUDE, NAME=SLIP\n" + "".join(f"{t:g},{v:.6g}\n" for t, v in a)
    tp = "*TIME POINTS, NAME=TP\n" + "".join(f"{t:g}\n" for t in range(1, 2 * n + 1))
    h, s = text.split("*STEP", 1)
    s = "*STEP" + s
    s, k = re.subn(r"(\*STATIC, SOLVER=\w+)\n[\d.,e+-]+\n", rf"\1\n0.2,{2 * n}.,1e-5,{dt}\n", s)
    assert k == 1
    for w in ("NODE", "EL", "CONTACT"):
        s = s.replace(f"*{w} FILE\n", f"*{w} FILE, TIME POINTS=TP\n")
    s = re.sub(r"(\*NODE PRINT, NSET=\w+), TOTALS=ONLY", r"\1, TOTALS=ONLY, TIME POINTS=TP", s)
    assert "*CLOAD\n" in s
    return h + amp + tp + s.replace("*CLOAD\n", "*CLOAD, AMPLITUDE=SLIP\n")


def make(arg):
    F, rule, hm, n, *dt = arg.split(":")
    c = A.case("kick", float(hm))
    c["material"] = [C.PLASTIC, C.PIN, C.PLASTIC]
    c["name"], c["nlgeom"] = f"BFC_snap_{F}_{rule}_{hm.replace('.', 'p')}_{n}" + "".join("_dt" + x.replace(".", "p") for x in dt), True
    c = normalise(c)
    root = settings()["cache"]
    known = next((p for p in root.glob("BFCS_*/arg.txt") if p.read_text() == arg), None)
    if known:                                                       # gmsh does not number a mesh the same way twice: the deck once sent is the case
        return known.parent, next(known.parent.glob("*.inp"))
    mesh, _ = build_mesh(c, c["h"], c["refine"])
    tmp = ROOT / "scratch/bfc" / f"{c['name']}.inp"
    ccx.write_inp(tmp, mesh, c)
    text = deck(tmp.read_text(encoding="ascii"), rule, int(n), float(F) / FULL, *dt)
    d = root / ("BFCS_" + hashlib.sha256(text.encode()).hexdigest()[:16])
    d.mkdir(exist_ok=True)
    np.savez_compressed(d / "mesh.npz", nodes=mesh.nodes, tets=mesh.tets, body=mesh.body)
    (d / f"{c['name']}.inp").write_text(text, encoding="ascii", newline="\n")
    (d / "arg.txt").write_text(arg, newline="\n")
    return d, d / f"{c['name']}.inp"


def run(arg):
    d, inp = make(arg)
    z = np.load(d / "mesh.npz")
    n = int(arg.split(":")[3])
    print(arg, d.name, len(z["nodes"]), "nodes", flush=True)
    if not (d / "done.json").exists():
        q = ccx.run_ccx(inp, "winder", 7200, hint=dict(n_nodes=len(z["nodes"]), nonlinear=True, expect_s=600 * n, peak_gb=2.0))
        (d / "done.json").write_text(json.dumps(q), newline="\n")
        print(arg, q, flush=True)
    read(arg)


def rigid(X, U):
    """Small rigid motion that fits points X moved by U: (shift at the origin, turn)."""
    M = np.zeros((3 * len(X), 6))
    for i in range(3):
        M[i::3, i] = 1
    M[0::3, 4], M[0::3, 5] = X[:, 2], -X[:, 1]
    M[1::3, 3], M[1::3, 5] = -X[:, 2], X[:, 0]
    M[2::3, 3], M[2::3, 4] = X[:, 1], -X[:, 0]
    q = np.linalg.lstsq(M, U.ravel(), rcond=None)[0]
    return q[:3], q[3:]


def read(arg):
    d, inp = make(arg)
    if not ((d / "done.json").exists() or (d / "stopped.txt").exists()):
        print(arg, "not finished")
        return
    z = np.load(d / "mesh.npz")
    X, T, B = z["nodes"], z["tets"], z["body"]
    S = frd_steps(inp.with_suffix(".frd"), len(X))
    n = int(arg.split(":")[3])
    stopped = len(S) < 2 * n                                       # the contact stopped settling: the slips that did finish are read
    assert len(S) >= 2 and (len(S) == 2 * n or (d / "stopped.txt").exists()), len(S)
    S = S[:len(S) // 2 * 2]
    f, H = C.forces("kick")
    e = (f + H) / np.hypot(*(f + H))                                # the way the arm is pushed: arm on pin, pin on plates
    ids = [np.unique(T[B == b]) for b in range(3)]
    SH = e * (G.R_ARM - G.R_PIN + G.R_PLATE - G.R_PIN + .001)       # arm's hole centre as solved: every play closed the way of the push
    r0, r2 = np.hypot(*(X[:, :2] - SH).T), np.hypot(*X[:, :2].T)
    arm, pin, pla = ids
    hub = arm[(r0[arm] > 3.6) & (r0[arm] < 5.75) & (X[arm, 2] < -6.0)]                              # hub metal away from the hole
    ring = pla[r2[pla] > 5]
    wall_a = arm[(np.abs(r0[arm] - G.R_ARM) < .004) & (X[arm, 2] > -10.35)]
    wall_p = pla[np.abs(r2[pla] - G.R_PLATE) < .004]
    rows = []
    pe = lambda s: s["PE" if "PE" in s else "PEEQ"][:, 0]  # noqa: E731

    for i, s in enumerate(S):
        # let off: what 15 % of the load still bends is taken away with the elastic way back from full load (straight line to no load)
        U = s["DISP"] if i % 2 == 0 else s["DISP"] - LOW / (1 - LOW) * (S[i - 1]["DISP"] - s["DISP"])
        row = dict(slip=i // 2 + 1, load="let off" if i % 2 else "full")
        for nm, w, ref, c0 in (("arm", wall_a, hub, SH), ("plate", wall_p, ring, 0 * SH)):
            t, q = rigid(X[ref], U[ref])
            V = U[w] - t - np.cross(np.broadcast_to(q, (len(w), 3)), X[w])
            rad = X[w, :2] - c0
            rad /= np.hypot(*rad.T)[:, None]
            g = (V[:, :2] * rad).sum(1)                             # wall moved outward = hole larger
            j = int(np.argmax(g))
            row[nm] = dict(hole_wall_out_um=round(1e3 * float(g[j]), 2), at=X[w[j]].round(2).tolist())      # largest anywhere on the hole's wall
            way = -e if nm == "arm" else e                          # side of the hole that is pressed
            near = (rad @ way) > np.cos(np.radians(25))
            dz = np.abs(X[w, 2] - (-6.4 if nm == "arm" else -6.0))
            for lo, hi in ((0, .35), (.35, .8), (.8, 1.5), (1.5, 2.5)):
                k = near & (dz >= lo) & (dz < hi)
                row[nm][f"mean {lo} to {hi} mm in, um"] = round(1e3 * float(g[k].mean()), 2) if k.any() else None
            P = pe(s)[ids[0 if nm == "arm" else 2]]
            row[nm]["plastic_strain_pct"] = round(100 * float(P.max()), 3)
            row[nm]["strain_at"] = X[ids[0 if nm == "arm" else 2][int(P.argmax())]].round(2).tolist()
            row[nm]["vm_MPa"] = round(float(ccx.von_mises(s["STRESS"])[ids[0 if nm == "arm" else 2]].max()), 1)
        row["pin_vm_MPa"] = round(float(ccx.von_mises(s["STRESS"])[pin].max()), 1)
        rows.append(row)
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    q = {"stopped": (d / "stopped.txt").read_text()} if stopped else json.loads((d / "done.json").read_text())
    db[arg] = dict(label="simulated, control: never yields" if arg.split(":")[1] == "el" else "simulated, elastic-plastic, " + RULE[arg.split(":")[1]][0].split("=")[-1].lower().replace("*plastic", "isotropic") + " hardening", folder=d.name, nodes=len(X), solve=q,
                   push_direction=e.round(4).tolist(), states=rows)
    OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(arg, d.name)
    for r in rows:
        print("  ", r["slip"], r["load"], "| arm", r["arm"]["hole_wall_out_um"], r["arm"]["mean 0 to 0.35 mm in, um"], r["arm"]["plastic_strain_pct"], "%", r["arm"]["vm_MPa"], "| plate", r["plate"]["hole_wall_out_um"], r["plate"]["mean 0 to 0.35 mm in, um"],
              r["plate"]["plastic_strain_pct"], "%", r["plate"]["vm_MPa"], "| pin", r["pin_vm_MPa"], flush=True)


def ball(arg):
    d, inp = make(arg)
    z = np.load(d / "mesh.npz")
    X, T, B = z["nodes"], z["tets"], z["body"]
    Q = [s["STRESS"] for s in frd_steps(inp.with_suffix(".frd"), len(X))]
    Q = np.array([0 * Q[0]] + Q)
    c = Q.mean(0)
    for k in range(1, 400):                                         # centre walks to the farthest state, by smaller and smaller steps
        f = np.array([ccx.von_mises(q - c) for q in Q]).argmax(0)
        c = c + (Q[f, np.arange(len(X))] - c) / (k + 1)
    R = np.array([ccx.von_mises(q - c) for q in Q]).max(0)
    db = json.loads(OUT.read_text(encoding="utf-8"))
    row = {}
    for b, nm in ((0, "arm"), (2, "plate")):
        k = np.unique(T[B == b])
        k = k[np.hypot(*X[k, :2].T) < 5]                            # round the hinge hole
        j = k[R[k].argmax()]
        row[nm] = dict(ball_MPa=round(float(R[j]), 1), at=X[j].round(2).tolist(), over_first_yield={m: round(float(R[j]) / RULE[m][1][0][0], 3) for m in ("cyc", "soft")})
    db[arg]["ball"] = row
    OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(arg, json.dumps(row))


if __name__ == "__main__":
    for a in sys.argv[2:]:
        {"run": run, "read": read, "ball": ball}[sys.argv[1]](a)
