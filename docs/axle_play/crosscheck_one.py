"""AXLE-PLAY step 4: one CalculiX case of LIMB-PRESS's opened pocket on Winder, in its own file, so that both can wait in the queue at once.

    python -m docs.axle_play.crosscheck_one shot        -> crosscheck_shot.json        (and dry)"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from docs.limb_press import ccx
from docs.limb_press import press as S
from docs.limbclamp_one import pocket as P
from tools import fe


def main(state):
    c = ccx.case("open", state, 0.7)
    r = fe.solve(c, where="winder", timeout_s=7000, quiet=True)
    m = S.from_ccx(r["key"])
    ref = json.loads((S.HERE / "press.json").read_text(encoding="utf-8"))["cases"][f"opened|{state}|mu 0.15|isotropic 37 GPa, as pocket.py"]
    f = ref["axle_wall_N"] / m["axle_wall_N"]
    out = dict(label="simulated", key=r["key"], n_nodes=r["n_nodes"], solve_s=r["solve_s"], warnings=r["warnings"], spots=P.post(r), means=m,
               mean_1mm_MPa=dict(press_json=ref["mean_1mm"]["MPa"], calculix=m["mean_1mm"]["MPa"], calculix_scaled=round(m["mean_1mm"]["MPa"] * f, 1)))
    (Path(__file__).resolve().parent / f"crosscheck_{state}.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("DONE", state, out["mean_1mm_MPa"], flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
