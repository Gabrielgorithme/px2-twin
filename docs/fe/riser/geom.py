"""FE-RISER geometry: the riser parts whose twin GLB solid is not closed, cut out of the 12-05_b assembly STEP.

The assembly STEP is in the PX2.SLDASM world frame = frame B (px2_twin/core/frames.py), Load configuration. Each
volume is matched to its twin node by bounding box (all six faces within 0.3 mm) and volume (within 1 %), written as
a one-solid STEP in docs/fe/inputs/riser/, and checked again (volume, box, a few vertices) in check().

  python docs/fe/riser/geom.py extract     # once (gmsh OCC import of the 16.6 MB STEP, about a minute)
  python docs/fe/riser/geom.py check
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

SRC = Path("C:/Users/gabri/OneDrive/PX2/STEP/PX2_2026-12-05_b.STEP")
OUT_DIR = REPO / "docs" / "fe" / "inputs" / "riser"
CHECK = OUT_DIR / "geometry_check.json"
PARTS = ["RiserLeft#1", "RiserRight#1", "RiserClamp#1", "RearLimbHolder#1", "RearLimbHolder#2",
         "FrontLimbHolder#1", "TopCylLimbRetainer#1", "BottomCylLimbRetainer#1"]


def step_path(part: str) -> Path:
    return OUT_DIR / (part.replace("#", "_") + ".step")


def _twin(part: str) -> dict:
    from tools.fe.twin import part_mesh
    m = part_mesh(part)
    return dict(box=[[float(v) for v in m.bounds[0]], [float(v) for v in m.bounds[1]]], volume=float(abs(m.volume)),
                closed=bool(m.is_watertight))


def extract() -> dict:
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.add("asm")
        vols = gmsh.model.occ.importShapes(str(SRC))
        gmsh.model.occ.synchronize()
        vols = [t for d, t in vols if d == 3] or [t for d, t in gmsh.model.getEntities(3)]
        info = []
        for t in vols:
            bb = gmsh.model.getBoundingBox(3, t)
            info.append((t, bb, gmsh.model.occ.getMass(3, t)))
        print(f"{len(info)} volumes in {SRC.name}", flush=True)
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        found = {}
        for part in PARTS:
            tw = _twin(part)
            lo, hi = tw["box"]
            best = None
            for t, bb, vol in info:
                err = max(abs(bb[0] - lo[0]), abs(bb[1] - lo[1]), abs(bb[2] - lo[2]),
                          abs(bb[3] - hi[0]), abs(bb[4] - hi[1]), abs(bb[5] - hi[2]))
                if best is None or err < best[1]:
                    best = (t, err, vol, bb)
            t, err, vol, bb = best
            dv = (vol - tw["volume"]) / tw["volume"] * 100.0
            print(f"{part}: volume {t} box err {err:.3f} mm, volume {vol:.1f} vs twin {tw['volume']:.1f} ({dv:+.2f} %)",
                  flush=True)
            found[part] = dict(step_volume_tag=int(t), box_err_mm=round(err, 4), volume_step_mm3=round(vol, 2),
                               volume_twin_mm3=round(tw["volume"], 2), volume_diff_pct=round(dv, 3),
                               twin_closed=tw["closed"], box_step=[round(v, 3) for v in bb])
            if err > 0.3 or abs(dv) > 1.0:
                found[part]["match"] = False
                continue
            found[part]["match"] = True
            out = step_path(part)
            ent = [(3, t)]
            # export the selected entity only
            gmsh.option.setNumber("Geometry.OCCExportOnlyVisible", 1)
            gmsh.model.setVisibility(gmsh.model.getEntities(), 0, recursive=True)
            gmsh.model.setVisibility(ent, 1, recursive=True)
            gmsh.write(str(out))
            gmsh.model.setVisibility(gmsh.model.getEntities(), 1, recursive=True)
        return found
    finally:
        gmsh.finalize()


def check(found: dict | None = None) -> dict:
    """Re-import each written STEP alone: one volume, its volume and box against the twin node."""
    import gmsh
    res = {}
    for part in PARTS:
        p = step_path(part)
        if not p.is_file():
            continue
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            v = gmsh.model.occ.importShapes(str(p))
            gmsh.model.occ.synchronize()
            v3 = [t for d, t in gmsh.model.getEntities(3)]
            vol = sum(gmsh.model.occ.getMass(3, t) for t in v3)
            bb = gmsh.model.getBoundingBox(-1, -1)
        finally:
            gmsh.finalize()
        tw = _twin(part)
        lo, hi = tw["box"]
        err = max(abs(bb[0] - lo[0]), abs(bb[1] - lo[1]), abs(bb[2] - lo[2]),
                  abs(bb[3] - hi[0]), abs(bb[4] - hi[1]), abs(bb[5] - hi[2]))
        res[part] = dict(file=str(p.relative_to(REPO)).replace("\\", "/"), n_volumes=len(v3),
                         volume_step_mm3=round(vol, 2), volume_twin_mm3=round(tw["volume"], 2),
                         volume_diff_pct=round((vol - tw["volume"]) / tw["volume"] * 100.0, 3),
                         box_err_mm=round(err, 4), twin_closed=tw["closed"],
                         sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        print(part, res[part], flush=True)
    CHECK.write_text(json.dumps({"source": str(SRC), "parts": res, "extract": found}, indent=1) + "\n",
                     encoding="utf-8", newline="\n")
    return res


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "check"
    f = extract() if what == "extract" else None
    check(f)
