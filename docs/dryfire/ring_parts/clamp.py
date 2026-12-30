"""PARTS-RING: axle and limb clamp. The axle's judged number already comes from a time solution (docs/axle_bend/dyn.py: the clamp rocks on the axle, the limb twists); here the same
solution with the load stretched 8 times gives the answer when everything follows at once, so the two can be set side by side, for the axle's bending and for what the clamp carries.

    python <folder>/clamp.py            from the repository's root -> clamp.json       (about 2 minutes)

Final joint of AXLE-PLAY (axle 26.3, one-piece clamp, pocket opened 0.10). Loads: that task's two dry fires. One side. Simulated on assumed inputs."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.cwd()))
from docs.axle_bend import dyn as D  # noqa: E402
from docs.axle_bend import model as M  # noqa: E402
from docs.axle_bend import study as S  # noqa: E402
from docs.axle_play import study as P  # noqa: E402
from docs.axle_play.joint import Pocket  # noqa: E402


def run(src, scale, slow, damp=None):
    t, win = P.trace("dry fire", src, scale)
    kw = dict(E_ax=P.E_AX, gap=-0.05, cam=None, play=Pocket("opened 0.10", 0.0, dirs="brace"), group=P.GROUP["one-piece"], slow=slow)
    if damp is not None:
        kw["damp"] = damp
    r, o = D.run(S.ST[S.CASES["dry fire"][0]], t, *win, **kw)
    W = math.pi * M.D_AX**3 / 32
    couple = np.abs(o[:, 2] - o[:, 1] / 2 * (M.ZC - M.L_NEEDLE / 4))      # what the clamp's bore gives back to the axle: the couple on the clamp's hole
    return dict(axle_MPa=round(float(o[:, 2].max()) / W), couple_on_bore_Nmm=round(float(couple.max())), couple_on_limb_Nmm=round(kw["play"].seen[4]), axle_N=round(float(o[:, 1].max())), at_ms=r["t_peak_ms"])


def main():
    out = dict(label="simulated on assumed inputs; one side", clamp_rocks_ms="about 0.5 (docs/axle_bend/dyn.py)")
    for n, a in (("AXLE-BEND's dry fire", ("axle_bend", 1.0)), ("one-piece clamp's own dry fire, at 4750 N", ("new", P.RULE))):
        q = out[n] = {"follows at once": run(*a, 8.0)}
        for z in (0.02, 0.05, 0.10):
            q[f"in time, {z:g} damping"] = run(*a, 1.0, z)
        for k in ("axle_MPa", "couple_on_bore_Nmm", "couple_on_limb_Nmm"):
            q[f"factor, {k.split('_')[0] if k[0] == 'a' else k[:-4]}"] = {z: round(q[f"in time, {z} damping"][k] / q["follows at once"][k], 2) for z in ("0.02", "0.05", "0.1")}
        print(n, json.dumps(q, indent=0), flush=True)
    (HERE / "clamp.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
