"""KNOB-B-CHECK: ringing read on B's own bar (hole, seat, separate knob, screw), with TENSIONER-EDGE-CAD's model, hold and dry fires as KNOB-LOOK used them, beside today's bar.

    python -m docs.dryfire.knob_b.ring solve <name> [h]     h: element size at the low rear edge (0.35 coarse, 0.2 fine)
    python -m docs.dryfire.knob_b.ring post <name> ...      -> ring.json, shot.json
Names: today..., B... (foot and seat glued), Bs... (spigot glued in its hole as well: the stiffest joint), Bl... (glued on the seat and only the front half of the foot, which the pull presses down: a softer joint), Bbig... (floor D19.0).
Joints are glued because a vibration sum is linear; each spot is also read with every natural frequency 3 % lower and higher (`shift`), since the answer hangs on where they fall against the cable's own swings."""
import json
import os
import sys

import numpy as np

from docs.dryfire.knob_b import model as B
from docs.dryfire.knob_look import ring as K

R, M = K.R, B.M


def geo(name):
    g = dict(B.PICK, delta=0.0)
    if name.startswith("Bbig"):
        g["floor"] = 19.0
    if name.startswith("Bs"):
        g["gap"] = 0.0
    if "_z" in name:                                             # groove's height in 0.1 mm: Bown_z212 (tried)
        g["zg"] = int(name.split("_z")[1][:3]) / 10
    return g


def thicker(X, bar, d):
    """The one cure that needs another part: the bar's middle, over the body's plates, d mm thicker underneath, its broken low edge moved down with it. The plates' tops would have to go down as much.
    Done on the mesh: nodes slide down, fully at the underside (z 14 to 18), not at all at z 22 and at the arm's underside, starting along the rib (x -226 to -221) and fading out in the arm (y 14.5 to 20)."""
    x, y, z = X[bar].T
    s = np.interp(z, [10.5, 14.0, 18.0, 22.0], [0, 1, 1, 0]) * np.interp(x, [-226, -221], [0, 1]) * np.interp(y, [14.5, 20.0], [1, 0])
    X = X.copy()
    X[bar, 2] -= d * s
    return X


FRONT = ((-189.73, 23.06, 18.0), 1.2, 0.3)                        # where the front edge break ends at the arm's root: one node reads high unless it is meshed fine (names with "fr")


def mesh(name, hl):
    import gmsh
    g = geo(name)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 4)
    try:
        B.knob(gmsh, **g)
        at = [(a, 2.0, 1.6) for a, _ in M.SPOTS.values()]
        X, T, b = R.Mo.grab(gmsh, 3.2, at + [(p, 1.7, hl) for p in R.LOWEDGE] + [(R.TOP, 2.0, 0.5), ((-201.1, 12.2, 18.9), 1.5, 0.5), ([*M.S, 20.0], 10.0, 1.1), ([*M.S, 12.0], 7.0, 1.0)] + ([FRONT] if "fr" in name else []))
    finally:
        gmsh.finalize()
    if "_rib" in name:                                           # thicker under the middle, in 0.1 mm: Bown_rib10
        X = thicker(X, np.unique(T[b == 0]), int(name.split("_rib")[1][:2]) / 10)
        R.Mo.grads(X, T, np.full(4, 0.25))                       # stops if an element turned inside out
    vol = np.abs(np.linalg.det(X[T[:, 1:4]] - X[T[:, :1]])) / 6
    np.savez(R.HERE + f"mesh_{name}.npz", nodes=X, tets=T, body=b, hl=hl)
    print(name, "nodes", len(X), "g a side: bar, knob, screw", [round(vol[b == i].sum() * d, 2) for i, d in ((0, 2.81e-3), (1, 2.81e-3), (2, 7.85e-3))], flush=True)


FACES = {1: (0, 1, 2), 2: (0, 3, 1), 3: (1, 3, 2), 4: (2, 3, 0)}


