"""TOY-LATCH-TAB: the toy pack's ``latch`` part, the end of the cocking stroke on carriage travel.

Tables on rear-pin x (frame B, uniform, ascending; travel t = xR - rear stop x, lever angle by the cocking pack's
closure ``toy_pack.lever_closure``):

- ``close``: the closing stroke (carriage moving rearward, latch_contact's ``approach``): nut, sear, trigger, the
  sim's string point, the closer bushing's gap to the nut and its nearest point, the lever angle.
- ``pull_away``: the stroke away from the rear stop after the sear is in (latch_contact's ``pull_away``): same
  columns.
- ``handover_carriage`` / ``handover_shared``: STR-HAND's hand-over split (px2_twin.core.string_handover, the
  build's ``handover`` table): force on the carriage, force on the nut, string tension, the string's torque on the
  nut, from the rear stop to the nut touching the cord, and from the nut landing on the sear to the teeth leaving it.
- ``reopen``: turning back before the sear is in: the return stroke of the deepest turn-back that does not catch.

Every pose is latch_contact's own state: the bake runs the sim object latch_contact builds (``latch_trace``) and
records it after every travel step (0.025 mm on p2_sized near the stop); those states are the nodes. They reproduce
the build's frames (T-grid measured at every frame). The closing and pull-away phases of latch_contact are
kinematic (wedging and friction-cone rule, springs as angle nudges, no forces): every latch pose here is a POSE,
none is a force result. The only forces are the hand-over's (string statics of STR-HAND, its own model).

Turning back early (acceptance 3) and cocking with the trigger held (acceptance 4) are established by extra runs
of the same sim (``reversal_runs``, ``trigger_held_limit``) and stored in the manifest with their evidence.
"""

from __future__ import annotations

import math
import time
from typing import Any

import numpy as np

from px2_twin.twin import toy_pack as TP

LATCH_PART_VERSION = "1.0.0"
NEAR_MM = 8.0          # latch_contact steps finely (and anything in the latch moves) only within 8 mm of the stop
REV_TURNS = (5.0, 4.0, 3.0, 2.0, 1.5, 1.0, 0.6, 0.4, 0.3, 0.2, 0.1)   # turn-back travels of the reversal family
HELD_BRACKET = (4.0, 8.0)   # trigger angles bracketing the held-trigger limit (deg)
HELD_TOL_DEG = 1.0 / 16.0
HOLDER_CODE = {"slider": 0, "nut": 1, "brace": 2, "free": 3}
POSE_COLS = ("nut_deg", "sear_deg", "trigger_deg", "string_x_B", "string_z_B", "closer_gap_mm", "closer_x_B",
             "closer_z_B")
FRESH_DX_MM = 1e-4   # the defective hand-over pose is re-solved this far into the carriage+nut phase
HO_COLS = ("F_carriage_N", "F_nut_N", "Tp_N", "nut_torque_Nmm", "nut_share")


def _unit(c: str) -> str:
    if c.endswith("_deg"):
        return "deg"
    if c.endswith("_N"):
        return "N"
    if c.endswith("_Nmm"):
        return "N*mm"
    if c == "nut_share":
        return "1"
    return "mm"


def _latch_meta(c: str, src: str) -> dict[str, Any]:
    basis = ("latch_contact's state after each travel step (latch_trace: the sim's own move_to / relax, recorded at "
             "every step); kinematic closing: pose only, no force")
    if c.startswith("closer"):
        basis += "; closer bushing vs nut by the sim's _deepest / _bush_gap arithmetic (gap < 0 = overlap)"
    return TP._col(_unit(c), "pose", src, basis)


def _ho_meta(c: str, src: str) -> dict[str, Any]:
    return {**TP._col(_unit(c), "load", src, "STR-HAND hand-over model (string statics on the CAR-W teeth and the "
                                               "frozen nut), the build's handover poses, linear between poses as "
                                               "string_handover.at"), "force_result": True}


# ---------------------------------------------------------------------------------------------------------------
# the sim runs

def _inputs(name: str) -> dict[str, Any]:
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.twin.build import _v, load_definition, run_build

    defn = load_definition(name)
    res = run_build(name)
    return {"defn": defn, "res": res, "design": res.design, "cad": load_snapshot(_v(defn, "cad_snapshot"))}


def base_run(inp: dict[str, Any]) -> list[dict[str, Any]]:
    """The build's closing and pull-away stroke (auto_test's calls: approach to 0, relax 60, pull away to tMax)."""
    from px2_twin.toy.latch_trace import make_sim, run_legs

    d, c = inp["design"], inp["cad"]
    sim = make_sim(d, c)
    return run_legs(d, c, [(0.0, "approach"), (None, "relax60"), (sim.tMax, "pull_away")],
                    float(d.solver.latch_travel_step_mm), sim=sim)


