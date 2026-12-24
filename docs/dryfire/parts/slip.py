"""DRYFIRE-PARTS step 4: what if the cable's knob gave way at a set force (slipped or crushed something) in a dry fire?

DRYFIRE-SETTLE's bow model (docs/dryfire/settle/model.py, "real, cam t5, flat loss 0.05"), one line added at run time: while the cable
pulls the knob harder than Fs, the knob moves along the cable and that work is lost, up to a travel of s_max; then it is rigid again.
Simulated on assumed inputs, one side. Needs numba on PYTHONPATH and scratch/settle/case_t5.pkl (settle/README.md).

    python -m docs.dryfire.parts.slip      -> slip.json"""
from __future__ import annotations

import json
import sys
import types
from pathlib import Path

import numpy as np

from docs.dryfire.settle import study as S

HERE = Path(__file__).resolve().parent


def model(fs: float, smax: float):
    src = (HERE.parent / "settle" / "model.py").read_text(encoding="utf-8").replace("cache=True", "cache=False")
    old = "        a_dt = dt if it > 0 else 0.5 * dt\n"
    assert src.count(old) == 1
    src = src.replace(old, old + f"""        if T[0, 1, 0] > {fs!r} and l0c[0] - L0A < {smax!r}:
            ds = 0.5 * (T[0, 1, 0] - {fs!r}) * l0c[0] / (eac * p[32])
            l0c[0] += ds
            loss += {fs!r} * ds * half
""").replace("    loss = 0.0\n    nps = (nq - 3) // nside\n", "    loss = 0.0\n    L0A = l0c[0]\n    nps = (nq - 3) // nside\n")
    assert "L0A = l0c[0]" in src
    m = types.ModuleType("dp_slip_model")
    m.__file__ = str(HERE / "slip.py")
    sys.modules["dp_slip_model"] = m
    exec(compile(src, "dp_slip_model", "exec"), m.__dict__)
    return m


def main():
    out = {}
    for fs, smax in ((1e9, 0.0), (4000.0, 3e-3), (3500.0, 3e-3), (3000.0, 3e-3), (2500.0, 3e-3), (3000.0, 6e-3), (3000.0, 1.5e-3)):
        m = model(fs, smax)
        c = S.case("t5")
        b = m.Bow(c["ft"], m.Opt(**S.BEST))
        q = b.solve(b.guess(), b.held_nut())
        l0 = float(b.l0c[0])
        r = b.run(q, 9.0)
        k = f"gives at {fs:.0f} N, up to {smax * 1e3:g} mm" if smax else "as is"
        out[k] = dict(peak={a: round(max(v)) for a, v in r["peak"].items()}, moved_mm=round((float(b.l0c[0]) - l0) * 1e3, 2), err_J=round(r["err_J"], 3), E0_J=round(r["E0"], 2), done=bool(r["done"]))
        print(k, out[k], flush=True)
        (HERE / "slip.json").write_text(json.dumps(dict(label="simulated on assumed inputs", note=__doc__, runs=out), indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
