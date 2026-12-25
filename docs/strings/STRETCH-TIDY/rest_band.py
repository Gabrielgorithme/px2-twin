"""STRETCH-TIDY: which rest settings keep 10 N of pull and the self-hold at the new low latched force (322.6 N).

Model, bands, springs, corner signs: STRETCH-ON's trigger_low.py (TRIG-TOL-REAL's method on today's latch spec). The room
between sear roller and trigger halves: TRIG-TOL-REAL's ledge.py (CAD geometry).

    python docs/strings/STRETCH-TIDY/rest_band.py run band     all-worst build, 322.6 N, mu 0.05 / 0.30, over the rests
    python docs/strings/STRETCH-TIDY/rest_band.py run strip    the lightest build when the rest is set with the strip, misread
    python docs/strings/STRETCH-TIDY/rest_band.py run table    nominal, 28 draws, all-worst at the set point, 322.6 / 408 / 517 N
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
    B = {"nom": None, **T.draws(), "worst": worst()}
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


if __name__ == "__main__":
    run(sys.argv[2])
