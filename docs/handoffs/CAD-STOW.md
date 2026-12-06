# CAD-STOW handoff: MidPlateV2 bridge fix & stow groove, MidPocket, FrontSpacer notch (2026-12-06)

**For Gabriel, in plain words**
- Both middle plates (`SliderBody_MidPlateV2` and its mirror) are now **7075-T6** instead of 6061-T6, with the stow groove (`2.70 mm` deep from the inner face) and the `0.55 mm` step chamfer cut on both sides.
- The front pocket (`MidPocket`) was updated in the shared master sketch (`SliderBody_SlotMaster`) so `MidPlateV2`, its mirror, and the `IgliCoating` liner all clear the new carriage head cleanly (and that also removed the old `R0.5` sharp-corner failure on those three parts).
- Both `FrontSpacer` parts (`FrontSpacer-1` and `FrontSpacer-2`, same part) now have the through-notch for the folding carriage plate lane.
- `PlateSliderV3`, `PlateSliderV3_M`, and your longer tooth (`x_C 8.00`, `Chamfer1`, `Fillet8`) are byte-for-byte untouched. Across every angle of the stow swing and in the stowed pose, everything clears by at least `0.30 mm`, interference is zero, and the stowed top sits at `22.80 mm` (under the `23.0 mm` limit).

