# BOW-EDITS-CAD: limb clamps, lever magnet, pins and the trigger clearance are in his CAD

## Result (session 1, 2026-12-28)
Status: ready.
- **All changes of the spec are saved in his files**, one by one, after a run on a copy: 23 files changed, 2 new, 6 moved to `PX2/_archive/BOW-EDITS-CAD_2026-12-28/`, 236 untouched by hash (`NutV2`, cams). SolidWorks never crashed.
- **Whole bow:** PX2 0 rebuild errors in both configurations after a rebuild; no clash that wasn't there before; 273 -> 231 parts (Preload). In Load, `A. Slider-1` carries SolidWorks' "needs a rebuild" warning, as it did before this task.
- **Trigger and lever no longer touch:** at the rear stop 1.27 mm least, `tools.trigger_room` prints `ok`. Bench sheet has the check before the first cocking.
- **Stop bolt** stays under the bigger hub over the whole lever travel: 0.83 mm least (was 0.13).
- **Arm as drawn (R5.7 hub):** within 8 % of BODY-PINS' solve. Lever snapping back still dents the hinge hole's edge (elastic 1122 MPa against 460), known, with CAD-RESYNC-BOW.
- **Clamp as drawn (his R0.5 kept): it holds.** The round itself stays under yield in a dry fire (304 of 460 MPa, u 0.66) and in the shot (u 0.66, fatigue). Beside it the axle presses its dent (603 MPa, 2.7 % strain), the one Gabriel accepted; under that patch's edge, 0.2 mm inside the metal, 485 MPa in compression (u 1.05, 0.17 % strain). One density.
- **Not done, on purpose:** the twin's strength rows still show the old caps and axle: they are tied to the twin's mesh and its tests, so they change with CAD-RESYNC-BOW (list below).
Auditor first: `docs/cad/BOW-EDITS-CAD/CHANGE_LOG.md`, `TABLES.md`, `swing.json`, the snapshot; pictures in `pictures/`.

## Numbers
Files in `docs/cad/BOW-EDITS-CAD/` unless named. "Read" = simulated, read from the saved CAD.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| PX2 rebuild errors, Preload / Load | 0 / 0 (one old warning) | 0 | - | read | `data/cad_snapshots/2026-12-28_BOW-EDITS-CAD.json` |
| New clashes; largest old one that grew | 0; clamp on limb 0.436 -> 0.547 mm3 | 0 | - | read | same |
| Lever arm to trigger at the stop, toe / front / nose | 2.49 / 1.94 / 1.27 mm | 2.5 / 1.9 / 1.25, tool says ok | - | read | `python -m tools.trigger_room` |
| Same, 5 mm before the stop | 5.31 / 5.56 / 6.12 mm | growing | - | read | same |
| New contact over the full lever swing | none | none | - | read | `swing.json` |
| Hub over the stop bolt, least | 0.83 mm (was 0.13) | > 0.3 | 0.53 mm | read | same |
| Round magnets apart, lever folded | 2.45 mm (was 2.40) | 2.44 (MAGNET-DISC) | - | read | same |
| Pivot pin to each hole floor | 0.025 mm | > 0 | - | read | `real_runs.jsonl` |
| Cam to clamp | 0.40 mm | 0.40 | - | read | same |
| Metal round the trigger's lower screw, front / back | 0.91 / 1.00 mm | 0.90 / 0.99 | - | read | same |
| Arm at the hinge hole's edge, rear stop (644 N) | 402 MPa | 460 | 0.87, one node; BODY-PINS 432, 258 on the loaded side | simulated, one density | `arm_fe.json` |
| Same, 1 mm off the edge | 89 MPa | 460 | 0.19 | same | same |
| Arm at the edge, lever snaps back (1354 N) | 1122 MPa (BODY-PINS 1038 at the same density) | 460 | 2.44, elastic, upper bound | same | same |
| Same, 1 mm off the edge / rest of the arm | 341 / 384 MPa | 460 | 0.74 / 0.83 | same | same |
| Pivot pin, snap back | 610 MPa | 1300 | 0.47 | same | same |
| Clamp's R0.5 at the hole's floor, shot 2020 N, tension | 223 MPa (von Mises 204) | 338 (25 000) | 0.66 | simulated, one density | `clamp_fe.json` |
| Bore wall free of the axle, shot | 165 MPa (study 155) | 338 | 0.49 | same | same |
| Same round, dry fire 4750 N, away from the pressed patch | 304 MPa, no plastic strain (tension 370) | 460 | 0.66 | simulated, one density | same |
| Under the edge of the pressed patch, 0.2 mm inside, dry fire | 485 MPa, compression, 0.17 % strain | 460 | 1.05: part of the accepted dent | same | same |
| Pressed patch at the hole's end, dry fire | 603 MPa, 2.7 % strain | 460 | 1.31: accepted dent (study: 566, 2.2 %) | same | same |

