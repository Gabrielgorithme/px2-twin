"""PLAY-DECOCK: the latch while a cocked bow is let down, the toy pack's ``decock`` part.

The state: the carriage has taken the string back (hooks at the rear stop), the trigger is held past its break, and the
carriage goes forward again. Nothing holds the sear, so the string, coming forward on the hooks, pushes the nut open
and the nut pushes the sear out of its way. The string's load is shared: the nut takes what it needs to turn, the hooks
the rest.

Poses: latch_contact's own sim object, started from the build's own pull-away frame before the string reaches the nut,
with its trigger-held handle (``trig_pull_override_deg``), then its own ``move_to`` steps. Kinematic, as every latch pose
in Play.

Forces: moment balances on those poses (quasi-static, simulated on assumed friction and springs):
- sear about its pivot: the nut's push N on the nose dowel (a true circle on the nut outline) with friction mu against
  the sliding, less the pivot's friction (mu_pivot, 3 mm axle), equals the sear spring's closing torque at that opening
  (and the trigger spring's through the tail roller when the finger has let go);
- nut about its pivot: the string's push at latch_contact's own string arm equals N at its arm (same friction) plus the
  nut pivot's friction.
Where the sear balance has no positive N, or needs more than the whole string force, the nut stops and the string hangs
on it: that is the friction limit (``manifest.hang``). It is a dip about 0.1 mm of travel wide, so the balance is solved
on a fine grid of sear angles, not on the sim's travel steps.

Not modelled: friction of the string on the nut and of the needle roller, tolerances (docs/sear_cad/release_lock: the
worst of 300 builds sat 0.04 of friction under the typical one, on the older sear), inertia (a fast release carries
through where a slow one hangs).

Outside core/twin/sims/effort and px2_twin/toy on purpose: a file added there gives every build, or every latch and
trigger pack, a new cache key and bakes them all again.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.twin import toy_pack as TP

DECOCK_VERSION = "1.0.0-" + hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]
REPO = Path(__file__).resolve().parents[2]
DEG = math.pi / 180.0
T_START = 2.0        # mm of travel: the build's pull-away frame the run starts from (the string is still clear of the nut)
T_END = 12.0         # mm: the string has left the nut (it opens to its end by about 9.5)
H_T = 0.0125         # mm, the table's spacing
D_SEAR = 0.05        # deg, sear grid of the balance through the dip
TRIG_HELD_DEG = 8.0  # trigger held past the break; the sear's roller then pushes it on to 19.9 (stop 20.51)
R_PIVOT_MM = 1.5     # both pivots are 3 mm pins (CAD)
R_DOWEL_MM = 1.5     # the sear's nose dowel (CAD)
MU_TABLE = (0.05, 0.10, 0.15, 0.20, 0.25, 0.30)


# ---------------------------------------------------------------------------------------------------------------
# poses: latch_contact

def trace(name: str) -> dict[str, Any]:
    """latch_contact's states while the carriage goes forward with the trigger held (every travel step), and the
    geometry and inputs the balances read."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.toy.latch_trace import make_sim
    from px2_twin.toy.toy_trigger import _inputs, latched_force
    from px2_twin.twin.build import _v, load_definition

    inp = _inputs(name)
    d, lc = inp["design"], inp["lc"]
    sim = make_sim(d, load_snapshot(_v(load_definition(name), "cad_snapshot")))
    fr = min((f for f in lc["frames"] if f["phase"] == "pull_away"), key=lambda f: abs(f["t_mm"] - T_START))
    sim.t = float(fr["t_mm"])
    sim.set_pose()
    for b, k in ((sim.nut, "nut_deg"), (sim.searB, "sear_deg"), (sim.trigB, "trigger_deg")):
        b.set(float(fr[k]))
    from px2_twin.core.frames import DEFAULT_NUT_ORIGIN_B as O

    sim.sx, sim.sy = -(float(fr["string_B"][0]) - O[0]), float(fr["string_B"][1]) - O[1]
    sim.trig_pull_override_deg = TRIG_HELD_DEG
    sim.relax(60)
    rows: list[dict[str, float]] = []
    orig = sim.relax

    def relax(it: int) -> None:
        orig(it)
        arm = sim._string_torque(1.0, "contact")[1].get("arm_contact")
        rows.append({"t": float(sim.t), "nut": float(sim.nut.deg), "sear": float(sim.searB.deg), "trig": float(sim.trigB.deg), "sx": float(sim.sx),
                     "x_B": float(O[0] - sim.pose["x"]), "arm": math.nan if arm is None else float(arm),
                     "gap": float(sim.nut_contact(sim.sx, sim.sy, float(sim.cfg["string"]["r"]))["gap"])})
    sim.relax = relax
    sim.move_to(T_END, "pull_away", None, travel_step=float(d.solver.latch_travel_step_mm))
    dowel = np.asarray(sim.cfg["parts"]["sear"]["poly_vs_nut"][1], float)
    c = dowel.mean(0)
    if abs(np.hypot(*(dowel - c).T).mean() - R_DOWEL_MM) > 0.01:
        raise TP.ToyPackRefused("the sear's second ring is not its 3 mm nose dowel")
    lt = d.latch
    f = (inp["defn"]["latch"].get("sear_spring") or {}).get("inputs_file")
    cv = json.loads((REPO / f).read_text(encoding="utf-8"))["spring"]["closing_curve"]["opening_deg_Nmm"] if f else None
    return {"rows": rows, "nut_poly": np.asarray(sim.nut.g.poly, float), "dowel": c, "N": (sim.nut.px, sim.nut.py),
            "S": (sim.searB.px, sim.searB.py), "F_string_N": latched_force(inp), "mu": float(lt.mu),
            "rs_x": float(d.carriage.rear_stop_x_B), "sear_curve": cv, "sear_const": float(lt.sear_spring_torque_Nmm),
            "trig_spring": float(lt.trigger_spring_torque_Nmm), "stored_J": float(inp["res"].summary["build"]["seat"]["nut"]["latched"]["dU_J"]),
            "sim": f"latch_contact {inp['sim_versions']['latch_contact']}", "start": {k: fr[k] for k in ("t_mm", "nut_deg", "sear_deg")}}


