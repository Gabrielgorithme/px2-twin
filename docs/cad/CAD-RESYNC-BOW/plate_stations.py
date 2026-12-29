"""CAD-RESYNC-BOW: the inner plate's moving-load stations on his plate of 12-29: docs/cad/CAD-RESYNC-MOUNT/plate_stations.py as it is, on this folder's plate_solve.py study,
into its own station cache moving_midplate_v9 (v8 = the 12-26 plate, kept).

    python -m tools.fe.memgate 4.2 && python docs/cad/CAD-RESYNC-BOW/plate_stations.py        (about 4 GB: behind the memory gate)
"""
import importlib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "docs/fe/resync1220")]
B = importlib.import_module("docs.cad.CAD-RESYNC-BOW.plate_solve")

if __name__ == "__main__":
    B.point()                                       # the case on the 12-29 plates, before the stations read it
    import stations_midplate1221 as S  # noqa: E402
    S.SM.load_mesh = S.load_mesh
    S.SM.CACHE_NAME = "moving_midplate_v9"
    S.SM.run(force="--force" in sys.argv, final_cad=False, move2=False)
