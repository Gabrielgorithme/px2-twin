"""SEAR-BEARING: full latch-twin rule check of the all-stock Ø7 tire (DIN 179 A 4 x 7 bush on today's 9 needles and
Ø2 axle). The generator keeps the latched contact point and the block unchanged and places the axle at
contact - d_t * 3.5, i.e. the axle moves 0.5 along the force line, away from the block (tail_dowel_d_mm 7.0); the
trigger clearance for the roller is regenerated (st_roller_clear). TRIG-CHK1 / TRIG-FIX machinery and rules,
finger groove +-3.0 at s +0.25 (as docs/trigger_noblock/tshift.py).

    python docs/sear_bearing/od7_latch.py run | table"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_chk1", ROOT / "docs" / "trigger_fix"):
    sys.path.insert(0, str(q))
import trigfix as T  # noqa

OUT = ROOT / "audit_out" / "sear_bearing" / "od7.jsonl"
TABLE = Path(__file__).resolve().parent / "od7_table.json"
CASES = [(0.30, 600.0, 0.005), (0.05, 517.0, 0.001), (0.05, 600.0, 0.001), (0.30, 517.0, 0.005)]

if __name__ == "__main__":
    if sys.argv[1] == "run":
        tasks = []
        for od in (6.0, 7.0):
            for mu, F, ms in CASES:
                dev = {"_mu_st": ms} if od == 6.0 else {"tail_dowel_d_mm": od, "_mu_st": ms}
                tasks.append((f"od{od:.0f}_st{ms:.3f}", dev, mu, F, False, "eye40"))
        T.run_parallel(tasks, OUT)
    elif sys.argv[1] == "table":
        T.GROOVE_S, T.GROOVE_HALF = 0.25, 3.0
        arms = T.finger_arms()
        rows = []
        for l in OUT.read_text().splitlines():
            r = json.loads(l)
            if "error" in r:
                print(r["case"], r["error"]); continue
            o = T.rules(r, arms)
            keep = {k: o[k] for k in o if isinstance(o[k], (list, tuple)) and len(o[k]) == 2}
            row = {"case": r["case"], "F_N": r["F_case"], "mu": r["mu"], "mu_st": r["mu_st"],
                   "R1": keep.get("R1", [None])[0], "R3_mm": keep.get("R3", [None])[0], "R4_mm": keep.get("R4", [None])[0],
                   "R6_deg": keep.get("R6", [None])[0], "R7_deg": keep.get("R7", [None])[0],
                   "R8_upper_N": keep["R8"][0]["upper_N"], "R8_lower_N": keep["R8"][0]["lower_N"],
                   "fails": [k for k, v in keep.items() if not v[1]]}
            rows.append(row)
            print(row)
        rows.sort(key=lambda x: (x["case"][:3], x["F_N"], x["mu"]))
        TABLE.write_text(json.dumps({"provenance": "simulated (2D latch twin, true runs); finger band and roller "
                                     "friction assumed", "rows": rows}, indent=1, default=str) + "\n",
                         encoding="utf-8", newline="\n")
