# CARRIAGE-TAPE-CAD: the carriage has room to slide, saved in his CAD

## Result (session 2, 2026-12-29)
Status: ready.
- **Saved in his CAD, 0 errors:** carriage plates' lane 1.90 -> 2.25 (inner face only), right plate's round 1.2 -> 1.0, spacer 7.80 -> 8.00, 0.30 PTFE tape on the two outer plates only. Cams where they were; 208 other CAD files byte-identical, `NutV2` among them.
- **Play 0.10 a side to the outer tape in all 40 poses**, 0.35 to the bare inner plates.
- **Problem: one gap is under the spec's 0.10.** Folded and pushed 0.10 sideways, the tooth's foot has only **0.026** to the folding pocket's floor (0.123 centred). The study counted on a deeper pocket (2.70; it is 2.65). Nothing overlaps. The coordinator accepted it; cure at the bench: ink check, stone 0.05 off the tooth if it rubs.
- **Strength (simulated):** right plate u 0.781 (was 0.846), left plate u 0.622, target 0.85.
- The nut should close as before: the closer bushings sit on `MidPlateV2` and did not move with the wider spacer. The dowels went 0.10 outward with the plates, so each now ends 0.10 inside its bushing (2.60 against 2.50 from the middle, audit read-back). The overlap 0.81 is the study's figure, not re-measured.
- Not done: cocking with the lever swung in SolidWorks, `flat_mill_check`, any bench trial of the tape. No tape maker gives a load limit.
- Auditor first: the 0.026, then `data/cad_snapshots/2026-12-29_CARRIAGE-TAPE-CAD.json` against his files.

Picture: `docs/cards/CARRIAGE-TAPE-CAD_done.png`. CAD details: `docs/cad/CARRIAGE-TAPE-CAD/CHANGE_LOG.md`.

## Numbers
Gaps in mm, simulated (SolidWorks solids, on the copy whose scripts were replayed on his files; 30 folding and 10 cocking poses), smallest over the poses. Last column: arithmetic, one 0.05 error against the gap.

| Gap | Drawn | Before | With a 0.05 error |
|---|---|---|---|
| Plate to outer tape, every pose | 0.10 | 0 (from the drawn positions) | 0.05 |
| Plate to bare inner plate, cocking | 0.35 | 0.10 to the sheet (same) | 0.30 |
| Tooth's foot to folding pocket floor, folded | 0.123 | 0.208 | 0.07 |
| same, carriage pushed 0.10 that way | **0.026** | 0.123 | **touches (-0.02)** |
| Tooth's flat face to that floor | 0.15 | 0.25 | 0.10 |
| Spacer to inner plate, folded | 0.279 | - | 0.23 |
| Plate to outer plate (metal) | 0.40 | - | 0.35 |
| Plate to `FrontSpacer`, folded | 0.515 | - | 0.47 |
| Plate to `MidPlate2`, at the rear stop | 0.549 | - | 0.50 |
| Plate to `BoltGuide` | 0.60 (0.50 pushed) | - | 0.55 |
| Tooth to nut | 0.688 | - | 0.64 |
| Spacer screw to right tape | 0.20 (0.10 pushed) | - | 0.15 |
| String to the window's post, rear stop | 0.753 | 0.753 | 0.70 |
| same, string 1 degree flatter | 0.513 | 0.513 | 0.46 |
| Lever arm to the thicker layer (arm from the 12-27 mesh) | 2.97 | - | 2.92 |

"-": not measured before. The study's hand figure for string to post is 0.39, with a sharper post; this change doesn't move it either way.

| Stress at the design load, 208.7 / 144.0 N a side | MPa | u (fatigue 338 MPa, target 0.85) | Before | Label |
|---|---|---|---|---|
| Right plate, lane corner | 264 | **0.781** | 0.846 | simulated, two densities within 0.4 % |
| Right plate, screw recess | 254 | 0.750 | 0.836 | simulated, two densities within 1 % |
| Right plate, elsewhere | 207 | 0.612 | - | simulated |
| Left plate, lane corner (cut with r 0.75) | 210 | **0.622** | 0.687 | simulated, two densities within 0.4 % |

The solver's own flag says `converged: false` for the left plate; the change between meshes is 0.39 %, inside the lock's 5 %. Sources, in `docs/cad/CARRIAGE-TAPE-CAD/`: `gaps_copy.json`, `cord.json`, `lever_room.json`, `fe_final.json`.

## Decisions
- 2026-12-29 Decided: worked from main's spec and `TWIST_CHECK.md`; the branch's first spec was out of date.
- 2026-12-29 Decided: the lane grows by its own dimension in the original feature; alternative, a new boss; why: he can edit it.
- 2026-12-29 Decided: the openings only the inner plates needed go out of the tape's file; why: they would leave loose bits and edges to catch.
- 2026-12-29 Decided: the tape's material is in its own small library file; why: his library stays untouched.
- 2026-12-29 Decided (coordinator agreed): pocket, tooth and web stay, with 0.026 left in the worst position; alternative, a deeper pocket; why: its web is already at u 0.84 to 0.85, and stoning 0.05 off the tooth is a cheap cure (notch u about 0.42).

## For CAD-RESYNC-BOW (the twin still has the old carriage)
- Lane thickness 1.90 -> 2.25; `plate_y_band` in `px2_twin/core/schema.py` (8.1, 10.0) -> (7.85, 10.10); `sliders_edge_y_B` 5.9 -> 6.0; check `HOOK_FACES` in `sims/carriage_statics/rear_stop_study.py`.
- Liner checks in `px2_twin/core/drift.py` and `tests/test_drift.py` expect two sheets a side; now one tape a side, 10.20 to 10.50, inner plates bare.

## Next steps
None for this task. At the bench: section 9 of `docs/trigger_hw/bench_sheet.md`, steps 8b, 11 and 11b (spacer cut last for 0.20 total play, blue test, ink check).
