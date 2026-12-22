# TRIG-STOP-TRIM: the trigger halves are trimmed in his CAD, stop at 21.75 deg, margin 1.93 deg

## Result (session 2, 2026-12-22)
Status: ready.
- **Saved in his CAD:** `D4@SlotSketch` in TriggerLeft 1.15062 -> 1.24 mm, 0.133 mm off the over-travel end of the stop-bolt window.
  TriggerRight follows. Only these two files changed; both read back from disk, 0 errors.
- **Stop 20.68 -> 21.75 deg** from rest, margin **0.86 -> 1.93 deg** (needs more than 1.06). Rest unchanged at -0.005 deg.
- **None of the three park conditions is met.**
  - Wall 1.464 mm: **u 0.48** by a hand bound, about 0.10 by a plane-stress FE (150 N finger pull at the stop).
  - Nothing touches over the swing up to 21.7 deg, nor with the sear 5 to 45 deg open at 21.7 deg.
  - The trigger spring is 21.9 mm long at the stop, solid at 18.9 mm or less: 3.0 mm left.
- **For CAD-RESYNC-NEXT:** the twin still has the old window, and the toy its old 20.51 deg stop. The CAD guard will refuse both halves
  until that resync, because the slot's end cylinder moved 0.13 mm (its limit is 0.01). That is this approved change.
- Backup: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-21_TRIG-SELFHOLD_run2_round2.zip`. Details, hashes: `docs/cad/TRIG-STOP-TRIM/CHANGE_LOG.md`.

## Numbers
Angles and walls are the same on both halves. Files are in `docs/cad/TRIG-STOP-TRIM/`.

| Quantity | Before | Saved | Limit / target | Label | File |
|---|---|---|---|---|---|
| Stop angle from rest | 20.68 deg | 21.75 deg | >= 21.5 | simulated (rigid, SolidWorks STEP mesh) | `measure.json` |
| Rest contact | -0.005 deg | -0.005 deg | within 0.02 | same | same |
| Margin over the 19.82 deg the roller needs (TRIG-INSERT) | 0.86 deg | 1.93 deg | > 1.06 | same | same |
| Wall beside the window, full-depth part | 1.500 mm | 1.464 mm | 1.5, a guideline | same | same |
| Wall u at the stop, hand bound | 0.47 | 0.48 | <= 0.85 | assumed (hand) | below |
| Highest stress near the window, FE | 46.6 MPa | 46.7 MPa, u 0.10 | 460 MPa | simulated, one density | `wall_u.json` |
| Highest stress in the thin wall, FE | - | 33.9 MPa, u 0.07 | 460 MPa | simulated, one density | `wall_u.json` |
| Bolt bearing on the window's end | 27 MPa | 27 MPa, u 0.11 | 250 MPa, a guideline | assumed (hand) | below |
| Spring length at the stop | 22.05 mm | 21.92 mm | > 18.9 solid | assumed (hand) | below |
| Least gap to a fixed part that shrinks (3x33 dowel) | 1.63 mm | 1.43 mm | > 0 | simulated (rigid) | `measure.json` |

**Load.** 150 N at the groove, the abuse load TRIG-HW already used. The source: men's index-finger hook pull is 70.8 +- 27.2 N (n = 50;
DiDomenico and Nussbaum, Ergonomics 46(15), 2003, "90 deg distal pad pull", https://stacks.cdc.gov/view/cdc/191543/cdc_191543_DS1.pdf),
so 150 N is the mean plus 2.9 standard deviations. Arm 32.16 / 7.20 mm: 670 N on the bolt, 335 N per half (equal share, assumed).

**Hand bound.** The bolt pushes into the solid blade, not into the thin wall. The bound still sends the half's whole 335 N through the wall:
335 / (1.464 x 3.1) = 74 MPa, times 3 for the hole edge (assumed) = 221 MPa, u 0.48 against 460. The 3.1 mm leaves out the spring
channel's part of the depth. At the 45 N pull cap on every shot: 66 MPa, u 0.20 against the 338 MPa fatigue limit.
If one half took the whole bolt force, the FE value doubles to u 0.20; the bound, which is far above the FE, would read 0.96.

**Interference** (SolidWorks, A. Slider, trimmed parts, `sweep.json`; measured from CAD). Trigger group against 56 fixed parts at 0, 4, 8, 12,
16, 19, 20.7, 21.2 and 21.7 deg: only the pivot pin's coincident bore (0.0001 mm3). At 21.9 deg both halves meet the stop bolt
(0.067 mm3 each), so the check does see contact. Sear group at 5 to 45 deg open, every 5 deg, trigger at 21.7: nothing. The plunger and
spring were left out: in the CAD they are rigid, on the bench they slide back.

**Spring.** 24.66 mm at rest less 7.23 mm x 21.75 deg = 21.92 mm. With the bush adjustment's extra 1.6 deg (TRIG-HW): 21.71 mm. Solid length from
the shopping list, S1.

## Decisions
- 2026-12-21 Decided: change `D4@SlotSketch` only; alternatives D3 (the rest end), a new cut; why: D4 places the over-travel end alone.
- 2026-12-21 Decided: 1.24 mm, not the bare 1.22; why: the approved "about 0.13 mm", and 0.25 deg spare for 0.008 mm of wall.
- 2026-12-22 Coordinator: the wall may go to 1.464 mm; the 1.5 mm is a guideline (`0_rules_and_sources.md`: walls are screens, FE u decides).
- 2026-12-22 Decided: set D4 in both configurations of TriggerLeft; why: TriggerRight is derived from `RightBlank`.
- 2026-12-22 Decided: run the interference sweep before the save, by turning the parts; why: a touch would have left his files untouched.
- 2026-12-22 Decided: add a small FE beside the hand estimate; why: the hand bound can't say how much load the wall really takes.
- 2026-12-22 Decided: leave the twin's files alone; alternative: re-extract here; why: CAD-RESYNC-NEXT is queued for it.

## Next steps
None here. CAD-RESYNC-NEXT: `python -m px2_twin.cad_stale --parts TriggerLeft TriggerRight` lists the 7 stale files; the toy's stop is
`OVERTRAVEL_STOP_DEG` in `px2_twin/toy/toy_trigger.py` and `over_deg` in `px2_twin/toy/trigger_model.py`.
