"""DECK-HITS: how the string leans across the outer plate when it hits it. -> scratch/settle/string_front/lean_<run>.npz

    python -m docs.deck_hits.lean [workers]

Runs STRING-FRONT's hardest runs for the slot's end again, unchanged, and keeps the string's shape every 5 us. At |y| 11.5 it reads the string's slope
in height and along the bow, per mm outward. A push square to a leaning string has a part across the plate: side = push down x slope in height + push along x slope along
(no grip across). strength.py `lean` puts it on the strip. Not every run repeats the saved one (its later swings are chaotic): the new run's own hits are kept and used
beside its slopes, and `same_until_ms` says when it parts from the saved one. Simulated on assumed inputs."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from docs.string_front import study as F

RUNS = ("400 gr old", "draw 11, 190 gr new", "draw 07, 190 gr new", "draw 01, 190 gr new", "190 gr new")
EVERY, Y = 5, 11.5e-3


def one(name: str) -> tuple[str, dict]:
    from docs.dryfire.swing import model as M

    M._SD.update(F.outlines())
    kw = json.loads(F.OUT.read_text(encoding="utf-8"))[name]["inputs"]
    c = F.case(name.endswith("new"), 35.0 if "E35" in name else 37.0)
    b = M.SwingBow(c["ft"], M.Swing(**kw))
    r = b.run3(b.solve(b.guess(), b.held_nut()), F.T_MS, snap_us=EVERY)
    z = np.load(F.SCR / (F.W.slug(name) + ".npz"))
    n, h = len(z["h"]), z["hits"][:, 2]
    n = min(n, int(np.argmin(np.r_[r["err"] < 0.01 * r["E0"], False])))
    H = r["hits"][:n]
    rows = np.flatnonzero(H[:, :, 2].any(1))
    old = np.zeros(n)
    old[z["rows"][z["rows"] < n]] = h[z["rows"] < n, 2]
    part = np.flatnonzero(np.abs(H[:, 2, 2] - old) > 1.0)
    s = r["snap"][:n // EVERY]
    k = b.sidx[:b.ns]  # the nock and one side
    x, y, up = s[:, k], np.abs(s[:, k + 1]), s[:, b.nq:b.nq + b.ns]
    i = np.argmax(y > Y, axis=1)  # first node outside
    j = np.arange(len(s))
    dy = y[j, i] - y[j, i - 1]
    slope = np.c_[up[j, i] - up[j, i - 1], x[j, i] - x[j, i - 1]] / np.maximum(dy, 1e-4)[:, None]
    np.savez_compressed(F.SCR / f"lean_{F.W.slug(name)}.npz", slope=slope.astype(np.float32), every=EVERY, n=n, rows=rows, hits=H[rows])
    on = np.flatnonzero(H[:, 2, 2] > 20) // EVERY
    q = np.abs(slope[np.minimum(on, len(slope) - 1)])
    return name, dict(same_until_ms=float(part[0] / 1e3) if len(part) else "end", valid_to_ms=n / 1e3, hardest_push_both_plates_N=round(float(H[:, 2, 2].max()), 1), slope_in_height=[round(float(v), 3) for v in (np.median(q[:, 0]), q[:, 0].max())], slope_along=[round(float(v), 3) for v in (np.median(q[:, 1]), q[:, 1].max())])


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1]) if sys.argv[1:] else 3) as ex:
        out = {}
        for n, r in ex.map(one, RUNS):
            out[n] = r
            print(n, json.dumps(r), flush=True)
    p = F.REPO / "docs/deck_hits/lean.json"
    p.write_text(json.dumps(dict(label="simulated; slopes of the string at |y| 11.5 while it pushes over 20 N, median and steepest", runs=out), indent=1) + "\n", encoding="utf-8", newline="\n")
