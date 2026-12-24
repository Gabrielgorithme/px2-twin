# SKETCH-SWEEP-DRAFT: patches of the sear, outer plate and trigger halves folded into their sketches, proven on copies

## Result (session 1, 2026-12-24)
Status: ready.
- Three fold scripts (four parts) passed on copies on Winder: same shape, 0 rebuild errors. Sear 31 → 17 features, outer plate 20 → 16, TriggerLeft 12 → 11, TriggerRight 6 → 6 (it is derived from TriggerLeft and had to be updated with it).
- Largest gap between old and new surfaces 0.00014 mm (limit 0.001). The shape is the same, so every existing margin stays as it is; none was recomputed.
- With the folded parts in copies of A. Slider and PX2: same components and mates, 0 mate errors, 0 rebuild errors, largest shift 0.00003 mm.
- All 194 parts are in the patch table: `docs/cad/SKETCH-SWEEP-DRAFT/tables.md`. 41 have at least one row, 151 rows in all.
- MidPlateV2 could not be folded (4 tries). PlateSliderV3 and HandleLeft are better left; BoltGuide and HandleRight have no patches.
- **Not met:** Sear `Sketch1` and TriggerLeft `Sketch1` still fail the "editable" check because of old geometry (3 and 14 bare points; 48 odd unnamed dimensions in TriggerLeft). The new dimensions are named. Five are not round, each with its reason in the script, so that the shape does not change: `StopSlot_Up_Y` 1.7936, `NutStop_Y`, `Lug_Front_A` 9.388°, `Nose_X` 0.3182, `Nose_Centre_R` 9.7666.
- His real CAD was not touched.

Auditor, first: `edit_returned` in the three `.rehearsal.json` files, then section 3 of `tables.md`.

## Numbers
All simulated (read from the CAD models on Winder, SolidWorks 2025). Folder: `docs/cad/SKETCH-SWEEP-DRAFT/`.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Sear: largest gap; volume change of 959.171 mm³ | 0.00014 mm; −0.0004 mm³ | 0.001 mm | 7× | simulated | `fold_sear.rehearsal.json` |
| Outer plate: gap; volume change of 7867.484 mm³ | 0.0 mm; 0.0 mm³ | 0.001 mm | same | simulated | `fold_outplate.rehearsal.json` |
| TriggerLeft, both configurations; 3395.035 mm³ | 0.00005 mm; −0.0001 mm³ | 0.001 mm | 20× | simulated | `fold_triggers.rehearsal.json` |
| TriggerRight; 3284.298 mm³ | 0.00007 mm; −0.0001 mm³ | 0.001 mm | 14× | simulated | `fold_triggers.rehearsal.json` |
| Faces kept, sear / outer plate | 123 / 49 | all that are not part of a patch | see Decisions | simulated | same files |
| A. Slider: 84 components, 156 mates | 0 errors, shift 0 mm | 0 errors | - | simulated | `assemblies.json` |
| PX2: 263 components, 32 top-level mates | 0 errors, shift 0.00003 mm (SearNeedle) | 0 errors | - | simulated | `assemblies.json` |

### Edit test (dimension changed, rebuilt, put back; 0 errors and came back every time)
| Part | Dimension: old → new (mm, or ° for the angle) → volume change (mm³) |
|---|---|
| Sear | Lug_Tip_R 9.75 → 9.9: +1.72; Lug_Foot_R 1.5 → 1.8: +0.18; Lug_TipRound_R 1 → 0.8: −0.09; Lug_Front_A 9.388 → 10: +3.15 |
| Outer plate | NutStop_R 3 → 3.2: +3.70; NutStop_Round_R 1.1 → 1.5: +0.14; Corner_R 5.5 → 5: +0.53; InnerRound_R 3.5 → 4: −2.47; FootRound_R 1.1 → 1.3: +0.02; Wall_X 17.6 → 17.8: +8.26 |
| TriggerLeft | StopSlot_End_R 2.2 → 2.3: −9.08; StopSlot_Up_Y 1.7936 → 1.9: −1.97, → 1.5: +5.30 (the fold adds only these two dimensions) |

