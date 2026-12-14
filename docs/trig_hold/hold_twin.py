"""TRIG-HOLD: rest-stop setting for the most hold (R6 one-sided, <= -2 deg, Gabriel 12-14) within pull 15-45 N and
creep (R7 break) 2-4 deg, nominal and across TRIG-CHK1's d12 tolerance Monte Carlo.

Reuses docs/trigger_hw/hw_twin.py's per-case job unchanged (TRIG-NUT steel spec through TRIG-FIX's rules, stops
2.03 / 51.6 deg, rest stop = trigger outline turned about its pivot) and only adds, per case, one d12 tolerance
sample (docs/trigger_chk1/chk1.py sample(), the bands TRIG-FIX's and TRIG-CHK1's Monte Carlo use) merged into the
deviation dict that hw_twin._job hands to trigfix._worker.

Springs: TRIG-REVIEW-CHK's accepted bands. Trigger spring S1 18.6-19.6 N at L 24.66 = 134.4 N mm at rest (floor
cases) to 143.7 N mm at 3 deg (cap / self-opening cases); sear spring S2 45-55 N mm at latch = 36.5-44.7 closing.

    python docs/trig_hold/hold_twin.py run <set> [workers]  -> audit_out/trig_hold/<set>.jsonl
    python docs/trig_hold/hold_twin.py table                -> docs/trig_hold/hold_twin.json
Loads and angles: simulated; springs, stops and tolerance bands: design values (assumed); nothing measured.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for q in (ROOT, ROOT / "docs" / "trigger_hw", ROOT / "docs" / "trigger_chk1"):
    sys.path.insert(0, str(q))
RAW = ROOT / "audit_out" / "trig_hold"
OUT = HERE / "hold_twin.json"

# load cases: name -> (F, mu, mu_st, trigger spring N mm, sear spring closing N mm)
LOADS = {
    "d517_mu005": (517.0, 0.05, 0.001, 134.4, 44.7),   # pull floor (design), softest S1, stiffest S2
    "d517_mu030": (517.0, 0.30, 0.005, 143.7, 36.5),   # creep (design)
    "d600_mu005": (600.0, 0.05, 0.001, 134.4, 44.7),
    "d600_mu030": (600.0, 0.30, 0.005, 143.7, 36.5),   # pull cap 45 N, stiffest S1
    "r331_mu005": (331.0, 0.05, 0.001, 134.4, 44.7),   # real load, lightest pull
    "r331_mu030": (331.0, 0.30, 0.005, 143.7, 36.5),   # real load, self-opening (R6) and longest creep
    "r408_mu030": (408.0, 0.30, 0.005, 143.7, 36.5),
}
MC_SEED, MC_N = 1214, 40


def mc_devs(n=MC_N, seed=MC_SEED):
    import numpy as np
    import chk1
    rng = np.random.default_rng(seed)
    return [chk1.sample(rng, chk1.BANDS["d12"]) for _ in range(n)]


def case_name(load, rest, mc):
    return f"{load}_rest{rest:+.2f}" + (f"_mc{mc}" if mc is not None else "")


def _job(task):
    load, rest, mc = task
    import hw_twin
    import trigfix as T
    name = case_name(load, rest, mc)
    F, mu, mu_st, tsp, ssp = LOADS[load]
    if rest:
        hw_twin.REST[name] = rest
    hw_twin.RAW = RAW / "spec" / name      # one rotated-spec file per case: no two workers write the same file
    # "p<i>": only the pivot-position part (_piv) of d12 sample i. The full sample (int i) makes trigfix._spec_for
    # regenerate TRIG-FIX's own geometry from its parameters, which drops the TRIG-NUT steel spec and the rest
    # rotation (rows invalid: R3 2.8 mm, break identical at mu 0.05 and 0.30); _piv offsets apply to T.SPEC itself.
    if mc is None:
        extra = {}
    elif isinstance(mc, str):
        extra = {"_piv": mc_devs()[int(mc[1:])]["_piv"]}
    else:
        extra = mc_devs()[mc]
    orig = T._worker

    def worker(t):
        return orig((t[0], {**t[1], **extra}, *t[2:]))
    T._worker = worker
    row = hw_twin._job((name, F, mu, mu_st, 2.03, 51.6, tsp, ssp))
    row.update({"load": load, "rest": rest, "mc": mc})
    return row


def tasks_for(which):
    if which == "sens":            # nominal parts, rest sweep at every load
        return [(l, r, None) for r in (0.0, -0.25, -0.5, -0.75, -1.0) for l in LOADS]
    if which.startswith("mc"):     # mc:<rest>:<loads comma>:<n samples, first n of the seeded MC_N>
        _, rest, loads, n = which.split(":")
        return [(l, float(rest), i) for i in range(min(int(n), MC_N)) for l in loads.split(",")]
    if which.startswith("rest:"):  # rest:<rest> -> nominal parts, every load
        return [(l, float(which.split(":")[1]), None) for l in LOADS]
    if which.startswith("piv"):    # piv:<rest>:<loads comma>:<n>
        _, rest, loads, n = which.split(":")
        return [(l, float(rest), f"p{i}") for i in range(min(int(n), MC_N)) for l in loads.split(",")]
    if which.startswith("one"):    # one:<load>:<rest>
        _, l, r = which.split(":")
        return [(l, float(r), None)]
    raise SystemExit(which)


def run(which, workers="3"):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / "rows.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(l)["case"] for l in path.read_text(encoding="utf-8").splitlines() if l.strip()}
    todo = [t for t in tasks_for(which) if case_name(*t) not in done]
    print(f"{len(todo)} to run", flush=True)
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        for r in ex.map(_job, todo):
            with path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(r) + "\n")
            print(r["case"], r.get("s"), "s", flush=True)




def _held(r):
    """Least self-closing held trigger position within 50 % of break (+ = self-opening), from the twin's R6 note."""
    import re
    note = (((r.get("checks") or {}).get("latch_hold_angle")) or {}).get("note") or ""
    m = re.search(r"least self-closing while held \(<= 50% of break\) ([+-][0-9.]+) deg", note)
    return float(m.group(1)) if m else None


