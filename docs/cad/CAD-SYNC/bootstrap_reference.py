"""CAD-SYNC, run once: the first data/cad_sync/reference.json (the CAD the twin's sims were validated on, per part).

The reference is the first CAD read (data/cad_sync/records/2026-12-05_read.json, today's SolidWorks state) EXCEPT for
the parts Gabriel touched up on 12-04 after their last validation, which take their validated state instead, so that
the guard compares his touch-ups with what the sims and checks were run on:

- Tensioner: TENS-ROOT2's part as drawn by CAD-A3 (STEP\\Tensioner.step, 12-04 12:27, after the part's last agent
  save; 15746.9 mm^3 = CAD-A3's 15746.918), 7075-T6;
- IgliCoating: STEP\\IgliCoating.step (12-04 07:41, before Gabriel's 12-04 evening edit);
- SliderBody_MidPlateV2 and its mirror ('MidPlate'): STEP\\SliderBody_MidPlateV2.step / MirrorSliderBody_MidPlateV2.step
  (12-04 17:48, before Gabriel's 20:23 save);
- LimbClampSpacer and its mirror: same geometry, material 6061-T6 (SS), 1.696 g (CAD-GAB2 snapshot: Gabriel's
  black PLA is the change).
Slider M (PlateSliderV3_M): Gabriel's fillet edit was redrawn on by CAD-CARW (CAR-W's plates, audited 12-05), so its
validated state is today's: no older file to compare with. Its earlier geometry is in STEP\\PX2_2026-12-04.STEP only.

Older geometry is read by the same reader as the live parts (SolidWorks imports the STEP into an unsaved part);
material and density are the part's current ones unless stated (an imported STEP has none), mass = volume x density.
The instance placements are today's (Gabriel's edits are part-level).

    python docs/cad/CAD-SYNC/bootstrap_reference.py [record]   (SolidWorks open, nothing else open)
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import cad_sync as C  # noqa: E402
from tools import cad_sync_sw as S  # noqa: E402

RAW = REPO / "data" / "cad_exports" / "2026-12-05_CAD-SYNC_raw"
STEP = S.PX2_DIR / "STEP"
FROM_STEP = {  # part -> (STEP copied into RAW, source line)
    "Tensioner": ("Tensioner_2026-12-04_CAD-A3.step", "STEP/Tensioner.step 2026-12-04 12:27 (CAD-A3: TENS-ROOT2 as drawn)"),
    "IgliCoating": ("IgliCoating_2026-12-04.step", "STEP/IgliCoating.step 2026-12-04 07:41 (before Gabriel's 12-04 evening edit)"),
    "SliderBody_MidPlateV2": ("SliderBody_MidPlateV2_2026-12-04.step",
                              "STEP/SliderBody_MidPlateV2.step 2026-12-04 17:48 (before Gabriel's 20:23 edit)"),
    "MirrorSliderBody_MidPlateV2": ("MirrorSliderBody_MidPlateV2_2026-12-04.step",
                                    "STEP/MirrorSliderBody_MidPlateV2.step 2026-12-04 17:48 (before Gabriel's 20:23 edit)"),
}
SRC_NAME = {"Tensioner_2026-12-04_CAD-A3.step": "Tensioner.step"}
MATERIAL_BEFORE = {"LimbClampSpacer": ("6061-T6 (SS)", 1.696, "CAD-GAB2 snapshot materials.LimbClampSpacer before"),
                   "MirrorLimbClampSpacer": ("6061-T6 (SS)", 1.696, "CAD-GAB2 snapshot (follows LimbClampSpacer)")}


def main():
    rec_path = Path(sys.argv[1]) if len(sys.argv) > 1 else C.RECORDS / "2026-12-05_read.json"
    rec = C.read_json(rec_path)
    ref = dict(about="CAD-SYNC reference: per part, the CAD the twin's sims and checks were validated on (mass, "
                     "material, box, bores, placements). tools/cad_sync.py guards against it; 'accept' and a passing "
                     "'sim' update it. Units mm, g.",
               created="2026-12-05", task="CAD-SYNC", whats_wrong_known=rec["whats_wrong"], parts={})
    for k, v in rec["parts"].items():
        ref["parts"][k] = dict(v, source=f"{C.rel(rec_path)} (today's CAD, validated by the tasks that drew it)")
    sw = S.connect()
    if S.open_documents(sw):
        raise SystemExit("close every SolidWorks document first")
    for part, (fname, src) in FROM_STEP.items():
        dst = RAW / fname
        if not dst.exists():
            shutil.copy2(STEP / SRC_NAME.get(fname, fname.replace("_2026-12-04", "")), dst)
        d = S.import_step(sw, dst)
        try:
            r = S.read_part_doc(d)
        finally:
            S.close_doc(sw, d)
        now = rec["parts"][part]
        dens = now["density_g_cm3"]
        ref["parts"][part] = dict(file=now["file"], config=now["config"], material=now["material"],
                                  mass_g=round(r["volume_mm3"] * dens / 1000, 6), volume_mm3=r["volume_mm3"],
                                  density_g_cm3=dens, com_mm=r["com_mm"], box_mm=r["box_mm"], cylinders=r["cylinders"],
                                  instances=now["instances"],
                                  source=f"{src}; copy {C.rel(dst)} sha256 {C.sha256(dst)[:16]}; read by SolidWorks "
                                         f"STEP import; material and density today's ({now['material']}, {dens}); "
                                         f"placements today's")
        print(part, ref["parts"][part]["mass_g"], "g (now", now["mass_g"], "g)")
    for part, (mat, m, src) in MATERIAL_BEFORE.items():
        now = rec["parts"][part]
        ref["parts"][part] = dict(now, material=mat, mass_g=m, density_g_cm3=round(m / now["volume_mm3"] * 1000, 4),
                                  source=f"{src}; geometry today's (unchanged: volume 628.235 mm3 in the snapshot)")
        print(part, m, "g (now", now["mass_g"], "g)")
    C.write_json(C.REFERENCE, ref)
    print("wrote", C.rel(C.REFERENCE), len(ref["parts"]), "parts")


if __name__ == "__main__":
    main()
