"""FE-TRIG trigger dowel-bound results from the cached two densities (no new solve).

sub_trigger.main() ends with a third dowel pass (h_dowel 0.14 + 0.14 mm balls) that meshed at 183k nodes and 5.29 GB
in the previous run, over the 3 GB limit. It is not run: this script reads the cached coarse (h_dowel 0.30) and fine
(0.18) passes through tools/fe's cache (a cached case returns without solving) and writes the dowel-bound entries
of trigger_results.json. Separate file so the cached sub_trigger.py keys stay valid.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from docs.fe.trig import loads, sub_trigger  # noqa: E402

OUT = sub_trigger.OUT


def main():
    cfg = loads.CASES["600_mu030"]
    res = json.loads(OUT.read_text(encoding="utf-8"))
    passes = []
    for tag, name, h in (("coarse", "trig_600_dowel_c", 0.30), ("fine", "trig_600_dowel", 0.18)):
        case = sub_trigger.build_dowel_bound_case(name, cfg["N_st"], h_dowel=h)
        if not fe.is_cached(case):
            raise SystemExit(f"{name} is not cached: run docs/fe/trig/sub_trigger.py first (this script never solves)")
        r = fe.solve(case, where="winder", timeout_s=60.0)
        passes.append((tag, h, sub_trigger.extract_dowel_bound(r, cfg["N_st"])))
    (_, _, s2c), (_, _, s2f) = passes
    v2c = s2c["spots"]["cheek_ligament_vm"]["vm_MPa"]
    v2f = s2f["spots"]["cheek_ligament_vm"]["vm_MPa"]
    chg2 = 100.0 * (v2f - v2c) / v2f
    d_c = s2c["spots"]["dowel_vm"]["vm_MPa"]
    d_f = s2f["spots"]["dowel_vm"]["vm_MPa"]
    s2f["converged"] = abs(chg2) <= 5.0
    s2f["change_pct"] = round(chg2, 2)
    s2f["dowel_change_pct"] = round(100.0 * (d_f - d_c) / d_f, 2)
    s2f["convergence"] = (f"two-density (h_dowel 0.30 -> 0.18 mm): cheek ligament {v2c} -> {v2f} MPa ({chg2:+.2f} %); "
                          f"Ø1 dowel {d_c} -> {d_f} MPa ({s2f['dowel_change_pct']:+.2f} %)")
    s2f["peaks_by_pass"] = [{"pass": "coarse_h0.30", "vm": v2c, "nodes": s2c["n_nodes"]},
                            {"pass": "fine_h0.18", "vm": v2f, "nodes": s2f["n_nodes"]}]
    res["dowel_bound_600_mu030_coarse"] = s2c
    res["dowel_bound_600_mu030"] = s2f
    res["dowel_flat_corner_study"] = [
        {"density": tag, "h_dowel_mm": h, "n_nodes": s["n_nodes"], "mem_GB": s["mem_GB"],
         "corner": s["spots"]["cheek_flat_bottom_corner_vm"]} for tag, h, s in passes
    ]
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(s2f["convergence"])


if __name__ == "__main__":
    main()
