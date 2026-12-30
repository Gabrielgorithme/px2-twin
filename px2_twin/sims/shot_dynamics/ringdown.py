"""TWIN-RING: the shot's aftermath run on past BAL-03's end, for the twin's after-shot window.

BAL-03 (``model.simulate``) ends a bolt shot at its stop rule (``t_end``: the bow turned back by the string, or 3 ms
after the last separation) and a dry fire at the nock's brace crossing. Past that point nothing was audited. Here the
same shot is run again with BAL-11's option module (``losses.simulate_losses``) with every BAL-11 term off, which
is BAL-03's equations (``test_losses.py`` checks it), on BAL-11's ring-down stretch table (computed at every grid
point to 150 mm forward of brace, mask of computed cells kept). The run goes on past BAL-03's end until:

- settled: the limb tip (cam axle) and the nock each stay below ``SETTLE_FRAC`` of their first swing (their largest
  displacement from the brace position since the exit) for ``SETTLE_QUIET_MS``; or
- the model's valid end: the state leaves the stretch table (nock more than 150 mm forward of brace, or the bow more
  than 6 mm of beta past brace, where even the linear past-brace poses stop), enters a cell where the wrap routine
  found no length, or the energy residual leaves 0.1 % of E (BAL-11's guards, applied from the exit on); or
- the cap, ``T_AFTER_MS`` after BAL-03's end.

Whichever comes first ends the run, and the reason is returned. Up to BAL-03's end the run is BAL-03's own (the seam
against the shot's timeline is measured and returned); only the samples after that end are new, and they are
simulated, past BAL-03's audited end: no audit covers them.

Dry fire (DRYFIRE-RING). On the linear past-brace poses above, a dry fire left the table 0.2 ms after the string crossed
brace. ``dry_table`` / ``dry_fields`` give the same equations what a dry fire needs to run to rest:
- the solved past-brace poses (``past_brace``, DRYFIRE-EA-LOAD's), so the first stop's peaks are that task's;
- a stretch table from the family's end to 190 mm forward of brace: the string stops the bow, throws it back, goes
  slack, flies forward and is caught again with the bow drawn "backwards";
- the string's nock mass past the family's last draw, extended with its end slope (the table's own end cell gave a mass
  and a slope that did not belong together, and the energy no longer closed).
A slack string carries no tension (the model's own rule); drawn straight, it is a drawing, not a result. Damping is
BAL-03's string damping only (zeta 0.05, assumed). Nothing the string could hit on its way is in the model.

No limb modes, no hysteresis, no axle friction, lumped
string (BAL-03's model): every loss left out would damp the ringing, so the settle time is an upper estimate of this
model. Everything is simulated on assumed inputs (masses, EA, damping, rail friction) and the build's limb E.
"""

from __future__ import annotations

import math
from types import SimpleNamespace
from typing import Any

import numpy as np

from px2_twin.sims.shot_dynamics.losses import LossOptions, simulate_losses
from px2_twin.sims.shot_dynamics.model import (RAIL_MU_NOMINAL, ZETA_NOMINAL, Fields, _Tab, build_wrap_table,
                                               family_beta)
from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace, past_wrap_table, solve_past_brace

VERSION = "1.5.0"  # SHOT-SEAM: the string stiffness passes brace without a kink; the dry fire's samples hold its first stop's peaks. 1.4.0 DRYFIRE-SIGN: the string's arc on the nock signed in front of its straight line. 1.3.0 DRYFIRE-RING: the dry fire on solved past-brace poses, to rest; bolts unchanged. TWIN-RING (1.1.0: extrapolated-geometry marker and the dry fire's open finding, Gabriel 12-05)
RING_S_MIN_MM = -150.0  # BAL-11's ring-down table (losses_study.S_MIN_RING): nock up to 150 mm forward of brace
SETTLE_FRAC = 0.05  # settled: limb tip and nock below 5 % of their first swing ...
SETTLE_QUIET_MS = 20.0  # ... for 20 ms (longer than the slowest swing seen, the nock's ~10-15 ms bounce)
T_AFTER_MS = 200.0  # cap after BAL-03's end
# integration step after BAL-03's end (BAL-03's own 0.5 us up to it, so the run up to the end is BAL-03's): the stiffest
# swing left, the nock on the taut string, lasts about 170 us at EA 300 kN and scales with 1/sqrt(EA); 5 us there
# (2.5 us at EA 1200) moves the loads after the end by under 0.2 N against 0.5 us throughout (TWIN-RING handoff
# section 2) and runs about 4x faster. None: the whole shot at BAL-03's step
DT_AFTER_US_AT_300KN = 5.0
AUTO = -1.0


