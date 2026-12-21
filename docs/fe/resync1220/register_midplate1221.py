"""CAD-RESYNC-1220: register FE-MOVE.json's SliderBody_MidPlateV2#1 (+ mirror) moving field in place on this task's
12-21 T-bone plate study and its stations, and remove the TEMPORARY flag this task owns (FE-PLATES-1219's
register1220.py move3() pattern; a (part, load_case) may be registered only once, so the entry stays in FE-MOVE.json).

- fe_key 37470a4bc8f237a4 (12-17 plates, LIMB-TWIN) -> f0ecc4a2415d80c9 (docs/fe/resync1220/solve.py slot
  midplateV2_station: MID-BR's pick case on both plates of mesh set px2_2026-12-21, T-bone slot, pin D moved);
- station_cache moving_midplate_v6 -> moving_midplate_v7 (docs/fe/resync1220/stations_midplate1221.py);
- allow_cad_mismatch, cad_mismatch_regions, cad_mismatch_note and the accuracy note's TEMPORARY head removed;
- manifest.d/CAD-RESYNC-1220.json (entries [], registered in place, old -> new) written; FE-PLATES-1219.json's
  MidPlateV2 status line set to final.

    python docs/fe/resync1220/register_midplate1221.py [--dry]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from tools.fe.case import settings  # noqa: E402

MAN = REPO / "data" / "fe_fields" / "manifest.d"
OLD_KEY, NEW_KEY = "37470a4bc8f237a4", "f0ecc4a2415d80c9"
OLD_CACHE, NEW_CACHE = "moving_midplate_v6", "moving_midplate_v7"
TEMP_HEAD = ("solved on the plate before pin D moved and the backer slot changed; TEMPORARY until CAD-RESYNC-1220 "
             "re-solves it on the saved slot. ")


def _write(path: Path, d: dict) -> None:
    path.write_text(json.dumps(d, indent=1, ensure_ascii=True) + "\n", encoding="utf-8", newline="\n")


def main(write: bool) -> dict:
    meta = json.loads((settings()["cache"] / NEW_CACHE / "meta.json").read_text(encoding="utf-8"))
    assert meta["mesh_fe_key"] == NEW_KEY, meta["mesh_fe_key"]
    ref = meta.get("reference_vs_ccx") or {}
    r = fe.load(NEW_KEY)
    rec = dict(old_key=OLD_KEY, new_key=NEW_KEY, station_cache=NEW_CACHE, n_nodes=int(r["n_nodes"]),
               study_peak_MPa=round(float(r["peak_vm"]), 2), study_change_pct=round(float(r["change_pct"]), 2),
               reference_vs_ccx=ref)
    print("FE-MOVE", json.dumps(rec), flush=True)
    path = MAN / "FE-MOVE.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    (e,) = [e for e in d["entries"] if e["part"] == "SliderBody_MidPlateV2#1"]
    if e["fe_key"] != NEW_KEY:
        assert e["fe_key"] == OLD_KEY and e["scaling"]["station_cache"] == OLD_CACHE
        e["fe_key"] = NEW_KEY
        e["scaling"]["station_cache"] = NEW_CACHE
        e["scaling"]["note"] = (e["scaling"]["note"].rstrip(".") + f"; 12-21 T-bone plate: station study {NEW_KEY} "
                                f"({NEW_CACHE}, CAD-RESYNC-1220).")
        e["load"] = e["load"].replace("on the px2_2026-12-17 plates", "on the px2_2026-12-21 plates (T-bone slot)")
        e["source"] = (
            f"CAD-RESYNC-1220 re-solve on the px2_2026-12-21 plates (SEAR-BACKER's T-bone slot, SLOT-TBONE; pin D "
            f"moved): docs/fe/resync1220/solve.py slot midplateV2_station (FE-MOVE2's station case, both plates from "
            f"the set), study {NEW_KEY} ({int(r['n_nodes']):,} nodes; same groove-edge singular corner, "
            f"{float(r['peak_vm']):.2f} MPa, {float(r['change_pct']):+.1f} % from h 0.205 to 0.103 mm, not converged "
            f"as on 12-17 and 12-20, 200 mm from the slot), stations docs/fe/resync1220/stations_midplate1221.py "
            f"({NEW_CACHE}; in-house vs CalculiX {ref.get('diff_pct', float('nan')):+.3f} %). Before: {OLD_KEY} on the "
            f"12-17 plates (LIMB-TWIN); f6565c5271d598c8 on the 12-20 plate (FE-PLATES-1219, not registered). "
            + e["source"].split("Before: ", 1)[-1])
        for k in ("allow_cad_mismatch", "cad_mismatch_regions", "cad_mismatch_note"):
            e.pop(k, None)
        assert e["accuracy"]["note"].startswith(TEMP_HEAD), e["accuracy"]["note"][:120]
        e["accuracy"]["note"] = (e["accuracy"]["note"][len(TEMP_HEAD):] + f" [12-21 T-bone plate (CAD-RESYNC-1220): "
                                 f"stations re-built on {NEW_KEY}; the slow-slide frames were not re-run: the slot "
                                 f"change is 200 mm from the governing groove-edge corner and the in-house reference "
                                 f"reproduces CalculiX on the same mesh to {ref.get('diff_pct', float('nan')):+.3f} %]")
        if write:
            _write(path, d)
    reg = {"entries": [], "registered_in_place": {
        "note": ("CAD-RESYNC-1220 (12-21): the MidPlateV2 moving field is re-registered in place in FE-MOVE.json (a "
                 "(part, load_case) may be registered only once); the Sear field in place in FE-TRIG.json on SEAR-EDGE's "
                 "stage C. Written by docs/fe/resync1220/register_midplate1221.py and register_sear1221.py."),
        "studies": [
            {"file": "FE-MOVE.json", "part": "SliderBody_MidPlateV2#1", "load_case": e["load_case"],
             "old_fe_key": OLD_KEY, "fe_key": NEW_KEY, "station_cache": NEW_CACHE,
             "status": "final on px2_2026-12-21, TEMPORARY flag removed"},
            {"file": "FE-TRIG.json", "part": "Sear#1", "load_case": "L2_latched_600N_mu030_4140",
             "old_fe_key": "f059a61ad6cdfcdf", "fe_key": "79b21b56fb5a4a75",
             "status": "final on px2_2026-12-21 (SEAR-EDGE stage C), 22 not_converged spheres removed"}]}}
    p2 = MAN / "FE-PLATES-1219.json"
    t2 = p2.read_text(encoding="utf-8")     # one study per line: replace the status text, keep the layout
    old_st = '"status": "TEMPORARY, owner CAD-RESYNC-1220 (coordinator 12-20 ~11:30 option B)"'
    new_st = (f'"status": "final: re-registered by CAD-RESYNC-1220 on {NEW_KEY} (px2_2026-12-21), TEMPORARY flag '
              f'removed"')
    assert t2.count(old_st) + t2.count(new_st) == 1
    t2 = t2.replace(old_st, new_st)
    json.loads(t2)
    if write:
        _write(MAN / "CAD-RESYNC-1220.json", reg)
        p2.write_text(t2, encoding="utf-8", newline="\n")
    return rec


if __name__ == "__main__":
    main("--dry" not in sys.argv)
