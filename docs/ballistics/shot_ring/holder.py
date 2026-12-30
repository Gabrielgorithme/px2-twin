"""SHOT-RING: the rear limb holder over 25 000 shots, every swing of the push at the limbs' root counted on the contact solves of its joint.

    python -m docs.ballistics.shot_ring.holder        after push.py and hole.py -> holder.json

Stress at a node: straight line between the solve's two states, the shot's load on and 2 % of it left (the screws' pull is the steady part). Row's way (docs/dryfire/holder_pinhole/shots.py): one swing between the two,
Goodman line through 338 MPa from 0 to max and the tensile 529 MPa. Counted: rainflow of each run's push; each swing's Goodman-corrected half swing, added up by Miner on the slope b 0.143, put back on the row's line at the main
swing's mean. The rear lift goes up and down with the push here, as in the solve; in the runs it peaks at another time: safe side. Simulated; friction, screw pull and allowables assumed."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from docs.ballistics.shot_ring import count as C
from docs.dryfire.clamp_bore.cycle import steps
from tools.fe import ccx
from tools.fe.case import settings

HERE = Path(__file__).resolve().parent
SU, SAR = 529.0, (338.0 / 2) / (1 - 338.0 / 2 / 529.0)
# solved with 804 N per limb: HOLDER-PINHOLE's two densities and BOW-FINER-CHECKS' finer rim; the crowd's nine-in-ten push at the root is 800 N
OLD = {"804 N, 100LR30": ("HS_91dcc9d93014afae", 804.0), "804 N, 60LR20": ("HS_177a6ce3b4051a43", 804.0), "804 N, rim 0.25": ("HS_e98c6fc3789dec65", 804.0)}


def read(folder: str):
    d = settings()["cache"] / folder
    z = np.load(d / "mesh.npz")
    X, i = z["nodes"], np.unique(z["tets"][z["body"] == 0])
    fr = [s["STRESS"][i] for s in steps(next(d.glob("*.frd")), len(X))]
    return X[i], fr[1], fr[2]


def row(X, on, off):
    u = ccx.von_mises(on - off) / 2 / SAR + ccx.von_mises((on + off) / 2) / SU
    return u


def counted(x: np.ndarray, on: np.ndarray, off: np.ndarray) -> np.ndarray:
    """x: the push over the solved one, over time; on, off: (nodes, 6)."""
    D, sw = (on - off) / 0.98, C.swings(x, 0.02 * float(x.max()))
    a = ccx.von_mises(D) / 2
    mean = lambda lo, hi: ccx.von_mises(off + D * ((lo + hi) / 2 - 0.02))  # noqa: E731
    tot = sum(n * ((hi - lo) * a / (1 - mean(lo, hi) / SU)) ** (1 / C.B) for lo, hi, n in sw) ** C.B
    m = mean(0.0, float(x.max()))
    return tot * (1 - m / SU) / SAR + m / SU


def main() -> None:
    hole = json.loads((HERE / "hole.json").read_text(encoding="utf-8"))
    load = json.loads((HERE / "loads.json").read_text(encoding="utf-8"))["hole_cases"]
    cases = OLD | {f"{load[k.split(':')[0]][0]:.0f} N, {k.split(':')[3]}": (v["folder"], load[k.split(":")[0]][0]) for k, v in hole.items() if k.split(":")[0] in load}
    p90 = float(np.percentile([r["riser_gets"].max() for r in C.runs("still", "190stiff").values()], 90))
    out = dict(label="simulated; friction, screw pull, allowables assumed", crowd_push_per_limb_p90_N=round(p90, 1), cases={})
    for n, (f, at) in cases.items():
        X, on, off = read(f)
        u = row(X, on, off)
        i = np.argsort(-u)[:150]
        o = out["cases"][n] = dict(folder=f, row_u=round(float(u.max()), 3), at=X[i[0]].round(2).tolist(), peak_MPa=round(float(ccx.von_mises(on).max()), 1), counted={})
        scale = at / p90 if at > 1.05 * p90 else 1.0      # design solve: the crowd brought up so that its nine-in-ten push is the solved one
        for crowd in ("190stiff", "250"):
            for case in ("still", "2", "5"):
                R = C.runs(case, crowd)
                if R:
                    v = np.array([counted(r["riser_gets"] * scale / at, on[i], off[i]).max() for r in R.values()])
                    o["counted"][f"{crowd}, {case}"] = dict(n=len(v), nine_in_ten=round(float(np.percentile(v, 90)), 3), highest=round(float(v.max()), 3))
        one = counted(np.array([0.02, 1.0, 0.02]), on[i], off[i]).max()
        o["check, one swing from 0"] = round(float(one), 3)
        print(n, json.dumps(o), flush=True)
    (HERE / "holder.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
