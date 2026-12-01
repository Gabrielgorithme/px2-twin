"""TRIG-11: contact-to-edge-break distances measured on the true features, next to the check's own measure.

The corner checks (R1 nut-sear >= 1.0 mm, R3 0.8..1.0 mm at latch, R4 >= 0.3 mm in the D10 window) measure from
the contact point to the nearest convex-corner VERTEX of the exported (faceted) outline. That definition is not
changed here. This script reports, beside it, the distance along the true flat from the exact contact point to the
tangent point where the edge break starts (the quantity the vertex measure approximates):
  R3_true : sear-trigger, at the latched pose (trigger 0 deg), to the start of the blade's release edge break
  R4_true : the smallest R3_true-like distance over trigger 0 .. R4_HELD_FRACTION x break (N_WIN + 1 poses)
  R1_true : nut-sear, at the latched pose, to the start of the nut catch edge break
and repeats it at several facet levels k (QS x k, SIMPLIFY_MM / k; since the TRIG-11 rework this is the sim's
EXPORT_FACET_K) to show it does not depend on them.

    python docs/trigger_v3/true_corner_distance.py <out.json> [cases] [ks] [mus]

cases: comma list from audit_out/review_runs, or "worst" (nominal + the worst-20 instances), default "nominal".
Labels: simulated. Poses from the pull statics (_pull_pose), break from the full twin run.
"""
import copy
import json
import math
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.sims.latch_contact import sim as S  # noqa: E402


def _tangent_dist(ex, dowel_body, chain_body):
    """Distance from the exact contact point to the end of the first chain feature (the flat)."""
    e = ex.eval(dowel_body, chain_body)
    p1 = ex.chain[0]["p1"]
    wx = chain_body.px + p1[0] * chain_body.c - p1[1] * chain_body.s
    wy = chain_body.py + p1[0] * chain_body.s + p1[1] * chain_body.c
    return math.hypot(e["x"] - wx, e["y"] - wy), e["feature"]


def _design(G3, dev, mu, name):
    """The instance's design, built as gate3_tolerance.run_case builds it (spec file in G3.TMP)."""
    G = G3.G
    params = {**G3.SPEC["parameters"], **{k: v for k, v in dev.items() if not k.startswith("_")}}
    spec = {**G3.SPEC, **copy.deepcopy(G.generate(params)), "parameters": params}
    piv = dev.get("_piv", {"nut": [0, 0], "sear": [0, 0], "trigger": [0, 0]})
    for k in ("sear", "trigger"):
        spec["pivots_B"][k] = [spec["pivots_B"][k][0] + piv[k][0], spec["pivots_B"][k][1] + piv[k][1]]
    p = G3.TMP / f"{name}.json"
    p.write_text(json.dumps(spec))
    d = G3.BASE.model_copy(deep=True)
    d.latch.profile_spec_file = str(p)
    d.latch.nut_pivot_B = (G3.BASE.latch.nut_pivot_B[0] + piv["nut"][0], G3.BASE.latch.nut_pivot_B[1] + piv["nut"][1])
    d.latch.mu = mu
    d.solver.latch_convergence_check = False
    return d


N_WIN = 16   # poses over the window: 0 .. edge (the minimum has been at the edge in every run)


def one(G3, case, dev, mu, k):
    # TRIG-11 rework: the spec is written at k = 1 and the sim runs on the generator's export at
    # sim.EXPORT_FACET_K; the level k is that factor (same outlines as QS x k, SIMPLIFY_MM / k). The script is a
    # one-off process, so the factor is not restored.
    S.EXPORT_FACET_K = k
    d = _design(G3, dev, mu, f"tcd_{case}_{mu}_{k}".replace("[", "(").replace("]", ")"))
    G3.ENG.clear_cache()
    r = G3.ENG.run(d, targets=["latch_contact"])
    lc = r.sims["latch_contact"]
    corner = next(c for c in r.checks if c.id == "latch_corner_contact")
    brk = lc["sear_break_deg"]
    sim = S._LatchSim(S._build_latch_cfg(d, load_snapshot()))
    sim.reset()
    sim.move_to(0.0, "approach", None, travel_step=0.05)
    sim.relax(60)
    sim.move_to(sim.tMax, "pull_away", None, travel_step=0.05)
    sim.relax(60)
    sim.t = min(sim.kin.tAvail, 120.0)
    sim.set_pose()
    sim.fired = True
    ref = sim._pose_ref()
    row = {"case": case, "mu": mu, "facet_k": k, "break_deg": brk, "R4_check_mm": corner.value}
    edge = S.R4_HELD_FRACTION * brk
    worst = None
    for j in range(N_WIN + 1):
        deg = edge * j / N_WIN
        assert sim._pull_pose(deg, ref)
        ref = sim._pose_ref()
        st, fst = _tangent_dist(sim.st_exact, sim.searB, sim.trigB)
        if j == 0:
            ns, fns = _tangent_dist(sim.ns_exact, sim.searB, sim.nut)
            row.update(R3_true_mm=st, R1_true_mm=ns, st_feature=fst, ns_feature=fns)
        if worst is None or st < worst[0]:
            worst = (st, deg, fst)
    row.update(R4_true_mm=worst[0], R4_true_at_deg=worst[1], R4_true_feature=worst[2])
    return row


def main(out, cases="nominal", ks="1", mus="0.05,0.15,0.30"):
    import gate3_tolerance as G3
    from convergence_study import _devs
    devs, worst = _devs()
    if cases == "worst":
        cases = ",".join(["nominal"] + worst)
    rows = []
    for c in cases.split(","):
        for mu in [float(m) for m in mus.split(",")]:
            for k in [float(x) for x in ks.split(",")]:
                row = one(G3, c, devs[c], mu, k)
                rows.append(row)
                print(json.dumps(row), flush=True)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
