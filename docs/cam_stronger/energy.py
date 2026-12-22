"""CAM-STRONGER: bolt energy with the heavier cam. The twin's p2_sized build is run as it is, then with the
cam record's mass, inertia about the axle and centre of mass replaced by (record + shape - today), both read from the
same OpenCASCADE solids (shapes.json / shapes.build), so only the added metal changes. Nothing in data/ is written.

  python docs/cam_stronger/energy.py s5 [s3]
"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from docs.cam_stronger.shapes import step_of  # noqa: E402
from px2_twin.twin import build as B  # noqa: E402

RHO = 2.81e-3


def props(path):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        o = gmsh.model.occ
        d = next(x for x in o.importShapes(str(REPO / path)) if x[0] == 3)
        m, c, I = o.getMass(*d) * RHO, np.array(o.getCenterOfMass(*d)), o.getMatrixOfInertia(*d)
        return m, float(I[8] * RHO + m * (c[0] ** 2 + c[1] ** 2)), c
    finally:
        gmsh.finalize()


def main():
    orig = B.load_definition
    defn = orig("p2_sized")
    c = defn["cam_mass_properties"]
    rec = json.loads(B._repo_path(c["file"]).read_text(encoding="utf-8"))
    base = rec["components"][c["component"]]
    m0, I0, c0 = props(step_of("today"))
    out = dict(label="simulated (twin p2_sized, shot_dynamics)", record=c["file"], today_occ=dict(mass_g=m0, I_gmm2=I0))
    for tag in ["today", *sys.argv[1:]]:
        r2 = json.loads(json.dumps(rec))
        k = r2["components"][c["component"]]
        m1, I1, c1 = props(step_of(tag))
        m = float(base["mass_g"])
        com = np.array(base["part_frame"]["com_mm"], float)
        k["mass_g"] = m + m1 - m0
        k["part_frame"]["com_mm"] = ((m * com + m1 * c1 - m0 * c0) / (m + m1 - m0)).tolist()
        k["part_frame"]["I_axle_gmm2"] = float(base["part_frame"]["I_axle_gmm2"]) + I1 - I0
        f = REPO / f"scratch/cs/cam_{tag}.json"
        f.write_text(json.dumps(r2), encoding="utf-8", newline="\n")

        def ld(name="p2_sized", *a, _f=f, _dm=m1 - m0, **kw):
            d = json.loads(json.dumps(orig(name, *a, **kw)))
            d["cam_mass_properties"]["file"] = str(_f.relative_to(REPO)).replace("\\", "/")
            if d.get("tip_assembly_mass"):
                d["tip_assembly_mass"]["value"] = float(d["tip_assembly_mass"]["value"]) + _dm
            return d
        B.load_definition = ld
        res = B.run_build("p2_sized", use_cache=False).model_dump()
        (REPO / f"scratch/cs/twin_{tag}.json").write_text(json.dumps(res, default=str), encoding="utf-8")
        sd = res["sims"]["shot_dynamics"]
        keep = ("KE_bolt_J", "Ts_peak_N", "Tp_peak_N", "v_exit_mps")
        rows = [dict(bolt=b.get("bolt_gr") or b.get("mass_gr") or b.get("bolt"), **{q: b[q] for q in keep if q in b}) for b in sd["rows"]]
        floor = next((c for c in res["checks"] if c["id"] == "bolt_energy_floor_target"), None)
        out[tag] = dict(cam_mass_g=k["mass_g"], I_axle_gmm2=k["part_frame"]["I_axle_gmm2"], E_shot_J=sd.get("E_shot_J"), bolts=rows,
                        energy_floor_check=floor and {q: floor.get(q) for q in ("value", "limit", "status", "detail")})
        print(tag, json.dumps(out[tag])[:1500], flush=True)
    (Path(__file__).parent / "energy.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
