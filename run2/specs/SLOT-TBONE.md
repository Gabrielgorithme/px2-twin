# SLOT-TBONE: T-bone reliefs in the MidPlateV2 backer slot, applied to Gabriel's CAD, then the 408 N confirming solve (Gabriel 12-20 ~17:50)

Added 2026-12-20 by the coordinator. Tier 2, `needs_sw: true` (the local SolidWorks; his CAD is in
`C:/Users/gabri/OneDrive/PX2`), after HSS-FATIGUE (its geometry, FE recipe and handoff reach main when it merges). This
task SAVES his CAD, but only the edit below.

## Gabriel's approval
- His answer, 12-20 ~17:50 (his click through the px2-asker session), to HSS-FATIGUE's slot-edge card
  `docs/cards/HSS-FATIGUE_slot.png`: **"T-bone slot, judge on average (Recommended)"**.
- What it means (`run2/lock/7_order_and_later.md`, the 12-20 ~17:50 entry): the 7075 slot edge where the HSS flat bears
  is **judged on average bearing**; the local bed-in of the 7075 at the contact edge on the first shots is accepted (the
  elastic contact-edge peak is reported, not rated); and the slot gets **HSS-FATIGUE's T-bone reliefs**.
- Source: `docs/handoffs/HSS-FATIGUE.md`, section "7075 MidPlateV2 slot edge", sub-section "Smallest fix in the room:
  T-bone reliefs", and Decision 9. Geometry: `docs/hss_fatigue/slot_geom.py` (`0.25 tb`, function `slot_poly_tbone`),
  `docs/hss_fatigue/geom/geom_eb250tb.json`. Before HSS-FATIGUE merges these are on branch `run2/HSS-FATIGUE`
  (worktree `wt2/w1`); read them from main once it has merged.

## The edit (only this)
**SliderBody_MidPlateV2, Sketch19** (SEAR-BACKER's saved slot: 4.05 x 2.05 mm rectangle at 165.34 deg, corners
B(-206.778, 11.677) [seat corner], (-202.860, 10.652), (-202.341, 12.635), (-206.259, 13.660), four r 0.75 reliefs
centred on the corners). The rectangle stays exactly as it is. Only the four relief centres move, as `slot_poly_tbone`
places them (u along the slot, p across it, in `slot_geom.py`'s frame; use its numbers, not this summary):
1. **Bearing end** (the end wall the flat pushes on, u1, towards pin D): the two reliefs move onto the long walls,
   centred at u1 - 0.75, **tangent to the end wall**, so the end wall is flat over its **full 2.05 mm** (today 0.55 mm).
   Note: `slot_poly_tbone` centres the front-wall one at p = P_BACK + T (2.00 mm from the back wall), not at the 2.05 mm
   front wall line. That is the geometry HSS-FATIGUE solved: copy it as written and say so in the handoff.
2. **Free end** (u0, the 0.05 mm gap end): the two reliefs move **into that end wall**, centred at p0 + 0.75 and
   p1 - 0.75. The back wall keeps its 2.55 mm flat.
3. **Same r 0.75 (Ø1.5), same depth (through the 2.0 mm wall), same cutter.** Sketch fully defined with design-intent
   dimensions and relations (no auto-dimensioning).
4. **MirrorSliderBody_MidPlateV2 follows**: rebuilt if it is a derived mirror; if it carries its own sketch, the
   mirrored edit, said so (SEAR-BACKER read which it is: use its handoff).
Nothing else on the plates (pin D hole, outline, other holes, the bar, the block, A. Slider) changes. No assembly edit is
expected: the bar keeps its seat (back face and pin-D end); if A. Slider needs a rebuild, rebuild only, never re-mate.

## How (SEAR-BACKER's and GAB-CAM-EDIT's pattern, `run2/lock/6_solidworks.md` in full, CAD toolbox recipe)
1. **Backup first**: zip `SliderBody_MidPlateV2.SLDPRT` and `MirrorSliderBody_MidPlateV2.SLDPRT` (and A. Slider if it
   could be saved by a rebuild) to `C:/Users/gabri/OneDrive/PX2/_archive/SLOT-TBONE_before_<date>.zip` (path and SHA-256
   in the handoff), and an inventory of his CAD folder (size, mtime, SHA-256 of every file) before.
2. **CAD read-back first** (DESIGN_LOCK "CAD read-back first"): Sketch19's rectangle corners and four relief centres
   read back in B to 0.005 mm against SEAR-BACKER's saved record (its handoff / snapshot, and the SHA-256 it wrote for
   both plates); 0 rebuild errors. Toolbox `inventory` and `sketch_audit` before the edit. If anything differs from
   SEAR-BACKER's save: no edit, park `needs_human` with one picture.
