"""TOY-TRIG-REF: the toy pack's ``trigger`` part, the trigger pushed back by the string (Gabriel 12-14).

Everything here is latch_contact's own pull statics (px2_twin/sims/latch_contact/sim.py), run on the SAME sim object
the build runs, stopped at the state the build's trigger pull starts from:

- ``latched_sim``: latch_contact's ``auto_test`` with the build's own arguments; its ``_static_pull`` is wrapped so
  that the state it starts from is kept (and the build's break and peak pull are re-made by the unchanged method).
- ``geom_at``: ``_pull_pose`` (trigger at phi, sear, nut and string to their touching poses: pure geometry) and one
  ``_finger_torque`` call, whose contact points, normals and release-motion rates are kept.
- ``finger``: ``_finger_torque``'s moment balance re-evaluated from that geometry for any string force, friction,
  friction sense and string-torque model (the same arithmetic in the same order; checked against the sim's own call
  at angles that are not table nodes).

The finger force in each friction sense is affine in the string force while the sear presses on the trigger
(N_st >= 0): F = a(phi) + b(phi) x F_string. Below that (light string, sear held by its own spring and the nut) the
trigger is its spring alone. ``pull`` = friction against the forward (pulling) motion, as the sim's statics;
``return`` = friction against the trigger coming back (the sim's ``fric`` handle with both slip signs reversed).
The slip senses flip at fixed angles (pure geometry): the force tables are cut there, one uniform table per piece,
so that a flip is always a node (``seg<i>`` tables, manifest ``flips``).

Tables (x = trigger angle phi, deg, + = pull, 0 = the build's rest):
- ``pose``: nut, sear, trigger angles (sim N frame), string centre, both contact points and normals (frame B).
- ``seg0``, ``seg1``, ...: per friction sense the affine coefficients a, b, N_st = n0 + n1 F, the nut lever ``ln``
  (>= 0 = the sear cannot hold the nut), and the four pull models at the build's latched force (the band).
"""

from __future__ import annotations

import importlib.util
import math
import time
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.twin import toy_pack as TP

TRIGGER_PART_VERSION = "1.4.10"   # 1.4.10 CAD-RESYNC-BAR: mesh set px2_2027-01-02 (trigger and sear parts unchanged, the stop block has its lip); 1.4.9 CAD-RESYNC-REAR: mesh set px2_2027-01-01_rear (trigger and sear parts unchanged); 1.4.8 CAD-RESYNC-TRIM: mesh set px2_2027-01-01_trim (trigger and sear parts unchanged); 1.4.7 CAD-RESYNC-KNOB: mesh set px2_2027-01-01 (trigger and sear parts unchanged); 1.4.6 CAD-RESYNC-RISER: mesh set px2_2026-12-30 (trigger and sear parts unchanged); 1.4.5 CAD-RESYNC-BOW: mesh set px2_2026-12-29 (lower tips, web edge and pin holes of the halves redrawn, sear pads); 1.4.4 CAD-RESYNC-MOUNT: mesh set px2_2026-12-27 (trigger and sear parts unchanged); 1.4.3 STRETCH-TIDY: checked at the new low latched force too (322.6 N); 1.4.2 STRETCH-ON: the breaks table rounds a crossing that sits on a lattice angle by the exact pose there (lattice_break); 1.4.1 CAD-RESYNC-LAST: mesh set px2_2026-12-25 (sear and trigger inertia, the deeper safety pocket); 1.4.0 TWIN-TRUTH-FIX: nut and sear open stops where the drawn parts meet, the nut on its sleeve law; 1.3.0 TOY-SAFE: the `safety` block; 1.2.2 CAD-RESYNC-NEXT: lattice breaks solved on the lattice, two inner steps in the baseline scheme, inertia of the 12-22 CAD; 1.2.1 TRIG-INSERT: rerun at the build's unrounded latched force, roll floor scanned up from the break; 1.1.0 TWIN-SEAR-1219: release replay on the approved sear stop; 1.2.0 roll_limit
H_DEG = 2.0 ** -6            # pose and force table spacing: the sim's hold-scan lattice (nested in the break lattice)
PHI_MAX_DEG = 5.0            # tables run to here (or to the last pose the sim can solve): every break below lies inside
CHECK_FORCES_N = (322.6, 331.0, 517.0, 600.0)   # 322.6: low latched force since the strings stretch (STRETCH-ON); 331: the one before, which trigger_model_checks.py names
MU_NS_SWEEP = (0.05, 0.10, 0.15, 0.20, 0.25, 0.30)
MU_ST_SWEEP = (0.001, 0.005)
SUBAGENT_F_N = 328.0         # the force of the subagent's estimate (returns below ~3.05 deg, held to the break)
SENSES = ("pull", "return")
OVERTRAVEL_STOP_DEG = 20.51  # hardware (TRIG-STOPS, not in the sim), assumed
FINGER_MAX_N = 45.0          # the finger pushes only, 0..45 N (R8 cap), assumed
REPO = Path(__file__).resolve().parents[2]
MESH_SET = "px2_2027-01-02"   # the inertia's CAD export: p2_sized's own set (was 12-12 until CAD-RESYNC-NEXT)
TRIGGER_BODIES = (("TriggerLeft#1", 2.81e-6), ("TriggerRight#1", 2.81e-6), ("TriggerReleaseBlock#1", 2.81e-6),
                  ("TriggerBlockDowel#1", 7.85e-6), ("TriggerPlunger#1", 7.85e-6))  # node, density kg/mm^3


# ---------------------------------------------------------------------------------------------------------------
# the sim, at the state the build's trigger pull starts from

def _inputs(name: str) -> dict[str, Any]:
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.twin.build import _v, load_definition, run_build

    defn = load_definition(name)
    res = run_build(name)
    lc = res.sims["latch_contact"]
    lc = lc if isinstance(lc, dict) else lc.model_dump()
    return {"name": name, "defn": defn, "res": res, "design": res.design,
            "cad": load_snapshot(_v(defn, "cad_snapshot")), "lc": lc,
            "sim_versions": res.summary["build"]["sim_versions"]}


_STATE_ATTRS = ("sx", "sy", "_st_mode", "_ns_mode", "holder", "held", "latched", "t", "fired", "sear", "pull",
                "trig_pull_override_deg", "st_exact_poses", "st_fallback_poses", "ns_exact_poses",
                "ns_fallback_poses")


def _snap(sim) -> dict[str, Any]:
    st = {a: getattr(sim, a, None) for a in _STATE_ATTRS}
    st.update(nut=sim.nut.deg, sear=sim.searB.deg, trig=sim.trigB.deg, peak_models=dict(sim.peak_models))
    return st


def _restore(sim, st: dict[str, Any]) -> None:
    for a in _STATE_ATTRS:
        setattr(sim, a, st[a])
    sim.set_pose()
    sim.nut.set(st["nut"])
    sim.searB.set(st["sear"])
    sim.trigB.set(st["trig"])


def latched_force(inp: dict[str, Any]) -> float:
    """The string force latch_contact ran on in the build, unrounded (N). latch_contact reports F_string_N rounded to
    0.1 N; a rerun at the rounded value can land one break-bisection tick off the build (368.9 N vs the build's
    368.876 N: break one tick lower; coordinator 12-21, TRIG-INSERT). STR-SEAT builds pass the nut seat's latched
    hook force (summary build.seat.nut.latched.hook_N): used when it rounds to F_string_N, else F_string_N."""
    f = float(inp["lc"]["F_string_N"])
    try:
        h = float(inp["res"].summary["build"]["seat"]["nut"]["latched"]["hook_N"])
    except (KeyError, TypeError, AttributeError):
        return f
    return h if round(h, 1) == f else f


def latched_sim(inp: dict[str, Any]):
    """(sim, start state, auto_test result, trigger curve): latch_contact.run's auto_test call with the build's own
    arguments; the state its _static_pull starts from is kept, and the sim is left in that state."""
    from px2_twin.sims.latch_contact.sim import _build_latch_cfg, _LatchSim

    d, lc = inp["design"], inp["lc"]
    sim = _LatchSim(_build_latch_cfg(d, inp["cad"]))
    kept: dict[str, Any] = {}
    orig = sim._static_pull

    def wrapped(*a, **k):
        kept["state"] = _snap(sim)
        return orig(*a, **k)

    sim._static_pull = wrapped
    res, _frames, curve = sim.auto_test(travel_step=float(d.solver.latch_travel_step_mm),
                                        f_string=latched_force(inp), lt_spec=d.latch,
                                        trigger_step_deg=float(d.solver.latch_trigger_step_deg))
    sim._static_pull = orig
    if "state" not in kept:
        raise TP.ToyPackRefused("latch_contact did not reach the trigger pull (not captured): no trigger tables")
    _restore(sim, kept["state"])
    return sim, kept["state"], res, curve


# ---------------------------------------------------------------------------------------------------------------
# geometry at one trigger angle, and the moment balance from it

