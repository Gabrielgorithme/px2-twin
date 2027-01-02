"""STOP-98A-CAP: the same squash as squash.py on a brick mesh (C3D8, constant-volume B-bar), which goes on past 10 deg where the tetrahedra fold.

Half the block (x = 0 is its plane of symmetry, 4.05 to the free end), no hook. Rubber, friction, lug, bar and frame as in squash.py.
    python -m docs.fe.stop_block.brick CASE [CASE ...]   -> scratch/stop_block/b_CASE   (post.py reads them all -> squash.json)"""
import io
import json
import math
import sys
import time

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

from docs.fe.stop_block import squash as Q
from tools.fe import ccx

s = Q.s
B = dict(mat="printed", mu=0.3, n=(10, 16, 14), r=(6.0, 9.75), t=(2.8477, 5.5069), w=8.1, bar0=None, toe=0.0)
CASES = {"base": {}, "fine": dict(n=(15, 24, 22)), "finer": dict(n=(18, 34, 30)), "mu05": dict(mu=0.05), "mu60": dict(mu=0.6), "neo": dict(mat="neo"), "sheet": dict(mat="sheet"),
         "toe": dict(toe=1.2), "toe_mu05": dict(toe=1.2, mu=0.05), "toe_mu15": dict(toe=1.2, mu=0.15), "mu15": dict(mu=0.15), "toe_wide": dict(toe=1.2, w=8.9),
         "toe_fine": dict(toe=1.2, n=(15, 24, 22)), "bar5": dict(bar0=5.9)}   # toe: a lip this deep down the flat's inner end, 0.68 thick
                                  # bar0: the radius the flat starts at (6.785 in the CAD); 5.9 = the whole back held
BAR0 = s.off(s.F, -4.0, 0)[0]
FACE = ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
ROOM = 15.1                                         # deg from first contact to the spring leg's reach (SEAR-CAD: -33.4 to -48.5)
PATH = list(range(1, 16)) + [ROOM]


def grid(P, base):
    """Nodes P (i, j, k, 3) -> flat nodes and C3D8 elements."""
    a, b, c = P.shape[:3]
    id_ = base + np.arange(a * b * c).reshape(a, b, c)
    i, j, k = np.meshgrid(range(a - 1), range(b - 1), range(c - 1), indexing="ij")
    i, j, k = i.ravel(), j.ravel(), k.ravel()
    el = np.c_[id_[i, j, k], id_[i + 1, j, k], id_[i + 1, j + 1, k], id_[i, j + 1, k], id_[i, j, k + 1], id_[i + 1, j, k + 1], id_[i + 1, j + 1, k + 1], id_[i, j + 1, k + 1]]
    return P.reshape(-1, 3), el, id_


def strip(pts, depth, x1):
    """A rigid body 'depth' thick behind the polyline pts (its left side is the contact side): one brick per segment."""
    p = np.array(pts, float)
    d = np.gradient(p, axis=0)
    n = np.c_[-d[:, 1], d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]
    q = p - depth * n
    xs = np.linspace(-0.3, x1, 4)
    return np.array([[[[x, *a], [x, *b]] for a, b in zip(q, p)] for x in xs])      # k = 1 is the contact side


