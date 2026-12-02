"""TRIG-20 tables for docs/trigger_v3/corner_measure.md, from a facet_study.py run in mode "true".

    python docs/trigger_v3/corner_measure_tables.py audit_out/trig20/facet_true_worst.json

1. Step independence: R1 / R3 / R4 on the true features at mechanics export k = 1 / 2 / 4 / 8 for every (case, mu),
   with the spread, and the break (the window edge) beside them.
2. Before / after at k = 1: the vertex measure as TRIG-11 merged it (sim.CORNER_EXPORT_K = 16) against the
   true-feature measure the check now reads, with each rule's status and the rows whose status changes.
All values simulated (2D latch twin, rigid parts, Coulomb friction, quasi-static, 517 N at the nut).
"""
import json
import sys

LIM = {"R1": (1.0, None), "R3": (0.8, 1.0), "R4": (0.3, None)}


def status(rule, v):
    lo, hi = LIM[rule]
    if v is None:
        return "-"
    return "PASS" if (v >= lo and (hi is None or v <= hi)) else "FAIL"


def main(path):
    rows = json.load(open(path))
    cases = []
    for r in rows:
        if (r["case"], r["mu"]) not in cases:
            cases.append((r["case"], r["mu"]))
    order = {"nominal": 0}
    cases.sort(key=lambda cm: (order.get(cm[0], 1), cm[0], cm[1]))
    ks = sorted({r["facet_k"] for r in rows})
    get = lambda c, m, k: next(r for r in rows if r["case"] == c and r["mu"] == m and r["facet_k"] == k)

    print("### 1. Step independence: true-feature R1 / R3 / R4 at mechanics export k = "
          + " / ".join(f"{k:g}" for k in ks) + "\n")
    print("| case | mu | break deg (each k) | R1 mm (each k) | R3 mm (each k) | R4 mm (each k) | spread R1 / R3 / R4 mm | measure |")
    print("|---|---|---|---|---|---|---|---|")
    worst = {"R1": 0.0, "R3": 0.0, "R4": 0.0, "brk": 0.0}
    fallback = 0
    for c, m in cases:
        g = [get(c, m, k) for k in ks]
        v = {"R1": [min(x["R1_mm"], x["R1_window_raw_mm"]) for x in g], "R3": [x["R3_mm"] for x in g],
             "R4": [x["R4_raw_mm"] for x in g]}
        sp = {q: max(v[q]) - min(v[q]) for q in v}
        bk = [x["break_deg"] for x in g]
        for q in sp:
            worst[q] = max(worst[q], sp[q])
        worst["brk"] = max(worst["brk"], max(bk) - min(bk))
        fallback += sum((x.get("st_fallback_poses") or 0) + (x.get("ns_fallback_poses") or 0) for x in g)
        meas = sorted({(x.get("measure_R1"), x.get("measure_R3_R4")) for x in g})
        print(f"| {c} | {m} | " + " / ".join(f"{b:.6f}" for b in bk) + " | "
              + " | ".join(" / ".join(f"{y:.6f}" for y in v[q]) for q in ("R1", "R3", "R4"))
              + f" | {sp['R1']:.1e} / {sp['R3']:.1e} / {sp['R4']:.1e} | "
              + ", ".join(f"{a}/{b}" for a, b in meas) + " |")
    print(f"\nLargest spread over {len(cases)} (case, mu): R1 {worst['R1']:.2e}, R3 {worst['R3']:.2e}, "
          f"R4 {worst['R4']:.2e} mm, break {worst['brk']:.2e} deg; polygon fallback poses (both contacts) {fallback}.\n")

    k1 = ks[0]
    print(f"### 2. Before / after at k = {k1:g}: vertex measure (TRIG-11, corner export k = 16) vs true features\n")
    print("| case | mu | R1 vertex / true mm | R3 vertex / true mm | R4 vertex / true mm (true - vertex) | "
          "R1 | R3 | R4 | change |")
    print("|---|---|---|---|---|---|---|---|---|")
    changes = []
    for c, m in cases:
        x = get(c, m, k1)
        vv = {"R1": min(x["R1_vertex_mm"], x["R1_window_vertex_mm"]), "R3": x["R3_vertex_mm"], "R4": x["R4_vertex_mm"]}
        tt = {"R1": min(x["R1_mm"], x["R1_window_raw_mm"]), "R3": x["R3_mm"], "R4": x["R4_raw_mm"]}
        st = {q: (status(q, vv[q]), status(q, tt[q])) for q in vv}
        ch = [f"{q} {a}->{b}" for q, (a, b) in st.items() if a != b]
        changes += [(c, m, s) for s in ch]
        print(f"| {c} | {m} | {vv['R1']:.4f} / {tt['R1']:.4f} | {vv['R3']:.4f} / {tt['R3']:.4f} | "
              f"{vv['R4']:.4f} / {tt['R4']:.4f} ({tt['R4'] - vv['R4']:+.4f}) | "
              + " | ".join(st[q][1] if st[q][0] == st[q][1] else f"**{st[q][0]}->{st[q][1]}**" for q in ("R1", "R3", "R4"))
              + f" | {', '.join(ch) if ch else '-'} |")
    d = [get(c, m, k1)["R4_raw_mm"] - get(c, m, k1)["R4_vertex_mm"] for c, m in cases]
    print(f"\nRows that change status: {len(changes)}" + (": " + "; ".join(f"{c} mu {m} {s}" for c, m, s in changes) if changes else "")
          + f". True minus vertex, R4: {min(d):+.4f} .. {max(d):+.4f} mm.")
    for mu in sorted({m for _, m in cases}):
        sub = [get(c, m, k1) for c, m in cases if m == mu]
        n = len(sub)
        pv = sum(status("R4", x["R4_vertex_mm"]) == "PASS" for x in sub)
        pt = sum(status("R4", x["R4_raw_mm"]) == "PASS" for x in sub)
        print(f"- mu {mu}: R4 PASS {pv}/{n} vertex, {pt}/{n} true")


if __name__ == "__main__":
    main(*sys.argv[1:])