def dt_after_auto(ea_n: float) -> float:
    return DT_AFTER_US_AT_300KN * min(1.0, math.sqrt(300e3 / float(ea_n)))
FINE_MS, FINE_STEP_US, STEP_US = 2.0, 50.0, 200.0  # samples: BAL-03's 50 us for 2 ms past its end, then 200 us
GRAIN_G = 0.06479891
CRITERION = (f"settled when the limb tip (cam axle) and the nock each stay below {SETTLE_FRAC:.0%} of their first "
             f"swing after the exit (largest displacement from the brace position) for {SETTLE_QUIET_MS:g} ms")
MODEL = ("BAL-03's equations continued (losses.simulate_losses, every BAL-11 term off: lumped string, no limb modes, "
         "no hysteresis, no axle friction) on BAL-11's ring-down stretch table (to 150 mm forward of brace, computed "
         "everywhere, mask kept); guards from the exit on: stretch table, uncomputed cell, energy residual 0.1 % of E")
REASONS = {
    "settled": "settled (" + CRITERION + ")",
    "left_tables": ("the model's valid end: the state left the stretch table (beta below -6 mm, the end of the linear "
                    "past-brace poses, or the nock more than 150 mm forward of brace)"),
    "extrapolated": "the model's valid end: the state entered a cell where the wrap routine found no string length",
    "residual": "the model's valid end: the energy residual left 0.1 % of the shot energy",
    "cap": f"the cap, {T_AFTER_MS:g} ms after BAL-03's end, before the settle test was met",
}
NO_WINDOW = (" The state had already left the model's valid range before BAL-03's own end (a dry fire on a stiff string "
             "goes past the end of the past-brace poses before the nock crosses brace): there is no window to add.")


# BAL-03.1: past brace the cam and limb-tip poses are a linear extrapolation, audited to this beta only (mm)
BETA_AUDITED_MM = -1.6
# Gabriel 12-05, decision (a): the dry-fire load past the brace crossing stays an open finding until DRY-PAST
DRY_OPEN_FINDING = ("open finding (TWIN-RING, Gabriel 12-05): in a dry fire the string loads after the brace crossing "
                    "reach about 1.94x what the cams were sized for, on extrapolated past-brace geometry; not resized: "
                    "task DRY-PAST rebuilds the past-brace geometry and re-runs the dry fire")


# DRYFIRE-RING: the dry fire on the solved past-brace poses
DRY_S_MIN_MM = -190.0  # nock range forward of brace (a dry fire reaches 121-157 mm, p2_sized and the frozen build)
DRY_DL_MM = [0.5 * i for i in range(49)]  # longer-string braces solved past brace, as DRYFIRE-EA-LOAD's steps
DRY_T_AFTER_MS = 600.0  # a dry fire's cap: at the lightest assumed damping it needs more than the bolts' 200 ms at some EA
DRY_DT_AFTER_US = 1.0  # step after the run's first turn-back; the energy no longer closes at the bolts' 5 us
DRY_FAST_MPS = 20.0  # samples every 50 us while the nock is faster than this, 200 us below
DRY_MODEL = ("BAL-03's equations continued (losses.simulate_losses, every BAL-11 term off: lumped string, no limb modes, "
             "no hysteresis, no axle friction) on the solved past-brace poses (past_brace, DRYFIRE-EA-LOAD); the string "
             "can go slack (no tension) and catch again, to 190 mm forward of brace")