def reversal_run(inp: dict[str, Any], t_turn: float) -> tuple[bool, list[dict[str, Any]]]:
    """Approach to t_turn (travel from the rear stop), then back to tMax; returns (sear holds the nut, states)."""
    from px2_twin.toy.latch_trace import make_sim, run_legs

    d, c = inp["design"], inp["cad"]
    sim = make_sim(d, c)
    rec = run_legs(d, c, [(float(t_turn), "approach"), (sim.tMax, "pull_away")],
                   float(d.solver.latch_travel_step_mm), sim=sim)
    return bool(sim.latched), rec


def held_run(inp: dict[str, Any], phi_deg: float) -> bool:
    """The whole closing and pull-away stroke with the trigger held at phi (the sim's own trig_pull_override_deg:
    the trigger's lower limit raised to phi); True when the sear holds the nut at the end."""
    from px2_twin.toy.latch_trace import make_sim, run_legs

    d, c = inp["design"], inp["cad"]
    sim = make_sim(d, c)
    sim.trig_pull_override_deg = float(phi_deg)
    run_legs(d, c, [(0.0, "approach"), (None, "relax60"), (sim.tMax, "pull_away")],
             float(d.solver.latch_travel_step_mm), sim=sim)
    return bool(sim.latched)


def trigger_held_limit(inp: dict[str, Any]) -> dict[str, Any]:
    lo, hi = HELD_BRACKET
    runs = []
    if not held_run(inp, lo):
        raise RuntimeError("the sear does not catch even with the trigger at rest")
    if held_run(inp, hi):
        return {"catches_up_to_deg": hi, "no_catch_from_deg": None, "runs": runs}
    while hi - lo > HELD_TOL_DEG:
        m = 0.5 * (lo + hi)
        ok = held_run(inp, m)
        runs.append([m, ok])
        lo, hi = (m, hi) if ok else (lo, m)
    return {"catches_up_to_deg": lo, "no_catch_from_deg": hi, "runs": runs}


# ---------------------------------------------------------------------------------------------------------------
# tables

def _grid_rows(states: list[dict[str, Any]], rs_x: float, step: float, near: float) -> tuple[np.ndarray, list]:
    """States on the fine travel lattice within `near` mm of the stop, keyed by lattice index, ascending in x."""
    by: dict[int, dict[str, Any]] = {}
    for s in states:
        t = s["rear_pin_x_B"] - rs_x
        k = int(round(t / step))
        if t <= near + 1e-9 and abs(t - k * step) < 1e-6:
            by[k] = s                       # the last state at that travel (the leg's own order)
    ks = sorted(by)
    if ks != list(range(ks[0], ks[-1] + 1)):
        raise RuntimeError("latch states are not on a gap-free travel lattice")
    xs = np.array([rs_x + k * step for k in ks])
    return xs, [by[k] for k in ks]


def _pose_row(s: dict[str, Any], lever: dict[str, Any]) -> dict[str, Any]:
    r = {c: float(s[c]) for c in POSE_COLS}
    r["lever_deg"] = TP.lever_closure(lever, s["rear_pin_x_B"])["lever_deg"]
    return r


def _frame_row(f: dict[str, Any]) -> dict[str, Any]:
    return {"nut_deg": f["nut_deg"], "sear_deg": f["sear_deg"], "trigger_deg": f["trigger_deg"],
            "string_x_B": f["string_B"][0], "string_z_B": f["string_B"][1]}


def _pose_table(xs, rows, frames, lever, src, against) -> dict[str, Any]:
    cols = {c: _latch_meta(c, src) for c in (*POSE_COLS, "lever_deg")}
    cols["lever_deg"] = TP._col("deg", "pose", "toy_pack.lever_closure", "the cocking pack's lever closure")
    fx = np.array([f["rear_pin_B"][0] for f in frames])
    frows = [_frame_row(f) for f in frames]
    for r, f in zip(frows, frames):     # columns the frames do not carry: checked against the closure / the trace
        r["lever_deg"] = TP.lever_closure(lever, f["rear_pin_B"][0])["lever_deg"]
    tab = TP.make_table("rear_pin_x_B", xs, {c: cols[c] for c in (*_frame_row(frames[0]), "lever_deg")}, rows, fx,
                        frows, against)
    # closer bushing columns: the frames carry only polygons; checked at the sim's own states (the nodes), so the
    # measured error is 0 by construction and the column says so
    sub = TP.make_table("rear_pin_x_B", xs, {c: cols[c] for c in ("closer_gap_mm", "closer_x_B", "closer_z_B")},
                        rows, xs, rows, "latch_contact states at the nodes (the frames carry no contact)")
    tab["columns"].update(sub["columns"])
    tab["error"].update(sub["error"])
    return tab


