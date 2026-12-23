"""TWIN-HONEST: the best estimate of the bolt's speed and energy, with its range, beside the shot model's upper estimate.

shot_dynamics leaves out losses the real bow has (limb modes, string mass effects, cam axle friction, hysteresis,
vibration): its bolt speed is an upper estimate. ``data/twin/bolt_best_estimate.json`` (written by
docs/ballistics/best_speed/study.py) holds, per bolt, the share of the shot energy the bolt really gets: four simulated
losses, with the cam's needle bearings, less an assumed share for the losses no model has. Labelled ``assumed``: only a
chronograph settles it. Between two solved bolts the share is read on the straight line; outside 154 to 400 gr there is
no estimate."""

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


def shares(bolt_gr: float) -> dict[str, float] | None:
    """{eta, eta_low, eta_high} of one bolt weight, or None outside the solved weights."""
    pts = sorted((float(g), v) for g, v in table()["bolts"].items())
    g = float(bolt_gr)
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= g <= b:
            t = (g - a) / (b - a)
            return {k: va[k] + t * (vb[k] - va[k]) for k in ("eta", "eta_low", "eta_high")}
    return None


def best_estimate(bolt_gr: float | None, e_shot_J: float) -> dict[str, Any] | None:
    """Best estimate and range of one bolt on this shot energy (J, m/s), or None (dry fire, weight not covered)."""
    s = shares(bolt_gr) if bolt_gr is not None else None
    if s is None:
        return None
    m = float(bolt_gr) * GRAIN_KG
    out: dict[str, Any] = dict(s)
    for k, eta in (("", s["eta"]), ("_low", s["eta_low"]), ("_high", s["eta_high"])):
        ke = eta * float(e_shot_J)
        out[f"KE_bolt_J{k}"], out[f"v_bolt_mps{k}"] = ke, math.sqrt(2.0 * ke / m)
    t = table()
    return {**out, "bolt_gr": float(bolt_gr), "between_solved_bolts": f"{float(bolt_gr):g}" not in t["bolts"],
            "provenance": t["label"], "build_solved": t["build"], "method": t["method"], "axle": t["axle"], "source": t["source"]}
