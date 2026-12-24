"""CLOSER-CLEAR-CAD: the latch margin and the nut's pinch with the new closer bushing, by docs/latch_margin/study.py.

    python docs/cad/CLOSER-CLEAR-CAD/margin.py        -> margin_new.json (about 15 min, 4 processes)

The study's own solve, tolerance bands, draws and sums; only the bushing's outline is another one: cut from Bushing_saved.step
(his saved part) exactly as latch_margin.drawn_closer cuts the old one from the export. The twin's export is not touched.
Pinch of the 1000 builds: each build's nut, midarm and bushing outlines are posed at that build's own stop, not added up from
slopes. Simulated, rigid outlines, assumed bands."""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "docs/cad/TWIN-TRUTH-FIX")]
import docs.latch_margin.study as S  # noqa: E402
from px2_twin.sims.latch_contact import cad_contact as CC, latch_margin as L  # noqa: E402
from px2_twin.twin.build import build_design, load_definition  # noqa: E402

OLD = L.drawn_closer
_C: dict = {}


def new_closer(design, mesh_set=None):
    if "new" not in _C:
        from build_latch_export import place, step_mesh
        P = json.loads((REPO / "docs/cad/TWIN-TRUTH-FIX/placements.json").read_text(encoding="utf-8"))["placements"]
        m = place(step_mesh(HERE / "Bushing_saved.step"), P["A. Slider-1/2x1 Oblong Slider Trimmed-1"]["T"])
        c = L._centre(CC._scene(CC.MESH_SET), L.CLOSER_DOWEL, 5.0)
        _C["new"] = {**OLD(design), "bush_C": L._place(CC._cut_y(m, L.Y_BUSH), c, (0.0, 0.0), L.BUSH_TURN_DEG)}
    return _C["new"]


def solve(d):
    L.drawn_closer = new_closer
    return S.solve(d)


def design():
    if "ds" not in _C:
        _C["ds"] = build_design(load_definition("p2_sized"))
    return _C["ds"]


def pinch(which: str, d: dict) -> float:
    """One build's pinch (mm of carriage travel before its own stop; 0 = none). latch_margin.pinch's geometry, each part moved."""
    from shapely import affinity
    from shapely.geometry import Polygon

    ds = design()
    if "geo" not in _C:
        sc = CC._scene(CC.MESH_SET)
        spec = json.loads(Path(ds.latch.profile_spec_file).read_text(encoding="utf-8"))
        far = np.vstack([np.asarray(e) for e in CC._mesh(sc, L.MIDARM).section(plane_origin=[0, 1.5, 0], plane_normal=[0, 1, 0]).discrete
                         if abs(np.ptp(np.asarray(e)[:, 0]) - 3.1) < 0.05])[:, [0, 2]]
        _C["geo"] = (spec["pivots_B"]["nut"], Polygon(spec["profiles_rel_B"]["nut"]), [CC._cut_y(CC._mesh(sc, L.MIDARM), y) for y in L.Y_MIDARM],
                     L._centre(sc, L.REAR_DOWEL, 5.0), (far.max(0) + far.min(0)) / 2)
    n, nut0, cuts, e0, j0 = _C["geo"]
    c = (new_closer if which == "new" else OLD)(ds) if which not in _C else _C[which]
    _C[which] = c
    g = lambda k: d.get(k, 0.0)  # noqa: E731
    n = (n[0] + g("nut_x"), n[1] + g("nut_z"))
    lv, cg = ds.lever, ds.carriage
    (px, pz), r, Lm = lv.pivot_B, lv.crank_radius_mm, lv.midarm_length_mm
    b0 = c["bush_C"].buffer(g("bushing"), join_style=2) if g("bushing") else c["bush_C"]
    stop = cg.rear_stop_x_B + sum(g(k) for k in S.SHORT)

    def spare(short):       # deg the midarm lets the nut close beyond what the bushing asks
        ex, ez = stop + short, cg.zR
        D = math.hypot(ex - px, ez - pz)
        a = (r * r - Lm * Lm + D * D) / (2 * D)
        h = math.sqrt(r * r - a * a)
        jx, jz = px + a * (ex - px) / D + h * (ez - pz) / D, pz + a * (ez - pz) / D - h * (ex - px) / D
        turn = math.degrees(math.atan2(jz - ez, jx - ex) - math.atan2(j0[1] - e0[1], j0[0] - e0[0]))
        arms = [L._place(q, e0, (ex, ez), turn) for q in cuts]
        bush = affinity.translate(b0, ex + c["pin_C"][0] + g("closer_x"), ez + c["pin_C"][1] + g("closer_z"))
        hits = lambda x, gs: any(affinity.rotate(affinity.translate(nut0, *n), -x, origin=n).intersection(q).area > 2e-3 for q in gs)  # noqa: E731

        def edge(first, gs, want):          # going closed from ``first``: the angle where hits() turns to ``want``
            x = next((x for x in np.arange(first, -30.0, -1.0) if hits(x, gs) == want), -30.0)
            lo, hi = x, x + 1.0
            while hi - lo > 0.02:
                m = (lo + hi) / 2
                lo, hi = (m, hi) if hits(m, gs) == want else (lo, m)
            return (lo + hi) / 2
        return edge(30.0, [bush], False) - edge(20.0, arms, True)

    if spare(0.0) >= 0.0:
        return 0.0
    lo, hi = 0.0, 1.5
    while hi - lo > 0.01:
        m = (lo + hi) / 2
        lo, hi = (m, hi) if spare(m) < 0.0 else (lo, m)
    return round(hi, 3)


