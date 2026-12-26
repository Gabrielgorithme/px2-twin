"""GUIDE-HOLD: the string model of docs/dryfire/hits (`gives`) with the bolt guide held down. One record per run in runs.json.

    python -m docs.dryfire.guide_hold.study today|held|again [ms] [draws]        the likely run and the 30 draws; a record there is not run again

Same bow, same 30 sets of inputs and the same rule for cutting a run (energy off by 2 %) as DRYFIRE-HITS. New: the guide stands on the MidPlateV2 strips,
which bend with it (hold.py), `today` loose in its pockets or `held` by its screws (`again`: a second set, 0.01 mm off), and OutPlateV2 is hit on its own outline, which has no notch.
Histories go to scratch/settle/guide_hold.
Simulated on assumed inputs."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from docs.dryfire.hits import study as H  # puts numba on the path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "runs.json"
SCR = H.W.S.SCR / "guide_hold"


def one(name: str, kw: dict, t_ms: float):
    H.SCR = SCR
    return H.one(name, kw, t_ms)


def main(shape: str, t_ms: float, draws: int) -> None:
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"label": "simulated on assumed inputs; mm, ms, N"}
    todo = {f"{n}, {shape}": k | dict(behind=True, gives=True, strips=shape) for n, k in ({"likely": H.W.BASE} | {n: k for n, k in H.W.draws().items() if "no contact" not in n}).items()}
    todo = {n: k for i, (n, k) in enumerate(todo.items()) if n not in db and i <= draws}
    with ProcessPoolExecutor(4) as ex:
        for f in as_completed([ex.submit(one, n, k, t_ms) for n, k in todo.items()]):
            n, r = f.result()
            db[n] = r
            OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(f"{n:16s} string {r['string_cam_N']:.0f} N, ok to {r['valid_to_ms']} ms, energy off {r['err_J']:.3f} J, {r['seconds']} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else H.T_MS, int(sys.argv[3]) if len(sys.argv) > 3 else 30)
