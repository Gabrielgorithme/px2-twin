"""BOW-FINER-CHECKS: the lever let go at the click, again and again: does the hinge hole keep opening?  Elastic-plastic, kinematic hardening, contact, on Winder.

The model is docs/cad/BOW-EDITS-CAD/arm_fe.py's (his saved arm, hub R5.7, hole closed outside, mouth R0.3; pin 3 x 31.4; the three body plates as one 9 mm ring
held at r 9). Loads, supports and contact: docs/cad/BODY-PINS/pivot_cases.py. One solve = N slips: load to the full kick, back to 15 %, and again (clamp_bore/cycle.py's way:
nearer to nothing the contact does not settle).
The deck is tools/fe's own; only the material's hardening rule and the load's course in time change (one step, one amplitude: a new *STEP lays the contact out again).
Materials, as docs/dryfire/count/cam_cycle.py (large strains on: this CalculiX gets the kinematic rule wrong without it):
  soft  376 MPa + 5000 MPa x strain, kinematic: pessimistic for growth       cyc  453 MPa + 18000 MPa x strain, kinematic: the measured cyclic curve
  iso   the handbook curve of the first load (460 at 0, 529 at 5 %), isotropic: cannot show growth, only the first dent
    python docs/fe/BOW-FINER-CHECKS/snap.py run  <force, both arms>:<material>:<element at the edge>:<slips> ...      -> snap.json
    python docs/fe/BOW-FINER-CHECKS/snap.py read <same> ...                                                          (finished solves only)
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
        "iso": ("*PLASTIC", [(460., 0.), (529., .05)])}


def deck(text, rule, n, scale):
    """tools/fe's one-step deck -> one step over time 0 to 2n: full load at 1, 3, 5 ..., 15 % at 2, 4, 6 ..."""
    head, rows = RULE[rule]
    text, k = re.subn(r"\*PLASTIC\n(?:[\d.,e+-]+\n)+", head + "\n" + "".join(f"{s:g},{e:g}\n" for s, e in rows), text)
    assert k == 2, k
    a = [(0., 0.)] + [(float(t), scale if t % 2 else LOW * scale) for t in range(1, 2 * n + 1)]
    amp = "*AMPLITUDE, NAME=SLIP\n" + "".join(f"{t:g},{v:.6g}\n" for t, v in a)
    tp = "*TIME POINTS, NAME=TP\n" + "".join(f"{t:g}\n" for t in range(1, 2 * n + 1))
    h, s = text.split("*STEP", 1)
    s = "*STEP" + s
    s, k = re.subn(r"(\*STATIC, SOLVER=\w+)\n[\d.,e+-]+\n", rf"\1\n0.2,{2 * n}.,1e-5,0.5\n", s)
    assert k == 1
    for w in ("NODE", "EL", "CONTACT"):
        s = s.replace(f"*{w} FILE\n", f"*{w} FILE, TIME POINTS=TP\n")
    s = re.sub(r"(\*NODE PRINT, NSET=\w+), TOTALS=ONLY", r"\1, TOTALS=ONLY, TIME POINTS=TP", s)
    assert "*CLOAD\n" in s
    return h + amp + tp + s.replace("*CLOAD\n", "*CLOAD, AMPLITUDE=SLIP\n")


