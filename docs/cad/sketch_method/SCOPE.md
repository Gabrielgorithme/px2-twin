# Scope: what the CAD agents created or edited

Evidence sources: `Handoff_2026-11-29\CAD_CHANGES_2026-11-29.md` (noted H29), feature creation dates
(2026-11-29/30), run 2 queue `C:\PX2work\main\run2\QUEUE.json` (tasks CAD-A to CAD-E). "Inferred" = no log
line, deduced from the name style or date. Counts are from the saved files. "Tool result" is on a copy.

## A. Agent-made or agent-touched sketches that are under-defined

| Part | Sketch | Segments | Dims | Agent task | Evidence | Tool result / note |
|---|---|---|---|---|---|---|
| SliderBody_SlotMaster | Slots | 11 | 0 | slot master (H29) | made by agent | defined: 16 rel + 11 dims |
| SliderBody_SlotMaster | FrontOutline | 9 | 0 | H29 | made by agent | defined: 12 + 10 |
| SliderBody_SlotMaster | PinPaths | 3 | 0 | H29 | made by agent | defined: 4 + 7 |
| SliderBody_SlotMaster | FrontBolts | 2 | 0 | H29 | made by agent | defined: 0 + 6 |
| SliderBody_SlotMaster | FrontBlock | 8 | 0 | H29 | made by agent | defined: 9 + 10 |
| SliderBody_SlotMaster | MidRearRelief | 4 | 0 | H29 | made by agent | defined: 4 + 4 |
| SliderBody_SlotMaster | SlotsMidOnly | 10 (2 splines) | 0 | H29 | made by agent | **needs spline redraw** (18 arcs at 0.01 mm) |
| SliderBody_SlotMaster | MidPocket | 1 closed spline | 0 | H29 | made by agent | **needs spline redraw** (3 lines + 22 arcs at 0.05 mm) or a hand redraw |
| PlateSliderV3 | Sketch_FrontPinArm | 5 | 0 | CAD-C carriage pin | made by agent | defined: 2 + 8, non-round values |
| PlateSliderV3 | Sketch_FrontPinBar | 6 | 0 | CAD-C | made by agent | **unused: delete**, don't dimension |
| PlateArm | Sketch_StowClearance | 7 | 0 | stow clearance cut | inferred (name style, date) | defined: 7 + 10, all non-round |
| PlateArm | Sketch1 | 14 | 12 | D6 85 to 86.4 | value edited by agent (H29) | defined: 2 + 7 |
| PlateMidarmV2 | Sketch1 | 19 | 13 | D14 to 125.4 | value edited by agent | defined: 0 + 3 |
| SliderBody_MidPlateV2 | Sketch1 | 7 | 9 | slot loops removed | edited by agent (H29) | defined: 2 + 9; one free construction line, "delete?" |
| SliderBody_OutPlateV2 | Sketch1 | 7 | 9 | slot loops removed | edited by agent (H29) | defined: 0 + 8 |
| SliderBody_MidPlateV2 | Sketch3, Sketch7 | 2, 2 | 2, 5 | dangling relations deleted | edited by agent | **unused: delete** |
| SliderBody_OutPlateV2 | Sketch9 | 4 | 1 | dangling relations deleted | edited by agent | **unused: delete** |
| NutV2 | Sketch1 | 30 | 12 | CAD-D, its Boss-Extrude1 edited | feature edited, sketch itself probably not | defined: 0 + 3, non-round: ask |
| IgliCoating | LinerRear | 4 | 0 | rebuilt from master | inferred | defined: 5 + 3 |
| IgliCoating | Sketch1 | 27 | 45 | rebuilt from master | inferred | **unused: delete** |

## B. Patch features on agent-touched parts

