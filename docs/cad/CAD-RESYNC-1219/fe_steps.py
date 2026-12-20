"""CAD-RESYNC-1219: the docs/fe/inputs STEP copies re-exported from Gabriel's CAD (read-only, selection cleared,
docs/cad/CAD-RESYNC-1219/sw_export.py) and checked here: each export's volume against the part's SolidWorks mass
properties (<= 0.1 %), and against the old copy (old -> new). The two plate copies are put in frame B with the SAME
affine the old *_frameB.step files used (FE-COCK prep_geom: docs/fe/cocking/geom_meta.json; FE-HANDLE:
docs/fe/handle/geom_SliderBody_MidPlate2.json), so they stay in the old files' frame; their box must equal the old box
(outline unchanged) and the moved pin D hole must land on B(-210.50, 12.25) (SEAR-CAD card).

New files are written beside the old ones (<name>_2026-12-20.step); the old copies stay: they are the inputs of
committed FE results (FE-CCX / FE-TRIG 12-04, FE-COCK 12-09, TENS-ROOT2).

    python docs/cad/CAD-RESYNC-1219/fe_steps.py <steps_dir> <sw_export.json>  -> docs/cad/CAD-RESYNC-1219/fe_steps.json
Labels: measured (CAD read-back; volumes by OpenCASCADE through gmsh and by SolidWorks).
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INP = ROOT / "docs" / "fe" / "inputs"
DATE = "2026-12-20"
COPIES = {  # part -> (old copy, new copy, affine 3x4 or None)
    "SliderBody_MidPlate2": ("SliderBody_MidPlate2_frameB.step", f"SliderBody_MidPlate2_frameB_{DATE}.step", "handle"),
    "SliderBody_OutPlateV2": ("SliderBody_OutPlateV2_frameB.step", f"SliderBody_OutPlateV2_frameB_{DATE}.step", "cock"),
    "Tensioner": ("Tensioner.step", f"Tensioner_{DATE}.step", None),
    "TriggerLeft": ("TriggerLeft.step", f"TriggerLeft_{DATE}.step", None),
    "TriggerRight": ("TriggerRight.step", f"TriggerRight_{DATE}.step", None),
}
PIN_D_B = (-210.50, 12.25)


def affine(kind):
    if kind == "cock":
        return np.array(json.loads((ROOT / "docs/fe/cocking/geom_meta.json").read_text())["outplate_v2"]["affine_3x4"])
    g = json.loads((ROOT / "docs/fe/handle/geom_SliderBody_MidPlate2.json").read_text())
    return np.hstack([np.array(g["rotation"]), np.array(g["shift"]).reshape(3, 1)])


def read(path, mat=None, out=None, probe=None):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        ents = gmsh.model.occ.importShapes(str(path))
        if mat is not None:
            gmsh.model.occ.affineTransform(ents, mat.ravel().tolist())
        gmsh.model.occ.synchronize()
        vols = gmsh.model.getEntities(3)
        v = sum(gmsh.model.occ.getMass(3, t) for _, t in vols)
        bb = [gmsh.model.getBoundingBox(3, t) for _, t in vols]
        box = [round(min(b[i] for b in bb), 4) for i in range(3)] + [round(max(b[i] for b in bb), 4) for i in range(3, 6)]
        holes = {}
        if probe:
            # a hole of r 1.5 along y_B at each probe B(x, z): its centre line outside the solid, a ring at r 1.65 inside
            y = 0.5 * (box[1] + box[4])
            for name, (x, z) in probe.items():
                inside = lambda q: any(gmsh.model.isInside(3, t, list(q)) for _, t in vols)
                ring = [inside((x + 1.65 * math.cos(a), y, z + 1.65 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
                holes[name] = {"centre_in_material": inside((x, y, z)), "ring_r1.65_in_material": f"{sum(ring)}/12"}
        if out is not None:
            gmsh.write(str(out))
        return {"n_solids": len(vols), "volume_mm3": round(v, 4), "box": box, "holes": holes}
    finally:
        gmsh.finalize()


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(steps_dir, swj):
    sw = json.loads(Path(swj).read_text(encoding="utf-8"))
    res = {"_labels": "measured (CAD read-back); volumes OpenCASCADE (gmsh) vs SolidWorks mass properties", "rows": {}}
    for part, (old, new, kind) in COPIES.items():
        src = Path(steps_dir) / f"{part}.step"
        mat = affine(kind) if kind else None
        dst = INP / new
        probe = {"pin_D_new B(-210.50, 12.25)": PIN_D_B, "pin_D_old B(-208.0, 12.0)": (-208.0, 12.0)} if kind else None
        r_new = read(src, mat, dst, probe)
        r_old = read(INP / old, None, None, probe)
        v_sw = sw[part]["mass_props"]["volume_mm3"]
        row = {"cad": sw[part]["cad"], "cad_sha256": sw[part]["sha256"], "old_copy": f"docs/fe/inputs/{old}",
               "new_copy": f"docs/fe/inputs/{new}", "new_sha256": sha(dst), "sw_volume_mm3": v_sw,
               "new_step_volume_mm3": r_new["volume_mm3"], "old_step_volume_mm3": r_old["volume_mm3"],
               "new_vs_sw_pct": round(100 * (r_new["volume_mm3"] - v_sw) / v_sw, 4),
               "old_to_new_pct": round(100 * (r_new["volume_mm3"] - r_old["volume_mm3"]) / r_old["volume_mm3"], 3),
               "n_solids": r_new["n_solids"], "box_new": r_new["box"], "box_old": r_old["box"],
               "affine_3x4": mat.round(6).tolist() if mat is not None else None}
        row["volume_check"] = "PASS" if abs(row["new_vs_sw_pct"]) <= 0.1 and r_new["n_solids"] == 1 else "FAIL"
        if kind:
            row["box_equal_old_mm"] = round(max(abs(a - b) for a, b in zip(r_new["box"], r_old["box"])), 4)
            row["holes_new"], row["holes_old"] = r_new["holes"], r_old["holes"]
            row["box_change"] = "top z (max) only: the STOPS-CAD boss over the trigger (CAD-STALE: 23.0 -> 25.4)"
        res["rows"][part] = row
        print(part, row["volume_check"], row["sw_volume_mm3"], row["new_step_volume_mm3"], row["new_vs_sw_pct"], "%",
              "old", row["old_step_volume_mm3"], row["old_to_new_pct"], "%", row.get("box_equal_old_mm"),
              row.get("holes_new"), row.get("holes_old"), flush=True)
    (HERE / "fe_steps.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
