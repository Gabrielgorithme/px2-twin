# STOPS-CAD: the elastomer stops are in the CAD (2026-12-15)

## Plain summary (for Gabriel)
The nut stop (TRIG-STOPS design F) and the sear stop (design S as reworked by TRIG-STOPS2) are now in your SolidWorks
files. Your files were backed up first in a zip that was checked file by file. Everything rebuilds with zero errors,
and the PX2 assembly is saved in Load. CAD log: `docs/cad/STOPS-CAD.md`.

**What changed, part by part:**
- **The six frame plates** (MidPlate2, MidPlateV2, OutPlateV2 and the two mirrors):
  - A small round boss (Ø6, top at z 25.4) on the top edge at the nut stop, blended in with R1.1 fillets.
  - The nut-stop and sear-stop holes are now Ø3 at their new places: the nut stop at B(−192.0, 22.4), the sear stop
    0.4 mm moved to B(−202.5, 14.18).
  - Pin D (the sear spring's pin) is Ø3.
  - Pin C (the trigger stop) stays Ø2.
- **Sear** (still steel, 1.7225 / 42CrMo4):
  - The tooth with the R3.30 hollow is on all three plates.
  - The lobe has its step. Your sear has a separate 7 mm centre plate, so the step goes through the centre plate and
    the −y cheek, and the rib is the +y cheek itself (1.75 wide).
  - Mass 5.53 → 6.18 g.
- **Sear spring:** leg S1 is drawn at 7.0 mm. The spring sits 2.6 mm further toward +y on pin D, so S1 runs on the rib.
- **New parts:**
  - three Ø3 × 24 hardened dowels: nut stop, sear stop, pin D;
  - the TPU nut sleeve (OD 6.5, 10.6 long);
  - the eccentric TPU sear sleeve (OD 6.5, bore 2.9 off-centre by 0.4, 8.35 long, with the mark notch);
  - two PETG spacers on pin D (5.675 and 0.525 long).
- **IgliCoating:** its nut-stop clearance hole follows the new nut stop. It cuts nothing.
- **STEP files:** one per changed or new part, in `OneDrive\PX2\STEP`.

**Checked in the CAD:**
- **Sear:** it meets its sleeve at −34.0° opening (spec −33.9 ± 0.5) and at +1.9° closing. It reaches the bare dowel
  only past −48.6°.
- **Nut:** it meets its sleeve at exactly 42.85° and touches nothing before.
- **Fired, cocked and release poses:** no contact apart from the designed ones.
- **The bosses** touch nothing in Load or Preload.

**Two things I found that the earlier studies had missed, both fixed in the CAD:**
- **Your plates' inner faces are at ±5.5, not ±6.0.** The sleeve and the spacers are sized to the real faces: sear
  sleeve 8.35 instead of 8.85, spacers 5.675 / 0.525 instead of 6.05 / 1.15.
- **The cheek tooth tip as TRIG-STOPS2 drew it touched two parts:**
  - the nut sleeve near the latch;
  - the Tensioner's arms at −38…−42°.

  I rounded its tip and steepened its flank. The hollow that lands on the sleeve is unchanged.

**Latch rows R1-R12:** re-run with the tooth exactly as drawn in the CAD. All six cases are identical to TRIG-STOPS2's
and TRIG-STOPS' rows, value for value (`docs/stops_cad/twin_rows_cad.json`). The tooth adds no contact with the nut.

**What you do by hand:**
1. **Cut the dowels.** Cut three Ø3 × 24 dowels from the Ø3 × 40 stock (P14) and press them in: nut stop, sear stop,
   pin D. Only one Ø2 × 24 is still needed (pin C).
2. **Print the sleeves.** Print both TPU sleeves standing at 100 % infill, from the reel bench test 0b accepts.
   - Push the sear sleeve on with its notch facing the sear's head (up and forward, 52° from +x, ±15°).
3. **Print the spacers.** Print the two PETG spacers. Trim the thin one at assembly so the coil has no end play.
4. **Spring work (P02, new jig):**
   - cut S1's tip to 7.0 ± 0.1 mm from the coil axis;
   - bend S2 against a printed 192.5° template;
   - accept the spring on a **Ø3 rod at 198.6°**: the scale must read **0.71-0.80 kg** at 7.0 mm.
   - The old 197.2° jig on a Ø2 rod no longer applies.
5. **Mill the sear.** On your CNC, 2D profiles; the smallest inside radius is R0.75 (your 0.75 end mill), the hollow
   is R3.30.

The shopping list is updated (`docs/procurement/SHOPPING_LIST.md`, the csv, and the Excel copy in OneDrive). Totals are
unchanged at 196.74 €; the sleeves and spacers come from your filament.

## What was done
1. **Backup.** `OneDrive\PX2\_backups\PX2_backup_2026-12-15_STOPS-CAD_run2.zip` (220 files, testzip OK, each file's
   SHA-256 equal to the live file before the first save).
2. **Plates** (design F step list, TRIG-STOPS §3; Ø3 sear-stop and pin D holes from design S / TRIG-STOPS2 §7):
   - the hole sketches were edited in place (Sketch10, Sketch19, Sketch7), each new hole dimensioned from pin D;
   - the boss is its own sketch and feature, inserted before the hole sketch;
   - the mirrors follow.
3. **Sear** (TRIG-STOPS2 §7 step 4, design S §4b step 3):
   - the tooth was drawn as lines and arcs inside TRIG-STOPS2's allowed polygon (`docs/stops_cad/tooth_geom.py`):
     centre plate 14.22 mm² added, 0.005 mm² outside the polygon (drawing tolerance);
   - the lobe step was cut;
   - sketch_define was run, and the radii rounded to tool sizes.
4. **Spring and pin D** (design S §4b step 5): S1 at 7.0; Distance56 12.5 → 9.925; two spacers.
5. **New parts and A. Slider mates.** StopPin2x24-1/-2/-4 were replaced by StopDowel3x24; only the intended components
   moved.
6. **Interference over the sear's and the nut's swings and at the poses.**
   - Method and numbers: `docs/cad/STOPS-CAD.md`, `data/cad_snapshots/2026-12-15_STOPS-CAD.json`.
   - flat_mill_check: the sear and MidPlate2 have 0 FAIL. The others carry their pre-existing FAILs only, listed in
     the log.
7. **STEP export** after the last save.
8. **Twin re-read** (`python -m tools.cad_sync cosmetic --tag stopscad --no-mesh`):
   - result: record `audit_out/stops_cad/2026-12-15_stopscad.json`, assembly STEP `PX2_2026-12-15.STEP`;
   - What's Wrong was empty, and the 173 CAD files were identical before and after.
   - **The guard refuses, as it must:** the sear (+11.75 % mass) and the plates (bores moved, top z 23.0 → 25.4 at
     the boss) are sim inputs, and five parts are new.
   - It also flags parts this task did not touch, from earlier tasks: LeftCam +1.13 %, the Tensioner +26.8 %,
     LimbClampSpacer POM, and small placement moves in A. Arm and A. Cam.
   - The five new parts are now registered in `data/cad_sim_deps.json`, in the trigger-hardware group with the stop
     pins.
   - The reference was not accepted. See Next steps.
   - The record is kept in `audit_out/stops_cad/`, not in `data/cad_sync/records/`. As the newest record there it
     would break `tests/test_cad_sync.py::test_reference_holds_every_part_of_the_newest_read`: the newest read must
     hold only parts that are in the reference, and five new parts plus HK0608 (from BOW-CAD) are not. The task
     that accepts the reference reruns cad_sync and commits its record.
9. **Latch rows:** `docs/stops_cad/twin_rows_cad.py` gives `twin_rows_cad.json`.
   - It runs the same six cases as TRIG-STOPS2 (sear spring 43.4 / 56.0 N·mm, nut stop 42.0-43.7, close stop
     0.8-3.2).
   - The only change is the CAD tooth ring in the sear's sear_vs_nut profile, area 14.26 mm².
   - Captured, released, break, hold, R1, R3, R4, pull, min push and all rules are equal to TRIG-STOPS2 and to
     TRIG-STOPS s4 in every case. R9a at 2.0 mrad stays false, as before (the nose-dowel hardness item, P27).

## Decisions
1. **Boss as its own Boss + Fillet features, not by editing the plate's outline sketch.**
   - Why: the plates' top-edge corner there is an existing R5.5 fillet feature (Fillet5). Editing the outline would
     have meant rebuilding that fillet chain.
   - The boss is a Ø6 circle sketched on the plate's own plane, fully defined, rolled in before the hole sketch. The
     R1.1 fillets keep the inside corners millable.
   - Alternative: an arc in the outline sketch, as TRIG-STOPS words it. Same shape, more disturbance.
2. **Tooth drawn as tangent lines and arcs inside TRIG-STOPS2's allowed region, not by importing its polygon.**
   - Why: §6 rules (no splines, fully defined, tool radii).
   - Outside corners are r0.5. The inside corners are R1.1 where the tooth meets the old outline, and R0.75 at the
     cheek junction.
   - Checked with shapely against `docs/trig_stops2/stops2.json`.
3. **Cheek tooth tip revised (revision 2).**
   - What: nose r0.5 at (−9.77, 0.3253), 50° flank, R0.75 into the head arc.
   - Why: with TRIG-STOPS2's cheek outline, the CAD sweep found the tip touching:
     - the nut sleeve at +0.5…+3.2°;
     - the Tensioner's arms (|y| ≥ 3.95) at −38…−42°.
   - TRIG-STOPS2's 2D check had assumed neither part sits in the cheek planes.
   - After revision 2: no contact at any angle. The gap to the nut sleeve is 0.25 mm at +3.2°, and 0.23 mm for the
     centre tooth.
   - The R3.30 hollow that carries the sleeve load is unchanged.
   - This is the least change that clears both parts. It is a correction of a contact, not a redesign; TRIG-STOPS2's
     load numbers rest on the hollow, which did not move.
4. **Lobe-step floor at y +3.5 (start offset 1.75), not +3.25.**
   - Why: Gabriel's sear has a separate 7 mm centre plate (y −3.5…+3.5). A floor at +3.25 would leave a 0.25 mm skin
     of centre plate: not millable, and loose.
   - So the rib is the +y cheek, 1.75 wide instead of 2.0.
   - The spring is re-centred so S1 (y +3.775…+4.975) sits inside the rib (y +3.5…+5.25) with 0.275 mm a side.
     TRIG-STOPS had 0.4 on a 2.0 rib.
   - Alternative: a 2.0 rib cut into the centre plate. Rejected: the 0.25 skin.
5. **Sizes to the measured inner plate faces (±5.5).** TRIG-STOPS assumed ±6.0. The CAD gives:
   - sear sleeve 8.35 (y −5.5…+2.85, the +2.85 end as specified);
   - nut sleeve 10.6 with 0.2 mm to each face;
   - spacers 5.675 / 0.525.
6. **Step arcs exactly tangent (R4.951351 = |sleeve centre| − 3.45), no R1.5 blend.** The spec's "8° kink, R1.5
   blend" comes from rounding the two radii. With the exact radius the arcs meet tangent, so there is nothing to blend.
7. **IgliCoating's nut-stop hole moved with the stop (Ø3, at the new place),** although the liners do not reach it.
   It keeps the part consistent with the plates; it cuts nothing (volume unchanged).
8. **Materials in the CAD:**
   - TPU 95A is modelled as "Rubber" and PETG as "PET": SolidWorks' library has neither. The masses are a fraction of
     a gram, and no sim reads them.
   - Real densities: TPU about 1.2 g/cm³ against Rubber's 1.0.
9. **Sear mass +0.65 g, not +1.98 g.**
   - Why: TRIG-STOPS2 estimated its allowed region; the drawn tooth is smaller (fillets, the rounded cheek tip), and
     the lobe step removes material.
   - A lighter sear lands on its sleeve with less energy, so TRIG-STOPS2's sleeve strain and dowel numbers stay on
     the safe side.
10. **cad_sync reference not accepted.**
    - Why: `accept` marks parts as re-validated. The latch rows re-validate the sear's latch profile, but the guard
      also asks for:
      - TRIG-CHK1's contact checks with the new sear mass;
      - TRIG-HW's latch twin with the new stops and spring position;
      - a drift re-read of the plates. Note that `plates_top_z` now reads 25.4 at the boss, while the edge elsewhere
        stays 23.0.
    - Unrelated parts from other tasks are also pending. Accepting all of it here would hide them.
11. **The sear's nose dowel (3x10 Dowel-1 in A. Slider) is part of the sear group** in the sweeps. Its contact with the
    nut's catch at the cocked pose is the designed latch contact. With the nut open (42.85°), the sear is held at
    ≤ −31° by the nut's rim and its sleeve, so the "rest" pose is the sear on its sleeve with the nut on its stop:
    clear.

## Next steps
- **cad_sync accept for Sear, SearSpring and the six plates, after a short re-validation task:**
  - TRIG-CHK1's latch contact at 517 / 600 N with the 6.18 g sear;
  - TRIG-HW's latch twin rows with the new stop angles (sear −33.9 / +1.9, nut 42.85) and S1 at 7.0 on a Ø3 pin D;
  - a drift reader note that `plates_top_z` is the boss top (25.4), with 23.0 for the edge elsewhere.
- **Sear drawing for the quote pack / CNC:**
  - the nose hole as Ø3 R7 (P27, open from TRIG-REVIEW-CHK);
  - the tooth and the step profile;
  - the R0.75 inside corner on the cheeks.