def deck(name):
    g = geo(name)
    m = np.load(R.HERE + f"mesh_{name}.npz")
    X, T, b = m["nodes"], m["tets"], m["body"].astype(int)
    d = X[:, :2] - M.S
    r, z = np.hypot(*d.T), X[:, 2]
    ahead = d @ M.D
    apex, zh = B.Z0 + g["seat"] / 2, B.Z1 - g["deep"]

    def faces(body, ok):
        e = np.flatnonzero(b == body)
        return [(int(i) + 1, f) for f, ix in FACES.items() for i in e[ok[T[e][:, list(ix)]].all(1)]]
    foot, cone, wall = (abs(z - B.Z1) < 2e-3) & (r < 14), (abs(r + z - apex) < 4e-3) & (r > 3.55) & (r < 5.85), (abs(r - g["spig"]) < 3e-3) & (z > zh + 0.4) & (z < B.Z1 - 0.4)
    k_foot = foot & (ahead > -0.5) if name.startswith("Bl") else foot      # softer: the half of the foot that the cable's pull lifts is left free
    pairs = [("FOOT", faces(0, foot), faces(1, k_foot)), ("SEAT", faces(0, (abs(r + z - apex) < 4e-3) & (z < apex - 3.55)), faces(2, cone))]
    if name.startswith("Bs"):
        pairs.append(("SPIG", faces(0, wall), faces(1, wall)))
    n = np.unique(T[b == 1])
    fl, zg = g["floor"] / 2, g.get("zg", B.ZG)
    gr = n[(r[n] < fl + 0.45) & (r[n] > fl - 0.5) & (z[n] > zg - 1.3) & (z[n] < zg + 1.2) & (ahead[n] < 0)]
    Dj = np.r_[M.D, 0]
    unit = {"pull": Dj, "down": np.array([0, 0, -1.0]), "side": np.r_[-Dj[1], Dj[0], 0]}
    arm = np.zeros(len(X), bool)
    arm[np.unique(T[b == 0])] = True
    mir, held = np.flatnonzero(abs(X[:, 1] + 0.05) < 1e-3), np.flatnonzero((abs(z - 23.0) < 1e-3) & (X[:, 0] <= -235.6) & arm)
    print(name, "groove", len(gr), "mirror", len(mir), "held", len(held), {p[0]: (len(p[1]), len(p[2])) for p in pairs}, flush=True)
    assert min(len(gr), len(mir), len(held), *[len(q) for p in pairs for q in p[1:]]) > 20
    o = ["*HEADING", "KNOB-B-CHECK", "*NODE, NSET=NALL"] + [f"{i + 1},{x:.9g},{y:.9g},{w:.9g}" for i, (x, y, w) in enumerate(X)]
    for i, (E, nu, rho) in enumerate([(71700, 0.33, 2.81e-9)] * 2 + [(210000, 0.3, 7.85e-9)]):
        o += [f"*ELEMENT, TYPE=C3D10, ELSET=B{i}"] + [f"{e + 1}," + ",".join(str(q + 1) for q in T[e]) for e in np.flatnonzero(b == i)]
        o += [f"*MATERIAL, NAME=M{i}", "*ELASTIC", f"{E},{nu}", "*DENSITY", f"{rho}", f"*SOLID SECTION, ELSET=B{i}, MATERIAL=M{i}"]
    for k, s, q in pairs:
        for tag, v in (("A", s), ("B", q)):
            o += [f"*SURFACE, NAME={k}_{tag}, TYPE=ELEMENT"] + [f"{e},S{f}" for e, f in v]
        o += [f"*TIE, NAME=T{k}, POSITION TOLERANCE=0.05, ADJUST=NO", f"{k}_B,{k}_A"]      # knob or screw follows the bar
    for q, a in (("MIR", mir), ("HELD", held), ("GROOVE", gr)):
        o += [f"*NSET, NSET={q}"] + [",".join(str(i + 1) for i in a[k:k + 12]) for k in range(0, len(a), 12)]
    o += ["*BOUNDARY", "MIR,2,2", "HELD,1,3"]
    for u in unit.values():
        o += ["*STEP", "*STATIC, SOLVER=PARDISO", "*CLOAD, OP=NEW"] + [f"GROOVE,{k + 1},{1000 * u[k] / len(gr):.8e}" for k in range(3)] + ["*NODE FILE", "U", "*EL FILE", "S", "*END STEP"]
    o += ["*STEP", "*FREQUENCY, SOLVER=PARDISO", "30", "*NODE FILE", "U", "*EL FILE", "S", "*END STEP"]
    j = f"{name}_lip"
    os.makedirs(R.CACHE + j, exist_ok=True)
    open(R.CACHE + j + f"/{j}.inp", "w", newline="\n").write("\n".join(o) + "\n")
    np.savez(R.HERE + f"meta_{j}.npz", groove=gr, held=held, **{"unit_" + k: v for k, v in unit.items()})


def solve(name, h):
    if name.startswith("today"):
        R.mesh(name, M.STEP, h, (FRONT,) if "fr" in name else ())
        R.deck(name, "lip")
    else:
        mesh(name, h)
        deck(name)
    R.run(name + "_lip")


def shift(name):
    """Low rear edge with every frequency moved together, 3 % each way: u."""
    c, out = R.Case(name, "lip"), {}
    w0, G0 = c.w.copy(), c.G.copy()
    for s in (0.97, 0.985, 1.0, 1.015, 1.03):
        c.w, c.G = w0 * s, G0 * s * s                            # G / w^2, the static share of each shape, stays
        out[f"{s:g}"] = {n: R.ringing(c, z, d, zones=("corner_low",))["corner_low"]["u"] for n, z, d in (("2 %", .02, 0), ("5 %", .05, 0), ("2 %, 0.5 deg down", .02, .0087))}
        print(name, s, out[f"{s:g}"], flush=True)
    return out


def post(name):
    f = B.HERE / "ring.json"
    o = R.post(name, "lip", "two") | dict(h_low_edge=float(np.load(R.HERE + f"mesh_{name}.npz")["hl"]), shift=shift(name))
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"label": "simulated on assumed inputs; 29 dry fires, nine in ten; held at the riser's lip; u against 460 MPa; shift: low rear edge with all frequencies times this"}
    d[name] = o
    f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1] == "solve":
        solve(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.35)
    else:
        for q in sys.argv[2:]:
            post(q)
