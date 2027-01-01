# HANDLE-SKIN-CAD: the handle's clean skin is in his CAD

## Result (session 1, 2027-01-01)
Status: ready. All numbers simulated geometry.
- **One clean skin now cuts both upper woods, the metal strip and the bow piece's ends.** Six files saved, 0 errors, 0 warnings: `HandleStock`, `HandleLeft`, `HandleRight`, `HandleCheekLeft`, `HandleCheekRight`, `HandleBowPiece`. 264 files compared with the tested backup: nothing else changed, `NutV2` the same.
- Woods within 0.044 mm of their target (limit 0.1), metal strip within 0.035 (limit 0.05).
- **Not met everywhere on the bow piece:** its skin is within 0.05 but for 11 of 2 280 spots on the bevel's edge (0.12 at most). Its bevel is up to 0.15 off and the rear end of its foot round up to 0.45 (0.53 from the target's side). Same sizes, 1.0 and R2; the two programs lay them differently.
- Stripes run on without a wave across wood, strip and bow piece. In SolidWorks' own stripes a few jags stay; they come from its display, the exact surface is clean.
- `A. Handles` at five angles from down to folded, and `PX2` in both configurations: 0 messages, no part moved, tensioner `Default`. Fold in 47 positions: no pair of 105 differs from the approved shape.
- **Editable:** everything round the skin. **Not by a size:** the skin itself, a fixed body (`Skin_Tool`). `Half_W@Boss_Plate` can go up but no longer down by 0.1.
- SolidWorks crashed once at 17:09, only copies were open.

Auditor first: `docs/cad/HANDLE-SKIN-CAD/CHANGE_LOG.md`, `compare.json`, `docs/cards/HANDLE-SKIN-CAD_before_after.png`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Woods to target, both ways | 0.041 and 0.044 left, 0.040 and 0.038 right, mm | 0.1 | met | simulated | `docs/cad/HANDLE-SKIN-CAD/compare.json` |
| Metal strip, drawn to target | 0.035 left, 0.033 right | 0.05 | met | simulated | same |
| Metal strip, target to drawn | up to 1.17, only on two faces without thickness in the target file | 0.05 | not a difference of the solids: same volume | simulated | same |
| Bow piece, whole | 2.5 % of spots over 0.05 (4.6 % from the target's side) | 0.05 | **not met at bevel and foot round** | simulated | same |
| Kink, metal to wood / bow piece to wood | 0.02 / 0.14 deg most | 0.1 deg | met / over at the worst spot, mean 0.04 | simulated | `docs/cad/HANDLE-SKIN-CAD/check.json` |
| Kink, bow piece to metal | 0.04 middle value, 12.4 at the foot round (meant; 10.5 before) | 0.1 deg | met but there | simulated | same |
| Slope reversals along the handle | 1, top line 2 (3 to 7 before) | 1 | | simulated | same |
| Least wood over the metal's corner | 1.40 mm | 1.33 before | +0.07 | simulated | same |
| Bow piece to short link, folded | 0.0025 in SolidWorks, 0.007 on the meshes (its stop) | no clash | as before | simulated | `docs/cad/HANDLE-SKIN-CAD/fold.json` |
| Bow piece to links / to woods | 0.2 / 0.116 mm | no clash | as before | simulated | same; read from the CAD |
| Strength | not solved again. Strip 53 mm3 less a side (u 0.25 before, by hand), bow piece 11 mm3 more (u 0.70 before) | 0.85 | | simulated, older shape | `docs/mfg/CUT_GATE.md` |

Edges that look different: the crease on the wood is one line instead of a wavy one, the wood/metal seam is a clean curve, the lower edge of the metal strip and of the bow piece's ends too.

### sketch_quality (on the copies; the same scripts ran on his files)
| Part | Editable | Agent standard | Note |
|---|---|---|---|
| Upper woods, bow piece | yes | yes | |
| HandleStock | yes | no | older: default names in `Fillet_TopRound`; `Cut_Roll` now takes only 0.455 mm3 and stays, as planned. New sketch `Sketch_StepRound`: yes, yes |
| HandleLeft, HandleRight | not edited | | rebuilt from HandleStock |

### edit_test (on copies)
| Part | Sizes | Result |
|---|---|---|
| Upper wood | `Step_T`, `Cove_R`, `Rear_X` | pass |
| HandleStock | `StepEdge_R`, `StepRound_Y` | pass |
| HandleStock | `StepRound_L` | tool says fail: the round ends in air, so no volume changes; no error |
| Bow piece | `Plate_T`, `PlateTop_Z` +/-0.1 | 0 errors; `Plate_T` +0.1 adds 46.5 mm3, -0.1 takes 38.5: the bevel runs longer at the top round |
| Bow piece | `Half_W@Boss_Plate` | +0.1: 0 errors. **-0.1: `Fillet_LowFoot` fails at 9.1, works at 9.15** |
| Bow piece | `Half_W@Sketch_EndFace` | +0.1: the bevel fails; 23.55 belongs to the skin |
| Bow piece | `TopStart_Y`, `LowFoot_R` | 0 errors; tool says "did not come back", by hand back to 0.038 mm3 |

### patch_audit (on copies)
None of this task's features has a "yes" row. Left wood: no row (the right is its mirror, not run again). HandleStock: three "look", older (`Cut_Roll`, `Cut_PocketLow`, `Fillet_PocketStep`), one comparison failed. Bow piece: seven "yes", all from the older `Boss_Ears`, as HANDLE-REAR-CAD reported; three "look".

## Decisions
- 2027-01-01 Decided: the skin is a fixed cutting body (way A); alternatives: a sheet, or lines drawn in SolidWorks; why: exact, and drawn lines would put splines with odd heights in his sketches.
- 2027-01-01 Decided: the wood's inside corner R2.7 comes from cutting the step in two parts, not from a fill; why: a fill on a cut is a patch.
- 2027-01-01 Decided: the bow piece's tool carries a 2 mm strip of its flat side; why: without it a sliver stays and no bevel passes.
- 2027-01-01 Decided: bevel and foot round keep their named sizes and are not bent to the target's shape; why: sizes he can change are worth more than 0.45 mm in one corner by the ear.
- 2027-01-01 Decided: `Half_W@Boss_Plate` keeps its lost -0.1 and is named; why: the plate's middle width is set by the ears, and the round fails only there.

## Next steps
None for this task. The twin still shows the old skin until the next CAD resync.
