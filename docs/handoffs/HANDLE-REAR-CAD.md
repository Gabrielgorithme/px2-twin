# HANDLE-REAR-CAD: the handle's closed rear and the soft strip are in his CAD

## Result (session 3, 2027-01-01)
Status: ready.
- **The bow piece opens normally.** In the restarted SolidWorks a fresh copy of the saved `HandleBowPiece`, by itself, in a window, opened in 2.3 s, 0 errors; the file saved today, again on a fresh copy, in 1.2 s. The 15:45 hang did not come back; its cause is not known. Both opens used `OpenDoc6`, the ordinary open; `ActivateDoc3`, the call that hung, was not tried again.
- **The audit's point is fixed.** Nine equations tie the end outlines and the ears to the plate's own sizes. On a copy `Plate_T`, `PlateTop_Z` and `Half_W` take +/-0.1 with 0 errors and return to 16 295.129 mm3 (16 295.140 saved).
- All 83 sizes of 0.2 to 60 mm, +/-0.1 on the saved copy: only the two `MidRim_C` sizes give an error, as before this task.
- Same script run once on his file, saved with 0 errors. Shape unchanged: same volume, old and new STEP equal face by face (147). `A. Handles` and `PX2` rebuild with 0 errors, not saved.
- When editing: `Half_W@Boss_Plate` now drives the plate's middle and the ears together; the nine driven sizes can't be typed by hand.
- Rest as session 1 left it: grip halves, side woods, strip `HandleSeal`, `A. Handles`, `PX2`, one clamp's colour, saved with 0 errors. His upper woods stay (redraw not accepted). Strip unproven: print and try one before drilling or cutting.

Look first at: `docs/cad/HANDLE-REAR-CAD/CHANGE_LOG.md` ("Bow piece tied"), `docs/cards/HANDLE-REAR-CAD_before_after.png`.

## Numbers
All simulated geometry, unless said.
| Quantity | Value | Limit / target | Source file |
|---|---|---|---|
| Fold: strip to handle sides, upper woods, middle | gap 0.024 mm or more | no clash | `docs/cad/HANDLE-REAR-CAD/fold.json` |
| Strip on the middle plate | 0.055 and 0.023 mm3 | squeeze only | same |
| Strip's pegs in the halves | 1.45 and 1.21 mm3 | press fit, 2.1 in 2.0 | same meshes, closed position |
| Halves on HandleMiddle | 1.2 mm3, 0.02 deep (0.90 before) | contact face | `fold.json` |
| Bow piece: short link folded / links / plates | 0.007 (its stop) / 0.2 / 0.33 mm | as before | same |
| Key's slot, each long side | one flat face, lip to new metal; no step found | no step | `flanks.json` |
| Side wood to upper wood across the 0.47 seam | 0.3 in front to 1.5 mm at the rear (x -280 to -292), mostly the skin's slope; same as before the edit to 0.01 | told, not closed | `seam_step.json` |
| Strip, thinnest / narrowest link | 0.30 / 1.5 mm; 0.44 g | unproven | `seal_shape.py` |
| PX2 and A. Handles, other parts | 0.0 mm moved; loose arm parts creep up to 0.0065 on any rebuild, his old file too | 0 | read from the CAD |
| Tensioner's configuration | `Default` before and after | `Default` | read from the CAD |
| Strength | not solved again: HANDLE-REAR-LOOK's u 0.71 (halves) and 0.70 (bow piece) are for the target shape | 0.85 | `docs/handoffs/HANDLE-REAR-LOOK.md` |

### Limb clamps (the odd one: lower right, `SDSliderTest/MirrorLimbClamp1`)
| Clamp | Old: colour, appearance | New |
|---|---|---|
| LimbClamp-1, LimbClamp-2, MirrorLimbClamp-1 | 0.867 / 0.91 / 1.0, satin aluminium | same, untouched |
| MirrorLimbClamp1-3 | grey 0.894, none | 0.867 / 0.91 / 1.0, satin aluminium |

All four: 7075-T6 (SN), 15.848 g, before and after. Only that one file was saved for it.

### sketch_quality
| Part | Editable | Agent standard | Note |
|---|---|---|---|
| Bow piece, both grip halves | yes | yes | |
| Strip | yes | yes | 31 sketches, 217 dimensions, none odd without a reason |
| Side woods | yes | no | his own older surface and its copy, not touched |

