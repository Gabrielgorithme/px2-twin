"""KNOB-LOOK: ringing in dry fires with the lighter arm ends, by TENSIONER-EDGE-CAD's own model (docs/cad/TENSIONER-EDGE-CAD/ring.py: 30 natural shapes, lip hold, nine in ten), on 29 dry fires.

    python -m docs.dryfire.knob_look.ring solve|post today|A|Bx [h]     -> ring.json
Any name in A... has the post's own weight, in B... that of knob and screw.
today: the bar with knob, shoulder screw, washer and nut, as that script builds it. A: one piece with its post. B: A's mesh, the post's region given the mass of knob and screw.
Histories: scratch/settle/shot_swing, made again by docs/dryfire/swing/shot/study.py `one`."""
import json
import os
import sys

import numpy as np

from docs.dryfire.knob_look import model as M

sys.path.insert(0, str(M.G.REPO / "docs/cad/TENSIONER-EDGE-CAD"))
import ring as R  # noqa: E402

R.HERE = str(M.G.REPO / "scratch/knob_look") + "/"
R.CACHE = str(R.settings()["cache"]) + "/knob_look_"
os.makedirs(R.HERE, exist_ok=True)
FLOOR = 16.6
JOINT_B_G = 4.5                                                  # what B's arm end weighs more than A's bar without its post (export.json: 93.8 against 91.3 g for both sides)


def loads():
    """The cable's pull in every regenerated dry fire that is valid for the whole 23.8 ms (29 of 30: run 01 loses its energy balance at 17.0 ms on this PC). The same set for every shape."""
    if R.P is None:
        h = [np.load(R.H.SRC / f"dry_{i:02d}.npz")["h"][:, 2] for i in range(30)]
        R.P = np.array([q[:23800].astype(float) for q in h if len(q) >= 23800])
        print("dry fires", len(R.P), flush=True)
    return R.P


R.loads = loads


def mesh(name, hl):
    import gmsh
    c = M.case("A166")
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 4)
    try:
        M.post(gmsh, floor=FLOOR)
        k = [*M.S, 20.0]
        X, T, B = R.Mo.grab(gmsh, 3.2, [(b["at"], b["r"], 1.6) for b in c["refine"]] + [(p, 1.7, hl) for p in R.LOWEDGE] + [(R.TOP, 2.0, 0.5), ((-201.1, 12.2, 18.9), 1.5, 0.5), (k, 11.0, 1.1)])
    finally:
        gmsh.finalize()
    q = X[T[:, :4]].mean(1)
    rr = np.linalg.norm(q[:, :2] - M.S, axis=1)
    B = ((rr < FLOOR / 2 + 1.7) & (q[:, 2] > 19.0)).astype(int)
    vol = np.abs(np.linalg.det(X[T[:, 1:4]] - X[T[:, :1]])) / 6
    np.savez(R.HERE + f"mesh_{name}.npz", nodes=X, tets=T, body=B, hl=hl, vol=[vol[B == 0].sum(), vol[B == 1].sum()])
    print(name, "nodes", len(X), "bar and post, g a side", [round(vol[B == b].sum() * 2.81e-3, 2) for b in (0, 1)], flush=True)


def deck(name):
    m = np.load(R.HERE + f"mesh_{name}.npz")
    X, T, B = m["nodes"], m["tets"], m["body"].astype(int)
    Dj = np.r_[M.D, 0]
    d = X[:, :2] - M.S
    r = np.hypot(*d.T)
    g = np.flatnonzero((r < FLOOR / 2 + 0.45) & (r > FLOOR / 2 - 0.5) & (X[:, 2] > 19.7) & (X[:, 2] < 22.2) & (d @ M.D < 0))
    unit = {"pull": Dj, "down": np.array([0, 0, -1.0]), "side": np.r_[-Dj[1], Dj[0], 0]}
    mir, held = np.flatnonzero(abs(X[:, 1] + 0.05) < 1e-3), np.flatnonzero((abs(X[:, 2] - 23.0) < 1e-3) & (X[:, 0] <= -235.6))
    rho = 2.81e-9 if name.startswith("A") else JOINT_B_G * 1e-6 / float(m["vol"][1])
    print(name, "groove", len(g), "mirror", len(mir), "held", len(held), "post density", rho)
    assert min(len(g), len(mir), len(held)) > 20
    o = ["*HEADING", "KNOB-LOOK", "*NODE, NSET=NALL"] + [f"{i + 1},{x:.9g},{y:.9g},{z:.9g}" for i, (x, y, z) in enumerate(X)]
    for b, p in enumerate((2.81e-9, rho)):
        o += [f"*ELEMENT, TYPE=C3D10, ELSET=B{b}"] + [f"{e + 1}," + ",".join(str(n + 1) for n in T[e]) for e in np.flatnonzero(B == b)]
        o += [f"*MATERIAL, NAME=M{b}", "*ELASTIC", "71700,0.33", "*DENSITY", f"{p:.6g}", f"*SOLID SECTION, ELSET=B{b}, MATERIAL=M{b}"]
    for n, a in (("MIR", mir), ("HELD", held), ("GROOVE", g)):
        o += [f"*NSET, NSET={n}"] + [",".join(str(i + 1) for i in a[k:k + 12]) for k in range(0, len(a), 12)]
    o += ["*BOUNDARY", "MIR,2,2", "HELD,1,3"]
    for u in unit.values():
        o += ["*STEP", "*STATIC, SOLVER=PARDISO", "*CLOAD, OP=NEW"] + [f"GROOVE,{k + 1},{1000 * u[k] / len(g):.8e}" for k in range(3)] + ["*NODE FILE", "U", "*EL FILE", "S", "*END STEP"]
    o += ["*STEP", "*FREQUENCY, SOLVER=PARDISO", "30", "*NODE FILE", "U", "*EL FILE", "S", "*END STEP"]
    j = f"{name}_lip"
    os.makedirs(R.CACHE + j, exist_ok=True)
    open(R.CACHE + j + f"/{j}.inp", "w", newline="\n").write("\n".join(o) + "\n")
    np.savez(R.HERE + f"meta_{j}.npz", groove=g, held=held, **{"unit_" + k: v for k, v in unit.items()})


if __name__ == "__main__":
    what, name, h = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.35
    if what == "solve":
        if name.startswith("today"):
            R.mesh(name, M.STEP, h)
            R.deck(name, "lip")
        else:
            mesh(name, h)
            deck(name)
        R.run(name + "_lip")
    else:
        o = R.post(name, "lip", "two")
        print(json.dumps({k: {z: v["u"] for z, v in c.items()} for k, c in o["cases"].items()}))
        f = M.HERE / "ring.json"
        d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"label": "simulated on assumed inputs; 29 dry fires, nine in ten; held at the riser's lip; u against 460 MPa"}
        d[name] = o
        f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
