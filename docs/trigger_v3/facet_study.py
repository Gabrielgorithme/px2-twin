"""TRIG-01 / TRIG-11, audit section D applied to the geometry: do the results depend on how finely the generator
facets arcs?

The generator turns every arc into straight segments (QS = 24 quad segments, then simplify to SIMPLIFY_MM = 0.003 mm
chord tolerance). The spec file is written at that resolution (k = 1). This study regenerates the outlines finer and
reruns the whole latch cycle, nothing else changed. Two exports can be refined (sim.py, TRIG-11):

  mech    the outlines the mechanics run on, sim.EXPORT_FACET_K = k: QS * k, SIMPLIFY_MM / k (the TRIG-01 levels).
          The corner measure is read on the same outlines (sim.CORNER_EXPORT_K = 1), as before TRIG-11's rework.
  corner  the outlines the corner measure of R1 / R3 / R4 is read on, sim.CORNER_EXPORT_K = k: QS * k,
          SIMPLIFY_MM / k^2. The mechanics stay on the spec file (EXPORT_FACET_K = 1).
  true    TRIG-20: the mechanics export at k (EXPORT_FACET_K = k, as mech) with the corner export left at the
          delivered sim.CORNER_EXPORT_K, so each run carries both the true-feature R1 / R3 / R4 the check now reads
          and the vertex measure as TRIG-11 merged it (corner_vertex_*).

    python docs/trigger_v3/facet_study.py <out.json> [procs] [cases] [levels] [mech|corner|true]

cases: comma list of case names from audit_out/review_runs (default "nominal"); "worst" = nominal plus the
       instances of the reviewer's worst-20 list (r14.jsonl), as in convergence_study.py.
levels: comma list of refinement factors k, default "1,2,4,8".
R1 / R3 / R4 are the sim's own unrounded corner outputs (corner_R1_latch_mm, corner_R3_latch_mm, corner_R4_mm);
R4_mm is the check's value as reported (rounded to 0.001 mm).
"""
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(Path(__file__).resolve().parent))
MUS = (0.05, 0.15, 0.30)


def corner_values(lc):
    """R1 / R3 at latch and the worst R4 / R1 in the D10 window, unrounded, as the sim measured them (on its corner
    export). gate3_tolerance.run_case's own at_latch is read on the spec file's k = 1 outlines and is not used."""
    return {"R3_mm": lc.get("corner_R3_latch_mm"), "R1_mm": lc.get("corner_R1_latch_mm"),
            "R4_raw_mm": lc.get("corner_R4_mm"), "R1_window_raw_mm": lc.get("corner_R1_window_mm"),
            # TRIG-20: which measure those are, and the vertex measure beside them
            "measure_R1": lc.get("corner_measure_R1"), "measure_R3_R4": lc.get("corner_measure_R3_R4"),
            "R3_vertex_mm": lc.get("corner_vertex_R3_latch_mm"), "R1_vertex_mm": lc.get("corner_vertex_R1_latch_mm"),
            "R4_vertex_mm": lc.get("corner_vertex_R4_mm"), "R1_window_vertex_mm": lc.get("corner_vertex_R1_window_mm"),
            "R1_vertex_body": lc.get("corner_vertex_R1_body"), "R4_vertex_body": lc.get("corner_vertex_R4_body")}


def _run(job):
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
    import gate3_tolerance as G3
    G = G3.G
    from px2_twin.sims.latch_contact import sim as S
    case, dev, mu, k, what = job
    k0, c0 = S.EXPORT_FACET_K, S.CORNER_EXPORT_K
    if what == "mech":
        S.EXPORT_FACET_K, S.CORNER_EXPORT_K = k, 1
    elif what == "true":
        S.EXPORT_FACET_K = k
    else:
        S.EXPORT_FACET_K, S.CORNER_EXPORT_K = 1, k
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
        r = G3.run_case(dev, mu, f"facet_{what}_{case}_{mu}_{k}".replace("[", "(").replace("]", ")"))
    finally:
        G3.ENG.run = eng_run
        S.EXPORT_FACET_K, S.CORNER_EXPORT_K = k0, c0
        G3._GEN.clear()
    lc = cap.get("lc", {})
    sd = k if what in ("mech", "true") else k * k
    return {"case": case, "mu": mu, "what": what, "facet_k": k, "QS": int(G.QS * k), "simplify_mm": G.SIMPLIFY_MM / sd,
            "export_facet_k": lc.get("export_facet_k"), "corner_export_facet_k": lc.get("corner_export_facet_k"),
            "corner_export_source": lc.get("corner_export_source"),
            "captured": r["captured"], "released": r["released"], "break_deg": r["break_deg"],
            **corner_values(lc),
            "st_contact_model": lc.get("st_contact_model"), "st_fallback_poses": lc.get("st_fallback_poses"),
            "ns_contact_model": lc.get("ns_contact_model"), "ns_fallback_poses": lc.get("ns_fallback_poses"),
            "R4_mm": r["checks"].get("latch_corner_contact", {}).get("value"),
            "hold_deg": r["neutral_deg"], "pull_N": r["pull_N"], "N_ns": r["N_ns"], "N_st": r["N_st"],
            "checks": r["checks"], "s": round(time.time() - t, 1)}


def main(out, procs="4", cases="nominal", levels="1,2,4,8", what="mech"):
    from convergence_study import _devs
    assert what in ("mech", "corner", "true")
    devs, worst = _devs()
    if cases == "worst":
        cases = ",".join(["nominal"] + worst)
    ks = [float(x) for x in levels.split(",")]
    jobs = [(c, devs[c], mu, k, what) for c in cases.split(",") for mu in MUS for k in ks]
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
                  + " / ".join(str(r["R4_raw_mm"]) for r in g) + " | " + " / ".join(str(r["pull_N"]) for r in g))


if __name__ == "__main__":
    mp.freeze_support()
    main(*sys.argv[1:])
