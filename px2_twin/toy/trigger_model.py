"""TOY-TRIG-REF: the trigger let go, a 1-DOF reduced model stepped by THE_SCHEME (docs/twin/TOY_PLAN.md section 0).

Not a sim of the DAG. x = trigger angle phi (rad here, + = pull, 0 = rest), v its speed. The mechanism's torque on
the trigger comes from the toy pack's ``trigger`` part (latch_contact's pull statics): the finger torque that holds
the trigger in the pulling friction sense T_pull(phi) and in the returning one T_ret(phi), for the build's latched
string force. Qc = (T_pull + T_ret) / 2 (restoring, toward rest), Qf = (T_pull - T_ret) / 2 >= 0 (friction capacity):

    I phi'' = tau_finger - Qc(phi) -+ Qf(phi)

so a trigger moving forward feels T_pull, moving back T_ret, and stays put while T_ret <= tau_finger <= T_pull. Stick
is THE_SCHEME's step 3 (friction as a limit on the speed change), no separate stick test. Released (no finger),
the trigger goes back to rest where T_ret > 0 and stays exactly where it was left where T_ret <= 0 <= T_pull; at the
break (pack: the sim's break angle for the latched force) a flag hands over to the shot and the tables are replaced
by the trigger spring alone. The finger is a position spring to the cursor's target (implicit in the step), 0..45 N
at the finger radius, pushes only (assumed). Stops (rest 0, overtravel 20.51 deg) are clamps with the arriving
energy recorded; with the cross-bolt safety on (``State.safe``, TOY-SAFE) the upper stop is the pack's Safe angle
instead of the overtravel one. The sear and nut follow the pose table (their inertia is neglected before the break: bounded in
the pack's manifest).

Steps (``scheme``): "baseline" reads the tables at x and advances x by h v_new; "halfstep" reads them at x + h v / 2
and advances x by h (v + v_new) / 2. Everything else is identical. "baseline" is first order: whatever the motion, it
arrives h / 2 early, so its relative error grows as the trigger gets quicker. It therefore takes two half steps per
substep (SUBSTEPS, CAD-RESYNC-NEXT 12-22); "halfstep", the one the packs ship, is second order and takes one.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np

__all__ = ["DT", "K_FINGER", "SCHEMES", "Segment", "TriggerTables", "State", "step", "simulate_trigger",
           "tables_from_pack", "tables_from_curves", "frame_loop", "release_time", "reference_release_time",
           "release_outcome", "set_safety"]

DT = 10e-6                 # s, the shipped substep (TOY_PLAN: 10 microseconds for the trigger)
K_FINGER = 500.0           # N m / rad, the finger's position spring (planner's value: stiffer than the steepest fall of
                           # the pull torque, so the finger can hold any angle up to the break; assumed)
SCHEMES = ("baseline", "halfstep")
SUBSTEPS = {"baseline": 2, "halfstep": 1}   # inner steps per substep h (the page's TRIG_SUBSTEPS, toy/trigger.js)
D2R = math.pi / 180.0


@dataclass
class Segment:
    lo: float          # rad
    hi: float          # rad
    x0: float          # rad, first node
    inv: float         # 1 / node spacing (1/rad)
    Qc: np.ndarray     # N m at the nodes
    Qf: np.ndarray     # N m at the nodes (>= 0)


@dataclass
class TriggerTables:
    segments: list[Segment]
    I: float                       # kg m^2 about the pivot
    x_break: float                 # rad: the break event
    x_over: float                  # rad: overtravel stop
    tau_spring: float              # N m: the trigger spring after the break (constant, as the sim)
    tau_max: float                 # N m: finger 45 N at the finger radius
    K: float = K_FINGER
    x_safe: float | None = None    # rad: the stop with the safety on (pack `safety`; None: the pack has none)
    meta: dict[str, Any] = field(default_factory=dict)

    def look(self, x: float, broken: bool) -> tuple[float, float]:
        """(Qc, Qf) at x: the segment by comparison with its ends (a flag in the browser), then uniform linear."""
        if broken:
            return self.tau_spring, 0.0
        segs = self.segments
        k = 0
        n = len(segs)
        while k + 1 < n and x >= segs[k].hi:
            k += 1
        s = segs[k]
        u = (x - s.x0) * s.inv
        m = len(s.Qc) - 1
        if u <= 0.0:
            return float(s.Qc[0]), float(s.Qf[0])
        if u >= m:
            return float(s.Qc[m]), float(s.Qf[m])
        i = int(u)
        a = u - i
        return (float(s.Qc[i] + a * (s.Qc[i + 1] - s.Qc[i])), float(s.Qf[i] + a * (s.Qf[i + 1] - s.Qf[i])))


@dataclass
class State:
    x: float = 0.0
    v: float = 0.0
    broken: bool = False
    t: float = 0.0
    W_hand: float = 0.0       # J, work of the finger
    E_fric: float = 0.0       # J, dissipated by friction (statics' Qf over the path)
    E_stop: float = 0.0       # J, kinetic energy taken by the stops
    E_stored: float = 0.0     # J, integral of Qc over the path (spring + string through the latch)
    tau: float = 0.0          # N m, finger torque of the last step
    safe: bool = False        # the cross-bolt safety is on Safe
    W_sear: float = 0.0       # J, work of the sear's roller pushing the trigger after the break (roll_floor)
    events: list = field(default_factory=list)

    def created(self, I: float) -> float:
        """Energy the step created (J): kinetic + stored + friction + stops - finger work. A sound step keeps it <= ~0
        (the clamp and the friction projection only remove energy)."""
        return 0.5 * I * self.v * self.v + self.E_stored + self.E_fric + self.E_stop - self.W_hand - self.W_sear


def roll_floor(T: TriggerTables, s: State, floor: float | None) -> None:
    """Gabriel 12-20 (Play, toy/trigger.js triggerModel.advance): after the break the opening sear's roller holds the
    trigger at or above ``floor`` (rad, the trigger pack's roll_limit at the sear's replay angle; None = no floor). The
    trigger is put on the floor, its speed made >= 0; the push's work is the sear's (W_sear), the spring's share stored.
    Same arithmetic, same order as the page, after ``step``."""
    if floor is None or not s.broken or s.x >= floor:
        return
    dx = floor - s.x
    Qc, _ = T.look(s.x, s.broken)
    s.E_stored += Qc * dx
    s.W_sear += Qc * dx
    s.x = floor
    if s.v < 0.0:
        s.v = 0.0


def set_safety(T: TriggerTables, s: State, on: bool) -> bool:
    """The cross-bolt to Safe or Fire; True when it went. Safe is refused where the bolt cannot go in: no stop angle in
    the pack, or the trigger already past it."""
    if on and (T.x_safe is None or s.x > T.x_safe):
        return False
    s.safe = on
    return True


def step(T: TriggerTables, s: State, h: float, target: float | None, scheme: str = "baseline") -> None:
    """One fixed substep h of THE_SCHEME, taken as SUBSTEPS[scheme] equal inner steps. target: the finger's target angle
    (rad) or None (released, K = 0)."""
    n = SUBSTEPS[scheme]
    for _ in range(n):
        _inner_step(T, s, h / n, target, scheme)


def _inner_step(T: TriggerTables, s: State, h: float, target: float | None, scheme: str) -> None:
    x, v = s.x, s.v
    xl = x + 0.5 * h * v if scheme == "halfstep" else x
    Qc, Qf = T.look(xl, s.broken)
    I = T.I
    Q = -Qc
    den = 1.0
    tau = 0.0
    c = 0.0
    if target is not None:
        K = T.K
        c = 2.0 * math.sqrt(K * I)
        dd = 1.0 + h * c / I + h * h * K / I
        v_try = (v + h * (Q + K * (target - x)) / I) / dd
        tau = K * (target - x - h * v_try) - c * v_try
        if tau < 0.0 or tau > T.tau_max:      # the finger pushes only, 0..45 N: clamp, constant torque
            tau = 0.0 if tau < 0.0 else T.tau_max
            v_free = v + h * (Q + tau) / I
        else:
            den = dd
            v_free = v_try
    else:
        v_free = v + h * Q / I
    j = h * Qf / (I * den)
    if abs(v_free) <= j:
        v_new = 0.0
    else:
        v_new = v_free - math.copysign(j, v_free)
    if den != 1.0:
        tau = T.K * (target - x - h * v_new) - c * v_new
    x_new = x + h * (0.5 * (v + v_new) if scheme == "halfstep" else v_new)
    t_new = s.t + h
    # stops are clamps; the stop takes the energy the trigger arrives with: its kinetic energy at the start of the step
    # plus the work of the step's torques over the part of the step before the stop
    if x_new <= 0.0:                         # rest stop
        if x > 0.0:
            f = x / (x - x_new)
            dxc = -x
            e_arr = 0.5 * I * v * v + (Q + tau) * dxc - Qf * abs(dxc)
            s.events.append({"event": "rest", "t": s.t + h * f, "v": v_new, "E_J": e_arr})
            s.E_stop += e_arr
        x_new, v_new = 0.0, 0.0
    elif x_new >= (hi := T.x_safe if s.safe else T.x_over):   # the safety, or the overtravel stop (after the break)
        if x < hi:
            dxc = hi - x
            e_arr = 0.5 * I * v * v + (Q + tau) * dxc - Qf * abs(dxc)
            s.events.append({"event": "safe_stop" if s.safe else "overtravel", "t": t_new, "v": v_new, "E_J": e_arr})
            s.E_stop += e_arr
        elif s.safe and target is not None:  # standing on the safety: the finger spring's static force, 0..45 N
            tau = min(max(T.K * (target - x), 0.0), T.tau_max)
        x_new, v_new = hi, 0.0
    dx = x_new - x
    s.W_hand += tau * dx
    s.E_fric += Qf * abs(dx)
    s.E_stored += Qc * dx
    s.tau = tau
    if not s.broken and x_new >= T.x_break:
        s.broken = True
        s.events.append({"event": "break", "t": t_new, "x": x_new, "v": v_new})
    s.x, s.v, s.t = x_new, v_new, t_new


# ---------------------------------------------------------------------------------------------------------------
# tables

def tables_from_curves(segs: list[dict[str, Any]], I: float, x_break_deg: float, tau_spring_Nmm: float,
                       r_mm: float, over_deg: float = 20.51, f_max_N: float = 45.0,
                       meta: dict[str, Any] | None = None, safe_deg: float | None = None) -> TriggerTables:
    """segs: [{lo_deg, hi_deg, xs_deg (uniform), pull_N, return_N}] finger forces at the nodes (N at r_mm)."""
    out = []
    k = r_mm * 1e-3
    for sg in segs:
        xs = np.asarray(sg["xs_deg"], dtype=float) * D2R
        tp = np.asarray(sg["pull_N"], dtype=float) * k
        tr = np.asarray(sg["return_N"], dtype=float) * k
        if len(xs) < 2:
            continue
        out.append(Segment(lo=sg["lo_deg"] * D2R, hi=sg["hi_deg"] * D2R, x0=float(xs[0]),
                           inv=(len(xs) - 1) / float(xs[-1] - xs[0]), Qc=0.5 * (tp + tr),
                           Qf=np.maximum(0.5 * (tp - tr), 0.0)))
    return TriggerTables(segments=out, I=I, x_break=x_break_deg * D2R, x_over=over_deg * D2R,
                         tau_spring=tau_spring_Nmm * 1e-3, tau_max=f_max_N * k, meta=meta or {},
                         x_safe=None if safe_deg is None else safe_deg * D2R)


def _node_force(cols: dict[str, list], sense: str, i: int, F: float, spring_N: float) -> float:
    ln = cols[f"{sense}_ln_mm"]["values"][i]
    if ln >= 0.0:
        return -math.inf
    if cols[f"{sense}_nst0_N"]["values"][i] + cols[f"{sense}_nst1"]["values"][i] * F < 0.0:
        return spring_N
    return cols[f"{sense}_a_N"]["values"][i] + cols[f"{sense}_b"]["values"][i] * F


def tables_from_pack(pack: dict[str, Any], I: float | None = None, F: float | None = None) -> TriggerTables:
    """The model's tables from the toy pack's trigger part, at the build's latched force (or F), up to the break.
    Nodes past the break (where the sear can no longer hold the nut) are never read: the break flag comes first."""
    m = pack["manifest"]
    F = m["string_force_N"] if F is None else float(F)
    spring_N = m["spring_finger_N"]
    br = next(b for b in m["breaks"] if b["F_N"] == F)
    segs = []
    for sg in m["segments"]:
        tab = pack["tables"][sg["table"]]
        xs = tab["x"]["values"]
        if sg["lo_deg"] > br["sim_break_deg"]:
            break
        cols = tab["columns"]
        pull = [_node_force(cols, "pull", i, F, spring_N) for i in range(len(xs))]
        ret = [_node_force(cols, "return", i, F, spring_N) for i in range(len(xs))]
        # past the break the pull sense may lose the nut (-inf): keep the table finite there (never read)
        pull = [p if math.isfinite(p) else -1e3 for p in pull]
        ret = [q if math.isfinite(q) else -1e3 for q in ret]
        segs.append({"lo_deg": sg["lo_deg"], "hi_deg": sg["hi_deg"], "xs_deg": xs, "pull_N": pull, "return_N": ret})
    sf = m.get("safety") or {}
    return tables_from_curves(segs, m["inertia"]["I_kg_m2"] if I is None else I, br["sim_break_deg"],
                              m["springs"]["trigger_Nmm"], m["finger_radius_mm"], m["stops"]["overtravel_deg"],
                              m["finger"]["max_N"], meta={"F_N": F, "scheme": (m.get("constants") or {}).get("scheme")},
                              safe_deg=sf["stop_deg"] if sf.get("available") else None)


# ---------------------------------------------------------------------------------------------------------------
# drivers

def simulate_trigger(pack_or_tables, events: list[tuple[float, float | None]], dt: float = DT,
                     scheme: str | None = None, t_end: float | None = None, x0_deg: float = 0.0,
                     record_every: int = 1, safe: bool = False) -> dict[str, Any]:
    """Run the model from rest (or x0_deg, at rest speed) through a finger schedule.

    events: [(t_s, target_deg or None), ...] sorted by time. Between two events with targets the finger's target
    ramps linearly; an event with None releases the finger from that time on (until the next event with a target).
    Returns the recorded trajectory (t, phi_deg, omega_rad_s, finger_N) and the model's events."""
    T = pack_or_tables if isinstance(pack_or_tables, TriggerTables) else tables_from_pack(pack_or_tables)
    if scheme is None:
        scheme = (T.meta or {}).get("scheme") or "baseline"
    ev = sorted(events, key=lambda e: e[0])
    t_end = (ev[-1][0] if ev else 0.0) if t_end is None else t_end
    s = State(x=x0_deg * D2R)
    if safe and not set_safety(T, s, True):
        raise ValueError("the safety cannot go in here")
    n = int(round(t_end / dt))
    r_m = T.tau_max / 45.0 if T.tau_max else 1.0
    out_t, out_x, out_v, out_f = [0.0], [s.x / D2R], [0.0], [0.0]
    k = 0
    for i in range(n):
        t = (i + 1) * dt
        while k + 1 < len(ev) and ev[k + 1][0] <= t:
            k += 1
        tgt = None
        if ev and t >= ev[0][0] and ev[k][1] is not None:
            if k + 1 < len(ev) and ev[k + 1][1] is not None:
                t0, a0 = ev[k]
                t1, a1 = ev[k + 1]
                tgt = (a0 + (a1 - a0) * (t - t0) / (t1 - t0)) * D2R
            else:
                tgt = ev[k][1] * D2R
        step(T, s, dt, tgt, scheme)
        if (i + 1) % record_every == 0:
            out_t.append(s.t)
            out_x.append(s.x / D2R)
            out_v.append(s.v)
            out_f.append(s.tau / r_m)
    return {"t": np.array(out_t), "phi_deg": np.array(out_x), "omega": np.array(out_v), "finger_N": np.array(out_f),
            "events": s.events, "state": s, "scheme": scheme, "dt": dt,
            "ledger": {"W_hand": s.W_hand, "E_fric": s.E_fric, "E_stop": s.E_stop, "E_stored": s.E_stored,
                       "E_kin": 0.5 * T.I * s.v * s.v}}