def _ho_rows(table: dict[str, Any], xs_rear: np.ndarray, hx: float) -> list[dict[str, Any]]:
    from px2_twin.core import string_handover as SH

    # a node at a transition reads that pose itself: the build stores pose x rounded to 1e-9 mm and the transition
    # at full precision, so x + hx can fall 1e-10 mm past the pose into the next range (p2_pick 12-20: the carriage
    # table's last node read the turning stretch, nut torque -3.7e-6 N*mm instead of the pose's 0)
    px = np.array([p["carriage_x_B"] for p in table["poses"]])
    out = []
    for x in xs_rear:
        xq = float(x) + hx
        j = int(np.argmin(np.abs(px - xq)))
        if abs(px[j] - xq) <= 1e-6:
            xq = float(px[j])
        r = SH.at(table, xq)
        out.append({c: float(r[c]) for c in HO_COLS})
    return out


def _ho_segment(table, lo, hi, h, hx, check, src, against) -> dict[str, Any]:
    n = max(2, int(math.ceil((hi - lo) / h)) + 1)
    xs = np.linspace(lo, hi, n)
    rows = _ho_rows(table, xs, hx)
    cx = np.array([p["carriage_x_B"] - hx for p in check])
    crows = [{c: float(p[c]) for c in HO_COLS} for p in check]
    return TP.make_table("rear_pin_x_B", xs, {c: _ho_meta(c, src) for c in HO_COLS}, rows, cx, crows, against)


def _crossing(xs: np.ndarray, v: np.ndarray, level: float) -> float | None:
    for i in range(len(xs) - 1):
        a, b = v[i] - level, v[i + 1] - level
        if a == 0.0:
            return float(xs[i])
        if a * b < 0.0:
            return float(xs[i] + (xs[i + 1] - xs[i]) * a / (a - b))
    return None


# ---------------------------------------------------------------------------------------------------------------
# the bake

