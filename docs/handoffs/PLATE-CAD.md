# PLATE-CAD: rounded notch, closed pockets and longer guide lugs (drawn on copies, not saved to his CAD)

## Result (session 3, 2026-12-26)
Status: continue. Stopped at 14:19 on the coordinator's message that Gabriel asked to pause the run.
- **Nothing is saved to his CAD.** At 14:19 the five files still had their starting SHA-256 (below). The copies are closed, unsaved.
- **The whole edit script now runs from start to end on copies**: 0 rebuild errors in all five parts, about 8 min. The plate pockets draw: the sketch had silently turned over (18 degrees, front pocket on the wrong side); positions now come first and the relief is held by a length.
  After that run only two renames were added at the end of `pockets` (`Sketch_LugPockets`, `Cut-LugPockets`), tried by hand on the open copy; the script with them has not been run.
- **Room, notch to carriage: 0.217 mm on both plates** (limit 0.2), simulated. **At the liner 0.15 mm, not judged**: today's liner has not been measured the same way. The acceptance asks 0.2 over the whole travel, so this is the first thing to settle.
- **Shape is not within the spec's 0.05 mm of MID-WEB's solved one** (99 % within 0.067, 0.132 at one spot), so the notch must be solved again. Not done.
- **Strength: one of the cases solved, no verdict yet.** Loads at 0.05 / 0.10 / 0.15 mm play not run.
- **Rehearsal did not start:** the Winder SolidWorks tunnel (127.0.0.1:8793) is down.
- Room with the guide, replay, picture, change log and snapshot: not started. No tests run.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Room plate to carriage | 0.217 mm | 0.2 mm | 0.017 | simulated, nominal | `check.json` |
| Room mirror plate to carriage | 0.217 mm | 0.2 mm | 0.017 | simulated, nominal | `check.json` |
| Room at the liner, both sides | 0.15 mm | 0.2 mm, or today's liner | not judged | simulated, nominal | `check.json` |
| CAD notch against solved shape | 0.132 mm, 99 % within 0.067 | 0.05 mm | over | simulated | `check.json` |
| Plate, 100 N mid strip, rear pocket corner | 356 MPa per 100 N | GUIDE-GLUE 354 | load case only, no u | simulated, converged +1.9 % | `strength/fe.json` |
| Same case, web | 446 MPa per 100 N | - | outside the refined zone | simulated, one density | `strength/fe.json` |
| Plate volume | 12678.707 to 12641.654 mm3 | | | CAD | copies |
| Mirror plate volume, new | 12641.649 mm3 | | | CAD | copies |
| Liner volume | 1195.086 to 1195.179 mm3 | | | CAD | copies |
| Guide volume / mass | 3139.865 to 3745.302 mm3 / 8.48 to 10.11 g | | | CAD | copies |

Starting SHA-256 (first 16): SlotMaster d12f431fb0a28896, MidPlateV2 54200f03acb52af9, MirrorMidPlateV2 6011308b6fbed3aa, IgliCoating e3873e6f7767f3e5, BoltGuide 8b99ae99e0e39c9c.

Checks on the copies (raw: `scratch/pc/audit1.json`, `audit2.json`, not in git):
- `sketch_quality`: every sketch drawn or edited is editable; the pockets' sketch missed the agent standard before its rename, not re-read since. The guide's `Sketch1` (his own) reads not editable: one odd value without a reason and three default names.
- `edit_test`, all changed and came back: RearPocket_H 2.15 to 2.3, Mouth_L 1.2 to 1.4, Side_R 29.8 to 29.6; guide LugFront_L 8 to 8.5, Underside_Z 3.18 to 3.1, Relief_D 1.2 to 1.4.
- `patch_audit`: guide and liner 0 rows; plate 3 rows marked "look": Cut_PocketMouth (a second depth), Fillet_Step1Front and Fillet_Step2Front (rounds on the steps' floors).
- `inventory_diff`: Fillet8 gone (broke the old open pockets' edges), old pocket reliefs R0.9 and old groove arcs replaced; fewer plane faces on guide and liner.
- `flat_mill_check`, best axis z: plate 3 fails, the R2.0 floor rounds (cut in steps); guide 3, on Boss-Extrude1 and Fillet2, which this task does not edit; liner 0; mirror 4, the fourth (sharp corner at y 47.9) is in today's part too.

## Decisions
- 2026-12-26 Decided: no screws; Gabriel chose the closed pockets (`run2/lock/2_build.md`).
- 2026-12-26 Decided: step 2 radius 29.8 instead of 29.85 mm, for room.
- 2026-12-26 Decided: the liner's relief slot is 1.15 mm long, so it does not cut 0.38 mm into the new rear wall.
- 2026-12-26 Decided: rear lug has R0.6 reliefs only at its rear end, an R1.0 round at its front root, and stops forward on its outer end in a 0.55 mm deep mouth; the front lug has R2.0 ends in an 11.5 mm pocket. Answers GUIDE-GLUE's audit (guide u 0.90, plate u 0.88 at 0.10 / 0.15 mm play), **not solved yet**.
- 2026-12-26 Decided: `check.py` and `strength.py` place the STEP by rotation (`src.place`); gmsh's `affineTransform` lost 10.5 mm3 of the plate. Reflected parts are flipped back on the mesh nodes.

## Next steps
Worktree `C:/PX2work/wt2/w4`; `try_one.py` and `try_all.py` name it. The new parts' STEPs are in `scratch/pc` (plate, mirror, liner, guide), today's as `*_old.step`.
1. SHA-256 above still match. Today's liner through `check.py` (`scratch/pc/liner_old.step` as third argument, another output file): is 0.15 mm at x 4.79, z 8.95 already there today?
2. Strength, `python -m docs.cad.PLATE-CAD.strength`: `lugs`, `web`, `loads 3`. `take` is done on the new STEPs (today's guide landed at GUIDE-GLUE's height and volume). `middle` is cached (96523edec8bf23cf). `lugs` was stopped inside its second case and `web` just after its start, so a solve may still be finishing on Winder: look in the cache first.
   Then a second density where u >= 0.6, refined at the rear lug. Aim u 0.85 or less at 9 in 10. `loads` needs the 30 runs in `C:/PX2work/wt2/w1/scratch/settle/guide_glue`.
3. Room with the guide: 0.9 mm to the carriage's pin, 0.29 mm to the slot's edge (spec). In `strength.py`'s placement the guide cuts 0.01 mm into the front pocket's floor, because that placement uses slope 0.003043 and the floors 0.0032; check the fit in the assembly, where his mate sets the slope.
4. Rehearse: `tools/cad_rehearse.py rehearse PLATE-CAD docs/cad/PLATE-CAD/edit.py` with the GG-SolidWorks-MCP venv's Python. Needs the Winder tunnel (command in `scratch/pc/reh.log`). Then `replay ... --backup` with `OneDrive/PX2/_backups/PX2_backup_2026-12-26_PLATE-CAD_run2.zip`. Open PX2 read-only: nothing else moved.
5. Picture `old_new.png`, change log with the tree before and after (`audit1.json`), snapshot, `cad_sync` accept commands, assembly note (guide goes in before the second plate; play limit and feeler check).

If time is short: leave `pockets` and `guide` out of `edit()` and save the notch alone, after steps 1 and 2 (`web`).
