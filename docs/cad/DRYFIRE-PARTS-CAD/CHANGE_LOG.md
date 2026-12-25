# DRYFIRE-PARTS-CAD: the slim cable mount in his CAD, 2026-12-25

Backup (before): `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-25_CAD-RESYNC-LAST_run2.zip` (tested; the four edited files had its hashes when the edit started).
Saved 15:23-15:37 by `apply.py` (stages parts, handles, px2), the same script that had run on a fresh copy just before, same volumes. Hashes and read-back:
`data/cad_snapshots/2026-12-25_DRYFIRE-PARTS-CAD.json`. Of 233 files, 4 changed (`Tensioner`, `CableKnob`, `A. Handles`, `PX2`) and 3 are new (`Fasteners/M8`).

| Part | Before -> after | How |
|---|---|---|
| Tensioner | 21312.3 -> 26594.1 mm3; 12.6 -> 14.0 mm high; 59.9 -> 74.7 g | `tensioner_edit.py` |
| CableKnob | 328.8 -> 641.2 mm3; Ø18 x 5, groove R1.5 with its middle 2 mm up (B z 21), bore Ø10.05 | `small_parts.py` |
| M8x12 Shoulder, M8 Washer, M8 Nut | new, from copies of M6x16, M6 Washer, M6 Nut: Ø10 x 12 + M8 x 13 with Ø16 x 7 head; Ø24 x 2; AF 13 | `small_parts.py` |
| A. Handles | M6x20, M6 washer, M6 nut replaced by the M8 set on both sides; 7 mates replaced by 8 named ones; knob 1 mm higher | `handles_edit.py` |
| PX2 | Load: lower right clamp group back by 0.1 mm | `apply.py` stage_px2 |

- **Tensioner, his sketches corrected:** the arm (`Sketch10`, now `Sketch_Arm`), the slot (`Sketch7`, `Sketch_KnobSlot`), the plate (`Sketch6`, `Sketch_Plate`) and
  `Boss-Extrude5`'s two depths (arm part y -4 to -14). `Chamfer1`, `Fillet_RearCornerEdge`, `Fillet25` and the 1.6 mm hole taken out, the edge break made again as one feature.
  New: `Boss_CornerRib` (metal under the rear corner), `Cut_CornerPass` (a real Ø16 cutter pass), `Fillet_Pocket` R0.75, `Chamfer_Slot` 0.5.
- **M6 files** (`M6x20 Countersunk`, `M6 Washer`, `M6 Nut`) stay on disk, no longer in PX2.
- **Clamp group:** the parts sit right in `MirrorA. Cam` (7.85). PX2's Load keeps its own places for the fixed parts of a flexible sub-assembly, and had the old ones.
  Setting the sub-assembly rigid then flexible again reads them afresh. All four corners read 7.85 in Load and Preload after the save. `MirrorA. Cam` was not changed.
- **Warnings:** `A. Slider-1` code 1 shows only on opening (Preload) and goes at the first rebuild; `A. Slider` alone has none. `Mates` code 47 did not come back: 0 errors, 0 warnings in both.

## `sketch_quality` (sketches made or edited)
| Sketch | Fully defined | Editable | Agent standard | Odd values, with reason |
|---|---|---|---|---|
| Sketch_Arm | yes | yes | yes | RootStep_X/Z, Root_X (Gabriel's own), RearEdge_A 75.4 (his edge) |
| Sketch_Plate | yes | yes | yes | FrontFlat_Z, FrontCorner_X, Inner_X (Gabriel's own) |
| Sketch_KnobSlot | yes | yes | yes | his slot places, unchanged |
| Sketch_RibDirection, Sketch_CornerRib, Sketch_CornerPass | yes | yes | yes | - |
| Sketch_Knob, Sketch_Bore (CableKnob) | yes | yes | yes | Bore_R 5.025 (on the Ø10 shoulder) |

His untouched `Sketch3`, `Sketch5`, `Sketch9` still hold odd values without a reason; not this task's.

## `edit_test` (on copies; every shape came back, 0 errors)
| Dimension | Tried | Volume change, mm3 |
|---|---|---|
| Nose_R@Sketch_Arm | 14 -> 13.5 | -452.1 |
| Slot_R@Sketch_KnobSlot | 5.05 -> 5.15 | -112.7 |
| Slope_A@Sketch_CornerRib | 116.5 -> 117 deg | +0.4 |
| Pocket_R@Fillet_Pocket | 0.75 -> 0.6 | -0.8 |
| Knob_R / Groove_Z / Bore_R (CableKnob) | 9.2 / 2.1 / 5.1 | +41.9 / -5.3 / -12.1 |

## `patch_audit` (features since 12-25)
| Feature | mm3 | Verdict |
|---|---|---|
| Cut_CornerPass | 74.4 | "look": a real Ø16 cutter pass over the rib, kept |
| CableKnob | - | none |

## The 1.6 mm hole
`Sketch14` / `Cut-Extrude8`, drawn by Gabriel 06-19 21:13; `M2x4-2.5.SLDPRT` (a cut-down M2 screw, in no assembly) was saved 25 min later, and Run 1's sear had the same Ø1.6
"spring screw" hole facing it 7.5 mm away. Reading, not written anywhere: a tap hole for the old sear spring's screw. The torsion spring on pin D replaced it. Left out.

## Clearances in PX2 (measured in CAD, Load)
SafetyBolt 2.50, SafetyStopBolt 5.06, slider's outer plates 0.23, MidPlate2 0.20, screw to main string 25.2, knob to nearest limb 37.1 (Preload 45.6), washer to handle 30.0 mm.
**The cable parts in `A. Strings` are still drawn to the old knob** (z 20): `LoadCableP_ext` overlaps the new knob by 134 mm3. Drawing only, not corrected here.
`HandleMiddle` overlaps the Tensioner's untouched rear face by 0.04 mm (3.2 mm3).

## Saved against solved
`compare.py`, both ways: saved Tensioner to `Tensioner_drawn.step` 0.000 mm, saved CableKnob to `CableKnob_drawn.step` 0.000; that knob to the solver's own 0.011.
`Tensioner_drawn.step` to `Tensioner_slim.step`: up to 1.10 mm at the arm's lower rear corner edge, 1.06 where the top chamfer ends at the plate's side round, 0.6 beside the first, 0.36 at the root; the same elsewhere. So the drawn one was solved.