def geom_at(sim, deg: float, ref: dict[str, float], lt, f_probe: float) -> dict[str, Any] | None:
    """The sim's pose at trigger angle deg (from ref) and what _finger_torque reads from it. None when the pose or
    the release-motion derivative cannot be solved (geometric loss of contact)."""
    from px2_twin.core.frames import DEFAULT_NUT_ORIGIN_B, n_to_b

    if not sim._pull_pose(deg, ref):
        return None
    new_ref = sim._pose_ref()
    mode = sim._hold_string_mode(f_probe)
    _tau, info = sim._finger_torque(deg, f_probe, float(lt.mu), lt, string_mode=mode)
    if not info or "c_ns" not in info:
        return None
    s = info["string"]
    (px, py), u = info["c_ns"]
    (qx, qy), u2 = info["c_st"]
    sb = n_to_b(sim.sx, sim.sy, nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    cnb = n_to_b(px, py, nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    csb = n_to_b(qx, qy, nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    return {
        "deg": float(deg), "ref": new_ref, "nut_deg": float(sim.nut.deg), "sear_deg": float(sim.searB.deg),
        "trigger_deg": float(sim.trigB.deg), "sx": float(sim.sx), "sy": float(sim.sy),
        "c_ns": ((float(px), float(py)), (float(u[0]), float(u[1]))),
        "c_st": ((float(qx), float(qy)), (float(u2[0]), float(u2[1]))),
        "piv": {"nut": (sim.nut.px, sim.nut.py), "sear": (sim.searB.px, sim.searB.py),
                "trig": (sim.trigB.px, sim.trigB.py)},
        "dn": info["dn"], "ds": info["ds"], "dt": info["dt"], "slip_ns": info["slip_ns"],
        "slip_st": info["slip_st"], "tg": info["tg"], "sg_open": sim._sear_open_sign(),
        "arm": {"statics_flat": s["tau_flat"] / f_probe,
                "statics": (s["tau_contact"] / f_probe) if s.get("tau_contact") is not None else s["tau_flat"] / f_probe,
                "statics_cad_seat": s["arm_cad_seat"]},
        "hold_mode": mode, "st_mode": sim._st_mode, "ns_mode": sim._ns_mode,
        # frame B (x forward, z up); normals as angles in B: the force ON THE NUT from the sear, ON THE SEAR from the
        # trigger (the sim's u, u2), atan2(z, x) in degrees
        "string_xz_B": (float(sb[0]), float(sb[1])), "ns_point_xz_B": (float(cnb[0]), float(cnb[1])),
        "st_point_xz_B": (float(csb[0]), float(csb[1])),
        "ns_normal_deg_B": math.degrees(math.atan2(u[1], -u[0])),
        "st_normal_deg_B": math.degrees(math.atan2(u2[1], -u2[0])),
    }


def _cross(r, v):
    return r[0] * v[1] - r[1] * v[0]


def mode_of_model(model: str) -> str:
    return {"statics": "contact", "statics_flat": "flat", "statics_cad_seat": "cad_seat"}[model]


def model_of_mode(mode: str) -> str:
    return {"contact": "statics", "flat": "statics_flat", "cad_seat": "statics_cad_seat"}[mode]


def finger(g: dict[str, Any], f_string: float, mu: float, mu_st: float, gn: float, gs: float, model: str,
           sear_spring: float, trig_spring: float) -> dict[str, float]:
    """_finger_torque's moment balance on the geometry g with friction signs (gn, gs) at (nut-sear, sear-trigger):
    finger torque in the pull sense T (N mm; spring alone when N_st < 0, where the sim returns inf; -inf when the sear
    cannot hold the nut, where the sim returns None), the affine coefficients and the levers."""
    (px, py), u = g["c_ns"]
    (qx, qy), u2 = g["c_st"]
    npv, spv, tpv = g["piv"]["nut"], g["piv"]["sear"], g["piv"]["trig"]
    t = (-u[1], u[0])
    rn, rs = (px - npv[0], py - npv[1]), (px - spv[0], py - spv[1])
    t2 = (-u2[1], u2[0])
    rss, rt = (qx - spv[0], qy - spv[1]), (qx - tpv[0], qy - tpv[1])
    Fn = (u[0] - mu * gn * t[0], u[1] - mu * gn * t[1])
    Fs = (u2[0] - mu_st * gs * t2[0], u2[1] - mu_st * gs * t2[1])
    tg = g["tg"]
    ln = _cross(rn, Fn)
    tau_spr = sear_spring * (-g["sg_open"])
    ls = _cross(rss, Fs)
    a = _cross(rs, (-Fn[0], -Fn[1]))
    b = _cross(rt, (-Fs[0], -Fs[1]))
    tau_ret = -tg * trig_spring
    arm = g["arm"][model]
    out = {"ln": ln, "ls": ls, "tau_spring": -tau_ret * tg}
    if ln >= 0.0 or abs(ls) < 1e-9:
        out.update(T=-math.inf, N_ns=math.nan, N_st=math.nan, A=math.nan, B=math.nan, n0=math.nan, n1=math.nan)
        return out
    tau_str = max(0.0, arm * f_string)
    n_ns = -tau_str / ln
    n_st = -(n_ns * a + tau_spr) / ls
    n0, n1 = -tau_spr / ls, (arm * a) / (ln * ls)          # N_st = n0 + n1 F (F >= 0)
    A, B = -(tau_ret + n0 * b) * tg, -(n1 * b) * tg  # pull-sense finger torque T = A + B F while N_st >= 0
    T = -(tau_ret + max(n_st, 0.0) * b) * tg
    out.update(T=T, N_ns=n_ns, N_st=n_st, A=A, B=B, n0=n0, n1=n1)
    return out


def senses_at(g: dict[str, Any]) -> dict[str, tuple[float, float]]:
    """Friction signs of the pulling motion (the sim's slip signs) and of the returning one (both reversed)."""
    sg = lambda x: (x > 0.0) - (x < 0.0)
    sn, ss = float(sg(g["slip_ns"])), float(sg(g["slip_st"]))
    return {"pull": (sn, ss), "return": (-sn, -ss)}


def neutral_deg(g: dict[str, Any]) -> float:
    """R6's neutral angle at this pose: _eval_trigger_forces' atan2(rt x n, |rt . n|), n = force on the trigger from
    the sear (= -u2). Pure geometry (no force, no friction, no spring)."""
    (qx, qy), u2 = g["c_st"]
    tpv = g["piv"]["trig"]
    rt = (qx - tpv[0], qy - tpv[1])
    n = (-u2[0], -u2[1])
    return math.degrees(math.atan2(rt[0] * n[1] - rt[1] * n[0], max(1e-6, abs(rt[0] * n[0] + rt[1] * n[1]))))


# ---------------------------------------------------------------------------------------------------------------
# solving every angle once

class Solver:
    """Poses solved in ascending angle order from the latched state (each from the previous pose, as the sim's own
    pull walks), cached by angle."""

    def __init__(self, sim, state: dict[str, Any], lt, f_probe: float) -> None:
        self.sim, self.state, self.lt, self.f = sim, state, lt, f_probe
        self.cache: dict[float, dict[str, Any] | None] = {}
        self.ref0 = {"nut": state["nut"], "sear": state["sear"], "sx": state["sx"], "sy": state["sy"]}

    def solve(self, angles) -> None:
        todo = sorted({float(a) for a in angles} - set(self.cache))
        if not todo:
            return
        known = sorted(a for a, g in self.cache.items() if g is not None)
        for a in todo:
            prev = [k for k in known if k <= a]
            ref = self.cache[prev[-1]]["ref"] if prev else self.ref0
            g = geom_at(self.sim, a, ref, self.lt, self.f)
            self.cache[a] = g
            if g is not None:
                known.append(a)
                known.sort()

    def __call__(self, a: float) -> dict[str, Any] | None:
        a = float(a)
        if a not in self.cache:
            self.solve([a])
        return self.cache[a]


def flip_angles(S: Solver, xs: np.ndarray, tol: float = 1e-6) -> list[dict[str, Any]]:
    """Angles where a slip sense changes sign, bisected on the sim's own slip rates to tol."""
    out = []
    gs = [S(x) for x in xs]
    for key in ("slip_ns", "slip_st"):
        for i in range(len(xs) - 1):
            g0, g1 = gs[i], gs[i + 1]
            if g0 is None or g1 is None:
                continue
            if (g0[key] > 0.0) != (g1[key] > 0.0):
                lo, hi = float(xs[i]), float(xs[i + 1])
                s0 = g0[key] > 0.0
                while hi - lo > tol:
                    m = 0.5 * (lo + hi)
                    gm = S(m)
                    if gm is None:
                        break
                    if (gm[key] > 0.0) == s0:
                        lo = m
                    else:
                        hi = m
                out.append({"deg": 0.5 * (lo + hi), "contact": "nut-sear" if key == "slip_ns" else "sear-trigger",
                            "bracket": [lo, hi], "from_sign": 1 if s0 else -1})
    return sorted(out, key=lambda f: f["deg"])


# ---------------------------------------------------------------------------------------------------------------
# columns

POSE_COLS = {
    "nut_deg": ("deg", "pose"), "sear_deg": ("deg", "pose"), "trigger_body_deg": ("deg", "pose"),
    "string_xz_B": ("mm", "shape"), "ns_point_xz_B": ("mm", "shape"), "st_point_xz_B": ("mm", "shape"),
    "ns_normal_deg_B": ("deg", "pose"), "st_normal_deg_B": ("deg", "pose"), "neutral_deg": ("deg", "pose"),
}


def pose_row(g: dict[str, Any]) -> dict[str, Any]:
    return {"nut_deg": g["nut_deg"], "sear_deg": g["sear_deg"], "trigger_body_deg": g["trigger_deg"],
            "string_xz_B": list(g["string_xz_B"]), "ns_point_xz_B": list(g["ns_point_xz_B"]),
            "st_point_xz_B": list(g["st_point_xz_B"]), "ns_normal_deg_B": g["ns_normal_deg_B"],
            "st_normal_deg_B": g["st_normal_deg_B"], "neutral_deg": neutral_deg(g)}


def force_row(g: dict[str, Any], signs: dict[str, tuple[float, float]], fr: dict[str, Any], f_latched: float,
              r: float, legacy_F: float | None = None) -> dict[str, Any]:
    """Affine coefficients per friction sense (the Play model, fr["model"]) and the pull models at the latched force
    (pull sense), with the segment's friction signs."""
    row: dict[str, Any] = {}
    for sense in SENSES:
        gn, gs = signs[sense]
        o = finger(g, f_latched, fr["mu"], fr["mu_st"], gn, gs, fr["model"], fr["sear_spring"], fr["trig_spring"])
        row.update({f"{sense}_a_N": o["A"] / r, f"{sense}_b": o["B"] / r, f"{sense}_nst0_N": o["n0"],
                    f"{sense}_nst1": o["n1"], f"{sense}_ln_mm": o["ln"]})
    gn, gs = signs["pull"]
    for m in ("statics", "statics_cad_seat", "statics_flat"):
        o = finger(g, f_latched, fr["mu"], fr["mu_st"], gn, gs, m, fr["sear_spring"], fr["trig_spring"])
        row[f"F_{m}_N"] = o["T"] / r
    return row


def force_cols(src: str, model: str) -> dict[str, dict[str, Any]]:
    cols = {}
    for sense in SENSES:
        what = ("friction against the pull (the sim's slip senses)" if sense == "pull"
                else "friction against the return (both slip senses reversed: the sim's fric handle)")
        b = f"latch_contact _finger_torque moment balance, model {model}, {what}"
        cols.update({
            f"{sense}_a_N": TP._col("N", "load", src, b + "; finger force at F_string = 0 of the affine law "
                                    "F = a + b F_string (valid while N_st >= 0)"),
            f"{sense}_b": TP._col("N/N", "load", src, b + "; finger force per newton of string force"),
            f"{sense}_nst0_N": TP._col("N", "load", src, b + "; N_st = nst0 + nst1 F_string; N_st < 0: the sear "
                                       "leaves the trigger, finger force = the trigger spring alone"),
            f"{sense}_nst1": TP._col("N/N", "load", src, b),
            f"{sense}_ln_mm": TP._col("mm", "load", src, b + "; nut lever of the nut-sear force per unit normal "
                                      "force; >= 0 means the sear cannot hold the nut (break)"),
        })
    for m in ("statics", "statics_cad_seat", "statics_flat"):
        cols[f"F_{m}_N"] = TP._col("N", "load", src, f"pull-sense finger force of the sim's {m} model at the build's "
                                   "latched string force (the band of the sim's pull models)")
    return cols


def _tab(xs, cols, rows, check_x, check_rows, against) -> dict[str, Any]:
    tab = TP.make_table("trigger_deg", np.asarray(xs), cols, rows, np.asarray(check_x), check_rows, against)
    tab["x"]["unit"] = "deg"
    return tab


# ---------------------------------------------------------------------------------------------------------------
# breaks, self-return and the friction-held band

def sim_break(sim, state, f_string: float, mu: float, lt) -> float | None:
    """latch_contact's own break search (_static_pull's scan on HOLD_SCAN_DEG, integer bisection on
    BREAK_LATTICE_DEG, with _held_at) from the build's start state, for another string force / friction / springs."""
    _restore(sim, state)
    ref = sim._pose_ref()
    q, scan = sim.BREAK_LATTICE_DEG, sim.HOLD_SCAN_DEG
    last_ok, last_ref, fail = None, dict(ref), None
    for j in range(int(PHI_MAX_DEG / scan) + 1):
        deg = j * scan
        if sim._held_at(deg, ref, f_string, mu, lt):
            ref = sim._pose_ref()
            last_ok, last_ref = deg, dict(ref)
            continue
        fail = deg
        break
    if fail is None:
        _restore(sim, state)
        return None
    if last_ok is None:
        _restore(sim, state)
        return 0.0
    lo, hi = int(math.floor(last_ok / q + 1e-9)), int(math.ceil(fail / q - 1e-9))
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if sim._held_at(mid * q, last_ref, f_string, mu, lt):
            lo = mid
        else:
            hi = mid
    _restore(sim, state)
    return hi * q


def crossing(xs, ys) -> float | None:
    """First x where the sampled ys goes from >= 0 to < 0, linear in the cell; None if never."""
    for i in range(len(xs)):
        if not ys[i] >= 0.0:
            if i == 0:
                return float(xs[0])
            y0, y1 = ys[i - 1], ys[i]
            if not math.isfinite(y1):
                return float(xs[i])
            return float(xs[i - 1] + (xs[i] - xs[i - 1]) * y0 / (y0 - y1))
    return None


def lattice_up(x: float | None, q: float) -> float | None:
    return None if x is None else math.ceil(x / q - 1e-12) * q


def lattice_break(S: Solver, x: float | None, q: float, fr: dict[str, Any], f_string: float, r: float) -> float | None:
    """The break on the sim's lattice. ``x`` is the crossing interpolated in a pose cell (good to about 1e-6 deg), so
    within 0.05 lattice step (1.2e-5 deg) of a lattice angle it cannot decide which way to round. There the exact pose at
    that lattice angle decides, as in the sim's own search (_held_at): lost there, it is the break; held, the next one."""
    up = lattice_up(x, q)
    if x is None or abs(x / q - round(x / q)) > 0.05:
        return up
    k = round(x / q)
    c = statics_curves(S, [k * q], fr, f_string, r)
    held = c["ln_pull"][0] < 0.0 and c["pull"][0] >= 0.0
    return (k + 1) * q if held else k * q


def statics_curves(S: Solver, xs, fr: dict[str, Any], f_string: float, r: float) -> dict[str, np.ndarray]:
    """Pull and return finger force (N) and the pull-sense nut lever on exact poses at xs, with each angle's own
    slip senses."""
    pull, ret, lnp = [], [], []
    for x in xs:
        g = S(x)
        if g is None:
            pull.append(-math.inf)
            ret.append(-math.inf)
            lnp.append(1.0)
            continue
        sg = senses_at(g)
        p = finger(g, f_string, fr["mu"], fr["mu_st"], *sg["pull"], fr["model"], fr["sear_spring"], fr["trig_spring"])
        q = finger(g, f_string, fr["mu"], fr["mu_st"], *sg["return"], fr["model"], fr["sear_spring"],
                   fr["trig_spring"])
        pull.append(p["T"] / r)
        ret.append(q["T"] / r)
        lnp.append(p["ln"])
    return {"pull": np.array(pull), "return": np.array(ret), "ln_pull": np.array(lnp)}


def return_band(S: Solver, xs, fr: dict[str, Any], f_string: float, r: float, q: float) -> dict[str, Any]:
    """Self-return limit (first angle where the returning finger force is no longer positive: a released trigger
    below it goes back to rest), the break (first angle where the pulling one is negative or the nut is lost) and
    R6's frictionless neutral-angle crossing, on exact poses at xs (linear in the cell, then up to the lattice q)."""
    c = statics_curves(S, xs, fr, f_string, r)
    ret = crossing(xs, c["return"])
    brk = crossing(xs, np.where(c["ln_pull"] < 0.0, c["pull"], -math.inf))
    neu = [neutral_deg(S(x)) if S(x) is not None else math.nan for x in xs]
    neu_cross = crossing(xs, -np.array(neu))
    return {"F_N": f_string, "mu_ns": fr["mu"], "mu_st": fr["mu_st"],
            "self_return_below_deg": ret, "self_return_below_lattice_deg": lattice_up(ret, q),
            "break_deg": brk, "break_lattice_deg": lattice_break(S, brk, q, fr, f_string, r),
            "held_band_deg": None if ret is None or brk is None else [ret, brk],
            "neutral_crosses_zero_deg": neu_cross, "neutral_at_rest_deg": neu[0],
            "return_force_at_rest_N": float(c["return"][0]), "pull_force_at_rest_N": float(c["pull"][0])}


# ---------------------------------------------------------------------------------------------------------------
# inertia from the CAD export, and the release replay

def trigger_inertia(mesh_set: str = MESH_SET, pivot_xz=(-215.89, 6.0)) -> dict[str, Any]:
    """Moment of inertia of the trigger assembly about its pivot axis (y B) from the CAD export's meshes: volume
    integrals of each closed body (trimesh), parallel axis to the pivot, densities assumed (7075 2.81, steel 7.85
    g/cm^3). assumed: densities, the export's bodies are the trigger's moving parts, the pivot pin does not turn."""
    import trimesh

    sc = trimesh.load(REPO / "data" / "meshes" / mesh_set / "px2.glb", force="scene")
    parts, tot = [], 0.0
    for node, rho in TRIGGER_BODIES:
        T, gname = sc.graph[node]
        m = sc.geometry[gname].copy()
        m.apply_transform(T)
        m.merge_vertices()
        c = m.center_mass
        d2 = (c[0] - pivot_xz[0]) ** 2 + (c[2] - pivot_xz[1]) ** 2
        i_kgm2 = (float(m.moment_inertia[1, 1]) + float(m.volume) * d2) * rho * 1e-6
        tot += i_kgm2
        parts.append({"node": node, "volume_mm3": float(m.volume), "mass_g": float(m.volume) * rho * 1e3,
                      "com_xz_B": [float(c[0]), float(c[2])], "I_pivot_kg_m2": i_kgm2,
                      "closed": bool(m.is_watertight)})
    return {"I_kg_m2": tot, "parts": parts, "mesh_set": mesh_set, "pivot_xz_B": list(pivot_xz),
            "provenance": "assumed", "basis": ("CAD export meshes (data/meshes/%s/px2.glb), divergence-theorem volume "
                                               "integrals, parallel axis to the trigger pivot; densities assumed "
                                               "(7075-T6 2.81, steel 7.85 g/cm^3)") % mesh_set}


def _release_module():
    p = REPO / "docs" / "trig_stops" / "release_model.py"
    spec = importlib.util.spec_from_file_location("trig_stops_release_model", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SEAR_STOP_FILE = REPO / "data" / "twin" / "builds" / "p2_sized_sear_stop.json"


def sear_stop_inputs() -> dict[str, Any]:
    """TWIN-SEAR-1219: the approved sear stop's inputs (stock 1.4 mm spring on the moved pin D, the 7075 sear's mass and
    inertia from CAD, the flat lug on the Flexfill 98A block), each with its source and label
    (docs/twin/TWIN-SEAR-1219/sear_inputs.py writes the file)."""
    import json

    return json.loads(SEAR_STOP_FILE.read_text(encoding="utf-8"))


LATCH_SPEC_FILE = REPO / "data" / "twin" / "builds" / "p2_pick_latch_spec.json"
SLEEVE_LAW_FILE = REPO / "docs" / "trig_stops" / "stops_recommended.json"


def open_stops() -> dict[str, Any]:
    """The nut's and the sear's open stops as drawn (cad_contact.open_stops), in latch_contact's angles."""
    import json

    return json.loads(LATCH_SPEC_FILE.read_text(encoding="utf-8"))["cad_contact"]["readback"]["open_stops"]


def nut_sleeve_curve():
    """Force (N) of the nut's printed TPU 95A sleeve on its dowel against how far the nut has pushed in (m): TRIG-STOPS' law
    of the drawn sleeve (docs/trig_stops/stops_recommended.py sleeve_law, 60 MPa assumed; bench test 0b accepts 54.3-143.5),
    elastic. F = C d^1.5 in the sleeve's wall, in series with the dowel's bending; past 98 % of the wall the dowel alone,
    as there. A table with a plain look-up: it is read at every 1e-7 s step."""
    import json

    law = json.loads(SLEEVE_LAW_FILE.read_text(encoding="utf-8"))["laws"]["nut"]
    C, kb, t = float(law["C"]), float(law["k_bend_N_per_mm"]), float(law["wall_mm"])
    dl = np.linspace(0.0, 0.98 * t, 4000)
    F = C * dl ** 1.5
    pen = dl + F / kb
    end, n = float(pen[-1]), 8000
    tab, last = np.interp(np.linspace(0.0, end, n + 1), pen, F).tolist(), float(F[-1])

    def curve(pen_m: float) -> float:
        p = pen_m * 1e3
        if p >= end:
            return last + 50.0 * kb * (p - end)
        q = p / end * n
        i = int(q)
        return tab[i] + (q - i) * (tab[i + 1] - tab[i])

    return curve


def sear_stop_setup(M) -> dict[str, Any]:
    """The release model ``M`` (a fresh module from ``_release_module``) put on the approved sear stop: its sear spring
    table replaced by the new spring's closing curve, and the keyword arguments of ``M.run`` for the sear (inertia from
    CAD, the 98A block law at Play's modulus) and the nut (its printed sleeve's law). First contact with the block is read
    from the drawn parts in latch_contact's angles (30.6 deg): SEAR-ASM's 33.4 deg is a turn from the CAD's drawn, nearly
    closed pose, 2.79 deg away, and used as an angle here it let the sear that much too deep (TWIN-TRUTH-FIX). Returns {"kw": run's keywords, "meta": what the pack records}."""
    S = sear_stop_inputs()
    cv = np.array(S["spring"]["closing_curve"]["opening_deg_Nmm"], dtype=float)
    M.TSEAR = np.interp(M._PH / M.D2R, cv[:, 0], cv[:, 1]) * 1e-3          # N m closing, held past both ends
    st = S["stop"]
    E = float(st["E_c_MPa"][st["E_c_play"]])
    k_M = E * float(st["width_mm"]) * float(st["I2_mm2"])                    # N mm per unit sin(dtheta)
    a_mm = 0.5 * (float(st["r_mm"][0]) + float(st["r_mm"][-1]))           # arm the law is written at (any arm: M exact)

    def block(pen_m: float) -> float:
        return k_M * math.sin(pen_m / (a_mm * 1e-3)) / a_mm                 # N at the arm a_mm

    kw = {"I_sear": float(S["sear"]["I_total_kg_m2"]), "curve_sear": block, "curve_nut": nut_sleeve_curve(),
          "sear_stop": (float(open_stops()["sear_block_open_deg"]), a_mm)}
    meta = {"I_sear_kg_m2": kw["I_sear"], "sear_stop_open_deg": kw["sear_stop"][0], "block_arm_mm": a_mm,
            "block_E_c_MPa": E, "block_E_c_name": st["E_c_play"], "block_M_per_sin_Nmm": k_M,
            "spring_latch_closing_Nmm": S["spring"]["latch_closing_Nmm"],
            "source": str(SEAR_STOP_FILE.relative_to(REPO)).replace("\\", "/"),
            "label": ("sear inertia from CAD (7075 body + the steel parts that turn with it, densities assumed); spring "
                      "assumed (stock part, coil formula) on SEAR-CAD's wire model; block law estimate (SEAR-CAD linear "
                      "Winkler), E_c %s %.1f MPa of the 98A band 42.3-200 (assumed); elastic" % (st["E_c_play"], E))}
    return {"kw": kw, "meta": meta, "block_M_per_sin_Nmm": k_M, "inputs": S}


SETTLE_MS = 0.5   # drawn time from the end of the release run (still bouncing) to the open rest pose, assumed


def release_poses(sim, lc: dict[str, Any]) -> dict[str, Any]:
    """What release_replay needs of a build: ``latched`` (nut_on_open_sear from latch_contact's last pose before the
    break) and ``rest`` (its first frame, the latch open and at rest). Play's trigger pack and the timeline
    (twin/timeline_gaps) both take it from here, so both replay the same release."""
    brk = [f for f in lc["frames"] if f["phase"] == "trigger_pull"][-1]
    far = lc["frames"][0]
    return {"latched": nut_on_open_sear(sim, float(brk["nut_deg"]), float(brk["sear_deg"])),
            "rest": {"nut_deg": float(far["nut_deg"]), "sear_deg": float(far["sear_deg"])}}


def nut_on_open_sear(sim, nut_deg: float, sear_deg: float) -> list[list[float]]:
    """Where the nut rests on the sear between the pose at the build's break (nut_deg, sear_deg) and latch_contact's
    zero: [nut deg, sear opening deg] pairs in latch_contact's frame (0 = its zero), the sear opened in 0.25 deg steps,
    latch_contact's own contact (_nut_on_sear: the two outlines only). The first pair is the break's."""
    snap = _snap(sim)
    sg = sim._sear_open_sign()
    open0 = sg * sear_deg
    pts = [[nut_deg, open0]]
    ref, so = pts[0][0], open0
    while pts[-1][0] < 0.0 and so < open0 + 8.0:
        so += 0.25
        sim.searB.set(sg * so)
        n = sim._nut_on_sear(ref)
        if n is None:
            break
        ref = float(n)
        if ref > pts[-1][0]:
            pts.append([ref, so])
    _restore(sim, snap)
    return pts


def release_from_latched(M, latched: list[list[float]]) -> dict[str, Any]:
    """The release model ``M`` (a fresh module) started at the build's own latched pose. TRIG-STOPS drew its geometry with
    the latched nut and sear at latch_contact's zero; since the sear's zero is read on the CAD nose dowel
    (CAD-RESYNC-NEXT, 12-22) the build latches past it (nut -1.75 deg, sear 2.88 deg closed at the break), so opening
    angles counted from zero and added to the latched pose stopped both parts short by that much. Here the model's tables
    are counted from the first pair of ``latched`` (nut_on_open_sear): below zero the string follows the horn's slope at
    zero and the sear latch_contact's nut-sear contact, above it TRIG-STOPS' tables as they are. Its stops stay where they
    are in latch_contact's frame. Returns {"start", "nut_stop"}: the pose, and run()'s nut stop from it."""
    from scipy.interpolate import PchipInterpolator

    P = np.array(latched, dtype=float)
    th0 = float(P[0, 0]) * M.D2R
    th = M._TH + th0                                                   # latch_contact's nut angle at each table node
    up, dn = np.clip(th, 0.0, 60.0 * M.D2R), np.minimum(th, 0.0)
    so_ext = dso = np.zeros_like
    if th0 < 0.0:
        if len(P) < 2 or P[-1, 0] < 0.0:
            raise TP.ToyPackRefused(f"release replay: no nut-sear contact from the latched pose {latched[0]} to zero")
        f = PchipInterpolator(P[:, 0] * M.D2R, P[:, 1] * M.D2R)
        dso = f.derivative()

        def so_ext(a):
            return f(a) - f(0.0)
    clear = np.minimum(up, M.TH_CLEAR)
    g = M.G(clear) + M.DG(0.0) * dn
    p = M.P(up) + so_ext(dn)
    dp = np.where(th < 0.0, dso(dn), np.where(th > 60.0 * M.D2R, 0.0, M.DP(up)))
    ph0 = float(p[0])
    M.TG, M.TDG = g - g[0], np.where(th < 0.0, M.DG(0.0), M.DG(clear))
    M.TP, M.TDP = p - ph0, dp
    M.TH_CLEAR = M.TH_CLEAR - th0
    ns = open_stops()                                                  # the drawn sleeve, not TRIG-HW's old bare pin
    return {"start": {"nut_deg": th0 / M.D2R, "sear_open_deg": ph0 / M.D2R},
            "nut_stop": (float(ns["nut_open_deg"]) - th0 / M.D2R, float(ns["nut_contact_arm_mm"]))}


def release_replay(F0: float, bolt_gr: float = 154.0, every: int = 100,
                   latched: list[list[float]] | None = None, rest: dict[str, float] | None = None) -> dict[str, Any]:
    """docs/trig_stops/release_model.run (model "bow", the nut on its printed sleeve, the sear on the approved stop:
    TWIN-SEAR-1219's ``sear_stop_setup``, undamped contacts, 1e-7 s) at F0, with its state recorded every ``every``
    steps. ``latched``: the build's latched pose (nut_on_open_sear), the pose the recorded opening angles are counted
    from and Play adds them to (release_from_latched); None: latch_contact's zero. ``rest``: latch_contact's open pose
    {nut_deg, sear_deg}: the run ends with both parts still bouncing (its contacts are undamped), so one last row puts
    them where they come to rest, SETTLE_MS later (drawn, not simulated). The stepping below is run()'s loop unchanged plus the recorder; its summary must equal run()'s own (checked
    here, bit for bit)."""
    M = _release_module()
    k_stop = M.K_HARD                    # run()'s argument; both stops have their own law (curve_nut, curve_sear)
    ss = sear_stop_setup(M)
    latched = [[0.0, 0.0]] if latched is None else latched
    at = release_from_latched(M, latched)
    ss["kw"]["sear_stop"] = (ss["kw"]["sear_stop"][0] - at["start"]["sear_open_deg"], ss["kw"]["sear_stop"][1])
    ss["kw"]["nut_stop"] = at["nut_stop"]
    ref = M.run(F0, bolt_gr, k_stop, **ss["kw"])
    I_n, I_s = M.INPUTS["I_nut_kg_m2"]["value"], ss["kw"]["I_sear"]
    cs, cn = ss["kw"]["curve_sear"], ss["kw"]["curve_nut"]
    ks = M.INPUTS["k_str_N_per_mm"]["value"] * 1e3
    m = M.INPUTS["m_str_g"]["value"] * 1e-3 + bolt_gr * M.GRAIN_G * 1e-3
    th_ns, a_ns = ss["kw"]["nut_stop"][0] * M.D2R, ss["kw"]["nut_stop"][1] * 1e-3
    ph_ss, a_ss = ss["kw"]["sear_stop"][0] * M.D2R, ss["kw"]["sear_stop"][1] * 1e-3
    Kns = M.K_NS_CONTACT * (5e-3) ** 2
    c_str = 2 * M.ZETA_CONTACT * math.sqrt(M.K_STRING_CONTACT * m)
    c_ns = 2 * M.ZETA_CONTACT * math.sqrt(Kns * I_s)
    Mb = M.INPUTS["M_bow_g"]["value"] * 1e-3
    e0 = F0 / ks
    dt, t_end = 1e-7, 8e-3
    _lk = M._lk
    st = {"xb": 0.0, "vb": 0.0}
    x = F0 / M.K_STRING_CONTACT
    th = 0.0
    ph = _lk(M.TP, 0.0) - (F0 * _lk(M.TDG, 0.0) / max(_lk(M.TDP, 0.0), 1e-9)) / Kns
    xd = thd = phd = 0.0
    t = 0.0
    nut_done = sear_done = False
    nut_in = sear_in = False
    rows = [[0.0, x * 1e3, th / M.D2R, ph / M.D2R]]
    events = {}

    def acc(x, xd, th, thd, ph, phd):
        e = st["xb"] - x + e0
        fx = ks * e if e > 0.0 else 0.0
        Tn = 0.0
        Ts = -_lk(M.TSEAR, ph, M._PH[0])
        if th < M.TH_CLEAR:
            pen = x - _lk(M.TG, th)
            if pen > 0.0:
                dg = _lk(M.TDG, th)
                rate = xd - dg * thd
                lam = M.K_STRING_CONTACT * pen + c_str * rate
                if lam < 0.0:
                    lam = 0.0
                fx -= lam
                Tn += lam * dg
        pen_s = _lk(M.TP, th) - ph
        if pen_s > 0.0:
            dp = _lk(M.TDP, th)
            rate = dp * thd - phd
            C = Kns * pen_s + c_ns * rate
            if C < 0.0:
                C = 0.0
            Ts += C
            Tn -= C * dp
        if th > th_ns:
            Tn -= cn((th - th_ns) * a_ns) * a_ns * 1.0
        if ph > ph_ss:
            Ts -= cs((ph - ph_ss) * a_ss) * a_ss * 1.0      # run(): stop_force(pen, kss, cs) * a_ss * e2 (e2 = 1.0)
        return fx / m, Tn / I_n, Ts / I_s

    for k in range(int(t_end / dt)):
        ax, an, as_ = acc(x, xd, th, thd, ph, phd)
        e = st["xb"] - x + e0
        st["vb"] += (F0 - (ks * e if e > 0.0 else 0.0)) / Mb * dt
        st["xb"] += st["vb"] * dt
        xd += ax * dt; thd += an * dt; phd += as_ * dt
        x += xd * dt; th += thd * dt; ph += phd * dt
        t += dt
        if "string_clear_ms" not in events and th >= M.TH_CLEAR:
            events["string_clear_ms"] = t * 1e3
        if not nut_done:
            if th > th_ns and not nut_in:
                nut_in = True
                events["nut_stop_ms"] = t * 1e3
            if nut_in and th <= th_ns:
                nut_done = True
        if not sear_done:
            if ph > ph_ss and not sear_in:
                sear_in = True
                events["sear_stop_ms"] = t * 1e3
            if sear_in and ph <= ph_ss:
                sear_done = True
        if (k + 1) % every == 0:
            rows.append([t * 1e3, x * 1e3, th / M.D2R, ph / M.D2R])
        if nut_done and sear_done:
            break
    if (k + 1) % every:
        rows.append([t * 1e3, x * 1e3, th / M.D2R, ph / M.D2R])
    same = (abs(events.get("nut_stop_ms", -1) - (ref["nut"].get("t_contact_ms") or -1)) == 0.0
            and abs(events.get("sear_stop_ms", -1) - (ref["sear"].get("t_contact_ms") or -1)) == 0.0
            and (ref["string_clear_ms"] is None or events.get("string_clear_ms") == ref["string_clear_ms"])
            and abs(t * 1e3 - ref["t_end_ms"]) == 0.0)
    if not same:
        raise TP.ToyPackRefused(f"release replay does not reproduce release_model.run at {F0} N: {events} vs "
                                f"{ref['nut'].get('t_contact_ms')}, {ref['sear'].get('t_contact_ms')}, "
                                f"{ref['string_clear_ms']}, {ref['t_end_ms']}")
    if rest is not None:
        rows.append([rows[-1][0] + SETTLE_MS, rows[-1][1], rest["nut_deg"] - at["start"]["nut_deg"],
                     -rest["sear_deg"] - at["start"]["sear_open_deg"]])
    return {"F0_N": F0, "bolt_gr": bolt_gr, "k_stop_N_per_m": k_stop, "model": "bow", "dt_s": dt,
            "every_steps": every, "latched": latched, "start": at["start"], "rest": rest,
            "settle_ms": None if rest is None else SETTLE_MS, "columns": ["t_ms", "string_x_mm", "nut_open_deg", "sear_open_deg"],
            "rows": rows, "events": events,
            "run_summary": {"nut": ref["nut"], "sear": ref["sear"], "string_clear_ms": ref["string_clear_ms"],
                            "t_end_ms": ref["t_end_ms"]},
            "label": ("simulated, docs/trig_stops/release_model.py (TRIG-STOPS): a SEPARATE model, not coupled to the "
                      "shot (shot_dynamics releases the string at once); rigid bodies, penalty contacts, no friction "
                      "(energies are upper bounds), the trigger not modelled after the break; nut and sear angles "
                      "are opening angles from the latched pose at the build's break, `start` in latch_contact's frame "
                      "(nut + = opening, sear + = opening = - twin sear angle), string x forward from the latched seat; bolt %.0f gr assumed; sear on the approved "
                      "stop (TWIN-SEAR-1219: 98A block law, sear inertia from CAD, stock 1.4 mm spring), nut on its TPU sleeve (TRIG-STOPS law, 60 MPa assumed), both where the CAD parts meet; the last row is "
                      "latch_contact's open rest pose, drawn %.1f ms after the run's end (assumed)" % (bolt_gr, SETTLE_MS)),
            "sear_stop": _sear_stop_result(ref, ss),
            "reproduces_run": True}


def roll_limit(sim, state: dict[str, Any], sear_break_deg: float, open_max_deg: float,
               trig_from_deg: float = 0.0) -> dict[str, Any]:
    """Gabriel 12-20 ("the sear roller clips the trigger"): after the break the sear opens (the release replay) and its
    roller rolls over the trigger. latch_contact's own outlines (the polygon contact of the pull statics, _overlap)
    give, for each sear angle, the smallest trigger angle at which the two do not overlap: below it the trigger is in
    the sear's way. Play holds the trigger at or above it (the sear pushes it rearward, past the finger). Pure
    geometry; the release model itself does not see the trigger (it assumes the trigger has left the sear)."""
    from px2_twin.sims.latch_contact.sim import _overlap

    snap = _snap(sim)
    sear, trig = sim.searB, sim.trigB
    sg = sim._sear_open_sign()
    opens = np.unique(np.concatenate([np.arange(0.0, 2.0, 0.05), np.arange(2.0, open_max_deg + 1.5, 0.25)]))
    step = 0.05
    lims = []
    for so in opens:
        sear.set(sear_break_deg + sg * float(so))
        # TRIG-INSERT: scan UP from the trigger's angle at the break (the opening roller pushes the trigger up from
        # there). The old scan down from the stop took the first overlap it met, which for the first few degrees of
        # opening is the sear body meeting the trigger near its stop, not the roller: Play then put the trigger at
        # the stop, 0.4-0.75 mm into the sear on the meshes.
        p = float(trig_from_deg)
        trig.set(sim._trigger_pose_deg(p))
        if not _overlap(sear, trig, sim._ov):
            lims.append(p)
            continue
        while p < OVERTRAVEL_STOP_DEG:
            q = min(p + step, OVERTRAVEL_STOP_DEG)
            trig.set(sim._trigger_pose_deg(q))
            if not _overlap(sear, trig, sim._ov):
                break
            p = q
        else:
            lims.append(OVERTRAVEL_STOP_DEG)      # not clear even at the stop: the sear is blocked by the trigger
            continue
        lo, hi = p, q
        while hi - lo > 1e-4:
            mid = 0.5 * (lo + hi)
            trig.set(sim._trigger_pose_deg(mid))
            if _overlap(sear, trig, sim._ov):
                lo = mid
            else:
                hi = mid
        lims.append(hi)
    _restore(sim, snap)
    return {"sear_open_deg": [float(x) for x in opens], "trigger_min_deg": lims, "sear_break_deg": float(sear_break_deg),
            "basis": ("latch_contact outlines (polygon contact, _overlap): smallest trigger angle at or above the "
                      "trigger's angle at the build's break with the sear and the trigger apart (scanned up from there), "
                      "sear opened by sear_open_deg from its pose at the build's break; bisected to 1e-4 deg"),
            "open_sign": float(sg),
            "note": ("kinematic: the sear (driven by the string through the nut) is taken as stronger than the finger "
                     "(<= 45 N); the release replay does not include the trigger's push back on the sear")}


ROLL_OPEN_DEG = 52.0   # the roller limit reaches at least this sear opening: a shot's own release opens it further than TRIG-STOPS'


def release_from_string(t_s: list[float], x_mm: list[float], v_mm_s: list[float], latched: list[list[float]],
                        rest: dict[str, float], every: int = 100) -> dict[str, Any]:
    """The release model's nut and sear driven by one shot's own string: ``x_mm`` forward of latched at ``t_s`` with its
    speed ``v_mm_s`` (the shot sim's samples, cubic Hermite between them). release_replay turns the nut with a string of
    its own, at full pull from t = 0; the shot's stands slack first (its nock is narrower than the nut), so the drawn nut
    ran ahead of the drawn string. Here the string moves as the shot says (the nut does not slow it) and pushes the front
    horn, one way: the hook is open behind the string (CAD NutV2 outline), so a nut thrown ahead by the sear runs free.
    Same tables, contacts, inertias, stops, step and end rule as release_replay, from the same latched pose, with the
    same drawn last row. Both Play (the shot pack's ``release``) and the timeline (twin/timeline_gaps) call this on the
    same samples."""
    M = _release_module()
    ss = sear_stop_setup(M)
    at = release_from_latched(M, latched)
    I_n, I_s = M.INPUTS["I_nut_kg_m2"]["value"], ss["kw"]["I_sear"]
    cs, cn = ss["kw"]["curve_sear"], ss["kw"]["curve_nut"]
    th_ns, a_ns = at["nut_stop"][0] * M.D2R, at["nut_stop"][1] * 1e-3
    ph_ss, a_ss = (ss["kw"]["sear_stop"][0] - at["start"]["sear_open_deg"]) * M.D2R, ss["kw"]["sear_stop"][1] * 1e-3
    Kns, Ks, clear = M.K_NS_CONTACT * (5e-3) ** 2, M.K_STRING_CONTACT, float(M.TH_CLEAR)
    TG, TDG, TP_, TDP, TS = (a.tolist() for a in (M.TG, M.TDG, M.TP, M.TDP, M.TSEAR))
    ph_lo, _lk = float(M._PH[0]), M._lk
    dt, t_end = 1e-7, 8e-3
    T = np.asarray(t_s, float)
    ts = np.arange(int(t_end / dt)) * dt
    ts = ts[ts <= T[-1]]
    i = np.clip(np.searchsorted(T, ts, side="right") - 1, 0, len(T) - 2)
    X, V = np.asarray(x_mm, float) * 1e-3, np.asarray(v_mm_s, float) * 1e-3
    h = T[i + 1] - T[i]
    u = (ts - T[i]) / h
    xs = ((2 * u**3 - 3 * u**2 + 1) * X[i] + (u**3 - 2 * u**2 + u) * h * V[i] + (-2 * u**3 + 3 * u**2) * X[i + 1]
          + (u**3 - u**2) * h * V[i + 1]).tolist()
    th = thd = phd = 0.0
    ph = _lk(TP_, 0.0)
    rows: list[list[float]] = []
    events: dict[str, float] = {}
    nut_done = sear_done = False
    press = lead = 0.0
    for k, x in enumerate(xs):
        t = k * dt * 1e3
        if k % every == 0:
            rows.append([t, x * 1e3, th / M.D2R, ph / M.D2R])
        Tn, Ts = 0.0, -_lk(TS, ph, ph_lo)
        if th < clear:
            pen = x - _lk(TG, th)
            press, lead = max(press, pen), max(lead, -pen)
            if pen > 0.0:
                Tn += Ks * pen * _lk(TDG, th)
        elif "string_clear_ms" not in events:
            events["string_clear_ms"] = t
        pen = _lk(TP_, th) - ph
        if pen > 0.0:
            Ts += Kns * pen
            Tn -= Kns * pen * _lk(TDP, th)
        if th > th_ns:
            events.setdefault("nut_stop_ms", t)
            Tn -= cn((th - th_ns) * a_ns) * a_ns
        elif "nut_stop_ms" in events:
            nut_done = True
        if ph > ph_ss:
            events.setdefault("sear_stop_ms", t)
            Ts -= cs((ph - ph_ss) * a_ss) * a_ss
        elif "sear_stop_ms" in events:
            sear_done = True
        if nut_done and sear_done:
            break
        thd += Tn / I_n * dt
        phd += Ts / I_s * dt
        th += thd * dt
        ph += phd * dt
    if not (nut_done and sear_done and "string_clear_ms" in events):
        raise TP.ToyPackRefused(f"release driven by the shot's string: the latch does not open in {xs and ts[-1] * 1e3:.2f} ms ({events})")
    if t > rows[-1][0]:
        rows.append([t, x * 1e3, th / M.D2R, ph / M.D2R])
    rows.append([rows[-1][0] + SETTLE_MS, rows[-1][1], rest["nut_deg"] - at["start"]["nut_deg"],
                 -rest["sear_deg"] - at["start"]["sear_open_deg"]])
    n = max(2, int(clear / M.H_TAB / 20))
    horn = [[float(a / M.D2R), _lk(TG, float(a)) * 1e3] for a in np.linspace(0.0, clear, n)]
    return {"rows": rows, "columns": ["t_ms", "string_x_mm", "nut_open_deg", "sear_open_deg"], "events": events,
            "start": at["start"], "settle_ms": SETTLE_MS, "dt_s": dt, "every_steps": every, "horn_x_mm": horn,
            "string_into_horn_mm": press * 1e3, "nut_ahead_mm": lead * 1e3,
            "label": ("simulated, docs/trig_stops/release_model.py's nut and sear driven by this shot's own string: a SEPARATE "
                      "model, the shot does not feel it (it releases the string at once); rigid bodies, penalty contacts, no "
                      "friction, the string not slowed by the nut (speeds are upper bounds, not for sizing the stops); the "
                      "last row is latch_contact's open rest pose, drawn %.1f ms after the run's end (assumed)" % SETTLE_MS)}


def release_from_shot(samples: list[dict[str, Any]], poses: dict[str, Any]) -> dict[str, Any]:
    """release_from_string on a shot_dynamics timeline (nock_B, v_nock_mps, time_s), with ``release_poses``' poses."""
    s = [r for r in samples if float(r["time_s"]) <= 9e-3]
    x0 = float(s[0]["nock_B"][0])
    return release_from_string([float(r["time_s"]) for r in s], [float(r["nock_B"][0]) - x0 for r in s],
                               [1e3 * float(r["v_nock_mps"]) for r in s], poses["latched"], poses["rest"])


def _sear_stop_result(ref: dict[str, Any], ss: dict[str, Any]) -> dict[str, Any]:
    """What the replay's sear does on the 98A block: deepest opening, peak moment and the block's largest strain
    (the law's own e = r sin(dtheta) / t), against the room end and SEAR-CAD's strain caps."""
    st = ss["inputs"]["stop"]
    s = ref["sear"]
    out = dict(ss["meta"])
    if s.get("pen_mm") is None:
        out.update({"contact": False})
        return out
    dth = s["pen_mm"] / ss["kw"]["sear_stop"][1]                       # rad past first contact
    e_max = max(r / t for r, t in zip(st["r_mm"], st["t_mm"])) * math.sin(dth)
    out.update({"contact": True, "E_impact_J": float(s["E_impact_J"]), "deepest_open_deg": st["first_contact_open_deg"]
                + math.degrees(dth), "room_end_open_deg": st["room_end_open_deg"],
                "M_peak_Nmm": ss["block_M_per_sin_Nmm"] * math.sin(dth), "strain_max": e_max,
                "strain_caps": {"408": 0.40, "600": 0.60}})
    return out


# ---------------------------------------------------------------------------------------------------------------
# the bake

def _uniform(lo: float, hi: float, h: float) -> np.ndarray:
    n = int(math.ceil((hi - lo) / h - 1e-9)) + 1
    return np.linspace(lo, hi, max(n, 2))


def solve_trigger(inp: dict[str, Any]) -> dict[str, Any]:
    """Every solve the trigger part needs (the expensive part); ``build_trigger`` turns it into the pack."""
    t0 = time.perf_counter()
    d, lc = inp["design"], inp["lc"]
    lt = d.latch
    from px2_twin.sims.latch_contact.sim import _mu_st

    sim, state, res, curve = latched_sim(inp)
    f_lat = latched_force(inp)
    r = max(1.0, float(lt.trigger_finger_radius_mm))
    mu = float(lt.mu)
    fr = {"mu": mu, "mu_st": _mu_st(mu, lt), "model": model_of_mode(sim._hold_string_mode(f_lat)),
          "sear_spring": float(lt.sear_spring_torque_Nmm), "trig_spring": float(lt.trigger_spring_torque_Nmm)}
    S = Solver(sim, state, lt, f_lat)
    xs = np.arange(0.0, PHI_MAX_DEG + 1e-12, H_DEG)
    S.solve(xs)
    good = [x for x in xs if S(x) is not None]
    last = good[-1]
    for x in xs:                               # the table stops at the first angle the sim cannot solve
        if S(x) is None:
            last = min(last, float(x) - H_DEG)
            break
    xs = xs[xs <= last + 1e-12]
    mids = 0.5 * (xs[:-1] + xs[1:])
    S.solve(mids)
    flips = flip_angles(S, xs)
    # force segments: cut at every flip, uniform inside, spacing <= H_DEG
    cuts = [float(xs[0])] + [f["deg"] for f in flips] + [float(xs[-1])]
    segs = []
    for i in range(len(cuts) - 1):
        lo, hi = cuts[i], cuts[i + 1]
        sx = _uniform(lo, hi, H_DEG)
        sm = 0.5 * (sx[:-1] + sx[1:])
        S.solve(np.concatenate([sx, sm]))
        g_in = S(0.5 * (lo + hi)) if hi - lo > 2e-6 else S(sm[0])
        segs.append({"lo": lo, "hi": hi, "xs": sx, "mids": sm, "signs": senses_at(S(sm[len(sm) // 2])),
                     "probe": g_in is not None})
    # the sim's own finger torque at the force-table midpoints (check points): 3 forces + the latched one, both senses
    sim_checks = []
    for si, sg in enumerate(segs):
        for x in sg["mids"]:
            g = S(x)
            if g is None:
                continue
            row = {"seg": si, "deg": float(x)}
            for F in (f_lat,) + CHECK_FORCES_N:
                sim._pull_pose(float(x), g["ref"])   # g["ref"] is this pose itself: re-solved, same pose
                tp, ip = sim._finger_torque(float(x), F, mu, lt, string_mode=mode_of_model(fr["model"]))
                fr_sg = senses_at(g)["return"]
                tr, ir = sim._finger_torque(float(x), F, mu, lt, string_mode=mode_of_model(fr["model"]),
                                            fric=fr_sg)
                row[f"pull_{F:g}"] = None if tp is None else (tp * ip["tg"] if math.isfinite(tp) else math.inf)
                row[f"return_{F:g}"] = None if tr is None else (tr * ir["tg"] if math.isfinite(tr) else math.inf)
            sim_checks.append(row)
    _restore(sim, state)
    # breaks: the sim's own search for the build's force and the three design forces (build friction and springs)
    q = float(sim.BREAK_LATTICE_DEG)
    breaks = []
    for F in (f_lat,) + CHECK_FORCES_N:
        b_sim = sim_break(sim, state, F, mu, lt)
        breaks.append({"F_N": F, "sim_break_deg": b_sim})
    # self-return limit and held band: mu sweep on the exact node geometry
    sweep = []
    for F in (f_lat, SUBAGENT_F_N, 331.0):
        for mn in MU_NS_SWEEP:
            for ms in MU_ST_SWEEP:
                frx = dict(fr, mu=mn, mu_st=ms)
                sweep.append(return_band(S, xs, frx, F, r, q))
    t_solve = time.perf_counter() - t0
    return dict(inp=inp, sim=sim, state=state, res=res, curve=curve, f_lat=f_lat, r=r, fr=fr, S=S, xs=xs,
                mids=mids, flips=flips, segs=segs, sim_checks=sim_checks, breaks=breaks, sweep=sweep, q=q,
                t_solve_s=t_solve)


def table_force(pack_or_tabs: dict[str, Any], manifest: dict[str, Any], sense: str, phi: float,
                f_string: float) -> tuple[float, float]:
    """(finger force N in the pull sense, nut lever) from the segment tables, as the browser reads them: the segment
    by comparison with the flip angles, then uniform linear look-up; N_st < 0 -> the spring alone."""
    tabs = pack_or_tabs["tables"] if "tables" in pack_or_tabs else pack_or_tabs
    segs = manifest["segments"]
    k = 0
    while k + 1 < len(segs) and phi >= segs[k]["hi_deg"]:
        k += 1
    tab = tabs[segs[k]["table"]]
    xs = np.array(tab["x"]["values"])
    lk = lambda c: float(TP.interp_column(xs, np.array(tab["columns"][c]["values"]), np.array([phi]))[0])
    ln = lk(f"{sense}_ln_mm")
    if ln >= 0.0:
        return -math.inf, ln
    nst = lk(f"{sense}_nst0_N") + lk(f"{sense}_nst1") * f_string
    if nst < 0.0:
        return manifest["spring_finger_N"], ln
    return lk(f"{sense}_a_N") + lk(f"{sense}_b") * f_string, ln


def build_trigger(raw: dict[str, Any]) -> dict[str, Any]:
    inp, S, fr, r, f_lat = raw["inp"], raw["S"], raw["fr"], raw["r"], raw["f_lat"]
    sv = inp["sim_versions"]
    src = f"latch_contact {sv['latch_contact']}"
    xs, mids = raw["xs"], raw["mids"]
    pcols = {k: TP._col(u, kind, src, "latch_contact _pull_pose (trigger at phi; sear, nut, string to touching): "
                        "pure geometry, independent of the string force" + (
                            "; R6's neutral angle (_eval_trigger_forces' formula)" if k == "neutral_deg" else ""),
                        [1, 2] if kind == "shape" else None)
             for k, (u, kind) in POSE_COLS.items()}
    pose = _tab(xs, pcols, [pose_row(S(x)) for x in xs], mids, [pose_row(S(x)) for x in mids],
                f"{src} _pull_pose solved at the {len(mids)} midpoints between the {len(xs)} nodes")
    tables = {"pose": pose}
    seg_meta = []
    fcols = force_cols(src, fr["model"])
    for i, sg in enumerate(raw["segs"]):
        rows = [force_row(S(x), sg["signs"], fr, f_lat, r) for x in sg["xs"]]
        chk = [force_row(S(x), sg["signs"], fr, f_lat, r) for x in sg["mids"]]
        tab = _tab(sg["xs"], fcols, rows, sg["mids"], chk,
                   f"{src} pose solved at the {len(sg['mids'])} midpoints of segment {i}, moment balance there")
        name = f"seg{i}"
        tables[name] = tab
        seg_meta.append({"table": name, "lo_deg": sg["lo"], "hi_deg": sg["hi"],
                         "pull_signs": list(sg["signs"]["pull"]), "return_signs": list(sg["signs"]["return"])})
    m = {"build": inp["name"], "part": "trigger", "toy_pack_version": TP.TOY_PACK_VERSION,
         "trigger_part_version": TRIGGER_PART_VERSION, "sim_versions": sv}
    raw["_tables"], raw["_segs"] = tables, seg_meta
    m["segments"] = seg_meta
    m["spring_finger_N"] = fr["trig_spring"] / r
    m.update(_manifest(raw, m, tables))
    return {"manifest": m, "tables": tables}


def _manifest(raw: dict[str, Any], m0: dict[str, Any], tables: dict[str, Any]) -> dict[str, Any]:
    inp, fr, r, f_lat, q = raw["inp"], raw["fr"], raw["r"], raw["f_lat"], raw["q"]
    lc, res = inp["lc"], raw["res"]
    d = inp["design"]
    # T-grid of the affine law against the sim's own _finger_torque at the midpoints, at 4 string forces
    tg_rows = []
    for c in raw["sim_checks"]:
        for F in (f_lat,) + CHECK_FORCES_N:
            for sense in SENSES:
                ref = c[f"{sense}_{F:g}"]
                got, _ln = table_force(tables, m0, sense, c["deg"], F)
                tg_rows.append({"deg": c["deg"], "F_N": F, "sense": sense, "sim": ref, "table": got})
    t_grid_affine = {}
    for F in (f_lat,) + CHECK_FORCES_N:
        for sense in SENSES:
            rr = [x for x in tg_rows if x["F_N"] == F and x["sense"] == sense]
            fin = [x for x in rr if x["sim"] is not None and math.isfinite(x["sim"])]
            simv = np.array([x["sim"] / r for x in fin])
            tabv = np.array([x["table"] for x in fin])
            peak = float(np.max(np.abs(simv))) if len(simv) else 0.0
            bound = max(TP.T_GRID_REL * peak, TP.T_GRID_FLOORS["N"])
            err = np.abs(simv - tabv)
            k = int(np.argmax(err)) if len(err) else 0
            # the sim's None (nut lost) / inf (sear self-held) must match the table's -inf / spring
            kinds = sum(1 for x in rr if (x["sim"] is None) != (x["table"] == -math.inf))
            t_grid_affine[f"{sense}_{F:g}"] = {"bound_N": bound, "measured_N": float(err[k]) if len(err) else None,
                                               "at_deg": float(fin[k]["deg"]) if len(err) else None,
                                               "n": len(rr), "n_finite": len(fin), "kind_mismatches": kinds}
    # breaks: table (Play's model) against the sim's search
    S = raw["S"]
    xs_all = np.array(sorted(a for a, g in S.cache.items() if g is not None and a <= raw["xs"][-1] + 1e-12))
    brk = []
    for b in raw["breaks"]:
        F = b["F_N"]
        ys = [table_force(tables, m0, "pull", x, F) for x in xs_all]
        c = crossing(xs_all, np.array([v if ln < 0.0 else -math.inf for v, ln in ys]))
        up = lattice_break(S, c, q, fr, F, r)   # a crossing on a lattice angle is decided by the exact pose there
        brk.append({**b, "table_crossing_deg": c, "table_break_lattice_deg": up, "agree": up == b["sim_break_deg"]})
    build_brk = lc["sear_break_deg"]
    # band of the pull models at the latched force (the curve rows of the build, and the table's own)
    band = {"models": ["statics", "statics_cad_seat", "statics_flat", "legacy"],
            "build_peak_pull_models_N": lc.get("peak_pull_models_N"),
            "build_curve_F_models_N": [[s["trigger_deg"], s.get("F_models_N")] for s in lc["trigger_curve"]
                                       if s.get("F_models_N")],
            "note": ("Play's curve and break: the model the sim's hold test uses (_hold_string_mode: %s, the break "
                     "rule; R6's hold check reads the sim's break for its window). The other models are a band: "
                     "statics (solved string contact), statics_cad_seat (CAD groove arm), statics_flat, legacy (the "
                     "old evaluator, settling-sense friction); the build reports the largest as its peak pull") % (
                         fr["model"])}
    inertia = trigger_inertia()
    g_brk = raw["S"](max(float(x) for x in raw["xs"] if x <= build_brk and raw["S"](x) is not None))   # cached node
    rel = release_replay(f_lat, **release_poses(raw["S"].sim, lc))
    roll = roll_limit(raw["S"].sim, raw["S"].state, g_brk["sear_deg"], max(ROLL_OPEN_DEG, *(r_[3] for r_ in rel["rows"])),
                      trig_from_deg=g_brk["deg"])
    from dataclasses import replace

    from px2_twin.toy import trigger_model as TM

    I = inertia["I_kg_m2"]
    Tm = model_tables(S, raw["segs"], fr, f_lat, I, build_brk, r)
    sch = scheme_study(Tm, I)
    scheme = sch["scheme"]
    ret_times = []
    for x0 in (1.0, 2.0, 3.0):
        row = {"x0_deg": x0}
        for k, lab in ((0.8, "I_x0.8"), (1.0, "I"), (1.2, "I_x1.2")):
            t = TM.release_time(replace(Tm, I=I * k), x0, scheme=scheme)
            row[lab] = None if t is None else t * 1e3
        row["outcome"] = "returns" if row["I"] is not None else "held (inside the friction band: stays where left)"
        ret_times.append(row)
    M = _release_module()
    I_n, I_s = M.INPUTS["I_nut_kg_m2"]["value"], sear_stop_setup(M)["kw"]["I_sear"]   # TWIN-SEAR-1219: sear from CAD
    refl = 0.0
    for x in raw["xs"]:
        g = S(x)
        if g is not None and x <= build_brk:
            refl = max(refl, I_s * (g["ds"] / g["dt"]) ** 2 + I_n * (g["dn"] / g["dt"]) ** 2)
    cross = trig_hold_crosscheck(raw, I, scheme)
    from px2_twin.toy.toy_safety import check_below_break, safety_block

    out = {
        "created": TP.datetime.now(TP.timezone.utc).isoformat(timespec="seconds"),
        "string_force_N": f_lat, "finger_radius_mm": r,
        "rest_deg": 0.0, "rest_note": ("the build's rest (p2_sized trigger rests at 0 deg; TRIG-HOLD's bench set point "
                                       "-0.33 deg is not in the twin's spec): tables at this rest only"),
        "friction": {"mu_ns": fr["mu"], "mu_st": fr["mu_st"], "provenance": "assumed (design.latch)"},
        "springs": {"trigger_Nmm": fr["trig_spring"], "sear_Nmm": fr["sear_spring"],
                    "note": "the sim's constant torques (Play agrees with the twin); the real trigger spring (TRIG-HW, "
                            "assumed) is 150.3 N mm at rest and 158.7 at 3 deg; the sear spring is the stock 1.4 mm "
                            "spring's closing torque at the latch (TWIN-SEAR-1219, middle of the bench band 40.5-43.1, "
                            "assumed; was the preset's 15)"},
        "play_model": fr["model"],
        "hold_string_mode": mode_of_model(fr["model"]),
        "flips": raw["flips"],
        "t_grid": {"rel": TP.T_GRID_REL, "floors": TP.T_GRID_FLOORS},
        "t_grid_affine_vs_finger_torque": t_grid_affine,
        "breaks": brk,
        "build": {"sear_break_deg": build_brk, "peak_trigger_pull_N": lc["peak_trigger_pull_N"],
                  "rerun_sear_break_deg": raw["res"]["sear_break_deg"],
                  "rerun_peak_trigger_pull_N": round(float(raw["res"]["peak_trigger_pull"]), 2),
                  "reproduced": (raw["res"]["sear_break_deg"] == build_brk
                                 and round(float(raw["res"]["peak_trigger_pull"]), 2) == lc["peak_trigger_pull_N"]),
                  "trigger_neutral_angle_deg": lc.get("trigger_neutral_angle_deg")},
        "band": band,
        "return_sweep": raw["sweep"],
        "inertia": inertia,
        "sear_nut_reflected_inertia": {
            "max_kg_m2": refl, "ratio_to_trigger": refl / I,
            "basis": ("I_sear (dsear/dphi)^2 + I_nut (dnut/dphi)^2, largest over rest..break; rates from latch_contact's "
                      "release-motion derivative; I_nut from docs/trig_stops/release_model.py INPUTS (simulated / "
                      "assumed there), I_sear from CAD (TWIN-SEAR-1219, data/twin/builds/p2_sized_sear_stop.json)"),
            "note": "neglected in the 1-DOF model before the break (sear and nut follow the pose table)"},
        "constants": {"scheme": scheme, "dt_s": TM.DT, "K_finger_Nm_per_rad": TM.K_FINGER, "I_kg_m2": I,
                      "finger_max_N": FINGER_MAX_N, "finger_radius_mm": r, "break_deg": build_brk,
                      "overtravel_deg": OVERTRAVEL_STOP_DEG,
                      "provenance": {"scheme": "chosen by scheme_study (T-step and stability, this bake)",
                                     "K_finger_Nm_per_rad": "assumed (planner's 500 N m/rad, implicit)",
                                     "I_kg_m2": "assumed (CAD volume x assumed densities)"}},
        "scheme_study": sch,
        "return_times_ms": {"rows": ret_times, "band": "trigger inertia x0.8 .. x1.2 (assumed +-20 %)",
                            "basis": "reduced model, %s step at 10 microseconds, released at rest speed" % scheme},
        "trig_hold_crosscheck": cross,
        "release_replay": rel,
        "roll_limit": roll,
        "stops": {"rest_deg": 0.0, "overtravel_deg": OVERTRAVEL_STOP_DEG,
                  "overtravel_note": "hardware stop (TRIG-STOPS), not in the sim; assumed"},
        "safety": check_below_break(safety_block(MESH_SET), build_brk),   # TOY-SAFE
        "finger": {"max_N": FINGER_MAX_N, "pushes_only": True, "provenance": "assumed (R8 cap 45 N)"},
        "assumed": ["friction mu_ns, mu_st (design.latch)", "springs as the sim's constant torques",
                    "trigger inertia from CAD volume x assumed densities", "finger 0..45 N, pushes only",
                    "overtravel stop 20.51 deg (hardware)",
                    "release replay: bolt 154 gr, TRIG-HW hard nut stop, sear on the 98A block (law estimate, "
                    "E_c nominal Gent 66.9 MPa)"],
        "solve_s": round(raw["t_solve_s"], 2),
    }
    return out


def model_tables(S: Solver, segs: list[dict[str, Any]], fr: dict[str, Any], F: float, I: float, brk_deg: float,
                 r: float):
    """The reduced model's tables on the exact node geometry for any force / friction / springs (the pack's own
    tables are this at the build's values)."""
    from px2_twin.toy import trigger_model as TM

    out = []
    for sg in segs:
        if sg["lo"] > brk_deg:
            break
        pull, ret = [], []
        for x in sg["xs"]:
            g = S(x)
            p = finger(g, F, fr["mu"], fr["mu_st"], *sg["signs"]["pull"], fr["model"], fr["sear_spring"],
                       fr["trig_spring"])["T"] / r
            q = finger(g, F, fr["mu"], fr["mu_st"], *sg["signs"]["return"], fr["model"], fr["sear_spring"],
                       fr["trig_spring"])["T"] / r
            pull.append(p if math.isfinite(p) else -1e3)
            ret.append(q if math.isfinite(q) else -1e3)
        out.append({"lo_deg": sg["lo"], "hi_deg": sg["hi"], "xs_deg": list(sg["xs"]), "pull_N": pull,
                    "return_N": ret})
    return TM.tables_from_curves(out, I, brk_deg, fr["trig_spring"], r, OVERTRAVEL_STOP_DEG, FINGER_MAX_N)


HOLD_TWIN = REPO / "docs" / "trig_hold" / "hold_twin.json"


def trig_hold_crosscheck(raw: dict[str, Any], I: float, scheme: str) -> list[dict[str, Any]]:
    """Every row of TRIG-HOLD's hold_twin.json: run through the build's latch sim (its own break search) and the
    reduced model with that row's string force, friction and springs where the row's rest is the build's; the rest
    listed as not compared, with the reason."""
    import json

    from px2_twin.toy import trigger_model as TM

    data = json.loads(HOLD_TWIN.read_text(encoding="utf-8"))
    sim, state, S, q, r = raw["sim"], raw["state"], raw["S"], raw["q"], raw["r"]
    lt = raw["inp"]["design"].latch
    out = []
    for row in data["rows"]:
        base = {"case": row["case"], "load": row["load"], "rest_deg": row["rest"], "mc": row["mc"],
                "trig_hold_held_deg": row.get("R6_least_self_closing_held_deg"),
                "trig_hold_break_deg": row.get("R7_break_deg")}
        if row["mc"] is not None:
            out.append({**base, "compared": False, "reason": "tolerance sample (TRIG-CHK1 d12 Monte Carlo deviation of "
                        "the parts): not the build's geometry, the latch sim cannot be given it through its inputs"})
            continue
        if abs(float(row["rest"]) - 0.0) > 1e-9:
            out.append({**base, "compared": False, "reason": f"rest {row['rest']:+.2f} deg: the build's trigger rests at "
                        "0 deg (TRIG-HOLD rotates the rest stop in its own spec); tables are baked at the build's rest "
                        "only"})
            continue
        F, mu, mu_st, tsp, ssp = data["loads"][row["load"]]
        lt2 = lt.model_copy(update={"mu_st": float(mu_st), "trigger_spring_torque_Nmm": float(tsp),
                                    "sear_spring_torque_Nmm": float(ssp)})
        b_sim = sim_break(sim, state, float(F), float(mu), lt2)
        fr2 = {"mu": float(mu), "mu_st": float(mu_st), "model": model_of_mode(sim._hold_string_mode(float(F))),
               "sear_spring": float(ssp), "trig_spring": float(tsp)}
        T2 = model_tables(S, raw["segs"], fr2, float(F), I, b_sim, r)
        x_rel = 0.5 * b_sim
        oc = TM.release_outcome(T2, x_rel, scheme=scheme)
        # the build geometry's own R6 'held' value: largest neutral angle over the held poses up to 50 % of break
        neu = [neutral_deg(S(x)) for x in raw["xs"] if x <= 0.5 * b_sim + 1e-9 and S(x) is not None]
        held_here = max(neu) if neu else None
        returns = oc["outcome"] == "rest"
        th_neg = row["R6_least_self_closing_held_deg"] < 0.0
        # TRIG-HOLD stores the break rounded to 3 dp: its raw value lies within 5e-4 of it; agreement within the sim's
        # lattice means |ours - raw| <= q
        brk_ok = abs(b_sim - float(row["R7_break_deg"])) <= 5e-4 + q
        cause = None
        if not brk_ok:
            cause = ("break differs: TRIG-HOLD runs trigfix's spec (TRIG-NUT steel nut spec through tn_latch, sear max "
                     "and nut thMax patched, preset eye40; docs/trigger_hw/hw_twin.py), not the p2_sized build's latch "
                     "spec; the reduced model runs on the build's geometry")
        if returns != th_neg:
            cause = (cause + "; " if cause else "") + (
                "return differs: TRIG-HOLD's 'held' is R6's frictionless, springless neutral angle of the sear force; "
                "the reduced model returns when the returning finger force (spring + string through the latch, "
                "friction against the return) is positive")
        out.append({**base, "compared": True, "F_N": F, "mu_ns": mu, "mu_st": mu_st, "trigger_spring_Nmm": tsp,
                    "sear_spring_Nmm": ssp, "sim_break_deg": b_sim, "release_at_deg": x_rel,
                    "model_outcome": oc["outcome"], "model_returns": returns, "build_geometry_held_deg": held_here,
                    "return_agrees": returns == th_neg, "break_agrees": brk_ok, "cause": cause})
    return out


def scheme_study(T, I: float) -> dict[str, Any]:
    """T-step of both steps (release, return time to rest against solve_ivp at rtol 1e-10 on the same tables) at four
    step sizes, and the stability battery the variant must pass; the choice."""
    from px2_twin.toy import trigger_model as TM

    sweep = []
    for x0 in (1.0, 2.0, 2.5, 2.9):
        ref = TM.reference_release_time(T, x0)
        for sch in TM.SCHEMES:
            for h in (40e-6, 20e-6, 10e-6, 5e-6):
                t = TM.release_time(T, x0, h=h, scheme=sch)
                sweep.append({"x0_deg": x0, "scheme": sch, "h_s": h, "t_ms": None if t is None else t * 1e3,
                              "ref_ms": None if ref is None else ref * 1e3,
                              "err_pct": None if (t is None or ref is None) else (t - ref) / ref * 100.0})
    rng = np.random.default_rng(1215)
    stab = {}
    for sch in TM.SCHEMES:
        ok = True
        worst = -math.inf
        for h in (10e-6, 1e-3, 10e-3):
            s = TM.State()
            n = int(0.5 / h) if h < 1e-4 else 2000
            tgt = None
            for i in range(n):
                if i % 500 == 0 or h > 1e-4:
                    k = int(rng.integers(0, 3))
                    tgt = None if k == 0 else float(rng.uniform(-2.0, 25.0)) * TM.D2R
                TM.step(T, s, h, tgt, sch)
                if not (math.isfinite(s.x) and math.isfinite(s.v)) or s.x < 0.0 or s.x > T.x_over:
                    ok = False
                    break
                if h == 10e-6:
                    worst = max(worst, s.created(T.I))
        stab[sch] = {"finite_inside_stops": ok, "max_created_J_at_10us": worst,
                     "ledger_note": ("energy created = kinetic + stored + friction + stops - finger work, largest over a "
                                     "0.5 s random-finger run at 10 microseconds (round-off level = sound)")}
    err10 = {sch: max(abs(r["err_pct"]) for r in sweep if r["scheme"] == sch and r["h_s"] == 10e-6
                      and r["err_pct"] is not None) for sch in TM.SCHEMES}
    pick = ("halfstep" if (stab["halfstep"]["finite_inside_stops"] and err10["halfstep"] < err10["baseline"])
            else "baseline")
    return {"sweep": sweep, "stability": stab, "max_abs_err_pct_at_10us": err10, "scheme": pick,
            "inner_steps_per_substep": dict(TM.SUBSTEPS), "t_step_limit_pct": 0.5}


def bake_trigger(name: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    raw = solve_trigger(_inputs(name))
    pack = build_trigger(raw)
    pack["manifest"]["bake_s"] = round(time.perf_counter() - t0, 2)
    return pack


TP.PART_VERSIONS["trigger"] = TRIGGER_PART_VERSION   # a cached pack of another trigger_part_version is re-baked
TP.BAKERS["trigger"] = bake_trigger   # get_pack(name, "trigger"); the server imports this module to register it
