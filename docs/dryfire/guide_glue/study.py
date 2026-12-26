"""GUIDE-GLUE: DRYFIRE-HITS' and GUIDE-HOLD's 30 dry fires again, with the bolt guide held in two other ways. One record per run in runs.json.

    python -m docs.dryfire.guide_glue.study glued|closed [workers]          a record there is not run again; about 30 min

glued   today's guide glued along both sides.   closed  its lugs in pockets closed at the top (shapes.py), 0.5 mm deeper; no play here, loads.py has it.
Same bow, same 30 sets of inputs, same string model. The glue is a tie between guide and MidPlateV2 strips at every node of hold.py's beams from x -171 to
-23 (5e7 N/m per 1.9 mm, both sides: hold.py's K_TIE, close to 0.1 mm of epoxy on 2.4 mm of height; bond.py does the glue itself). Histories: scratch/settle/guide_glue.
Needs scratch/settle and scratch/gh_branch/scratch/settle filled as docs/dryfire/settle/study.py says. Simulated on assumed inputs."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

from docs.dryfire.guide_glue.branch import REPO
from docs.dryfire.hits import study as H  # puts numba on the path

import numpy as np

from docs.dryfire.guide_glue import shapes
from docs.dryfire.guide_hold import hold

OUT = REPO / "docs/dryfire/guide_glue/runs.json"
SCR = REPO / "scratch/settle/guide_glue"
NODES = np.linspace(hold.X0, hold.X1, hold.NB + 1)
hold.SHAPES["glued"] = hold.Shape(screws=tuple(float(x) for x in NODES if -171.0 <= x <= -23.0))
hold.SHAPES["closed"] = hold.Shape(screws=tuple(sum(q) / 2 for q in shapes.LUGS.values()), lugs=(), deeper=shapes.DEEPER)


def one(name: str, kw: dict, t_ms: float):
    H.SCR = SCR
    return H.one(name, kw, t_ms)


def main() -> None:
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"label": "simulated on assumed inputs; mm, ms, N"}
    shape = sys.argv[1]
    todo = {f"{n}, {shape}": k | dict(behind=True, gives=True, strips=shape) for n, k in H.W.draws().items() if "no contact" not in n}
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as ex:
        for f in as_completed([ex.submit(one, n, k, 120.0) for n, k in todo.items() if n not in db]):
            n, r = f.result()
            db[n] = r
            OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(f"{n:16s} string {r['string_cam_N']:.0f} N, ok to {r['valid_to_ms']} ms, energy off {r['err_J']:.3f} J, {r['seconds']} s", flush=True)


if __name__ == "__main__":
    main()