3. **Apply the edit** inside `quiet()`, saving after the feature (6_solidworks). `sketch_audit` after: fully defined.
4. **Checks before the final save** (acceptance below), then `part_check`, `inventory_diff` against the before-inventory,
   `flat_mill_check` (a plate part: same 3-axis setup, r 0.75 end mill reaches every corner), `save_verified`, STEP
   export after the last save.
5. **Read back from disk after save** and compare with `geom_eb250tb.json` / `slot_poly_tbone`: SHA-256 of both plates,
   the four relief centres and Ø1.5 in B to 0.005 mm, the rectangle corners unchanged to 0.005 mm, the slot's sharp
   2D area against `slot_area_sharp_mm2` 11.2811 mm² (to 0.01 mm²), end wall flat 2.05 mm and back wall flat 2.55 mm
   measured, MirrorSliderBody's slot mirrored. Inventory diff of his CAD folder: only the backed-up files changed.
6. **Fits and walls (measured in CAD, before/after table)**:
   - The HSS flat (BackerFlatHSS2x4, 2.0 x 4.0) in the new slot: **zero overlap**; seated on the back face and the
     pin-D end as SEAR-BACKER placed it, its 4 mm end face on the full 2.05 mm end wall flat.
   - Plate walls: **slot -> pin D hole >= 1.0 mm (expected 2.26)**, **slot -> plate outline (expected 3.43)**, rule >= 1.0.
   - **Interference over the whole sear swing** (+5 to -50 deg, SEAR-BACKER's poses plus its 1 deg steps near latch and
     first contact): sear to bar, bar to pin D coil set and S1 leg sweep, sear to block, bar and block to the plates, as
     SEAR-BACKER's table, before/after. Coincident seat faces are contact, not interference.
7. **cad_sync** for the two saved plates per `docs/cad/CAD-RESYNC.md` steps 1-2 and 4, as SEAR-BACKER / GAB-CAM-EDIT:
   stale list before and after (`python -m px2_twin.cad_stale --parts SliderBody_MidPlateV2 MirrorSliderBody_MidPlateV2
   --json`), `python -m tools.cad_sync cosmetic --task SLOT-TBONE --no-step --no-mesh` (a refusal is committed under
   `data/cad_sync/pending/`), the accept and `pending --close` commands written in the handoff for the coordinator,
   never run. The full resync is CAD-RESYNC-1220's (it depends on this task).
8. **The 408 N T-bone confirming solve on the saved geometry**: HSS-FATIGUE's recipe (`docs/hss_fatigue/slot_geom.py`
   to build the chunks from the saved slot, read back from the STEP export or Sketch19, with the same r 0.25 edge break;
   `docs/hss_fatigue/slot_fe.py` at **h 0.08**, secant 200 stiff block, 866.1 N block force at 408 N;
   `slot_collect.py`, `slot_table.py`). If the saved geometry equals `geom_eb250tb` (same chunks to 0.005 mm), the
   cached chunks may be used, said so. Report per side (minus / plus):
   - **average bearing u against 369.8 MPa** (7075-T6 fatigue, R 0, 25 000 cycles, SEAR-7075B), on the nominal end
     flat (2.05 x 1.75 mm) and on the FE contact patch, end and back walls: **this is the rated row** (Gabriel's
     choice: judge on average bearing);
   - the static row: the 600 N T-bone solve already done (`tb600_h080`, key `ad97c181cbbb4637`; average bearing 113 / 71
     MPa nominal, u 0.25 against 460 MPa), cited, not re-run;
   - peak von Mises and max principal with location: **reported, not rated** (local bed-in accepted); the HSS flat's
     contact peak reported, not rated (compression);
   - the 408 / 600 ratio against the force ratio 0.759.
   Labels: simulated, one density (h 0.08, the density HSS-FATIGUE converged the old slot at). Average bearing u > 0.85
   on the rated row ends `needs_human` with one picture.
