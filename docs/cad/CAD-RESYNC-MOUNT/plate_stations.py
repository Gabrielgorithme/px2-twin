"""CAD-RESYNC-MOUNT: the inner plate's moving-load stations on his plate of 12-26: docs/fe/resync1220/stations_midplate1221.py as it is, on plate_solve.py's study,
into its own station cache moving_midplate_v8 (v7 = the 12-21 plate, kept).

    python -m tools.fe.memgate 4.2 && python docs/cad/CAD-RESYNC-MOUNT/plate_stations.py        (about 4 GB: behind the memory gate)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "docs/fe/resync1220")]
import plate_solve  # noqa: E402, F401  (points the case at the 12-27 set)
import stations_midplate1221 as S  # noqa: E402

if __name__ == "__main__":
    S.SM.load_mesh = S.load_mesh
    S.SM.CACHE_NAME = "moving_midplate_v8"
    S.SM.run(force="--force" in sys.argv, final_cad=False, move2=False)
