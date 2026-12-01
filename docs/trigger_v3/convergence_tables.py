"""Markdown tables for docs/trigger_v3/convergence.md from the study outputs.

    python docs/trigger_v3/convergence_tables.py <kind>=<file.json> ...

kind: step, lattice, internal (outputs of convergence_study.py), facet (outputs of facet_study.py, several allowed),
fails (a convergence_study output: every check that FAILs at factor 1, with its value).
"""
import json
import sys

TITLES = {"step": "Solver step: preset (0.05 mm / 0.125 deg), half, quarter",
          "lattice": "Hold-test lattice: 2^-6, 2^-8, 2^-10 deg (preset steps)",
          "internal": "Every internal increment of the pull statics: x1, x1/2, x1/4 (preset steps)"}


def spread(v):
    v = [x for x in v if x is not None]
    return max(v) - min(v) if v else None


def conv_table(rows, title):
    print(f"\n### {title}\n")
    print("| case | mu | break deg (three levels) | spread deg | R3 mm | spread | R4 mm | spread | hold deg spread | pull N spread |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    keys = []
    for r in rows:
        if (r["case"], r["mu"]) not in keys:
            keys.append((r["case"], r["mu"]))
    worst = {"break_deg": 0.0, "R3_mm": 0.0, "R4_mm": 0.0, "hold_deg": 0.0, "pull_N": 0.0}
    for c, mu in keys:
        g = sorted((r for r in rows if r["case"] == c and r["mu"] == mu), key=lambda r: r["factor"])
        sp = {k: spread([r[k] for r in g]) for k in worst}
        for k in worst:
            worst[k] = max(worst[k], sp[k] or 0.0)
        print(f"| {c} | {mu} | " + " / ".join(f"{r['break_deg']:.6f}" for r in g) + f" | {sp['break_deg']:.6f} | "
              + f"{g[0]['R3_mm']:.3f} | {sp['R3_mm']:.1e} | {g[0]['R4_mm']} | {sp['R4_mm']:.3f} | {sp['hold_deg']:.3f} | {sp['pull_N']:.2f} |")
    print(f"\nLargest spread over {len(keys)} (case, mu): " + ", ".join(f"{k} {v:.6g}" for k, v in worst.items()))
    models = sorted({str(r.get("st_contact_model")) for r in rows})
    print(f"Sear-trigger contact model in these runs: {', '.join(models)}; poses that fell back to polygons: "
          f"{sum(r.get('st_fallback_poses') or 0 for r in rows)}.")
    models = sorted({str(r.get("ns_contact_model")) for r in rows})
    print(f"Nut-sear contact model in these runs: {', '.join(models)}; poses that fell back to polygons: "
          f"{sum(r.get('ns_fallback_poses') or 0 for r in rows)}.")


def fails_table(rows):
    print("\n### Checks that FAIL on this geometry (preset step; values, not fixed here)\n")
    print("| case | mu | break deg | R3 mm | R4 mm | pull N | failing checks (value) |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        if r["factor"] != 1:
            continue
        bad = [f"{k} ({v['value']})" for k, v in r["checks"].items() if v["status"] == "FAIL"]
        r7 = [] if r["break_deg"] is None or 2.0 <= r["break_deg"] <= 4.0 else [f"R7 break outside 2-4 deg ({r['break_deg']:.3f})"]
        r3 = [] if r["R3_mm"] is None or 0.8 <= r["R3_mm"] <= 1.0 else [f"R3 outside 0.8-1.0 mm ({r['R3_mm']:.3f})"]
        print(f"| {r['case']} | {r['mu']} | {r['break_deg']:.3f} | {r['R3_mm']:.3f} | {r['R4_mm']} | {r['pull_N']} | "
              + ("; ".join(bad + r7 + r3) or "none") + " |")


def facet_table(rows):
    print("\n### Facet resolution of the generated outlines (nominal): QS x k, SIMPLIFY_MM / k\n")
    print("| mu | k | break deg | R3 mm | R4 mm | hold deg | pull N | N_st N | R4 check |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda r: (r["mu"], r["facet_k"])):
        print(f"| {r['mu']} | {r['facet_k']:g} | {r['break_deg']:.4f} | {r['R3_mm']:.3f} | {r['R4_mm']} | {r['hold_deg']} | "
              f"{r['pull_N']} | {r['N_st']} | {r['checks'].get('latch_corner_contact', {}).get('status')} |")


def main(*args):
    facet = []
    for a in args:
        kind, _, path = a.partition("=")
        rows = json.load(open(path))
        if kind == "facet":
            facet += rows
        elif kind == "fails":
            fails_table(rows)
        else:
            conv_table(rows, TITLES[kind])
    if facet:
        facet_table(facet)


if __name__ == "__main__":
    main(*sys.argv[1:])
