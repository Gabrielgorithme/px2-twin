"""TWIN-TRUTH-FIX: the latch's margin at the rear stop, and how often a garage-made bow would miss it.

    python -m docs.latch_margin.study          -> docs/latch_margin/margin.json (about 12 min, 3 processes)
    python -m docs.latch_margin.study --post   (draws again from the solved cases)

Margin = carriage travel short of the rear stop at which latch_contact's sear still gets in front of the nut
(px2_twin/sims/latch_contact/latch_margin.py, steps of 0.025 mm). Each tolerance is moved alone, +- its probe, which gives its
slope; 1000 draws add the slopes; 30 of the draws are solved whole to check that adding them is right. A draw misses when the
margin left is under 0. The closer (pin and bushing) is the drawn one, read from the CAD export: latch_contact's own is 0.49 mm
off it, and its margin is kept beside for the record. ``pinch`` is the other side of the same closer: where it squeezes the nut
against the midarm before the stop. Simulated on assumed bands; rigid outlines (at the stop the sliders give about 0.06 mm, which helps, not
counted; nothing here says how the bands really come out: a calliper does)."""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("margin.json")
PROBE = 0.10
N_DRAWS, N_CHECK, SEED = 1000, 30, 20261224
# name -> (band +- mm, what it is). Uniform over the band. + is what the name says; frame B, "forward" = +x (towards the bow)
BANDS = {
    "slot_end": (0.05, "slot end forward of its place: the carriage stops that much short"),
    "slider": (0.05, "slider longer at the stop end: the carriage stops that much short"),
    "pocket": (0.05, "slider's pocket forward in the carriage plate: the carriage stops that much short"),
    "closer_x": (0.05, "closer pin's hole forward in the carriage plate"),
    "closer_z": (0.05, "closer pin's hole up"),
    "bushing": (0.10, "closer bushing's face proud, trimmed by hand"),
    "nut_x": (0.05, "nut pivot hole forward, with the pin's play"),
    "nut_z": (0.05, "nut pivot hole up, with the pin's play"),
    "sear_x": (0.05, "sear pivot hole forward, with the pin's play"),
    "sear_z": (0.05, "sear pivot hole up, with the pin's play"),
}
SHORT = ("slot_end", "slider", "pocket")      # cost their own length by definition


def edit(d: dict[str, float], closer: dict | None):
    """The drawn closer (None = the sim's own) and the tolerances of one build put into the sim's cfg (forward = -x there)."""
    def f(cfg):
        from shapely.geometry import Polygon

        from px2_twin.sims.latch_contact.latch_margin import put_drawn_closer

        if closer is not None:
            put_drawn_closer(cfg, closer)
        p = cfg["slider"]["pins"][2]
        assert p["name"] == "closer rod" and cfg["bushings"][0]["name"] == "closer bushing"
        p["p"] = [p["p"][0] - d.get("closer_x", 0.0), p["p"][1] + d.get("closer_z", 0.0)]
        if b := d.get("bushing", 0.0):
            g = Polygon(cfg["bushings"][0]["poly"]).buffer(b, join_style=2)
            cfg["bushings"][0]["poly"] = [list(q) for q in list(g.exterior.coords)[:-1]]
        for body, k in ((cfg["nut"], "nut"), (cfg["parts"]["sear"], "sear")):
            body["pivot"] = [body["pivot"][0] - d.get(f"{k}_x", 0.0), body["pivot"][1] + d.get(f"{k}_z", 0.0)]
    return f


def solve(d: dict[str, float], drawn: bool = True) -> dict:
    sys.path.insert(0, str(REPO))
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact.latch_margin import drawn_closer, turn_back_margin
    from px2_twin.twin.build import build_design, load_definition

    ds = build_design(load_definition("p2_sized"))
    m = turn_back_margin(ds, load_snapshot(), edit(d, drawn_closer(ds) if drawn else None))
    short = sum(d.get(k, 0.0) for k in SHORT)
    r = {"case": d, **m, "short_mm": short}
    print(json.dumps(r), flush=True)
    return r


def pinched() -> dict:
    """The pinch as drawn, and with the closer pin's hole moved forward or the bushing's face taken down (mm)."""
    from px2_twin.sims.latch_contact.latch_margin import drawn_closer, pinch
    from px2_twin.twin.build import build_design, load_definition

    ds = build_design(load_definition("p2_sized"))
    c = drawn_closer(ds)
    out = {"pin_C": [round(float(v), 3) for v in c["pin_C"]], "as_drawn": pinch(ds, c)}
    for k in (0.2, 0.3, 0.4, 0.5):
        out[f"pin_forward_{k:g}"] = pinch(ds, {**c, "pin_C": (c["pin_C"][0] + k, c["pin_C"][1])})
        out[f"bushing_down_{k:g}"] = pinch(ds, {**c, "bush_C": c["bush_C"].buffer(-k)})
    return out


