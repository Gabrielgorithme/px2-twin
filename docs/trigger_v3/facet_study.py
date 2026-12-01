"""TRIG-01, audit section D applied to the geometry: does the break depend on how finely the generator facets arcs?

The generator turns every arc into straight segments (QS = 24 quad segments, then simplify to SIMPLIFY_MM = 0.003 mm
chord tolerance). The pull statics read the contact normal from the facet in contact, so the normal turns in jumps
of several degrees as the sear rolls over a round. This study regenerates the parts with finer facets and reruns the
whole latch cycle, nothing else changed.

    python docs/trigger_v3/facet_study.py <out.json> [procs] [cases] [levels]

cases: comma list of case names from audit_out/review_runs (default "nominal").
levels: comma list of facet refinement factors k (QS * k, SIMPLIFY_MM / k), default "1,2,4,8".
"""
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(Path(__file__).resolve().parent))
MUS = (0.05, 0.15, 0.30)


def _run(job):
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
    import gate3_tolerance as G3
    G = G3.G
    case, dev, mu, k = job
    q0, s0 = G.QS, G.SIMPLIFY_MM
    G.QS, G.SIMPLIFY_MM = int(q0 * k), s0 / k
    G3._GEN.clear()
    t = time.time()
    try:
        r = G3.run_case(dev, mu, f"facet_{case}_{mu}_{k}".replace("[", "(").replace("]", ")"))
    finally:
        G.QS, G.SIMPLIFY_MM = q0, s0
        G3._GEN.clear()
    at = r.get("at_latch") or {}
    return {"case": case, "mu": mu, "facet_k": k, "QS": int(q0 * k), "simplify_mm": s0 / k,
            "captured": r["captured"], "released": r["released"], "break_deg": r["break_deg"],
            "R3_mm": (at.get("st") or {}).get("trigger"),
            "R4_mm": r["checks"].get("latch_corner_contact", {}).get("value"),
            "hold_deg": r["neutral_deg"], "pull_N": r["pull_N"], "N_ns": r["N_ns"], "N_st": r["N_st"],
            "checks": r["checks"], "s": round(time.time() - t, 1)}


def main(out, procs="4", cases="nominal", levels="1,2,4,8"):
    from convergence_study import _devs
    devs, _ = _devs()
    ks = [float(x) for x in levels.split(",")]
    jobs = [(c, devs[c], mu, k) for c in cases.split(",") for mu in MUS for k in ks]
    rows = []
    with mp.get_context("spawn").Pool(int(procs)) as pool:
        for row in pool.imap_unordered(_run, jobs):
            rows.append(row)
            print(json.dumps({k: v for k, v in row.items() if k != "checks"}), flush=True)
    rows.sort(key=lambda r: (r["case"], r["mu"], r["facet_k"]))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rows, indent=1))
    print("\ncase mu | break at k = " + " / ".join(map(str, ks)) + " | R4 | pull")
    for c in cases.split(","):
        for mu in MUS:
            g = [r for r in rows if r["case"] == c and r["mu"] == mu]
            print(f"{c} {mu} | " + " / ".join(f"{r['break_deg']:.4f}" for r in g) + " | "
                  + " / ".join(str(r["R4_mm"]) for r in g) + " | " + " / ".join(str(r["pull_N"]) for r in g))


if __name__ == "__main__":
    mp.freeze_support()
    main(*sys.argv[1:])