def _row_summary(r):
    rr = r.get("rules") or {}
    if not rr:
        return {"case": r["case"], "error": r.get("error") or r.get("rules_error") or "no rules"}
    r8 = rr["R8"][0]
    fails = sorted(k for k, x in rr.items() if x[-1] is False and k not in ("R8", "R9a_2.0mrad"))
    return {"case": r["case"], "load": r["load"], "rest": r["rest"], "mc": r["mc"], "F": r["F_case"], "mu": r["mu"],
            "captured": r.get("captured"), "released": r.get("released"),
            "R6_hold_deg": rr["R6"][0], "R6_ok": rr["R6"][1],
            "R6_status": ((r.get("checks") or {}).get("latch_hold_angle") or {}).get("status"),
            "R6_least_self_closing_held_deg": _held(r), "R7_break_deg": round(rr["R7"][0], 3),
            "R8_lower_N": r8["lower_N"], "R8_upper_N": r8["upper_N"], "R1_mm": round(rr["R1"][0], 4),
            "R3_mm": round(rr["R3"][0], 4), "R4_mm": round(rr["R4"][0], 4), "R12_push_deg": rr["R12_push"][0],
            "fails_TRIGFIX_rules": fails}


def table():
    rows = {}
    for l in (RAW / "rows.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            rows[r["case"]] = r
    # full-sample d12 rows (integer mc) are invalid on this spec (see _job) and are left out
    out = [_row_summary(r) for r in rows.values() if not isinstance(r.get("mc"), int)]
    out.sort(key=lambda o: (o.get("mc") is not None, -(o.get("rest") or 0), o.get("load", ""),
                            int(str(o.get("mc") or "p0")[1:])))
    OUT.write_text(json.dumps({"provenance": "simulated (2D latch twin, TRIG-NUT steel spec through TRIG-FIX rules, "
                                             "R6 one-sided); springs, stops, d12 tolerance bands: design values "
                                             "(assumed); nothing measured",
                               "loads": LOADS, "mc": {"bands": "chk1.BANDS['d12'] pivot part (_piv) only", "seed": MC_SEED},
                               "rows": out}, indent=1) + "\n", encoding="utf-8", newline="\n")
    for o in out:
        if "error" in o:
            print(o)
            continue
        print(f"{o['case']:28s} hold {o['R6_hold_deg']:6.2f} break {o['R7_break_deg']:5.2f} pull "
              f"{o['R8_lower_N']:6.2f}-{o['R8_upper_N']:6.2f} held {o['R6_least_self_closing_held_deg']} R1 {o['R1_mm']:.3f} R3 {o['R3_mm']:.3f} R4 {o['R4_mm']:.3f} "
              f"push {o['R12_push_deg']} fails {o['fails_TRIGFIX_rules']}")


if __name__ == "__main__":
    {"run": run, "table": table}[sys.argv[1]](*sys.argv[2:])
