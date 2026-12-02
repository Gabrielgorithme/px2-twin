"""STR-13: solver-step convergence of the picks (audit standard D): draw step, elastica RK4 steps and cam polyline
step halved twice, at each headline pick's own width, E 35, mesh primary track.

Usage: python -m px2_twin.sims.string_opt.buildable_convergence --workers 4
Writes docs/strings/buildable_convergence.json.
"""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor

from px2_twin.sims.string_opt.buildable import OUT, ROOT
from px2_twin.sims.string_opt.buildable_report import _design
from px2_twin.sims.string_opt.mesh_track import primary_track
from px2_twin.sims.string_opt.metrics import run_metrics, with_solver

PICKS = ("between|P2", "body|P2", "body|P1_w30", "between|P1_w30", "B(-115,45)|P2")
VARIANTS = {
    "nominal": {},
    "draw_step_0.25": {"draw_step_mm": 0.25},
    "draw_step_0.125": {"draw_step_mm": 0.125},
    "rk4_120": {"elastica_rk4_steps": 120},
    "rk4_240": {"elastica_rk4_steps": 240},
    "cam_poly_0.0125": {"cam_polyline_step_mm": 0.0125},
    "cam_poly_0.00625": {"cam_polyline_step_mm": 0.00625},
}
KEYS = ("peak_hook_N", "stored_energy_J", "fill_factor", "peak_strain_pct", "stroke_mm", "brace_x_B", "brace_Tp_N",
        "brace_Ts_N", "cam_rotation_deg", "work_energy_diff_J")


def _one(args):
    job, name, sv = args
    d, cad = _design(job["dLp"], job["ls"], (job["x"], job["y"]), job["width"])
    with primary_track("mesh"):
        _, m = run_metrics(with_solver(d, **sv), cad)
    md = m.model_dump()
    return job["name"], name, {k: md[k] for k in KEYS}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, required=True)
    a = ap.parse_args(argv)
    det = json.loads((OUT / "details.json").read_text())
    jobs = [d["job"] for d in det if d["job"]["name"] in PICKS]
    args = [(j, n, sv) for j in jobs for n, sv in VARIANTS.items()]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        res = list(ex.map(_one, args))
    out = {}
    for name, var, m in res:
        out.setdefault(name, {})[var] = m
    (ROOT / "docs" / "strings" / "buildable_convergence.json").write_text(json.dumps(out, indent=1), encoding="utf-8",
                                                                     newline="\n")
    for name, v in out.items():
        e = [v[k]["stored_energy_J"] for k in VARIANTS]
        print(name, "stored J", " / ".join(f"{x:.4f}" for x in e), "brace Ts", " / ".join(
            f"{v[k]['brace_Ts_N']:.2f}" for k in VARIANTS))


if __name__ == "__main__":
    main()