# ---------------------------------------------------------------------------------------------------------------
# forces: the balances

def _rot(p, a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return np.stack([c * p[..., 0] - s * p[..., 1], s * p[..., 0] + c * p[..., 1]], -1)


def _nearest(poly: np.ndarray, q: np.ndarray) -> tuple[np.ndarray, float]:
    a, e = poly, np.roll(poly, -1, 0) - poly
    u = np.clip(((q - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-30), 0.0, 1.0)
    p = a + u[:, None] * e
    d = np.hypot(*(q - p).T)
    i = int(d.argmin())
    return p[i], float(d[i])


def contact(tr: dict[str, Any], sear: float, nut_ref: float) -> dict[str, float] | None:
    """The nut touching the dowel at sear angle ``sear`` (deg), found from ``nut_ref`` (deg): nut angle, contact point
    and the levers of the unit normal (nut -> dowel) and of its tangent about the two pivots."""
    N, S, poly = np.array(tr["N"]), np.array(tr["S"]), tr["nut_poly"]
    q = _rot(tr["dowel"], sear) + S
    gap = lambda th: _nearest(poly, _rot(q - N, -th))[1] - R_DOWEL_MM
    lo, hi = nut_ref - 0.6, nut_ref + 0.6      # opening closes the gap: gap(lo) > 0 >= gap(hi)
    if not (gap(lo) > 0.0 >= gap(hi)):
        return None
    for _ in range(26):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if gap(m) > 0.0 else (lo, m)
    C = _rot(_nearest(poly, _rot(q - N, -lo))[0], lo) + N
    n = (q - C) / np.hypot(*(q - C))
    tg = np.array([-n[1], n[0]])
    x = lambda r, v: float(r[0] * v[1] - r[1] * v[0])
    rs, rn = C - S, C - N
    return {"nut": lo, "sear": sear, "sn": x(rs, n), "st": x(rs, tg), "nn": x(rn, n), "nt": x(rn, tg),
            "rn": rn, "rs": rs, "tg": tg, "push_deg": math.degrees(math.atan2(-x(rs, n), abs(float(rs @ n))))}


def sweep(tr: dict[str, Any]) -> list[dict[str, Any]]:
    """The contact on a fine sear grid from the first push to where the sear stops turning, with the friction's sense
    from the sliding there and the string's arm on the nut from the sim's states."""
    R = tr["rows"]
    nut = np.array([r["nut"] for r in R])
    sear = np.array([r["sear"] for r in R])
    i0 = next(i for i in range(1, len(R)) if sear[i] < sear[i - 1] - 1e-9) - 1      # the nut reaches the sear
    i1 = int(np.nonzero(np.diff(sear[i0:]) >= -1e-9)[0][0]) + i0                    # the sear stops turning
    out = []
    for s in np.arange(sear[i0], sear[i1], -D_SEAR):
        ref = float(np.interp(-s, -sear[i0:i1 + 1], nut[i0:i1 + 1]))
        k = contact(tr, float(s), ref)
        if k is not None:
            out.append(k)
    th = np.array([k["nut"] for k in out])
    arm_t = [(r["nut"], r["arm"]) for r in R if math.isfinite(r["arm"])]
    an, aa = np.array([a[0] for a in arm_t]), np.array([a[1] for a in arm_t])
    o = np.argsort(an, kind="stable")
    ds = np.gradient([k["sear"] for k in out], th)                                  # dsear / dnut (< 0)
    for k, g in zip(out, ds):
        vn = np.array([-k["rn"][1], k["rn"][0]])                                    # per rad of nut opening
        vs = g * np.array([-k["rs"][1], k["rs"][0]])
        k["slip"] = float(np.sign((vn - vs) @ k["tg"]))
        k["string_arm"] = float(np.interp(k["nut"], an[o], aa[o]))
        k["ds_dn"] = float(g)
    return out


def sear_torque(tr: dict[str, Any], sear: float) -> float:
    if tr["sear_curve"] is None:
        return tr["sear_const"]
    a = np.array(tr["sear_curve"])
    return float(np.interp(-sear, a[:, 0], a[:, 1]))


def nut_force(tr: dict[str, Any], k: dict[str, Any], mu: float, mu_pivot: float, finger_off: bool = False) -> float:
    """String force on the nut (N, along x) that keeps the nut opening at contact ``k``; inf where friction locks it."""
    # the nut drags the dowel along its own sliding direction: force on the sear per unit N = n + mu slip t
    open_s = -(k["sn"] + mu * k["slip"] * k["st"]) - mu_pivot * R_PIVOT_MM          # opening is - in the sim's angle
    if open_s <= 1e-9:
        return math.inf
    T = sear_torque(tr, k["sear"])
    if finger_off:
        T += tr["trig_spring"] * k["dtrig"]
    n = T / open_s
    tau = n * max(k["nn"] + mu * k["slip"] * k["nt"], 0.0)                          # the sear's push back on the nut
    # the nut's pivot carries about N plus the string's push: its friction torque closes the balance on F
    den = k["string_arm"] - mu_pivot * R_PIVOT_MM
    return (tau + mu_pivot * R_PIVOT_MM * n) / den if den > 0 else math.inf


def hang_limit(tr: dict[str, Any], ks: list[dict[str, Any]], mu_pivot: float | None, finger_off: bool = False) -> dict[str, float]:
    """Highest nut-sear friction at which a slow release still opens the nut with at most the latched string force;
    ``mu_pivot`` None: the pivots at the same friction."""
    worst = lambda mu: max(ks, key=lambda k: nut_force(tr, k, mu, mu if mu_pivot is None else mu_pivot, finger_off))
    F = tr["F_string_N"]
    lo, hi = 0.0, 1.0
    for _ in range(24):
        m = 0.5 * (lo + hi)
        ok = nut_force(tr, worst(m), m, m if mu_pivot is None else mu_pivot, finger_off) <= F
        lo, hi = (m, hi) if ok else (lo, m)
    k = worst(hi)
    return {"mu": lo, "nut_deg": k["nut"], "sear_deg": k["sear"], "push_deg": k["push_deg"]}


# ---------------------------------------------------------------------------------------------------------------
# the pack

def _trigger_rates(tr: dict[str, Any], ks: list[dict[str, Any]]) -> None:
    """d trigger / d sear opening while the sear's roller pushes the trigger back (from the sim's own states)."""
    q = [(-r["sear"], r["trig"]) for r in tr["rows"] if -r["sear"] <= -ks[-1]["sear"] + 1e-9 and r["trig"] > TRIG_HELD_DEG + 1e-6]
    a = np.array(sorted({round(x, 6): y for x, y in q}.items()))
    g = np.maximum(np.gradient(a[:, 1], a[:, 0]), 0.0)
    for k in ks:
        k["dtrig"] = float(np.interp(-k["sear"], a[:, 0], g))


def curves(tr: dict[str, Any], ks: list[dict[str, Any]], mu: float, mu_pivot: float) -> tuple[np.ndarray, np.ndarray]:
    """(travel mm, string force on the nut N) over the sweep; past it the nut only slides on the sear at rest: the
    spring's push at the sweep's last contact."""
    t = np.array([r["t"] for r in tr["rows"]])
    nut = np.array([r["nut"] for r in tr["rows"]])
    j = int(np.argmax(nut))
    tt = np.interp([k["nut"] for k in ks], nut[: j + 1], t[: j + 1])
    return tt, np.array([nut_force(tr, k, mu, mu_pivot) for k in ks])


def build(tr: dict[str, Any], name: str) -> dict[str, Any]:
    ks = sweep(tr)
    _trigger_rates(tr, ks)
    R = tr["rows"]
    t = np.array([r["t"] for r in R])
    mu = tr["mu"]
    tt, F = curves(tr, ks, mu, mu)
    t_off = next((r["t"] for r in R if r["t"] > tt[-1] and r["gap"] > 0.02), float(t[-1]))      # the string leaves the nut
    ft = np.concatenate([[tt[0] - H_T, tt[0]], tt[1:], [t_off, t_off + H_T]])
    fv = np.concatenate([[0.0, F[0]], F[1:], [F[-1], 0.0]])
    xs = np.linspace(float(t[0]), float(t[-1]), int(round((t[-1] - t[0]) / H_T)) + 1)
    # F as cell means of the fine curve, so the table's integral is the curve's own work
    fine = np.linspace(xs[0], xs[-1], 20 * (len(xs) - 1) + 1)
    w = np.concatenate([[0.0], np.cumsum(0.5 * np.diff(fine) * (np.interp(fine[1:], ft, fv) + np.interp(fine[:-1], ft, fv)))])
    e = np.clip(np.stack([xs - H_T / 2, xs + H_T / 2]), xs[0], xs[-1])
    fm = (np.interp(e[1], fine, w) - np.interp(e[0], fine, w)) / (e[1] - e[0])
    col = lambda k: np.interp(xs, t, [r[k] for r in R])
    W = np.concatenate([[0.0], np.cumsum(0.5 * np.diff(xs) * (fm[1:] + fm[:-1]))]) * 1e-3
    rows = [{"nut_deg": a, "sear_deg": b, "F_nut_N": c, "W_nut_J": d} for a, b, c, d in zip(col("nut"), col("sear"), fm, W)]
    src = f"{tr['sim']}, trigger held at {TRIG_HELD_DEG:g} deg, carriage going forward (px2_twin/decock)"
    bal = f"moment balance on nut and sear, mu {mu:g} at the contact and both pivots (assumed), sear spring curve (assumed)"
    cols = {"nut_deg": TP._col("deg", "pose", src, "latch_contact's state after each travel step"),
            "sear_deg": TP._col("deg", "pose", src, "latch_contact's state after each travel step"),
            "F_nut_N": TP._col("N", "load", "px2_twin/decock balance", bal),
            "W_nut_J": TP._col("J", "load", "px2_twin/decock balance", "work the string does on the nut up to here (friction and sear spring)")}
    crow = [{"nut_deg": r["nut"], "sear_deg": r["sear"]} for r in R]
    tab = TP.make_table("travel_mm", xs, {k: cols[k] for k in ("nut_deg", "sear_deg")}, rows, t, crow, "latch_contact's own states")
    own = TP.make_table("travel_mm", xs, {k: cols[k] for k in ("F_nut_N", "W_nut_J")}, rows, xs, rows, "the balance's own nodes (cell means)")
    for k in ("columns", "error"):
        tab[k].update(own[k])
    hang = {"same_everywhere": hang_limit(tr, ks, None), "pivots_greased_015": hang_limit(tr, ks, 0.15),
            "pivots_dry_030": hang_limit(tr, ks, 0.30), "same_everywhere_finger_off": hang_limit(tr, ks, None, True)}
    by_mu = []
    for m in MU_TABLE:
        _, f = curves(tr, ks, m, m)
        i = int(np.argmax(f))
        hung = bool(f[i] > tr["F_string_N"])
        j = int(np.argmax(f > tr["F_string_N"])) if hung else i
        by_mu.append({"mu": m, "hangs": hung, "peak_nut_N": None if hung else float(f[i]), "at_travel_mm": float(tt[j]), "nut_deg": ks[j]["nut"],
                      "work_to_sear_free_J": None if hung else float(np.trapezoid(f, tt)) * 1e-3})
    i = int(np.argmin([k["push_deg"] for k in ks]))
    return {"manifest": {
        "part": "decock", "build": name, "toy_pack_version": TP.TOY_PACK_VERSION, "decock_part_version": DECOCK_VERSION,
        "sim": tr["sim"], "start": tr["start"], "rear_stop_x_B": tr["rs_x"], "push_from_mm": float(tt[0]), "string_leaves_nut_mm": float(t_off),
        "sear_free_from_mm": float(tt[-1]), "mu": mu, "F_string_N": tr["F_string_N"], "stored_J": tr["stored_J"], "work_on_nut_J": float(W[-1]),
        "dip": {"push_deg": ks[i]["push_deg"], "sear_deg": ks[i]["sear"], "nut_deg": ks[i]["nut"], "travel_mm": float(tt[i])},
        "hang": hang, "by_mu": by_mu,
        "labels": "poses simulated (kinematic); forces simulated on assumed friction and springs; nothing measured",
        "not_modelled": "part tolerances, string friction on the nut, inertia (a fast release carries through where a slow one hangs)"},
        "tables": {"decock": tab}}


def bake(name: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    p = build(trace(name), name)
    p["manifest"]["bake_s"] = round(time.perf_counter() - t0, 2)
    return p


TP.BAKERS["decock"] = bake                         # get_pack(name, "decock"); registered on import
TP.PART_VERSIONS["decock"] = DECOCK_VERSION        # this file's own hash: an edit here bakes the pack again
