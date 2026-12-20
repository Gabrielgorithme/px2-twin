"""FE-PLATES-1219: geometry of the BackerBar7075 stop model, from the twin mesh set px2_2026-12-20 (CAD-RESYNC-1219's
guard-PASS read; the bar, the block and both MidPlateV2 as SEAR-ASM placed them):

  bar      BackerBar7075#1 (8-sided, 9.375 mm2, 14.8 mm, y -7.4 .. 7.4), translated by SEAT_T so its two seat faces (the
           side away from the block) touch the slot walls: in the CAD it sits centred with 0.050 mm all round, and under
           the stop load it moves across that fit before it bears (contact needs the faces closed at the start)
  chunks   SliderBody_MidPlateV2#1 and MirrorSliderBody_MidPlateV2#1, each cut to the box CHUNK_BOX round the slot
           (their slot, pin D hole and outline there as drawn); held on the cut faces

    python docs/fe/plates1219/backer_geom.py   -> docs/fe/plates1219/geom/*.stl + geom.json (written once)
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))

MESH_SET = "px2_2026-12-20"
GEOM = HERE / "geom"
CHUNK_BOX = [[-215.0, -8.0, 6.0], [-193.0, 8.0, 20.0]]
BAR_STL = GEOM / "backer_seated.stl"
CHUNK_STL = {"plus": GEOM / "midplateV2_chunk_plus.stl", "minus": GEOM / "midplateV2_chunk_minus.stl"}
# seat faces (bar outward normals, frame B x, z): the two long faces away from the block
SEAT_N = [(-0.253, -0.967), (-0.988, -0.157)]
FIT = 0.050
_A = np.array(SEAT_N)
SEAT_T = np.linalg.solve(_A, [FIT, FIT])        # (tx, tz) that closes both seat gaps
LOAD_DIR = np.array([-0.766, 0.0, -0.643])      # lug face normal (radius at 130 deg from the sear pivot), into the bar


def build() -> dict:
    import trimesh
    from tools.fe.twin import _point_to_mesh_distance, part_mesh
    GEOM.mkdir(exist_ok=True)
    bar = part_mesh("BackerBar7075#1", MESH_SET)
    bar.apply_translation([SEAT_T[0], 0.0, SEAT_T[1]])
    box = trimesh.creation.box(bounds=np.array(CHUNK_BOX))
    out = {"mesh_set": MESH_SET, "seat_t_mm": [round(float(SEAT_T[0]), 5), 0.0, round(float(SEAT_T[1]), 5)],
           "chunk_box": CHUNK_BOX, "load_dir": LOAD_DIR.tolist()}
    if not BAR_STL.exists():
        bar.export(BAR_STL)
    chunks = {}
    for k, part in (("plus", "SliderBody_MidPlateV2#1"), ("minus", "MirrorSliderBody_MidPlateV2#1")):
        m = part_mesh(part, MESH_SET).intersection(box, engine="manifold")
        chunks[k] = m
        if not CHUNK_STL[k].exists():
            m.export(CHUNK_STL[k])
        out[f"chunk_{k}"] = dict(part=part, volume_mm3=round(float(m.volume), 3), bounds=np.round(m.bounds, 3).tolist(),
                                 watertight=bool(m.is_watertight))
    # gaps of the seated bar to the slot walls: seat side (should be ~0) and block side (should be ~2 x fit)
    for k, m in chunks.items():
        V = bar.vertices[(np.abs(bar.vertices[:, 1]) > 5.6) & (np.sign(bar.vertices[:, 1]) == (1 if k == "plus" else -1))]
        d = _point_to_mesh_distance(m, V)
        out[f"bar_to_chunk_{k}_mm"] = dict(min=round(float(d.min()), 4), max=round(float(d.max()), 4), n=int(len(V)))
    out["bar"] = dict(volume_mm3=round(float(bar.volume), 3), bounds=np.round(bar.bounds, 3).tolist())
    out["sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [BAR_STL, *CHUNK_STL.values()]}
    (GEOM / "geom.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    build()
