# CARRIAGE-TAPE-CAD: on hold before any edit, waiting for a new spec

## Result (session 1, 2026-12-29)
Status: continue (on hold).
- Stopped by the coordinator: Gabriel asked for more study first (do the carriage plates twist and rub on both faces; can they get thicker in the room that tape on the outer sides only sets free). Spacer width, plate thickness and taped faces may all change.
- **Nothing was edited or saved.** His 215 CAD files have the same SHA-256 before and after (compared 08:49). SolidWorks is free, copies closed.
- **No gap, play, nut closing, joint margin or tape glue was checked.** The figures in `docs/carriage_friction/LINERS.md` are still that study's own, not confirmed on today's CAD.
- Read only: the trees of `SliderSpacer` and `IgliCoating`, and the places and mates in `A. Slider`, on a full copy.

## Numbers
All read from the CAD copy of 12-29, nominal, |y| in mm. The last row is arithmetic.
| Quantity | Value |
|---|---|
| Inner plate (`SliderBody_MidPlateV2`), \|y\| | 3.5 to 7.5 |
| Outer plate (`SliderBody_OutPlateV2`), inner face \|y\| | 10.5 |
| Lane between them | 3.0 |
| `IgliCoating` (liner) thickness, both boss features | 0.50 |
| Liner origins in `A. Slider`, y | -1: 10.5; -5: 8.0; -6: -10.0; -7: -7.5 |
| `SliderSpacer` faces, \|y\| | 3.90 |
| Lane left with 0.30 tape on the outer plate only | 2.70, for a 1.90 plate |

## What the next session can reuse
- Copy of his CAD: `C:/PX2work/sw_jobs/CARRIAGE-TAPE-CAD/r1` (12-29, 08:47). Check his hashes before trusting it.
- **Trap:** on the copy, `IgliCoating` still points to his own `OneDrive/PX2/Components/SliderBody_SlotMaster.SLDPRT`. Do not save the slot master from a copy session. The other components of `A. Slider` resolve inside the copy.
- `A. Slider` opens with a code 1 warning on `SliderBody_MidPlate2-1` and `PlateSliderV3-4`; it was there before any edit.
- `IgliCoating` tree: `Boss-LinerRear` and `Boss-FrontOutline` (0.5 each), `Cut-Slots`, `Cut-SlotsMidOnly`, `Cut-MidPocket`, `Cut-Extrude1` (0.2 around the front block), `Cut-LinerRelief`, three fillets, and `Cut-NutPinHole`, already suppressed. It has 2 bodies: the second is the loose front chip.
- Mates that hang on liner -1: 108 and 112 (liner -5), 110 and 113 (-6), 116 and 117 (-7). `IgliCoating-2`, `-3`, `-4` were already suppressed.
- The spacer's sides are mated to both plates (`Coincident41`, `Coincident155`), so a new width should move both plates; not tried.
- Carriage poses for a sweep: `docs/cad/PLATE-ROUNDS-CAD/sw_sweep.py`. Joint formula: `docs/carriage/TWIN-FIX3/seat_and_side_load.py`.

## Decisions
- 2026-12-29 Decided: stop at the coordinator's message, before the first edit; why: the sizes to draw may change.

## Next steps
1. Wait for the new spec (which faces get tape, spacer width, plate thickness).
2. Idea, not checked: if tape goes on the outer plates only, `Cut-SlotsMidOnly`, `Cut-MidPocket` and `Cut-LinerRelief` may no longer be needed. They would leave extra edges for the folding carriage to catch.
3. Then the spec's steps 1 to 5 from the start. The backup named in the prompt (`PX2_backup_2026-12-29_CARRIAGE-TAPE-CAD_run2.zip`) is good only while his files are unchanged.
