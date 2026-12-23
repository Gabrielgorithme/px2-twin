"""DRYFIRE-RING: the dry fire of p2_sized run past brace to the settle test, at several string stiffnesses, at the twin's
step and at half of it; before (the bolts' table, linear past-brace poses) against after. Writes ring.json beside it.

    python -m docs.dryfire.ring.ring_study          (about 5-15 min, under 1 GB, one process)

All simulated on assumed inputs (string EA and damping zeta 0.05, masses, limb E 35 GPa).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.draw_force.sim import _lever_arm, _primary_wrap
from px2_twin.sims.shot_dynamics.ringdown import AUTO, VERSION, dry_fields, dry_table, ring_fields, ring_table, ringdown
from px2_twin.sims.shot_dynamics.sim import family_setup, rerun_shot
from px2_twin.twin.build import (_v, build_design, cam_mass_overrides, cam_polylines, load_definition, nock_kink, run_build)
from px2_twin.twin.toy_shot_pack import _ringdown_with_history

EAS_KN = (75.0, 158.9, 222.5, 270.2, 300.0, 1200.0)
SLOWMO = 400
KEYS = ("stop_reason", "run_end_ms", "settled_t_ms", "first_swing_nock_mm", "first_swing_tip_mm", "end_nock_amplitude_mm",
        "end_tip_amplitude_mm", "beta_min_mm", "nock_s_min_mm", "energy_residual_max_J", "residual_tol_J", "dt_us", "dt_after_us",
        "first_stop_peaks_N", "first_stop_end_ms", "slack_ms", "n_samples", "seam_vs_bal03", "seam_to_bow_brace_Tp_N")


def direction_check(setup, f, h) -> dict:
    """Largest cable tension after the first stop, as run (static bow's string direction) and with the string's true
    direction at the nock (moment balance on the cam at the same string tension)."""
    fam, ix = setup.family, f.ix
    p1, s1, t1 = setup.cam_polyline
    a, b = 0.0, 0.0
    for i in np.nonzero((h["t_s"] > 8e-3) & (h["Tp_N"] > 100.0))[0]:
        r = f.bow(h["beta_mm"][i])
        ax = np.array([r[ix["axx"]], r[ix["axy"]]])
        w = _primary_wrap(p1, s1, t1, fam.kink_y, fam.pin_r, ax, r[ix["phi"]], fam.x_brace - h["s_mm"][i] + fam.pin_r)
        ts = h["Ts_N"][i] + h["Tp_N"][i] * (r[ix["dp"]] - _lever_arm(ax, w["t"], w["u"])) / r[ix["ds"]]
        a, b = max(a, h["Ts_N"][i]), max(b, ts)
    return {"Ts_peak_after_first_stop_N": float(a), "with_true_direction_N": float(b)}


def main() -> None:
    name = "p2_sized"
    sd = run_build(name).sims["shot_dynamics"]
    defn = load_definition(name)
    design, cad = build_design(defn), load_snapshot(_v(defn, "cad_snapshot"))
    nky, nkr = nock_kink(defn)
    polys = cam_polylines(defn, design)
    s = family_setup(design, cad, nky, float(_v(defn, "length_kink_y")), cam_mass_overrides(defn, design, cad), polys,
                     nock_kink_r=nkr)
    table = dry_table(s, design, cad, polys)
    ea0 = float(sd["ea_N"])
    old = ringdown(ring_fields(s, ea0, ring_table(s)), s, sd, None)["summary"]
    out = {"build": name, "ringdown_version": VERSION, "label": "simulated on assumed inputs", "EA_twin_kN": ea0 / 1e3,
           "before": {k: old.get(k) for k in ("stop_reason", "run_end_ms", "end_nock_amplitude_mm")}, "rows": []}
    out["before"]["seconds_at_1_400"] = old["run_end_ms"] * 1e-3 * SLOWMO
    for ea in EAS_KN:
        base = sd if math.isclose(ea * 1e3, ea0) else rerun_shot(sd, s.fields(ea * 1e3), None)[0]
        f = dry_fields(s, ea * 1e3, table)
        row = {"EA_kN": ea}
        motion = {}
        for tag, dt, after in (("twin_step", float(base["dt_us"]), AUTO), ("half_step", float(base["dt_us"]) / 2, 0.5)):
            r = ringdown(f, s, dict(base, dt_us=dt), None, dt_after_us=after)
            m = r["summary"]
            motion[tag] = np.array([(x["time_s"], x["nock_B"][0]) for x in r["samples"]]).T
            row[tag] = {k: m.get(k) for k in KEYS}
        (ta, xa), (tb, xb) = motion["twin_step"], motion["half_step"]
        ok = ta <= tb[-1]
        d = np.abs(xa[ok] - np.interp(ta[ok], tb, xb))
        row["nock_difference_between_steps_mm"] = {"first_100_ms": float(d[ta[ok] < 0.1].max()), "whole_run": float(d.max())}
        row["seconds_at_1_400"] = row["twin_step"]["run_end_ms"] * 1e-3 * SLOWMO
        if math.isclose(ea * 1e3, ea0):
            _, rr = _ringdown_with_history(f, s, sd, None)
            row["direction_check"] = direction_check(s, f, {k: np.asarray(v, float) for k, v in rr.history.items()})
        out["rows"].append(row)
        a, b = row["twin_step"], row["half_step"]
        print(ea, a["stop_reason"], round(a["run_end_ms"], 2), round(b["run_end_ms"], 2), row["nock_difference_between_steps_mm"],
              row.get("direction_check"), flush=True)
    Path(__file__).with_name("ring.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
