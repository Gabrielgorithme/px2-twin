# HANDLE-REAR-CAD: the handle's closed rear and the soft strip are in his CAD

## Result (session 1, 2027-01-01)
Status: ready, with one open point (bow piece's plate thickness).
- Saved in his files, 0 errors, 0 warnings: bow piece (R2 corner included), both grip halves, both side woods, new printed strip `HandleSeal`, `A. Handles`, `PX2`, one limb clamp's colour. 262 files compared with the backup: 8 changed, 2 new, the rest identical.
- **Upper woods redrawn: not accepted** (Gabriel, 15:10). His own stay. The strip fits them.
- Fold, 47 positions: no new clash except the strip's own squeeze.
- **Not every spot is within 0.05 / 0.1 of the target.** The change log lists them: mostly intended, but the left half's wood joint (0.9 at one corner) and small areas up to 0.22 on the halves are plain differences.
- **Open: changing the bow piece's thickness now gives errors; before this task it didn't.** Nothing is wrong at today's 10.0.
- **The strip is unproven.** Thinnest 0.30. Print and try one before drilling or cutting.
- The block to buy for the bow piece grows to 50 x 45 x 40: the part is 47 wide, was 41.
- HANDLE-SKIN starts from `docs/cad/HANDLE-REAR-CAD/step/` (the five parts and the strip, from the saved files).

Look first at: `docs/cards/HANDLE-REAR-CAD_before_after.png`, `docs/cad/HANDLE-REAR-CAD/CHANGE_LOG.md`.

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
| **Bow piece: `Plate_T`** | 10.0 -> 9.9 or 10.1 | | **fail**, up to three errors |

### patch_audit
Strip: no "yes" row, five "look" (left/right twins or separate pieces). Halves: no row (2 and 1 comparisons failed in SolidWorks). Woods: two "look", his own. Bow piece: "yes" rows on `Boss_Ears` and the rounds on it, mostly features of 28 and 29 December; I read only the first part of its list.

## Decisions
- 01-01 Decided: R2 in the bow piece's low corner, both sides (Gabriel: "I think just a R2 fillet would be fine if no bolt head or moving part needs this surface"). 3 mm ball, reaching 14.3 mm down from the side.
- 01-01 Decided: bow piece's ends are one straight loft between two outlines, not a wider plate; why: the underside slopes.
- 01-01 Decided: strip hollow, one body, its print shape a second configuration driven by one size.
- 01-01 Decided: foremost of the four pockets of each side (x -286.0) stays empty, six snap pegs in eight pockets; the strip does not pass there, in the target neither.
- 01-01 Decided: no relief in the key's slot: the saved sides are flat. The milling note asks for one pass.
- 01-01 Decided: strip black with SolidWorks' "black soft touch plastic"; no material, TPU 98A is not in the library (density set by hand, 1220).
- 01-01 Found: the strip pockets' neck is 1.7 wide, narrower than the 2 mm cutter. The milling note says smaller cutter or file.
- Trained tools: not used.
- They were not needed: the edits are scripts replayed from the copies.
- So nothing was learned about them here.
- SW crash: 14:38, `IBody2.GetTessellation` on a copy. Use STEP and mesh outside. SW loop: about 15:32, next section.

## Next steps
1. **Bow piece's `Plate_T`.** Cause as read: `Plate_T@Plane_EndBack` is its own 10.0, not tied to `Plate_T@Sketch_Plate`. Tried on the copy, in one inline script: the equations `"Plate_T@Plane_EndBack" = "Plate_T@Sketch_Plate"` and `"Low_Z@Sketch_EndBack" = "Low_Z@Sketch_EndFace" + 0.2 * "Plate_T@Sketch_Plate"` with `IEquationMgr.Add2(-1, e, True)`, then a forced rebuild. SolidWorks looped for over 8 minutes (job 113) before the copy was saved, so the fix is not proven. Try one equation at a time on a fresh copy, or draw `Plane_EndBack` on the plate's own back face.
2. Gabriel: print and try one strip (`docs/trigger_hw/bench_sheet.md`, section 10).
