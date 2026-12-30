"""PARTS-RING: the Tensioner's arm with its knob and screw on it, swinging under the cable's pull in a dry fire.

    python <folder>/tensioner.py [quick]        from the repository's root -> tensioner.json

Mesh: the contact solve that judged today's part (docs/dryfire/parts/chamfer.json, whole.cad_light, 5050 N; tools/fe cache), +y half. `hold`: "grip" as that solve held it (block's side y 10.5
rigid); "lip" as it is really held, two M4 down through the riser's front lip into the block's top (top face to x -235.6 rigid; the handles only stand beside it). Knob, screw, washer and nut
keep their own metal and weight; the faces the screw squeezes are glued: with the same load the rubbing joint gives the same stresses within 1 % (audit). `soft` halves the stiffness, a bound.
This file: grip only; the low edge with both holds is in swing.py.
Load: each run's cable tension at the knob (hist.py), 30 dry fires, all 60 ms, along the cable at the knob. The knob gives 0.12 mm along the cable; the cable
itself (cord EA 170 to 313 kN, some 0.4 m) is about 50 times softer, so the arm's own movement changes the pull by under 1 % and is left out. Stress over time: modal.py. Per side, N, mm, MPa. Simulated on assumed inputs."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(Path.cwd())]
import modal as Mo  # noqa: E402
import hist as H  # noqa: E402

AL, ST = (71700.0, 0.33, 2.81e-9), (210000.0, 0.30, 7.85e-9)
D = np.array([0.75328863, 0.65769008]) / np.hypot(0.75328863, 0.65769008)      # the cable at the knob, docs/cad/CAD-RESYNC-MOUNT/mount_solve.py PULL dry
SPOTS = {"rear corner": ([-219.28, 12.73, 22.0], 2.5), "root, rear": ([-215.29, 21.21, 19.34], 2.5), "root, front edge": ([-192.93, 21.44, 19.24], 2.5), "old pocket": ([-202.43, 4.58, 17.9], 2.5)}
JUDGED = {"rear corner": 359.3, "root, rear": 295.3, "root, front edge": 203.3, "old pocket": 220.1}      # MPa at 5050 N, chamfer.json sub.new_light / cad_light


def load():
    from tools.fe.case import settings
    key = json.loads(Path("docs/dryfire/parts/chamfer.json").read_text(encoding="utf-8"))["whole"]["cad_light"]["key"]
    z = np.load(Path(settings()["cache"]) / key / "fields.npz")
    return key, z


def part(z, mats=(AL, AL, ST), hold="grip"):
    X, T, B = z["nodes"], z["tets"], z["body"].astype(int)
    grip = np.flatnonzero((abs(X[:, 1] - 10.5) < 1e-3) & (X[:, 0] > -251.001) & (X[:, 0] < -224.499) & (X[:, 2] > 12.99) & (X[:, 2] < 23.5) & np.isin(np.arange(len(X)), np.unique(T[B == 0])))
    if hold == "lip":
        grip = np.flatnonzero((abs(X[:, 2] - 23.0) < 1e-3) & (X[:, 0] <= -235.6) & np.isin(np.arange(len(X)), np.unique(T[B == 0])))
    mid = np.flatnonzero(abs(X[:, 1] + 0.05) < 1e-3)
    fixed = np.r_[(grip[:, None] * 3 + np.arange(3)).ravel(), mid * 3 + 1]
    lo, hi = np.array([-260.0, 0, 0]), np.array([-170.0, 60, 40])
    seat = lambda a, b: (np.array([lo[0], lo[1], a]), np.array([hi[0], hi[1], b]))  # noqa: E731
    ties = [(1, 0, 0.02, seat(18.9, 19.05)), (2, 1, 0.02, seat(23.9, 24.1)), (2, 0, 0.12, seat(8.8, 9.2))]      # knob on the arm, head on the knob, washer under the arm
    return Mo.Part(X, T, B, list(mats), fixed, ties)


def pull(p):
    """1 N of level cable, spread over the back half of the knob's groove."""
    X = p.X
    nod = np.unique(p.T[p.body == 1])
    c = (X[nod][:, :2].min(0) + X[nod][:, :2].max(0)) / 2
    d = X[nod][:, :2] - c
    g = nod[(np.hypot(*d.T) < 7.95) & (np.hypot(*d.T) > 7.0) & (X[nod][:, 2] > 19.7) & (X[nod][:, 2] < 22.2) & (d @ D < 0)]
    f = np.zeros(3 * p.n)
    f[3 * g], f[3 * g + 1] = D[0] / len(g), D[1] / len(g)
    h = X[g][:, 2].mean()
    return f, g, float(h)


