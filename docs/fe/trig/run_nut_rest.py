"""Complete the remaining FE-TRIG Sub-model (a1) cases using HXT (algo3d=10) without invalidating cached solves."""

from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from docs.fe.trig import loads, sub_nut  # noqa: E402

OUT = Path(__file__).resolve().parent / "nut_results.json"


def save(res: dict) -> None:
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    res = json.loads(OUT.read_text(encoding="utf-8"))
    res.setdefault("cases", {})
    res.setdefault("sensitivity", {})

    # 1. 517_mu015 latched
    if "517_mu015" not in res["cases"]:
        cfg = loads.CASES["517_mu015"]
        c = {**sub_nut.build_case("nut_517_mu015", cfg["F"], cfg["mu"], h_riser=0.26), "algo3d": 10}
        r = fe.solve(c, where="winder", timeout_s=1800.0)
        res["cases"]["517_mu015"] = sub_nut.extract_spots(r, cfg["F"])
        save(res)
        gc.collect()

    # 2. Sensitivities first (two cached, one linear-like single pass)
    if "pin_contact_600_mu030" not in res["sensitivity"]:
        res["sensitivity"]["pin_contact_600_mu030"] = sub_nut.extract_spots(fe.load("e311fc1757d20611"), 600.0)
        save(res)

    if "zeroslip_600_mu030" not in res["sensitivity"]:
        res["sensitivity"]["zeroslip_600_mu030"] = sub_nut.extract_spots(fe.load("26ac47cd6d1f7d6a"), 600.0)
        save(res)

    if "pin_y40_600_mu030" not in res["sensitivity"]:
        rs = fe.solve(
            {**sub_nut.build_case("nut_600_mu030_pin_y40", 600.0, 0.30, plate_y0=4.0, h_riser=0.26), "algo3d": 10},
            where="winder", timeout_s=1800.0,
        )
        res["sensitivity"]["pin_y40_600_mu030"] = sub_nut.extract_spots(rs, 600.0)
        save(res)
        gc.collect()

    # 3. Pull-away near-break pose (s_shift = 0.90 mm, leaving ~0.45 mm of the 1.345 mm engagement) two-density check
    if "600_mu030_pullaway" not in res["cases"]:
        r_pc = fe.solve(
            sub_nut.build_case("nut_600_mu030_pullaway_c", 600.0, 0.30, h_riser=0.50, s_shift=0.90),
            where="winder", timeout_s=3600.0,
        )
        spc = sub_nut.extract_spots(r_pc, 600.0)
        gc.collect()
        r_pf = fe.solve(
            sub_nut.build_case("nut_600_mu030_pullaway", 600.0, 0.30, h_riser=0.26, s_shift=0.90),
            where="winder", timeout_s=3600.0,
        )
        spf = sub_nut.extract_spots(r_pf, 600.0)
        gc.collect()
        ps1_c, ps1_f = spc["spots"]["riser_R1_0"]["s1_MPa"], spf["spots"]["riser_R1_0"]["s1_MPa"]
        pvm_c, pvm_f = spc["spots"]["riser_R1_0"]["vm_MPa"], spf["spots"]["riser_R1_0"]["vm_MPa"]
        pchg_s1 = 100.0 * (ps1_f - ps1_c) / ps1_f
        pchg_vm = 100.0 * (pvm_f - pvm_c) / pvm_f
        pn_c, pn_f = spc["N_ns_fe_N"], spf["N_ns_fe_N"]
        pchg_vm_norm = 100.0 * ((pvm_f / pn_f) - (pvm_c / pn_c)) / (pvm_f / pn_f)
        spf["converged"] = abs(pchg_s1) <= 5.0
        spf["change_pct"] = round(pchg_s1, 2)
        spf["change_vm_pct"] = round(pchg_vm, 2)
        spf["change_vm_norm_pct"] = round(pchg_vm_norm, 2)
        spf["convergence"] = (
            f"two-density smooth fields (h_riser 0.50 -> 0.26 mm): "
            f"s1 {ps1_c} -> {ps1_f} MPa ({pchg_s1:+.1f} %), "
            f"vm {pvm_c} -> {pvm_f} MPa ({pchg_vm:+.1f} % raw, {pchg_vm_norm:+.1f} % per N_ns)"
        )
        spf["peaks_by_pass"] = [
            {"pass": "coarse_h0.50", "s1": ps1_c, "vm": pvm_c, "N_ns_N": pn_c, "nodes": spc["n_nodes"]},
            {"pass": "fine_h0.26", "s1": ps1_f, "vm": pvm_f, "N_ns_N": pn_f, "nodes": spf["n_nodes"]},
        ]
        res["cases"]["600_mu030_pullaway_coarse"] = spc
        res["cases"]["600_mu030_pullaway"] = spf
        save(res)

    save(res)
    print("Updated", OUT)


if __name__ == "__main__":
    main()
