"""TRIG-14 tables from the study runs (docs/trigger_v3/nut_pivot_study.py). Prints markdown, writes a JSON summary.

    python docs/trigger_v3/nut_pivot_tables.py <runs.jsonl> <out.json>

Rules, read as written (brief section 3, decisions D5, D10, D11; nothing redefined here):
  capture   twin latch_capture
  R1        nut-sear contact >= 1.0 mm from a convex corner of either part (twin measure, latch and held window)
  R3        sear-trigger engagement 0.8..1.0 mm (twin measure: contact to the start of the release edge, at latch)
  R4        sear-trigger contact >= 0.3 mm from a convex corner, latch and held positions up to 50 % of the break (D10)
  R6        twin latch_hold_angle: -5..-2 deg at latch, never > 0 while held (D11)
  R7        break 2..4 deg, at nominal and at every tolerance case (brief section 3: every rule at every case; the
            ">= 1.5 at every tolerance case" floor is then implied). Same reading as TRIG-01 / TRIG-11
  R8        D5: 15..30 N at mu 0.15, >= 10 N at mu 0.05, <= 45 N at mu 0.30, on the twin's reported pull
            (peak_trigger_pull_N; since the TRIG-12 merge the largest pull of the governing models, not the legacy one)
  R12       twin latch_interference (0) and latch_push_angle
Every value is `simulated` (2D latch twin, rigid parts, Coulomb friction, quasi-static).
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

DESIGNS = ("asbuilt16", "asbuilt17", "legacy17", "v3a16", "v3b16", "v3c17")


def r7_ok(r):
    b = r["break_deg"]
    if b is None or not r["released"]:
        return False
    return 2.0 <= b <= 4.0          # "every rule must hold at nominal and at every tolerance case" (brief 3); >= 1.5 is implied


def r8_ok(r):
    p, mu = r["pull_N"], r["mu"]
    if p is None or p <= 0.0 or not r["break_deg"]:      # no held position: nothing to pull (twin latch_trigger_pull FAILs too)
        return False
    if mu == 0.15:
        return 15.0 <= p <= 30.0
    if mu == 0.05:
        return p >= 10.0
    return p <= 45.0


def status(r):
    ch = r["checks"]
    out = {
        "capture": bool(r["captured"]),
        "R1": (r["R1_window_mm"] is not None and r["R1_window_mm"] >= 1.0),
        "R3": (r["R3_mm"] is not None and 0.8 <= r["R3_mm"] <= 1.0),
        "R4": (r["R4_mm"] is not None and r["R4_mm"] >= 0.3),
        "R6": ch.get("latch_hold_angle", {}).get("status") == "PASS",
        "R7": r7_ok(r),
        "R8": r8_ok(r),
        "R12 interference": ch.get("latch_interference", {}).get("status") == "PASS",
        "R12 push": ch.get("latch_push_angle", {}).get("status") == "PASS",
    }
    return out


def fmt(v, n=3):
    if v is None:
        return "-"
    if isinstance(v, bool):
        return "yes" if v else "NO"
    if isinstance(v, float):
        return f"{v:.{n}f}"
    return str(v)


def load(path):
    rows = [json.loads(l) for l in open(path)]
    return [r for r in rows if "error" not in r]


def main(path, out):
    sys.stdout.reconfigure(newline=chr(10))      # the printed markdown is committed: LF on Windows too (CORE-29)
    rows = load(path)
    errs = [json.loads(l) for l in open(path) if '"error"' in l]
    base = [r for r in rows if r["step_div"] == 1.0 and not (r.get("kw") or {})]
    idx = {(r["design"], r["case"], r["mu"], r["F_req"]): r for r in base}
    cases = []
    for r in base:
        if r["case"] not in cases:
            cases.append(r["case"])
    summary = {"rows": [], "flips": [], "worse_of_pivots": [], "errors": [e.get("error") for e in errs]}

    print("## Main table (step 1, hold lattice 2^-6)\n")
    print("| design | case | mu | F N | captured | break deg | R3 mm | R4 mm | R1 mm | hold deg | pull N | string arm mm | N_ns N | N_st N | interf mm | push deg | failing |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for dsg in DESIGNS:
        for c in cases:
            for mu in (0.05, 0.15, 0.3):
                for F in (517.0, 600.0):
                    r = idx.get((dsg, c, mu, F))
                    if r is None:
                        continue
                    st = status(r)
                    fails = [k for k, v in st.items() if not v]
                    summary["rows"].append({"design": dsg, "case": c, "mu": mu, "F": F, "status": st,
                                            **{k: r[k] for k in ("captured", "released", "break_deg", "R3_mm", "R4_mm", "R1_window_mm",
                                                                 "hold_deg", "pull_N", "string_arm_mm", "N_ns", "N_st", "max_interf_mm",
                                                                 "interf_what", "min_push_deg")}})
                    print(f"| {dsg} | {c} | {mu} | {F:.0f} | {fmt(r['captured'])} | {fmt(r['break_deg'])} | {fmt(r['R3_mm'])} | "
                          f"{fmt(r['R4_mm'])} | {fmt(r['R1_window_mm'])} | {fmt(r['hold_deg'], 2)} | {fmt(r['pull_N'], 2)} | "
                          f"{fmt(r['string_arm_mm'])} | {fmt(r['N_ns'], 1)} | {fmt(r['N_st'], 1)} | {fmt(r['max_interf_mm'])} | "
                          f"{fmt(r['min_push_deg'], 1)} | {', '.join(fails) or 'none'} |")

    print("\n## Rules that change status between the two pivots (same outline in B)\n")
    print("| pair | case | mu | F N | rule | z 16 | z 17 | value z 16 | value z 17 |")
    print("|---|---|---|---|---|---|---|---|---|")
    val = {"capture": "captured", "R1": "R1_window_mm", "R3": "R3_mm", "R4": "R4_mm", "R6": "hold_deg", "R7": "break_deg",
           "R8": "pull_N", "R12 interference": "max_interf_mm", "R12 push": "min_push_deg"}
    for a, b in (("asbuilt16", "asbuilt17"), ("v3b16", "v3c17")):
        for c in cases:
            for mu in (0.05, 0.15, 0.3):
                for F in (517.0, 600.0):
                    ra, rb = idx.get((a, c, mu, F)), idx.get((b, c, mu, F))
                    if not ra or not rb:
                        continue
                    sa, sb = status(ra), status(rb)
                    for k in sa:
                        if sa[k] != sb[k]:
                            summary["flips"].append({"pair": f"{a}/{b}", "case": c, "mu": mu, "F": F, "rule": k,
                                                     "z16": sa[k], "z17": sb[k], "v16": ra[val[k]], "v17": rb[val[k]]})
                            print(f"| {a} / {b} | {c} | {mu} | {F:.0f} | {k} | {'PASS' if sa[k] else 'FAIL'} | "
                                  f"{'PASS' if sb[k] else 'FAIL'} | {fmt(ra[val[k]])} | {fmt(rb[val[k]])} |")

    print("\n## Worse of the two pivots, per rule (count of (case, mu, F) failing / run)\n")
    print("| design pair | rule | fails at z 16 | fails at z 17 | fails at the worse of the two | of |")
    print("|---|---|---|---|---|---|")
    for a, b in (("asbuilt16", "asbuilt17"), ("v3b16", "v3c17")):
        keys = [(c, mu, F) for c in cases for mu in (0.05, 0.15, 0.3) for F in (517.0, 600.0)
                if (a, c, mu, F) in idx and (b, c, mu, F) in idx]
        for k in val:
            fa = sum(not status(idx[(a,) + kk])[k] for kk in keys)
            fb = sum(not status(idx[(b,) + kk])[k] for kk in keys)
            fw = sum((not status(idx[(a,) + kk])[k]) or (not status(idx[(b,) + kk])[k]) for kk in keys)
            summary["worse_of_pivots"].append({"pair": f"{a}/{b}", "rule": k, "fail16": fa, "fail17": fb, "fail_worse": fw, "of": len(keys)})
            print(f"| {a} / {b} | {k} | {fa} | {fb} | {fw} | {len(keys)} |")

    print("\n## Fail counts per design (all cases, mu, loads)\n")
    print("| design | runs | " + " | ".join(val) + " |")
    print("|---|---|" + "---|" * len(val))
    for dsg in DESIGNS:
        rs = [r for r in base if r["design"] == dsg]
        if not rs:
            continue
        print(f"| {dsg} | {len(rs)} | " + " | ".join(str(sum(not status(r)[k] for r in rs)) for k in val) + " |")

    # item 2 of request TRIG-1796084562: latched nut-sear contact relative to the corners, patch edge, next to R3
    print("\n## Latched nut-sear contact against the corners (item 2), with R3\n")
    print("Corner distance = twin measure (convex turn >= 30 deg within 0.25 mm), latched frame. Patch half-width b: Hertz "
          "line contact, steel on steel E* 115 385 MPa (assumed), on the common width of the pair (as-built 6.80 mm, v3 6.6 mm); "
          "radius 1.5 mm (v3 nose dowel on the flat blade). As-built: the sear bears with a vertex (radius 0), b is not "
          "defined and the patch edge is the corner itself.\n")
    print("| design | case | mu | F N | contact B | nut corner mm | sear corner mm | N_ns N | b mm | patch edge to nearest corner mm | R3 mm | patch edge >= 1.0 (R1) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    summary["item2"] = []
    import math
    for dsg in DESIGNS:
        for c in cases:
            for mu in (0.05, 0.15, 0.3):
                for F in (517.0, 600.0):
                    r = idx.get((dsg, c, mu, F))
                    if r is None or not r.get("at_latch", {}).get("ns"):
                        continue
                    ns = r["at_latch"]["ns"]
                    nc, sc = ns.get("nut"), ns.get("sear")
                    v3 = dsg.startswith("v3")
                    width = 6.6 if v3 else 6.80
                    b = math.sqrt(4 * (r["N_ns"] / width) * 1.5 / (math.pi * 115385.0)) if v3 else 0.0
                    edge = min(nc, sc) - b
                    cb = r["latched_frame"]["contact_ns_B"]
                    summary["item2"].append({"design": dsg, "case": c, "mu": mu, "F": F, "contact_B": cb, "nut_corner": nc,
                                             "sear_corner": sc, "b": b, "edge": edge, "R3": r["R3_mm"]})
                    print(f"| {dsg} | {c} | {mu} | {F:.0f} | ({cb[0]:.3f}, {cb[1]:.3f}) | {nc:.3f} | {sc:.3f} | {r['N_ns']:.0f} | "
                          f"{b:.4f} | {edge:.3f} | {fmt(r['R3_mm'])} | {'PASS' if edge >= 1.0 else 'FAIL'} |")

    # step / lattice / chord / band independence
    print("\n## Step, lattice, chord and trigger-band independence (517 N unless the row says)\n")
    print("| design | case | mu | F | variant | break deg | R3 mm | R4 mm | R1 mm | hold deg | pull N | d break | d R3 | d R4 | d pull | same rule status |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    summary["independence"] = []
    for r in rows:
        kw = r.get("kw") or {}
        if r["step_div"] == 1.0 and not kw:
            continue
        ref = idx.get((r["design"], r["case"], r["mu"], r["F_req"]))
        if ref is None:
            continue
        var = (f"step /{r['step_div']:.0f}" if r["step_div"] != 1.0 else "") + " ".join(f"{k}={v}" for k, v in kw.items())
        d = lambda k: (None if (r[k] is None or ref[k] is None) else r[k] - ref[k])
        same = status(r) == status(ref)
        summary["independence"].append({"design": r["design"], "case": r["case"], "mu": r["mu"], "F": r["F_req"], "variant": var,
                                        "d_break": d("break_deg"), "d_R3": d("R3_mm"), "d_R4": d("R4_mm"), "d_pull": d("pull_N"),
                                        "same_status": same, "diff_rules": [k for k in status(r) if status(r)[k] != status(ref)[k]]})
        print(f"| {r['design']} | {r['case']} | {r['mu']} | {r['F_req']:.0f} | {var} | {fmt(r['break_deg'])} | {fmt(r['R3_mm'])} | "
              f"{fmt(r['R4_mm'])} | {fmt(r['R1_window_mm'])} | {fmt(r['hold_deg'], 2)} | {fmt(r['pull_N'], 2)} | "
              f"{fmt(d('break_deg'), 4)} | {fmt(d('R3_mm'), 4)} | {fmt(d('R4_mm'), 4)} | {fmt(d('pull_N'), 2)} | {fmt(same)} |")
    Path(out).write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8", newline="\n")
    if errs:
        print(f"\n{len(errs)} runs raised: " + "; ".join(sorted({e.get('error', '')[:120] for e in errs})))


if __name__ == "__main__":
    main(*sys.argv[1:])
