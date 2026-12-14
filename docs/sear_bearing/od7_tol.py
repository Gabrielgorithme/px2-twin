"""SEAR-BEARING: R7 (sear break angle, 2-4 deg) under tolerances for the Ø7 tire. TRIG-CHK1's one-at-a-time corner
cases of the wide band (chk1.corner_cases), at the R7-worst load case 517 N mu 0.30 mu_st 0.005, for today's Ø6 and the Ø7 tire
(axle moved 0.5 along the force line, tail_dowel_d_mm 7.0). Only the faces, the pivots and the tail dowel seat are
run (20 corners): TRIG-CHK1 found outline offsets (R7 <= 0.05 deg) and dowel seats (<= 0.06 deg) negligible, and the
runs take ~3 min each on the shared PC; the two dropped families are added to the stack at those bounds
(scaled to the wide band). The stack is also given scaled to D12, the process band (pivots, seats, offsets).
Worst case = nominal + sum of the per-term increases (linear stack, conservative); RSS beside it.

    python docs/sear_bearing/od7_tol.py run | table"""
import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_chk1", ROOT / "docs" / "trigger_fix"):
    sys.path.insert(0, str(q))
import trigfix as T  # noqa
import chk1  # noqa

OUT = ROOT / "audit_out" / "sear_bearing" / "od7_tol.jsonl"
TABLE = Path(__file__).resolve().parent / "od7_tol_table.json"
MU, F, MS = 0.30, 517.0, 0.005

if __name__ == "__main__":
    corners = chk1.corner_cases(chk1.BANDS["wide"])
    if sys.argv[1] == "run":
        tasks = []
        keep = ("tol_ns_face", "tol_st_face", "tol_tail_dowel", "pivot_")
        for od in (6.0, 7.0):
            for name, dev in corners:
                if not name.startswith(keep):
                    continue
                d = {**dev, "_mu_st": MS}
                if od == 7.0:
                    d["tail_dowel_d_mm"] = 7.0
                tasks.append((f"od{od:.0f}_{name}", d, MU, F, False, "eye40"))
        T.run_parallel(tasks, OUT)
    elif sys.argv[1] == "table":
        T.GROOVE_S, T.GROOVE_HALF = 0.25, 3.0
        arms = T.finger_arms()
        nominal = {"od6": 3.3017578125, "od7": 3.6123046875}   # docs/sear_bearing/od7_table.json, same case
        r7 = {}
        fails = []
        for l in OUT.read_text().splitlines():
            r = json.loads(l)
            if "error" in r:
                print(r["case"], r["error"]); continue
            o = T.rules(r, arms)
            od, name = r["case"].split("_", 1)
            r7[(od, name)] = o["R7"][0]
            f = [k for k, v in o.items() if isinstance(v, (list, tuple)) and len(v) == 2 and v[1] is False]
            if [k for k in f if not k.startswith("R9a")]:
                fails.append((r["case"], f))
        out = {"provenance": "simulated (2D latch twin, true runs, TRIG-CHK1 wide-band corners); stack assumed linear",
               "case": {"mu": MU, "F_N": F, "mu_st": MS}, "nominal_R7_deg": nominal, "fails_other_than_R9a": fails}
        for od in ("od6", "od7"):
            rows = {n: v for (o, n), v in r7.items() if o == od and v is not None}
            # per tolerance term (the +/- pair of one corner key): the larger increase over nominal
            terms = {}
            for n, v in rows.items():
                key = n.rsplit("+", 1)[0].rsplit("-", 1)[0]
                terms[key] = max(terms.get(key, 0.0), v - nominal[od])
            up = {k: round(v, 4) for k, v in terms.items() if v > 0 and not k.startswith("tol_nose_dowel")}
            # families not run: TRIG-CHK1's bounds at D12 (outline offsets +-0.02 -> R7 <= 0.05, dowel seats +-0.02
            # -> <= 0.06), scaled linearly to the wide band (+-0.05, +-0.03)
            up["offsets (TRIG-CHK1 bound, not run)"] = round(0.05 * 0.05 / 0.02, 4)
            up["nose dowel seat (TRIG-CHK1 bound, not run)"] = round(0.06 * 0.03 / 0.02, 4)
            # D12 (the process band, docs/trigger_v2/00_constraints.md): same faces, pivots 0.048 / 0.088, dowel
            # seats 0.02 / 0.03, offsets 0.02 / 0.05 of the wide corners; linear response assumed
            sc = lambda k: (0.048 / 0.088 if k.startswith("pivot_") else 0.02 / 0.03 if "dowel" in k
                            else 0.02 / 0.05 if k.startswith("offsets") else 1.0)
            d12 = {k: round(v * sc(k), 4) for k, v in up.items()}
            out[od] = {"n_runs": len(rows), "R7_min": round(min(rows.values()), 3), "R7_max": round(max(rows.values()), 3),
                       "term_increase_wide_deg": up,
                       "worst_linear_wide_deg": round(nominal[od] + sum(up.values()), 3),
                       "worst_rss_wide_deg": round(nominal[od] + math.sqrt(sum(v * v for v in up.values())), 3),
                       "term_increase_d12_deg": d12,
                       "worst_linear_d12_deg": round(nominal[od] + sum(d12.values()), 3),
                       "worst_rss_d12_deg": round(nominal[od] + math.sqrt(sum(v * v for v in d12.values())), 3)}
            print(od, {k: v for k, v in out[od].items() if not k.startswith("term")})
        print("fails:", fails)
        TABLE.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
