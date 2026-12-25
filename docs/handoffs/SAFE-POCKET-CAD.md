# SAFE-POCKET-CAD: the round safety pocket is in his CAD; Safe stops the trigger 2.13 deg before the release (was 1.54)

## Result (session 1, 2026-12-23)
Status: ready. Saved in his CAD.
- `TriggerLeft.SLDPRT`, `SafetyKeyholeSketch` only: the two-ended R2.08 pocket is now **one round R2.15 pocket at (6.308, 1.814) mm** from the trigger pivot
  (part frame). Slot 3.00, waist R0.3 and everything else unchanged; 0 rebuild errors, every sketch fully defined.
- Margins recomputed from the saved part's export: **2.13 deg nominal, 1.26 deg on SAFE-NEW's stack**, every single-case margin within 0.01 deg of SAFE-REAL's
  prediction. Safe refuses to go in in 0.24 % of random builds (was 6 %).
- **Still true, as SAFE-REAL said:** with everything at its worst at once the margin is under zero (-0.49 deg), and with hole and pocket only held to
  +-0.1 mm Safe refuses in about 18 % of builds. Bench test 7a checks the real parts before the bow is used. Nothing here is measured.
- Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_SAFE-POCKET-CAD_run2.zip`. The other 212 CAD files are byte-identical.
- **Open for the coordinator:** the `cad_sync` guard refuses the new read until the accepts below; until the resync the twin shows the old pocket and
  `cad_stale` lists TriggerLeft's rows, two of them governing.

Picture, old against new: `docs/cards/SAFE-POCKET-CAD_done.png`.
Auditor first: `docs/cad/SAFE-POCKET-CAD/CHANGE_LOG.md`, `edit.replay.json`, `margins.json`.

## Numbers
Margin = release angle less Safe stop angle, 408 N unless said. Stop angles computed from the CAD export, release simulated (2D), tolerance bands assumed.
"Before" is SAFE-REAL's. No row of the rules ledger limits this margin.

| Quantity | Before | Predicted (SAFE-REAL) | From the saved CAD | Label |
|---|---|---|---|---|
| Safe stop from the drawn pose | 1.87 deg | 1.29 | **1.29** | computed from CAD |
| Margin, nominal | 1.54 deg | 2.12 | **2.13** | simulated |
| Margin, SAFE-NEW's stack | 0.68 deg | 1.26 | **1.26** | simulated |
| Margin, nominal / stack, 517 N bench | 1.38 / 0.51 deg | 1.96 / 1.09 | 1.96 / 1.09 | simulated |
| Margin, everything at its worst | -0.90 deg | -0.49 | -0.49 | simulated |
| Random builds under zero, least margin | 0.005 %, -0.14 deg | 0, 0.29 | 0 of 100 000, 0.30 | simulated |
| Safe refuses: too narrow / by angle | 6.0 / 0.09 % | 0 / 0.24 % | 0 / 0.24 % | simulated |
| Same, hole and pocket at +-0.1 mm | 34 / 6.2 % | 6.1 / 13 % | 6.1 / 13 % | simulated |
| Pocket to the front arm's edge | 1.69 mm | 1.62 | 1.62 (guideline 1.5) | computed from CAD |
| Arm stress under the pocket, 600 N latch push | 14 MPa of 503 | - | not re-run | hand check, SAFE-NEW |

Source: `docs/cad/SAFE-POCKET-CAD/margins.json` (`margins.py` runs `docs/safe_new/safe_real.py` unchanged on the new export, with SAFE-REAL's release angles).

## Decisions
- 2026-12-23 Decided: keep the sketch's own arc and dimensions and delete the second end; alternative: redraw the keyhole; why: his dimensions stay and one centre
  is left to machine.
- 2026-12-23 Decided: D4 = 1.30 deg, a round value; why: it puts the centre at (6.3080, 1.8142), within 0.001 mm of the table.
- 2026-12-23 Decided: rehearse on Winder, replay here; why: the spec prefers it. First replay of `cad_rehearse.py` on this part, equal to the rehearsal.
- 2026-12-23 Decided: SAFE-REAL's release angles are reused; why: the change stays within 2.21 mm of the safety bolt's axis, so no latch face moved.
- 2026-12-23 Decided: leave the accepts to the coordinator; why: the spec lists them under "Must not change".
- 2026-12-23 Decided: one paragraph of `docs/trigger_hw/bench_sheet.md` now says to cut from today's CAD; why: it still said to wait for this edit.

## Next steps
Coordinator:
1. Accept the read. TriggerLeft's finding is this pocket. The needles (0.02 mm, they roll freely) and M4x14 (a 5e-5 turn) are the kinds of finding accepted for
   SLIDER-STOP-MATE; this task touched neither.
```
python -m tools.cad_sync accept TriggerLeft SearNeedle M4x14 --by SAFE-POCKET-CAD --record data/cad_sync/pending/2026-12-23_safepocket.json
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-23_safepocket.pending.json --by SAFE-POCKET-CAD
```
2. Take TriggerLeft into the next twin resync (mesh set, trigger outlines, `docs/fe/inputs` STEP). `cad_stale` also lists BoltGuide, changed before this task.