def both(d):
    return pinch("old", d), pinch("new", d)


def main():
    single = [{}] + [{k: v} for k in S.BANDS if k not in S.SHORT for v in (S.PROBE, -S.PROBE)]
    X = S.draws()
    case = lambda i: dict(zip(S.BANDS, map(float, X[i])))  # noqa: E731
    c = new_closer(design())
    d = {"what": "latch margin and pinch with the bushing of CLOSER-CLEAR-CAD; docs/latch_margin/margin.json is the old one",
         "bush_bounds_C": [round(v, 3) for v in c["bush_C"].bounds], "pin_C": [round(float(v), 3) for v in c["pin_C"]], "check": [],
         "pinch": {"study_new": L.pinch(design(), c), "study_old": L.pinch(design(), OLD(design())), "here_old_new": both({})}}
    print(json.dumps(d), flush=True)
    with ProcessPoolExecutor(4) as ex:
        d["single"] = list(ex.map(solve, single))
        s = S.post(d)["result"]["slopes_mm_per_mm"]
        M = X @ np.array([s[k] for k in S.BANDS])
        pick = list(range(S.N_CHECK // 2)) + [int(i) for i in np.argsort(M)[:S.N_CHECK // 2]]
        d["check"] = list(ex.map(solve, [case(i) for i in pick]))
        P = np.array(list(ex.map(both, [case(i) for i in range(S.N_DRAWS)], chunksize=10)))
    S.post(d)
    d["pinch"]["builds"] = {n: {"of": S.N_DRAWS, "pinched": int((P[:, k] > 0).sum()), "median_of_pinched_mm": round(float(np.median(P[P[:, k] > 0, k])), 3),
                                "95th_percentile_mm": round(float(np.percentile(P[:, k], 95)), 3), "worst_mm": float(P[:, k].max())}
                            for k, n in enumerate(("old", "new")) if (P[:, k] > 0).any()}
    (HERE / "margin_new.json").write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"result": {k: v for k, v in d["result"].items() if k != "check"}, "pinch": d["pinch"]}, indent=1),
          d["result"]["check"]["worst_linear_error_mm"], d["result"]["check"]["same_verdict"], d["result"]["check"]["n"])


if __name__ == "__main__":
    main()
