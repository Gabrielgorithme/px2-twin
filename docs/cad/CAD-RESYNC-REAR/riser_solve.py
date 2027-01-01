"""CAD-RESYNC-REAR: CAD-RESYNC-RISER's five riser solves (riser_solve.py: loads, holds, meshes unchanged) on his RiserLeft of 1 January, whose two front holes are 2.5 (M3) instead of 3.3 (M4) -> riser_solve.json.

    python docs/cad/CAD-RESYNC-REAR/riser_solve.py latched shot dry_a dry_b dry_d"""
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
R = importlib.import_module("docs.cad.CAD-RESYNC-RISER.riser_solve")
REC = "data/cad_sync/{}/2027-01-01_resyncrear.json"
R.STEP, R.OUT = "docs/cad/CAD-RESYNC-REAR/steps/RiserLeft.step", HERE / "riser_solve.json"
R.RECORD = next(p for p in (REC.format("pending"), REC.format("records")) if (R.REPO / p).exists())
_case = R.case


def case(n):
    """the same case, the cushions' push taken by the two front holes at their new radius"""
    c, k = _case(n), 0
    for f in c["loads"]:
        q = f["on"].get("cyl") if isinstance(f["on"], dict) else None
        if q and abs(q[2] - 1.65) < 1e-9 and (q[0][0] + 286.43) > 0:       # s 15.93 and 7.93, in front of the 10 mm pin; the rear holder's two M4 stay 3.3
            q[2], k = 1.25, k + 1
    assert k == 2, k
    return c | {"name": c["name"] + "_0101", "geometry": {**c["geometry"], "cache_tag": "rr2"}}


R.case = case

if __name__ == "__main__":
    R.main()