DRY_ASSUMED = ("assumed: string damping zeta 0.05 (the only loss, so the time to rest is an upper estimate), string EA, "
               "masses (limb E: as the shot's own note labels it); a slack string is drawn straight (a drawing, not a result); the loads after the first "
               "stop use the static bow's string direction (their peaks within about 10 %); hits on parts are not "
               "modelled (the string's path crosses the BoltGuide's front cradle, 1.3 mm deep)")
DRY_REASONS = dict(REASONS, left_tables=(
    "the model's valid end: the state left the stretch table (the bow past the last solved past-brace pose, or the nock "
    f"more than {-DRY_S_MIN_MM:g} mm forward of brace)"),
    cap=f"the cap, {DRY_T_AFTER_MS:g} ms after the string first turned back, before the settle test was met")


def ring_table(setup: Any) -> dict:
    """BAL-11's ring-down stretch table on this family (about 45 s): build it once per build and keep it."""
    fam = setup.family
    return build_wrap_table(fam, family_beta(fam), setup.cam_polyline, s_min=RING_S_MIN_MM, band=None, keep_mask=True)


def ring_fields(setup: Any, ea_n: float, table: dict) -> Fields:
    return Fields(setup.family, float(ea_n), setup.cam_polyline, wrap_table=table)


def dry_table(setup: Any, design: Any, cad: Any, polys: tuple) -> dict:
    """The dry fire's past-brace poses and stretch table on this family (about 1 min): once per build. ``polys``: the
    build's ((p1, s1, tau1), (p2, s2, tau2)) cam tracks."""
    from px2_twin.sims.draw_force.sim import limb_frame_cad

    fam = setup.family
    poses = solve_past_brace(setup, design, cad, polys, DRY_DL_MM)
    table = past_wrap_table(fam, family_beta(fam), setup.cam_polyline, poses, s_min=DRY_S_MIN_MM, tangents=True)
    return {"poses": poses, "table": table, "free_length_mm": float(limb_frame_cad(design, cad).limb.free_length_mm)}


def dry_fields(setup: Any, ea_n: float, dry: dict) -> Fields:
    """``past_brace.fields_past_brace`` at this EA, with the string's nock mass extended past the family's last draw
    (end slope over its last 2 mm, held) so that mass and slope belong together wherever the nock goes."""
    fam = setup.family
    f = fields_past_brace(setup, float(ea_n), dry["table"], dry["poses"], dry["free_length_mm"])
    s_end, m = float(fam.s[-1]), np.asarray(fam.m_str, float)
    far = max(s_end, -DRY_S_MIN_MM) + 10.0
    slope = float(m[-1] - np.interp(s_end - 2.0, fam.s, m)) / 2.0
    f.tab_s = _Tab(np.r_[fam.s, far], [np.r_[m, m[-1] + slope * (far - s_end)]], int(round(far / 0.02)))
    f.tab_s.cols.append(np.gradient(np.asarray(f.tab_s.cols[0]), f.tab_s.h).tolist())
    return f


def string_tangent(f: Fields, beta: Any, s_mm: Any) -> np.ndarray:
    """Where the string leaves the cam (frame B, left side) for bow states ``beta`` and nock draws ``s_mm``: linear in
    the dry table's own grid."""
    from scipy.interpolate import RegularGridInterpolator

    w = f.wrap
    if not hasattr(f, "_tangent"):
        f._tangent = RegularGridInterpolator((w["beta"], w["s"]), w["tangent_xy"], bounds_error=False, fill_value=None)
    return f._tangent(np.c_[np.atleast_1d(beta), np.atleast_1d(s_mm)])


def _pick_dry(t_s: np.ndarray, v_mps: np.ndarray, t_from: float) -> list[int]:
    """History rows after t_from: every 50 us while the nock is faster than DRY_FAST_MPS, else every 200 us, and the
    last row (the string crosses brace at up to 100 m/s again and again)."""
    out: list[int] = []
    target = t_from + 1e-12
    for i in np.nonzero(t_s > t_from + 1e-12)[0]:
        if t_s[i] < target - 1e-9 and i != len(t_s) - 1:
            continue
        out.append(int(i))
        target = t_s[i] + (FINE_STEP_US if abs(v_mps[i]) > DRY_FAST_MPS else STEP_US) * 1e-6
    return out


