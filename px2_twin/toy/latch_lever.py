"""TOY-LATCH: the Python reference of Play's latched lever (px2_twin/web/3d/toy/latch.js latchedLeverTables).

With the sear in, Play's lever runs lever_model's own step (THE_SCHEME, unchanged) on tables built from three packs:

- ``hooks`` (catch .. rear stop, ``refine`` times the lever pack's density; its I, Qc, Qf are linear between its nodes,
  so the refined nodes carry the same functions): Qc and Qf scaled by r(theta) = F_carriage(t) / Fs(theta) from the
  nut's touch on (STR-HAND's force on the carriage over the hooks force the lever table was solved with; the
  carriage statics are linear in the load), r = 1 before it (the string on the hooks alone: the cocking model);
  I unchanged (the bow stays lumped on the carriage while the teeth carry any of the string: assumed);
- ``th_catch`` = the teeth release; below it ``stow``: the lever chain alone, no string, no load (Qc = Qf = 0, the
  lever pack's stow-range rule), I from the lever pack's stow table up to the catch angle and I - I_bow of its hooks
  table beyond, on the stow table's spacing.

The step's catch event then fires at the teeth release (the bow keeps its kinetic energy, it rings at the nut: not
modelled) and its pick-up event where the hooks take the string back. The JS builds the same arrays with the same
arithmetic; the test checks them and runs the same scripts through both steps (T-port).
"""

from __future__ import annotations

import math
from types import SimpleNamespace
from typing import Any


def x_r(lever: dict[str, Any], th: float) -> float:
    """Rear-pin x (mm) at lever angle th (rad) on the straight slots: linkage.js place(), closed form."""
    px, pz = lever["pivot_B"]
    R, L = lever["crank_mm"], lever["midarm_mm"]
    a = -th
    jx, jz = px + R * math.cos(a), pz + R * math.sin(a)
    dz = lever["zR_mm"] + lever["qz_mm"] - jz
    return jx + math.sqrt(max(L * L - dz * dz, 0.0)) - lever["qx_mm"]


def _look(xs0: float, xs1: float, n: int, vals: list[float], x: float) -> float:
    """latch.js look(): uniform, clamped."""
    x = min(max(x, xs0), xs1)
    inv = (n - 1) / (xs1 - xs0)
    u = (x - xs0) * inv
    i = min(max(math.floor(u), 0), n - 2)
    f = u - i
    return vals[i] * (1.0 - f) + vals[i + 1] * f


def _col(tab: dict[str, Any], c: str, x: float) -> float:
    xs = tab["x"]["values"]
    return _look(xs[0], xs[-1], len(xs), tab["columns"][c]["values"], x)


def f_carriage(latch_pack: dict[str, Any], t: float) -> float:
    m, T = latch_pack["manifest"], latch_pack["tables"]
    x = m["rear_stop_x_B"] + t
    tr = m["handover"]["transitions_rear_pin_x_B"]
    if x <= tr["nut_touch_x_B"]:
        return _col(T["handover_carriage"], "F_carriage_N", x)
    if x < tr["nut_on_sear_x_B"]:
        return _col(T["handover_carriage"], "F_carriage_N", tr["nut_touch_x_B"])
    if x <= tr["teeth_release_x_B"]:
        return _col(T["handover_shared"], "F_carriage_N", x)
    return 0.0


def _lin(T: dict[str, Any], arr, x: float) -> float:
    u = (x - T["x0"]) * T["inv"]
    if u < 0:
        u = 0.0
    n1 = T["n"] - 1
    i = math.floor(u)
    if i > n1 - 1:
        i = n1 - 1
    a = u - i
    return arr[i] * (1 - a) + arr[i + 1] * a


def latched_tables(P: Any, lever_pack: dict[str, Any], latch_pack: dict[str, Any], lever: dict[str, Any],
                   refine: int = 4) -> Any:
    """lever_model.Tables-like object for the latched lever (see the module docstring)."""
    m = latch_pack["manifest"]
    rs = m["rear_stop_x_B"]
    tr = m["handover"]["transitions_rear_pin_x_B"]
    t_touch, t_teeth = tr["nut_touch_x_B"] - rs, tr["teeth_release_x_B"] - rs
    th0, th1 = P.th_catch, P.th_rear
    H, S = P.t["hooks"], P.t["stow"]
    lh = lever_pack["tables"]["hooks"]["columns"]
    Fs, Ib = lh["Fs_N"]["values"], lh["I_bow_kgm2"]["values"]
    n = refine * (H["n"] - 1) + 1
    hcell = (th1 - th0) / (n - 1)
    I, Qc, Qf, U, r = [0.0] * n, [0.0] * n, [0.0] * n, [0.0] * n, [0.0] * n
    for k in range(n):
        th = th1 if k == n - 1 else th0 + k * hcell
        t = x_r(lever, th) - rs
        fs = _lin(H, Fs, th)
        r[k] = 1.0 if t < t_touch else (f_carriage(latch_pack, t) / fs if fs > 0 else 0.0)
        I[k] = _lin(H, H["I"], th)
        Qc[k] = _lin(H, H["Qc"], th) * r[k]
        Qf[k] = _lin(H, H["Qf"], th) * r[k]
    for i in range(1, n):
        U[i] = U[i - 1] - 0.5 * (Qc[i - 1] + Qc[i]) * hcell
    lo, hi = th0, th1
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if x_r(lever, mid) - rs > t_teeth:
            lo = mid
        else:
            hi = mid
    th_teeth = 0.5 * (lo + hi)
    hs = S["h"]
    ns = math.ceil((th_teeth - S["x0"]) / hs) + 2
    Is = [0.0] * ns
    for k in range(ns):
        th = S["x0"] + k * hs
        Is[k] = _lin(S, S["I"], th) if th <= th0 else _lin(H, H["I"], th) - _lin(H, Ib, th)
    x1s = S["x0"] + (ns - 1) * hs
    out = SimpleNamespace(**{k: getattr(P, k) for k in ("th_stow", "th_rear", "grip_m", "K", "tau_max", "scheme")})
    out.th_catch = th_teeth
    out.r = r
    out.t = {"hooks": {"x0": th0, "inv": (n - 1) / (th1 - th0), "n": n, "h": hcell, "I": I, "Qc": Qc, "Qf": Qf,
                       "U": U},
             "stow": {"x0": S["x0"], "inv": (ns - 1) / (x1s - S["x0"]), "n": ns, "h": (x1s - S["x0"]) / (ns - 1),
                      "I": Is, "Qc": [0.0] * ns, "Qf": [0.0] * ns, "U": [0.0] * ns}}
    return out
