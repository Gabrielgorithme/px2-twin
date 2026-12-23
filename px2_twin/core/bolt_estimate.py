"""TWIN-HONEST: the best estimate of the bolt's speed and energy, with its range, beside the shot model's upper estimate.

shot_dynamics leaves out losses the real bow has (limb modes, string mass effects, cam axle friction, hysteresis,
vibration): its bolt speed is an upper estimate. ``data/twin/bolt_best_estimate.json`` (written by
docs/ballistics/best_speed/study.py) holds, per cord EA the page offers and per bolt, the share of the shot energy that comes
off that upper estimate: four losses simulated at the same EA, with the cam's needle bearings, plus an assumed share for the
losses no model has. So the best estimate follows the cord chosen and is always under the upper one. Labelled ``assumed``:
only a chronograph settles it. Between two solved bolts the loss is read on the straight line; outside 154 to 400 gr, or at an
EA that was not solved, there is no estimate."""

from __future__ import annotations

import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

PATH = Path(__file__).resolve().parents[2] / "data" / "twin" / "bolt_best_estimate.json"
GRAIN_KG = 6.479891e-5


@lru_cache(maxsize=1)
def table() -> dict[str, Any]:
    return json.loads(PATH.read_text(encoding="utf-8"))


def data_sha() -> str:
    """The data file's hash, for the build key: an answer cached before a new study is not served after it."""
    return hashlib.sha256(PATH.read_bytes()).hexdigest()


def losses(bolt_gr: float | None, ea_kN: float) -> dict[str, float] | None:
    """{loss, loss_low, loss_high}: shares of the shot energy that come off the upper estimate at this cord EA, or None
    (dry fire, a bolt outside the solved weights, a cord stiffness nobody solved: never borrowed from another EA)."""
    solved = table()["ea_kN"].get(f"{float(ea_kN):g}")
    if solved is None or bolt_gr is None:
        return None
    pts = sorted((float(g), v) for g, v in solved.items())
    g = float(bolt_gr)
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= g <= b:
            t = (g - a) / (b - a)
            return {k: va[k] + t * (vb[k] - va[k]) for k in ("loss", "loss_low", "loss_high")}
    return None


def shares(bolt_gr: float | None, ea_kN: float, eta_upper: float) -> dict[str, float] | None:
    """{eta, eta_low, eta_high} of one bolt at one cord EA, from the shot model's own efficiency there; None as losses()."""
    d = losses(bolt_gr, ea_kN)
    return None if d is None else {k.replace("loss", "eta"): float(eta_upper) - v for k, v in d.items()}


def best_estimate(bolt_gr: float | None, e_shot_J: float, ea_kN: float, eta_upper: float) -> dict[str, Any] | None:
    """Best estimate and range of one bolt (J, m/s) from the shot on the page: its energy, cord EA and upper efficiency.
    None as losses()."""
    s = shares(bolt_gr, ea_kN, eta_upper)
    if s is None:
        return None
    m = float(bolt_gr) * GRAIN_KG
    out: dict[str, Any] = dict(s)
    for k, eta in (("", s["eta"]), ("_low", s["eta_low"]), ("_high", s["eta_high"])):
        ke = eta * float(e_shot_J)
        out[f"KE_bolt_J{k}"], out[f"v_bolt_mps{k}"] = ke, math.sqrt(2.0 * ke / m)
    t = table()
    return {**out, "bolt_gr": float(bolt_gr), "ea_kN": float(ea_kN),
            "between_solved_bolts": f"{float(bolt_gr):g}" not in t["ea_kN"][f"{float(ea_kN):g}"],
            "provenance": t["label"], "build_solved": t["build"], "method": t["method"], "axle": t["axle"], "source": t["source"]}
