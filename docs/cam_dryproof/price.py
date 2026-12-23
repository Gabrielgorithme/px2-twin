"""CAM-DRYPROOF step 5: what each study cam costs in bolt energy, and the dry-fire peak it has to survive itself.

The twin's p2_sized build with the cam's mass, axle inertia and centre of mass replaced by the study cam's (both from the same
OpenCASCADE solids, as docs/cam_stronger/energy.py), then
  bolt energy, 190 gr: limb E 35 and 37, cord 222.5 kN (upper value, before the string's own stretch loss; docs/dryfire/rejudge/shot_load.py's chain)
  dry fire: limb E 37, cord 313 kN, true past-brace peak (docs/dryfire/ea_load/ea_load_study.py's chain).
  python -m docs.cam_dryproof.price today c1 ...     -> price.json
A tag "name=mass_g,I_gmm2" is a made-up cam (heavier metal): the added mass sits at today's centre of mass.
"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

from docs.cam_dryproof.shapes import REPO, RHO, step_of
from docs.dryfire.ea_load import ea_load_study as E
from docs.dryfire.rejudge.shot_load import GRAIN_G
from px2_twin.sims.shot_dynamics.model import simulate
from px2_twin.sims.shot_dynamics.sim import simulate_kwargs
from px2_twin.twin import build as B

OUT = Path(__file__).with_name("price.json")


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
    defn = B.load_definition("p2_sized")
    c = defn["cam_mass_properties"]
    rec = json.loads(B._repo_path(c["file"]).read_text(encoding="utf-8"))
    base = rec["components"][c["component"]]
    m0, I0, c0 = props("docs/fe/inputs/LeftCam_FLOOR_rampdown.step")            # the cam that record was taken from
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for arg in sys.argv[1:]:
        tag, _, made = arg.partition("=")
        if made:
            m1, I1 = map(float, made.split(","))
            c1 = props(step_of("today"))[2]
        else:
            m1, I1, c1 = props(step_of(tag))
        r2 = json.loads(json.dumps(rec))
        k = r2["components"][c["component"]]
        m, com = float(base["mass_g"]), np.array(base["part_frame"]["com_mm"], float)
        k["mass_g"] = m + m1 - m0
        k["part_frame"]["com_mm"] = ((m * com + m1 * c1 - m0 * c0) / (m + m1 - m0)).tolist()
        k["part_frame"]["I_axle_gmm2"] = float(base["part_frame"]["I_axle_gmm2"]) + I1 - I0
        f = REPO / f"scratch/dp/cam_{tag}.json"
        f.write_text(json.dumps(r2), encoding="utf-8", newline="\n")
        d = json.loads(json.dumps(defn))
        d["cam_mass_properties"]["file"] = str(f.relative_to(REPO)).replace("\\", "/")
        if d.get("tip_assembly_mass"):
            d["tip_assembly_mass"]["value"] = float(d["tip_assembly_mass"]["value"]) + m1 - m0
        row = dict(mass_g=round(m1, 3), I_axle_gmm2=round(I1, 1), label="simulated on assumed inputs", shot_190gr={})
        for e in (35.0, 37.0):
            s = E.setup_case(d, e)
            r = simulate(s["setup"].fields(222.5e3), 190.0 * GRAIN_G, s["e_shot"], s["x_l"], **simulate_kwargs(0.5))
            row["shot_190gr"][f"E{e:g}"] = dict(KE_bolt_J=round(float(r.KE_bolt_J), 3), Tp=round(r.Tp_peak_N, 1), Ts=round(r.Ts_peak_N, 1), pin=round(r.axle_peak_N, 1))
            if e == 37.0:
                w = E.run(s, 272.0 * 1.15, 0.5)
                row["dry_fire_EA313"] = {q: round(v, 1) for q, v in w["peak"].items()}
        out[tag] = row
        print(tag, json.dumps(row), flush=True)
        OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
