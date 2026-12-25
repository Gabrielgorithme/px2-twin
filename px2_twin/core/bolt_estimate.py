"""TWIN-HONEST, TWIN-TRUTH-FIX: the one likely value of the bolt's speed and energy, with its range, beside the shot model's
upper estimate. The read-outs, the energy panel, the note behind a click and the 11 J check all show this number.

Two things come off the upper estimate, each a share of the shot energy:

- losses the shot model leaves out (limb modes, string mass effects, cam axle friction, hysteresis, vibration):
  ``data/twin/bolt_best_estimate.json`` (docs/ballistics/best_speed/study.py), four simulated at the same cord EA with the cam's
  needle bearings, plus an assumed share for the losses no model has;
- what the build itself does not know (string built 0 to +2 mm long, softer cord, string stretch, limb E and thickness, cable
  setting, tip mass): ``data/twin/bolt_build_inputs.json`` (docs/twin/RANGES/study.py). At a cord EA picked on the page other than
  the build's own, the cord's stiffness is no longer an unknown and its share is left out.

The likely value adds every best value; the range adds the ends as root of sum of squares (about 2 chances in 3, as TWIN-RANGES).
Labelled ``assumed``: only a chronograph settles it. Between two solved bolts the shares are read on the straight line; outside
154 to 400 gr, or at an EA that was not solved, there is no estimate."""

from __future__ import annotations

import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable

PATH = Path(__file__).resolve().parents[2] / "data" / "twin" / "bolt_best_estimate.json"
INPUTS_PATH = PATH.with_name("bolt_build_inputs.json")
GRAIN_KG = 6.479891e-5


@lru_cache(maxsize=1)
def table() -> dict[str, Any]:
    return json.loads(PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def build_inputs() -> dict[str, Any]:
    return json.loads(INPUTS_PATH.read_text(encoding="utf-8"))


def data_sha() -> str:
    """The two data files' hash, for the build key: an answer cached before a new study is not served after it."""
    return hashlib.sha256(PATH.read_bytes() + INPUTS_PATH.read_bytes()).hexdigest()


def _between(solved: dict[str, Any], bolt_gr: float, read: Callable[[Any], dict[str, float]]) -> dict[str, float] | None:
    """read(bolt)'s numbers at a weight, on the straight line between the two solved bolts around it; None outside them."""
    pts = sorted((float(g), read(v)) for g, v in solved.items())
    g = float(bolt_gr)
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= g <= b:
            t = (g - a) / (b - a)
            return {k: va[k] + t * (vb[k] - va[k]) for k in va}
    return None


def losses(bolt_gr: float | None, ea_kN: float) -> dict[str, float] | None:
    """{loss, loss_low, loss_simulated}: shares of the shot energy the shot model leaves in the bolt at this cord EA (likely,
    at their worst, only the simulated ones), or None (dry fire, a bolt outside the solved weights, a cord stiffness nobody
    solved: never borrowed from another EA)."""
    solved = table()["ea_kN"].get(f"{float(ea_kN):g}")
    if solved is None or bolt_gr is None:
        return None
    return _between(solved, bolt_gr, lambda v: {k: v[k] for k in ("loss", "loss_low", "loss_simulated")})


def shares(bolt_gr: float | None, ea_kN: float, eta_upper: float) -> dict[str, float] | None:
    """{eta, eta_low, eta_high} of one bolt at one cord EA, from the shot model's own efficiency there; None as losses()."""
    d = losses(bolt_gr, ea_kN)
    if d is None:
        return None
    b = build_inputs()
    skip = set() if float(ea_kN) == float(b["ea_kN"]) else {"cord_EA"}
    flat = _between(b["bolts"], bolt_gr, lambda v: {f"{k}/{i}": x for k, ends in v.items() if k not in skip for i, x in enumerate(ends)})
    terms = [(-d["loss_low"], -d["loss"], -d["loss_simulated"])]
    terms += [tuple(flat[f"{k}/{i}"] for i in range(3)) for k in sorted({k.split("/")[0] for k in flat})]
    eta = float(eta_upper) + sum(t[1] for t in terms)
    # the range's top is never under the simulated losses alone (the root of squares alone reads 0.002 low at 154 gr)
    return {"eta": eta, "eta_low": eta - math.sqrt(sum((t[1] - min(t)) ** 2 for t in terms)),
            "eta_high": max(eta + math.sqrt(sum((max(t) - t[1]) ** 2 for t in terms)), float(eta_upper) - d["loss_simulated"])}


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
            "provenance": t["label"], "build_solved": t["build"], "axle": t["axle"], "source": f"{t['source']}; docs/handoffs/TWIN-RANGES.md",
            "method": t["method"] + "; and less what the build does not know (string 0 to +2 mm long, softer cord, string stretch), the range "
                                    "with every unknown added as root of sum of squares"}
