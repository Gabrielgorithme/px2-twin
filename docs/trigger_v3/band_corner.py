"""TRIG-20: the tolerance band (the reviewer's 300 as-built instances, mc777, D12 bands) on the corner measure Gabriel
chose (decision A, 2026-12-01): R1 / R3 / R4 along the true flat to the edge-break tangent point. Every run also
carries the vertex measure TRIG-11 merged (corner_vertex_*), so one run gives the before and the after.

    python docs/trigger_v3/band_corner.py run <out.jsonl> [procs] [mus] [n] [vertex] [cases]
    python docs/trigger_v3/band_corner.py near <out.jsonl>                 (instances to rerun with the vertex measure)
    python docs/trigger_v3/band_corner.py summary <out.jsonl> [md] [vertex.jsonl]

run:     instances from <onedrive_px2>/DigitalTwin/audit_out/review_runs/mc.jsonl (case mc777_<i>, dev as drawn by
         gate3_tolerance.sample, seed 777), built and run by gate3_tolerance.run_case (unchanged), mus default
         0.05,0.15,0.30, n default all 300. Resumable: (case, mu) already in <out> are skipped. Jobs are ordered by
         instance, all mu of an instance together, so a partial file covers the three mu evenly.
         vertex "1" (default) also computes the vertex measure; "0" skips it (about a quarter of a run on Winder):
         corner_vertex_* are then None. The check never needs it when the spec has features; a run that would have
         fallen back to it shows corner_measure_* != "true_feature" and a "no contact" WARN, and summary counts it.
         cases: comma list of instance names to run (default all).
summary: pass counts per mu, R1 / R3 / R4 on both measures, and every Gate 3 rule (gate3_summary.rules, with R1 / R3
         / R4 read from the sim's unrounded fields instead of gate3_tolerance's at_latch on the k = 1 spec).
All numbers simulated (2D latch twin, rigid parts, Coulomb friction, quasi-static, 517 N at the nut).
"""
import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(Path(__file__).resolve().parent))
RUNS_SRC = Path(os.environ.get("PX2_REVIEW_RUNS", r"C:\Users\gabri\OneDrive\PX2\DigitalTwin\audit_out\review_runs"))
MUS = (0.05, 0.15, 0.30)
FIELDS = ("corner_R1_latch_mm", "corner_R3_latch_mm", "corner_R4_mm", "corner_R1_window_mm", "corner_measure_R1",
          "corner_measure_R3_R4", "corner_vertex_R1_latch_mm", "corner_vertex_R3_latch_mm", "corner_vertex_R4_mm",
          "corner_vertex_R1_window_mm", "corner_vertex_R1_body", "corner_vertex_R4_body", "corner_export_facet_k",
          "st_contact_model", "st_fallback_poses", "ns_contact_model", "ns_fallback_poses")


def _rows(path):
    """Rows of a band file, with case = the instance name (run_case stores its run name, band_<case>_<mu>)."""
    out = []
    for line in open(path):
        if not line.strip():
            continue
        r = json.loads(line)
        if r["case"].startswith("band_"):
            r["run_name"] = r["case"]
            r["case"] = r["case"][len("band_"):].rsplit("_", 1)[0]
        out.append(r)
    return out


def _instances():
    devs = {}
    for line in open(RUNS_SRC / "mc.jsonl"):
        r = json.loads(line)
        devs.setdefault(r["case"], r["dev"])
    return sorted(devs.items(), key=lambda kv: int(kv[0].split("_")[-1]))


