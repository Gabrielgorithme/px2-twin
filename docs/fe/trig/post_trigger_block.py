"""FE-TRIG release-block twin field: one per-body solve of the fine local-ball service case (h_ball 0.14 mm,
sub_trigger_conv.case_for(0.14)) whose peak_in holds only the block zone >= 0.6 mm (Chebyshev, in x-z) from the four
bonded seat / roller patches (sub_trigger.BLOCK_BC_BOXES). The mesh and loads are those of the cached local ball pair;
only peak_in changes, so the governing peak of the solve is on body 2 and tools/fe/twin.py maps it to
TriggerReleaseBlock#1.

The two-density check of this window is read from the cached ball pair (f3e1b3901319f7bb h 0.28, 5885358ba6b68331 h 0.14)
with no new solve. Results go to trigger_results.json under block_field.
"""

from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from tools.fe.mesh import node_mask  # noqa: E402
from docs.fe.trig import loads, sub_trigger, sub_trigger_conv as stc  # noqa: E402

OUT = sub_trigger.OUT
D_PATCH = 0.6
BLOCK_BOX = ([-199.25, -3.55, -2.10], [-196.40, 3.55, 1.65])  # TriggerReleaseBlock bbox (-199.19..-196.49, |y| 3.5, -2.03..1.57) + margin


def peak_boxes(d: float = D_PATCH) -> list[dict]:
    """Union of boxes = block bbox minus the four patch boxes dilated by d in x and z (Chebyshev distance >= d)."""
    lo_b, hi_b = BLOCK_BOX
    rects = [(lo[0] - d, hi[0] + d, lo[2] - d, hi[2] + d) for lo, hi in sub_trigger.BLOCK_BC_BOXES]
    xs = sorted({lo_b[0], hi_b[0], *[v for r in rects for v in r[:2] if lo_b[0] < v < hi_b[0]]})
    zs = sorted({lo_b[2], hi_b[2], *[v for r in rects for v in r[2:] if lo_b[2] < v < hi_b[2]]})
    out = []
    for i in range(len(xs) - 1):
        for k in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[k] + zs[k + 1]) / 2
            if any(a < cx < b and c < cz < e for a, b, c, e in rects):
                continue
            out.append({"box": [[round(xs[i], 3), lo_b[1], round(zs[k], 3)], [round(xs[i + 1], 3), hi_b[1], round(zs[k + 1], 3)]],
                        "tol": 0.0, "body": 2})
    return out


def field_case() -> dict:
    c = stc.case_for(0.14)
    c["name"] = "trig_600_service_b14_block"
    c["peak_in"] = peak_boxes()
    return c


def window_peaks(r, sel) -> dict:
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    nb = np.full(len(X), -1)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    m = node_mask(X, sel)
    out = {}
    for b, a in ((0, 503.0), (1, 503.0), (2, 503.0)):  # block 7075-T6 (TWIN-FIX4)
        mm = m & (nb == b)
        i = int(np.argmax(np.where(mm, vm, -1.0)))
        out[str(b)] = {"vm_MPa": round(float(vm[i]), 1), "u": round(float(vm[i]) / a, 3), "at_B": [round(float(v), 3) for v in X[i]]}
    del f
    gc.collect()
    return out


def main():
    sel = peak_boxes()
    pair = []
    for hb in (0.28, 0.14):
        r = fe.solve(stc.case_for(hb), where="winder", timeout_s=900.0)
        pair.append({"h_ball_mm": hb, "key": r["key"], "window_by_body": window_peaks(r, sel)})
        print("pair", hb, json.dumps(pair[-1]), flush=True)
        del r
        gc.collect()
    a, b = pair[0]["window_by_body"]["2"]["vm_MPa"], pair[1]["window_by_body"]["2"]["vm_MPa"]
    chg = round(100.0 * (b - a) / b, 2)
    r = fe.solve(field_case(), where="winder", timeout_s=2400.0)
    row = {
        "key": r["key"], "n_nodes": r["n_nodes"], "mem_GB": round(r["mem_GB"], 3), "solve_s": round(r["solve_s"], 1),
        "max_disp_mm": round(r["max_disp"], 4), "equilibrium": loads.equilibrium_summary(r),
        "peak_vm_MPa": round(float(r["peak_vm"]), 1), "peak_at_B": [round(float(v), 3) for v in r["peak_at"]],
        "peak_body": int(r["peak_body"]), "h_at_peak_mm": round(float(r["h_at_peak"]), 3),
    }
    print("field", json.dumps(row), flush=True)
    res = json.loads(OUT.read_text(encoding="utf-8"))
    res["block_field"] = {
        "basis": f"block zone >= {D_PATCH} mm (Chebyshev in x-z) from the four BLOCK_BC_BOXES, peak_in = {len(sel)} boxes; "
                 "same mesh and loads as local_ball_study h 0.14",
        "window_pair": pair,
        "change_pct": chg,
        "converged": abs(chg) <= 5.0,
        "field_solve": row,
    }
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("done change", chg, flush=True)


if __name__ == "__main__":
    main()
