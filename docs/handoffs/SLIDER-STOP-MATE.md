# SLIDER-STOP-MATE: the sear's stop block and its backer stay in place when PX2 is rebuilt

## Result (session 1, 2026-12-23)
Status: ready. Saved in his CAD.
- `Lock1` in A. Slider is replaced by three mates to the same plate (distance, concentric, parallel). `Lock2` stays.
- On his files, PX2 opened read-only: both parts **0.0003 mm** from their approved place after three rebuilds in Preload, in Load and in Preload
  again (before: 217.6 mm off in x in Load). 0 mate errors, What's Wrong empty.
- Largest move of any other part inside a configuration: 0.0036 mm. **Exception, stated plainly:** the nine sear needles have no mate that stops
  them rolling, so in Load they settle elsewhere on their circle than in the unedited file (up to 2.9 mm). They did this before the edit too.
- Only `A. Slider.SLDASM` changed; the other 210 CAD files are byte-identical. PX2 was not saved: it did not need it.
- Backup: `OneDrive/PX2/_backups/PX2_backup_2026-12-23_SLIDER-STOP-MATE_run2.zip`.
- **Open for the coordinator:** the `cad_sync` guard refuses this read until four accepts are run (Next steps). Until then `cad_stale` lists two
  rows as stale, one of them governing. No shape or mass changed; with the accepts the guard passes 120 of 120 (dry run, nothing written).
Auditor first: `docs/cad/SLIDER-STOP-MATE/px2_after.json`, `edit.py`, and the 60 s step under "Not explained".

## Numbers
All are read from SolidWorks ("simulated" = its mate solver; no physical test).
| Quantity | Value | Limit | Label | Source |
|---|---|---|---|---|
| Stop block and backer from their place, Load and Preload, his files | 0.0003 mm | 0.01 mm | simulated | `px2_after.json` |
| Same on the copy, after saving, closing and re-opening PX2 | 0.0003 mm | 0.01 mm | simulated | `copy_after_reopen.json` |
| Same before the edit, Load | 217.57 mm in x | 0.01 mm | simulated | `copy_before.json` |
| Other parts, largest move over the rebuilds of a configuration | 0.0036 mm | 0.01 mm | simulated | `px2_after.json` |
| Other parts against the unedited copy, needles aside | 0.0021 mm | 0.01 mm | simulated | session run on the copy |
| Sear needles against the unedited read, Load | 2.88 mm | 0.01 mm, **not met** | simulated | `cad_sync` read |
| Carriage 1 to 125 mm in 4 mm steps both ways, edited against unedited | 0.0003 mm | same motion | simulated | `carriage_travel.py`, copies |
| Trigger turned 1.5 to 20 deg and back, edited against unedited | 0.0003 mm | same motion | simulated | copies |
| Mates, errors | 156, 0 | 0 errors | - | edit run |

**Seen on unedited files too, so not from this edit:**
- After PX2 itself is saved and re-opened, Load reads constraint status 5 ("no solution") for four subassemblies, with every place right.
- Forcing the carriage past its end in A. Slider alone flips the front pin to the other side of the rear pin. A. Slider as saved, opened alone, has
  the front pin on the opposite side from PX2; inside PX2 it is right.

**Not explained:** one carriage step on the edited copy took over 60 s. I did not log which step. Two later runs on edited copies (162 steps) had a
slowest step of 7.2 s, against 6.6 s unedited. The PC was at 97 % load a few minutes later, but the cause is not proven.

**Not checked:** the lever's own swing in PX2; free directions part by part (SolidWorks' call returned nothing usable). Colours by eye.

## Decisions
- 2026-12-23 Decided: use the coordinator's edit script, rehearsed on Winder, after re-testing it on a copy here; alternative: design another.
- 2026-12-23 Decided: a parallel mate, although lock section 6 warns of one that looped the solver (CAD-D4, a latch part); why: the backer does not
  move against its plate, and the travel and trigger runs match the unedited file. The alternative, a corner 0.05 mm off the wall, also held here.
- 2026-12-23 Decided: keep `Lock2`; why: the block followed the backer in every run, and the spec allows changing it only if needed.
- 2026-12-23 Decided (coordinator): the needles are exempt from the 0.01 mm rule; why: they roll freely, before the edit as after.
- 2026-12-23 Decided: do not save PX2; why: not needed, and a saved PX2 reads status 5 in Load.
- 2026-12-23 Decided: leave the accepts to the coordinator, as CAD-RESYNC-NEXT did; the guard's threshold is untouched.

## Next steps
Coordinator, in this order. The guard's findings are the free needles, and turns of 7e-6 (backer, block) and 2.6e-5 (M4x14, in A. Cam, which this
task did not touch) against its 1e-6 threshold.
```
python -m tools.cad_sync accept BackerFlatHSS2x4 StopBlock98A SearNeedle M4x14 --by SLIDER-STOP-MATE --record data/cad_sync/pending/2026-12-23_slidermate.json
python docs/cad/SLIDER-STOP-MATE/restamp.py --write
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-23_slidermate.pending.json --by SLIDER-STOP-MATE
```