### edit_test (on copies)
| Part: dimension | Old -> tried | mm3 | Result |
|---|---|---|---|
| Strip: `Peg_L`, `Crest_R`, `Edge_Y` | 2.5 -> 2.0, 40 -> 39.5, 22.1 -> 21.9 | -3.46, -1.02, -0.54 | pass |
| Left half: `PlateEdge_D`, `Under_Edge`, `Hole_D` | 2.1 -> 2.2, 1.4 -> 1.5, 2.0 -> 1.9 | +11.8, -0.15, +0.86 | pass |
| Right half: same three | same | +14.7, -0.15, +0.86 | pass |
| Side woods: `PlateEdge_D` (one size only) | 2.2 -> 2.3 | +1.05 | pass |
| Bow piece: `LowFoot_R`, `Foot_R` | 2.0 -> 1.8, 3.0 -> 2.8 | -3.95, -7.94 | pass |
| Bow piece: `TopStart_Y`, `LowRound_Z` | 19.4 -> 19.2, 2.3 -> 2.5 | -4.74, -0.12 | the tool says fail ("did not come back"); by hand it comes back to 0.011 mm3 or better, no error |
| Bow piece: `Plate_T`, `PlateTop_Z`, `Half_W@Boss_Plate` | each -0.1 / +0.1 | -39.1 / +39.1, -62.5 / +62.7, -123.1 / +122.9 | pass, 0 errors, back to 0.011 |
| Bow piece: all 83 sizes, `bow_sizes.py` | each +/-0.1 | | 12 follow an equation, 69 with 0 errors, 2 with an error (`MidRim_C`, `MidRim_C_OtherFace`, as before this task). The script prints 14 FAIL: 12 of them only touch its 0.05 mm3 return limit, one drift carried along |

### patch_audit
Strip: no "yes" row, five "look" (left/right twins or separate pieces). Halves: no row (2 and 1 comparisons failed in SolidWorks). Woods: two "look", his own. Bow piece, whole list read: seven "yes" rows, all from one cause, `Boss_Ears` of 28 December drawn apart from `Boss_Plate` (itself, `Fillet_NoseFoot`, `Fillet_EarFoot`, `Edge_C_Ears`, `Slot_C`, `MidRim_C`, `Pin_C`). Of these this task only made `Slot_C` again, without its low side. Three "look": `Cut_FrontLow`, `Cut_M6_HeadsOut`, `HeadFloor_R`. None of this task's new features (`Boss_Ends`, `Mirror_Ends`, `Edge_C_Plate`, `Fillet_LowFoot`) is listed. Not merged here: HANDLE-SKIN redraws the part.

## Decisions
- 01-01 Decided: R2 in the bow piece's low corner, both sides (Gabriel: "I think just a R2 fillet would be fine if no bolt head or moving part needs this surface"). 3 mm ball, reaching 14.3 mm down from the side.
- 01-01 Decided: bow piece's ends are one straight loft between two outlines, not a wider plate; why: the underside slopes.
- 01-01 Decided: strip hollow, one body, its print shape a second configuration driven by one size.
- 01-01 Decided: foremost of the four pockets of each side (x -286.0) stays empty, six snap pegs in eight pockets; the strip does not pass there, in the target neither.
- 01-01 Decided: no relief in the key's slot: the saved sides are flat. The milling note asks for one pass.
- 01-01 Decided: strip black with SolidWorks' "black soft touch plastic"; no material, TPU 98A is not in the library (density set by hand, 1220).
- 01-01 Found: the strip pockets' neck is 1.7 wide, narrower than the 2 mm cutter. The milling note says smaller cutter or file.
- 01-01 Decided: equations, not new relations, tie the bow piece's ends; why: no sketch or feature changes, so the shape can't.
- 01-01 Decided: opened in a window by `OpenDoc6` (`fast=False`); why: without a window SolidWorks refused every new equation (`Add2` gives -1, even for a plain number).
- SolidWorks traps of sessions 1 and 2: `docs/handoffs/_log/HANDLE-REAR-CAD.md`.

## Next steps
None for this task. Gabriel: print and try one strip (`docs/trigger_hw/bench_sheet.md`, section 10).
