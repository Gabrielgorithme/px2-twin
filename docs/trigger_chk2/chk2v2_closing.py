"""TRIG-CHK2 (second pass): R12 nut closing on the real midarm eye, on TRIG-FIX's layout (docs/trigger_fix/trigfix_spec.json).

Independent of TRIG-FIX's own closing rows (which went through TRIG-CHK1's run_case): this calls latch_contact directly
through TRIG-CHK2's midarm-eye wrapper (docs/trigger_v3/trigchk2_closing.py: the CAD PlateMidarmV2 y-slab section in the
nut band, turned with the real linkage) and reads the closing fields themselves (capture, interference, min push,
nut angle at the rear stop, least pin gap). Variants: eye40 (CAD R4.0 eye), eye475 (TRIG-22 Ø5 option, R4.75),
twin (legacy rear bushing, reference). mu_st set to the roller's 0.005 (TRIG-FIX).

A second, purely geometric check (no sim): the least distance between the relieved nut and the midarm outline over every
closing pose the sim actually visits (rear pin x, nut angle from the frames), against the 0.3 mm relief clearance.

    python docs/trigger_chk2/chk2v2_closing.py run      -> audit_out/chk2v2/closing.json   (18 runs, ~2 min, 4 workers)
    python docs/trigger_chk2/chk2v2_closing.py tables   -> docs/trigger_chk2/chk2v2_closing.json
Loads, angles: simulated (2D twin); midarm outline: CAD snapshot 2026-11-30; nothing measured.
"""
import json
import math
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
for q in (ROOT, ROOT / "docs" / "trigger_v3"):
    sys.path.insert(0, str(q))

import trigchk2_closing as K  # noqa: E402

SPEC = ROOT / "docs" / "trigger_fix" / "trigfix_spec.json"
RAW = ROOT / "audit_out" / "chk2v2" / "closing.json"
OUT = HERE / "chk2v2_closing.json"
VARIANTS = ("eye40", "eye475", "twin")
LOADS = (517.0, 600.0)
MUS = (0.05, 0.15, 0.30)


def run(variant, F, mu):
    import nut_pivot_cases as C
    K.VARIANT["v"] = variant
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    d = C.design_for(f"chk2v2_{variant}", mu, spec=spec, nut_pivot=tuple(spec["pivots_B"]["nut"]))
    d.latch.mu_st = 0.005
    r, _ = C.run_design(d, force_N=F)
    lc = r.sims["latch_contact"]
    lc = lc if isinstance(lc, dict) else lc.model_dump(mode="json")
    app = [f for f in lc["frames"] if f["phase"] in ("approach", "rear_stop")]
    return {"variant": variant, "F_N": F, "mu": mu, "captured": lc["captured"], "released": lc["released"],
            "max_interf_mm": lc["max_interf_mm"], "interf_at_mm": lc["interf_at_mm"], "interf_what": lc["interf_what"],
            "min_push_deg": lc["min_push_deg"], "min_push_at_mm": lc["min_push_at_mm"],
            "min_push_limit_deg": lc["min_push_limit_deg"], "th_rear_deg": lc["th_rear_deg"],
            "th_latched_deg": lc["th_latched_deg"], "min_pin_gap_mm": lc["min_pin_gap_mm"],
            "N_ns": lc["latched_N_ns_N"],
            "poses": [[f["t_mm"], f["nut_deg"]] for f in app]}


def _job(j):
    return run(*j)


def geometric(rows):
    """Least nut-midarm distance over the poses the sim visits (t_mm -> rear pin x as in the twin)."""
    from shapely import affinity
    from shapely.geometry import Polygon
    from px2_twin.core.frames import DEFAULT_NUT_ORIGIN_B, n_to_b  # noqa: F401
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    piv = spec["pivots_B"]["nut"]
    nut = Polygon([(piv[0] + x, piv[1] + z) for x, z in spec["profiles_rel_B"]["nut"]]).buffer(0)
    out = {}
    for var in ("eye40", "eye475"):
        best = (1e9, None)
        for xs in K.XS_SWEEP:
            e = K.eye_B_at(xs, var)
            for th in K.TH_SWEEP:
                n = affinity.rotate(nut, -th, origin=piv)
                dd = n.distance(e)
                if dd < best[0]:
                    best = (dd, (round(xs, 2), th))
        out[var] = {"least_gap_mm_any_pose": round(best[0], 4), "at_xs_th": best[1]}
    return out


def main(mode):
    if mode == "run":
        from concurrent.futures import ProcessPoolExecutor
        jobs = [(v, F, mu) for v in VARIANTS for F in LOADS for mu in MUS]
        with ProcessPoolExecutor(max_workers=4) as ex:
            rows = list(ex.map(_job, jobs))
        RAW.parent.mkdir(parents=True, exist_ok=True)
        RAW.write_text(json.dumps(rows) + "\n", encoding="utf-8", newline="\n")
        for r in rows:
            print(r["variant"], r["F_N"], r["mu"], "cap", r["captured"], "rel", r["released"], "interf",
                  round(r["max_interf_mm"], 4), r["interf_what"], r["interf_at_mm"], "push", round(r["min_push_deg"], 2),
                  "th_rear", round(r["th_rear_deg"], 2), "gap", r["min_pin_gap_mm"], flush=True)
    elif mode == "tables":
        rows = json.loads(RAW.read_text())
        tab = [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != "poses"} for r in rows]
        res = {"provenance": "simulated (2D latch twin, true runs at 517 / 600 N); midarm outline from the CAD snapshot; "
                             "nothing measured", "spec": str(SPEC.relative_to(ROOT)).replace("\\", "/"), "rows": tab,
               "geometric_all_poses": geometric(rows)}
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(json.dumps(res["geometric_all_poses"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
