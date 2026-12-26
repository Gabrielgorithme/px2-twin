"""STRETCH-TIDY: which rest settings keep 10 N of pull and the self-hold at the new low latched force (322.6 N).

Model, bands, springs, corner signs: STRETCH-ON's trigger_low.py (TRIG-TOL-REAL's method on today's latch spec). The room
between sear roller and trigger halves: TRIG-TOL-REAL's ledge.py (CAD geometry).

    python docs/strings/STRETCH-TIDY/rest_band.py run band     all-worst build, 322.6 N, mu 0.05 / 0.30, over the rests
    python docs/strings/STRETCH-TIDY/rest_band.py run strip    the lightest build when the rest is set with the strip, misread
    python docs/strings/STRETCH-TIDY/rest_band.py run table    nominal, the two end draws, all-worst at the set point, 322.6 / 408 / 517 N
    python docs/strings/STRETCH-TIDY/rest_band.py report       -> docs/strings/STRETCH-TIDY/rest_band.json
Rows go to scratch/stretchtidy/rows.jsonl; a row already there is not solved again.
Simulated (2D latch_contact); bands, springs, friction assumed. Pull at r 38 mm.
"""
import functools
import json
import pickle
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/strings/STRETCH-ON"))
import trigger_low as L  # noqa: E402

T, H, R = L.T, L.H, L.R
RAW = ROOT / "scratch" / "stretchtidy" / "trigger"
ROWS = RAW.parent / "rows.jsonl"
L.RAW = H.RAW = T.RAW = R.RAW = RAW
F = L.F_NEW
READ_MM = 0.03                                  # the strip is read to this (spec)
SET, LIGHT, FIRM = -1.07, -1.04, -1.10          # rests as the strip reads them
STRIP = (6.35, 6.34, 6.33)                      # mm: light end, set point, firm end
RESTS = (-0.90, -0.95, -1.00, LIGHT, -1.05, SET, FIRM, -1.19)
KEEP = ("pull_r38_N", "R6_deg", "hold_latch_deg", "break_deg", "captured", "released", "maxInterf_mm", "error")


def worst():
    return T.vec({k: L.SIGN[k] * b for k, b in T.BAND.items()})


def strip_worst():
    """The lightest build once the rest is set by the strip. The strip sits between sear pivot pin and block, so it takes
    up part of the pivot and block errors; what is left is worst with the block's shift along its face the other way."""
    return T.vec({k: (1 if k == "blk_t" else L.SIGN[k]) * b for k, b in T.BAND.items()})


def strip_gap(tol, rest):
    """Pin-to-block gap (mm) of a build at a rest: bench_fix.py's geometry with the build's errors added."""
    import numpy as np
    from shapely import affinity
    from shapely.geometry import Point
    blk, P, Q = _block()
    g = affinity.translate(blk, *tol["blk"])
    g = affinity.translate(affinity.rotate(g, -(rest + 0.80), origin=tuple(Q)), *tol["piv"]["trigger"])
    return Point(np.add(P, tol["piv"]["sear"])).buffer(1.5, 256).distance(g)


@functools.lru_cache(None)
def _block():
    import cad_shape as CS
    from px2_twin import cad_outline as CO
    from shapely.geometry import Polygon
    m = CS.mesh_B(ROOT / "docs/cad/TRIG-SELFHOLD/TriggerReleaseBlock_saved.step")
    return Polygon(CO.outline_of(CO._project_y(m.vertices, m.faces), 0.0)), (-195.43266, 9.59015), (-215.89, 6.0)


def strip_rest(tol, width):
    """The rest (deg) at which this build just holds a strip of this width."""
    lo, hi = -3.0, 1.5
    for _ in range(40):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if strip_gap(tol, m) < width else (lo, m)
    return lo


def sets(which):
    if which == "band":
        return [L.case("worst", F, c, r, worst()) for r in RESTS for c in ("mu005", "mu030")]
    if which == "strip":                        # widest strip the sheet allows, misread by READ_MM: the lightest setting
        r = strip_rest(strip_worst(), STRIP[0] + READ_MM)
        return [L.case("stripworst", F, c, r, strip_worst()) for c in ("mu005", "mu030")]
    D = T.draws()                               # sh14 and sh06 were the ends of all 28 draws in every column (tol_real.json)
    B = {"nom": None, "sh14": D["sh14"], "sh06": D["sh06"], "worst": worst()}
    return [L.case(t, f, c, SET, tol) for t, tol in B.items() for f in (F, 408.0, 517.0) for c in ("mu005", "mu030")]