def _run(job):
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
    import gate3_tolerance as G3
    from px2_twin.sims.latch_contact import sim as S
    case, dev, mu, vertex = job
    if not vertex and not hasattr(S, "_band_saved"):
        S._band_saved = (S._worst_corner_contact, S.contact_corner_distances)
        S._worst_corner_contact = lambda *a, **k: {"ns": None, "st": None}
        S.contact_corner_distances = lambda *a, **k: {}
    t = time.time()
    cap = {}
    eng_run = G3.ENG.run

    def run(*a, **kw):                      # keep the sim output: run_case's row has no corner_* fields
        res = eng_run(*a, **kw)
        cap["lc"] = res.sims["latch_contact"]
        cap["checks"] = {c.id: {"status": c.status, "value": c.value} for c in res.checks}
        return res

    # run_case clears the engine cache before every run, which re-solves the upstream sims (draw_force: about 19 of
    # 60 s) although the bow is the same in every instance. The engine's cache is keyed on each sim's design slice,
    # version, CAD and upstream hashes, and every run_case spec file has its own name, so keeping it is the engine's
    # normal behaviour, not an approximation; latch outputs are evicted LRU (16 entries).
    G3.ENG.clear_cache = lambda: None
    G3.ENG.max_cache_entries = 16
    G3.ENG.run = run
    try:
        r = G3.run_case(dev, mu, f"band_{case}_{mu}")
    finally:
        G3.ENG.run = eng_run
    lc = cap.get("lc", {})
    r.pop("at_latch", None)                 # vertex measure on the k = 1 spec: not used (task note)
    r["checks"] = cap.get("checks", r["checks"])
    r.update({k: lc.get(k) for k in FIELDS})
    r["vertex_measure_computed"] = bool(vertex)
    r["s"] = round(time.time() - t, 1)
    return r


def run(out, procs="4", mus="0.05,0.15,0.30", n=None, vertex="1", cases=None):
    mus = [float(m) for m in mus.split(",")]
    vertex = vertex not in ("0", "false", "no")
    inst = _instances()[: int(n) if n else None]
    if cases:
        keep = set(cases.split(","))
        inst = [(c, d) for c, d in inst if c in keep]
    done = set()
    if Path(out).exists():
        done = {(r["case"], r["mu"]) for r in _rows(out)}
    jobs = [(c, d, mu, vertex) for c, d in inst for mu in mus if (c, mu) not in done]
    print(f"{len(done)} done, {len(jobs)} to run, {procs} workers", flush=True)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with mp.get_context("spawn").Pool(int(procs)) as pool, open(out, "a", newline="\n") as fh:
        for i, row in enumerate(pool.imap_unordered(_run, jobs), 1):
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            print(f"{i}/{len(jobs)} {row['case']} mu {row['mu']} R4 {row.get('corner_R4_mm')} "
                  f"(vertex {row.get('corner_vertex_R4_mm')}) {row['s']} s, {time.time() - t0:.0f} s total", flush=True)


def corner_rules(r, measure):
    """R1 / R3 / R4 pass on one measure ('true' = what the check reads now, 'vertex' = TRIG-11 merged)."""
    p = "corner_" if measure == "true" else "corner_vertex_"
    r1, r3 = r.get(p + "R1_latch_mm"), r.get(p + "R3_latch_mm")
    r4, r1w = r.get(p + "R4_mm"), r.get(p + "R1_window_mm")
    return {"R1 >= 1.0": r1 is not None and r1w is not None and min(r1, r1w) >= 1.0,
            "R3 0.8..1.0": r3 is not None and 0.8 <= r3 <= 1.0,
            "R4 >= 0.3 (D10)": r4 is not None and r4 >= 0.3}


def all_rules(r, measure):
    from gate3_summary import rules
    base, _ = rules({**r, "at_latch": {}})
    base.update(corner_rules(r, measure))
    return base


NEAR_MM = 0.002     # an instance whose true R1 / R3 / R4 is within this of a limit is rerun with the vertex measure


def near(r):
    """True R1 / R3 / R4 within NEAR_MM of one of their limits (only these can change status between measures:
    the measures differ by at most 0.0012 mm wherever both were computed; summary re-checks that)."""
    vals = [(r.get("corner_R1_latch_mm"), (1.0,)), (r.get("corner_R1_window_mm"), (1.0,)),
            (r.get("corner_R3_latch_mm"), (0.8, 1.0)), (r.get("corner_R4_mm"), (0.3,))]
    return any(v is not None and abs(v - lim) <= NEAR_MM for v, lims in vals for lim in lims)


def near_cases(out):
    rows = _rows(out)
    print(",".join(sorted({r["case"] for r in rows if near(r)}, key=lambda c: int(c.split("_")[-1]))))


