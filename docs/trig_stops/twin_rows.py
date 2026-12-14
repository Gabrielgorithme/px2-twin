"""TRIG-STOPS session 2: latch twin rows (capture, release, R1-R8) at the recommended stops' static angles, with
TRIG-HW's runner (docs/trigger_hw/hw_twin.py _job: TRIG-NUT steel nut through TRIG-FIX's rules, springs as TRIG-HW).

  nut open stop  42.85 deg (TPU sleeve OD 6.5 at B(-192.0, 22.4), first contact), band 42.0-43.7 (hole +-0.05 mm and
                 sleeve OD +-0.1 mm: about +-0.4 deg each, rounded out)
  sear close     2.0 deg nominal (the trimmed lobe meets the OD 6.0 sleeve at +2.0), band 0.8-3.2 (sleeve OD +-0.1 mm
                 at an oblique contact: about +-1.2 deg)
Compared with TRIG-HW's final rows (nut 51.6, sear 2.03) in docs/trigger_hw/hw_twin.json.
    python docs/trig_stops/twin_rows.py   -> docs/trig_stops/twin_rows.json   (3 workers)
Loads, angles: simulated (2D latch twin); stop angles: this task's design values; nothing measured.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
import hw_twin as HT  # noqa: E402

# (name, F, mu, mu_st, sear_max, nut_thmax, trigger_spring, sear_spring) as hw_twin.CASES
CASES = [
    ("ts_600_mu030_nut42.85", 600.0, 0.30, 0.005, 2.0, 42.85, 158.7, 28.1),
    ("ts_517_mu005_nut42.85", 517.0, 0.05, 0.001, 2.0, 42.85, 150.3, 28.1),
    ("ts_600_mu030_nut42.0_sear0.8", 600.0, 0.30, 0.005, 0.8, 42.0, 158.7, 28.1),
    ("ts_517_mu005_nut43.7_sear3.2", 517.0, 0.05, 0.001, 3.2, 43.7, 150.3, 28.1),
]
KEYS = ("case", "F_case", "mu", "mu_st", "patch", "captured", "released", "break_deg", "hold_deg", "N_ns", "N_st",
        "max_interf_mm", "min_push_deg", "R1_latch_mm", "R3_mm", "R4_mm", "pull_N", "error", "rules_error", "rules")


def main():
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    with ProcessPoolExecutor(max_workers=3, mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        rows = list(ex.map(HT._job, CASES))
    out = [{k: r.get(k) for k in KEYS} for r in rows]
    ref = json.loads((ROOT / "docs" / "trigger_hw" / "hw_twin.json").read_text(encoding="utf-8"))["rows"]
    base = [{k: r.get(k) for k in KEYS} for r in ref if r["case"] in ("final_600_mu030", "final_517_mu005")]
    (HERE / "twin_rows.json").write_text(json.dumps({"provenance": "simulated (2D latch twin, hw_twin._job); stop "
                                                     "angles TRIG-STOPS design values (assumed)", "rows": out,
                                                     "trig_hw_final_rows": base}, indent=1, default=str) + "\n",
                                         encoding="utf-8", newline="\n")
    for r in out + base:
        print(json.dumps({k: r.get(k) for k in KEYS if k != "rules"})[:500], flush=True)
        print("   rules:", json.dumps(r.get("rules"))[:700], flush=True)


if __name__ == "__main__":
    main()
