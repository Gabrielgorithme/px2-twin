"""TWIN-MESH: what the 12-13 cam (FE-1212's edit, accepted into the twin 12-14) changes in the builds that read it.

p2_pick and p2_sized read the cam's mass, inertia about the axle and CoM through `cam_mass_properties`
(px2_twin.twin.build.cam_mass_overrides). Of the build's sims only shot_dynamics takes them (its `calibration`
argument); every upstream sim is unchanged. So each build runs once with the 12-14 record, and inside that run
shot_dynamics is called a second time, on the same upstream outputs, with TWIN-1C's 12-04 record: old vs new on
identical inputs. The new build is written to the build cache (the twin and the tests reuse it).
Writes docs/twin_mesh/cam_rerun.json. Usage: python docs/twin_mesh/cam_rerun.py [build ...] (default p2_pick p2_sized)
"""
import copy
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from px2_twin.core.engine import TwinEngine, load_snapshot  # noqa: E402
from px2_twin.twin import build as B  # noqa: E402

OLD_REC = "data/cad_exports/2026-12-04_TWIN-1C_cam/cam_mass_properties.json"
BUILDS = tuple(sys.argv[1:]) or ("p2_pick", "p2_sized")


def shot(out):
    s = out if isinstance(out, dict) else out.model_dump()
    rows = s.get("rows") or []
    return dict(E_shot_J=s.get("E_shot_J"),
                rows={f"{x['bolt_gr']:g}gr": dict(v_mps=x.get("v_mps", x.get("v_bolt_mps")), efficiency=x["efficiency"])
                      for x in rows})


def rel(a, b):
    return None if a in (None, 0) or b is None else round(100 * (b - a) / a, 4)


def run(name):
    defn = B.load_definition(name)
    old_defn = copy.deepcopy(defn)
    old_defn["cam_mass_properties"]["file"] = OLD_REC
    engine = TwinEngine()
    cad = load_snapshot(B._v(defn, "cad_snapshot"))
    sim = engine.sims["shot_dynamics"]
    got = {}
    orig = sim.run

    def run_both(design, cad_, up, **kw):
        out, checks = orig(design, cad_, up, **kw)
        old_ov = B.cam_mass_overrides(old_defn, design, cad_)
        out_old, _ = orig(design, cad_, up, **dict(kw, calibration=old_ov))
        got["new"], got["old"] = shot(out), shot(out_old)
        got["ov_new"] = {k: v["value"] for k, v in (kw.get("calibration") or {}).items() if k.startswith(("cam_", "tip_"))}
        got["ov_old"] = {k: v["value"] for k, v in (old_ov or {}).items() if k.startswith(("cam_", "tip_"))}
        return out, checks

    sim.run = run_both
    try:
        res = B._run_uncached(name, defn, engine, cad)
    finally:
        sim.run = orig
    key = B.cache_key(name, defn, engine)
    path = B.CACHE_DIR / f"{name}_{key[:24]}.json"
    B.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(res.model_dump_json(), encoding="utf-8", newline="\n")
    tmp.replace(path)
    s = got
    s["change_%"] = {"E_shot_J": rel(s["old"]["E_shot_J"], s["new"]["E_shot_J"]),
                     "v": {k: rel(s["old"]["rows"][k]["v_mps"], s["new"]["rows"][k]["v_mps"]) for k in s["old"]["rows"]},
                     "efficiency": {k: rel(s["old"]["rows"][k]["efficiency"], s["new"]["rows"][k]["efficiency"])
                                    for k in s["old"]["rows"]}}
    return s


if __name__ == "__main__":
    out_p = REPO / "docs" / "twin_mesh" / "cam_rerun.json"
    res = json.loads(out_p.read_text(encoding="utf-8")) if out_p.exists() else {}
    res.update(label="simulated (twin shot_dynamics; cam mass, inertia and CoM assumed: CAD volume x library density)",
               old_record=OLD_REC, new_record=B.load_definition("p2_pick")["cam_mass_properties"]["file"])
    for b in BUILDS:
        res[b] = run(b)
        with open(out_p, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(res, fh, indent=1)
        print(b, json.dumps(res[b]["change_%"]), flush=True)