def mid(r: dict) -> float:
    """The margin between the last catch and the first miss (mm), less what the stop itself is short."""
    return (0.0 if r["last_catch_mm"] is None else 0.5 * (r["last_catch_mm"] + r["first_miss_mm"])) - r["short_mm"]


def draws() -> np.ndarray:
    rng = np.random.default_rng(SEED)
    return rng.uniform(-1.0, 1.0, (N_DRAWS, len(BANDS))) * np.array([b for b, _ in BANDS.values()])


def keys() -> list[str]:
    """The latches these figures are for (latch_margin.latch_key): the builds that share today's trigger and carriage."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact.latch_margin import latch_key
    from px2_twin.twin.build import build_design, load_definition

    return sorted({latch_key(build_design(load_definition(b)), load_snapshot()) for b in ("p2_sized", "p2_pick")})


def post(d: dict) -> dict:
    one = {tuple(r["case"].items()): r for r in d["single"]}
    m0 = mid(one[()])
    slopes = {k: -1.0 if k in SHORT else (mid(one[((k, PROBE),)]) - mid(one[((k, -PROBE),)])) / (2 * PROBE) for k in BANDS}
    s, X = np.array([slopes[k] for k in BANDS]), draws()
    M = m0 + X @ s
    worst = m0 - sum(abs(slopes[k]) * BANDS[k][0] for k in BANDS)
    var = (s * [b for b, _ in BANDS.values()]) ** 2
    chk = []
    for r in d["check"]:
        lin = m0 + float(np.array([r["case"][k] for k in BANDS]) @ s)
        catches = r["last_catch_mm"] is not None and r["last_catch_mm"] >= r["short_mm"] - 1e-9
        chk.append({"linear_mm": round(lin, 3), "solved_mm": None if r["last_catch_mm"] is None else round(mid(r), 3), "catches": catches})
    wide = {f"x{f:g}": round(float(np.mean(m0 + f * (X @ s) < 0.0)), 4) for f in (1.0, 1.5, 2.0)}
    doubled = {f"x{f:g}": round(float(np.mean(2 * m0 + f * (X @ s) < 0.0)), 4) for f in (1.0, 1.5, 2.0)}
    d["result"] = {
        "label": "simulated on assumed bands", "margin_mm": round(m0, 4), "last_catch_mm": one[()]["last_catch_mm"],
        "first_miss_mm": one[()]["first_miss_mm"], "slopes_mm_per_mm": {k: round(v, 3) for k, v in slopes.items()},
        "share_of_variance": {k: round(float(v / var.sum()), 3) for k, v in zip(BANDS, var)},
        "draws": N_DRAWS, "missing": int((M < 0).sum()), "least_margin_drawn_mm": round(float(M.min()), 3),
        "margin_1_in_100_mm": round(float(np.percentile(M, 1)), 3), "all_worst_mm": round(float(worst), 3),
        "share_missing_with_bands": wide, "share_missing_with_bands_margin_doubled": doubled,
        "check": {"n": len(chk), "worst_linear_error_mm": max((abs(c["linear_mm"] - c["solved_mm"]) for c in chk if c["solved_mm"] is not None), default=None),
                  "same_verdict": sum(c["catches"] == (c["linear_mm"] > 0) for c in chk), "rows": chk}}
    return d


def main() -> None:
    if "--post" in sys.argv:        # only after a change that leaves the solved cases right: the keys are written again
        d = {**json.loads(OUT.read_text(encoding="utf-8")), "latch_keys": keys()}
    else:
        single = [{}] + [{k: v} for k in BANDS if k not in SHORT for v in (PROBE, -PROBE)]
        X = draws()
        # half of the whole solves at random, half where adding the slopes matters: found after the single ones
        with ProcessPoolExecutor(3) as ex:
            d = {"latch_keys": keys(), "bands_mm": {k: {"band": b, "what": w} for k, (b, w) in BANDS.items()}, "seed": SEED, "check": [], "pinch": pinched(), "sims_own_closer": ex.submit(solve, {}, False).result(), "single": list(ex.map(solve, single))}
            s = post(d)["result"]["slopes_mm_per_mm"]
            M = X @ np.array([s[k] for k in BANDS])
            pick = list(range(N_CHECK // 2)) + [int(i) for i in np.argsort(M)[:N_CHECK // 2]]
            d["check"] = list(ex.map(solve, [dict(zip(BANDS, map(float, X[i]))) for i in pick]))
    OUT.write_text(json.dumps(post(d), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in d["result"].items() if k != "check"}, indent=1), d["result"]["check"]["worst_linear_error_mm"], d["result"]["check"]["same_verdict"])


if __name__ == "__main__":
    main()