def frame_loop(T: TriggerTables, cursor: Callable[[float], float | None], fps: float, t_end: float,
               time_scale: float = 1.0, h: float = DT, scheme: str = "baseline", safe: bool = False) -> dict[str, Any]:
    """The browser's loop: per frame, accumulate frame time x time scale, run whole substeps, ramp the finger's target
    linearly from the last frame's cursor to this frame's across them. cursor(t) -> target deg or None (released)."""
    s = State()
    if safe and not set_safety(T, s, True):
        raise ValueError("the safety cannot go in here")
    acc = 0.0
    prev = cursor(0.0)
    frame = 1.0 / fps
    tf = 0.0
    rows = []
    while tf < t_end - 1e-12:
        tf += frame
        acc += frame * time_scale
        n = int(acc / h + 1e-9)
        acc -= n * h
        cur = cursor(tf * time_scale)
        for i in range(n):
            if cur is None:
                tgt = None
            elif prev is None:
                tgt = cur * D2R
            else:
                tgt = (prev + (cur - prev) * (i + 1) / n) * D2R
            step(T, s, h, tgt, scheme)
        prev = cur
        rows.append((s.t, s.x / D2R, s.v))
    return {"rows": rows, "state": s, "events": s.events}


def release_time(T: TriggerTables, x0_deg: float, h: float = DT, scheme: str = "baseline",
                 t_max: float = 0.05) -> float | None:
    """Time from a release at rest speed at x0 to the arrival at the rest stop (crossing interpolated in the step);
    None when the trigger stays (friction-held) or never arrives within t_max."""
    s = State(x=x0_deg * D2R)
    for _ in range(int(t_max / h)):
        step(T, s, h, None, scheme)
        for e in s.events:
            if e["event"] == "rest":
                return e["t"]
        if s.v == 0.0 and s.x == x0_deg * D2R:
            return None
    return None


