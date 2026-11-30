"""Reviewer: extra runs for the visuals, saved in the same gzip schema as gate3_tolerance.run_case.

  v3 nominal at mu 0.05 / 0.15 / 0.30 at the preset step        -> <out>/v3_nominal_mu*.json.gz
  v3 nominal at mu 0.15, travel 0.025 mm, trigger 0.03125 deg   -> <out>/v3_fine_mu0.15.json.gz  (hero loop)
  frozen_cad_nut_z16 (today's NutV2 / Sear / Trigger) mu 0.15   -> <out>/z16_nominal_mu0.15.json.gz (before/after)

    python docs/trigger_v2/viz/review/fine_runs.py audit_out/review_runs/fine
"""
import json
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
import gate3_tolerance as G3  # noqa: E402
from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.core.engine import load_preset  # noqa: E402


def v3(out):
    for mu in (0.05, 0.15, 0.30):
        G3.run_case({}, mu, "v3_nominal", save_dir=out)
    base = G3.BASE
    old = (base.solver.latch_travel_step_mm, base.solver.latch_trigger_step_deg)
    base.solver.latch_travel_step_mm, base.solver.latch_trigger_step_deg = 0.025, 0.03125
    try:
        G3.run_case({}, 0.15, "v3_fine", save_dir=out)
    finally:
        base.solver.latch_travel_step_mm, base.solver.latch_trigger_step_deg = old


def z16(out, mu=0.15):
    """Today's parts: CAD snapshot outlines, frozen_cad_nut_z16 preset, saved with the same schema."""
    d = load_preset("frozen_cad_nut_z16")
    d.latch.mu = mu
    d.solver.latch_convergence_check = False
    cad = load_snapshot().latch
    spec = {"pivots_B": {"sear": list(cad.sear_pivot_B), "trigger": list(cad.trigger_pivot_B)},
            "profiles_rel_B": {"nut": cad.nut_poly_rel, "sear": cad.sear_poly_rel, "trigger": cad.trigger_poly_rel}}
    G3.ENG.clear_cache()
    r = G3.ENG.run(d, targets=["latch_contact"])
    lc = r.sims["latch_contact"]
    checks = {c.id: {"status": c.status, "value": c.value} for c in r.checks if c.sim == "latch_contact"}
    row = {"case": "z16_nominal", "mu": mu, "captured": lc["captured"], "released": lc["released"],
           "break_deg": lc["sear_break_deg"], "neutral_deg": lc["trigger_neutral_angle_deg"],
           "pull_N": lc["peak_trigger_pull_N"], "N_ns": lc["latched_N_ns_N"], "N_st": lc["latched_N_st_N"],
           "max_interf_mm": lc["max_interf_mm"], "interf_what": lc["interf_what"], "min_push_deg": lc["min_push_deg"],
           "th_rear": lc["th_rear_deg"], "at_latch": {}, "checks": checks, "preset": "frozen_cad_nut_z16",
           "solver": {"travel_step_mm": d.solver.latch_travel_step_mm,
                      "trigger_step_deg": getattr(d.solver, "latch_trigger_step_deg", None)}}
    G3._save_run(Path(out), "z16_nominal", mu, {}, d, spec, lc, row)


if __name__ == "__main__":
    out = sys.argv[1]
    Path(out).mkdir(parents=True, exist_ok=True)
    v3(out)
    z16(out)
    print("done ->", out)