9. **Also collect HSS-FATIGUE's queued old-slot 408 N run** `s408_h080` (key `ea85453157cfa90f`) if present: check
   `C:/PX2work/fe_cache/ea85453157cfa90f` for the .frd first (its `progress.json` names a dead client PID: a plain
   re-ask would solve again), then `python docs/hss_fatigue/slot_collect.py s408_h080` and `slot_table.py`. If it is not
   there and nothing runs, note it; do not re-ask it (the slot it models is superseded by this save).
10. **Picture**: `docs/cards/SLOT-TBONE_slot.png`, the slot before / after with the four relief centres and the 2.05 mm
    end flat (cheap: from the two CAD states or the STEP exports, the same view as `docs/cards/HSS-FATIGUE_slot.png`).
11. Change log `docs/cad/SLOT-TBONE.md`, snapshot `data/cad_snapshots/2026-12-20_SLOT-TBONE.json`, handoff
    `docs/handoffs/SLOT-TBONE.md` (plain summary first; the edit as applied with old -> new relief centres; read-back;
    fits, walls, interference; the 408 N rows; the s408_h080 collection; cad_sync commands; `## Decisions`).

## Acceptance (measured in CAD unless labelled)
- Backup zip and before-inventory first; read-back matches SEAR-BACKER's save before any edit.
- Sketch19: rectangle unchanged (corners to 0.005 mm), relief centres as `slot_poly_tbone` (to 0.005 mm), Ø1.5, through,
  sketch fully defined; end wall flat 2.05 mm, back wall flat 2.55 mm; slot sharp area 11.2811 mm² (to 0.01);
  MirrorSliderBody_MidPlateV2 following; 0 rebuild errors, What's Wrong empty.
- Flat fits with zero overlap; slot -> pin D >= 1.0 (expected 2.26); slot -> outline (expected 3.43); no interference
  over the swing (contact faces are contact).
- His CAD inventory diff: only the backed-up files changed.
- 408 N T-bone solve on the saved geometry: average bearing u vs 369.8 per side reported and rated, 600 N static row
  cited (u 0.25 vs 460), peak reported not rated; s408_h080 collected if present.
- cad_sync refusal committed, commands written, never run.

## If a step fails or a number misses
Stop, restore both plates from the backup zip (show the SHA-256 back to the step-2 values), and park `needs_human` with
one cheap picture and the step that failed. **Do not improvise another shape** (no other relief size, position, depth,
cutter or slot size): the shape is the one HSS-FATIGUE solved and Gabriel approved.

## Out of scope (say so, do not fix)
- **CAM**: the slot's corner toolpath changes (reliefs moved). Note it in the handoff for the next phase's CAM; no CAM
  work here.
- FE fields, twin rows, meshes and derived files the save makes stale: CAD-RESYNC-1220 (depends on this task).
- The bar, the block, A. Slider mates, the sear spring and spacers, pin D.

## Rules
`run2/lock/6_solidworks.md` in full and `run2/lock/7_order_and_later.md` (sear backer entries). No limit lowered, no
check redefined (the average-bearing judgement is Gabriel's 12-20 ~17:50 choice, recorded in the lock, for this slot
edge only), numbers labelled simulated / measured in CAD / assumed. If SolidWorks stops answering: stop at once,
`needs_human` (or restart it per the SolidWorks crash rule, then say so).
