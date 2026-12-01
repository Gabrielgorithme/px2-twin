"""TRIG-01, audit section D applied to the geometry: does the break depend on how finely the generator facets arcs?

The generator turns every arc into straight segments (QS = 24 quad segments, then simplify to SIMPLIFY_MM = 0.003 mm
chord tolerance). The pull statics read the contact normal from the facet in contact, so the normal turns in jumps
of several degrees as the sear rolls over a round. This study regenerates the parts with finer facets and reruns the
whole latch cycle, nothing else changed.

    python docs/trigger_v3/facet_study.py <out.json> [procs] [cases] [levels]

cases: comma list of case names from audit_out/review_runs (default "nominal"); "worst" = nominal plus the
       instances of the reviewer's worst-20 list (r14.jsonl), as in convergence_study.py.
levels: comma list of facet refinement factors k (QS * k, SIMPLIFY_MM / k), default "1,2,4,8". Since the TRIG-11
        rework the sim itself runs on the export at sim.EXPORT_FACET_K (8); the study sets that factor to k.
"""
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(Path(__file__).resolve().parent))
MUS = (0.05, 0.15, 0.30)


def at_latch_from_output(lc):
    """R1 / R3 inputs at latch (contact-to-convex-corner distances in the latched frame) on the outlines the sim ran
    on (its output fields), not on the spec file. gate3_tolerance.run_case measures them on the spec file's outlines
    (k = 1), which since the TRIG-11 rework is not the export the sim uses (sim.EXPORT_FACET_K)."""
    from types import SimpleNamespace

    from px2_twin.sims.latch_contact.sim import contact_corner_distances
    geom = {"nut_pivot_B": lc["nut_pivot_B"], "nut_poly": lc["nut_poly_rel_B"],
            "sear_pivot_B": lc["sear_pivot_B"], "sear_poly": lc["sear_poly_rel_B"],
            "trigger_pivot_B": lc["trigger_pivot_B"], "trigger_poly": lc["trigger_poly_rel_B"],
            "sear_vs_nut": lc.get("sear_vs_nut_rings_rel_B")}
    latched = [f for f in lc["frames"] if f["phase"] == "pull_away" and f["contact_ns_B"] is not None]
    return contact_corner_distances(SimpleNamespace(**latched[-1]), geom) if latched else {}


def r4_unrounded(lc):
    """The check's own R4 / R1 values (sim._worst_corner_contact over the latched frame and the D10 window, the
    same call the check makes) before the check rounds them to 0.001 mm, on the sim's own outlines and frames."""
    from px2_twin.sims.latch_contact import sim as S
    from px2_twin.sims.latch_contact.schema import LatchFrame
    geom = {"nut_pivot_B": lc["nut_pivot_B"], "nut_poly": lc["nut_poly_rel_B"],
            "sear_pivot_B": lc["sear_pivot_B"], "sear_poly": lc["sear_poly_rel_B"],
            "trigger_pivot_B": lc["trigger_pivot_B"], "trigger_poly": lc["trigger_poly_rel_B"],
            "sear_vs_nut": lc.get("sear_vs_nut_rings_rel_B")}
    frames = [LatchFrame(**f) for f in lc["frames"]]
    w = S._worst_corner_contact(frames, geom, lc["sear_break_deg"], S.R4_HELD_FRACTION)
    return {k: (w[k] or {}).get("dist_mm") for k in ("st", "ns")}


def _run(job):
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
    import gate3_tolerance as G3
    G = G3.G
    from px2_twin.sims.latch_contact import sim as S
    case, dev, mu, k = job
    q0, s0, k0 = G.QS, G.SIMPLIFY_MM, S.EXPORT_FACET_K
    # TRIG-11 rework: the sim runs on the generator's export at sim.EXPORT_FACET_K (the spec file is written at
    # k = 1); the level is that factor, absolute. Same outlines as the TRIG-01 / TRIG-11 #1 method (QS * k,
    # SIMPLIFY_MM / k in the generator).
    S.EXPORT_FACET_K = k
    G3._GEN.clear()
    t = time.time()
    cap = {}
    eng_run = G3.ENG.run

    def run(*a, **kw):                      # keep the sim output: run_case's row has no contact-model fields
        res = eng_run(*a, **kw)
        cap["lc"] = res.sims["latch_contact"]
        return res

    G3.ENG.run = run
    try:
        r = G3.run_case(dev, mu, f"facet_{case}_{mu}_{k}".replace("[", "(").replace("]", ")"))
    finally:
        G3.ENG.run = eng_run
        S.EXPORT_FACET_K = k0
        G3._GEN.clear()
    lc = cap.get("lc", {})
    at = at_latch_from_output(lc) if lc else {}
    w = r4_unrounded(lc) if lc else {}
    return {"case": case, "mu": mu, "facet_k": k, "QS": int(q0 * k), "simplify_mm": s0 / k,
            "captured": r["captured"], "released": r["released"], "break_deg": r["break_deg"],
            "export_facet_k": lc.get("export_facet_k"), "export_source": lc.get("export_source"),
            "R3_mm": (at.get("st") or {}).get("trigger"),
            "R1_mm": min((at.get("ns") or {"x": None}).values(), default=None),
            "st_contact_model": lc.get("st_contact_model"), "st_fallback_poses": lc.get("st_fallback_poses"),
            "ns_contact_model": lc.get("ns_contact_model"), "ns_fallback_poses": lc.get("ns_fallback_poses"),
            "R4_mm": r["checks"].get("latch_corner_contact", {}).get("value"),
            "R4_raw_mm": w.get("st"), "R1_window_raw_mm": w.get("ns"),
            "hold_deg": r["neutral_deg"], "pull_N": r["pull_N"], "N_ns": r["N_ns"], "N_st": r["N_st"],
            "checks": r["checks"], "s": round(time.time() - t, 1)}


def main(out, procs="4", cases="nominal", levels="1,2,4,8"):
    from convergence_study import _devs
    devs, worst = _devs()
    if cases == "worst":
        cases = ",".join(["nominal"] + worst)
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
