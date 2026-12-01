"""STR-02 sweep stages (grids). Each stage appends to <out>/<stage>.csv and is resumable.

coarse: 4-D geometric grid over primary length, cable length, anchor x, anchor y.
fine:   denser grid around the feasible frontier found by coarse (defined in this file, from its result).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from px2_twin.sims.string_opt.sweep import POST0, run_grid

GRIDS = {
    "coarse": dict(
        dLp=[-10, 0, 10, 20, 30, 40, 50],
        dLs=[-20, -15, -10, -5, 0, 5, 10, 15, 20],
        post_x=[-240.0, -215.0, POST0[0], -165.0, -140.0, -115.0],
        post_y=[-15.0, 0.0, 10.0, POST0[1], 45.0, 60.0],
    ),
}


def cases_for(stage: str) -> list[tuple]:
    g = GRIDS[stage]
    return [(float(a), float(b), (float(x), float(y)))
            for x in g["post_x"] for y in g["post_y"] for a in g["dLp"] for b in g["dLs"]]


def run_stage(stage: str, out: Path, workers: int):
    cases = cases_for(stage)
    print(f"{stage}: {len(cases)} cases, {workers} workers", flush=True)
    rows = run_grid(cases, out / f"{stage}.csv", workers)
    st = {}
    for r in rows:
        st[r["status"]] = st.get(r["status"], 0) + 1
    print(st)
