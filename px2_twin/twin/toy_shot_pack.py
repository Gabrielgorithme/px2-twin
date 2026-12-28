"""TOY-SHOT-REF: Play mode's baked shot. The shot sim's own run per bolt weight, stored for replay by time.

Gabriel 12-14: "once the nut slips against the sear, there's no going back so it can stay fully baked". From the break
on, nothing the user does can change the shot, so Play replays the audited sim's own run for the chosen bolt
(docs/twin/TOY_PLAN.md section 0). Nothing here is physics: every number is the output of

- ``shot_dynamics.model.simulate`` (BAL-03), called exactly as ``shot_dynamics.sim.rerun_shot`` calls it (same
  Fields, energy, latched x, ``simulate_kwargs(dt_us)``): release to BAL-03's end (``t_end``; dry fire: the nock's
  brace crossing), its history recorded every 10 us (``record_every_us`` default, the "full rate");
- ``shot_dynamics.ringdown.ringdown`` (TWIN-RING), the sim's own function run unchanged on a copy of its globals whose
  ``simulate_losses`` keeps the run it returns (``_ringdown_with_history``), so the 10 us records after BAL-03's end
  are available without running it twice; its summary (settle rule, stop reason, peaks) is served as it returns it;
- the family table the shot sim reads (``Fields.tab``: axle, cam and tip angles, load directions, on beta) and the
  family's own solved points (limb shape, tangent points, limb stress and strain), for the shapes.

What is stored per bolt (``series``): a subset of the 10 us records (``t``), chosen by measurement (``choose_samples``):
starting from every k-th record (k measured, ``K_CANDIDATES``), a record is added inside any interval where replay
misses a tolerance at a dropped record, until none does. Tolerances (acceptance): nock, bolt and beta within 0.01 mm,
speeds within 0.01 m/s, every load within 0.1 % of its peak over the run. Peaks are stored as per-column knots at the
sim's exact peak times (the sim evaluates peaks every 0.5 us step, between records), so replay returns each peak at
its time exactly. Events (taut, separations, exit, stop peaks, end, ring-down end) are stored at the sim's times.

``replay(pack, t)`` is plain Python, written to be ported line by line: binary search on ``t``, cubic Hermite for a
column that names its ``rate`` column, linear otherwise, ``step`` for the contact flag, the column's knots inserted.
"""

from __future__ import annotations

import json
import math
import os
import threading
import time
import types
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.core.bolt_estimate import best_estimate

TOY_SHOT_VERSION = "1.1.0"   # 1.1.0: the nut and sear driven by this shot's string (``release``)
GRAIN_G = 0.06479891
GRID_GR = tuple(float(g) for g in range(100, 601, 10))
REFERENCE_GR = (154.0, 250.0, 400.0)  # shot_dynamics.sim.BOLTS_GR
REC_US = 10.0                          # simulate's record_every_us default: the full-rate history
RELEASE_KEEP_MS, TIMELINE_US = 2.5, 50.0   # the release (longest measured 2.44 ms), and shot_dynamics.sim.TIMELINE_STEP_US
K_CANDIDATES = (5, 10, 20, 50)    # measured on 154 gr: k 1 / 2 / 4 / 10 / 20 gave 14245 / 8004 / 5249 / 3946 / 3666 samples
QUANT = 20.0                           # a column is stored at a decimal step <= its tolerance / QUANT (t: full float64)
FD_RATE_LOADS = False                  # measured: Hermite on a central-difference rate made the 154 gr series 1.5x larger

# what the timeline's shot sample carries, as series columns (unit, kind, source, basis)
_H = "shot history (BAL-03 model.simulate; past BAL-03's end: ringdown.py's run of the same equations)"
COLS: dict[str, tuple[str, str, str]] = {
    "s_mm": ("mm", "position", "nock draw from brace, + rearward (the timeline's nock_B x = x_brace - s)"),
    "bolt_s_mm": ("mm", "position", "bolt nock end, same axis (bolt_x_B = x_brace - bolt_s)"),
    "beta_mm": ("mm", "position", "bow coordinate: string paid out per half from brace"),
    "v_nock_mps": ("m/s", "speed", "nock speed, forward positive"),
    "v_bolt_mps": ("m/s", "speed", "bolt speed, forward positive"),
    "beta_dot_mps": ("m/s", "speed", "d beta / dt: central difference of the 10 us beta records (derived; the sim "
                                     "does not record it)"),
    "Tp_N": ("N", "load", "primary string tension per half"),
    "Ts_N": ("N", "load", "cable tension per cable"),
    "cam_x_N": ("N", "load", "strings on the left cam, x"),
    "cam_y_N": ("N", "load", "strings on the left cam, y"),
    "cam_N": ("N", "load", "strings on the left cam, magnitude (hypot of the two records; derived)"),
    "pin_x_N": ("N", "load", "left cam on its axle pin, x"),
    "pin_y_N": ("N", "load", "left cam on its axle pin, y"),
    "pin_N": ("N", "load", "left cam on its axle pin (the sim's axle load)"),
    "clamp_x_N": ("N", "load", "tip assembly on the limb at the clamp, x"),
    "clamp_y_N": ("N", "load", "tip assembly on the limb at the clamp, y"),
    "clamp_N": ("N", "load", "tip assembly on the limb at the clamp"),
    "delta_mm": ("mm", "strain", "string stretch (elastic string and cable in series)"),
    "bow_PE_J": ("J", "energy", "bow potential energy above brace, Uc(beta) - U_brace from the family table the "
                                "sim reads (Fields.tab)"),
    "E_residual_J": ("J", "energy", "the sim's energy residual E(t) + losses - E(0)"),
    "contact": ("-", "flag", "1 while the bolt is on the string"),
}
LOADS = [k for k, v in COLS.items() if v[1] == "load"]
# DRYFIRE-RING, dry fire only: the nock runs far from the bow's static draw, so the string is drawn to where it leaves the
# cam for that nock, not to the static family's tangent point (bow table)
DRY_COLS: dict[str, tuple[str, str, str]] = {
    "tangent_x_mm": ("mm", "drawn", "where the string leaves the left cam, x in frame B (up to brace the static family's "
                                    "tangent point, then the dry-fire run's own)"),
    "tangent_y_mm": ("mm", "drawn", "where the string leaves the left cam, y in frame B"),
}


def cols_in(full: dict[str, Any]) -> dict[str, tuple[str, str, str]]:
    """COLS, and DRY_COLS where the run carries them (a dry fire)."""
    return {**COLS, **{k: v for k, v in DRY_COLS.items() if k in full}}


# Hermite: column -> (rate column, scale from the rate column's unit to the column's unit per second)
HERMITE = {"s_mm": ("v_nock_mps", -1e3), "bolt_s_mm": ("v_bolt_mps", -1e3), "beta_mm": ("beta_dot_mps", 1e3)}
# the sim's peak names -> columns (ShotRow stop_peaks / stroke_peaks keys)
PEAK_COL = {"Tp": "Tp_N", "Ts": "Ts_N", "cam": "cam_N", "pin": "pin_N", "clamp": "clamp_N"}
# (limb_end is a BAL-03 history column the ring-down run does not record and the timeline sample does not carry: not
# served per sample; its peaks are in the headline row)

