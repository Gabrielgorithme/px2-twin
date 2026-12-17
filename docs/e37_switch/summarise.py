"""E37-SWITCH: the twin runs (twin_runs.py, twin_dry.py raw outputs in scratch/e37/) -> docs/e37_switch/twin_runs.json.

Keeps the numbers the verdict table scales by: static / cocking forces, the 154 / 250 / 400 gr shot rows, the dry fire
at the build's EA 222.5 kN and at EA 270 / 300 kN, for E 35 / 37 / 40 GPa and tip assembly 61.43 g (the twin before
this task) / 73.08 g per side (BOW-CAD). All `simulated` (p2_sized: draw_force, carriage_statics, shot_energy,
shot_dynamics), on assumed inputs.

    python docs/e37_switch/summarise.py
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("twin_runs.json")


def main() -> dict:
    raw = {}
    for f in sorted(glob.glob(str(ROOT / "scratch" / "e37" / "runs2*.json"))):
        raw.update(json.loads(Path(f).read_text(encoding="utf-8")))
    dry = {}
    for f in sorted(glob.glob(str(ROOT / "scratch" / "e37" / "dry_*.json"))):
        dry.update(json.loads(Path(f).read_text(encoding="utf-8")))
    cases = {}
    for k, r in sorted(raw.items()):
        sd, cs, rs = r["sd"], r["cs"], r["cs_rear"]
        c = dict(E_GPa=r["E"], tip_assembly_g=r["tip"] or 61.428331,
                 latched_nut_N=r["latched"]["hook_N"], latched_Ts_N=r["latched"]["Ts_N"], latched_Tp_N=r["latched"]["Tp_N"],
                 full_draw_peak_str03_N=r["df_ref"]["peak_hook_N"], rear_stop_str03_N=r["rear_stop_ref_N"],
                 rear_stop_seat_N=r["rear_stop_seat_N"], stored_energy_J=r["df"]["stored_energy_J"],
                 E_shot_J=sd["E_shot_J"], limb_strain_full_pct=r["df"]["peak_strain_pct"],
                 hand_worst_N=cs["worst_hand_N"], rear_stop_C_N=rs["C_N"], rear_stop_N1_N=rs["N1_N"], shots={})
        for row in sd["rows"]:
            c["shots"][str(int(row["bolt_gr"]))] = {q: row[q] for q in ("v_bolt_mps", "v_bolt_fps", "KE_bolt_J", "efficiency",
                                                                       "Ts_peak_N", "Tp_peak_N", "axle_peak_N")}
        d = sd["dry_fire"]
        c["dry_fire_EA222.5"] = {q: d.get(q) for q in ("Ts_peak_N", "Tp_peak_N", "axle_peak_N", "cam_load_peak_N",
                                                      "clamp_peak_N")}
        for ea in ("270", "300"):
            dk = f"E{r['E']:g}_tip{r['tip'] or 'base'}_EA{ea}"
            if dk in dry:
                c[f"dry_fire_EA{ea}"] = {q: v for q, v in dry[dk].items() if not q.startswith("shot154")}
                c[f"shot154_EA{ea}"] = {q[8:]: v for q, v in dry[dk].items() if q.startswith("shot154")}
        cases[k] = c
    out = dict(task="E37-SWITCH", format="px2_e37_twin_runs", version=1,
               provenance="simulated: p2_sized (data/twin/builds/p2_sized.json) through px2_twin.twin.build's own calls "
                          "(draw_force on the seats and on STR-03's holders, carriage_statics, shot_energy, shot_dynamics "
                          "with the latched-x shim); E and tip_assembly_total changed, nothing else; inputs assumed",
               scripts=["docs/e37_switch/twin_runs.py", "docs/e37_switch/twin_dry.py"], cases=cases)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    o = main()
    print(sorted(o["cases"]))