def solve_latch(name: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    inp = _inputs(name)
    raw: dict[str, Any] = {"name": name, "inp": inp, "base": base_run(inp)}
    raw["rev"] = {t: reversal_run(inp, t) for t in REV_TURNS}
    # the point of no return on the sim's own travel lattice: bisect between the bracketing family members
    step = float(inp["design"].solver.latch_travel_step_mm)
    catch = sorted(t for t, (ok, _) in raw["rev"].items() if ok)
    miss = sorted(t for t, (ok, _) in raw["rev"].items() if not ok)
    lo, hi = max(catch), min(miss)          # lo catches, hi does not
    if lo >= hi:
        raise RuntimeError("reversal family: catching and non-catching turn-backs interleave")
    while round((hi - lo) / step) > 1:
        m = lo + step * round((hi - lo) / step / 2)
        ok, rec = reversal_run(inp, m)
        raw["rev"][m] = (ok, rec)
        lo, hi = (m, hi) if ok else (lo, m)
    raw["no_return"] = {"last_catch_turn_mm": lo, "first_miss_turn_mm": hi}
    raw["held"] = trigger_held_limit(inp)
    raw["t_s"] = time.perf_counter() - t0
    return raw


def _reopen_check(raw: dict[str, Any], rs_x: float, step: float, reo_xs, reo_rows, close_xs, close_rows,
                  pull_xs, pull_rows):
    """The rule for turning back before the sear is in, tested against every family member: on the way back every
    latch part keeps the pose it had at the turn until the string, coming back with the carriage, meets the open nut;
    from there the nut follows the reopening curve (the deepest non-catching member's return) once that passes the
    angle it was left at, and the sear and trigger follow it only if the closing had moved the sear (otherwise the
    reopening nut never touches them). Returns the worst error per column over all members (every return state),
    with the sear and trigger inside the reopening sweep kept apart (declared no model: the sim moves them in
    discrete spring steps whose phase depends on the history)."""
    worst = {c: [0.0, None, None] for c in ("nut_deg", "sear_deg", "trigger_deg")}
    sweep = {c: [0.0, None, None] for c in ("sear_deg", "trigger_deg")}
    near = rs_x + NEAR_MM
    reo_nut = np.array([r["nut_deg"] for r in reo_rows])
    pull_nut = np.array([r["nut_deg"] for r in pull_rows])
    for t_turn, (ok, rec) in raw["rev"].items():
        if ok:      # the sear catches: kept pose, then the pull_away table
            frozen = latch_rule_state(close_xs, close_rows, pull_xs, pull_rows, pull_nut, rs_x, t_turn, sweep=False)
        else:       # no catch: kept pose, then the reopening table
            frozen = latch_rule_state(close_xs, close_rows, reo_xs, reo_rows, reo_nut, rs_x, t_turn)
        for s in rec:
            if s["leg"] != 1:
                continue
            if ok and s["rear_pin_x_B"] > near:
                continue            # past NEAR_MM with the sear in: latched_far (checked as max_deviation)
            pred = frozen(s["rear_pin_x_B"] - rs_x)
            for c in worst:
                e = abs(pred[c] - s[c])
                w = sweep[c] if c in pred["no_model"] else worst[c]
                if e > w[0]:
                    w[:] = [e, t_turn, s["rear_pin_x_B"] - rs_x]
    return worst, sweep


SEAR_MOVED_DEG = 0.05   # the closing moved the sear off its rest by more than this: the reopening nut sweeps it back


def latch_rule_state(close_xs, close_rows, reo_xs, reo_rows, reo_nut, rs_x, t_turn, sweep: bool = True):
    """The reversal rule as a function of return travel (see _reopen_check). sweep=False (the catching branch): every
    part follows the second table once its nut passes the kept one. The returned dict lists in "no_model" the columns
    the rule does not model at that travel (the sear, and the trigger if the closing moved the sear, during the
    reopening sweep)."""
    def col(xs, rows, c, x):
        return float(np.interp(x, xs, [r[c] for r in rows]))

    x_turn = rs_x + t_turn
    held = {c: col(close_xs, close_rows, c, x_turn) for c in ("nut_deg", "sear_deg", "trigger_deg")}
    moved = held["sear_deg"] > float(close_rows[-1]["sear_deg"]) + SEAR_MOVED_DEG

    def at(t: float) -> dict[str, Any]:
        x = rs_x + t
        out: dict[str, Any] = dict(held)
        out["no_model"] = []
        if x < reo_xs[0] or float(np.interp(x, reo_xs, reo_nut)) <= held["nut_deg"]:
            return out
        if not sweep:
            # the sear catches: the nut follows the pull_away table; the sear moves only when the closing nut pushes
            # it down (it keeps its pose until the pull_away table's sear falls below it)
            out.update({c: col(reo_xs, reo_rows, c, x) for c in held})
            out["sear_deg"] = min(held["sear_deg"], out["sear_deg"])
            return out
        out["nut_deg"] = col(reo_xs, reo_rows, "nut_deg", x)
        out["sear_deg"] = col(reo_xs, reo_rows, "sear_deg", x)
        out["no_model"] = ["sear_deg"]
        if moved:
            out["trigger_deg"] = col(reo_xs, reo_rows, "trigger_deg", x)
            out["no_model"].append("trigger_deg")
        return out
    return at


def build_latch(raw: dict[str, Any]) -> dict[str, Any]:
    inp = raw["inp"]
    design, res = inp["design"], inp["res"]
    lc = res.sims["latch_contact"]
    lever = TP.get_pack(raw["name"], "cocking")["manifest"]["lever"]
    rs_x = float(design.carriage.rear_stop_x_B)
    step = float(design.solver.latch_travel_step_mm)
    sv = res.summary["build"]["sim_versions"]
    src = f"latch_contact {sv['latch_contact']} (latch_trace)"
    base = raw["base"]
    closing = [s for s in base if s["leg"] <= 0]
    pulling = [s for s in base if s["leg"] == 2]
    stop_state = [s for s in base if s["leg"] == 1][-1]
    frames = lc["frames"]
    f_close = [f for f in frames if f["phase"] in ("approach", "rear_stop") and f["t_mm"] <= NEAR_MM + 1e-9]
    pa = [f for f in frames if f["phase"] == "pull_away"]
    f_latched_pose = pa[-1]                  # auto_test's contact-constrained latched pose (not a travel step)
    f_pull = [f for f in pa[:-1] if f["t_mm"] <= NEAR_MM + 1e-9]

    cx, crow_s = _grid_rows(closing + [stop_state], rs_x, step, NEAR_MM)
    px, prow_s = _grid_rows([stop_state] + pulling, rs_x, step, NEAR_MM)
    crows = [_pose_row(s, lever) for s in crow_s]
    prows = [_pose_row(s, lever) for s in prow_s]
    tables = {"close": _pose_table(cx, crows, f_close, lever, src, "the build's latch_contact approach and rear_stop "
                                   "frames (every frame within 8 mm of the stop)"),
              "pull_away": _pose_table(px, prows, f_pull, lever, src, "the build's latch_contact pull_away frames "
                                       "(every travel frame within 8 mm of the stop)")}

    # far from the stop nothing in the latch moves: one pose each way, checked against every far state
    def far(states):
        fs = [s for s in states if s["rear_pin_x_B"] - rs_x > NEAR_MM + 1e-9]
        ref = fs[-1] if fs else None
        dev = {c: max(abs(s[c] - ref[c]) for s in fs) for c in ("nut_deg", "sear_deg", "trigger_deg")} if fs else {}
        return ({c: ref[c] for c in ("nut_deg", "sear_deg", "trigger_deg")} if ref else None), dev
    open_pose, open_dev = far(closing)
    latched_far, latched_dev = far(pulling)

    # the hand-over (STR-HAND), split at its transitions; the build's poses are the reference
    ho = lc["handover"]
    hx = float(ho["hx"])
    tr = {k: float(v) - hx for k, v in ho["transitions"].items()}
    poses = ho["poses"]
    bad = [p for p in poses if _defective_pose(p, hx, tr)]
    fixed = None
    if bad:
        # STR-HAND sweep defect: the pose AT the nut landing is not the carriage+nut phase's own state. On p2_sized it
        # comes out as the latched nut-only state (F_carriage 0, F_nut 363.4) between carriage-held poses; on p2_pick
        # (12-20) as the turning state (nut free: nut torque 0, where the phase's own solve gives -249 N*mm, a
        # spurious kink the 0.025 mm grid cannot resolve). The model's own solve 1e-4 mm into the phase (a fresh
        # HandoverModel.pose) is carriage+nut with the carriage still holding the string. The pack uses the fresh
        # solve and says so.
        fixed = _fresh_handover_poses(inp, [p["carriage_x_B"] - hx for p in bad], ho)
        poses = [fixed.get(round(p["carriage_x_B"] - hx, 9), p) for p in poses]
    ho_fixed = {**ho, "poses": poses}
    seg_a = [p for p in poses if p["carriage_x_B"] - hx <= tr["nut_touch_x_B"] + 1e-9]
    seg_c = [p for p in poses if tr["nut_on_sear_x_B"] - 1e-9 <= p["carriage_x_B"] - hx
             <= tr["teeth_release_x_B"] + 1e-9]
    hsrc = f"latch_contact {sv['latch_contact']} handover (px2_twin.core.string_handover {ho['version']})"
    tables["handover_carriage"] = _ho_segment(ho_fixed, rs_x, tr["nut_touch_x_B"], 0.025, hx, seg_a, hsrc,
                                              "the build's handover poses (carriage phase)")
    tables["handover_shared"] = _ho_segment(ho_fixed, tr["nut_on_sear_x_B"], tr["teeth_release_x_B"], 0.025, hx,
                                            seg_c, hsrc, "the build's handover poses (carriage+nut phase)")

    # work of the hand-over on the carriage: the integral of the string's force on the carriage along its travel,
    # rear stop to teeth release (trapezoid on the nodes is exact for the linear table); the carriage-only stretch and
    # the 0.008 mm turning stretch included
    def work(tab):
        x = np.array(tab["x"]["values"])
        f = np.array(tab["columns"]["F_carriage_N"]["values"])
        return float(np.trapezoid(f, x)) * 1e-3  # numpy >= 2
    w_a = work(tables["handover_carriage"])
    w_c = work(tables["handover_shared"])
    pt = next(p for p in poses if abs(p["carriage_x_B"] - hx - tr["nut_touch_x_B"]) < 1e-9)
    ps = next(p for p in poses if abs(p["carriage_x_B"] - hx - tr["nut_on_sear_x_B"]) < 1e-9)
    w_b = 0.5 * (pt["F_carriage_N"] + ps["F_carriage_N"]) * (tr["nut_on_sear_x_B"] - tr["nut_touch_x_B"]) * 1e-3
    xs_raw = np.array([p["carriage_x_B"] - hx for p in ho["poses"]])
    f_raw = np.array([p["F_carriage_N"] for p in ho["poses"]])
    m_raw = xs_raw <= tr["teeth_release_x_B"] + 1e-9
    w_raw = float(np.trapezoid(f_raw[m_raw], xs_raw[m_raw])) * 1e-3

    # reversal: the reopening curve and the rule's evidence
    nr = raw["no_return"]
    ok_reo, reo_rec = raw["rev"][nr["first_miss_turn_mm"]]
    reo_back = [s for s in reo_rec if s["leg"] == 1]
    t_first = next(s["rear_pin_x_B"] for s, s0 in zip(reo_back[1:], reo_back) if s["nut_deg"] != s0["nut_deg"])
    reo_states = [s for s in reo_back if s["rear_pin_x_B"] >= t_first - step - 1e-9]
    # the reopening goes on past NEAR_MM, where the sim steps 0.25 mm: nodes on the fine lattice, linear between the
    # sim's states there (exact at every state), up to the first state after the nut stops moving
    t_end = next((s["rear_pin_x_B"] for s, s0 in zip(reo_back[1:], reo_back)
                  if s["rear_pin_x_B"] > t_first and s["nut_deg"] == s0["nut_deg"]
                  and all(q["nut_deg"] == s["nut_deg"] for q in reo_back if q["rear_pin_x_B"] >= s["rear_pin_x_B"])),
                 reo_back[-1]["rear_pin_x_B"])
    reo_states = [s for s in reo_states if s["rear_pin_x_B"] <= t_end + 1e-9]
    sx_ = np.array([s["rear_pin_x_B"] for s in reo_states])
    k0, k1 = int(round((sx_[0] - rs_x) / step)), int(round((sx_[-1] - rs_x) / step))
    rx = rs_x + step * np.arange(k0, k1 + 1)
    rrows = [{c: float(np.interp(x, sx_, [s[c] for s in reo_states])) for c in ("nut_deg", "sear_deg", "trigger_deg")}
             for x in rx]
    reo_tab = TP.make_table("rear_pin_x_B", rx, {c: _latch_meta(c, src) for c in ("nut_deg", "sear_deg",
                                                                               "trigger_deg")},
                            rrows, rx, rrows, "latch_contact states of the reopening run at the nodes")
    tables["reopen"] = reo_tab
    rule_err, sweep_err = _reopen_check(raw, rs_x, step, rx, rrows, cx, crows, px, prows)
    # the sim's trigger step in the reopening sweep: the nudges of the reopening run (multiples of one step)
    trs = np.array([s["trigger_deg"] for s in reo_back])
    d_tr = np.abs(np.diff(trs))
    d_tr = d_tr[d_tr > 1e-6]
    trig_step = float(np.median(d_tr)) if len(d_tr) else 0.0
    rule_bound = {c: tables["close"]["error"][c]["bound"] for c in rule_err}

    # events at the sim's own travel values
    cnut = np.array([r["nut_deg"] for r in crows])
    csear = np.array([r["sear_deg"] for r in crows])
    sear_hi = float(np.max(csear))
    k_sear = int(np.max(np.nonzero(csear >= sear_hi - 1e-9)[0]))   # farthest node with the sear at its stop
    gaps = np.array([r["closer_gap_mm"] for r in crows])
    from px2_twin.toy.latch_trace import CONTACT_MM
    touch = np.nonzero(gaps < CONTACT_MM)[0]
    nut_open = float(cnut[-1])
    k_turn = int(np.max(np.nonzero(cnut < nut_open - 1e-9)[0]))
    ev_t = {
        "closer bushing meets the nut (closing)": float(cx[int(np.max(touch))] - rs_x) if len(touch) else None,
        "nut starts to close (closing)": float(cx[k_turn] - rs_x),
        "nut passes 0 deg (closing)": (lambda v: None if v is None else v - rs_x)(_crossing(cx, cnut, 0.0)),
        "point of no return: turning back from here the sear catches (closing)": float(nr["last_catch_turn_mm"]),
        "sear at its stop, in front of the nut (closing)": float(cx[k_sear] - rs_x),
        "rear stop": 0.0,
    }
    ev_lc = {e["msg"]: e["t_mm"] for e in lc["events"]}
    ev_t["string held by the nut, latch_contact's 2D flag (pull-away)"] = float(ev_lc.get("string now held by nut"))
    ev_t["sear holds the nut, the catch (pull-away; latch_contact latch_t_mm)"] = float(lc["latch_t_mm"])
    ev_t["hand-over starts: nut meets the cord (pull-away, STR-HAND)"] = tr["nut_touch_x_B"] - rs_x
    ev_t["nut lands on the sear in the hand-over model (pull-away, STR-HAND)"] = tr["nut_on_sear_x_B"] - rs_x
    ev_t["hand-over ends: teeth leave the cord (pull-away, STR-HAND)"] = tr["teeth_release_x_B"] - rs_x
    events = [{"event": k, "travel_mm": v, "rear_pin_x_B": None if v is None else rs_x + v,
               "lever_deg": None if v is None else TP.lever_closure(lever, rs_x + v)["lever_deg"]}
              for k, v in ev_t.items()]

    latched = {"nut_deg": f_latched_pose["nut_deg"], "sear_deg": f_latched_pose["sear_deg"],
               "trigger_deg": f_latched_pose["trigger_deg"], "string_x_B": f_latched_pose["string_B"][0],
               "string_z_B": f_latched_pose["string_B"][1]}
    last = prows[-1]
    seam = {c: abs(latched[c] - last[c]) for c in latched}

    held = raw["held"]
    st = TP.get_pack(raw["name"], "cocking")
    hooks = st["tables"]["hooks"]
    f_hooks_stop = float(hooks["columns"]["string_force_N"]["values"][0])

    manifest = {
        "build": raw["name"], "part": "latch", "toy_pack_version": TP.TOY_PACK_VERSION,
        "latch_part_version": LATCH_PART_VERSION,
        "sim_versions": {"latch_contact": sv["latch_contact"], "string_handover": ho["version"]},
        "created": TP.datetime.now(TP.timezone.utc).isoformat(timespec="seconds"),
        "lever": lever, "rear_stop_x_B": rs_x, "travel": "t = rear-pin x - rear_stop_x_B (mm, + away from the stop)",
        "travel_step_mm": step, "near_mm": NEAR_MM,
        "t_grid": {"rel": TP.T_GRID_REL, "floors": TP.T_GRID_FLOORS},
        "labels": ("every latch pose is simulated by latch_contact's kinematic closing (pose only, no force); the "
                   "hand-over columns are simulated forces of STR-HAND's string statics; nothing else is a force"),
        "open_pose": {"pose": open_pose, "valid": f"t > {NEAR_MM} mm, closing", "max_deviation": open_dev},
        "latched_far": {"pose": latched_far, "valid": f"t > {NEAR_MM} mm, pull-away", "max_deviation": latched_dev},
        "latched_pose": {"pose": latched, "source": "latch_contact's last pull_away frame (auto_test's contact-"
                                                    "constrained latched pose)",
                         "seam_from_pull_away_end": seam},
        "events": events,
        "handover": {
            "transitions_rear_pin_x_B": tr,
            "work_on_carriage_J": w_a + w_b + w_c, "work_parts_J": {"carriage": w_a, "turning": w_b, "shared": w_c},
            "work_on_carriage_build_table_J": w_raw,
            "work_basis": ("integral of the string's force on the carriage (both halves, along x) over the carriage's "
                           "travel from the rear stop to the teeth leaving the cord: the energy the lever gets back "
                           "if let go at the rear stop with the sear in (simulated, STR-HAND statics; friction in "
                           "the slots not deducted)"),
            "build_pose_defects": [{"rear_pin_x_B": round(p["carriage_x_B"] - hx, 6), "phase": p["phase"],
                                    "F_carriage_N": p["F_carriage_N"], "F_nut_N": p["F_nut_N"],
                                    "fresh": None if fixed is None else
                                    {k: fixed[round(p["carriage_x_B"] - hx, 9)][k]
                                     for k in ("phase",) + HO_COLS}} for p in bad],
            "latched_F_nut_N": float(poses[-1]["F_nut_N"]),
            "seam_with_cocking_hooks_N": float(poses[0]["F_carriage_N"]) - f_hooks_stop,
        },
        "reversal": {
            "result": "tabulated rule",
            "no_return": nr,
            "rule": ("turned back at travel t_turn > the point of no return: every latch part keeps the pose of the "
                     "closing table at t_turn; when the reopening table's nut angle at the current travel exceeds "
                     "that kept nut angle, the nut follows the reopening table (the string, coming back with the "
                     "carriage, opens the nut to its open stop), and the sear and trigger follow it too if the "
                     "closing had moved the sear off its rest (by more than SEAR_MOVED_DEG); otherwise they keep "
                     "their pose; no catch. t_turn <= the point of no return: the kept pose until the pull_away "
                     "table's nut passes it, then the pull_away table, the sear keeping its pose until the "
                     "pull_away table's sear falls below it (the sear catches)"),
            "no_model": {
                "zone": ("pull-away without the sear in, from where the reopening table's nut passes the kept nut "
                         "angle (the string, coming back, sweeps the nut open and the nut sweeps the sear back) to "
                         "the end of the stroke; the trigger only for turns where the closing moved the sear"),
                "columns": {c: {"limit_deg": 2.0 * trig_step, "measured_deg": v[0], "at_turn_mm": v[1],
                                "at_travel_mm": v[2]} for c, v in sweep_err.items()},
                "sim_step_deg": trig_step,
                "why": ("latch_contact moves the sear and the trigger near their rests in discrete spring steps "
                        "(sim_step_deg, the median trigger nudge of the reopening run; the sear's last return jump "
                        "is one such step); where they settle depends on the phase of those steps, i.e. on the "
                        "history, not on travel and turn alone. Two step-quantized runs of the same underlying curve "
                        "differ by less than two steps: limit_deg = 2 x sim_step_deg. The values served are the "
                        "reopening run's (the trigger kept if the closing never moved the sear)."),
            },
            "family_turns_mm": sorted(raw["rev"]),
            "family_catches": {str(k): v[0] for k, v in sorted(raw["rev"].items())},
            "rule_error": {c: {"measured": v[0], "bound": rule_bound[c], "at_turn_mm": v[1], "at_travel_mm": v[2]}
                           for c, v in rule_err.items()},
        },
        "trigger_held": {
            "label": "geometric rule (latch_contact's kinematic engagement, no force)",
            "catches_up_to_deg": held["catches_up_to_deg"], "no_catch_from_deg": held["no_catch_from_deg"],
            "runs": held["runs"],
            "rule": ("cocking with the trigger held at or beyond no_catch_from_deg: the sear is kept out of the nut's "
                     "path and cannot get in front of it; nothing holds the nut and the string, the lever snaps back "
                     "when released. Held below catches_up_to_deg the sear still gets in geometrically; whether it "
                     "then holds the string's load is the trigger statics' break (not this pack)"),
            "sear_break_deg_reference": lc.get("sear_break_deg"),
        },
        "bake_s": round(raw["t_s"], 2),
    }
    return {"manifest": manifest, "tables": tables}


def _defective_pose(p: dict[str, Any], hx: float, tr: dict[str, float]) -> bool:
    """A build hand-over pose inside the carriage+nut phase that is not that phase's state: a nut-only pose before the
    teeth release, or the pose AT the nut landing (the phase's first pose) carrying another phase's numbers."""
    x = p["carriage_x_B"] - hx
    if p["phase"] == "nut" and x < tr["teeth_release_x_B"] - 1e-9:
        return True
    return abs(x - tr["nut_on_sear_x_B"]) <= 1e-6 and p["phase"] != "carriage+nut"


def _fresh_handover_poses(inp: dict[str, Any], rear_xs: list[float], ho: dict[str, Any]) -> dict[float, dict]:
    from px2_twin.core.string_handover import HandoverModel
    from px2_twin.twin.build import _v, cam_polylines

    defn, design = inp["defn"], inp["design"]
    hm = HandoverModel(design, inp["cad"], cam_polylines(defn, design), float(_v(defn, "length_kink_y")),
                       carriage="teeth", latched_x_B=float(ho["latched_x_B"]), nut_over_deg=float(ho["nut_over_deg"]))
    out = {}
    for x in rear_xs:
        # exactly AT the landing x the model itself returns the nut-only branch (smoke bake 12-15); 1e-4 mm into the
        # carriage+nut phase it returns the continuous state (378.0 N on the carriage at -180.4963 on p2_sized)
        p = hm.pose(float(x) + FRESH_DX_MM).as_dict(path=False)
        p["carriage_x_B"] = float(x) + float(ho["hx"])
        p["fresh_solve"] = True
        out[round(float(x), 9)] = p
    return out


def bake_latch(name: str) -> dict[str, Any]:
    return build_latch(solve_latch(name))


# ---------------------------------------------------------------------------------------------------------------
# the function the browser port is tested against

def _look(tab: dict[str, Any], c: str, x: float) -> float:
    xs = np.array(tab["x"]["values"])
    xq = min(max(float(x), xs[0]), xs[-1])
    return float(TP.interp_column(xs, np.array(tab["columns"][c]["values"]), np.array([xq]))[0])


def latch_state(pack: dict[str, Any], t: float, direction: str, sear_in: bool,
                t_turn: float | None = None) -> dict[str, Any]:
    """The latch at travel t (mm from the rear stop). direction "close" (carriage going to the stop) or "pull_away";
    sear_in: the sear got in front of the nut on this stroke (travel went below the point of no return). For a
    pull-away without the sear in, t_turn (the smallest travel reached) selects the reversal rule's kept pose.
    Returns nut, sear, trigger (deg), the hand-over forces (pull-away with the sear in) and the lever angle."""
    m = pack["manifest"]
    T = pack["tables"]
    rs, near = m["rear_stop_x_B"], m["near_mm"]
    x = rs + float(t)
    out: dict[str, Any] = {"t_mm": float(t), "lever_deg": TP.lever_closure(m["lever"], x)["lever_deg"],
                           "no_model": []}
    pose_cols = ("nut_deg", "sear_deg", "trigger_deg")
    if direction == "close":
        if t > near:
            out.update(m["open_pose"]["pose"])
        else:
            out.update({c: _look(T["close"], c, x) for c in pose_cols})
        out["F_carriage_N"], out["F_nut_N"] = None, 0.0     # closing: the cocking pack's hooks force
        return out
    if direction != "pull_away":
        raise ValueError("direction is 'close' or 'pull_away'")
    if sear_in:
        out.update(m["latched_far"]["pose"] if t > near else {c: _look(T["pull_away"], c, x) for c in pose_cols})
        if t_turn is not None and t_turn > 0.0 and t <= near:
            # turned back between the point of no return and the stop: the kept pose until the pull_away table's
            # nut passes it
            kept = {c: _look(T["close"], c, rs + t_turn) for c in pose_cols}
            if out["nut_deg"] <= kept["nut_deg"]:
                out.update(kept)
            else:   # the sear moves only when the nut pushes it down
                out["sear_deg"] = min(out["sear_deg"], kept["sear_deg"])
        tr = m["handover"]["transitions_rear_pin_x_B"]
        if x <= tr["nut_touch_x_B"]:
            fc, fn = _look(T["handover_carriage"], "F_carriage_N", x), 0.0
        elif x < tr["nut_on_sear_x_B"]:
            fc, fn = _look(T["handover_carriage"], "F_carriage_N", tr["nut_touch_x_B"]), 0.0
        elif x <= tr["teeth_release_x_B"]:
            fc = _look(T["handover_shared"], "F_carriage_N", x)
            fn = _look(T["handover_shared"], "F_nut_N", x)
        else:
            fc, fn = 0.0, m["handover"]["latched_F_nut_N"]
        out["F_carriage_N"], out["F_nut_N"] = fc, fn
        return out
    if t_turn is None:
        raise ValueError("a pull-away without the sear in needs t_turn")
    reo = T["reopen"]
    rx = np.array(reo["x"]["values"])
    rrows = [{c: reo["columns"][c]["values"][i] for c in pose_cols} for i in range(len(rx))]
    rnut = np.array([r["nut_deg"] for r in rrows])
    if t_turn <= near:
        cx = np.array(T["close"]["x"]["values"])
        crows = [{c: T["close"]["columns"][c]["values"][i] for c in pose_cols} for i in range(len(cx))]
        st = latch_rule_state(cx, crows, rx, rrows, rnut, rs, t_turn)(t)
    else:   # turned back on the open pose: nothing was moved but the nut, which the string may open further
        st = dict(m["open_pose"]["pose"])
        st["no_model"] = []
        if x >= rx[0] and _look(reo, "nut_deg", x) > st["nut_deg"]:
            st["nut_deg"] = _look(reo, "nut_deg", x)
    out.update(st)
    out["F_carriage_N"], out["F_nut_N"] = None, 0.0
    return out


TP.BAKERS["latch"] = bake_latch     # get_pack(name, "latch"); the server imports this module to register it
