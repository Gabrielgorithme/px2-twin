"""TRIG-STOPS2: TRIG-STOPS' latch twin rows (capture, release, R1-R12) rerun with the sear as the nut now sees it: the
TRIG-NUT steel spec with the tooth's centre-plate outline added to the sear's sear_vs_nut rings (the nut is 6.6 wide and
meets only the centre plate). TRIG-STOPS' session-4 cases (twin_rows.py CASES_S4: sear spring 43.4 / 56.0 N mm, nut
stop 42.0-43.7, sear close stop 0.8-3.2), hw_twin._job unchanged. The tooth adds no contact if the rows equal
docs/trig_stops/twin_rows_s4.json.
    python docs/trig_stops2/twin_rows2.py   -> docs/trig_stops2/twin_rows2.json   (3 workers, a few minutes)
Loads and angles simulated (2D latch twin); stop angles TRIG-STOPS' design values; nothing measured.
"""
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "docs" / "trigger_hw", ROOT / "docs" / "trig_stops"):
    sys.path.insert(0, str(p))
RAW = ROOT / "audit_out" / "trig_stops2" / "twin"


def spec_path():
    import tn_latch
    out = RAW / "spec_tooth.json"
    if out.exists():
        return out
    tooth = json.loads((HERE / "stops2.json").read_text(encoding="utf-8"))["tooth"]["centre"]["outline_B_latch_pose"]
    spec = copy.deepcopy(tn_latch.steel_spec())
    piv = spec["pivots_B"]["sear"]
    ring = [[x - piv[0], z - piv[1]] for x, z in tooth]
    spec["profiles_rel_B"]["sear_vs_nut"] = list(spec["profiles_rel_B"]["sear_vs_nut"]) + [ring]
    spec["trig_stops2"] = "centre-plate tooth added to sear_vs_nut (docs/trig_stops2/stops2.json tooth.centre)"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spec) + "\n", encoding="utf-8", newline="\n")
    return out


def _job(case):
    import hw_twin
    import tn_latch
    sp = spec_path()
    tn_latch.ensure_spec = lambda: sp
    hw_twin.RAW = RAW / case[0]
    return hw_twin._job(case)


def main():
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    import twin_rows as TR
    spec_path()
    with ProcessPoolExecutor(max_workers=3, mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        rows = list(ex.map(_job, TR.CASES_S4))
    out = [{k: r.get(k) for k in TR.KEYS} for r in rows]
    ref = {r["case"]: r for r in json.loads((ROOT / "docs" / "trig_stops" / "twin_rows_s4.json").read_text(encoding="utf-8"))["rows"]}
    cmp = {}
    for r in out:
        q = ref.get(r["case"], {})
        cmp[r["case"]] = {k: [r.get(k), q.get(k)] for k in ("captured", "released", "break_deg", "hold_deg", "R1_latch_mm",
                                                           "R3_mm", "R4_mm", "pull_N", "min_push_deg")}
        cmp[r["case"]]["rules_equal"] = r.get("rules") == q.get("rules")
    (HERE / "twin_rows2.json").write_text(json.dumps({"provenance": "simulated (2D latch twin, hw_twin._job) with the tooth in "
                                                      "the sear's sear_vs_nut rings; stop angles TRIG-STOPS design values (assumed)",
                                                      "rows": out, "vs_trig_stops_s4 [new, TRIG-STOPS]": cmp}, indent=1, default=str) + "\n",
                                          encoding="utf-8", newline="\n")
    for k, v in cmp.items():
        print(k, json.dumps(v)[:400], flush=True)


if __name__ == "__main__":
    main()
