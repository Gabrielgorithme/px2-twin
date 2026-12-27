# LEVER-MAGNET: strip, two equal magnets and a shallower bar pocket go in; scripts ready for SMALL-EDITS-CAD

## Result (session 2, 2026-12-27)
Status: ready. **Rework: the strip's edge breaks go from 0.7 x 0.7 to 1.2 x 0.8**, because the old corners met the pocket's round ends. Now 0.05 mm free all round where `asm_edit.py` places it, and nothing cuts when it lies on the pocket's lower wall (`strip_fit.py`). Its check is unchanged and passes on these solids. No SolidWorks was opened (split of 12-27 19:00). **The scripts have never run.** `plate_edit.py`, `bar_edit.py` and `asm_edit.py` pass the static check of `tools/cad_rehearse.py`; `new_parts.py` makes files, so that check doesn't apply to it.
- **Goes in:** steel strip in one shallow pocket per middle plate, a 6 x 2 magnet under it, the same magnet in the hand bar, whose pocket gets 2.2 deep instead of 2.8 (Gabriel said yes to 3.1 with a 3 mm magnet: same use, 1.26 mm over the screw hole instead of 0.36).
- **Magnets at the lever's real stop: 0.60 mm apart, 0.20 with every error added** (computed). The bar's own metal comes closer to the body's magnet, 0.40 and 0.15: the work ahead had missed that, so the strip's pocket starts 0.1 higher than it proposed.
- **Plates:** dry fire unchanged, u 0.84 to 0.85. Lever landing: the pocket never is the plate's worst spot (at most 63 % of it), but the slot edge above it goes up 5 % in one of the two bounds.
- **Not shown to pass: the landing itself, today's plates included.** LEVER-LAND owns it. It must solve the plate **with** this pocket (`docs/cad/LEVER-MAGNET/shape.py`), and any pad or moved touch changes the gaps above.
- Hold folded: 2.0 to 2.7 N with real N52, 3.6 g of shaking or more (hand calculation).
- The files on disk are the ones designed on: plate 3ff41b6cce14, mirror 54cc4519f132, ArmSpacer 603f79a9a2ad (SHA-256 read 12-27 22:00).

Auditor first: `landing.json`, `room.json`, then the place arithmetic in `asm_edit.py`. Picture: `docs/cad/LEVER-MAGNET/old_new.png`.

