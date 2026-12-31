"""KNOB-LOOK: SHOT-RING's fatigue count (30 ordinary shots, 190 gr, stiff cord) at the bar's low rear edge, as docs/cad/TENSIONER-EDGE-CAD/shotcount.py does it, on ring.py's solves.

    python -m docs.dryfire.knob_look.shotcount <name> ...    -> shot.json     u against 338 MPa, brought up to 1520 N
Shots: scratch/settle/shot_ring, made again by docs/ballistics/shot_ring/push.py `one` ("still", "190stiff")."""
import json
import sys

import numpy as np

from docs.ballistics.shot_ring import count as C
from docs.dryfire.knob_look import ring as K

R, H = K.R, K.R.H
OUT = K.M.HERE / "shot.json"


def main(names):
    shots = [r["cable"] for r in C.runs("still", "190stiff").values()]
    top = float(np.percentile([c.max() for c in shots], 90))
    print("shots", len(shots), "cable, nine in ten", round(top), flush=True)
    for name in names:
        c = R.Case(name, "lip")
        fr = c.fr[c.fr < 42e3]
        m, res = len(fr), {}
        i = np.flatnonzero(c.Z["corner_low"])
        for d in (0, .0087):
            gl = (c.G[0] + d * c.G[1])[:m] / c.w[:m]**2
            ss, sn = c.Ss[0][i] + d * c.Ss[1][i], np.moveaxis(c.Sm[:m][:, i, :], 0, 2)
            most = R.mises(ss) + (R.mises(np.moveaxis(sn, 1, 2)) * np.abs(gl)).sum(1)
            k = np.unique(np.r_[np.argsort(-most)[:60], np.argsort(-R.mises(ss))[:15]])
            S = np.concatenate([ss[k][None], (sn[k] * gl).transpose(2, 0, 1)])
            for z in (.02, .05):
                v = []
                for p in shots:
                    x = np.vstack([p, [H.sdof(p, q, z, 2e-6) - p for q in fr]])
                    V = np.concatenate([R.mises(np.tensordot(x[:, a:a + 2000:2].T, S, 1)) for a in range(0, x.shape[1], 2000)])
                    v.append(max(C.one_pull(C.along_worst(S[:, j], x, 2 * int(V[:, j].argmax()))[0]) for j in np.argsort(-V.max(0))[:6]))
                q = float(np.percentile(v, 90))
                res[f"{z:g} {'0.5 deg down' if d else 'level'}"] = dict(one_pull_MPa=round(q, 1), u_at_1520_N=round(q / 338 * 1520 / top, 3))
                print(name, z, d, res, flush=True)
        db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated on assumed inputs; low rear edge; 30 shots, nine in ten; lip hold; against 338 MPa"}
        db[name] = res | dict(shots=len(shots), cable_p90_N=round(top))
        OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
