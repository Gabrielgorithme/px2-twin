"""TWIN-RANGES: the likely range of each main output of the twin (p2_sized), from the build run once per input and side.

Each run is px2_twin.twin.build's own build with one input moved to one end of its band; nothing the page computes is
changed. The nominal run must give the cached build's numbers, or the study stops. Two things only are not solved again:
the nut-to-hook hand-over table (it feeds no output here) and the losses no shot model has (TWIN-HONEST's data file).
Simulated slopes on assumed bands; nothing here is measured but the limb modulus.

    python -m docs.twin.RANGES.study          runs what runs.json lacks (3 processes), then writes the data file
    python -m docs.twin.RANGES.study --post   only the data file, from runs.json

-> docs/twin/RANGES/runs.json (every run), data/twin/output_ranges.json (what the page reads: value, low, high, slopes).
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RUNS = HERE / "runs.json"
OUT = REPO / "data" / "twin" / "output_ranges.json"
BUILD = "p2_sized"
COMMAND = "python -m docs.twin.RANGES.study"

# One band per input: low, best, high as changes from the build's value; `runs` are the points solved.
# A best that is not 0 means the build's own value is not the middle of what is likely.
INPUTS: dict[str, dict[str, Any]] = {
    "limb_E": dict(name="limb stiffness (modulus E)", unit="GPa", nominal=35.0, lo=-2.0, best=0.0, hi=2.0, runs=(-2.0, 2.0),
                   label="measured", source="docs/tests/limb_bending_2026-12-09.md: one 25 x 5 blank, 32.4 and 35.5 GPa by two "
                                            "methods, kept as 35 +/- 2; the 30 mm limb itself is not tested"),
    "limb_t": dict(name="limb thickness", unit="mm", nominal=5.0, lo=-0.05, best=0.0, hi=0.05, runs=(-0.05, 0.05),
                   label="assumed", source="docs/reviews/TWIN_ACCURACY_2026-12-22.md section 2; calliper readings of the four limbs would settle it"),
    "primary_L": dict(name="string length", unit="mm per half", nominal=0.0, lo=0.0, best=1.0, hi=2.0, runs=(1.0, 2.0),
                      label="assumed", source="data/string_spec.json build rule: 0 to +2 mm long per half, never short"),
    "cable_L": dict(name="cable length", unit="mm", nominal=0.0, lo=-0.5, best=0.0, hi=0.5, runs=(-0.5, 0.5),
                    label="assumed", source="data/string_spec.json: built 0 to +2 mm long, the excess taken up at the Tensioner; "
                                            "what is left after that setting is assumed +/- 0.5 mm"),
    "cord_EA": dict(name="cord stiffness", unit="kN", nominal=222.5, lo=170.0 - 222.5, best=209.0 - 222.5, hi=250.0 - 222.5,
                    runs=(170.0 - 222.5, 250.0 - 222.5), label="assumed",
                    source="docs/strings/CORD_STIFFNESS_2026-12-22.md: normal shot 209 (170 to 250) kN, from published cords"),
    "slider_mu": dict(name="slider friction", unit="-", nominal=0.2, lo=-0.1, best=0.0, hi=0.1, runs=(-0.1, 0.1),
                      label="assumed", source="docs/reviews/TWIN_ACCURACY_2026-12-22.md section 2: 0.1 to 0.3"),
    "tip_mass": dict(name="limb tip mass", unit="g per side", nominal=73.08, lo=-2.0, best=0.0, hi=2.0, runs=(-2.0, 2.0),
                     label="assumed", source="docs/reviews/TWIN_ACCURACY_2026-12-22.md section 2; CAD volume x density, not weighed"),
}
# Slow drawing, kN per strand (CORD_STIFFNESS section 1); 10 strands in the string, 14 in each cable. Soft end = most stretch.
STRAND_SLOW = dict(lo=11.0, best=13.0, hi=15.0)
N_STRING, N_CABLE = 10, 14
PIN_FRICTION = dict(lo=0.03, best=0.035, hi=0.04)  # share of the hand force (TWIN_ACCURACY section 2, estimate)
BOLTS = ("154", "190", "250", "400")


def run_case(job: tuple[str, float]) -> dict:
    """One build with input ``key`` moved by ``d``: the outputs, and its draw curve."""
    key, d = job
    sys.path.insert(0, str(REPO))
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import TwinEngine
    from px2_twin.sims.latch_contact import sim as lc
    from px2_twin.twin import build as B

    B.CACHE_DIR = REPO / "scratch" / "ranges" / "cache"  # the study's own runs stay out of the run's shared cache
    B.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    B._handover_table = lambda *a, **k: {}
    lc.attach_handover = lambda out, table, hx: out
    defn = B.load_definition(BUILD)
    if key == "cord_EA":
        defn["ea_kN"]["value"] += d
    if key == "tip_mass":
        defn["tip_assembly_mass"]["value"] += d
    plain = B.build_design

    def moved(df: dict) -> Any:
        s = plain(df)  # the string lengths are matched to the nominal bow first, then the one input moves
        ls = s.limbs_strings
        if key == "limb_E":
            ls.E_GPa += d
        elif key == "limb_t":
            ls.limb_thickness_mm += d
        elif key == "primary_L":
            ls.delta_Lp_mm += d
        elif key == "cable_L":
            ls.delta_Ls_mm += d
        elif key == "slider_mu":
            s.plates_sliders.mu += d
        return s

    B.build_design = moved
    try:
        r = B._run_uncached(BUILD, defn, TwinEngine(), load_snapshot(defn["cad_snapshot"]["value"]))
    finally:
        B.build_design = plain
    row = {"input": key, "change": d, "outputs": outputs(r)}
    print(json.dumps(row), flush=True)
    dfc = r.sims["draw_force"]
    row["curve"] = [[round(p[k], 6) for k in ("string_x_B", "draw_mm", "hook_N", "Tp_N", "Ts_N")] for p in dfc["points"]]
    row["lengths"] = [dfc["Lp_mm"], dfc["Ls_mm"]]
    row["hand_curve"] = [[round(p["draw_mm"], 4), round(p["hand_N"], 5)] for p in r.sims["carriage_statics"]["points"]]
    return row


def outputs(r: Any) -> dict[str, float]:
    seat, sd = r.summary["build"]["seat"], r.sims["shot_dynamics"]
    out = {"latch_force": seat["nut"]["latched"]["hook_N"], "stored_energy": sd["E_shot_J"],
           "hand_force": seat["sliders"]["hand_peak_N"], "limb_strain": r.sims["draw_force"]["peak_strain_pct"]}
    for x in sd["rows"]:
        out[f"bolt_speed_{x['bolt_gr']:g}"], out[f"bolt_energy_{x['bolt_gr']:g}"] = x["v_bolt_mps"], x["KE_bolt_J"]
    return out


def solve(rows: list[dict]) -> list[dict]:
    from px2_twin.twin import build as B

    nominal = B.run_build(BUILD)
    have = {(r["input"], r["change"]) for r in rows}
    jobs = [("nominal", 0.0)] + [(k, d) for k, v in INPUTS.items() for d in v["runs"]]
    jobs = [j for j in jobs if j not in have]
    with ProcessPoolExecutor(3) as ex:
        rows = rows + list(ex.map(run_case, jobs))
    want, got = outputs(nominal), next(r for r in rows if r["input"] == "nominal")["outputs"]
    bad = {k: (v, got[k]) for k, v in want.items() if abs(got[k] - v) > 1e-9 * abs(v)}
    if bad:
        raise SystemExit(f"the study's nominal run is not the cached build: {bad}")
    return rows


def stretch_terms(rows: dict[tuple[str, float], dict]) -> dict[str, dict[str, float]]:
    """What the draw model leaves out: strings that stretch as they load. At each string position they are longer by
    T L / EA, so the force drops by the solved length slope times that; energy is the area under the drop."""
    nom, lp, ls = rows["nominal", 0.0], rows["primary_L", 1.0], (rows["cable_L", -0.5], rows["cable_L", 0.5])
    c = np.array(nom["curve"])
    c = c[np.argsort(c[:, 1])]
    x = -c[:, 0]

    def at(r: dict, xs: np.ndarray) -> np.ndarray:
        q = np.array(r["curve"])
        q = q[np.argsort(-q[:, 0])]
        return np.interp(xs, -q[:, 0], q[:, 2])

    slope_p, slope_s = at(lp, x) - c[:, 2], at(ls[1], x) - at(ls[0], x)  # N per mm
    o = {k: r["outputs"] for k, r in rows.items()}
    hp = np.array(nom["hand_curve"])
    peak = float(hp[np.argmax(hp[:, 1]), 0])
    x_latch = 183.135
    res: dict[str, dict[str, float]] = {}
    for side, ea in STRAND_SLOW.items():
        d_p = c[:, 3] * nom["lengths"][0] / (N_STRING * ea * 1e3)  # mm per half
        d_s = c[:, 4] * nom["lengths"][1] / (N_CABLE * ea * 1e3)
        drop = slope_p * d_p + slope_s * d_s
        upto = x <= x_latch + 0.25
        area = float(np.sum(0.5 * (drop[upto][1:] + drop[upto][:-1]) * np.diff(x[upto]))) / 1e3

        def shift(name: str, i: float) -> float:
            sp = o["primary_L", 1.0][name] - o["nominal", 0.0][name]
            ss = o["cable_L", 0.5][name] - o["cable_L", -0.5][name]
            return float(sp * np.interp(i, c[:, 1], d_p) + ss * np.interp(i, c[:, 1], d_s))

        full = float(c[-1, 1])
        res[side] = {"latch_force": float(np.interp(x_latch, x, drop)), "stored_energy": area, "hand_force": shift("hand_force", peak),
                     "limb_strain": shift("limb_strain", full), "string_mm": float(np.interp(x_latch, x, d_p)),
                     "cable_mm": float(np.interp(x_latch, x, d_s))}
    return res


def span(v0: float, pts: list[tuple[float, float]], b: dict) -> tuple[float, float, float]:
    """Change of an output at the low, best and high end of an input's band: the curve through the runs and the nominal."""
    xs, ys = [0.0, *(p[0] for p in pts)], [0.0, *(p[1] - v0 for p in pts)]
    poly = np.polyfit(xs, ys, 2)
    return tuple(float(np.polyval(poly, b[s])) for s in ("lo", "best", "hi"))


