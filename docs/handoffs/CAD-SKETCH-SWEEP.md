# CAD-SKETCH-SWEEP: patches folded back into the original sketches in his CAD, six files changed, same shapes

## Result (session 1, 2026-12-24)
Status: ready.
- **In his CAD, saved:** Sear 31 → 17 features, outer plate 20 → 16, TriggerLeft 12 → 11, TriggerRight 6 → 6 (follows TriggerLeft), and the mirrored outer plate rebuilt to follow.
- **One part beyond the draft: SliderBody_MidPlate2, 15 → 12.** Same nut-stop bump as the outer plate. `Fillet3` rounded two corners and now rounds only the front one; the
  inner one (R3.5) is drawn in `Sketch7`. Hash 075964e10599 → 5b9f6fe0292f.
- Largest distance between old and new surfaces: 0.00014 mm (limit 0.001). Strength and clearances follow from the shape and were not recomputed.
- A. Slider (84 components, 156 mates) and PX2 (263 components), opened from disk: 0 rebuild errors, 0 mate errors, nothing moved. Same 0 errors after a rebuild in memory.
- All 194 parts are in `docs/cad/CAD-SKETCH-SWEEP/parts.md`: 6 redone, 23 with patch rows left and the reason, 65 with none found, 23 old test parts, 76 bought, 1 for CAM-FLOW-CAD.
- **Not met:** Sear `Sketch1` and TriggerLeft `Sketch1` still fail the "editable" check, and no edited sketch reaches the "agent standard", because of old geometry (table below).
- The Sear replay was cut short once by my own timeout, and SolidWorks crashed once during a read-only check. No file was harmed; details in the change log.

Auditor, first: `docs/cad/CAD-SKETCH-SWEEP/CHANGE_LOG.md` (hashes, MidPlate2's fillets), then `fold_midplate2.replay.json`.
Picture for Gabriel: `docs/cards/CAD-SKETCH-SWEEP_plate_outline.png`.

## Numbers
Read from the CAD files, SolidWorks 2025 ("measured" here means read back from the model, not a physical part).

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Sear: gap; volume 959.171 mm³ | 0.00014 mm; −0.0004 mm³ | 0.001 mm | 7× | measured in CAD | `data/cad_snapshots/2026-12-24_CAD-SKETCH-SWEEP.json` |
| Outer plate and its mirror: gap; volume 7867.484 mm³ | 0.0 mm; 0.0 mm³ | 0.001 mm | same | measured in CAD | same |
| MidPlate2: gap; volume 8125.048 mm³ | 0.0 mm; 0.0 mm³ | 0.001 mm | same | measured in CAD | `fold_midplate2.replay.json` |
| TriggerLeft; 3395.035 mm³ | 0.00005 mm; −0.0001 mm³ | 0.001 mm | 20× | measured in CAD | snapshot |
| TriggerRight; 3284.298 mm³ | 0.00007 mm; −0.0001 mm³ | 0.001 mm | 14× | measured in CAD | snapshot |
| Files changed, of 122 hashed | 6 | the 6 intended | - | measured in CAD | snapshot |
| Edit test, 15 dimensions on 4 parts | all came back, 0 errors | 3 per part | - | measured in CAD, on copies | change log |

### Sketch quality of the edited sketches
| Sketch | Defined | Dimensions | Odd, no reason | Odd, explained | Bare points | Editable | Agent standard |
|---|---|---|---|---|---|---|---|
| Sear Sketch1 | yes | 37 | 0 | 18 | 3 | no | no |
| Outer plate Sketch1 / Sketch4 / Sketch6 | yes | 21 / 7 / 2 | 0 | 4 / 0 / 0 | 1 / 0 / 0 | yes | no |
| MidPlate2 Sketch1 / Sketch7 | yes | 31 / 8 | 0 | 9 / 0 | 1 / 0 | yes | no |
| TriggerLeft Sketch1 | yes | 78 | 48 | 1 | 14 | no | no |

Patch audit rows, before → after: Sear 8 → 3, outer plate 8 → 9, MidPlate2 6 → 7, TriggerLeft 1 → 1 (TriggerRight not re-audited). The rows left on the plates are his own May and June features
or come from the shared SliderBody_SlotMaster.

## Decisions
- 2026-12-24 Decided: rehearse the outer plate again with the slot master opened first (coordinator agreed). His file held old copies of two inherited sketches; they now equal the master, with no effect on the plate's shape.
- 2026-12-24 Decided: fold MidPlate2 too. The acceptance asks for no foldable patch on a part he machines, and the outer plate's recipe fitted (coordinator agreed afterwards).
- 2026-12-24 Decided: MidPlate2's `Fillet3` and `Fillet1` stay as his fillets, given back the edges they still need, instead of being redrawn.
- 2026-12-24 Decided: leave the 2x2 Oblong Slider's two flange ends (CUSHION-ONE-OP tried it: four mates broke) and LimbClamp's EndWall (on in one configuration, off in the other). MidPlateV2, PlateSliderV3 and HandleLeft stay, as the spec says.
- 2026-12-24 Decided: no `cad_sync` read. Several reads are already waiting for the resync; a shape-neutral edit adds only file hashes (Next steps).

## Next steps
Nothing left in this task. For others:
1. CAD-RESYNC-LAST: the rows of `data/cad_sync/derived.json` that read these six files now show as behind by hash only (`python -m px2_twin.cad_stale --parts Sear TriggerLeft TriggerRight SliderBody_OutPlateV2 MirrorSliderBody_OutPlateV2 SliderBody_MidPlate2`). This task changed no shape in them; Sear and TriggerLeft were already behind because of earlier edits.
2. PX2 was saved before earlier edits settled: a rebuild moves the two M6x20 screws in A. Handles by 0.4 mm and both cam groups by 0.098 mm, 0 errors. The slider parts move at most 0.0034 mm. Not saved, not from this task: the draft compared old and new parts, both rebuilt, within 0.00003 mm.
3. FrontLock holds an old copy of the master's MidPocket sketch. Nothing uses it; it refreshes when the part is next saved with the master open.
4. His own sketches that are not fully defined are listed at the end of `parts.md`, with TriggerLeft's 48 unnamed dimensions.