NOT_MODELLED = ("BAL-03 is lumped, an upper estimate (SHOT-FLEX, 154 gr, efficiency): limb modes -0.0017, distributed "
                "string -0.0085, axle friction -0.0177, hysteresis -0.0036, and an assumed unmodelled -0.045. Instant "
                "release: the nut and sear opening (TRIG-STOPS release model, driven by this shot's string) does not act back on the shot. Past brace "
                "the cam and tip poses are BAL-03's linear extrapolation in beta (audited to beta -1.6 mm) and the "
                "limb shape, tangent points and limb stress are held at their brace values.")
DRY_AFTER = ("Dry fire: the baked run goes past the string's first stop, through the slack string's rebounds, to where "
             "ringdown.py ends it (its stop reason, served in ring.summary); then a display blend to rest (no sim). In the "
             "run, the string's damping is assumed and is its only loss, so the real bow settles sooner; a slack string is "
             "drawn straight. The string leaving the cam tracks, the string or parts hitting each other (its path crosses "
             "the BoltGuide's front cradle, 1.3 mm deep) and anything breaking are not modelled.")


def tolerances(full: dict[str, np.ndarray], e_shot: float) -> dict[str, float]:
    """Acceptance tolerances per column (never looser): positions 0.01 mm, speeds 0.01 m/s, loads 0.1 % of their peak
    over the run, string stretch 0.1 % of its peak (floor 0.001 mm), energies 0.1 % of the shot energy."""
    tol = {}
    for k, (unit, kind, _) in cols_in(full).items():
        if kind == "position":
            tol[k] = 0.01
        elif kind == "drawn":
            tol[k] = 0.1
        elif kind == "speed":
            tol[k] = 0.01
        elif kind == "load":
            tol[k] = 1e-3 * float(np.max(np.abs(full[k])))
        elif kind == "strain":
            tol[k] = max(1e-3 * float(np.max(np.abs(full[k]))), 1e-3)
        elif kind == "energy":
            tol[k] = 1e-3 * e_shot
        else:
            tol[k] = 0.0
    return tol


# ---------------------------------------------------------------------------------------------------------------
# the sim's runs

def _ringdown_with_history(f: Any, setup: Any, base: dict[str, Any], bolt_gr: float | None) -> tuple[dict, Any]:
    """ringdown.ringdown run unchanged; its call to simulate_losses is kept (a copy of its globals, so other threads
    calling ringdown are untouched). Returns (ringdown's own answer, the LossResult with its 10 us history)."""
    from px2_twin.sims.shot_dynamics import ringdown as RD

    box: dict[str, Any] = {}

    def keep(*a: Any, **k: Any) -> Any:
        box["r"] = RD.simulate_losses(*a, **k)
        return box["r"]

    g = dict(RD.ringdown.__globals__)
    g["simulate_losses"] = keep
    fn = types.FunctionType(RD.ringdown.__code__, g, "ringdown", RD.ringdown.__defaults__, RD.ringdown.__closure__)
    fn.__kwdefaults__ = RD.ringdown.__kwdefaults__
    return fn(f, setup, base, bolt_gr), box["r"]


def run_setting(service: Any, name: str, bolt_gr: float | None, ea_kN: float) -> dict[str, Any]:
    """The shot sim's run and its ring-down for one setting, on the service's warmed build (its cached family and
    Fields). The ShotResult comes from the same ``simulate`` call ``rerun_shot`` makes; the output dict handed to the
    ring-down is assembled as ``rerun_shot`` assembles it (``test_toy_shot_pack`` checks the row against
    ``rerun_shot``'s and the run's own rows)."""
    from px2_twin.sims.shot_dynamics.model import simulate
    from px2_twin.sims.shot_dynamics.sim import _row, simulate_kwargs, timeline
    from px2_twin.twin.ring import setting_fields

    b = service.warm(name)
    base = b.res.sims["shot_dynamics"]
    ea_n = float(ea_kN) * 1e3
    with service._solve:  # the per-build caches (Fields per EA, ring table) are filled under the service's lock
        f = service._fields(b, ea_n)
        table, dry_t = (None, service._dry_table(b)) if bolt_gr is None else (service._ring_table(b), None)
        rf = setting_fields(b.setup, ea_n, bolt_gr, table, dry_t, b.ring_fields)
    e_shot, x_l = float(base["E_shot_J"]), float(base["latched_string_x_B"])
    tl0 = (base.get("timeline") or base.get("dry_fire_timeline") or [{}])[0]
    z_l = tl0.get("nock_B", [None, None, None])[2]
    se = b.res.sims.get("shot_energy") or {}
    e_bal02 = float(se["E_shot_J"]) if se.get("E_shot_J") is not None else None
    bal02 = {round(float(r["bolt_gr"])): float(r["v_mps"]) for r in se.get("rows", [])}
    e_ratio = (e_bal02 / e_shot) if (e_bal02 and e_shot) else None
    kw = simulate_kwargs(float(base["dt_us"]))
    t0 = time.perf_counter()
    r = simulate(f, 0.0 if bolt_gr is None else float(bolt_gr) * GRAIN_G, e_shot, x_l, **kw)
    t_sim = time.perf_counter() - t0
    out = dict(base)
    out.update(ea_N=float(f.ea), rows=[], timeline=[], timeline_bolt_gr=None)
    if bolt_gr is None:
        row = _row(r, {}, None).model_dump()
        out.update(dry_fire=row, dry_fire_timeline=[s.model_dump() for s in timeline(f, r, z_l)])
    else:
        row = _row(r, bal02, e_ratio).model_dump()
        out.update(rows=[row], timeline_bolt_gr=float(bolt_gr), timeline=[s.model_dump() for s in timeline(f, r, z_l)])
    t0 = time.perf_counter()
    ring, rr = _ringdown_with_history(rf, b.setup, out, bolt_gr)
    t_ring = time.perf_counter() - t0
    return {"r": r, "row": row, "out": out, "ring": ring, "ring_run": rr, "f": f, "setup": b.setup,
            "f_bow": rf if bolt_gr is None else f,  # the bow table's Fields: a dry fire's has the solved past-brace poses
            "e_shot": e_shot, "z_l": z_l, "t_sim_s": t_sim, "t_ring_s": t_ring, "ea_kN": float(ea_kN),
            "bolt_gr": bolt_gr, "build": name, "build_key": b.key, "dt_us": float(base["dt_us"])}


# ---------------------------------------------------------------------------------------------------------------
# full-rate series

def _cols_of(h: dict[str, list[float]], f: Any) -> dict[str, np.ndarray]:
    c = {k: np.asarray(h[k], float) for k in ("t_s", "s_mm", "bolt_s_mm", "v_nock_mps", "v_bolt_mps", "beta_mm",
                                              "Tp_N", "Ts_N", "cam_x_N", "cam_y_N", "pin_x_N", "pin_y_N", "pin_N",
                                              "clamp_x_N", "clamp_y_N", "clamp_N", "delta_mm",
                                              "contact", "E_residual_J")}
    c["cam_N"] = np.hypot(c["cam_x_N"], c["cam_y_N"])
    t = c["t_s"]
    c["beta_dot_mps"] = (np.gradient(c["beta_mm"], t) * 1e-3 if len(t) > 2
                         else np.zeros_like(t))  # mm/s -> m/s
    iuc = f.ix["Uc"]
    ub = f.fam.U_brace
    c["bow_PE_J"] = np.array([f.bow(float(bb))[iuc] - ub for bb in c["beta_mm"]])
    return c


