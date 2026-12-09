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
         "FrontLimbHolder#1", "TopCylLimbRetainer#1", "BottomCylLimbRetainer#1", "TopCylLimbRetainer#2",
         # session 2: the right-side parts on their own solids (the right half sits 0.10 mm off a true y-mirror)
         "FrontLimbHolder#2", "TopCylLimbRetainer#3", "BottomCylLimbRetainer#2"]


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
            if step_path(part).is_file():  # never rewrite an extracted STEP: its bytes are in the FE cache keys
                continue
            tw = _twin(part)
            lo, hi = tw["box"]
            best = None
            for t, bb, vol in info:  # volume first (within 1 %), then the box
                if abs(vol - tw["volume"]) > 0.01 * tw["volume"]:
                    continue
                err = max(abs(bb[0] - lo[0]), abs(bb[1] - lo[1]), abs(bb[2] - lo[2]),
                          abs(bb[3] - hi[0]), abs(bb[4] - hi[1]), abs(bb[5] - hi[2]))
                if best is None or err < best[1]:
                    best = (t, err, vol, bb)
            if best is None:
                found[part] = dict(match=False, note="no STEP volume within 1 % of the twin volume")
                continue
            t, err, vol, bb = best
            dv = (vol - tw["volume"]) / tw["volume"] * 100.0
            face_d = [round(bb[i] - (lo + hi)[i], 3) for i in range(6)]
            print(f"{part}: volume {t} box err {err:.3f} mm (lo/hi deltas {face_d}), volume {vol:.1f} vs twin "
                  f"{tw['volume']:.1f} ({dv:+.2f} %)", flush=True)
            found[part] = dict(step_volume_tag=int(t), box_err_mm=round(err, 4), box_face_delta_mm=face_d,
                               volume_step_mm3=round(vol, 2), volume_twin_mm3=round(tw["volume"], 2),
                               volume_diff_pct=round(dv, 3), twin_closed=tw["closed"], box_step=[round(v, 3) for v in bb])
            # an open twin solid has a wrong box where faces are missing: accept on volume within 0.5 % and a box
            # error under 5 mm, then judge the per-face deltas in the handoff
            ok = err <= 0.3 or (abs(dv) <= 0.5 and err <= 5.0)
            found[part]["match"] = bool(ok)
            if not ok:
                continue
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
            com = gmsh.model.occ.getCenterOfMass(3, v3[0])
            bb = gmsh.model.getBoundingBox(-1, -1)
            # the OCC box of curved faces is padded: mesh the surface coarsely and take the true node box
            gmsh.option.setNumber("Mesh.MeshSizeMax", 2.0)
            gmsh.model.mesh.generate(2)
            _, xyz, _ = gmsh.model.mesh.getNodes()
            xyz = xyz.reshape(-1, 3)
            bbm = [*xyz.min(0), *xyz.max(0)]
        finally:
            gmsh.finalize()
        tw = _twin(part)
        lo, hi = tw["box"]
        err = max(abs(bbm[i] - (lo + hi)[i]) for i in range(6))
        from tools.fe.twin import part_mesh
        m = part_mesh(part)
        # twin centroid from the (possibly open) GLB: volume-weighted where closed, else area-weighted surface centre
        c_tw = m.center_mass if m.is_watertight else (m.triangles_center * m.area_faces[:, None]).sum(0) / m.area
        tw["centroid"] = [float(v) for v in c_tw]
        res[part] = dict(file=str(p.relative_to(REPO)).replace("\\", "/"), n_volumes=len(v3),
                         volume_step_mm3=round(vol, 2), volume_twin_mm3=round(tw["volume"], 2),
                         volume_diff_pct=round((vol - tw["volume"]) / tw["volume"] * 100.0, 3),
                         box_err_mm=round(err, 4), box_face_delta_mm=[round(bbm[i] - (lo + hi)[i], 3) for i in range(6)],
                         occ_box_pad_mm=round(max(abs(bb[i] - bbm[i]) for i in range(6)), 3),
                         centroid_step=[round(v, 3) for v in com], centroid_twin=[round(v, 3) for v in tw["centroid"]],
                         twin_closed=tw["closed"],
                         sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        print(part, res[part], flush=True)
    CHECK.write_text(json.dumps({"source": str(SRC), "parts": res, "extract": found}, indent=1) + "\n",
                     encoding="utf-8", newline="\n")
    return res


ASSEMBLY_LEFT = OUT_DIR / "RiserLeft_assembly.step"
ASSEMBLY_PARTS = ["RiserLeft#1", "TopCylLimbRetainer#1", "BottomCylLimbRetainer#1", "RearLimbHolder#1",
                  "FrontLimbHolder#1"]


def fuse_left() -> dict:
    """RiserLeft with the parts screwed to it (upper and lower retainer, rear and front holder) fused into one solid:
    every face the parts share with the riser becomes bonded (the preloaded screwed joints, no slip, assumed). The
    retainer flange rim (r 12.35 in a r 12.5 pocket) and boss (r 4.85 in r 5.0) have 0.15 mm clearance and stay free.
    Written once; never rewritten (its bytes are in the FE cache key)."""
    import gmsh
    if ASSEMBLY_LEFT.is_file():
        return {"file": ASSEMBLY_LEFT.name, "skipped": "exists"}
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        tags, vols = [], []
        for part in ASSEMBLY_PARTS:
            v = [x for x in gmsh.model.occ.importShapes(str(step_path(part))) if x[0] == 3]
            tags.append(v)
        gmsh.model.occ.synchronize()
        vols = [gmsh.model.occ.getMass(3, t[0][1]) for t in tags]
        gmsh.model.occ.fuse(tags[0], [x for t in tags[1:] for x in t])
        gmsh.model.occ.removeAllDuplicates()
        gmsh.model.occ.synchronize()
        ent = gmsh.model.getEntities(3)
        vf = sum(gmsh.model.occ.getMass(3, t) for _, t in ent)
        gmsh.write(str(ASSEMBLY_LEFT))
        rec = {"file": ASSEMBLY_LEFT.name, "parts": ASSEMBLY_PARTS, "n_volumes": len(ent),
               "volume_parts_mm3": round(sum(vols), 2), "volume_fused_mm3": round(vf, 2),
               "volume_diff_pct": round((vf - sum(vols)) / sum(vols) * 100.0, 4),
               "sha256": hashlib.sha256(ASSEMBLY_LEFT.read_bytes()).hexdigest()}
        print(rec, flush=True)
        return rec
    finally:
        gmsh.finalize()


ASSEMBLY_RIGHT = OUT_DIR / "RiserRight_assembly.step"
ASSEMBLY_PARTS_RIGHT = ["RiserRight#1", "TopCylLimbRetainer#3", "BottomCylLimbRetainer#2", "RearLimbHolder#2",
                        "FrontLimbHolder#2"]


def fuse_right() -> dict:
    """Session 3: the right half, fused as fuse_left (RiserRight with its two retainers and two holders, each on its
    own 12-05_b STEP solid). Written once; never rewritten."""
    import gmsh
    if ASSEMBLY_RIGHT.is_file():
        return {"file": ASSEMBLY_RIGHT.name, "skipped": "exists"}
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        tags = [[x for x in gmsh.model.occ.importShapes(str(step_path(part))) if x[0] == 3]
                for part in ASSEMBLY_PARTS_RIGHT]
        gmsh.model.occ.synchronize()
        vols = [gmsh.model.occ.getMass(3, t[0][1]) for t in tags]
        gmsh.model.occ.fuse(tags[0], [x for t in tags[1:] for x in t])
        gmsh.model.occ.removeAllDuplicates()
        gmsh.model.occ.synchronize()
        ent = gmsh.model.getEntities(3)
        vf = sum(gmsh.model.occ.getMass(3, t) for _, t in ent)
        gmsh.write(str(ASSEMBLY_RIGHT))
        rec = {"file": ASSEMBLY_RIGHT.name, "parts": ASSEMBLY_PARTS_RIGHT, "n_volumes": len(ent),
               "volume_parts_mm3": round(sum(vols), 2), "volume_fused_mm3": round(vf, 2),
               "volume_diff_pct": round((vf - sum(vols)) / sum(vols) * 100.0, 4),
               "sha256": hashlib.sha256(ASSEMBLY_RIGHT.read_bytes()).hexdigest()}
        print(rec, flush=True)
        return rec
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("fuse", "fuse_right"):
        right = sys.argv[1] == "fuse_right"
        rec = fuse_right() if right else fuse_left()
        d = json.loads(CHECK.read_text(encoding="utf-8"))
        if "sha256" in rec:
            d["assembly_right" if right else "assembly_left"] = rec
            CHECK.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        sys.exit(0)
    what = sys.argv[1] if len(sys.argv) > 1 else "check"
    f = extract() if what == "extract" else None
    check(f)


def assembly_cut(gmsh, step: str, box: list) -> None:
    """Session 4 submodel geometry: the fused riser assembly STEP intersected with box [[x0, y0, z0], [x1, y1, z1]]
    (the cut faces are the submodel's boundary, driven by the global solve's displacement: fe.fix_field)."""
    occ = gmsh.model.occ
    vols = occ.importShapes(str(step))
    (x0, y0, z0), (x1, y1, z1) = box
    b = occ.addBox(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0)
    occ.intersect([v for v in vols if v[0] == 3], [(3, b)])
    occ.synchronize()
