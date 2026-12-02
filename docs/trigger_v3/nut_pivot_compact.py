"""TRIG-14: the compact tables of nut_pivot.md sections 3, 4 and 6, generated from the study runs (no hand copy).

    python docs/trigger_v3/nut_pivot_compact.py <runs.jsonl> [<old_runs.jsonl>] > <out.md>

Reads the step-1, no-variant rows (as nut_pivot_tables.py does) and the rule statuses of nut_pivot_tables.status (rules
read as written there; nothing redefined). Prints:
  - the v3 nominal table side by side (v3a16, v3b16, v3c17) and the worst over nominal + the 7 instances;
  - fail counts per route and rule, and the ranges of the failing values;
  - the as-built rows (asbuilt16, asbuilt17, legacy17);
  - with <old_runs.jsonl>: the same nominal rows from the runs made before TRIG-12 was merged (legacy pull model and
    legacy force evaluator) next to the present ones: pull and latched forces only (break, R3, R4, hold and push are
    compared too and their largest difference printed).
Every value `simulated`.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nut_pivot_tables import status  # noqa: E402

MUS = (0.05, 0.15, 0.3)
LOADS = (517.0, 600.0)
V3 = ("v3a16", "v3b16", "v3c17")
NAMES = {"v3a16": "v3a16 (as committed)", "v3b16": "v3b16 (NutV2, z 16)", "v3c17": "v3c17 (NutV2, z 17)"}


def load(path):
    rows = [json.loads(l) for l in open(path)]
    rows = [r for r in rows if "error" not in r and r["step_div"] == 1.0 and not (r.get("kw") or {})]
    return {(r["design"], r["case"], r["mu"], r["F_req"]): r for r in rows}


def f(v, n):
    return "-" if v is None else f"{v:.{n}f}"


def main(path, old=None):
    sys.stdout.reconfigure(newline=chr(10))      # the printed markdown is committed: LF on Windows too (CORE-29)
    idx = load(path)
    cases = sorted({k[1] for k in idx if k[0] in V3}, key=lambda c: (c != "nominal", c))
    q = [("break deg (R7)", "break_deg", 3), ("R3 mm", "R3_mm", 3), ("R4 mm", "R4_mm", 3), ("hold deg (R6)", "hold_deg", 2),
         ("pull N (R8)", "pull_N", 2), ("string arm mm", "string_arm_mm", 3), ("N_ns N", "N_ns", 1), ("N_st N", "N_st", 1),
         ("push deg (R12, preset step)", "min_push_deg", 1), ("R1 mm", "R1_window_mm", 3)]
    print("### Nominal, side by side\n")
    print("| quantity | mu | F | " + " | ".join(NAMES[d] for d in V3) + " |")
    print("|---|---|---|---|---|---|")
    for lab, k, n in q:
        for mu in MUS:
            for F in LOADS:
                print(f"| {lab} | {mu} | {F:.0f} | " + " | ".join(f(idx.get((d, 'nominal', mu, F), {}).get(k), n) for d in V3) + " |")

    print("\n### Worst over nominal and the 7 instances\n")
    print("| quantity | mu | F | " + " | ".join(V3) + " |")
    print("|---|---|---|---|---|---|")
    w = [("break max deg", "break_deg", max, 3), ("break min deg", "break_deg", min, 3), ("R4 min mm", "R4_mm", min, 3),
         ("R3 min mm", "R3_mm", min, 3), ("pull max N", "pull_N", max, 2), ("pull min N", "pull_N", min, 2),
         ("N_ns max N", "N_ns", max, 1), ("N_st max N", "N_st", max, 1), ("push min deg", "min_push_deg", min, 1),
         ("hold max deg", "hold_deg", max, 2)]
    for lab, k, fn, n in w:
        for mu in MUS:
            for F in LOADS:
                vals = []
                for d in V3:
                    xs = [idx[(d, c, mu, F)][k] for c in cases if (d, c, mu, F) in idx and idx[(d, c, mu, F)][k] is not None]
                    vals.append(f(fn(xs), n) if xs else "-")
                print(f"| {lab} | {mu} | {F:.0f} | " + " | ".join(vals) + " |")

    print("\n### Fail counts per route (nominal + 7 instances x 3 mu x 2 loads), with the failing values\n")
    val = {"capture": "captured", "R1": "R1_window_mm", "R3": "R3_mm", "R4": "R4_mm", "R6": "hold_deg", "R7": "break_deg",
           "R8": "pull_N", "R12 interference": "max_interf_mm", "R12 push": "min_push_deg"}
    print("| route | runs | rule | fails | where (mu, F: count) | failing values |")
    print("|---|---|---|---|---|---|")
    for d in V3 + ("asbuilt16", "asbuilt17", "legacy17"):
        rs = [r for k, r in idx.items() if k[0] == d]
        for rule, k in val.items():
            bad = [r for r in rs if not status(r)[rule]]
            if not bad:
                continue
            where = defaultdict(int)
            for r in bad:
                where[(r["mu"], int(r["F_req"]))] += 1
            vs = [r[k] for r in bad if isinstance(r[k], (int, float)) and not isinstance(r[k], bool)]
            rng = f"{min(vs):.3f} to {max(vs):.3f}" if vs else "-"
            print(f"| {d} | {len(rs)} | {rule} | {len(bad)} | " + ", ".join(f"{m} {F}: {n}" for (m, F), n in sorted(where.items()))
                  + f" | {rng} |")

    print("\n### As-built and legacy rows (nominal)\n")
    print("| design | mu | F | captured | break deg | hold deg | pull N | N_ns N | N_st N | string arm mm | interf mm (what) | push deg |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for d in ("asbuilt16", "asbuilt17", "legacy17"):
        for mu in MUS:
            for F in LOADS:
                r = idx.get((d, "nominal", mu, F))
                if r is None:
                    continue
                print(f"| {d} | {mu} | {F:.0f} | {'yes' if r['captured'] else 'NO'} | {f(r['break_deg'], 3)} | {f(r['hold_deg'], 2)} | "
                      f"{f(r['pull_N'], 2)} | {f(r['N_ns'], 1)} | {f(r['N_st'], 1)} | {f(r['string_arm_mm'], 3)} | "
                      f"{f(r['max_interf_mm'], 3)} ({r['interf_what']}) | {f(r['min_push_deg'], 2)} |")

    # section 8 summary: largest change against the step-1 reference per (design, variant kind), and status changes
    allrows = [json.loads(l) for l in open(path)]
    allrows = [r for r in allrows if "error" not in r and (r["step_div"] != 1.0 or (r.get("kw") or {}))]
    grp = defaultdict(lambda: {"n": 0, "break_deg": 0.0, "R3_mm": 0.0, "R4_mm": 0.0, "pull_N": 0.0, "hold_deg": 0.0,
                               "N_ns": 0.0, "N_st": 0.0, "flips": []})
    for r in allrows:
        ref = idx.get((r["design"], r["case"], r["mu"], r["F_req"]))
        if ref is None:
            continue
        kw = r.get("kw") or {}
        kind = (f"step /{r['step_div']:.0f}" if r["step_div"] != 1.0 else "") + \
            " ".join(f"{k}" if k == "nut_shift" else f"{k}={v}" for k, v in sorted(kw.items()))
        g = grp[(r["design"], kind)]
        g["n"] += 1
        for k in ("break_deg", "R3_mm", "R4_mm", "pull_N", "hold_deg", "N_ns", "N_st"):
            if r[k] is not None and ref[k] is not None:
                g[k] = max(g[k], abs(r[k] - ref[k]))
        sr, s0 = status(r), status(ref)
        g["flips"] += [f"{r['case']} mu {r['mu']} {int(r['F_req'])}: {k}" for k in sr if sr[k] != s0[k]]
    print("\n### Independence against the step-1 reference (largest absolute change; status changes listed)\n")
    print("| design | variant | runs | break deg | R3 mm | R4 mm | hold deg | pull N | N_ns N | N_st N | status changes |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for (d, kind), g in sorted(grp.items()):
        print(f"| {d} | {kind} | {g['n']} | {g['break_deg']:.5f} | {g['R3_mm']:.5f} | {g['R4_mm']:.5f} | {g['hold_deg']:.2f} | "
              f"{g['pull_N']:.2f} | {g['N_ns']:.1f} | {g['N_st']:.1f} | {'; '.join(g['flips']) or 'none'} |")

    if old:
        o = load(old)
        print("\n### Before and after the TRIG-12 merge (same runs, step 1): pull and latched forces\n")
        print("Before: legacy pull and legacy force evaluator (runs of 2026-12-01). After: the merged simulator "
              "(`peak_trigger_pull_N` = governing model, `latched_N_*` = force envelope) and, since 2026-12-02, "
              "TRIG-20's true-feature corner measure, which moves R1, R3 and R4 only. The before rows are read from "
              "`nut_pivot_tables.json` at fab21ec8 (the run file was on Winder).\n")
        print("| design | case | mu | F | pull before | pull after | N_ns before | N_ns after | N_st before | N_st after | R8 before | R8 after |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|")
        dmax = defaultdict(float)
        for key, r in sorted(idx.items()):
            if key not in o:
                continue
            ro = o[key]
            for k in ("break_deg", "R3_mm", "R4_mm", "hold_deg", "min_push_deg", "R1_window_mm"):
                if r[k] is not None and ro[k] is not None:
                    dmax[k] = max(dmax[k], abs(r[k] - ro[k]))
            if key[1] != "nominal":
                continue
            # rows rebuilt from a committed nut_pivot_tables.json carry the status computed when it was written
            sb = ro["status"]["R8"] if "status" in ro and "checks" not in ro else status(ro)["R8"]
            sa = status(r)["R8"]
            print(f"| {key[0]} | {key[1]} | {key[2]} | {key[3]:.0f} | {f(ro['pull_N'], 2)} | {f(r['pull_N'], 2)} | {f(ro['N_ns'], 1)} | "
                  f"{f(r['N_ns'], 1)} | {f(ro['N_st'], 1)} | {f(r['N_st'], 1)} | {'PASS' if sb else 'FAIL'} | {'PASS' if sa else 'FAIL'} |")
        print("\nLargest difference before/after over every common step-1 run: " +
              ", ".join(f"{k} {v:.2e}" for k, v in dmax.items()) + f" ({len([k for k in idx if k in o])} runs).")


if __name__ == "__main__":
    main(*sys.argv[1:])