## Sketches, edit tests, patches
Full tables: `TABLES.md` (12 files). Edited or new sketches in short:

| Part | Sketch quality | Edit test | Patches of mine |
|---|---|---|---|
| LimbClamp | editable yes; agent standard no (his 3 first sketches keep default names; mine yes) | Axle_Y, Drift_D, Edge_W ok | none |
| Middle plate, block magnet, safety bolt | editable yes, agent standard yes | Slot_H, Slot_Depth, Magnet_L, Slot_W_H ok | none (7 "yes" rows are older) |
| Outer plate | mine yes; 8 of his 14 not | Mouth_R ok | none (8 "yes" rows are older) |
| 3x33, 5x33, 6X25, new 3x31.4 | editable yes; default names kept from his dowel | Head_R, Head_To_Clip, Axle_L ok | none |
| PlateArm | his Sketch1 no (6 odd values, 18 default names) | Hub_D, Mouth_R change and come back, 0 errors; marked "no" because his Sketch3 and Sketch7 are not fully defined, before too | none |
| PlateMidarmV2 | TriggerPocketSketch no (1 odd value, 6 default names) | NotchTip_R, ScallopFoot_R same, his Sketch3 and Sketch11 | none (1 "yes" row is older) |
| TriggerLeft | his Sketch1 (46 odd values) and Sketch5 no | Tip_R, Tip_X, LowerScrew_dX ok; `BackArc_X` is a held place: +0.06 on the copy did nothing and did not come back, so leave it | none |

## Decisions
- 2026-12-28 Decided: hinge hole blind from the arm's inner face; alternative a through hole with a plug; why: one operation, one feature.
- 2026-12-28 Decided: R2 kept where the R5.7 hub meets the arm; no sharp inside corner.
- 2026-12-28 Decided: PX2 and A. Slider saved once after a rebuild; why: the new magnet showed 130 mm away until the first rebuild.
- 2026-12-28 Decided: MirrorA. Cam mirrored about its centre of mass; why: its lower clamp stood 0.23 mm off the axle.
- 2026-12-28 Decided: ExtLimbClamp and LimbClampSpacer files stay in Components, out of the bow; why: his old test assembly opens them. The strip and five unused mirror files went to the archive.
- 2026-12-28 Decided: axle drawn 26.2, dimension's note and sheets say cut to 26.3 to 26.4 (AXLE-PLAY's audit).
- 2026-12-28 Decided: strength rows left for CAD-RESYNC-BOW; alternative now, with tests edited by hand; why: tests pin them to the twin's mesh of 27 December. The axle row stays 3 % on the safe side until then.
- 2026-12-28 Decided: P16 (5 x 35 dowels) stays on the list until the limb posts are settled; riser and post lines belong to POSTS-SCREWS-CAD.
- 2026-12-28 Decided: TriggerLeft's back arc got its own place after the first save; why: the tip could not be changed without breaking the sketch.
- 2026-12-28 Decided: R0.5 stays; alternative R0.8 or R1.0; why: the round is at u 0.66; what yields is the axle's own dent, and a bigger round would shorten the axle's bed.

## Next steps
Until 22:20 SolidWorks is lent to HANDLE-EASY-CAD (copies only); this task's auditor goes first: tell w3-35.
For CAD-RESYNC-BOW, when the new mesh is in:
- `px2_twin/effort/rows.json` `axle_pin_limbs`: 1652 MPa at 4535 N, u 0.52 of 3150 (`docs/axle_play/results.json`, opened pocket, 26.3 axle), today 1696. Tests that pin it: `test_effort.py` (0.56 in the dry fire, design table).
- `limbclamp_cap_mouth` and `_fatigue` go, in `geometry.json` too; a clamp row takes their place. Tests: `px2_twin/web/3d/test_twin_honest.py`, `tests/test_fe_knob.py`.
- `rows_hand.json` (3 places) and `rows.json` name the lever pivot `3x33 Dowel`: it is `3x31.4 Dowel` now, and `3x33 Dowel` is the front carriage pin.
- Prices to read: P55 to P58 in `docs/procurement/SHOPPING_LIST.md`; nothing bought. `make_xlsx.py` not run.
