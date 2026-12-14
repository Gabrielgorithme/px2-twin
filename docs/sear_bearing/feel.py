"""SEAR-BEARING: break feel vs the roller's effective rolling friction mu_st (sear-trigger contact friction in the
latch twin). A roller turning on a journal of radius r_j with friction mu_j has mu_st ~ mu_j * r_j / R_roller
(R_roller 3.0). Ball bearing ~0.0005, today's needles 0.001-0.005 (TRIG-CHK1 band), plain bushings 0.017-0.075.
Same machinery and rules as docs/trigger_noblock/tshift.py (TRIG-CHK1 / TRIG-FIX, finger groove +-3.0 at s +0.25).

    python docs/sear_bearing/feel.py run | table   (8 true latch-twin runs, 4 workers, ~1 min each)"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_chk1", ROOT / "docs" / "trigger_fix"):
    sys.path.insert(0, str(q))
import trigfix as T  # noqa

OUT = ROOT / "audit_out" / "sear_bearing" / "feel.jsonl"   # raw rows (gitignored)
TABLE = Path(__file__).resolve().parent / "feel_table.json"
CASES = [(0.30, 600.0, ms) for ms in (0.0005, 0.017, 0.025, 0.033, 0.05, 0.075)] + \
        [(0.05, 517.0, ms) for ms in (0.0005, 0.017)]

if __name__ == "__main__":
    if sys.argv[1] == "run":
        T.run_parallel([(f"st{ms:.4f}", {"_mu_st": ms}, mu, F, False, "eye40") for mu, F, ms in CASES], OUT)
    elif sys.argv[1] == "table":
        T.GROOVE_S, T.GROOVE_HALF = 0.25, 3.0
        arms = T.finger_arms()
        rows = []
        for l in OUT.read_text().splitlines():
            r = json.loads(l)
            if "error" in r:
                print(r["case"], r["error"]); continue
            o = T.rules(r, arms)
            keep = {k: o[k] for k in ("capture", "release", "R1", "R3", "R4", "R6", "R7", "R8", "R12_push")}
            rows.append({"case": r["case"], "F_N": r["F_case"], "mu": r["mu"], "mu_st": r["mu_st"],
                         "R6_deg": keep["R6"][0], "R7_deg": round(keep["R7"][0], 3),
                         "R8_upper_N": keep["R8"][0]["upper_N"], "R8_lower_N": keep["R8"][0]["lower_N"],
                         "release": keep["release"][1], "fails": [k for k, v in keep.items() if not v[1]]})
            print(rows[-1])
        rows.sort(key=lambda x: (x["F_N"], x["mu_st"]))
        TABLE.write_text(json.dumps({"provenance": "simulated (2D latch twin, true runs); mu_st equivalence and "
                                     "finger band assumed", "rows": rows}, indent=1) + "\n", encoding="utf-8",
                         newline="\n")
