"""FE-1212 geometry: the 12-12 shapes of the re-solved parts, cut out of Gabriel's 12-12 assembly STEP (read-only copy).

Same method as docs/fe/riser/geom.py (FE-RISER): the assembly STEP is in frame B (Load configuration); each volume is
matched to its node of the twin mesh set px2_2026-12-12 by volume (within 1 %) and box (six faces within 0.3 mm, or
volume within 0.5 % and box within 5 mm for an open twin solid), written as a one-solid STEP in
docs/fe/inputs/fe1212/ and checked again on re-import. Never rewrites a written STEP (its bytes are in the FE keys).

  python docs/fe/fe1212/geom.py            # extract + check -> docs/fe/inputs/fe1212/geometry_check.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

SRC = Path("C:/Users/gabri/OneDrive/PX2/STEP/PX2_2026-12-12_b.STEP")
MESH_SET = "px2_2026-12-12"
OUT_DIR = REPO / "docs" / "fe" / "inputs" / "fe1212"
CHECK = OUT_DIR / "geometry_check.json"
PARTS = ["TopCylLimbRetainer#1", "BottomCylLimbRetainer#1", "TopCylLimbRetainer#2", "TopCylLimbRetainer#3",
         "BottomCylLimbRetainer#2", "PlateMidarmV2#1", "PlateMidarmV2_M#1", "TriggerReleaseBlock#1"]


def step_path(part: str) -> Path:
    return OUT_DIR / (part.replace("#", "_").replace(" ", "") + ".step")


def _twin(part: str) -> dict:
    from tools.fe.twin import part_mesh
    m = part_mesh(part, MESH_SET)
    return dict(box=[[float(v) for v in m.bounds[0]], [float(v) for v in m.bounds[1]]], volume=float(abs(m.volume)),
                closed=bool(m.is_watertight))


def extract() -> dict:
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    found = {}
    try:
        gmsh.model.add("asm")
        gmsh.model.occ.importShapes(str(SRC))
        gmsh.model.occ.synchronize()
        info = [(t, gmsh.model.getBoundingBox(3, t), gmsh.model.occ.getMass(3, t)) for _, t in gmsh.model.getEntities(3)]
        print(f"{len(info)} volumes in {SRC.name}", flush=True)
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        used = set()
        for part in PARTS:
            if step_path(part).is_file():
                found[part] = dict(match=True, note="already extracted")
                continue
            tw = _twin(part)
            lo, hi = tw["box"]
            best = None
            for t, bb, vol in info:
                if t in used or abs(vol - tw["volume"]) > 0.01 * tw["volume"]:
                    continue
                err = max(abs(bb[i] - (lo + hi)[i]) for i in range(6))
                if best is None or err < best[1]:
                    best = (t, err, vol, bb)
            if best is None:
                found[part] = dict(match=False, note="no STEP volume within 1 % of the twin volume")
                print(part, "NO MATCH", flush=True)
                continue
            t, err, vol, bb = best
            dv = (vol - tw["volume"]) / tw["volume"] * 100.0
            ok = err <= 0.3 or (abs(dv) <= 0.5 and err <= 5.0)
            print(f"{part}: volume {t} box err {err:.3f} mm, {vol:.1f} vs twin {tw['volume']:.1f} mm3 ({dv:+.2f} %)"
                  f" -> {'OK' if ok else 'REFUSED'}", flush=True)
            found[part] = dict(step_volume_tag=int(t), box_err_mm=round(err, 4), volume_step_mm3=round(vol, 2),
                               volume_twin_mm3=round(tw["volume"], 2), volume_diff_pct=round(dv, 3),
                               twin_closed=tw["closed"], match=bool(ok))
            if not ok:
                continue
            used.add(t)
            gmsh.option.setNumber("Geometry.OCCExportOnlyVisible", 1)
            gmsh.model.setVisibility(gmsh.model.getEntities(), 0, recursive=True)
            gmsh.model.setVisibility([(3, t)], 1, recursive=True)
            gmsh.write(str(step_path(part)))
            gmsh.model.setVisibility(gmsh.model.getEntities(), 1, recursive=True)
        return found
    finally:
        gmsh.finalize()


def check(found: dict) -> dict:
    import gmsh
    res = {}
    for part in PARTS:
        p = step_path(part)
        if not p.is_file():
            continue
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            gmsh.model.occ.importShapes(str(p))
            gmsh.model.occ.synchronize()
            v3 = [t for _, t in gmsh.model.getEntities(3)]
            vol = sum(gmsh.model.occ.getMass(3, t) for t in v3)
            gmsh.option.setNumber("Mesh.MeshSizeMax", 2.0)
            gmsh.model.mesh.generate(2)
            _, xyz, _ = gmsh.model.mesh.getNodes()
            xyz = xyz.reshape(-1, 3)
            bbm = [*xyz.min(0), *xyz.max(0)]
        finally:
            gmsh.finalize()
        tw = _twin(part)
        lo, hi = tw["box"]
        res[part] = dict(file=str(p.relative_to(REPO)).replace("\\", "/"), n_volumes=len(v3),
                         volume_step_mm3=round(vol, 2), volume_twin_mm3=round(tw["volume"], 2),
                         volume_diff_pct=round((vol - tw["volume"]) / tw["volume"] * 100.0, 3),
                         box_err_mm=round(max(abs(bbm[i] - (lo + hi)[i]) for i in range(6)), 4),
                         twin_closed=tw["closed"], sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        print(part, res[part], flush=True)
    CHECK.write_text(json.dumps({"source": str(SRC), "mesh_set": MESH_SET, "parts": res, "extract": found},
                                indent=1) + "\n", encoding="utf-8", newline="\n")
    return res


if __name__ == "__main__":
    check(extract())
