# CAD-SKETCH-SWEEP change log: patches folded back into their sketches, in his CAD since 2026-12-24

Backup: `OneDrive/PX2/_backups/PX2_backup_2026-12-23_CAM-FLOW_run2.zip` (checked: it held all 208 part and assembly files as they were before the first edit).
Of 122 CAD files hashed before and after, exactly these six changed. Read-back: `data/cad_snapshots/2026-12-24_CAD-SKETCH-SWEEP.json`.

| Part | Script (rehearsed on Winder, replayed once) | Features | Largest gap to the old shape | SHA-256 old → new |
|---|---|---|---|---|
| Sear | `../SKETCH-SWEEP-DRAFT/fold_sear.py` | 31 → 17 | 0.00014 mm | 9fd1d52d1209 → 574bb050cfd1 |
| TriggerLeft | `../SKETCH-SWEEP-DRAFT/fold_triggers.py` | 12 → 11 | 0.00005 mm | ee2a74637ab0 → ec12b727fa8c |
| TriggerRight | same script, follows TriggerLeft | 6 → 6 | 0.00007 mm | c3b385812257 → 06c4212171a6 |
| SliderBody_OutPlateV2 | `fold_outplate.py` (here, not the draft's) | 20 → 16 | 0.0 mm | 251704561b55 → b3dc88cb90b4 |
| MirrorSliderBody_OutPlateV2 | `save_mirror.py`: rebuilt and saved | 1 → 1 | 0.0 mm | 6c4ec3a2e184 → fec2d20a07da |
| SliderBody_MidPlate2 (beyond the draft) | `fold_midplate2.py` | 15 → 12 | 0.0 mm | 075964e10599 → 5b9f6fe0292f |

## What each new script does differently
- **Outer plate:** his file held old copies of two sketches it inherits from `SliderBody_SlotMaster` (FrontBlock, MidPocket). They only refresh when the master is
  loaded, which it was on Winder and was not here, so the draft's replay stopped without saving. The script now opens the master first, read-only, and stops if any
  of the eight inherited sketches differs from it. FrontBlock went 4.8 → 5.0, 2.8 → 3.0, 7.8 → 8.0, 11.6 → 11.8, 22.792254 → 23.032121 mm, the values CAD-GAB2 step 7 set.
  No edge of the plate hangs on either sketch. The master's hash is unchanged (d12f431fb0a2).
- **MidPlate2:** same bump and same coordinates as the outer plate. `Sketch1` draws the bump, `Sketch7` the rounds beside it. Gone: Boss-NutStopBoss, Fillet-NutStopBoss, Fillet5.
  - `Fillet3` (R3.5) rounded two corners: the front one (x −16.5..−13, y −15..−11.5) and the inner one (x −19.7..−17.6, y 35.2..38.4). It now rounds only the front one;
    the inner one is `InnerRound_R` 3.5 in `Sketch7`.
  - `Fillet1` (R0.5) got the same edge back, because the line it sat on is now two lines.
  - 31 faces keep their identity. Two do not: the inner corner round and Fillet1's face. No mate of A. Slider uses them (its four mates on this part are on other faces). The edge x = −23, now two lines, was left out of that check as on the outer plate.

## Edit test, on copies of the saved files (all came back, 0 errors)
| Part | Dimension: old → new (mm, ° for the angle) → volume change (mm³) |
|---|---|
| Sear | Lug_Tip_R 9.75 → 9.9: +1.72; Lug_Foot_R 1.5 → 1.8: +0.18; Lug_TipRound_R 1 → 0.8: −0.09; Lug_Front_A 9.388 → 10: +3.15 |
| Outer plate | NutStop_R 3 → 3.2: +3.70; NutStop_Round_R 1.1 → 1.5: +0.14; Corner_R 5.5 → 5: +0.53; Wall_X 17.6 → 17.8: +8.26 |
| MidPlate2 | NutStop_R 3 → 3.2: +5.55; NutStop_Round_R 1.1 → 1.5: +0.20; Corner_R 5.5 → 5: +0.80; Wall_X 17.6 → 17.8: +7.04 |
| TriggerLeft | StopSlot_End_R 2.2 → 2.3: −9.08; StopSlot_Up_Y 1.7936 → 1.9: −1.97; D1@Boss-Extrude1 (thickness, his, unnamed) 5.25 → 5.45: +154.81 |

## Patch audit, rows before → after
Sear 8 → 3. Outer plate 8 → 9. MidPlate2 6 → 7. TriggerLeft 1 → 1. On both plates the bump and its fillets left the list, and his own cut (Cut-Extrude3, Cut-Extrude4) with
its fillets or chamfer appeared, because the tool now reads that cut as trimming the outline. No feature was added.

## Parts that inherit from SliderBody_SlotMaster (reported, not edited)
| Part | Stored copies against the master today |
|---|---|
| SliderBody_OutPlateV2, FrontSpacer, IgliCoating, SliderBody_MidPlateV2 | current |
| FrontLock | FrontBlock current; **MidPocket is an old copy** (7 values, for example D3 6.0 against 1.1 mm). Nothing in FrontLock uses it: volume 1302.514 mm³ stored and rebuilt |
| MirrorSliderBody_OutPlateV2 | holds no sketch copies; follows the outer plate, saved here |

All six keep the same volume when rebuilt with the master open, 0 errors.

## What went wrong on the way
- **02:13 Sear replay cut short, my mistake:** a 110 s shell timeout killed it in the middle of the edit. His file was untouched (same hash), the half-edited copy in memory was
  closed unsaved, and two SolidWorks settings the killed run had left off (show rebuild errors, ask for a new dimension's value) were set back on. The coordinator agreed to the second run. Record: `fold_sear.replay_aborted.json`.
- **02:20 Outer plate, draft script:** stopped without saving (above). Its record says `check_by_hand` only because the server shortened a 21 kB result; the file kept its hash.
  Later replays ran with `SWMCP_MAX_OUTPUT=400000`.
- **03:08 SolidWorks crashed** in `read_state.py`, a read-only check (job 25, about 03:04 to 03:09), just after PX2 was activated with A. Slider closed (coordinator's finding).
  The watchdog restarted it. Nothing was open for saving; all six hashes were right afterwards. The check was redone with `read_assembly.py`, one assembly at a time.
