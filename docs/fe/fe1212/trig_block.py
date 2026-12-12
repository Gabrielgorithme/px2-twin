"""FE-1212: FE-TRIG's release-block field case (docs/fe/trig/post_trigger_block.py field_case: service 600 N mu 0.30,
balls h 0.14 at the block hole and K-fillet, curvature sizing off, same holds, ties, loads and peak_in) with body 2,
the TriggerReleaseBlock, taken from the 12-12 assembly STEP (docs/fe/inputs/fe1212/TriggerReleaseBlock_1.step, frame B)
instead of the CAD-D3 sketch rebuild. The trigger halves and the pivot pin are FE-TRIG's (unchanged in the 12-12 CAD).

  python docs/fe/fe1212/trig_block.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from docs.fe.trig import geom  # noqa: E402

BLOCK_STEP = REPO / "docs" / "fe" / "inputs" / "fe1212" / "TriggerReleaseBlock_1.step"
CKPT = REPO / "scratch" / "fe1212_ckpt.json"
OUT = Path(__file__).resolve().parent / "results.json"
WHERE = os.environ.get("PX2_FE_WHERE", "local")


def geo_trigger_service_1212(gmsh):
    geom.add_trigger_halves(gmsh)                                   # bodies 0, 1 (TriggerLeft, TriggerRight)
    gmsh.model.occ.importShapes(str(BLOCK_STEP))                    # body 2 (TriggerReleaseBlock, 12-12, frame B)
    geom.add_pivot_pin(gmsh, *geom.TRIG_PIVOT_B)                    # body 3 (TriggerPivotPin#3)
    gmsh.model.occ.synchronize()


def block_case(hb: float = 0.14) -> dict:
    """FE-TRIG's field case (hb 0.14) and its two-density partner (hb 0.28), body 2 from the 12-12 STEP."""
    from docs.fe.trig import post_trigger_block as P
    from docs.fe.trig import sub_trigger_conv as stc
    c = stc.case_for(hb)
    c["name"] = f"fe1212_trig_600_service_b{int(round(hb * 100)):02d}_block"
    c["peak_in"] = P.peak_boxes()
    c["geometry"] = {"py": "docs.fe.fe1212.trig_block:geo_trigger_service_1212", "cache_tag": "block_1212_v1"}
    return c


def main() -> None:
    from docs.fe.fe1212.run_fe1212 import post, _save
    from docs.fe.trig import post_trigger_block as P
    out = {}
    for hb in (0.28, 0.14):
        c = block_case(hb)
        print(f"--- {c['name']}", flush=True)
        r = fe.checkpoint_solve(CKPT, c["name"], c, where=WHERE, post_fn=post, timeout_s=5400)
        wp = P.window_peaks(r, c["peak_in"])
        out[hb] = dict(key=r["key"], peak=r["peak_vm"], block=wp["2"])
        _save(c["name"], dict(part="TriggerReleaseBlock#1", fe_key=r["key"], where=WHERE, **post(r), window_peaks=wp,
                              warnings=r.get("warnings") or []))
        print(json.dumps(out[hb]), flush=True)
        del r
    ch = 100.0 * (out[0.14]["block"]["vm_MPa"] - out[0.28]["block"]["vm_MPa"]) / out[0.14]["block"]["vm_MPa"]
    print(json.dumps(dict(two_density_change_pct=round(ch, 2), converged=abs(ch) <= 5.0)), flush=True)


if __name__ == "__main__":
    main()
