"""KNOB-B-MESH: what the arm's ringing adds to the swing at the knob's thread and the hole's edge in an ordinary shot (30 shots, 190 gr), from KNOB-B-CHECK's ringing solves.

    python -m docs.dryfire.knob_mesh.ringfactor <name> ...      -> ringfactor.json     (names of docs/dryfire/knob_b/ring.py: Bown, Bown_fine, Bbig)

For each place: every node's stress over the whole shot, along the plane that is pulled hardest at its worst instant (as the project's shot count), all its swings counted by rainflow and Miner into one equal swing,
over the largest swing anywhere in the same place had the joint followed the cable at once. `peak`: the same for the highest stress reached. Simulated on assumed weight and damping; joint glued."""
import json
import sys
from pathlib import Path

import numpy as np

from docs.ballistics.shot_ring import count as C
from docs.dryfire.knob_b import model as B
from docs.dryfire.knob_look import ring as K

R, H, OUT = K.R, K.R.H, Path(__file__).with_suffix(".json")


def equal_swing(x):
    top = np.ptp(x)
    return float(sum(n * abs(hi - lo) ** (1 / C.B) for lo, hi, n in C.swings(x, 0.02 * top)) ** C.B)


def places(c):
    r, z = np.linalg.norm(c.X[:, :2] - B.S, axis=1), c.X[:, 2]
    kn = np.zeros(len(r), bool)
    kn[c.kn] = True
    return {"first thread": kn & (r < 5.5) & (abs(z - 15.0) < 1.0), "last thread": kn & (r < 5.5) & (abs(z - 18.25) < 1.0),
            "hole's edge": c.arm & (r < 8.0) & (r > 6.3) & (z > 17.0) & (z < 18.95),
            "screw's seat": c.arm & (r < 6.0) & (z > 10.0) & (z < 13.0)}


def main(names):
    shots = [q["cable"] for q in C.runs("still", "190stiff").values()]
    assert len(shots) == 30
    for name in names:
        c = R.Case(name, "lip")
        fr = c.fr[c.fr < 42e3]
        m, out = len(fr), {}
        for f in (1.0, 0.97, 1.03):
            for zeta in (0.02, 0.05):
                X = [np.vstack([p, [H.sdof(p, q * f, zeta, 2e-6) - p for q in fr]]) for p in shots]
                for d in (0, .0087):
                    gl = (c.G[0] + d * c.G[1])[:m] / c.w[:m]**2
                    for place, mask in places(c).items():
                        i = np.flatnonzero(mask)
                        ss, sn = c.Ss[0][i] + d * c.Ss[1][i], np.moveaxis(c.Sm[:m][:, i, :], 0, 2)
                        est = R.mises(ss) + (R.mises(np.moveaxis(sn, 1, 2)) * np.abs(gl)).sum(1)
                        k = np.unique(np.r_[np.argsort(-est)[:12], np.argsort(-R.mises(ss))[:12]])
                        S = np.concatenate([ss[k][None], (sn[k] * gl).transpose(2, 0, 1)])
                        still = R.mises(ss).max()                 # per N of cable, highest node of the place
                        sw, pk = [], []
                        for x in X:
                            V = np.concatenate([R.mises(np.tensordot(x[:, a:a + 2000:2].T, S, 1)) for a in range(0, x.shape[1], 2000)])
                            sw.append(max(equal_swing(C.along_worst(S[:, j], x, min(2 * int(V[:, j].argmax()), x.shape[1] - 1))[0]) for j in np.argsort(-V.max(0))[:6]) / still / x[0].max())
                            pk.append(V.max() / still / x[0].max())
                        out.setdefault(place, {})[f"x{f:g}, {zeta * 100:g} %, {'0.5 deg down' if d else 'level'}"] = dict(swing=round(float(np.percentile(sw, 90)), 3), peak=round(float(np.percentile(pk, 90)), 3))
        for p, v in out.items():
            print(name, p, "worst", max(q["swing"] for q in v.values()), max(q["peak"] for q in v.values()), v, flush=True)
        db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated on assumed inputs; 30 shots, nine in ten; times the swing of the same pull followed at once; joint glued"}
        db[name] = out
        OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