def summary(out, md=None, vertex_file=None):
    """Pass counts per mu on the true-feature measure (the check now) and on the vertex measure (TRIG-11 merged).
    Rows run without the vertex measure take it from vertex_file (a rerun of the near-limit instances with it);
    elsewhere the vertex status of R1 / R3 / R4 is taken equal to the true one, which holds because those values
    are more than NEAR_MM from every limit and the two measures differ by less than NEAR_MM wherever both exist
    (asserted). Such rows are counted as 'vertex inferred'."""
    sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
    rows = _rows(out)
    vx = {}
    if vertex_file:
        vx = {(r["case"], r["mu"]): r for r in _rows(vertex_file)}
    diffs, inferred = [], 0
    for r in rows:
        v = vx.get((r["case"], r["mu"]))
        if r.get("corner_vertex_R4_mm") is None and v is not None:
            for k in ("R1_latch_mm", "R3_latch_mm", "R4_mm", "R1_window_mm", "R1_body", "R4_body"):
                r["corner_vertex_" + k] = v.get("corner_vertex_" + k)
            for k in ("R1_latch_mm", "R3_latch_mm", "R4_mm", "R1_window_mm"):   # same run, same true values
                assert abs(v["corner_" + k] - r["corner_" + k]) < 1e-9, (r["case"], r["mu"], k)
        if r.get("corner_vertex_R4_mm") is not None:
            diffs += [abs(r["corner_" + k] - r["corner_vertex_" + k]) for k in ("R1_latch_mm", "R3_latch_mm", "R4_mm", "R1_window_mm")]
        else:
            assert not near(r), (r["case"], r["mu"], "near a limit and no vertex measure")
            for k in ("R1_latch_mm", "R3_latch_mm", "R4_mm", "R1_window_mm"):
                r["corner_vertex_" + k] = r["corner_" + k]
            r["_vertex_inferred"] = True
            inferred += 1
    assert not diffs or max(diffs) < NEAR_MM, max(diffs)
    lines = [f"{len(rows)} runs; vertex measure computed in {len(rows) - inferred}, inferred in {inferred} "
             f"(true value > {NEAR_MM} mm from every limit); largest |true - vertex| over R1 / R3 / R4 where both "
             f"were computed: {max(diffs) if diffs else float('nan'):.4f} mm over {len(diffs) // 4} runs"]
    for mu in sorted({r["mu"] for r in rows}):
        sub = [r for r in rows if r["mu"] == mu]
        n = len(sub)
        lines.append(f"\n### mu {mu}: {n} as-built instances\n")
        lines.append("| rule | pass, vertex measure (TRIG-11) | pass, true-feature measure (TRIG-20) | instances that change |")
        lines.append("|---|---|---|---|")
        keys = list(all_rules(sub[0], "true").keys()) + ["all rules"]
        for k in keys:
            def ok(r, m):
                a = all_rules(r, m)
                return all(a.values()) if k == "all rules" else a[k]
            pv = sum(ok(r, "vertex") for r in sub)
            pt = sum(ok(r, "true") for r in sub)
            ch = [f"{r['case']} {'PASS->FAIL' if ok(r, 'vertex') else 'FAIL->PASS'}" for r in sub if ok(r, "vertex") != ok(r, "true")]
            lines.append(f"| {k} | {pv}/{n} | {pt}/{n} | {', '.join(ch[:8]) + (f' (+{len(ch) - 8})' if len(ch) > 8 else '') if ch else '-'} |")
        v = lambda f: [r["corner_" + f] for r in sub if r.get("corner_" + f) is not None]
        lines.append(f"\ntrue-feature ranges: R1 {min(v('R1_latch_mm')):.4f}..{max(v('R1_latch_mm')):.4f}, "
                     f"R3 {min(v('R3_latch_mm')):.4f}..{max(v('R3_latch_mm')):.4f}, "
                     f"R4 {min(v('R4_mm')):.4f}..{max(v('R4_mm')):.4f} mm")
        meas = {(r.get("corner_measure_R1"), r.get("corner_measure_R3_R4")) for r in sub}
        bodies = {(r.get("corner_vertex_R1_body"), r.get("corner_vertex_R4_body")) for r in sub if not r.get("_vertex_inferred")}
        lines.append(f"\nmeasures used (R1, R3/R4): {sorted(map(str, meas))}; vertex-measure governing bodies where "
                     f"computed (R1, R4): {sorted(map(str, bodies))}; fallback poses st "
                     f"{sum(r.get('st_fallback_poses') or 0 for r in sub)}, ns {sum(r.get('ns_fallback_poses') or 0 for r in sub)}")
    txt = "\n".join(lines)
    print(txt)
    if md:
        Path(md).write_text(txt + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    mp.freeze_support()
    {"run": run, "summary": summary, "near": near_cases}[sys.argv[1]](*sys.argv[2:])
