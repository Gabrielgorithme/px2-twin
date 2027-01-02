"""TENS-TOPO: least distance of a finished bar to every other part over the firing cycle, beside today's bar; faces the mount is held by left out.

    python -m docs.tens_topo.whole.gaps <shape> ...      shapes of judge.SHAPES; -> whole/gaps.json. Simulated motion, twin meshes."""
import json
import sys

import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import check as C
from docs.tens_topo import fit as F


def main(*shapes):
    M = {s: F.surface(s, 0.8)[0] for s in ("today", *shapes)}
    old, B.STEP = B.STEP, B.HERE / "whole/step"
    try:
        mount = C.surface("keep_mount")
    finally:
        B.STEP = old
    out = {s: {} for s in M}
    for n, mo, x in C.parts_near():
        if not mo:
            x = x[C.signed(mount, x) > 0.35]
        for s, m in M.items():
            if len(x) and (d := C.signed(m, x)).min() < 3:
                out[s][n] = dict(moves=mo, mm=round(float(d.min()), 2), at=x[d.argmin()].round(1).tolist())
    f = B.HERE / "whole/gaps.json"
    f.write_text(json.dumps(dict(label="simulated motion, twin meshes; mm; negative: inside", **out), indent=1) + "\n", encoding="utf-8", newline="\n")
    for n in sorted({k for v in out.values() for k in v}, key=lambda n: min(v[n]["mm"] for v in out.values() if n in v)):
        print(n, {s: (v[n]["mm"], v[n]["at"]) if n in v else "over 3" for s, v in out.items()}, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