def geom(c):
    nx, ny, nz = c["n"]
    r0, r1 = c["r"]
    f = np.linspace(-1, 1, ny + 1)
    y = (r0 + r1) / 2 + (r1 - r0) / 2 * (0.75 * f + 0.25 * f ** 3 + 0.0 * f)        # a little finer inside, the rounds get their own columns
    y = np.unique(np.r_[np.linspace(r0, r0 + 0.2, 4), y[(y > r0 + 0.28) & ((not c["toe"]) | (abs(y - BAR0) > 0.12)) & (y < r1 - 0.28)], np.linspace(r1 - 0.2, r1, 4), [BAR0 - 0.03] if c["toe"] else []])
    d = np.minimum(y - r0, r1 - y)
    top = np.where(d < 0.2, 0.2 - np.sqrt(np.clip(0.04 - (0.2 - d) ** 2, 0, None)), 0.0)
    back = c["t"][0] + (c["t"][1] - c["t"][0]) * (y - r0) / (r1 - r0)
    x = c["w"] / 2 * np.linspace(0, 1, nx + 1) ** 0.85
    k = np.linspace(0, 1, nz + 1)
    T = np.array([[[[a, b, u + (v - u) * w] for w in k] for b, u, v in zip(y, top, back)] for a in x])
    # lug: z = 0 from r 5.3 to the block's outer edge, that edge broken 0.2
    a = np.linspace(0, math.pi / 2, 5)
    lug = [(5.3, 0.0), (7.0, 0.0), (8.5, 0.0)] + [(r1 - 0.2 + 0.2 * math.sin(v), -0.2 + 0.2 * math.cos(v)) for v in a] + [(r1, -0.6)]
    L = strip(lug, 0.15, c["w"] / 2 + 1.0)
    # bar: the front plane of the flat, seen from the block, its inner edge broken 0.25
    al = math.atan2(c["t"][1] - c["t"][0], r1 - r0)
    u, n = np.array([math.cos(al), math.sin(al)]), np.array([-math.sin(al), math.cos(al)])
    o = np.array([r0, c["t"][0]])
    b0 = ((c["bar0"] or BAR0) - r0) / u[0]
    b1 = (r1 + 0.3 - r0) / u[0]
    arc = [o + (b0 + 0.25 - 0.25 * math.sin(v)) * u + (0.25 - 0.25 * math.cos(v)) * n for v in a]
    bar = [o + b1 * u, o + (b1 + b0) / 2 * u] + arc + [o + b0 * u + 0.8 * n]
    R = strip(bar, 0.15, c["w"] / 2 + 1.0)
    toe = None
    if c["toe"]:                                          # columns under the overhang go on past the back, along the flat's end
        j = (y > r0 + 0.19) & (y < BAR0)                  # 0.68 thick: 0.35 mm to the sear (room.json)
        toe = np.array([[[[a, *(np.array([b, v]) + w * n)] for w in np.linspace(0, c["toe"], 5)] for b, v in zip(y[j], back[j])] for a in x])
    return T, L, R, toe


