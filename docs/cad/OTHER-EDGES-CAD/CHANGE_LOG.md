# OTHER-EDGES-CAD change log, 2026-12-28

Backup, made before the first edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-28_OTHER-EDGES-CAD_run2.zip` (tested; all 261 files equal to his before the edit).
Rehearsed on a copy (`C:/PX2work/sw_jobs/OTHER-EDGES-CAD/copy`), then run once on his files with `batch.py`. Every size before and after: `real_runs.jsonl`. Hashes: `data/cad_snapshots/2026-12-28_OTHER-EDGES-CAD.json`.
5 files changed, 256 keep their SHA-256. No assembly was saved: opened and rebuilt, none of their parts moves.

| Part | Change | Script | Volume mm3, old -> new | Largest distance to the solved STEP |
|---|---|---|---|---|
| PlateSliderV3 | `Sketch1`: a sketch round on each end of the short front flat, `Chin_Up_R` and `Chin_Low_R` 3.0. The sizes D27 to D29 stay, on the sharp corners | `plate_edit.py` | 959.966 -> 959.569 | 0.002 mm |
| PlateSliderV3_M | follows | - | 915.382 -> 914.986 | 0.002 mm |
| FrontSpacer | `StowNotch`: D1 1.1 -> 2.5, now `Notch_R`; the 7 other sizes only get names and reasons | `spacer_edit.py` | 455.030 -> 455.401 | 0.000 mm |
| TriggerLeft | `Sketch1`: `WebCorner_R` 3.0 in place of the R1.05 and its R0.1; two 0.5 x 45 bevels behind | `trigger_edit.py` | 3346.922 -> 3358.231 | 0.014 mm |
| TriggerRight | follows | - | 3236.178 -> 3247.487 | 0.014 mm |

Distances: `compare.py`, `compare.json` (surface points both ways). On the trigger halves the STEPs are older than two edits of the same day, so two places are left out:
everything above y 31.5 (tip, lower M3 screw, BOW-EDITS-CAD) and the release block's pin hole (1.0 -> 1.1, SMALL-EDITS-CAD). This task moved no sketch point there.
The boolean list for TriggerRight in `compare.json` has one false entry (3242 mm3, the whole part: the cut failed on it); the distances do not use it.

## Visible edges, old -> new
Plate's front corner: two points -> two rounds. Spacer's notch: tight -> rounder. Trigger: small step under the web -> smooth corner; sharp back edge -> two bevels, bare between them. No other visible edge changed.

## Trees
PlateSliderV3 (27 entries), PlateSliderV3_M and FrontSpacer (13): the same before and after. TriggerRight: only the two inherited sketches more.
TriggerLeft before: Sketch1, Boss-Extrude1, Chamfer1, Sketch5, Tap Drill for M3 Tap1, Sketch9, Recess floor plane, RecessSketch, Block recess, DowelHoleSketch, Dowel hole, Cut-Extrude5, Fillet7, Chamfer4, VarFillet1, ChannelSketch, Spring channel, SafetyKeyholeSketch, Safety keyhole, SafetySlotSketch, Safety slot.
After: the same, with **Plane_BevelBack, Sketch_BevelBack, Bevel_Back, Plane_BevelBlade, Sketch_BevelBlade, Bevel_Blade** between Cut-Extrude5 and Fillet7.

## Why the bevels are not in Chamfer4, as the study asked
Tried on the copy, with the tangent option off. Both edges run smoothly into the next curve, and SolidWorks then extends the bevel straight on through the trigger: 22.6 mm3 gone instead of 1.8.
Its other chamfer types gave the same cut, or none. So each bevel is a 0.5 x 0.5 triangle swept along its own edge, ending square where the edge ends. That is the solved shape.
It is the same cutter and the same pass as Chamfer4, no operation more. They stand before Fillet7 because that round splits the blade's edge and lifts its end by 0.07.

## Sizes that hung on the old corner
D51, D52 and D56 (0.027, 0.0005 and 0.054) went with the old arcs. The web's lower edge is now level at `Web_Y` 17.0 and ends at `Web_X` 7.45 (it was 16.995 to 17.011, end 7.438).
D61 held a point at the trigger's lower end from the front corner; that point now has its own size, `LowerArcEnd_X` 19.139, same place. `FrontArcLow_X` is gone: the corner's tangency gives it.
Every other point of the outline is where it was.

## Sketch quality, edit tests, patches
| Sketch | Editable | Agent standard | Edit test (all came back, 0 errors) |
|---|---|---|---|
| PlateSliderV3 `Sketch1` | no: his, 11 odd values, 36 default names, as before | no | Chin_Up_R 3 -> 2.5, Chin_Low_R 3 -> 3.5 |
| FrontSpacer `StowNotch` | yes (7 odd values, all explained) | no: placed by coordinates, as before | Notch_R 2.5 -> 2.0 |
| TriggerLeft `Sketch1` | no: his, 42 odd values, 67 default names | no | WebCorner_R 3 -> 2.5, Web_Y 17 -> 17.2 |
| TriggerLeft `Sketch_BevelBack`, `Sketch_BevelBlade` | yes | yes | BevelBack_W, BevelBlade_W 0.5 -> 0.4 |

`patch_audit`: no row is this task's. PlateSliderV3 has 1 older "yes" row (`Cut-Extrude3`) and 6 "look"; FrontSpacer and TriggerLeft 1 "look" each, older.
`flat_mill_check`, lying flat: PlateSliderV3 1 fail before and after, FrontSpacer and TriggerLeft 0.
`inventory_diff`: only the replaced rounds (FrontSpacer R1.1; TriggerLeft R1.05 and R0.1).

## Warnings
PlateSliderV3 and FrontSpacer show an "Equations" warning when opened, gone at the first rebuild; it was there before the edit (linked equations). In PX2's Load configuration `A. Slider-1` says "needs a rebuild", also as before.
