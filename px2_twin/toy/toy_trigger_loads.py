"""TOY-TRIG: the toy pack's ``trigger_loads`` part, the nut-sear contact force on the trigger's own nodes.

The ``trigger`` part (TOY-TRIG-REF, unchanged) carries the finger force (affine in the string force) and the sear-trigger
force N_st = nst0 + nst1 F, but not the nut-sear normal force N_ns, which Play shows with them. latch_contact's moment
balance gives N_ns = -tau_str / ln: linear in the string force at a fixed pose (tau_str = arm x F for the Play model,
``statics_flat``). This part bakes the coefficient per friction sense, N_ns = nns x F_string, on exactly the nodes of the
trigger part's force segments (same uniform axes, cut at the same slip flip), from the same sim object and the same
pose walk (toy_trigger.latched_sim + Solver), and measures its T-grid error at the segment midpoints against the sim's
own ``_finger_torque`` (info["N_ns"] at the build's latched force, both friction senses).

Nothing else is re-derived here: the trigger part stays the source of every other trigger number.
"""

from __future__ import annotations

import math
import time
from typing import Any

import numpy as np

from px2_twin.twin import toy_pack as TP
from px2_twin.toy import toy_trigger as TT

TRIGGER_LOADS_VERSION = "1.0.0"
SENSES = TT.SENSES


def _nns(g: dict[str, Any], signs: dict[str, tuple[float, float]], fr: dict[str, Any], F: float) -> dict[str, float]:
    row = {}
    for sense in SENSES:
        gn, gs = signs[sense]
        o = TT.finger(g, F, fr["mu"], fr["mu_st"], gn, gs, fr["model"], fr["sear_spring"], fr["trig_spring"])
        n = o["N_ns"]
        row[f"{sense}_nns"] = (n / F) if math.isfinite(n) else math.nan
    return row


def _sim_nns(sim, g: dict[str, Any], deg: float, F: float, lt, mode: str) -> dict[str, float]:
    """The sim's own N_ns per newton of string force at deg, both senses (its _finger_torque info)."""
    out = {}
    sg = TT.senses_at(g)
    for sense, fric in (("pull", None), ("return", sg["return"])):
        sim._pull_pose(float(deg), g["ref"])
        kw = {} if fric is None else {"fric": fric}
        _tau, info = sim._finger_torque(float(deg), F, float(lt.mu), lt, string_mode=mode, **kw)
        n = info.get("N_ns") if info else None
        out[f"{sense}_nns"] = (n / F) if n is not None and math.isfinite(n) else math.nan
    return out


def bake_trigger_loads(name: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    tpack = TP.get_pack(name, "trigger")
    tm = tpack["manifest"]
    inp = TT._inputs(name)
    lt = inp["design"].latch
    from px2_twin.sims.latch_contact.sim import _mu_st

    sim, state, _res, _curve = TT.latched_sim(inp)
    F = TT.latched_force(inp)   # TRIG-INSERT: the trigger part's force (the build's unrounded latched force)
    if abs(F - tm["string_force_N"]) > 1e-9:
        raise TP.ToyPackRefused(f"latched force {F} N differs from the trigger part's {tm['string_force_N']} N")
    mu = float(lt.mu)
    fr = {"mu": mu, "mu_st": _mu_st(mu, lt), "model": tm["play_model"],
          "sear_spring": float(lt.sear_spring_torque_Nmm), "trig_spring": float(lt.trigger_spring_torque_Nmm)}
    mode = TT.mode_of_model(fr["model"])
    S = TT.Solver(sim, state, lt, F)
    src = f"latch_contact {inp['sim_versions']['latch_contact']}"
    tables, segs = {}, []
    brk = next(b["sim_break_deg"] for b in tm["breaks"] if b["F_N"] == F)
    try:
        for sg in tm["segments"]:
            if sg["lo_deg"] > brk:
                break
            xs = np.array(tpack["tables"][sg["table"]]["x"]["values"], dtype=float)
            mids = 0.5 * (xs[:-1] + xs[1:])
            S.solve(np.concatenate([xs, mids]))
            signs = {"pull": tuple(sg["pull_signs"]), "return": tuple(sg["return_signs"])}
            rows = [_nns(S(x), signs, fr, F) for x in xs]
            keep = [i for i, x in enumerate(mids) if x <= brk and S(x) is not None]
            chk_x = mids[keep]
            chk = [_sim_nns(sim, S(x), x, F, lt, mode) for x in chk_x]
            for i, x in enumerate(xs):
                if x <= brk + TT.H_DEG and not all(math.isfinite(v) for v in rows[i].values()):
                    raise TP.ToyPackRefused(f"N_ns not finite at {x} deg (before the break)")
            # nodes past the break are never read (the break flag comes first): kept finite as the last good value
            for i in range(1, len(rows)):
                for k, v in rows[i].items():
                    if not math.isfinite(v):
                        rows[i][k] = rows[i - 1][k]
            cols = {f"{s}_nns": TP._col("N/N", "load", src,
                                        f"latch_contact _finger_torque moment balance, model {fr['model']}, friction "
                                        f"{'against the pull' if s == 'pull' else 'against the return'}: nut-sear "
                                        "normal force per newton of string force, N_ns = nns x F_string (linear at a "
                                        "fixed pose)") for s in SENSES}
            tab = TP.make_table("trigger_deg", xs, cols, rows, chk_x, chk,
                                f"{src} _finger_torque info N_ns at {F:g} N at the {len(chk_x)} midpoints up to the break")
            tab["x"]["unit"] = "deg"
            tables[sg["table"]] = tab
            segs.append({"table": sg["table"], "lo_deg": sg["lo_deg"], "hi_deg": sg["hi_deg"]})
    finally:
        TT._restore(sim, state)
    m = {"build": name, "part": "trigger_loads", "toy_pack_version": TP.TOY_PACK_VERSION,
         "trigger_loads_version": TRIGGER_LOADS_VERSION, "sim_versions": inp["sim_versions"], "segments": segs,
         "string_force_N": F, "play_model": fr["model"], "break_deg": brk,
         "basis": "N_ns from latch_contact's moment balance on the trigger part's own nodes (TOY-TRIG); the trigger "
                  "part holds every other trigger number",
         "bake_s": round(time.perf_counter() - t0, 2)}
    return {"manifest": m, "tables": tables}


TP.BAKERS["trigger_loads"] = bake_trigger_loads   # get_pack(name, "trigger_loads"); registered on import
