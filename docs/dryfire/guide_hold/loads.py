"""GUIDE-HOLD: what each part takes in the runs of study.py, by replaying every run's pushes on the two-beam model (hold.py). -> loads.json

    python -m docs.dryfire.guide_hold.loads [workers]

held       the changed guide, screws without play; held_play: the same pushes with 0.05 mm of play at the screws (Ø2.1 holes).
today      loose in its pockets, right until it jumps out (lugs 2.6 mm deep); after that only the run's own guide stress counts.
The string's later hits are chaotic: the same draw run again with the guide 0.01 mm shallower hits other places. So the held guide is read over two sets of 30
(`held` and `again` in study.py), 60 runs; `_1` and `_2` give each set alone. `_first`: 30 runs with session 1's shape (0 to 0.45 mm shallower at the front),
replayed on today's proposal, as a third look. OutPlateV2's stress is each run's own.
Highest per run, then typical / 9 in 10 / worst of the draws. Forces per pair of screws or lugs, both plates together. Simulated on assumed inputs,
elastic; web_MPa is the highest stress on the web's sharp edge (fit.py), which the mesh does not settle."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from docs.dryfire.guide_hold.hold import SHAPES, Held, pushes

HERE = Path(__file__).resolve().parent
SCR = HERE.parents[2] / "scratch" / "settle" / "guide_hold"
FIRST = SCR.with_name("guide_hold_first")  # the same 30 draws, run with the first shape
SPAN = (0.5, 0.9, 1.0)


def one(f: Path) -> tuple[str, dict]:
    z = {k: v for k, v in np.load(f).items() if k in ("rows", "hits", "bend")}
    name, shape = f.stem.rsplit("_", 1)
    if shape == "again":
        name, shape = name + ", again", "held"
    b, H = z["bend"][:, :, :], z["hits"]
    up = b[:, 0, 2] * 1e3
    own = dict(guide_MPa_in_the_run=b[:, 0, 0].max() * 1e-6, outplate_strip_MPa_in_the_run=b[:, 1, 0].max() * 1e-6, guide_highest_mm=up.max(),
               push_on_guide_N=H[:, 0, 2].max(), push_on_midplate_strip_N=H[H[:, 1, 3] < -11.8e-3, 1, 2].max(initial=0.0), push_on_outplate_N=H[:, 2, 2].max(), along_the_bow_on_guide_N=np.abs(H[:, 0, 0]).max())
    out = {}
    for tag, play in ((shape, 0.0), (shape + "_play", 0.05)) if shape == "held" else ((shape, 0.0),):
        h = Held(SHAPES[shape], screws_play=play > 0)
        g = pushes(z, h)
        if shape == "today":  # until it has left its pockets
            o = np.flatnonzero(up > 2.6)
            if len(o):
                own["left_its_pockets_at_ms"] = o[0] * 0.004
                g = [q for q in g if q[0] * 1e-3 < o[0] * 0.004]
        out[tag] = {k: float(f"{v:.3g}") for k, v in (h.replay(g, play) | own).items()}
    return name + (", first" if f.parent == FIRST else ""), out


def main() -> None:
    fs = sorted(SCR.glob("*.npz")) + sorted(FIRST.glob("*.npz"))
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as ex:
        got = list(ex.map(one, fs))
    runs = {}
    for n, r in got:
        runs.setdefault(n, {}).update(r)
    summ = {}
    kind = lambda n: n.partition(", ")[2]  # noqa: E731
    for tag, s, sets in (("today", "today", ("",)), ("held", "held", ("", "again")), ("held_play", "held_play", ("", "again")), ("held_play_1", "held_play", ("",)), ("held_play_2", "held_play", ("again",)), ("held_play_first", "held_play", ("first",))):
        d = [r[s] for n, r in runs.items() if n.startswith("draw") and s in r and kind(n) in sets]
        if d:
            summ[tag] = dict(draws=len(d), left_its_pockets=sum("left_its_pockets_at_ms" in r for r in d), web_over_460_MPa=sum(r["web_MPa"] > 460 for r in d), front_pocket_over_460_MPa=sum(r["strip_front_pocket_MPa"] > 460 for r in d), outplate_over_460_MPa=sum(r["outplate_strip_MPa_in_the_run"] * 567 / 409 > 460 for r in d)) | {
                k: [float(f"{np.quantile([r[k] for r in d], q):.3g}") for q in SPAN] for k in d[0] if k != "left_its_pockets_at_ms"}
    (HERE / "loads.json").write_text(json.dumps(dict(label="simulated on assumed inputs, elastic beams; typical, 9 in 10, worst of the draws", summary=summ, runs=runs), indent=1) + "\n", encoding="utf-8", newline="\n")
    for s, r in summ.items():
        print(s, json.dumps(r, indent=0))


if __name__ == "__main__":
    main()
