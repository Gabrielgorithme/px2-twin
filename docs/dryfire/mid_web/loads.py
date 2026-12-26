"""MID-WEB: what the web of one MidPlateV2 carries in GUIDE-HOLD's 30 sets of inputs, for one shape's own stiffness. -> loads_<shape>.json

    python -m docs.dryfire.mid_web.loads <shape> [workers]

Replays every run's pushes on GUIDE-HOLD's two-beam model (hold.py, unchanged) with the shape's front spring and web stiffness (fit_<shape>.json), and keeps
the convex hull of (force, moment) at the strips' front end, one plate, over the whole run: with two still FE solves (web.py) that gives the stress
everywhere in the web at every moment. held, held_play (0.05 mm at the screws), today (loose, until it leaves its pockets).
The highest load of a run moves by up to 10 % when the strips' stiffness moves by a few percent (which hit meets which swing), so every shape is
replayed five times (VARY) and the 9 in 10 is taken over the 150. Simulated on assumed inputs, elastic.
GUIDE-HOLD's code and runs: branch run2/GUIDE-HOLD; before it merges, `git archive` it into scratch/gh_branch. Runs (npz, not in git): PX2_GH_RUNS."""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

import docs.dryfire

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if not (REPO / "docs/dryfire/guide_hold/hold.py").is_file():
    docs.dryfire.__path__.append(str(REPO / "scratch/gh_branch/docs/dryfire"))
from docs.dryfire.guide_hold import hold as H  # noqa: E402

RUNS = Path(os.environ.get("PX2_GH_RUNS", "C:/PX2work/wt2/w5/scratch/settle/guide_hold"))


class Watch:
    """Stands in for Held.W in `replay`: gives the two numbers replay asks for and keeps the hull of (force N, moment N m) of one plate."""

    __array_ufunc__ = None

    def __init__(self, h):
        f = h.s.front[0] * h.V[-2] / 2
        m = h.s.front[1] * h.V[-1] / 2
        self.fm, self.old, self.T, self.hull = np.stack([-f, m]), h.W, self, np.zeros((0, 2))

    def __rmatmul__(self, Q):
        from scipy.spatial import ConvexHull

        p = np.vstack([self.hull, Q @ self.fm.T])
        self.hull = p[ConvexHull(p, qhull_options="QJ").vertices]
        return Q @ self.old.T


def one(a: tuple) -> tuple:
    f, front = a
    z = {k: v for k, v in np.load(f).items() if k in ("rows", "hits", "bend")}
    name, shape = f.stem.rsplit("_", 1)
    out = {}
    for tag, play in ((shape, 0.0), (shape + "_play", 0.05)) if shape == "held" else ((shape, 0.0),):
        h = H.Held(replace(H.SHAPES[shape], front=front), screws_play=play > 0)
        h.W = Watch(h)
        g = H.pushes(z, h)
        if shape == "today":
            o = np.flatnonzero(z["bend"][:, 0, 2] * 1e3 > 2.6)
            if len(o):
                g = [q for q in g if q[0] * 1e-3 < o[0] * 0.004]
        r = h.replay(g, play)
        out[tag] = dict(web_MPa_guide_hold=round(r["web_MPa"], 1), web_N=round(r["web_N"], 1), hull_N_Nm=h.W.hull.round(4).tolist())
    return name, out


VARY = ((1.0, 1.0), (0.93, 1.0), (1.07, 1.0), (1.0, 0.93), (1.0, 1.07))  # on the front spring and the web's stiffness


def main() -> None:
    shape = sys.argv[1]
    if shape == "check":  # GUIDE-HOLD's own spring: must give its loads.json back
        fronts = [H.FRONT]
    else:
        q = json.loads((HERE / f"fit_{shape}.json").read_text(encoding="utf-8"))
        fronts = [(H.FRONT[0], 2 * a * q["turning_spring_Nm_per_rad"], b * q["web_over_strip_stiffness"]) for a, b in VARY]
    fs = sorted(RUNS.glob("draw_*.npz"))
    runs: dict = {}
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as ex:
        for i, front in enumerate(fronts):
            for n, r in ex.map(one, [(f, front) for f in fs]):
                runs.setdefault(f"{n}#{i}", {}).update(r)
            print(shape, i, front, flush=True)
    d = dict(label="simulated on assumed inputs, elastic beams; one plate; #0 the shape's own stiffness, #1 to #4 front spring or web stiffness 7 % off", fronts=fronts, runs=runs)
    out = REPO / "scratch/mw" / "loads_check.json" if shape == "check" else HERE / f"loads_{shape}.json"
    out.write_text(json.dumps(d) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