| Part | Feature | What it patches | Could fold into | Verdict |
|---|---|---|---|---|
| SliderBody_MidPlateV2 | Insert Part (SlotMaster) + Cut-Slots, Cut-SlotsMidOnly | replaces the slot loops removed from Sketch1 | stays: this is the master-model design, not a patch | keep |
| SliderBody_MidPlateV2 | Boss-FrontOutline | adds the front shape after the base extrude | Sketch1 (base profile), taking FrontOutline from the master | risky: changes the base body faces, A. Slider mates sit on this part |
| SliderBody_MidPlateV2 | Cut-MidPocket | pocket from the master's spline sketch | stays a separate cut (real pocket operation); redraw the sketch | keep, redraw sketch |
| SliderBody_MidPlateV2 | Cut-FrontBolts | 2 holes | stays (drilling is its own operation) | keep |
| SliderBody_MidPlateV2 | Cut-MidRearRelief | relief at the rear of the mid plate | Sketch1 profile | **risky**: its face carries A. Slider mates Coincident35, Distance3, Distance4 |
| SliderBody_OutPlateV2 | Boss-FrontOutline | same as MidPlateV2 | Sketch1 | risky, same reason |
| SliderBody_OutPlateV2 | Cut-Slots, Cut-FrontBolts | as MidPlateV2 | stay | keep |
| SliderBody_OutPlateV2 | PinPathsLocal (sketch) | local copy of the pin paths for the path mates | must stay local (a path mate refuses an inserted master sketch) | keep; rear line is 1.000 mm too long: fix the line, **risky** (path mates + RearPin_TravelLimit) |
| PlateSliderV3 | Boss-FrontPinArm (Sketch_FrontPinArm) | adds the front pin arm to the plate | Sketch1 (plate profile) | safe to fold if Gabriel sees the arm as part of the plate outline; children PlateSliderV3_M and SliderSpacer must be rechecked |
| PlateSliderV3 | Sketch_FrontPinBar | nothing (no feature) | – | safe: delete |
| PlateArm | Cut-StowClearance (Sketch_StowClearance) | clearance notch cut into the arm profile | Sketch1 (arm profile) | safe to fold geometrically, but children PlateArm_ M and ArmSpacer depend on PlateArm faces: recheck both |
| PlateMidarmV2 | Cut-Extrude8 (Sketch15) | extra cut, inferred agent | Sketch1 | unclear, ask Gabriel |
| BoltGuide | Fillet3, Fillet4 suppressed | fillets that failed after an edit | fix the fillets or delete them | unclear, ask Gabriel |

## C. Unclear, ask Gabriel

- BoltGuide Sketch2 (14 segments, 10 dims): no evidence who last edited it. The tool defines it with 15
  relations + 1 dim; those relations need his eye.
- PlateArm_ M Sketch1 (2 segments, 2 dims): undetermined.
- PlateMidarmV2 Sketch15 / Cut-Extrude8: agent-made only by inference.
- PlateArm Sketch_StowClearance, IgliCoating Sketch1 / LinerRear: agent-made only by inference.
- SliderBody_OutPlateV2 PinPathsLocal: looks unused from the part, is used by assembly mates. Keep.
- Other unused sketches on agent-touched parts that Gabriel drew: PlateMidarmV2 Sketch3, 11, 13;
  MidPlateV2 Sketch6, 14, 15, 16; OutPlateV2 Sketch3, 6; PlateArm Sketch7, 8, 9; PlateArm_ M Sketch6, 7;
  Sear Sketch3. His rule says delete, but they are his: confirm the list once.
- Spline tolerance for SlotsMidOnly and MidPocket, and whether MidPocket is redrawn by hand.
- Non-round agent values (11.250004 radius, 0.4167 um offset): round and snap, or keep as is.

## D. Out of scope (Gabriel's own sketches, no agent evidence)

BoltSpring, HandleStock and the four handles, LeftCam, PlateArm Sketch3/7, PlateMidarmV2 Sketch2/6,
PlateSliderV3 Sketch1/7, RiserClamp, RiserStock, Sear, SliderBody_MidPlate2, MidPlateV2 Sketch18, OutPlateV2
Sketch7, Tensioner, TriggerLeft. The tool was run on copies of these as a test only (all reach fully defined
except the spline sketches: BoltSpring Sketch3, HandleSwivel Sketch4/5, RiserClamp Sketch1, Tensioner Sketch11).
