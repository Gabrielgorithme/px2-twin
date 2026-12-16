"""STOPS-CAD: the latch twin rows (capture, release, R1-R12) rerun with the sear tooth as built in the CAD.

Same cases and solver as docs/trig_stops2/twin_rows2.py (TRIG-STOPS' session-4 cases, hw_twin._job unchanged); the only
difference is the ring added to the sear's sear_vs_nut profile: the centre-plate tooth as drawn in Sear.SLDPRT Sketch1
(docs/stops_cad/tooth_geom.py build_centre, lines and arcs) instead of TRIG-STOPS2's allowed-region polygon.
The rows are compared with TRIG-STOPS2 (docs/trig_stops2/twin_rows2.json) and TRIG-STOPS (docs/trig_stops/twin_rows_s4.json).
    python docs/stops_cad/twin_rows_cad.py   -> docs/stops_cad/twin_rows_cad.json   (3 workers, a few minutes)
Loads and angles simulated (2D latch twin); stop angles TRIG-STOPS' design values; nothing measured.
"""
import copy
import json
import sys
from pathlib import Path

from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "docs" / "trigger_hw", ROOT / "docs" / "trig_stops", HERE):
    sys.path.insert(0, str(p))
RAW = ROOT / "audit_out" / "stops_cad" / "twin"


def cad_ring_B():
    """The CAD tooth region (chain closed along the old plate edge), frame B at the latch pose."""
    import tooth_geom as TG
    ent, pts = TG.build_centre()
    poly = Polygon(TG.sample(ent) + [pts["S21"], pts["E20"]]).buffer(0)
    ring = [(TG.S[0] + v, TG.S[1] - u) for u, v in poly.exterior.coords[:-1]]   # x_B = Sx + v, z_B = Sz - u
    return ring, round(poly.area, 3)


def spec_path():
    import tn_latch
    out = RAW / "spec_tooth_cad.json"
    ring_B, _ = cad_ring_B()
    spec = copy.deepcopy(tn_latch.steel_spec())
    piv = spec["pivots_B"]["sear"]
    ring = [[x - piv[0], z - piv[1]] for x, z in ring_B]
    spec["profiles_rel_B"]["sear_vs_nut"] = list(spec["profiles_rel_B"]["sear_vs_nut"]) + [ring]
    spec["stops_cad"] = "centre-plate tooth as drawn in Sear.SLDPRT Sketch1 added to sear_vs_nut (docs/stops_cad/tooth_geom.py)"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spec) + "\n", encoding="utf-8", newline="\n")
    return out


def _job(case):
    import hw_twin
    import tn_latch
    sp = RAW / "spec_tooth_cad.json"
    tn_latch.ensure_spec = lambda: sp
    hw_twin.RAW = RAW / case[0]
    return hw_twin._job(case)


KEYS_CMP = ("captured", "released", "break_deg", "hold_deg", "R1_latch_mm", "R3_mm", "R4_mm", "pull_N", "min_push_deg")


def main():
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    import twin_rows as TR
    spec_path()
    with ProcessPoolExecutor(max_workers=3, mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        rows = list(ex.map(_job, TR.CASES_S4))
    out = [{k: r.get(k) for k in TR.KEYS} for r in rows]
    s2 = {r["case"]: r for r in json.loads((ROOT / "docs" / "trig_stops2" / "twin_rows2.json").read_text(encoding="utf-8"))["rows"]}
    s4 = {r["case"]: r for r in json.loads((ROOT / "docs" / "trig_stops" / "twin_rows_s4.json").read_text(encoding="utf-8"))["rows"]}
    cmp = {}
    for r in out:
        a, b = s2.get(r["case"], {}), s4.get(r["case"], {})
        cmp[r["case"]] = {k: [r.get(k), a.get(k), b.get(k)] for k in KEYS_CMP}
        cmp[r["case"]]["rules_equal_trig_stops2"] = r.get("rules") == a.get("rules")
        cmp[r["case"]]["rules_equal_trig_stops"] = r.get("rules") == b.get("rules")
    _, area = cad_ring_B()
    (HERE / "twin_rows_cad.json").write_text(json.dumps({
        "provenance": "simulated (2D latch twin, hw_twin._job) with the CAD tooth (Sear.SLDPRT Sketch1) in the sear's "
                      "sear_vs_nut rings; stop angles TRIG-STOPS design values (assumed)",
        "cad_tooth_region_area_mm2": area,
        "rows": out,
        "vs [CAD, TRIG-STOPS2, TRIG-STOPS s4]": cmp}, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    for k, v in cmp.items():
        print(k, json.dumps(v)[:500], flush=True)


if __name__ == "__main__":
    main()
