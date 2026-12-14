"""TRIG-REVIEW-CHK: latch twin reruns for the 12-14 trigger hardware review (findings 2 and 3).

Reuses docs/trigger_hw/hw_twin.py's per-case job unchanged (TRIG-NUT steel spec through TRIG-FIX's rules, stops 2.03 /
51.6 deg) and only adds cases:
  - the real latched string load 331 / 408 N (STR-03) at the floor (mu 0.05) and cap (mu 0.30) friction,
  - the ends of the accepted S1 trigger-spring band (HW-BUY: 130-225 N mm at rest; at 3 deg +1.5 % / +4.7 %),
  - the sear spring bent stiffer (45 N mm at latch -> 36.5 N mm closing on the sear, x0.812 lever as TRIG-HW),
  - the rest stop moved toward more engagement (-0.5 / -1.0 deg) at the real load.
    python docs/trig_review_chk/review_twin.py run [names] -> audit_out/trig_review_chk/twin.jsonl (3 workers)
    python docs/trig_review_chk/review_twin.py table       -> docs/trig_review_chk/review_twin.json
Loads and angles: simulated; springs and stops: design values (assumed); nothing measured.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
RAW = ROOT / "audit_out" / "trig_review_chk"
OUT = HERE / "review_twin.json"

# name: (F, mu, mu_st, trigger spring N mm, sear spring closing N mm, rest offset deg)
# trigger spring: 150.3 nominal at rest / 158.7 at 3 deg; band ends 130 (n 25.9, at rest) and 236 (n 17.5, 225 at rest
# + rate 3.89 N/mm x 7.226 mm x 3 deg -> +10.6) on the cap cases
C = {
    "real331_mu005": (331.0, 0.05, 0.001, 150.3, 28.1, 0.0),
    "real408_mu005": (408.0, 0.05, 0.001, 150.3, 28.1, 0.0),
    "real331_mu030": (331.0, 0.30, 0.005, 158.7, 28.1, 0.0),
    "real408_mu030": (408.0, 0.30, 0.005, 158.7, 28.1, 0.0),
    "real331_mu005_t130": (331.0, 0.05, 0.001, 130.0, 28.1, 0.0),
    "bench517_mu005_t130": (517.0, 0.05, 0.001, 130.0, 28.1, 0.0),
    "proof600_mu030_t236": (600.0, 0.30, 0.005, 236.0, 28.1, 0.0),
    "bench517_mu005_sear36.5": (517.0, 0.05, 0.001, 150.3, 36.5, 0.0),
    "proof600_mu030_sear36.5": (600.0, 0.30, 0.005, 158.7, 36.5, 0.0),
    "real331_mu005_rest-0.5": (331.0, 0.05, 0.001, 150.3, 28.1, -0.5),
    "real331_mu005_rest-1.0": (331.0, 0.05, 0.001, 150.3, 28.1, -1.0),
    "bench517_mu005_rest-0.5": (517.0, 0.05, 0.001, 150.3, 28.1, -0.5),
    "proof600_mu030_rest-0.5": (600.0, 0.30, 0.005, 158.7, 28.1, -0.5),
    # new S1/S2 acceptance (this task): softest S1 18.3 N at L 24.66 (x 7.226 = 132.2 N mm), S2 bent to 55 N mm at
    # latch (x 0.812 lever = 44.7 closing); stiffest S1 20.6 N (148.9 at rest, +1.4 % at 3 deg = 151.0)
    "bench517_mu005_t132_sear44.7": (517.0, 0.05, 0.001, 132.2, 44.7, 0.0),
    "proof600_mu030_t151_sear44.7": (600.0, 0.30, 0.005, 151.0, 44.7, 0.0),
    # the 132.2 floor case gave 14.98 N: accepted soft end raised to 18.6 N (134.4 N mm)
    "bench517_mu005_t134.4_sear44.7": (517.0, 0.05, 0.001, 134.4, 44.7, 0.0),
    "real331_mu030_rest-0.5": (331.0, 0.30, 0.005, 158.7, 28.1, -0.5),
    # audit round 1: the nominal-rest real-load cap case (158.7 / 28.1, the old stock S2) is self-opening while held
    # (+0.14 deg within 50 % of break). Rerun at the real load with the S1/S2 pair this task accepts: S1 soft end
    # 134.4 at rest (+1.5 % at 3 deg = 136.4) and stiff end 151.0 at 3 deg; S2 45-55 N mm at latch = 36.5-44.7 closing
    "real331_mu030_t136.4_sear36.5": (331.0, 0.30, 0.005, 136.4, 36.5, 0.0),
    "real331_mu030_t151_sear36.5": (331.0, 0.30, 0.005, 151.0, 36.5, 0.0),
    "real331_mu030_t136.4_sear44.7": (331.0, 0.30, 0.005, 136.4, 44.7, 0.0),
    "real331_mu030_t151_sear44.7": (331.0, 0.30, 0.005, 151.0, 44.7, 0.0),
    # the stiff S1 end self-opens (+0.01): S1 band narrowed to 18.6-19.6 N at L 24.66 (134.4-141.6 at rest,
    # +1.5 % at 3 deg = 143.7); and the alternative, a rest 0.2 deg heavier with the old stiff end
    "real331_mu030_t143.7_sear36.5": (331.0, 0.30, 0.005, 143.7, 36.5, 0.0),
    "real331_mu030_t143.7_sear44.7": (331.0, 0.30, 0.005, 143.7, 44.7, 0.0),
    "real331_mu030_t151_sear44.7_rest-0.2": (331.0, 0.30, 0.005, 151.0, 44.7, -0.2),
    "bench517_mu005_t134.4_sear44.7_rest-0.2": (517.0, 0.05, 0.001, 134.4, 44.7, -0.2),
}


def _job(name):
    import hw_twin
    F, mu, mu_st, tsp, ssp, rest = C[name]
    if rest:
        hw_twin.REST[name] = rest
    return hw_twin._job((name, F, mu, mu_st, 2.03, 51.6, tsp, ssp))


def run(names="", workers="3"):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    RAW.mkdir(parents=True, exist_ok=True)
    want = [n for n in names.split(",") if n] or list(C)
    path = RAW / "twin.jsonl"
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        for r in ex.map(_job, want):
            with path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(r) + "\n")
            print(r["case"], "done", flush=True)


def table():
    rows = {}
    for l in (RAW / "twin.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(l)
        rows[r["case"]] = r                     # last run of a case wins
    out = []
    for name in C:
        r = rows.get(name)
        if r is None:
            continue
        rr = r.get("rules") or {}
        v = lambda k: rr[k][0] if k in rr else None
        r8 = v("R8") or {}
        fails = [k for k, x in rr.items() if x[-1] is False and k != "R8"]
        if r8 and not (r8["lower_N"] >= 15.0 and r8["upper_N"] <= 45.0):
            fails.append("R8 15-45")
        F, mu, mu_st, tsp, ssp, rest = C[name]
        out.append({"case": name, "F_N": F, "mu": mu, "trigger_spring_Nmm": tsp, "sear_spring_closing_Nmm": ssp,
                    "rest_deg": rest, "captured": r.get("captured"), "released": r.get("released"),
                    "R1_mm": v("R1"), "R3_mm": v("R3"), "R4_mm": v("R4"), "R6_hold_deg": v("R6"),
                    "R7_break_deg": v("R7"), "R8_low_N": r8.get("lower_N"), "R8_high_N": r8.get("upper_N"),
                    "fails_TRIGFIX_rules": fails, "error": r.get("error") or r.get("rules_error")})
    OUT.write_text(json.dumps({"provenance": "simulated (2D latch twin via docs/trigger_hw/hw_twin.py _job); springs, "
                                             "stops and rest offsets are design values (assumed)", "rows": out},
                              indent=1) + "\n", encoding="utf-8", newline="\n")
    for o in out:
        print(f"| {o['case']} | {o['F_N']:.0f} | {o['mu']} | {o['trigger_spring_Nmm']} | {o['sear_spring_closing_Nmm']} "
              f"| {o['rest_deg']:+.1f} | {'yes' if o['captured'] else 'NO'} / {'yes' if o['released'] else 'NO'} "
              f"| {o['R1_mm']} | {o['R3_mm']} | {o['R6_hold_deg']} | {o['R7_break_deg']} "
              f"| {o['R8_low_N']}-{o['R8_high_N']} | {', '.join(o['fails_TRIGFIX_rules']) or 'none'} |")


if __name__ == "__main__":
    {"run": run, "table": table}[sys.argv[1]](*sys.argv[2:])