def _tangent_cols(f: Any, c: dict[str, np.ndarray], own: bool) -> dict[str, np.ndarray]:
    """DRY_COLS of one run's records: the static family's tangent point at beta (the timeline's rule, brace value held
    past brace), or ``own``: ringdown.string_tangent at (beta, s)."""
    if own:
        from px2_twin.sims.shot_dynamics.ringdown import string_tangent

        xy = string_tangent(f, c["beta_mm"], c["s_mm"])
    else:
        fam_xy = np.array([p["primary_tangent_xy"] for p in f.fam.pts], float)
        xy = np.c_[tuple(np.interp(np.maximum(c["beta_mm"], 0.0), f.beta, fam_xy[:, k]) for k in (0, 1))]
    return {"tangent_x_mm": xy[:, 0], "tangent_y_mm": xy[:, 1]}


def full_series(raw: dict[str, Any]) -> dict[str, Any]:
    """The 10 us records, release to the end of the ring-down: BAL-03's history to its end, then the ring-down run's
    records after it. ``seg`` 0 / 1 says which run a record is from (the seam is measured by ringdown.py itself)."""
    r, rr, f = raw["r"], raw["ring_run"], raw["f"]
    a = _cols_of(r.history, f)
    b_all = _cols_of(rr.history, raw["f_bow"])
    if raw["bolt_gr"] is None:
        a.update(_tangent_cols(f, a, False))
        b_all.update(_tangent_cols(raw["f_bow"], b_all, True))
    t_aud = float(raw["ring"]["summary"]["audited_end_ms"]) * 1e-3
    keep_a = a["t_s"] <= t_aud + 1e-12
    keep_b = b_all["t_s"] > max(t_aud, float(a["t_s"][keep_a][-1])) + 1e-12
    full = {k: np.concatenate([a[k][keep_a], b_all[k][keep_b]]) for k in a}
    full["seg"] = np.concatenate([np.zeros(int(keep_a.sum()), int), np.ones(int(keep_b.sum()), int)])
    # rates: per segment (a central difference never straddles the seam)
    for s in (0, 1):
        m = full["seg"] == s
        if m.sum() > 2:
            full["beta_dot_mps"][m] = np.gradient(full["beta_mm"][m], full["t_s"][m]) * 1e-3
    return full


