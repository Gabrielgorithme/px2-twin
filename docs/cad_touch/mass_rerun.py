"""CAD-TOUCH: re-run the sims that read the CAD masses this task changed, old vs new.

The shot models (shot_energy, shot_dynamics) read the CAD-01 export data/cad_exports/2026-11-30_v1 (masses,
centres of mass, inertias). Of the parts CAD-TOUCH changed, only the four outer tip clamps (ExtLimbClamp-1/-2,
MirrorExtLimbClamp-1/-2: 6061-T6 -> 7075-T6, x 2.81/2.70 = +4.07 % mass and inertia, CoM unchanged) are in that
export's moving groups. Risers, cable knobs and strings are not moving-mass inputs (strings are hand-set; their CAD
row is only a cross-check), the limb CAD row is a cross-check too. This script copies the export to scratch/, scales
those four rows, and runs both builds with each export. Writes docs/cad_touch/mass_rerun_<builds>.json.
Usage: PYTHONPATH=. python docs/cad_touch/mass_rerun.py [build ...]   (default p2_sized p2_pick; ~13 min per build)
"""
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from px2_twin.sims.shot_energy import masses  # noqa: E402
from px2_twin.twin.build import run_build  # noqa: E402

OLD = REPO / "data" / "cad_exports" / "2026-11-30_v1"
NEW = REPO / "scratch" / "cad_touch_export" / "2026-11-30_v1_cadtouch"
BUILDS = tuple(sys.argv[1:]) or ("p2_sized", "p2_pick")
K = 2.81 / 2.70  # 7075-T6 (SN) / 6061-T6 (SS) densities, SolidWorks library
PARTS = ("A. Cam-1/ExtLimbClamp-1", "A. Cam-1/ExtLimbClamp-2",
         "MirrorA. Cam-3/MirrorExtLimbClamp-1", "MirrorA. Cam-3/MirrorExtLimbClamp-2")


def make_new():
    if NEW.exists():
        shutil.rmtree(NEW.as_posix())  # our own scratch copy, under the worktree's scratch/
    NEW.mkdir(parents=True)
    for f in OLD.iterdir():
        if f.is_file():
            shutil.copy2(f, NEW / f.name)
    for fn in ("mass_properties.json", "mass_properties_preload.json"):
        d = json.loads((OLD / fn).read_text(encoding="utf-8"))
        for p in PARTS:
            r = d["components"][p]
            r["mass_g"] *= K
            r["inertia_com_B_gmm2"] = [[v * K for v in row] for row in r["inertia_com_B_gmm2"]]
            r["material"], r["density_g_cm3"] = "7075-T6 (SN)", 2.81
        (NEW / fn).write_text(json.dumps(d, indent=1), encoding="utf-8", newline="\n")


def pick(r):
    out = {}
    for sim in ("shot_energy", "shot_dynamics"):
        s = r.sims.get(sim)
        s = s if isinstance(s, dict) else s.model_dump()
        rows = s.get("rows") or []
        out[sim] = dict(E_shot_J=s.get("E_shot_J"), m0_g=s.get("m0_g"),
                        rows={f"{x['bolt_gr']:g}gr": dict(v_mps=x.get("v_mps", x.get("v_bolt_mps")), efficiency=x["efficiency"]) for x in rows})
    return out


def run(export, cached):
    orig = masses.latest_cad_export
    masses.latest_cad_export = lambda root=None: export
    try:
        res = {}
        for b in BUILDS:
            res[b] = pick(run_build(b, use_cache=cached))
            print(f"{export.name} {b} done", flush=True)
        from px2_twin.core.engine import load_snapshot
        from px2_twin.twin.build import build_design, load_definition
        mm = masses.load_mass_model(build_design(load_definition("p2_sized")), load_snapshot(), cad_export=export)
        res["tip_assembly_total_g"] = mm.v("tip_assembly_total")
        res["tip_rest_aluminium_mass_g"] = mm.v("tip_rest_aluminium_mass")
        return res
    finally:
        masses.latest_cad_export = orig


if __name__ == "__main__":
    make_new()
    out_p = REPO / "docs" / "cad_touch" / f"mass_rerun_{'_'.join(BUILDS)}.json"
    old = run(OLD, True)  # the twin's cached result on the unchanged export
    new = run(NEW, False)
    with open(out_p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(dict(label="simulated (twin shot models; CAD masses assumed: volume x library density)",
                       scale=K, parts=PARTS, old=old, new=new), fh, indent=1)
    print(json.dumps(dict(old=old, new=new), indent=1)[:4000])
