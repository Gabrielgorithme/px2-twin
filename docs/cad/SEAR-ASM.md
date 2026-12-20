# SEAR-ASM change log: A. Slider matches the approved sear stop (2026-12-20)

Approval: Gabriel 12-19 ~23:00, "Yes, update it (Recommended)" (`run2/lock/7_order_and_later.md`).
Record: `data/cad_snapshots/2026-12-20_SEAR-ASM.json` (measured from CAD, read back from disk).

## Backup and inventory
- `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-ASM_before_2026-12-20_A_Slider.zip`, sha256
  `afcb5d73af09e6182c8cfb3dd6037f0678e92282069eedf4e0dbd586b2f5123b` (testzip clean; the A. Slider inside it has sha256
  `d58ca1431e0d3fed…`, the same as the file and as SEAR-CAD's 12-19 record). Run backup:
  `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-20_SEAR-ASM_run2.zip`.
- Inventory of his CAD folder (all .SLDPRT/.SLDASM/.SLDDRW outside `_archive`/`_backups`; size, mtime, sha256):
  209 files before and after, 207 identical. Changed: `Assemblies/A. Slider.SLDASM` (d58ca143… -> e5e54314…) and
  `Components/BackerBar7075.SLDPRT` (683f02ca… -> c6153f5f…, the length only, below).

## Edits (A. Slider.SLDASM, configuration Default)
| # | edit | result |
|---|---|---|
| 1 | SearSpring-1: Distance55 and Distance57 (in-plane distances to SliderBody_OutPlateV2-1) deleted, Distance56 (the axial face distance) kept, Concentric89 added: coil bore R2.1 to StopDowel3x24-4 (pin D) | coil axis B(−210.50, 12.25), was B(−208.00, 12.00); axial position unchanged (y 2.575); only SearSpring-1 moved (2.5 mm), rotation unchanged |
| 2 | SearStopSleeve-1 and StopDowel3x24-1 (the sear-stop dowel) suppressed, not deleted | their mates go with them, no error |
| 3 | BackerBar7075-1 inserted in the two MidPlateV2 slots, Lock1 to SliderBody_MidPlateV2-1 | all eight faces 0.050 mm from the slot walls (centred in the 0.05 fit); ends 0.1 mm from the SliderBody_MidPlate2 faces |
| 4 | StopBlock98A-1 inserted on the bar in the frame both parts were drawn in (origin = sear pivot B(−195.433, 9.590)), Lock2 to the bar | y −5.5..+2.6: its end face on the −y MidPlateV2 inner face, where the old sleeve sat |
| 5 | BackerBar7075.SLDPRT `D1@Boss-Extrude1` 18.9 (assumed) -> **14.8 mm**: measured room 15.0 mm between the two SliderBody_MidPlate2 faces (y ±7.5); the slot is the 2.0 mm wall of each MidPlateV2 (y ±5.5..±7.5) | part_check clean, inventory_diff empty, flat_mill_check 0 FAIL on every axis, 7075-T6 (SN), 0.390 g (was 0.498); Sketch1 untouched, fully defined |

Rebuild: What's Wrong empty, 154 mates, 0 mate errors, read back from disk after closing without saving anything else
(the other open parts carried load-time dirty flags and were discarded, not saved). Two 0.05 mm face-distance mates
tried first for the bar over-defined the slider (FrontPin_PathMate and others): deleted, clean again, replaced by Lock
mates.

## Interference, latched (CAD, coincident faces not counted)
| pair | before (SEAR-CAD s21, same file) mm³ | after mm³ | reading |
|---|---|---|---|
| SearSpring / StopDowel3x24-4 (pin D) | 25.43 | 0.0 | coil on its pin |
| Sear / SearSpring | 5.92 | 0.374 | the S1 leg on the sear's +y cheek: a preload contact of the rigid drawn legs |
| SearSpring / SearStopSleeve | 2.42 | — (suppressed) | |
| SearSpring / SearSpringSpacerA, B | 0.55-0.63 each | **2.614 each** | **coil 5.6 mm long, room between the spacers 4.8 mm: 0.4 mm into each (open question)** |
| SearSpring / StopPin2x24-3 (pin C) | 0.19 | 1.01 | the S2 leg on pin C: a preload contact (coil moved 2.5 mm towards it) |
| Sear / 3x10 Dowel (nose dowel) | 0.001 | 0.001 ×2 | coincident fit, unchanged |
| BackerBar7075 / StopBlock98A | — | 0.365 + 0.042 | the block's stepped key face drawn into the bar's top face (mean depth ≈ 0.02 mm): a press fit in printed 98A, parts as SEAR-CAD drew them |
| Sear / block, Sear / bar | — | clear: 0.900 / **0.030 mm** | see the swing |

Spring legs: the CAD part keeps his drawn legs (SEAR-CAD s20 decision); the leg directions are −176.96° and −18.60° in
B (158.36° apart, 201.64° the other way round), installed 192.0° (`docs/sear_cad/spring_s18.json`). A rigid part cannot
show the installed angle; with the legs at 192° S1 rests on the sear and S2 on pin C, so the two leg overlaps above are
those contacts, not clashes. The coil body clears the sear by ≥ 8.85 mm over the whole swing.

## Sear swing (sear, nose dowel, roller, axle and needles rotated about the pivot; 0 = latched, negative = firing)
| angle (deg) | +5 | +4.8 | +2 | 0 | −5 | −10 | −20 | −30 | −33 | −34 | −45 | −50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sear to bar (mm) | 0.036 | 0.034 | **0.021** | 0.030 | 0.116 | 0.283 | 0.779 | 1.371 | 1.563 | 1.629 | 1.536 | 0.969 |
| sear to block (mm) | 0.738 | 0.757 | 0.900 | 0.900 | 0.902 | 0.941 | 1.204 | 0.356 | 0.042 | touching | squeezed | squeezed |

- The lug meets the block at **−33.4°**, the first-contact angle SEAR-CAD designed (sessions 16-18), and squeezes it to
  −45° and beyond (31.2 + 15.5 mm³ of block at −45°: the stop doing its job).
- The closest approach to the bar is the sear's **+y cheek** (his outline; the lug is extended only on the −y side)
  over the bar's top face where the block does not cover it (y +2.6..+5.25): **0.021 mm at +2°, 0.030 latched**, under
  the 0.2 mm rule for a moving part from about −8° to +4.8° (SEAR-BUSH's over-travel end). Open question.
- Sear group against spring spacers, pin D, pin C, nut and plates: no new contact in the working range (+4.8 to −45°).
  The trigger parts were left in their latched pose, so the roller and sear run into them on the firing side: that is
  the trigger's own swing (unchanged here, checked in SEAR-CAD's 2D sweeps), not a finding.
- Beyond +5° (outside the physical range) the nose dowel enters the nut and the sear the plates: as before.

## Not done here
- No twin mesh pack: the 12-17 pack predates every SEAR-CAD edit and the guard already holds a pending refusal
  (`data/cad_sync/pending/2026-12-19_cadstale.json`); an A. Slider-only pack would not make the viewer consistent.
- No part other than the bar's length was edited (spacers, sear, block untouched).
