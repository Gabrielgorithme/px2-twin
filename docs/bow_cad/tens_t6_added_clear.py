"""BOW-CAD: exact clearance of the material the T6 edit adds to Gabriel's Tensioner (wing +2.5 mm, leg-end R10.45).

Added volume = BOW-CAD's Tensioner (STEP of the saved part) minus his 12-12 part (CAD-SYNC2 export,
data/cad_exports/2026-12-12_CAD-SYNC2_raw/Tensioner_2026-12-12_1113.step), both in the part frame; meshed, its nodes
placed in frame B with the export pack's Tensioner-1 transform (Load and Preload) and their distance to every other
part of the pack (docs/tens_root/clearance2.py dist_to_parts). The knob's own screws, washers, nuts and the knob are
skipped (they move with the bottom face; DRY-FIX checked them: docs/dryfire/dry_fix_tens_knobfit.json).

    python docs/bow_cad/tens_t6_added_clear.py <new.step>   -> docs/bow_cad/tens_t6_added_clear.json
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "tens_root"))
sys.path.insert(0, str(ROOT / "data" / "cad_exports" / "tools" / "cad10"))
import clearance2 as C  # noqa: E402
from load import T  # noqa: E402

OLD = ROOT / "data" / "cad_exports" / "2026-12-12_CAD-SYNC2_raw" / "Tensioner_2026-12-12_1113.step"
SKIP = ("Tensioner-1", "M6 Washer-1", "M6 Washer-2", "CableKnob-1", "CableKnob-2", "M6 Nut-1", "M6 Nut-2",
        "M6x16 Countersunk-1", "M6x16 Countersunk-2")


def added_nodes(new_step):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    a = occ.importShapes(str(new_step))
    b = occ.importShapes(str(OLD))
    occ.synchronize()
    va = sum(occ.getMass(*v) for v in a)
    vb = sum(occ.getMass(*v) for v in b)
    diff, _ = occ.cut(a, b)
    occ.synchronize()
    vd = sum(occ.getMass(*v) for v in diff)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.3)
    gmsh.model.mesh.generate(3)
    _, X, _ = gmsh.model.mesh.getNodes()
    gmsh.finalize()
    return X.reshape(-1, 3), dict(new_mm3=round(va, 2), old_mm3=round(vb, 2), added_mm3=round(vd, 2))


def main(new_step):
    Xp, vols = added_nodes(new_step)
    tens = [n for n in T["components"] if n.endswith("Tensioner-1")]
    out = dict(volumes=vols, n_nodes=int(len(Xp)), components=tens)
    for n in tens:
        c = T["components"][n]
        for cfg in ("Load", "Preload"):
            R = np.array(c[cfg]["R_rowvec"]).reshape(3, 3)
            t = np.array(c[cfg]["T_mm"])
            P = Xp @ R + t
            d = C.dist_to_parts(P, skip=SKIP)
            out[f"{n} {cfg}"] = dict(nearest=dict(list(d.items())[:8]),
                                     z_range_B=[round(float(P[:, 2].min()), 2), round(float(P[:, 2].max()), 2)])
            print(n, cfg, list(d.items())[:5], flush=True)
    (HERE / "tens_t6_added_clear.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(vols)


if __name__ == "__main__":
    main(sys.argv[1])
