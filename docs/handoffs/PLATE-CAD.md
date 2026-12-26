# PLATE-CAD: rounded notch, closed pockets and longer guide lugs (not finished)

## Result (session 1, 2026-12-26)
Status: continue.
- **Nothing is saved to his CAD.** At 13:18 the five files to edit still had their starting SHA-256 (list below).
- The coordinator paused the run from 10:59 to at least 13:18 (PC at 0.5 GB free memory), so about 40 min of work were done. The pause flag was still set when this was written.
- `docs/cad/PLATE-CAD/edit.py`, on copies only:
  - **Rounded notch and liner: draws.** 0 rebuild errors, sketches fully defined and rated editable, four plate dimensions and one liner dimension change and come back.
  - **Bolt guide (`guide`): draws.** 0 rebuild errors, old fillets kept.
  - **Plate pockets (`pockets`): not yet.** The closed pockets draw; the shallow step at the rear pocket's mouth (`Sketch_PocketMouth`) stopped on a flipped arc. A fix is written (centres tied to the arc ends) and **has not been run**.
  - The script has never run from start to end with all three together.
- **Room to the carriage is not proven.** The notch draft gave 0.207 / 0.206 mm (limit 0.2), and that reading can be 0.01 too large. Step 2's radius was then opened from 29.85 to 29.8 mm; not measured again.
- Not started: strength of the plate and guide with the new pockets, room with the guide, `patch_audit`, checks on the guide's sketches, rehearsal, replay, picture, change log, snapshot. No tests run.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Room plate to carriage, notch draft, step 2 R 29.85 | 0.207 mm | 0.2 mm | 0.007 | simulated | `check.py` |
| Room mirror plate to carriage, same draft | 0.206 mm | 0.2 mm | 0.006 | simulated | `check.py` |
| Room at the liner, same draft | 0.15 mm | compare with today's liner | not judged | simulated | `check.py` |
| CAD notch against MID-WEB's solved shape | 0.132 mm at one spot, 99 % within 0.03 | 0.05 mm | over at that spot | simulated | `check.py` |
| Plate volume, notch only | 12688.291 to 12675.162 mm3 | | | CAD | copies |
| Liner volume | 1195.086 to 1195.179 mm3 | | | CAD | copies |
| Guide volume / mass | 3139.865 to 3745.302 mm3 / 8.48 to 10.11 g | | | CAD | copies |

The 0.132 mm spot is the notch's top relief line, which this task does not change; the re-solve in step 4 settles it.

Starting SHA-256 (first 16): SlotMaster d12f431fb0a28896, MidPlateV2 54200f03acb52af9, MirrorMidPlateV2 6011308b6fbed3aa, IgliCoating e3873e6f7767f3e5, BoltGuide 8b99ae99e0e39c9c.

## Decisions
- 2026-12-26 Decided: no screws; Gabriel chose the closed pockets (`run2/lock/2_build.md`).
- 2026-12-26 Decided: step 2 radius 29.8 instead of 29.85 mm, for room.
- 2026-12-26 Decided: the liner's relief slot is 1.15 mm long, so it does not cut 0.38 mm into the new rear wall.
- 2026-12-26 Decided: rear lug has R0.6 reliefs only at its rear end (little bending there), an R1.0 round at its front root, and stops forward on its outer end in a 0.55 mm deep mouth; the front lug has R2.0 ends in an 11.5 mm pocket. This answers GUIDE-GLUE's audit (guide u 0.90, plate u 0.88 at 0.10 / 0.15 mm play) but is **not solved yet**.

## Next steps
Run from `C:/PX2work/wt2/w3`. SolidWorks scripts go through `sw_run_script(path=...)`. Nothing needs relaunching: only the pause wait was running.
1. Check the pause is over (`sh C:/PX2work/run2_state/pause_wait.sh`) and the SHA-256 above still match.
2. `docs/cad/PLATE-CAD/try_one.py`: guide and pockets alone on the copies in `C:/PX2work/sw_jobs/PLATE-CAD/x1/Components` (never saved, 3 min). Drop `guide` from its list to test only the pockets.
3. `docs/cad/PLATE-CAD/try_all.py`: the whole script. Watch `fillet_reapply` on the plate: its record may hold Fillet8, which `pockets` deletes. Then `sketch_quality`, `edit_test`, `patch_audit`, `inventory_diff`, `flat_mill_check` (3 fails on the R2.0 floor rounds are expected: cut in 0.05-0.1 mm steps).
4. Export STEPs; `python docs/cad/PLATE-CAD/check.py plate.step mirror.step liner.step out.json` (2.6 min) for room, at least 0.2 mm. Solve plate (notch and pockets together) and guide at 0.05, 0.10 and 0.15 mm play; `src.py` finds GUIDE-GLUE's scripts and its 30 finished runs. Aim u 0.85 or less at 9 in 10.
5. `tools/cad_rehearse.py rehearse`, then `replay ... --backup` with `OneDrive/PX2/_backups/PX2_backup_2026-12-26_PLATE-CAD_run2.zip`. Open PX2 read-only: nothing else moved.
6. Picture `old_new.png`, change log, snapshot, assembly note (guide goes in before the second plate; play limit and feeler check).

Split if time is short: the coordinator offered to queue the guide and pockets separately. Leave `pockets` and `guide` out of `edit()`, then rehearse and save the notch alone, after its room is measured.