def _pick(t_s: np.ndarray, t_from: float) -> list[int]:
    """History rows (about 10 us apart) after t_from: the first at or after each target time, every 50 us for
    FINE_MS, then every 200 us, and the last row."""
    n = len(t_s)
    out: list[int] = []
    target = t_from + 1e-12
    for i in range(n):
        if t_s[i] <= t_from + 1e-12 or t_s[i] < target - 1e-9:
            continue
        out.append(i)
        step = FINE_STEP_US if t_s[i] <= t_from + FINE_MS * 1e-3 else STEP_US
        target = t_s[i] + step * 1e-6
    if n and t_s[n - 1] > t_from and (not out or out[-1] != n - 1):
        out.append(n - 1)
    return out


def ringdown(f: Fields, setup: Any, base: dict[str, Any], bolt_gr: float | None,
             dt_after_us: float | None = AUTO) -> dict[str, Any]:
    """The run past BAL-03's end for one shot setting of ``base`` (a shot_dynamics output dump: its E_shot_J, latched x,
    dt_us and the timeline of that setting). ``f``: ``ring_fields`` at the setting's EA; for a dry fire that runs to
    rest, ``dry_fields``. ``bolt_gr`` None: dry fire.

    Returns ``{"samples": [TimelineSample dumps after BAL-03's end], "summary": {...}}``."""
    from px2_twin.sims.shot_dynamics.sim import CROSSBOW_MASS_G, timeline

    dry = bolt_gr is None
    solved = dry and bool(getattr(f, "past_poses", None))  # DRYFIRE-RING: dry_fields
    e_shot, x_l, dt_us = float(base["E_shot_J"]), float(base["latched_string_x_B"]), float(base["dt_us"])
    tl = base["dry_fire_timeline"] if dry else base["timeline"]
    row = base["dry_fire"] if dry else next(r for r in base["rows"] if float(r["bolt_gr"]) == float(bolt_gr))
    z_l = tl[0]["nock_B"][2]
    if dt_after_us is not None and dt_after_us == AUTO:
        dt_after_us = min(DRY_DT_AFTER_US, dt_after_auto(f.ea)) if solved else dt_after_auto(f.ea)
    cap_ms = DRY_T_AFTER_MS if solved else T_AFTER_MS
    opts = LossOptions(t_after_ms=cap_ms, record_history=True, guard_from_exit=True, settle_frac=SETTLE_FRAC,
                       settle_quiet_ms=SETTLE_QUIET_MS, dt_after_us=dt_after_us)
    r = simulate_losses(f, setup, opts, 0.0 if dry else float(bolt_gr) * GRAIN_G, e_shot, x_l, zeta=ZETA_NOMINAL,
                        rail_mu=RAIL_MU_NOMINAL, dt_us=dt_us, crossbow_mass_g=CROSSBOW_MASS_G,
                        dry_fire_past_brace=dry)
    h = {k: np.asarray(v, float) for k, v in r.history.items()}
    t_s = h["t_s"]
    # BAL-03's audited end: its t_end (bolt) or the brace crossing (dry fire), as BAL-03's own row gives it
    t_aud_ms = float(row["t_exit_ms"] if dry else row["t_end_ms"])  # carried as is: ms -> s -> ms is not exact
    t_aud = t_aud_ms * 1e-3
    # seam: this run against BAL-03's timeline samples up to that end (same equations, other stretch table)
    seam = {"Tp_N": 0.0, "beta_mm": 0.0, "nock_x_mm": 0.0, "pin_N": 0.0, "n": 0}
    # the record at each 10 us mark: the nearest one, as the step changes at BAL-03's end and the next record can fall in the
    # same 10 us (DRYFIRE-SIGN: 3.5 us later there, 0.03 mm for a string still flying forward)
    idx: dict[int, int] = {}
    for i, v in enumerate(t_s):
        q = int(round(v * 1e5))
        if q not in idx or abs(v * 1e5 - q) < abs(t_s[idx[q]] * 1e5 - q):
            idx[q] = i
    for smp in tl:
        i = idx.get(int(round(float(smp["time_s"]) * 1e5)))
        if i is None:
            continue
        seam["n"] += 1
        seam["Tp_N"] = max(seam["Tp_N"], abs(h["Tp_N"][i] - smp["Tp_N"]))
        seam["beta_mm"] = max(seam["beta_mm"], abs(h["beta_mm"][i] - smp["beta_mm"]))
        seam["nock_x_mm"] = max(seam["nock_x_mm"], abs(-h["s_mm"][i] - (smp["nock_B"][0] - setup.family.x_brace)))
        seam["pin_N"] = max(seam["pin_N"], abs(math.hypot(h["pin_x_N"][i], h["pin_y_N"][i])
                                                - math.hypot(*smp["pin_load_xy_N"])))
    picks = _pick_dry(t_s, h["v_nock_mps"], t_aud) if solved else _pick(t_s, t_aud)
    if solved and (t_s > t_aud + 1e-12).any():
        # SHOT-SEAM: the records of the run's highest loads are samples too. A dry fire's first stop is so short that a 50 us
        # sample can sit 25 us beside its top, 1.6 % under it (Tp 1407 N drawn, 1429 N true, p2_sized)
        w = np.where(t_s > t_aud + 1e-12)[0]
        picks = sorted(set(picks) | {int(w[np.argmax(h[k][w])]) for k in ("Tp_N", "Ts_N", "pin_N", "clamp_N")})
    samples = [s.model_dump() for s in timeline(f, SimpleNamespace(history=r.history), z_l, indices=picks)]
    if solved:  # where the string really leaves the cam: the nock is far from the static draw of this bow state
        for smp, t_xy in zip(samples, string_tangent(f, h["beta_mm"][picks], h["s_mm"][picks])):
            smp["string_tangent_xy_B"] = (float(t_xy[0]), float(t_xy[1]))
    # the new window: every 10 us record after BAL-03's end
    m = t_s > t_aud + 1e-12
    peaks: dict[str, Any] = {}
    for k in ("Tp_N", "Ts_N", "pin_N", "clamp_N"):
        if m.any():
            j = int(np.argmax(np.where(m, h[k], -np.inf)))
            peaks[k] = {"value": float(h[k][j]), "t_ms": float(t_s[j] * 1e3), "beta_mm": float(h["beta_mm"][j]),
                        "s_mm": float(h["s_mm"][j])}
    fl = r.flags
    reason = fl.get("stop_reason", "cap")
    reasons = DRY_REASONS if solved else REASONS
    t_end = float(t_s[-1]) * 1e3 if len(t_s) else float(r.t_end_ms)  # the last record: a run cut by the cap stops one step after it (CAM-FACTOR-TEST)
    tail = (t_s >= t_s[-1] - SETTLE_QUIET_MS * 1e-3) & m if len(t_s) else m  # the run's last quiet window, after the end
    row0 = f.bow(0.0)
    ix = f.ix
    tip = np.array([math.hypot(f.bow(b)[ix["axx"]] - row0[ix["axx"]], f.bow(b)[ix["axy"]] - row0[ix["axy"]])
                    for b in h["beta_mm"][tail]]) if tail.any() else np.zeros(1)
    sw_tip, sw_nock = float(fl.get("first_swing_tip_mm") or 0.0), float(fl.get("first_swing_nock_mm") or 0.0)
    # empty when the run ended at BAL-03's end (the state had left the model's valid range before it: no new window)
    end_tip = float(tip.max()) if tail.any() else None
    end_nock = float(np.abs(h["s_mm"][tail]).max()) if tail.any() else None
    summary = {
        "model": DRY_MODEL if solved else MODEL,
        "criterion": CRITERION,
        "settle_frac": SETTLE_FRAC, "settle_quiet_ms": SETTLE_QUIET_MS, "t_after_cap_ms": cap_ms,
        "audited_end_ms": t_aud_ms,
        "audited_end_what": ("BAL-03's end of run t_end (its stop rule), the last value it reports" if not dry else
                             "the nock's brace crossing, where BAL-03 stops a dry fire"),
        "run_end_ms": t_end,
        "window_ms": t_end - t_aud_ms,
        "stop_reason": reason,
        "stop_reason_text": reasons.get(reason, reason) + ("" if samples else NO_WINDOW),
        "settled": reason == "settled",
        "settled_t_ms": fl.get("settled_t_ms"),
        "first_swing_tip_mm": sw_tip, "first_swing_nock_mm": sw_nock,
        "end_tip_amplitude_mm": end_tip, "end_nock_amplitude_mm": end_nock,
        "end_tip_fraction": end_tip / sw_tip if (end_tip is not None and sw_tip > 0) else None,
        "end_nock_fraction": end_nock / sw_nock if (end_nock is not None and sw_nock > 0) else None,
        "beta_min_mm": float(h["beta_mm"][m].min()) if m.any() else None,
        "nock_s_min_mm": float(h["s_mm"][m].min()) if m.any() else None,
        "peaks_after_audited_end": peaks,
        "peaks_basis": "over every 10 us record after BAL-03's end (a 200 us sample can sit below them)",
        "energy_residual_max_J": float(r.residual_after_stop_max_J),
        "energy_residual_before_J": float(r.energy_residual_max_J),
        "residual_tol_J": float(fl["residual_tol_J"]),
        "flags": {k: v for k, v in fl.items() if isinstance(v, (int, float, str, bool)) or v is None},
        "seam_vs_bal03": {k: (int(v) if k == "n" else float(v)) for k, v in seam.items()},
        "dt_us": dt_us, "dt_after_us": dt_after_us, "ea_N": float(f.ea), "bolt_gr": bolt_gr,
        "n_samples": len(samples), "sample_step_us": [FINE_STEP_US, STEP_US], "fine_ms": FINE_MS,
        "provenance": ("simulated on assumed inputs, past BAL-03's audited end; " + DRY_ASSUMED) if solved else (
                       "simulated on assumed inputs, past BAL-03's audited end: no audit covers these samples; past "
                       "brace (beta < 0) the cam and limb-tip poses are BAL-03's linear extrapolation (audited to "
                       "beta -1.6 mm only)"),
        "beta_audited_mm": BETA_AUDITED_MM,
        "open_finding": DRY_OPEN_FINDING if dry and not solved else None,
    }
    if solved:
        up = [i for smp in tl if smp["beta_mm"] >= 0.0 and (i := idx.get(int(round(float(smp["time_s"]) * 1e5)))) is not None]
        ref = {int(round(float(smp["time_s"]) * 1e5)): smp for smp in tl}
        first = (t_s > t_aud) & (t_s <= t_s[np.argmax((t_s > t_aud) & (h["beta_mm"] > 0.0))])  # the bow back at brace
        summary.update(
            past_brace_poses="solved", beta_solved_mm=float(f.wrap["beta"][0]), not_modelled=DRY_ASSUMED,
            # up to the bow's own arrival at brace the two runs are the same model; after it the poses differ
            seam_to_bow_brace_Tp_N=max(abs(h["Tp_N"][i] - ref[int(round(t_s[i] * 1e5))]["Tp_N"]) for i in up),
            first_stop_peaks_N={k: float(v) for k, v in r.stop_peaks.items()},
            slack_ms=float((h["Tp_N"][m] <= 0.0).sum() * 10e-3), first_stop_end_ms=float(t_s[first][-1] * 1e3),
            sample_rule=f"every {FINE_STEP_US:g} us while the nock is faster than {DRY_FAST_MPS:g} m/s, else {STEP_US:g} us, and the instants of the highest loads")
    return {"samples": samples, "summary": summary}
