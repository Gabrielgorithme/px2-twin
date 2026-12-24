"""TWIN-RANGES: the likely range of each main output of the twin (p2_sized), from the build run once per input and side.

Each run is px2_twin.twin.build's own build with one input moved to one end of its band; nothing the page computes is
changed. The nominal run must give the cached build's numbers, and every run must pass the checks the nominal passes, or
the study stops. Not solved again: the nut-to-hook hand-over table (it feeds no output here), the strings' stretch
(DRAW-STRETCH's solves) and the losses no shot model has (TWIN-HONEST's data file).

The limb root's table (draw_force/root_table.py) has a few grid points whose contact does not converge. With the limb
softer than about 34 GPa or thicker than 5.04 mm one of them lies on the draw path: the draw then stops 137 mm out and
its check draw_work_energy fails. Such a run is solved again with that point taken as the mean of two neighbours further
apart (``fill_root``, in this study's process only; the latched force moves by under 0.001 N), and its row says so.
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


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RUNS = HERE / "runs.json"
OUT = REPO / "data" / "twin" / "output_ranges.json"
BOLT_INPUTS = REPO / "data" / "twin" / "bolt_build_inputs.json"  # TWIN-TRUTH-FIX: read by px2_twin/core/bolt_estimate.py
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
STRETCH_FILE = "docs/strings/DRAW-STRETCH/results.json"  # DRAW-STRETCH: slow cord 170 (145 to 195) kN, lengths true at brace
BOLT_STRETCH_J = dict(lo=-0.07, best=-0.065, hi=-0.05)  # its 190 gr shots (E 35 and 37, EA 145 to 222.5); same J for every bolt, assumed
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
    solve_build = lambda: B._run_uncached(BUILD, defn, TwinEngine(), load_snapshot(defn["cad_snapshot"]["value"]))  # noqa: E731
    filled: list = []
    try:
        r = solve_build()
        if failing(r):
            B.CACHE_DIR = B.CACHE_DIR / "filled"  # never beside the unfilled solve of the same design
            filled = fill_root()
            r = solve_build()
    finally:
        B.build_design = plain
    if failing(r) or min(p["draw_mm"] for p in r.sims["draw_force"]["points"]) > 5.0:
        raise SystemExit(f"{key} {d:+g}: not a whole solve, {failing(r)}")
    row = {"input": key, "change": d, "outputs": outputs(r), "not_pass": sorted(c.id for c in r.checks if c.status != "PASS"),
           "root_points_filled": sorted(set(filled))}
    print(json.dumps(row), flush=True)
    dfc = r.sims["draw_force"]
    row["curve"] = [[round(p[k], 6) for k in ("draw_mm", "hook_N")] for p in dfc["points"][::10]]
    return row


def failing(r: Any) -> list[str]:
    """The checks that say a run did not solve (a design limit crossed at a band's end is information, not a bad run)."""
    return [c.id for c in r.checks if c.status == "FAIL" and c.id in ("draw_work_energy", "shot_dynamics_energy_conserved", "shot_dynamics_vs_energy_balance")]


def fill_root() -> list[tuple[float, float, float, float]]:
    """root_table's own filling of a grid point that does not converge, with neighbours up to one grid step (2000 N mm)
    away instead of 200. Returns the list the filled points (m, v, p, distance) are added to."""
    from px2_twin.sims.draw_force import root_table as rt

    done: list[tuple[float, float, float, float]] = []
    first = rt.RootTable._mean_beside

    def mean_beside(self: Any, m: float, v: float, p: float) -> Any:
        got = first(self, m, v, p)
        for dm in (300.0, 400.0, 600.0, 800.0, 1000.0, 1500.0, 2000.0) if got is None else ():
            try:
                a, b = (rt.point_values(self.rm, self.rm.solve(m + s * dm, v, p)) for s in (-1, 1))
            except ValueError:
                continue
            done.append((m, v, p, dm))
            return tuple(0.5 * (x + y) for x, y in zip(a, b))
        return got

    rt._MEM.clear()
    rt.RootTable._mean_beside = mean_beside
    return done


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
    with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex:  # a fresh process per run: no run sees another's changes
        rows = rows + list(ex.map(run_case, jobs))
    want, got = outputs(nominal), next(r for r in rows if r["input"] == "nominal")["outputs"]
    bad = {k: (v, got[k]) for k, v in want.items() if abs(got[k] - v) > 1e-9 * abs(v)}
    if bad:
        raise SystemExit(f"the study's nominal run is not the cached build: {bad}")
    return rows


def stretch_terms() -> dict[str, dict[str, float]]:
    """What the strings' stretch takes off (the page's draw model has none): DRAW-STRETCH's solves at limb E 35 for the
    middle cord, and its spread over the soft and stiff cord at E 37."""
    c = json.loads((REPO / STRETCH_FILE).read_text(encoding="utf-8"))["cases"]
    get = {"latch_force": lambda x: x["latch"]["F"], "stored_energy": lambda x: x["latch"]["dU"],
           "hand_force": lambda x: x["hand"]["hand_peak_whole_travel_N"], "limb_strain": lambda x: x["full"]["strain"]}
    res: dict[str, dict[str, float]] = {}
    for side, case in (("lo", "ea145"), ("best", "ea170"), ("hi", "ea195")):
        res[side] = {k: (g(c["ea170_E35"]) - g(c["rigid_E35"])) * (g(c[case]) - g(c["rigid"])) / (g(c["ea170"]) - g(c["rigid"])) for k, g in get.items()}
        res[side]["bolt_energy"] = BOLT_STRETCH_J[side]
    return res


def span(v0: float, pts: list[tuple[float, float]], b: dict) -> tuple[float, float, float]:
    """Change of an output at the low, best and high end of an input's band: the curve through the runs and the nominal."""
    xs, ys = [0.0, *(p[0] for p in pts)], [0.0, *(p[1] - v0 for p in pts)]
    # Lagrange's form in plain arithmetic: 0 at the nominal exactly, and the same digits on every processor. np.polyfit's
    # solver left a remainder of about 1e-15 there that differs between processors (GH-TESTS-GREEN).
    at = lambda x: sum(y * math.prod((x - q) / (p - q) for q in xs if q != p) for p, y in zip(xs, ys))  # noqa: E731
    return tuple(float(at(b[s])) for s in ("lo", "best", "hi"))


NOT_IN_MODEL = {
    "stretch": dict(name="strings stretching as they load (the draw model has none)", label="assumed",
                    source=f"{STRETCH_FILE} (solved at 170, 145 and 195 kN); the bolt's share solved for 190 gr only"),
    "pins": dict(name="friction in the lever's pins (not in the model)", label="assumed", source="docs/reviews/TWIN_ACCURACY_2026-12-22.md section 2: +3 to +4 %"),
    "losses": dict(name="losses the shot model leaves out", label="assumed", source="data/twin/bolt_best_estimate.json (TWIN-HONEST)"),
}


def post(rows: list[dict], commit: str) -> dict:
    from px2_twin.core.bolt_estimate import table

    by = {(r["input"], r["change"]): r for r in rows}
    nom = by["nominal", 0.0]["outputs"]
    st = stretch_terms()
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
            extra["stretch"] = tuple(st[s]["bolt_energy"] for s in ("lo", "best", "hi"))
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
        "outputs": outs, "slopes": slopes})


def bolt_inputs(res: dict) -> dict:
    """What the build's own unknowns (every contributor but the shot losses) do to each bolt's energy, as shares of the shot
    energy, so that the page's best estimate, the 11 J check and this study's likely value are one number (TWIN-TRUTH-FIX)."""
    e = res["outputs"]["stored_energy"]["value"]
    return _round({
        "task": "TWIN-TRUTH-FIX", "build": res["build"], "ea_kN": res["ea_kN"], "command": COMMAND, "label": "assumed",
        "method": "docs/twin/RANGES/study.py: change of the bolt's energy at the low, best and high end of each input, over the shot energy",
        "bolts": {str(gr): {c["id"]: [c[s] / e for s in ("low", "best", "high")]
                            for c in res["outputs"][f"bolt_energy_{gr}"]["contributors"] if c["id"] != "losses"} for gr in BOLTS}})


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
    write(BOLT_INPUTS, bolt_inputs(res))
    for k, v in res["outputs"].items():
        print(f"{k:18s} shown {v['value']:.4g}  likely {v['likely']:.4g} ({v['low']:.4g} to {v['high']:.4g}) {v['unit']}  most: {v['largest_name']}")


if __name__ == "__main__":
    main()