def deck(name):
    c = {**B, **CASES.get(name, {})} if name in CASES else {**B, **json.loads((Q.WORK / f"b_{name}.json").read_text())}
    T, L, R, toe = geom(c)
    X1, e1, i1 = grid(T, 0)
    it = None
    if toe is not None:                                   # its first layer is the block's own back
        Y, ey, it = grid(toe, 0)
        m = len(X1) + np.arange(len(Y)).reshape(it.shape)
        j0 = 3                                            # the column at r0 + 0.2
        m[:, :, 0] = i1[:, j0:j0 + it.shape[1], -1]
        assert abs(toe[:, :, 0] - T[:, j0:j0 + it.shape[1], -1]).max() < 1e-9
        keep = np.unique(m[:, :, 1:])
        new = {v: len(X1) + q for q, v in enumerate(keep)}
        m[:, :, 1:] = np.vectorize(new.get)(m[:, :, 1:])
        X1, e1, it = np.r_[X1, toe[:, :, 1:].reshape(-1, 3)], np.r_[e1, m.ravel()[ey]], m
    X2, e2, i2 = grid(L, len(X1))
    X3, e3, i3 = grid(R, len(X1) + len(X2))
    X = np.r_[X1, X2, X3]
    b = io.StringIO()
    b.write("*HEADING\n" + name + "\n*NODE, NSET=NALL\n")
    np.savetxt(b, np.c_[np.arange(1, len(X) + 1), X], fmt="%d,%.9g,%.9g,%.9g")
    k0, rng = 0, {}
    for nm, e, mat in (("TPU", e1, Q.rubber(c["mat"])), ("LUG", e2, None), ("BAR", e3, None)):
        v = X[e]
        vol = np.einsum("ij,ij->i", np.cross(v[:, 1] - v[:, 0], v[:, 3] - v[:, 0]), v[:, 4] - v[:, 0])
        if (vol < 0).all():
            e = e[:, [4, 5, 6, 7, 0, 1, 2, 3]]
        assert (vol > 0).all() or (vol < 0).all(), (nm, vol.min(), vol.max())
        rng[nm] = (k0, e, (vol < 0).all())
        b.write(f"*ELEMENT, TYPE=C3D8, ELSET=E{nm}\n")
        np.savetxt(b, np.c_[k0 + 1 + np.arange(len(e)), e + 1], fmt="%d", delimiter=",")
        b.write(f"*MATERIAL, NAME=M{nm}\n{mat or chr(42) + 'ELASTIC' + chr(10) + '200000.,0.3' + chr(10)}*SOLID SECTION, ELSET=E{nm}, MATERIAL=M{nm}\n")
        k0 += len(e)
    for nm, i in (("LUG", i2), ("BAR", i3), ("TPU", i1)):
        b.write(f"*NSET, NSET=N{nm}\n" + "\n".join(str(v + 1) for v in (np.arange(len(X1)) if nm == "TPU" else i.ravel())) + "\n")

    def surf(nm, body, nodes):
        """Element faces whose four nodes are all in 'nodes'."""
        b.write(f"*SURFACE, NAME={nm}, TYPE=ELEMENT\n" + surf_lines(rng[body], nodes))
    surf("SL", "TPU", i1[:, :, 0])
    if it is None:
        surf("SB", "TPU", i1[:, :, -1])
    else:                                                 # the back beyond the toe, and the toe's side on the flat's end
        surf("SB", "TPU", i1[:, j0 + it.shape[1] - 1:, -1])
        b.write(surf_lines(rng["TPU"], it[:, -1, :]))
    surf("ML", "LUG", i2[:, :, 1])
    surf("MB", "BAR", i3[:, :, 1])
    K = 20 * Q.E0
    b.write(f"*SURFACE INTERACTION, NAME=SI\n*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR\n{K}\n*FRICTION\n{c['mu']},{K / 20}\n")
    b.write("*CONTACT PAIR, INTERACTION=SI, TYPE=SURFACE TO SURFACE\nSL,ML\n*CONTACT PAIR, INTERACTION=SI, TYPE=SURFACE TO SURFACE\nSB,MB\n")
    g = i1[::4, ::4, ::4].ravel()
    for d in (2, 3):
        b.write(f"*ELEMENT, TYPE=SPRING1, ELSET=G{d}\n" + "".join(f"{k0 + (d - 2) * len(g) + j + 1},{i + 1}\n" for j, i in enumerate(g)) + f"*SPRING, ELSET=G{d}\n{d}\n0.02\n")
    b.write("*BOUNDARY\nNBAR,1,3\n" + "".join(f"{i + 1},1,1\n" for i in np.nonzero(X1[:, 0] < 1e-9)[0]))
    lug = i2.ravel()
    for a in PATH:
        U = Q.rot(X[lug], math.radians(a)) - X[lug]
        b.write("*STEP, NLGEOM, INC=400\n*STATIC, SOLVER=PARDISO\n0.5,1.0,1e-4,0.5\n*BOUNDARY\n" + "".join(f"{i + 1},{d + 1},{d + 1},{v[d]:.9g}\n" for i, v in zip(lug, U) for d in range(3)))
        b.write("*NODE PRINT, NSET=NLUG, FREQUENCY=9999\nRF\n*NODE PRINT, NSET=NTPU, FREQUENCY=9999\nU\n*NODE FILE, FREQUENCY=9999\nU\n*END STEP\n")
    return c, X, e1, i1, lug, b.getvalue()


def surf_lines(r, nodes):
    k, e, _ = r
    on = np.isin(e, nodes)
    return "".join(f"{k + 1 + j},S{f}\n" for f, q in enumerate(FACE, 1) for j in np.nonzero(on[:, q].all(1))[0])


def run(name):
    d = Q.WORK / f"b_{name}"
    d.mkdir(parents=True, exist_ok=True)
    c, X, e1, i1, lug, txt = deck(name)
    (d / f"b_{name}.inp").write_text(txt, encoding="ascii", newline="\n")
    np.savez_compressed(d / "mesh.npz", X=X, hexes=e1, grid=i1, lug=lug)
    t = time.time()
    try:
        r = ccx.run_ccx(d / f"b_{name}.inp", "local", 1500.0, {"n_nodes": len(X), "nonlinear": True})
    except Exception as e:  # noqa: BLE001
        r = str(e)[:90]
    print(name, "nodes", i1.size, round(time.time() - t), "s", r, flush=True)