def make(arg):
    F, rule, hm, n = arg.split(":")
    c = A.case("kick", float(hm))
    c["material"] = [C.PLASTIC, C.PIN, C.PLASTIC]
    c["name"], c["nlgeom"] = f"BFC_snap_{F}_{rule}_{hm.replace('.', 'p')}_{n}", True
    c = normalise(c)
    root = settings()["cache"]
    known = next((p for p in root.glob("BFCS_*/arg.txt") if p.read_text() == arg), None)
    if known:                                                       # gmsh does not number a mesh the same way twice: the deck once sent is the case
        return known.parent, next(known.parent.glob("*.inp"))
    mesh, _ = build_mesh(c, c["h"], c["refine"])
    tmp = ROOT / "scratch/bfc" / f"{c['name']}.inp"
    ccx.write_inp(tmp, mesh, c)
    text = deck(tmp.read_text(encoding="ascii"), rule, int(n), float(F) / FULL)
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
    if not (d / "done.json").exists():
        print(arg, "not finished")
        return
    z = np.load(d / "mesh.npz")
    X, T, B = z["nodes"], z["tets"], z["body"]
    S = frd_steps(inp.with_suffix(".frd"), len(X))
    n = int(arg.split(":")[3])
    assert len(S) == 2 * n, len(S)
    f, H = C.forces("kick")
    e = (f + H) / np.hypot(*(f + H))                                # the way the arm is pushed: arm on pin, pin on plates
    ids = [np.unique(T[B == b]) for b in range(3)]
    r0, r2 = np.hypot(*(X[:, :2] - e * (G.R_ARM - G.R_PIN + G.R_PLATE - G.R_PIN + .001)).T), np.hypot(*X[:, :2].T)
    arm, pin, pla = ids
    hub = arm[(r0[arm] > 3.6) & (r0[arm] < 5.75) & (X[arm, 2] < -6.0)]                              # hub metal away from the hole
    ring = pla[r2[pla] > 5]
    wall_a = arm[(np.abs(r0[arm] - G.R_ARM) < .004) & (X[arm, 2] > -10.35)]
    wall_a = np.union1d(wall_a, arm[(r0[arm] < G.R_ARM + .31) & (X[arm, 2] > -6.42) & (r0[arm] > G.R_ARM - .01)])
    wall_p = pla[np.abs(r2[pla] - G.R_PLATE) < .004]
    rows = []
    pe = lambda s: s["PE" if "PE" in s else "PEEQ"][:, 0]  # noqa: E731

    def body_move(k, U, at):
        t, w = rigid(X[k], U[k])
        return t + np.cross(w, at)
    mouth = np.array([0., 0., -6.05])                               # where arm and plates meet
    for i, s in enumerate(S):
        # let off: what 15 % of the load still bends is taken away with the elastic way back from full load (straight line to no load)
        U = s["DISP"] if i % 2 == 0 else s["DISP"] - LOW / (1 - LOW) * (S[i - 1]["DISP"] - s["DISP"])
        row = dict(slip=i // 2 + 1, load="let off" if i % 2 else "full")
        dU = U                                                      # the drawn geometry starts with every play closed the way of the push
        row["arm_against_body_um"] = round(1e3 * float((body_move(hub, dU, mouth) - body_move(ring, dU, mouth))[:2] @ e), 2)      # added play of the hinge, along the push, at the joint
        row["arm_leans_mrad"] = [round(1e3 * float(v), 3) for v in (rigid(X[hub], dU[hub])[1] - rigid(X[ring], dU[ring])[1])]
        for nm, w, ref, c0 in (("arm", wall_a, hub, e * .029), ("plate", wall_p, ring, e * 0)):
            t, q = rigid(X[ref], U[ref])
            V = U[w] - t - np.cross(np.broadcast_to(q, (len(w), 3)), X[w])
            rad = X[w, :2] - c0
            rad /= np.hypot(*rad.T)[:, None]
            g = (V[:, :2] * rad).sum(1)                             # wall moved outward = hole larger
            j = int(np.argmax(g))
            row[nm] = dict(hole_wall_out_um=round(1e3 * float(g[j]), 2), at=X[w[j]].round(2).tolist())
            for a, b in ((0, .5), (.5, 1), (1, 2)):
                zz = np.abs(X[w, 2] - (-6.1 if nm == "arm" else -6.0))
                k = (zz >= a) & (zz <= b)
                if k.any():
                    row[nm][f"{a} to {b} mm from the edge, um"] = round(1e3 * float(g[k].max()), 2)
            P = pe(s)[ids[0 if nm == "arm" else 2]]
            row[nm]["plastic_strain_pct"] = round(100 * float(P.max()), 3)
            row[nm]["strain_at"] = X[ids[0 if nm == "arm" else 2][int(P.argmax())]].round(2).tolist()
            row[nm]["vm_MPa"] = round(float(ccx.von_mises(s["STRESS"])[ids[0 if nm == "arm" else 2]].max()), 1)
        row["pin_vm_MPa"] = round(float(ccx.von_mises(s["STRESS"])[pin].max()), 1)
        rows.append(row)
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    q = json.loads((d / "done.json").read_text())
    db[arg] = dict(label="simulated, elastic-plastic, " + RULE[arg.split(":")[1]][0].split("=")[-1].lower().replace("*plastic", "isotropic") + " hardening", folder=d.name, nodes=len(X), solve=q,
                   push_direction=e.round(4).tolist(), states=rows)
    OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(arg, d.name)
    for r in rows:
        print("  ", r["slip"], r["load"], "arm-body um", r["arm_against_body_um"], "| arm", r["arm"]["hole_wall_out_um"], r["arm"]["plastic_strain_pct"], "%", r["arm"]["vm_MPa"], "| plate", r["plate"]["hole_wall_out_um"],
              r["plate"]["plastic_strain_pct"], "%", r["plate"]["vm_MPa"], "| pin", r["pin_vm_MPa"], flush=True)


if __name__ == "__main__":
    for a in sys.argv[2:]:
        {"run": run, "read": read}[sys.argv[1]](a)