def _rate_cols(full: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Derived rates of the loads (N/s): central difference of the 10 us records, per segment."""
    out = {}
    for k in LOADS:
        d = np.zeros_like(full[k])
        for s in (0, 1):
            m = full["seg"] == s
            if m.sum() > 2:
                d[m] = np.gradient(full[k][m], full["t_s"][m])
        out["d_" + k] = d
    return out


def decimals_for(tol: float) -> int:
    """Decimal places so that the stored step 10^-d is at most tol / QUANT (contact flag: 0)."""
    if not tol > 0:
        return 0
    return max(0, int(math.ceil(-math.log10(tol / QUANT))))


def _q(v: np.ndarray, dec: int) -> np.ndarray:
    return np.round(np.asarray(v, float), dec)


# ---------------------------------------------------------------------------------------------------------------
# replay (vectorised for the measurement; replay() below is the portable one)

def _hermite(v0, v1, d0, d1, h, u):
    u2 = u * u
    u3 = u2 * u
    return ((2 * u3 - 3 * u2 + 1) * v0 + (u3 - 2 * u2 + u) * h * d0 + (-2 * u3 + 3 * u2) * v1
            + (u3 - u2) * h * d1)


def _interp_many(T: np.ndarray, V: np.ndarray, D: np.ndarray | None, ts: np.ndarray, mode: str) -> np.ndarray:
    i = np.clip(np.searchsorted(T, ts, side="right") - 1, 0, len(T) - 2)
    h = T[i + 1] - T[i]
    u = np.clip((ts - T[i]) / h, 0.0, 1.0)
    if mode == "step":
        return np.where(u >= 1.0, V[i + 1], V[i])
    if mode == "hermite":
        return _hermite(V[i], V[i + 1], D[i], D[i + 1], h, u)
    return V[i] + (V[i + 1] - V[i]) * u


def _with_knots(T, V, D, knots):
    """Merge a column's knots (t, v, d) into its own copy of the axis."""
    if not knots:
        return T, V, D
    kt = np.array([k[0] for k in knots])
    kv = np.array([k[1] for k in knots])
    kd = np.array([k[2] for k in knots])
    TT = np.concatenate([T, kt])
    o = np.argsort(TT, kind="stable")
    VV = np.concatenate([V, kv])[o]
    DD = np.concatenate([D if D is not None else np.zeros_like(V), kd])[o]
    return TT[o], VV, DD


def replay_many(pack: dict[str, Any], ts: np.ndarray, cols: list[str] | None = None) -> dict[str, np.ndarray]:
    s = pack["series"]
    T = np.asarray(s["t"], float)
    out = {}
    for name in cols or list(s["columns"]):
        c = s["columns"][name]
        V = np.asarray(c["values"], float)
        D = None
        if c["interp"] == "hermite":
            D = np.asarray(s["columns"][c["rate"]]["values"], float) * float(c.get("rate_scale", 1.0))
        TT, VV, DD = _with_knots(T, V, D, c.get("knots"))
        out[name] = _interp_many(TT, VV, DD, ts, c["interp"])
    return out


def replay(pack: dict[str, Any], t: float) -> dict[str, float]:
    """Every series column at time t (s) after the break. Plain Python, to be ported line by line:
    1. clamp t to [t_first, t_last]; binary search for i with t[i] <= t < t[i+1];
    2. per column: if a knot of the column lies strictly inside (t[i], t[i+1]), the interval is split at it (the
       knot is the sim's peak at its exact time, with its rate);
    3. 'hermite': cubic Hermite with the rate column's values times rate_scale; 'linear'; 'step': the left value
       (the right one at the right end)."""
    s = pack["series"]
    T = s["t"]
    n = len(T)
    if t <= T[0]:
        t = T[0]
    if t >= T[n - 1]:
        t = T[n - 1]
    lo, hi = 0, n - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if T[mid] <= t:
            lo = mid
        else:
            hi = mid
    i = lo
    out: dict[str, float] = {}
    for name, c in s["columns"].items():
        v = c["values"]
        mode = c["interp"]
        t0, t1, v0, v1 = T[i], T[i + 1], v[i], v[i + 1]
        d0 = d1 = 0.0
        if mode == "hermite":
            rv = s["columns"][c["rate"]]["values"]
            sc = c.get("rate_scale", 1.0)
            d0, d1 = rv[i] * sc, rv[i + 1] * sc
        for k in c.get("knots") or ():
            if t0 < k[0] < t1:
                if t < k[0]:
                    t1, v1, d1 = k[0], k[1], k[2]
                else:
                    t0, v0, d0 = k[0], k[1], k[2]
        h = t1 - t0
        u = (t - t0) / h if h > 0 else 0.0
        if u < 0.0:
            u = 0.0
        if u > 1.0:
            u = 1.0
        if mode == "step":
            out[name] = v1 if u >= 1.0 else v0
        elif mode == "hermite":
            u2 = u * u
            u3 = u2 * u
            out[name] = ((2 * u3 - 3 * u2 + 1) * v0 + (u3 - 2 * u2 + u) * h * d0 + (-2 * u3 + 3 * u2) * v1
                         + (u3 - u2) * h * d1)
        else:
            out[name] = v0 + (v1 - v0) * u
    return out


# ---------------------------------------------------------------------------------------------------------------
# choosing the stored samples

def _peak_knots(raw: dict[str, Any], full: dict[str, np.ndarray]) -> dict[str, list[list[float]]]:
    """The sim's peaks at their exact times (each evaluated by the sim at a 0.5 us step), as (t s, value, rate 0)
    knots of their column. Peaks that sit on a record are records already (not repeated): see _on_record_peaks."""
    return _split_peaks(raw, full)[0]


def _on_record_peaks(raw: dict[str, Any], full: dict[str, np.ndarray]) -> dict[str, list[tuple[int, float]]]:
    """The sim's peaks that sit exactly on a 10 us record, as (record index, the sim's unrounded peak value) per
    column: _build_series stores that value at that record instead of the column's quantised one (MAINRED-1219)."""
    return _split_peaks(raw, full)[1]


def _split_peaks(raw: dict[str, Any], full: dict[str, np.ndarray]
                 ) -> tuple[dict[str, list[list[float]]], dict[str, list[tuple[int, float]]]]:
    row = raw["row"]
    ks: dict[str, list[tuple[float, float]]] = {}

    def add(col: str, t_ms: float | None, v: float | None) -> None:
        if t_ms is None or v is None or not math.isfinite(v):
            return
        ks.setdefault(col, []).append((float(t_ms) * 1e-3, float(v)))

    add("Tp_N", row.get("Tp_peak_t_ms"), row.get("Tp_peak_N"))
    add("Ts_N", row.get("Ts_peak_t_ms"), row.get("Ts_peak_N"))
    add("pin_N", row.get("axle_peak_t_ms"), row.get("axle_peak_N"))
    add("clamp_N", row.get("clamp_peak_t_ms"), row.get("clamp_peak_N"))
    r = raw["r"]
    add("cam_N", r.cam_load_peak_t_ms, r.cam_load_peak_N)
    add("Ts_N", r.Ts_min_t_ms, r.Ts_min_N)
    for grp, tgrp in (("stop_peaks", "stop_peaks_t_ms"), ("stroke_peaks", "stroke_peaks_t_ms")):
        for k, v in (row.get(grp) or {}).items():
            if k in PEAK_COL and v:
                add(PEAK_COL[k], (row.get(tgrp) or {}).get(k), v)
    T = full["t_s"]
    out: dict[str, list[list[float]]] = {}
    on_rec: dict[str, list[tuple[int, float]]] = {}
    for col, lst in ks.items():
        seen = set()
        for t, v in sorted(lst):
            key = round(t * 1e9)
            if key in seen:
                continue
            seen.add(key)
            j = int(np.argmin(np.abs(T - t)))
            if abs(T[j] - t) < 1e-10:
                on_rec.setdefault(col, []).append((j, v))  # on a record: that record is kept (_forced), unrounded
                continue
            out.setdefault(col, []).append([t, v, 0.0])
    return out, on_rec


def _peak_times_ms(raw: dict[str, Any]) -> list[float]:
    row, r = raw["row"], raw["r"]
    out = [row.get("Tp_peak_t_ms"), row.get("Ts_peak_t_ms"), row.get("axle_peak_t_ms"), row.get("clamp_peak_t_ms"),
           r.cam_load_peak_t_ms, r.Ts_min_t_ms]
    for tgrp in ("stop_peaks_t_ms", "stroke_peaks_t_ms"):
        out += list((row.get(tgrp) or {}).values())
    return [float(t) for t in out if t is not None]


def _forced(full: dict[str, np.ndarray], ring: dict[str, Any], peak_times_ms: list[float] = ()) -> np.ndarray:
    n = len(full["t_s"])
    m = np.zeros(n, bool)
    m[0] = m[-1] = True
    seg = full["seg"]
    ch = np.nonzero(np.diff(seg) != 0)[0]
    m[ch] = m[ch + 1] = True
    c = full["contact"]
    ch = np.nonzero(np.diff(c) != 0)[0]
    m[ch] = m[ch + 1] = True                    # both sides of every separation / re-contact (rates jump there)
    for p in ((ring.get("summary") or {}).get("peaks_after_audited_end") or {}).values():
        j = int(np.argmin(np.abs(full["t_s"] - float(p["t_ms"]) * 1e-3)))
        m[j] = True                             # the ring-down's peaks are records
    for t_ms in peak_times_ms:                  # a BAL-03 peak that falls on a record is that record
        j = int(np.argmin(np.abs(full["t_s"] - t_ms * 1e-3)))
        if abs(full["t_s"][j] - t_ms * 1e-3) < 1e-10:
            m[j] = True
    # while the nut and sear open the timeline stops at its own 50 us samples (timeline_gaps.extra_keys): those records
    # are kept, so that both show one number there (the string's 14.6 N dip at 1.45 ms was replayed 1.2 % high)
    t = np.round(full["t_s"] * 1e6 / REC_US, 6)
    m[(full["t_s"] <= RELEASE_KEEP_MS * 1e-3) & (t % (TIMELINE_US / REC_US) == 0)] = True
    return m


def _build_series(full, keep, knots, rates, use_load_rates: bool, tol: dict[str, float],
                  on_record: dict[str, list[tuple[int, float]]] | None = None) -> dict[str, Any]:
    """The stored series: the kept records at their column's quantisation, except that a sim peak sitting exactly on
    a kept record (``on_record``, from _on_record_peaks) is stored there unrounded, as a knot would be."""
    idx = np.nonzero(keep)[0]
    T = full["t_s"][idx]
    pos = {int(j): i for i, j in enumerate(idx)}
    cols: dict[str, Any] = {}
    for k, (unit, kind, basis) in cols_in(full).items():
        dec = decimals_for(tol[k])
        vals = _q(full[k][idx], dec)
        for j, v in (on_record or {}).get(k, ()):
            if int(j) in pos:
                vals[pos[int(j)]] = float(v)
        c: dict[str, Any] = {"unit": unit, "kind": kind, "basis": basis, "decimals": dec,
                             "values": vals.tolist()}
        if k in HERMITE:
            c.update(interp="hermite", rate=HERMITE[k][0], rate_scale=HERMITE[k][1])
        elif k == "contact":
            c["interp"] = "step"
        elif kind == "load" and use_load_rates:
            c.update(interp="hermite", rate="d_" + k, rate_scale=1.0)
        else:
            c["interp"] = "linear"
        if k in knots:
            c["knots"] = knots[k]
        cols[k] = c
    if use_load_rates:
        for k in LOADS:
            cols["d_" + k] = {"unit": "N/s", "kind": "rate", "interp": "linear", "basis":
                              f"d {k} / dt: central difference of the 10 us records (derived), for the Hermite only",
                              "values": _q(rates["d_" + k][idx], 0).tolist()}
    return {"t": T.tolist(), "columns": cols}


def measure(pack_like: dict[str, Any], full: dict[str, np.ndarray], tol: dict[str, float]) -> dict[str, dict]:
    """Replay at every full-rate record against the record: max error per column, where, and the tolerance."""
    ts = full["t_s"]
    cols = cols_in(full)
    got = replay_many(pack_like, ts, list(cols))
    out = {}
    for k in cols:
        e = np.abs(got[k] - full[k])
        j = int(np.argmax(e))
        out[k] = {"measured": float(e[j]), "bound": float(tol[k]), "at_t_ms": float(ts[j] * 1e3),
                  "unit": cols[k][0]}
    return out


def choose_samples(full: dict[str, np.ndarray], raw: dict[str, Any], k: int, use_load_rates: bool = FD_RATE_LOADS,
                   max_iter: int = 60) -> tuple[np.ndarray, dict[str, Any], dict]:
    """Every k-th record plus the forced ones, then refined: in every stored interval where a dropped record misses
    a tolerance (replayed from the stored, quantised values), the worst record is added. Ends when none misses."""
    tol = tolerances(full, raw["e_shot"])
    knots, on_rec = _split_peaks(raw, full)
    rates = _rate_cols(full) if use_load_rates else {}
    n = len(full["t_s"])
    keep = _forced(full, raw["ring"], _peak_times_ms(raw))
    keep[::k] = True
    ts = full["t_s"]
    names = [c for c in cols_in(full) if tol[c] > 0] + ["contact"]
    for _ in range(max_iter):
        ser = _build_series(full, keep, knots, rates, use_load_rates, tol, on_rec)
        got = replay_many({"series": ser}, ts, names)
        worst = np.zeros(n)
        for c in names:
            e = np.abs(got[c] - full[c])
            worst = np.maximum(worst, e / tol[c] if tol[c] > 0 else np.where(e > 0, np.inf, 0.0))
        worst[keep] = 0.0
        bad = worst > 1.0
        if not bad.any():
            break
        idx = np.nonzero(keep)[0]
        cell = np.searchsorted(idx, np.arange(n), side="right") - 1
        # the worst record of every interval that misses
        order = np.lexsort((-worst, cell))
        first = np.ones(n, bool)
        first[1:] = cell[order][1:] != cell[order][:-1]
        pick = order[first & bad[order]]
        keep[pick] = True
    ser = _build_series(full, keep, knots, rates, use_load_rates, tol, on_rec)
    return keep, ser, measure({"series": ser}, full, tol)


# ---------------------------------------------------------------------------------------------------------------
# bow table on beta (shapes)

POSE_GROUPS = {"axle_xy_B": ("axle_x_B", "axle_y_B"), "cam_phi_deg": ("cam_phi_deg", "Uc_J"), "tip_deg": ("tip_deg",),
               "u_primary_xy": ("u_primary_x", "u_primary_y"), "u_secondary_xy": ("u_secondary_x", "u_secondary_y")}


def _sub_axis(tab: Any, beta_lo: float, beta_hi: float, stride: int) -> tuple[int, int, int]:
    """Nodes i0, i0 + stride, ..., i0 + m stride of the sim's table covering [beta_lo, beta_hi], the brace node among
    them (the sim's table has one: its columns kink there)."""
    i0 = max(0, int(math.floor((beta_lo - tab.x0) / tab.h)) - 1)
    i1 = min(tab.n, int(math.ceil((beta_hi - tab.x0) / tab.h)) + 1)
    ib = int(round((0.0 - tab.x0) / tab.h))
    if 0 <= ib <= tab.n:
        i0 = max(ib % stride, ib - stride * int(math.ceil((ib - i0) / stride)))
    m = max(1, int(math.ceil((i1 - i0) / stride)))
    while i0 + m * stride > tab.n and m > 1:
        m -= 1
    return i0, m, stride


def bow_table(raw: dict[str, Any], beta_lo: float, beta_hi: float, h_shape: float | None = None,
              strides: dict[str, int] | None = None) -> dict[str, Any]:
    """The bow's shapes during the shot, on beta.

    ``poses``: the shot sim's own table (``Fields.tab``, uniform, linear: the numbers ``f.bow`` reads), every column
    on its own uniform axis of every ``stride``-th node of the sim's table covering [beta_lo, beta_hi] (stride 1:
    exactly the sim's numbers; larger: chosen per column group by measurement against the timeline, ``attach_bow``):
    axle x/y, cam phi, tip angle, load directions, Uc.
    ``shapes``: the family's solved points (limb centreline, primary and secondary tangent points, limb stress and
    strain) resampled on a uniform grid of spacing ``h_shape`` from brace to beta_hi; the timeline interpolates
    those linearly between the family's own points at max(beta, 0): past brace the brace values are held (the
    timeline's rule, marked ``held_below_beta``: 0)."""
    f = raw["f_bow"]
    fam = f.fam
    tab = f.tab
    ix = f.ix
    strides = strides or {}
    names = {"axle_x_B": ("axx", "mm"), "axle_y_B": ("axy", "mm"), "cam_phi_deg": ("phi", "deg"),
             "tip_deg": ("tip", "deg"), "u_primary_x": ("upx", "-"), "u_primary_y": ("upy", "-"),
             "u_secondary_x": ("usx", "-"), "u_secondary_y": ("usy", "-"), "Uc_J": ("Uc", "J")}
    cols = {}
    for g, members in POSE_GROUPS.items():
        i0, m, st = _sub_axis(tab, beta_lo, beta_hi, int(strides.get(g, 1)))
        for k in members:
            c, u = names[k]
            cols[k] = {"unit": u, "x": {"x0": tab.x0 + i0 * tab.h, "h": tab.h * st, "n": m},
                       "stride_of_sim_table": st,
                       "values": [float(v) for v in tab.cols[ix[c]][i0:i0 + m * st + 1:st]]}
    poses = {"x": {"name": "beta_mm", "unit": "mm", "per_column": True},
             "interp": "linear on each column's own uniform axis (x0, h, n); outside it the end slope, as the sim's _Tab",
             "source": "shot_dynamics Fields.tab: the table simulate() reads (f.bow), its own nodes",
             "note": ("u_primary as stored here is the family direction (upx, upy); the timeline's u_primary_xy is its "
                      "negative (model.py: u_primary = -(upx, upy)). Past brace the axle, cam and tip columns are the "
                      + ("solved past-brace poses (dry fire)" if raw["bolt_gr"] is None else
                         "sim's linear extrapolation in beta and the direction columns are held (the sim's ext/hold)")),
             "columns": cols}
    beta_f = np.asarray(f.beta, float)
    limbs = np.array([np.asarray(p["limb_xy"], float) for p in fam.pts])
    ptan = np.array([np.asarray(p["primary_tangent_xy"], float) for p in fam.pts])
    stan = np.array([np.asarray(p["secondary_tangent_xy"], float) for p in fam.pts])
    sig = np.array([float(p["sigma_MPa"]) for p in fam.pts])
    eps = np.array([float(p["strain_pct"]) for p in fam.pts])
    if h_shape is None:
        h_shape = float(np.min(np.diff(beta_f)))
    hi = max(0.0, beta_hi)
    n = max(1, int(math.ceil((hi - 0.0) / h_shape)))
    h_shape = (hi - 0.0) / n if hi > 0 else h_shape
    xs = np.arange(n + 1) * h_shape

    def fam_at(b: np.ndarray, arr: np.ndarray) -> np.ndarray:
        bb = np.maximum(b, 0.0)
        j = np.clip(np.searchsorted(beta_f, bb) - 1, 0, len(beta_f) - 2)
        w = np.clip((bb - beta_f[j]) / (beta_f[j + 1] - beta_f[j]), 0.0, 1.0)
        w = w.reshape((-1,) + (1,) * (arr.ndim - 1))
        return (1.0 - w) * arr[j] + w * arr[j + 1]

    shapes = {"x": {"name": "beta_mm", "unit": "mm", "x0": 0.0, "h": h_shape, "n": n},
              "interp": "linear (uniform); beta below 0: the value at 0 (held, the timeline's rule)",
              "held_below_beta": 0.0,
              "source": "shot_dynamics family points (fam.pts: draw_force's solved states on the nock path), as "
                        "sim.timeline interpolates them",
              "columns": {"limb_xy_B": {"unit": "mm", "shape": list(limbs.shape[1:]),
                                        "values": np.round(fam_at(xs, limbs), 4).reshape(len(xs), -1).tolist()},
                          "primary_tangent_xy_B": {"unit": "mm", "values": np.round(fam_at(xs, ptan), 4).tolist()},
                          "secondary_tangent_xy_B": {"unit": "mm", "values": np.round(fam_at(xs, stan), 4).tolist()},
                          "limb_sigma_MPa": {"unit": "MPa", "values": np.round(fam_at(xs, sig), 4).tolist()},
                          "limb_strain_pct": {"unit": "%", "values": np.round(fam_at(xs, eps), 6).tolist()}}}
    return {"poses": poses, "shapes": shapes}


def _lin_uniform(tab: dict[str, Any], col: str, b: float, hold_below: float | None = None) -> Any:
    """Look-up in a uniform table (index = (x - x0) / h, linear; shapes: per number)."""
    x = tab["columns"][col].get("x") or tab["x"]
    if hold_below is not None and b < hold_below:
        b = hold_below
    u = (b - x["x0"]) / x["h"]
    i = int(math.floor(u))
    i = min(max(i, 0), x["n"] - 1)
    w = u - i
    v = tab["columns"][col]["values"]
    a0, a1 = v[i], v[i + 1]
    if isinstance(a0, list):
        if isinstance(a0[0], list):
            return [[p + w * (q - p) for p, q in zip(r0, r1)] for r0, r1 in zip(a0, a1)]
        return [p + w * (q - p) for p, q in zip(a0, a1)]
    return a0 + w * (a1 - a0)


def bow_at(pack: dict[str, Any], beta: float, t: float | None = None) -> dict[str, Any]:
    """Shapes and poses at beta, as the timeline sample carries them (portable). A dry pack has two tables
    (DRYFIRE-RING): ``bow_launch`` for times t <= its ``until_s`` (BAL-03's run, linear poses past brace), ``bow`` after."""
    la = pack.get("bow_launch")
    bt = la if la and t is not None and t <= la["until_s"] else pack["bow"]
    p, s = bt["poses"], bt["shapes"]
    out = {k: _lin_uniform(p, k, beta) for k in p["columns"]}
    for k in s["columns"]:
        out[k] = _lin_uniform(s, k, beta, hold_below=s["held_below_beta"])
    sh = s["columns"]["limb_xy_B"]["shape"]
    flat = out["limb_xy_B"]
    out["limb_xy_B"] = [[flat[2 * j], flat[2 * j + 1]] for j in range(sh[0])]
    out["past_brace_held"] = beta < s["held_below_beta"]
    return out


def check_bow(pack: dict[str, Any], samples: list[dict[str, Any]]) -> dict[str, Any]:
    """Every timeline shot sample (sim.timeline at 50 us, and the ring-down's samples) against bow_at(its beta):
    T-state (0.1 % of the quantity's excursion over the samples, floors 0.02 mm, 0.02 deg)."""
    keys = {"axle_xy_B": "mm", "cam_phi_deg": "deg", "tip_deg": "deg", "limb_xy_B": "mm",
            "primary_tangent_xy_B": "mm", "secondary_tangent_xy_B": "mm", "limb_sigma_MPa": "MPa",
            "limb_strain_pct": "%", "u_primary_xy": "-", "u_secondary_xy": "-"}
    err = {k: 0.0 for k in keys}
    span: dict[str, list[float]] = {k: [math.inf, -math.inf] for k in keys}
    for smp in samples:
        b = float(smp["beta_mm"])
        g = bow_at(pack, b, float(smp["time_s"]))
        mine = {"axle_xy_B": [g["axle_x_B"], g["axle_y_B"]], "cam_phi_deg": g["cam_phi_deg"], "tip_deg": g["tip_deg"],
                "limb_xy_B": g["limb_xy_B"], "primary_tangent_xy_B": g["primary_tangent_xy_B"],
                "secondary_tangent_xy_B": g["secondary_tangent_xy_B"], "limb_sigma_MPa": g["limb_sigma_MPa"],
                "limb_strain_pct": g["limb_strain_pct"], "u_primary_xy": [-g["u_primary_x"], -g["u_primary_y"]],
                "u_secondary_xy": [g["u_secondary_x"], g["u_secondary_y"]]}
        for k in keys:
            a, ref = np.asarray(mine[k], float), np.asarray(smp[k], float)
            if a.ndim == 2:
                d = float(np.max(np.hypot(*(a - ref).T)))
            else:
                d = float(np.max(np.abs(a - ref)))
            err[k] = max(err[k], d)
            span[k] = [min(span[k][0], float(ref.min())), max(span[k][1], float(ref.max()))]
    floors = {"mm": 0.02, "deg": 0.02}
    out = {}
    for k, unit in keys.items():
        bound = max(1e-3 * (span[k][1] - span[k][0]), floors.get(unit, 0.0))
        out[k] = {"measured": err[k], "bound": bound, "unit": unit, "n": len(samples), "ok": err[k] <= bound}
    return out


# ---------------------------------------------------------------------------------------------------------------
# the pack

def _events(raw: dict[str, Any], full: dict[str, np.ndarray]) -> list[dict[str, Any]]:
    row, r, ring = raw["row"], raw["r"], raw["ring"]["summary"]
    dry = raw["bolt_gr"] is None
    ev = [{"name": "release", "t_ms": 0.0, "what": "the nut lets go (instant release, BAL-03)"}]
    if row.get("t_first_taut_ms"):
        ev.append({"name": "taut", "t_ms": row["t_first_taut_ms"], "what": "string first carries tension after "
                   "release (slack at release while the nock is narrower than the nut)"})
    c, t = full["contact"], full["t_s"]
    for j in np.nonzero(np.diff(c) != 0)[0]:
        ev.append({"name": "separation" if c[j] > c[j + 1] else "recontact",
                   "t_ms": float(t[j + 1] * 1e3), "between_records_ms": [float(t[j] * 1e3), float(t[j + 1] * 1e3)],
                   "what": "the contact flag changes between these two 10 us records; t_ms is the first record after"})
    if not dry:
        ev.append({"name": "exit", "t_ms": row["t_exit_ms"], "v_mps": row["v_bolt_mps"],
                   "what": "the bolt's last separation from the string (the sim's exact time)"})
    if r.at_brace:
        ev.append({"name": "nock_at_brace", "t_ms": r.at_brace.get("t_ms"), "v_mps": r.at_brace.get("v_mps"),
                   "loads_N": {k: v for k, v in r.at_brace.items() if k not in ("t_ms", "v_mps")},
                   "what": "the nock crosses brace (the sim interpolates every load at s = 0 exactly)"})
    for k, tms in (row.get("stop_peaks_t_ms") or {}).items():
        if (row.get("stop_peaks") or {}).get(k):
            ev.append({"name": f"stop_peak_{k}", "t_ms": tms, "value": row["stop_peaks"][k],
                       "what": f"largest {k} while the bow is at or past brace (the string stopping the bow)"})
    ev.append({"name": "end_bal03", "t_ms": ring["audited_end_ms"], "what": ring["audited_end_what"]})
    ev.append({"name": "end", "t_ms": ring["run_end_ms"], "reason": ring["stop_reason"],
               "what": ring["stop_reason_text"]})
    return sorted(ev, key=lambda e: (e["t_ms"] if e["t_ms"] is not None else math.inf))


def _jsonable(x: Any) -> Any:
    if isinstance(x, dict):
        return {k: _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x


def build_pack(raw: dict[str, Any], k: int | None = None, use_load_rates: bool = FD_RATE_LOADS) -> dict[str, Any]:
    t0 = time.perf_counter()
    full = full_series(raw)
    trials = []
    best = None
    for kk in ([k] if k is not None else K_CANDIDATES):
        keep, ser, err = choose_samples(full, raw, kk, use_load_rates)
        nbytes = len(json.dumps(ser, separators=(",", ":")))
        trials.append({"k": kk, "n_samples": int(keep.sum()), "series_bytes": nbytes})
        if best is None or nbytes < best[3]:
            best = (kk, keep, ser, nbytes, err)
    kk, keep, ser, nbytes, err = best
    dry = raw["bolt_gr"] is None
    row = raw["row"]
    ring = raw["ring"]
    pack = {
        "manifest": {
            "build": raw["build"], "build_hash": raw["build_key"], "part": "shot", "toy_shot_version": TOY_SHOT_VERSION,
            "bolt_gr": raw["bolt_gr"], "mode": "dry_fire" if dry else "bolt", "ea_kN": raw["ea_kN"],
            "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sim_versions": _sim_versions(),
            "source": ("shot_dynamics.model.simulate (BAL-03), called as sim.rerun_shot calls it, release to BAL-03's "
                       "end; then shot_dynamics.ringdown.ringdown (TWIN-RING), unchanged, to its own stop rule"),
            "provenance": ("simulated (shot_dynamics BAL-03 + ringdown.py) on assumed inputs (masses, string EA, "
                           "damping, rail friction; limb E as the build labels it); lumped, upper estimate"),
            "accuracy_card": "lumped, upper estimate. " + (NOT_MODELLED if not dry else NOT_MODELLED.split(" Past brace ")[0]
                                                           + " " + DRY_AFTER),
            "not_modelled_after_end": DRY_AFTER if dry else (
                "After the ring-down's end (its stop reason in ring.summary) the twin holds the last state and blends "
                "to rest as the timeline does (a display blend, no sim)."),
            "dt_us": raw["dt_us"], "dt_after_us": ring["summary"].get("dt_after_us"),
            "settle_note": ("the settle time depends on the sim's step (75 / 95 / 125 / 142 ms at 1 / 2 / 0.5 / 0.25 "
                            "us on p2_sized, TWIN-RING); this run uses the twin's own setting, dt_us above; do not "
                            "read the settle time as sharp") if not dry else (
                "the settle time follows from the assumed string damping (zeta 0.05, the run's only loss): the real bow "
                "settles sooner; halving the step moves the run's end by 0.2 ms or less at EA 75-300 kN and 6 ms at 1200 kN "
                "on p2_sized (DRYFIRE-RING)"),
            "seam": {"t_ms": ring["summary"]["audited_end_ms"], "vs_bal03": ring["summary"]["seam_vs_bal03"],
                     "what": ("records up to BAL-03's end are BAL-03's own run; after it, ringdown.py's run of the same "
                              "equations on its wider stretch table (seam measured by ringdown.py: max differences "
                              "over the shared samples)")},
            "full_rate_us": REC_US, "n_full": int(len(full["t_s"])),
            "sampling": {"chosen_k": kk, "n_samples": int(keep.sum()), "trials": trials,
                         "rule": ("every k-th 10 us record, both sides of every separation / re-contact and of the "
                                  "seam, the ring-down's peaks; then, in every stored interval where a dropped record "
                                  "misses its tolerance, its worst record is added, until none does; k is the one "
                                  "giving the smallest series (measured, trials)"),
                         "stored_step": "each column at 10^-decimals <= its tolerance / 20 (column 'decimals'); "
                                        "t as float64",
                         "load_interp": "hermite on a central-difference rate" if use_load_rates else "linear"},
            "replay_error": err,
            "bake_s": None, "bake_sim_s": round(raw["t_sim_s"], 3), "bake_ring_s": round(raw["t_ring_s"], 3),
        },
        "headline": {"row": row, "ring_summary": ring["summary"], "E_shot_J": raw["e_shot"],
                     "best_estimate": best_estimate(raw["bolt_gr"], raw["e_shot"], raw["ea_kN"], row["efficiency"]),
                     "basis": "the sim's own numbers (ShotRow of _row(simulate(...)), ringdown's summary), copied"},
        "events": _events(raw, full),
        "series": ser,
        "bow": None,   # attach_bow
    }
    pack["manifest"]["bake_pack_s"] = round(time.perf_counter() - t0, 3)
    return _jsonable(pack)


def _sim_versions() -> dict[str, str]:
    from px2_twin.sims.shot_dynamics.ringdown import VERSION as RV
    from px2_twin.sims.shot_dynamics.sim import SIM

    return {"shot_dynamics": SIM.version, "ringdown": RV}


BOW_STRIDES = (64, 32, 16, 8, 4, 2, 1)
BOW_H_SHAPE_MM = (2.0, 1.0, 0.5, 0.25, 0.1, 0.05, None)
BOW_MARGIN = 0.5   # the bow table is the coarsest whose error against every timeline sample is <= half of T-state


def attach_bow(pack: dict[str, Any], raw: dict[str, Any]) -> dict[str, Any]:
    """The bow table of this run, as coarse as T-state allows with a factor 2 to spare, measured against every
    timeline shot sample of this run (sim.timeline at 50 us, and the ring-down's samples); the check is stored."""
    if raw["bolt_gr"] is None:  # each run on its own past-brace poses, checked against its own samples
        until = raw["ring"]["summary"]["audited_end_ms"] * 1e-3
        la = _fit_bow({}, {**raw, "f_bow": raw["f"]}, raw["out"]["dry_fire_timeline"], raw["r"].history["beta_mm"])["bow"]
        _fit_bow(pack, raw, raw["ring"]["samples"], raw["ring_run"].history["beta_mm"])
        pack["bow_launch"] = {**la, "until_s": until}
        return pack
    return _fit_bow(pack, raw, list(raw["out"]["timeline"]) + list(raw["ring"]["samples"]),
                    list(raw["r"].history["beta_mm"]) + list(raw["ring_run"].history["beta_mm"]))


def _fit_bow(pack: dict[str, Any], raw: dict[str, Any], samples: list[dict[str, Any]], beta: Any) -> dict[str, Any]:
    beta = [float(x) for x in beta]
    lo, hi = min(beta), max(beta)
    tried = []

    def ok(chk: dict[str, Any], keys: tuple[str, ...] | None) -> bool:
        return all(v["measured"] <= BOW_MARGIN * v["bound"] for k, v in chk.items() if keys is None or k in keys)

    strides: dict[str, int] = {}
    for g in POSE_GROUPS:
        for st in BOW_STRIDES:
            pack["bow"] = bow_table(raw, lo, hi, h_shape=BOW_H_SHAPE_MM[0], strides={**strides, g: st})
            good = ok(check_bow(pack, samples), (g,))
            tried.append({"group": g, "stride": st, "ok": good})
            if good:
                strides[g] = st
                break
    h_ok = None
    for h in BOW_H_SHAPE_MM:
        pack["bow"] = bow_table(raw, lo, hi, h_shape=h, strides=strides)
        chk = check_bow(pack, samples)
        tried.append({"h_shape_mm": h, "ok": ok(chk, None)})
        if ok(chk, None):
            h_ok = h
            break
    pack["bow"]["check_vs_timeline"] = chk
    pack["bow"]["chosen"] = {"stride_of_sim_table": strides, "h_shape_mm": pack["bow"]["shapes"]["x"]["h"],
                             "margin": BOW_MARGIN, "tried": tried,
                             "rule": "the coarsest table whose error against every timeline sample of this run is "
                                     "at most half of T-state (0.1 % of the excursion, floors 0.02 mm, 0.02 deg)"}
    return pack


def release(service: Any, name: str, raw: dict[str, Any]) -> dict[str, Any]:
    """Nut and sear after the break, driven by this shot's string: the timeline's own table (timeline_gaps), from the
    same samples."""
    from px2_twin.sims.latch_contact.sim import _build_latch_cfg, _LatchSim
    from px2_twin.toy import toy_trigger as TT

    b = service.warm(name)
    if b.release_poses is None:
        b.release_poses = TT.release_poses(_LatchSim(_build_latch_cfg(b.res.design, b.cad)), b.res.sims["latch_contact"])
    return TT.release_from_shot(raw["out"]["dry_fire_timeline" if raw["bolt_gr"] is None else "timeline"], b.release_poses)


def bake(service: Any, name: str, bolt_gr: float | None, ea_kN: float) -> dict[str, Any]:
    t0 = time.perf_counter()
    raw = run_setting(service, name, bolt_gr, ea_kN)
    pack = attach_bow(build_pack(raw), raw)
    pack["release"] = _jsonable(release(service, name, raw))
    pack["manifest"]["bake_s"] = round(time.perf_counter() - t0, 3)
    return pack


# ---------------------------------------------------------------------------------------------------------------
# cache and background grid

def grid_list() -> list[float | None]:
    return sorted(set(GRID_GR) | set(REFERENCE_GR)) + [None]


def _label(bolt_gr: float | None) -> str:
    return "dry" if bolt_gr is None else f"{int(bolt_gr)}gr"


class ShotPacks:
    """Per (build, EA): the cached packs on disk, the background grid (one thread, one at a time, stops with the
    server), its progress."""

    def __init__(self, service: Any, cache_dir: Path | None = None, grid: list[float | None] | None = None) -> None:
        self.service = service
        self._cache_dir = cache_dir
        self.grid = grid
        self._lock = threading.Lock()       # one bake at a time (request or grid)
        self._state = threading.Lock()
        self._grids: dict[tuple[str, float], dict[str, Any]] = {}
        self._threads: dict[tuple[str, float], threading.Thread] = {}
        self._stop = threading.Event()

    def cache_dir(self) -> Path:
        if self._cache_dir is not None:
            return Path(self._cache_dir)
        from px2_twin.twin.build import CACHE_DIR

        return CACHE_DIR / "toy_shot"

    def path(self, name: str, key: str, ea_kN: float, bolt_gr: float | None) -> Path:
        # a dry pack's name carries the ring-down's version: one baked before DRYFIRE-RING (6.8 ms long) is not served;
        # the bolts' packs did not change and keep their names. The folder carries the release's code and data
        # (timeline_gaps.inputs_fingerprint), which the build key leaves out
        label = _label(bolt_gr) if bolt_gr is not None else f"dry_ring{_sim_versions()['ringdown']}"
        from px2_twin.twin.timeline_gaps import inputs_fingerprint

        return self.cache_dir() / f"{name}_{key[:24]}_ea{ea_kN:g}_{TOY_SHOT_VERSION}_r{inputs_fingerprint()}" / f"{label}.json"

    def get(self, name: str, bolt_gr: float | None, ea_kN: float, start_grid: bool = True) -> tuple[str, str]:
        """(pack JSON, 'hit' | 'baked'). Blocks while it bakes (one setting: seconds). Raises NotReady while the
        build warms (the service's own state)."""
        b = self.service._ready(name)
        if start_grid:
            self.start_grid(name, float(_ea_default(b)))
        p = self.path(name, b.key, ea_kN, bolt_gr)
        if p.exists():
            return self._with_progress(p.read_text(encoding="utf-8"), name, ea_kN), "hit"
        with self._lock:
            if not p.exists():
                self._bake_to(p, name, bolt_gr, ea_kN)
        return self._with_progress(p.read_text(encoding="utf-8"), name, ea_kN), "baked"

    def _bake_to(self, p: Path, name: str, bolt_gr: float | None, ea_kN: float) -> None:
        pack = bake(self.service, name, bolt_gr, ea_kN)
        txt = json.dumps(pack, separators=(",", ":"), allow_nan=False)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")
        tmp.write_text(txt, encoding="utf-8", newline="\n")
        tmp.replace(p)

    def _with_progress(self, txt: str, name: str, ea_kN: float) -> str:
        g = self.progress(name, ea_kN)
        return txt.replace('"manifest":{', '"manifest":{"grid":' + json.dumps(g, separators=(",", ":")) + ",", 1)

    def progress(self, name: str, ea_kN: float) -> dict[str, Any]:
        with self._state:
            g = self._grids.get((name, float(ea_kN)))
            return json.loads(json.dumps(g)) if g else {"state": "not started", "ea_kN": ea_kN}

    def start_grid(self, name: str, ea_kN: float) -> None:
        key = (name, float(ea_kN))
        with self._state:
            if key in self._grids:
                return
            lst = list(self.grid) if self.grid is not None else grid_list()
            g = {"state": "baking", "ea_kN": ea_kN, "total": len(lst), "done": 0, "baked": 0, "from_cache": 0,
                 "current": None, "t_start": time.time(), "elapsed_s": 0.0, "bake_s": [], "bytes": [],
                 "error": None, "bolts": [_label(x) for x in lst],
                 "what": "the bolt grid of this build at its EA, baked in the background (one thread, one at a time)"}
            self._grids[key] = g
        th = threading.Thread(target=self._grid_run, args=(name, float(ea_kN), lst), name=f"toy-shot-grid-{name}",
                              daemon=True)
        self._threads[key] = th
        th.start()

    def _grid_run(self, name: str, ea_kN: float, lst: list[float | None]) -> None:
        g = self._grids[(name, ea_kN)]
        try:
            b = self.service.warm(name)
            for bolt in lst:
                if self._stop.is_set():
                    g["state"] = "stopped"
                    return
                g["current"] = _label(bolt)
                p = self.path(name, b.key, ea_kN, bolt)
                if p.exists():
                    g["from_cache"] += 1
                else:
                    t0 = time.perf_counter()
                    with self._lock:
                        if not p.exists():
                            self._bake_to(p, name, bolt, ea_kN)
                    g["bake_s"].append(round(time.perf_counter() - t0, 3))
                    g["baked"] += 1
                g["bytes"].append(p.stat().st_size)
                g["done"] += 1
                g["elapsed_s"] = round(time.time() - g["t_start"], 1)
                time.sleep(0)  # let request threads in between bolts
            g["state"] = "done"
            g["current"] = None
        except Exception as exc:  # reported in the manifest's grid block
            g["state"] = "error"
            g["error"] = f"{type(exc).__name__}: {exc}"

    def stop(self) -> None:
        self._stop.set()

    def join(self, timeout: float | None = None) -> None:
        for th in list(self._threads.values()):
            th.join(timeout)


def _ea_default(b: Any) -> float:
    return float(b.res.sims["shot_dynamics"]["ea_N"]) / 1e3


_PACKS: ShotPacks | None = None


def packs() -> ShotPacks:
    global _PACKS
    if _PACKS is None:
        from px2_twin.twin.service import SERVICE

        _PACKS = ShotPacks(SERVICE)
    return _PACKS


def stop_background() -> None:
    if _PACKS is not None:
        _PACKS.stop()