def load(name):
    """Angles, torque of the whole block (rubber of scale 1), and per step the squash, stretch and bulge."""
    d = Q.WORK / f"b_{name}"
    z = np.load(d / "mesh.npz")
    X, g, hx = z["X"], z["grid"], z["hexes"]
    st, rows = [], None
    for ln in open(d / f"b_{name}.dat"):
        if "for set" in ln:
            k = ln.split("for set")[1].split()[0]
            if k == "NLUG":
                st.append({})
            rows = st[-1].setdefault(k, [])
        elif ln.strip() and rows is not None and ln.split()[0].isdigit():
            rows.append([float(v) for v in ln.split()])
    st = [q for q in st if len(q.get("NTPU", [])) == hx.max() + 1]
    th, T, out = [0.0], [0.0], []
    y = X[g[0, :, 0], 1]
    c = {**B, **CASES.get(name, {})} if name in CASES else {**B, **json.loads((Q.WORK / f"b_{name}.json").read_text())}
    dep = c["t"][0] + (c["t"][1] - c["t"][0]) * (y - y[0]) / (y[-1] - y[0])
    L = np.array([(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])
    sg = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)])
    dN0 = sg / 8.0                                       # one point at the middle of each brick
    for a, q in zip(PATH, st):
        f = np.array(q["NLUG"])
        P = Q.rot(X[f[:, 0].astype(int) - 1], math.radians(a))
        th.append(a)
        T.append(2 * abs((P[:, 1] * f[:, 3] - P[:, 2] * f[:, 2]).sum()))
        u = np.array(q["NTPU"])
        U = np.zeros_like(X)
        U[u[:, 0].astype(int) - 1] = u[:, 1:]
        sq = (U[g[0, :, 0], 2] - U[g[0, :, -1], 2]) / dep
        J = np.einsum("eni,nj->eij", X[hx], dN0)
        F = np.eye(3) + np.einsum("eni,nj->eij", U[hx], dN0) @ np.linalg.inv(J)
        sv = np.linalg.svd(F, compute_uv=False)
        Y = X + U
        out.append(dict(squash=float(sq.max()), at_r=float(y[sq.argmax()]), squash_mean=float(sq.mean()), stretch=float(sv[:, 0].max() - 1), crush=float(1 - sv[:, 2].min()),
                        back_sag=float(U[g[0, :, -1], 2].max()), bulge_in=float(y[0] - Y[g[:, 0, :], 1].min()), bulge_out=float(Y[g[:, -1, :], 1].max() - y[-1]),
                        bulge_end=float(Y[g[-1], 0].max() - X[g[-1], 0].max())))
    return np.array(th), np.array(T), out


def stop(name, scale, cols=None):
    """Where each shot stops in a rubber 'scale' times the solved one, and the energy the block holds to a squash cap or the room's end."""
    th, T, rows = cols or load(name)
    tq = PchipInterpolator(th, T)
    en = tq.antiderivative()
    W = lambda v: scale * float(en(v)) * math.pi / 180
    val = {k: PchipInterpolator(th, [0.0 if k != "at_r" else rows[0][k]] + [r[k] for r in rows]) for k in rows[0]}
    res = {}
    for ld, U, cap in (("408", Q.SHOT["408"], 0.40), ("600", Q.SHOT["600"], 0.60)):
        end = th[-1]
        hold = brentq(lambda v: float(val["squash"](v)) - cap, 0.01, end) if float(val["squash"](end)) > cap else end
        r = {"holds_ratio": round(W(hold) / U, 3), "ratio_ends_at": "cap" if hold < end else ("room" if end >= ROOM else "last solved step")}
        if W(end) > U:
            a = brentq(lambda v: W(v) - U, 0, end)
            r |= {"stop_deg": round(-33.4 - a, 2), "torque_Nmm": round(scale * float(tq(a)))} | {k: round(float(f(a)), 3) for k, f in val.items()}
        res[ld] = r
    return res


if __name__ == "__main__":
    for n in sys.argv[1:]:
        run(n)