### Sketch quality after the fold
| Sketch | Defined | Dimensions | Odd, no reason | Odd, explained | Bare points | Editable |
|---|---|---|---|---|---|---|
| Sear Sketch1 | yes | 37 | 0 | 18 | 3 | no |
| Outer plate Sketch1 / Sketch4 / Sketch6 | yes | 21 / 7 / 2 | 0 | 4 / 0 / 0 | 1 / 0 / 0 | yes |
| TriggerLeft Sketch1 | yes | 78 | 48 | 1 | 14 | no |

### Patch audit, rows before → after
Sear 8 → 3 (at least: 3 body comparisons failed before, 2 after). Outer plate 8 → 9. TriggerLeft 1 → 1. TriggerRight 2, not re-audited (no feature of its own changed). On the outer plate the bump and its fillet are gone from the list (Fillet4 and Fillet5, also folded, were never on it), but three of his older features now appear: Cut-Extrude3, whose `Sketch4` this fold edits, with Fillet3 and Chamfer1. The audit now reads that cut as trimming the outline. This task added no feature.

### Source files (SHA-256, the scripts refuse any other)
- Sear `9fd1d52d12097b29d84c416ca7ac856c4700e2959d3578c3a5e096e12a9f9f92`
- SliderBody_OutPlateV2 `251704561b55c373d37b77767e6fb2d4ef9cca70f41d2b6c02a7d9b6785e47b5`, with SliderBody_SlotMaster `d12f431fb0a288966216c6d9a0da9c4da9d8ae29987cdf23dfc7e2af9318fe69`
- TriggerLeft `ee2a74637ab0bedf414ad2e42cc5a8c89e7f8ab548d7bd1f00ff7a427f859f80`, TriggerRight `c3b385812257cd412598b4e558badcce7a56bfccb5fa501ed2618d63288614b8`

STEP before and after: `step/`. Replay, one script at a time: `python tools/cad_rehearse.py replay SKETCH-SWEEP-DRAFT docs/cad/SKETCH-SWEEP-DRAFT/fold_sear.py` (then `fold_outplate.py`, `fold_triggers.py`). Editing a script voids its rehearsal.

## Decisions
- 2026-12-24 Decided: fold the sear's stop lug, foot and corner radii (14 features) into `Sketch1`; the pivot bosses, the split and the cheek-level group stay, because the two cheeks differ and `Sketch1` is already their only source.
- 2026-12-24 Decided: the outer plate's bump goes in `Sketch1` and its rounded corner in `Sketch4`; the bump alone broke Fillet5. The rear edge at x = −23 is now two lines, so it is the one old face not kept; no mate uses it.
- 2026-12-24 Decided: the trigger's stop-pin slot goes in TriggerLeft `Sketch1`. TriggerRight's four slot faces now come from another feature, so they are left out of the kept-face check; no mate uses them. `Safety slot` looks unused but is active in the RightBlank configuration: it stays.
- 2026-12-24 Decided: old odd dimensions in the sear and outer plate get names and a reason, not new values. TriggerLeft's 78 old ones are left: a redraw is outside this fold.
- 2026-12-24 Decided: leave MidPlateV2. The walls of its `Sketch13` are offset relations; redrawing them breaks Fillet8, Chamfer1 and later slot cuts (+4516 mm³). The bump's foot also overhangs the edge by 0.4 mm.
- 2026-12-24 Decided: leave PlateSliderV3 (head and tooth are layers at different heights, the fillets are real), HandleLeft (his own June cut, 10.9 mm³), and the outline and slots driven by SliderBody_SlotMaster, including Cut-RearStopRelief: moving that one would change the mid plates.
- 2026-12-24 Decided: in `check_parts.py`, "OK" ignores sketches that were already loose before the edit test (the sear's suppressed `Sketch3`; the SlotMaster sketches), which had marked every sear row as failed. I also corrected my expected sign for InnerRound_R: a larger inner radius removes metal here.
- Not tried, outside the spec's nine parts: MidPlate2 (same bump, but Fillet3 also rounds another corner), 2x2 Oblong Slider, PlateArm, Tensioner, TopHandle, RiserStock and the rest marked "not tried" in the table. LeftCam belongs to CAM-FLOW-CAD.

## Next steps
None for this task. CAD-SKETCH-SWEEP replays the three scripts.
