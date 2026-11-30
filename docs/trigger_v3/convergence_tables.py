"""Markdown tables for docs/trigger_v3/convergence.md from the study outputs.

    python docs/trigger_v3/convergence_tables.py <conv_step.json> <conv_internal.json> <facet.json> [facet_k16.json]
"""
import json
import sys


def spread(v):
    v = [x for x in v if x is not None]
    return max(v) - min(v) if v else None


def conv_table(rows, title):
    print(f"\n### {title}\n")
    print("| case | mu | break deg (1 / 1/2 / 1/4) | spread deg | R3 mm | spread | R4 mm | spread | hold deg spread | pull N spread |")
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


def main(step, internal, facet, k16=None):
    conv_table(json.load(open(step)), "Solver step: preset (0.05 mm / 0.125 deg), half, quarter")
    conv_table(json.load(open(internal)), "Internal increments of the pull statics: x1, x1/2, x1/4 (preset steps)")
    rows = json.load(open(facet)) + (json.load(open(k16)) if k16 else [])
    print("\n### Facet resolution of the generated outlines (nominal): QS x k, SIMPLIFY_MM / k\n")
    print("| mu | k | break deg | R3 mm | R4 mm | hold deg | pull N | N_st N | R4 check |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda r: (r["mu"], r["facet_k"])):
        print(f"| {r['mu']} | {r['facet_k']:g} | {r['break_deg']:.4f} | {r['R3_mm']:.3f} | {r['R4_mm']} | {r['hold_deg']} | "
              f"{r['pull_N']} | {r['N_st']} | {r['checks'].get('latch_corner_contact', {}).get('status')} |")


if __name__ == "__main__":
    main(*sys.argv[1:])
