"""GUIDE-GLUE: the 30 dry fires on the glued guide (bond.py). -> glue.json

    python -m docs.dryfire.guide_glue.glue [workers]

Pushes below come from the runs with the stiff tie, for every glue.
`never lets go`: the highest stress the glue would have to stand, for glues from rubbery to stiff (G, shear stiffness, MPa; EA 9466 has 614).
`breaks at`: the stiff glue letting go, place by place, at 24.1 MPa (DP460 on abraded aluminium, fresh, 23 C, data sheet) and at 6.5 MPa (what can be
counted on: x 0.7 scatter, 0.6 at 50 C, 0.8 home work as in docs/handoffs/TRIG-GLUE.md, x 0.8 for ageing). Pushes: study.py `glued`, 2 us steps.
Typical / 9 in 10 / worst of the 30. Simulated on assumed inputs."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from docs.dryfire.guide_glue.bond import Bond, Glue
from docs.dryfire.guide_glue.branch import REPO
from docs.dryfire.guide_hold import hold

E9466 = Glue().E
CASES = {f"never lets go, G {g:g}": Glue(E=2.8 * g) for g in (1, 3, 10, 100)} | {"never lets go, G 614": Glue(), "breaks at 24.1": Glue(strength=24.1), "breaks at 6.5": Glue(strength=6.5)}
CASES |= {"never lets go, G 614, 0.2 mm": Glue(gap=0.2)}


def halve(groups: list) -> list:
    """2 us steps: mean push, place of the stronger."""
    out = []
    for t, p in groups:
        a = {}
        for s in (0, 1):
            x, f = p[s]
            n = (len(f) + 1) // 2 * 2
            f, x = np.pad(f, (0, n - len(f))).reshape(-1, 2), np.pad(x, (0, n - len(x)), constant_values=-0.1).reshape(-1, 2)
            a[s] = (x[np.arange(len(f)), np.abs(f).argmax(1)], f.mean(1))
        out.append((t, a))
    return out


def one(i: int) -> dict:
    z = {k: v for k, v in np.load(REPO / f"scratch/settle/guide_glue/draw_{i:02d}_glued.npz").items() if k in ("rows", "hits")}
    p = halve(hold.pushes(z, None))
    return {n: {k: float(f"{v:.3g}") for k, v in Bond(g).run(p, 2e-6, 1000).items()} for n, g in CASES.items()}


def main() -> None:
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex:
        r = list(ex.map(one, range(30)))
    s = {n: {k: [float(f"{np.quantile([q[n][k] for q in r], a):.3g}") for a in (0.5, 0.9, 1.0)] for k in r[0][n] if k != "glue_at_x"} | dict(
        least_left_percent=min(q[n]["left_percent"] for q in r), all_let_go=sum(q[n]["left_percent"] == 0 for q in r), some_let_go=sum(q[n]["left_percent"] < 100 for q in r)) for n in CASES}
    out = dict(label="simulated on assumed inputs, hand beams; typical, 9 in 10, worst of 30", area_mm2=round(Bond(Glue()).area_mm2), summary=s, runs=r)
    (REPO / "docs/dryfire/guide_glue/glue.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(s, indent=0))


if __name__ == "__main__":
    main()