def rows():
    if not ROWS.exists():
        return {}
    return {r["name"]: r for r in map(json.loads, ROWS.read_text(encoding="utf-8").splitlines())}


def job(o):
    L.RAW = H.RAW = T.RAW = R.RAW = RAW
    return H.job(o)


def run(which):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.twin import build as B
    RAW.mkdir(parents=True, exist_ok=True)
    d = B.load_definition("p2_sized")
    (RAW / "p2_sized_inputs.pkl").write_bytes(
        pickle.dumps({"design": B.build_design(d), "cad": load_snapshot(B._v(d, "cad_snapshot"))}))
    done = rows()
    todo = [o for o in sets(which) if o["name"] not in done]
    print(len(todo), "to run", flush=True)
    for o in todo:
        T.make_spec(o)
    with ProcessPoolExecutor(max_workers=3) as ex:
        for ft in as_completed([ex.submit(job, o) for o in todo]):
            r = ft.result()
            with ROWS.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(r, default=float) + "\n")
            H.line(r)


def report():
    import ledge
    R0, D = rows(), T.draws()
    pick = lambda r: {k: (round(r[k], 3) if isinstance(r[k], float) else r[k]) for k in KEEP if k in r}
    room = lambda tol, r: round(ledge.gap(tol, r, ledge.EXTRA["halves_offset"], ledge.EXTRA["roller_radius"])[0], 3)
    band = {}
    for r in RESTS:
        q = {c: R0[f"worst_{F:.0f}_{c}_r{r:+.2f}"] for c in ("mu005", "mu030")}
        band[f"{r:+.2f}"] = {
            **{c: pick(v) for c, v in q.items()}, "strip_mm": round(strip_gap(T.vec({}), r), 3),
            "roller_to_halves_mm": {"nominal": round(ledge.gap(None, r)[0], 3), "worst_of_28_draws": min(room(t, r) for t in D.values()),
                                    "this_all_worst_build": room(worst(), r), "all_worst_for_the_room": round(ledge.worst(r)[0], 3)}}
    lo, hi = (R0[f"worst_{F:.0f}_mu005_r{r:+.2f}"]["pull_r38_N"] for r in (-0.90, -0.95))
    r10 = -0.90 - 0.05 * (10.0 - lo) / (hi - lo)
    per_mm = 0.1 / (strip_gap(T.vec({}), -1.00) - strip_gap(T.vec({}), -1.10))
    strip = {}
    for w in (STRIP[0] + READ_MM, *STRIP, STRIP[-1] - READ_MM):
        at = {k: strip_rest(t, w) for k, t in D.items()}
        strip[f"{w:.2f}"] = {"nominal_rest_deg": round(strip_rest(T.vec({}), w), 3), "draws_rest_deg": [round(f(at.values()), 2) for f in (max, min)],
                             "draws_least_room_mm": min(room(D[k], a) for k, a in at.items()),
                             "all_worst_build_rest_deg": round(strip_rest(worst(), w), 2),
                             "draws_touching_halves": {k: ledge.share(D[k], a) for k, a in at.items() if room(D[k], a) < 0}}
    out = {"label": "simulated (2D latch_contact), room and strip computed from CAD; bands, springs, friction assumed; pull at r 38 mm",
           "F_low_N": round(F, 1), "band_all_worst": band,
           "light_end": {"rest_at_10_N_deg": round(r10, 3), "strip_reading_mm": READ_MM, "strip_reading_deg": round(READ_MM * per_mm, 3),
                         "lightest_reading_deg": round(r10 - READ_MM * per_mm, 3)},
           "strip_set": strip, "strip_set_lightest_build": {n: pick(v) for n, v in R0.items() if n.startswith("stripworst")},
           "set_point": {o["name"]: pick(R0[o["name"]]) for o in sets("table")}}
    (Path(__file__).parent / "rest_band.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("light_end", "strip_set", "strip_set_lightest_build")}, indent=0))


if __name__ == "__main__":
    report() if sys.argv[1] == "report" else run(sys.argv[2])