NOT_IN_MODEL = {
    "stretch": dict(name="strings stretching as they load (the draw model has none)", label="assumed",
                    source="this study's length slopes x tension x length / stiffness; slow cord 13 (11 to 15) kN per strand, docs/strings/CORD_STIFFNESS_2026-12-22.md"),
    "pins": dict(name="friction in the lever's pins (not in the model)", label="assumed", source="docs/reviews/TWIN_ACCURACY_2026-12-22.md section 2: +3 to +4 %"),
    "losses": dict(name="losses the shot model leaves out", label="assumed", source="data/twin/bolt_best_estimate.json (TWIN-HONEST)"),
}


def post(rows: list[dict], commit: str) -> dict:
    from px2_twin.core.bolt_estimate import table

    by = {(r["input"], r["change"]): r for r in rows}
    nom = by["nominal", 0.0]["outputs"]
    st = stretch_terms(by)
    loss = table()["ea_kN"]["222.5"]

    def terms(name: str) -> list[dict]:
        v0 = nom[name]
        t = []
        for k, b in INPUTS.items():
            lo, best, hi = span(v0, [(d, by[k, d]["outputs"][name]) for d in b["runs"]], b)
            if max(abs(lo), abs(best), abs(hi)) > 1e-6 * abs(v0):
                t.append(dict(id=k, name=b["name"], label=b["label"], low=lo, best=best, high=hi))
        extra: dict[str, tuple[float, float, float]] = {}
        gr = name.rsplit("_", 1)[-1]
        if name in ("latch_force", "stored_energy", "hand_force", "limb_strain"):
            extra["stretch"] = tuple(st[s][name] for s in ("lo", "best", "hi"))
        if name == "hand_force":
            extra["pins"] = tuple(PIN_FRICTION[s] * v0 for s in ("lo", "best", "hi"))
        if name.startswith("bolt_energy"):
            eta = v0 / nom["stored_energy"]
            extra["stretch"] = tuple(eta * st[s]["stored_energy"] for s in ("lo", "best", "hi"))
            extra["losses"] = tuple(-loss[gr][s] * nom["stored_energy"] for s in ("loss_low", "loss", "loss_simulated"))
        return t + [dict(id=k, name=NOT_IN_MODEL[k]["name"], label="assumed", low=v[0], best=v[1], high=v[2]) for k, v in extra.items()]

    def combine(v0: float, t: list[dict]) -> dict:
        like = v0 + sum(x["best"] for x in t)
        ends = [(min(x["low"], x["best"], x["high"]), x["best"], max(x["low"], x["best"], x["high"])) for x in t]
        down = math.sqrt(sum((b - a) ** 2 for a, b, _ in ends))
        up = math.sqrt(sum((c - b) ** 2 for _, b, c in ends))
        top = max(range(len(t)), key=lambda i: ends[i][2] - ends[i][0])
        return dict(value=v0, likely=like, low=like - down, high=like + up, largest=t[top]["id"], largest_name=t[top]["name"],
                    largest_low=ends[top][0], largest_high=ends[top][2], label="assumed",
                    contributors=sorted(t, key=lambda x: -abs(x["high"] - x["low"])))

    meta = {"latch_force": ("Force on the latch, string latched", "N"), "stored_energy": ("Energy stored for the shot", "J"),
            "hand_force": ("Highest hand force on the lever", "N"), "limb_strain": ("Limb strain at full draw", "%")}
    outs = {k: {"title": t, "unit": u, **combine(nom[k], terms(k))} for k, (t, u) in meta.items()}
    for gr in BOLTS:
        e = combine(nom[f"bolt_energy_{gr}"], terms(f"bolt_energy_{gr}"))
        outs[f"bolt_energy_{gr}"] = {"title": f"Bolt energy, {gr} gr", "unit": "J", "bolt_gr": float(gr), **e}
        m = float(gr) * 6.479891e-5
        v = lambda j: math.sqrt(2 * j / m)  # noqa: E731  the bolt's speed at an energy: one range, two units
        t = [{**x, **{s: v(e["value"] + x[s]) - v(e["value"]) for s in ("low", "best", "high")}} for x in e["contributors"]]
        outs[f"bolt_speed_{gr}"] = {**outs[f"bolt_energy_{gr}"], "title": f"Bolt speed, {gr} gr", "unit": "m/s",
                                    **{k: v(e[k]) for k in ("value", "likely", "low", "high")},
                                    "largest_low": v(e["value"] + e["largest_low"]) - v(e["value"]),
                                    "largest_high": v(e["value"] + e["largest_high"]) - v(e["value"]), "contributors": t}
    slopes = {k: {n: {str(d): by[k, d]["outputs"][n] - nom[n] for d in b["runs"]} for n in nom} for k, b in INPUTS.items()}
    keep = ("name", "unit", "nominal", "lo", "best", "hi", "label", "source")
    return _round({
        "task": "TWIN-RANGES", "build": BUILD, "ea_kN": 222.5, "commit": commit, "command": COMMAND, "label": "assumed",
        "method": "the build solved once per input and side; each output's changes added as root of sum of squares about the likely value. "
                  "About 2 chances in 3, not a worst case; information only, never a pass or fail",
        "not_covered": "bow as drawn (geometry), left-right differences, creep of the cord",
        "inputs": {k: {s: b[s] for s in keep} for k, b in INPUTS.items()}, "not_in_model": NOT_IN_MODEL,
        "stretch_when_latched_mm": {s: {k: st[s][k] for k in ("string_mm", "cable_mm")} for s in st},
        "outputs": outs, "slopes": slopes})


def _round(x: Any) -> Any:
    if isinstance(x, float):
        return float(f"{x:.6g}")
    return {k: _round(v) for k, v in x.items()} if isinstance(x, dict) else [_round(v) for v in x] if isinstance(x, list) else x


def write(p: Path, o: Any) -> None:
    p.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    old = json.loads(RUNS.read_text(encoding="utf-8")) if RUNS.exists() else {"rows": []}
    if "--post" not in sys.argv:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
        old = {"note": f"simulated; {BUILD}, one input moved per run; change from the build's value", "commit": commit, "rows": solve(old["rows"])}
        write(RUNS, old)
    res = post(old["rows"], old["commit"])
    write(OUT, res)
    for k, v in res["outputs"].items():
        print(f"{k:18s} shown {v['value']:.4g}  likely {v['likely']:.4g} ({v['low']:.4g} to {v['high']:.4g}) {v['unit']}  most: {v['largest_name']}")


if __name__ == "__main__":
    main()
