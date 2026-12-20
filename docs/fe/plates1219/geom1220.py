"""FE-PLATES-1219: SliderBody_OutPlateV2's 12-20 shape (pin D hole moved 2.5 mm to B(-210.50, 12.25), SEAR-CAD 12-19),
cut out of the 12-20 assembly STEP (CAD-RESYNC-1219's guard-PASS read, read-only) exactly as
docs/fe/fe_move/geom1217.py cut the 12-17 shape: same matching (volume 1 %, box), one-solid STEP, re-import and check
every surface node of a coarse mesh against the twin node of mesh set px2_2026-12-20 (0.1 mm). Also checks the source
STEP's SHA-256 against the cad_sync record. Never rewrites a written STEP.

    python docs/fe/plates1219/geom1220.py   -> docs/fe/inputs/fe_move3/geometry_check_1220.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "docs" / "fe" / "fe_move"))

import geom1217 as G  # noqa: E402

RECORD = REPO / "data" / "cad_sync" / "records" / "2026-12-20_resync1219.json"
G.SRC = Path("C:/Users/gabri/OneDrive/PX2/STEP/PX2_2026-12-20.STEP")
G.MESH_SET = "px2_2026-12-20"
G.OUT = REPO / "docs" / "fe" / "inputs" / "fe_move3" / "SliderBody_OutPlateV2_1220.step"
G.CHECK = G.OUT.parent / "geometry_check_1220.json"

if __name__ == "__main__":
    rec = json.loads(RECORD.read_text(encoding="utf-8"))
    want = json.dumps(rec)
    sha = hashlib.sha256(G.SRC.read_bytes()).hexdigest()
    print("source STEP sha256", sha, "in record:", sha in want, flush=True)
    if sha not in want:
        raise SystemExit("PX2_2026-12-20.STEP is not the STEP of the cad_sync record")
    G.main()