Details, full sweep table, `inventory_diff`, and `flat_mill_check`: [`CAD-STOW.md`](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW.md). Snapshot: [`2026-12-06_CAD-STOW_stow.json`](file:///C:/PX2work/wt2/w2/data/cad_snapshots/2026-12-06_CAD-STOW_stow.json).
Labels: all CAD clearances, interference volumes, and dimensions are `from CAD` (SolidWorks 33.5.0, nominal geometry); bridge stresses cited from `MID-BR` are `simulated` / `assumed`.

## Margins to the limits
| Limit | Value (label) | Margin |
|---|---|---|
| Tooth / head / plate to `MidPlateV2` & mirror `>= 0.30 mm` (full swing) | `0.3000 mm` min across `str -8 .. phi 104.1 deg` (`from CAD`) | `+0.0000 mm` (exact design clearance) |
| Head / tooth to `IgliCoating` `Cut-MidPocket` `>= 0.30 mm` | `0.3389 mm` min at `phi 104.1 deg`, `0.3684 mm` saved (`from CAD`) | `+0.0389 mm` |
| Plate to `FrontSpacer-1/-2` `>= 0.30 mm` (full swing) | `0.5148 mm` min at `phi 104.1 deg`, `0.5236 mm` saved (`from CAD`) | `+0.2148 mm` |
| `SliderSpacer` to `MidPlateV2` / mirror `>= 0.30 mm` | `0.3003 mm` min at `phi 104.1 deg`, `0.3356 mm` saved (`from CAD`) | `+0.0003 mm` |
| `M2.5x16` screw to `MidPlateV2` / `FrontSpacer` `>= 0.30 mm` | `0.9445 mm` (`-y` `MidPlateV2`), `2.1037 mm` (`-y` `FrontSpacer`) (`from CAD`) | `+0.6445 mm` |
| Stowed interference volume `= 0` | `0.0000 mm3` carriage plates / spacer / screw vs all body parts (`from CAD`); closer bushings `0.0000 mm3` when slot-aligned | met |
| Stowed top `z_B <= 23.0 mm` | `22.8005 mm` saved (`phi 104.0001 deg`), `22.8075 mm` rear-cap stop (`103.971 deg`), `22.7768 mm` front-cap stop (`104.1 deg`) (`from CAD`) | `+0.1995 mm` saved (`+0.1925 mm` at rear cap) |
| `MidPlateV2` bridge SF `>= 1.5` static / `>= 1.0` fatigue in `7075-T6` | `SF >= 1.54` static, `SWT 1.93` fatigue (`simulated` / `assumed`, `MID-BR`) | `+0.04` static / `+0.93` fatigue |
| Thin walls `< 2.0 mm` (flagged) | `MidPlateV2` groove web `1.300 mm`, outer-layer bridge `1.688 mm` (`0.988 mm` on `0.55 mm` chamfer lip), `FrontSpacer` M3 walls `1.137 / 1.343 mm` (`from CAD`) | accepted per `MID-BR` |

Sensitivity (Rule 2): sweeping `+0.5 deg` past the front-cap stop to `phi = 104.6 deg` (`tilt = -55.59 deg`) lowers stowed top `z_B` to `22.6571 mm` (`-0.24 mm/deg`), and drops `PlateSliderV3 -> MidPlateV2` to `0.1587 mm`, `PlateSliderV3 -> FrontSpacer` to `0.3720 mm`, and `SliderSpacer -> MidPlateV2` to `0.1237 mm` (`~0.28-0.35 mm/deg`); unreachable while the slot end caps hold `phi <= 104.1 deg` (`STOW-01`).

## Decisions
- **D1. `SliderBody_MidPlateV2` and `MirrorSliderBody_MidPlateV2` assigned `7075-T6, Plate (SS)`** per `MID-BR` D1. Alternative: keep `6061-T6 (SS)` (fails the stacked hand-stowing abuse bound at SF `0.81`). Why: passes all cases (`SF >= 1.54`, fatigue `1.93`) with zero geometry changes outside the stow cuts.
- **D2. Outer-layer through-cut folded into originating master sketch `MidPocket` in `SliderBody_SlotMaster`.** Alternative: add local `Cut` patches on `MidPlateV2` and `IgliCoating`. Rejected: violates `DESIGN_LOCK` §6 ("edit the original sketch, never stack a patch") and would leave `IgliCoating` out of sync. Folding `R1.1` bowl `Arc7`, straight wall `Line5`, and `153 deg` top-rear relief `Line6` into `MidPocket` also removed the pre-existing `R0.5` FAIL and `R0.6` WARN on `MidPlateV2`, its mirror, and `IgliCoating`, and superseded `Chamfer1`'s old top-rear edge (`edges 3 -> 2`).
- **D3. Kept `Chamfer-StowEdge` (`0.55 mm x 45 deg` on the 3 step edges between groove floor `|y| 6.20` and `Cut-MidPocket`).** Alternative: enlarge the entire through-cut `MidPocket` outward by `~0.4 mm` in the outer layer. Rejected: enlarging the through-cut narrows the outer-layer bridge around `phi = 58 deg`; the `0.55 mm` step chamfer clears `Fillet_CARW_ToothRoot` (`R1.0`) by an exact `0.3000 mm` throughout the swing while keeping the full `1.688 mm` bridge in `|y| 6.75..7.50` and is cut in the same inner-face-up set-up with a 90 deg chamfer mill.
- **D4. `FrontSpacer` stow notch (`StowNotch` / `Cut-StowNotch`) placed on `FrontSpacer` directly rather than in `SliderBody_SlotMaster` `FrontBlock`.** Alternative: cut `FrontBlock` in the master. Rejected: `FrontBlock` also drives `FrontLock` (`Boss-FrontBlock`) and `IgliCoating` (`Cut-Extrude1`), which must not be notched. Instantiating `FrontSpacer-1` and `FrontSpacer-2` from the same part applies the notch symmetrically to both sides.
- **D5. Left `flat_mill_check` FAIL on `Cut-Slots/Cut-StowGroove` as a documented convex-corner false positive.** Measured face normals at `(-18.793, 224.438, 2.65)` show `dot(n0, n1) = +0.1651` (`99.5 deg` convex fin tip); `flat_mill_check` triggers only because the `2.70 mm` edge's midpoint sits at the `z = 1.30 mm` step where `Cut-Slots` continues into the web. Cut directly with a Ø2 flat end mill, inner face up.
- **D6. Left `Parallel14` closer-bushing orientation artefact unchanged (`CAD-CARW` D5).** In the saved stowed pose `Parallel14` holds `2x1 Oblong Slider Trimmed-1/-2` at their upright angle (`4.8872 mm3` overlap per side in `Cut-SlotsMidOnly`); rotated `+27..+35 deg` to the slot tangent, overlap is `0.0000 mm3`, and the bushings stay `>= 12.53 mm` from `FrontSpacer` and `>= 2.34 mm` from `Cut-StowGroove` across the entire sweep.