def anywhere(p, u, phi, fr, gen, h, q, hole):
    """The arm's highest stress anywhere (not under the washer or knob, not at the grip's edge), when it follows at once and when it swings: one run, first pull, every 10 us."""
    from hist import sdof
    X = p.X
    i, ss = p.stress(u, (-210, 25, 16), 80.0)
    _, sn = p.stress(phi, (-210, 25, 16), 80.0)
    ok = (np.hypot(*(X[i][:, :2] - hole).T) > 12.6) & (X[i][:, 0] > -222.0)      # chamfer.py reads the grip's edge apart: it never converges
    i, ss, sn = i[ok], ss[ok, :, 0], sn[ok]
    c = h[:, H.COL["cable"]]
    lag = np.array([sdof(c, x, q) - c for x in fr])
    a = sn * (gen / (2 * np.pi * fr)**2)
    best = np.zeros(len(i))
    for t in range(5800, 9200, 10):
        best = np.maximum(best, Mo.mises(ss * c[t] + a @ lag[:, t]))
    st = Mo.mises(ss) * c.max()
    top = lambda v: [dict(MPa=round(float(v[j]), 1), at=X[i[j]].round(1).tolist(), at_once=round(float(st[j]), 1)) for j in pick(v)]  # noqa: E731

    def pick(v, n=5, apart=4.0):
        o = np.argsort(-v)
        out = []
        for j in o:
            if all(np.linalg.norm(X[i[j]] - X[i[k]]) > apart for k in out):
                out.append(j)
            if len(out) == n:
                return out
    return dict(at_once=top(st), swinging=top(best))


def main(quick=False):
    key, z = load()
    p = part(z)
    f, g, h = pull(p)
    u = p.solve(f)
    fr, phi = p.modes(12 if quick else 40)
    gen = phi.T @ f
    along = float(u @ f)
    kn = np.unique(p.T[p.body == 1])
    hole = np.array([-190.49, 38.5])
    runs = H.runs()
    out = dict(label="simulated on assumed inputs", mesh=key, nodes=p.n, grams=[round(x, 2) for x in p.grams], tied_nodes=p.tied, cable_height_z=round(h, 2),
               knob_gives_mm_at_5050=round(5050 * along, 3), stiffness_N_per_mm=round(1 / along), Hz=[round(float(x)) for x in fr[:12]],
               share_of_give=[round(float((gen[k] / (2 * np.pi * fr[k]))**2 / along), 3) for k in range(12)], spots={})
    print(json.dumps(out), flush=True)
    # knob's drop, following at once and swinging
    drop, dphi = float(u[3 * kn + 2].mean()), phi[3 * kn + 2].mean(0)
    d = []
    for h_ in runs.values():
        c = h_[:, H.COL["cable"]]
        d.append((abs(drop) * c.max(), abs(drop * c + (dphi * gen / (2 * np.pi * fr)**2) @ np.array([H.sdof(c, x, 0.05) - c for x in fr])).max()))
    out["knob_drops_mm"] = dict(at_once=round(float(np.percentile(d, 90, axis=0)[0]), 3), swinging=round(float(np.percentile(d, 90, axis=0)[1]), 3))
    mid = list(runs.values())[int(np.argsort([h_[:, 2].max() for h_ in runs.values()])[15])]
    out["anywhere"] = anywhere(p, u, phi, fr, gen, mid, 0.05, hole)
    print(json.dumps({k: out[k] for k in ("knob_drops_mm", "anywhere")}), flush=True)
    vm = z["vm"]
    spots = {k: (0, *v) for k, v in SPOTS.items()} | {"screw, thread by the nut": (2, [*hole, 9.6], 4.2), "screw, shoulder at the arm's top": (2, [*hole, 19.0], 5.6), "knob, groove": (1, [*(hole - 7.5 * D), 21.0], 3.0)}
    for s, (b, at, r) in spots.items():
        i, ss = p.stress(u, at, r, b)
        _, sn = p.stress(phi, at, r, b)
        m = Mo.mises(ss[:, :, 0])
        o = out["spots"][s] = dict(static_MPa_at_5050=round(float(m.max() * 5050), 1), contact_solve_same_mesh=round(float(vm[i].max()), 1), factor={})
        if s in JUDGED:
            o["judged_at_5050"] = JUDGED[s]
        top = np.argsort(-m)[:25]      # only near the highest one: the place the judged number is read at
        for q in (0.05,) if quick else H.ZETA:
            for soft in ((1.0,) if quick or q != 0.05 else (1.0, 0.5)):
                v = np.array([Mo.respond(fr * soft**0.5, gen, ss[top, :, 0], sn[top] * soft, h_[:, H.COL["cable"]], q)[:2] for h_ in runs.values()])
                p90 = np.percentile(v, 90, axis=0)
                o["factor"][f"{q:g}" + ("" if soft == 1 else ", half as stiff")] = dict(p90=round(float(p90[1] / p90[0]), 3), per_run=[round(float(np.percentile(v[:, 1] / v[:, 0], a)), 3) for a in (0, 50, 100)])
        print(s, json.dumps(o), flush=True)
    (HERE / ("tensioner_quick.json" if quick else "tensioner.json")).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main("quick" in sys.argv)