## Shape
| Part | Feature | Old | New |
|---|---|---|---|
| `SliderBody_MidPlateV2` (mirror follows) | `Sketch_LugPockets`, cut `Cut-LugPockets` 1.1 deep | two pockets | third outline: slot with round ends 5.0 x 2.1, part x -4.5 to -2.4, y 222.8 to 227.8 (frame B x -13.09 to -8.09, z 2.4 to 4.5). Volume 12641.65 to 12631.14 |
| `ArmSpacer` | the cut on `Sketch8` (the script finds it) | 2.8 deep | 2.2. Volume 1096.79 to 1114.91 |
| new `Components/MagnetStrip` | | | 9.0 x 4.8 x 2.0 plain steel, the four long edges broken 1.2 along the 4.8 by 0.8 up the 2.0 (needed: the pocket's ends are round). Volume 69.12 |
| new `Fasteners/Magnet 6x2 N52`, two | | | A. Slider: under the strip. A. Arm: on the bar pocket's floor |

## Numbers
Files in `docs/cad/LEVER-MAGNET/`. 7075-T6: yield 460, fatigue 338 MPa; target u 0.85.

| Quantity | Old | New | Limit | Label | File |
|---|---|---|---|---|---|
| Dry fire, web, per 100 N, front / middle case | 489.0 / 426.6 MPa | 489.3 / 426.6 | u stays 0.84 to 0.85, worst of 30 1.02 | simulated, one density, on a slightly bigger pocket (note 1) | keys f26964e6a639ccca, bda6af5f20d75787; old f727f89bc52de9b4, 17444b53050de90f |
| Dry fire at the pocket, per 100 N | 0.02 MPa | 0.02 | | same | same |
| Cocking, near the pocket | 15 MPa | not solved; 60 at most if it rose 4 times, u 0.18 on fatigue | 338 | old simulated, new estimated | `scratch/ahead/LEVER-MAGNET/AHEAD.md` |
| Shot | loads the guide's strip like the dry fire, lower | same | | reasoned | |
| Landing, force kept in front, per 1000 N: slot's bottom end | 776 MPa | 795 (mesh noise) | see note 2 | simulated, two densities | `landing.json` |
| same: slot edge above the pocket / pocket | 328 / 173 | **345** / 177 | | same | same |
| Landing, all force rearwards, per 1000 N: rear slot's end | 267 MPa | 271 | | simulated, two densities | same |
| same: slot edge above the pocket / pocket | 235 / 95 | 220 / 166 | | same | same |
| Metal from the pocket to the curved slot / rear slot | - | 1.08 / 1.19 mm | 1.0 (spec 1.05) | computed on CAD solids | `shape.json` |
| Strip to each plate's pocket, centred as drawn / on the lower wall | old breaks 0.7 x 0.7: 0.019 / cuts in 0.0125 mm3 | 0.05 / touches, cuts 0 | script asks 0.03 to 0.11 | computed on CAD solids | `strip_fit.json` |
| Metal over the bar's front screw hole | 0.66 mm | 1.26 | 0.8 asked | same | same |
| Magnets apart, folded / at the stop / with every error | - | 2.34 / 0.60 / 0.20 mm | over 0 | computed, rigid | `room.json` |
| Bar's metal to the body's magnet at the stop / with every error | - | 0.40 / 0.15 mm | over 0 | same | same |
| Plates' and lever's squash at the kick (comes off the two lines above) | - | 0.05 to 0.11 mm | | simulated, reduced model | `scratch/ahead/LEVER-MAGNET/impact.py` |
| Strip to the nearest moving part: rear pads / closer's pads / mid arm / carriage plates | - | 0.98 / 1.15 / 1.65 / 3.6 mm, whole stroke, all at the folded end | 0.2 (guideline) | simulated, rigid | `room.json` (note 3) |
| Body's magnet to the same | - | 2.5 or more; bar 2.15 folded | 0.2 | same | same |
| Pull folded, N52 / N45 / sold as N52 but N35 | 0 | 2.0-2.7 / 1.7-2.3 / 1.4-1.9 N | 0.54 N per g of shaking | hand calculation | `pull.json` |
| Same with 0.05 play at the carriage pin, N52 | - | 1.5 to 4.0 N | | hand calculation | same |

Note 1: solved in the work ahead on a pocket 2.2 high; the final one is 2.1 high. Keys and fields re-read here. The place carries nothing in that load.
Note 2: force on one plate at the kick (1.0 to 1.7 J) 1.7 to 2.2 kN, with a contact stiffness of 60 kN/mm assumed; 200 kN/mm gives 3.0 to 3.8 kN. So no u is claimed for the landing. In each bound the pocket reads less than the plate's worst spot, so it passes when that spot does. **If LEVER-LAND cures the slot's bottom end, the slot edge above the pocket is next in line.** Full-draw release (12 J): damage with or without pockets, already accepted (never let go of the lever).
Note 3: mesh set `px2_2026-12-27` of CAD-RESYNC-MOUNT (plates and pads as saved now), not on main yet. LEVER-RING changes the arms at the crank and the lever's side play, not the lever's top edge or this place.

## Decisions
- 2026-12-27 Decided: two 6 x 2 magnets and a 2.2 pocket (the work ahead's pick) instead of 6 x 3 and 3.1; `PlateArm` stays untouched.
- 2026-12-27 Decided: pocket 2.1 high from z 2.4 instead of 2.2 from z 2.3, and 0.09 further back: 0.1 more room at the stop, more even walls. The top edge stays, the wall to the slot sets it.
- 2026-12-27 Decided: breaks 1.2 x 0.8. 1.0 x 45 deg would leave the 2.0 thick strip with knife ends; 1.0 x 0.7 fits too, but only just clears the round ends. With 1.2 x 0.8 a break filed 0.1 short still fits (computed). The pocket stays, so the plates' solves stand. The strip's flat under the magnet is 2.4 wide instead of 3.4; the low pull figures count no help from the strip, so they stand.
- 2026-12-27 Decided: same depth, sketch and cut as the guide's pockets. No new feature.
- 2026-12-27 Decided: strip and upper magnet held by plane mates to the plate, not Lock mates (PX2 moved lock-mated parts, CAD-D5).

## Next steps (for SMALL-EDITS-CAD)
1. After LEVER-RING. Copies first, then the real files, one at a time: `plate_edit.py`, `bar_edit.py` (both through `tools/cad_rehearse.py`), `new_parts.py`, `asm_edit.py` (both with `sw_run_script`; its head says how). Each reads the CAD back first and stops if it isn't what was designed on.
2. Where a script may stop: `plate_edit.py`, if `Cut-LugPockets` was made on chosen outlines (volume unchanged): then add the new outline to the cut's selection. `bar_edit.py`, if the cut has no single 2.8 dimension. If plate or parts fail, all stays out: a magnet alone in the bar grabs nothing.
3. Print there, they can't exist before the run: `sketch_quality` for `Sketch_LugPockets`, `Sketch_Strip`, `Sketch_Magnet`; `edit_test` on `StripPocket_H@Sketch_LugPockets`, `StripPocket_X@Sketch_LugPockets`, `MagnetPocket_Depth`; `patch_audit` (no new feature in his parts).
4. In PX2, folded: magnet to magnet 2.39 (the strip is drawn centred, 0.05 above its pocket's floor), strip to rear pads 0.9 or more, 0 errors.
5. Lists: `Magnet 6 x 2 mm, N52, nickel, 2 pieces` ([known grade N45](https://www.supermagnete.fr/eng/disc-magnets-neodymium/disc-magnet-6mm-2mm_S-06-02-N) does it too, 15 % weaker; price not read); two-part epoxy if none at home; strip from scrap, `plain steel 2 mm, 9 x 4.8`, long edges filed 1.2 x 0.8, not stainless.
6. `docs/mfg/MACHINING_NOTES.md`, in the plates' section and the lever's:
   - Strip's pocket: 2 mm cutter, same set-up as the guide's pockets. Hand bar: drill the screw holes first, mill the magnet's pocket last.
   - **The strip goes in before the inner plates close, with the bolt guide. Afterwards it can't.** A dab of epoxy stops the rattle.
   - File the strip's four long edges 1.2 (on the wide face) by 0.8 until it drops into the pockets by hand.
   - Fit the magnets after all filing. Let them snap together, mark the two faces that touch, and glue them so those faces look at each other. Epoxy, no pressing (they chip).
   - Check with calipers: upper magnet at least 0.3 inside the plates' lower edge, lower one at least 0.15 below the bar's top.
7. `classification.json`: name in that task's own record line: strip pocket in the middle plates, hand bar pocket 2.2, strip and two magnets added.
