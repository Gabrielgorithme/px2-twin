"""Record FE-MOVE's 5-sample check list for a mesh-set variant of the MidPlateV2 moving field (TOY-FE decision 17).

    python tools/fe_move_check_variant.py px2_2026-12-14

Runs the existing generator (px2_twin/twin/checks/fe_move_check_data.py, unchanged) on the variant's meta
(data/fe_fields/SliderBody_MidPlateV2/<set>/L1_cocking_MID_BR_pick_7075.json, TWIN-FE-PICK) and writes
data/fe_fields/SliderBody_MidPlateV2/<set>/_check/moving_5samples.{f32,json}, with "mesh_set" stamped in the json.
/api/fe_check?mesh_set=<set> serves that list; ws_v/a/fe_check.js asks for the drawn build's set.

It lives in tools/, not in px2_twin/twin/, so that it does not enter the twin's code fingerprint (build caches).
How: a scratch folder holds a copy of the variant's meta and moving files under the part's name, and the generator's
module-level FE_FIELDS_DIR is pointed at it for the run; the pins come from the p2_pick timeline as for the main list.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

PART = "SliderBody_MidPlateV2"
STEM = "L1_cocking_MID_BR_pick_7075"


def record(mesh_set: str) -> dict:
    from px2_twin.twin import fe_fields as F
    from px2_twin.twin.checks import fe_move_check_data as G

    fe_dir = Path(F.FE_FIELDS_DIR)
    vdir = fe_dir / PART / mesh_set
    meta = json.loads((vdir / f"{STEM}.json").read_text(encoding="utf-8"))
    if meta.get("mesh_set") != mesh_set:
        raise SystemExit(f"{vdir} holds an export on {meta.get('mesh_set')!r}, not {mesh_set!r}")
    tmp = Path(tempfile.mkdtemp(prefix="fe_check_variant_", dir=REPO / "scratch"))
    (tmp / PART).mkdir()
    shutil.copy2(vdir / f"{STEM}.json", tmp / PART / f"{STEM}.json")
    for k in ("coarse", "fine", "row"):
        name = meta["scaling"]["files"][k]
        src = vdir / name if (vdir / name).is_file() else (fe_dir / PART / name if (fe_dir / PART / name).is_file() else fe_dir / name)
        shutil.copy2(src, tmp / name)
    out_dir = vdir / "_check"
    saved = G.FE_FIELDS_DIR
    try:
        G.FE_FIELDS_DIR = tmp
        res = G.generate(out_dir=out_dir)
    finally:
        G.FE_FIELDS_DIR = saved
        for f in sorted(tmp.rglob("*"), reverse=True):  # only the files this run copied into its own scratch folder
            f.unlink() if f.is_file() else f.rmdir()
        tmp.rmdir()
    res = {**{k: v for k, v in res.items() if k != "samples"}, "mesh_set": mesh_set, "samples": res["samples"]}
    (out_dir / "moving_5samples.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    return res


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(json.dumps(record(sys.argv[1]), indent=1))