def release_outcome(T: TriggerTables, x0_deg: float, h: float = DT, scheme: str = "baseline",
                    t_run: float = 0.02) -> dict[str, Any]:
    """Release at rest speed at x0: 'rest' (came back), 'held' (did not move at all), 'break' or 'moved'."""
    s = State(x=x0_deg * D2R)
    x_start = s.x
    for _ in range(int(t_run / h)):
        step(T, s, h, None, scheme)
        if s.events:
            break
    kinds = [e["event"] for e in s.events]
    if "rest" in kinds:
        return {"outcome": "rest", "t": next(e["t"] for e in s.events if e["event"] == "rest")}
    if "break" in kinds:
        return {"outcome": "break"}
    return {"outcome": "held" if s.x == x_start and s.v == 0.0 else "moved", "x_deg": s.x / D2R}


def reference_release_time(T: TriggerTables, x0_deg: float, rtol: float = 1e-10) -> float | None:
    """The same equations (released, moving back: I x'' = -Qc + Qf on the same linear tables) solved by scipy
    solve_ivp at rtol 1e-10; event at x = 0. None if the trigger does not start back (T_ret <= 0 at x0)."""
    from scipy.integrate import solve_ivp

    Qc, Qf = T.look(x0_deg * D2R, False)
    if Qc <= Qf:
        return None
    knots = sorted({sg.x0 + i / sg.inv for sg in T.segments for i in range(len(sg.Qc))})

    def f(t, y):
        qc, qf = T.look(y[0], False)
        return [y[1], (-qc + qf) / T.I]

    ev = lambda t, y: y[0]
    ev.terminal = True
    ev.direction = -1
    y = [x0_deg * D2R, 0.0]
    t0 = 0.0
    # integrate cell by cell (the right-hand side is piecewise linear in x: no step across a kink)
    so = solve_ivp(f, [0.0, 0.1], y, events=ev, rtol=rtol, atol=1e-14, method="DOP853",
                   max_step=min(2e-5, 0.1))
    if so.t_events[0].size:
        return float(so.t_events[0][0]) + t0
    return None
