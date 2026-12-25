# CLOSER-CLEAR-CAD: the closer bushing no longer squeezes the nut; the latch still catches 0.45 mm before the stop

## Result (session 1, 2026-12-24)
Status: ready. Saved in his CAD.
- **Pinch confirmed in SolidWorks**, carriage at the rear stop, nut closed onto the midarm: old bushing and nut share 0.78 mm3. **Now 0.**
- **Change:** the bushing's flange is a plain round of Ø5.1 (was R3.0 with a square corner and a flat side) and its slot body 5.0 mm long (was 5.9).
  Nut, midarm, plates, pin and stop untouched. Left and right are now the same part and go in either way round; still milled in one set-up.
- **Latch:** catches 0.45 mm before the stop (was 0.925; asked 0.3). 0 of 1000 builds miss.
- **What is not solved:** with every tolerance at its worst at once the margin is -0.03 mm: that one bow would not latch. No shape tried clears the
  pinch and leaves clearly more than about 0.5 mm. Holding the flange to Ø5.1 ±0.1 (a calliper check) brings it to about +0.02 mm.
- 335 of 1000 builds still pinch, half of them by under 0.05 mm, worst 0.18 mm (old: all 1000, median 0.30, worst 0.50).
- Backup: `OneDrive/PX2/_backups/PX2_backup_2026-12-24_CAD-SKETCH-SWEEP_run2.zip`. Picture: `docs/cards/CLOSER-CLEAR-CAD_done.png`.
- **For the coordinator:** the twin still draws and judges the old bushing (its check list says 0.925 / 0.30 mm). The governing row
  `data/latch_export/latch_2026-12-24` is now behind this one part, so a branch that changes `latch_contact` is refused until CAD-RESYNC-LAST takes it in.
Auditor first: `docs/cad/CLOSER-CLEAR-CAD/CHANGE_LOG.md`, `sw_pinch.py`, `margin_new.json`.

## Numbers
Simulated = rigid outlines from the CAD, tolerance bands assumed (`docs/latch_margin/study.py`). Nothing is measured on hardware.

| Quantity | Old | New | Limit | Label | Source (`docs/cad/CLOSER-CLEAR-CAD/`) |
|---|---|---|---|---|---|
| Nut and bushing share, nut on the midarm at the stop | 0.782 mm3 | 0 | 0 | CAD solids, SolidWorks | `sw_pinch.py` |
| Same, bushing turned half round | 1.152 mm3 | 0 | 0 | same | same |
| Nut angle to spare between bushing and midarm | -10.8° | +0.40° | 0 | same | same |
| Pinch starts before the stop | 0.30 mm | none | 0 | simulated | `margin_new.json` `pinch` |
| Latch catches / misses, short of the stop | 0.925 / 0.950 mm | 0.450 / 0.475 mm | 0.3 | simulated | `margin_new.json` `result` |
| Builds that miss, of 1000 (bands x1 / x1.5 / x2) | 0 / 0 / 0 | 0 / 0 / 7 | - | simulated | same |
| Least margin among the 1000 | 0.683 mm | 0.198 mm | 0 | simulated | same |
| Every tolerance at its worst | 0.444 mm | -0.031 mm | - | simulated | same |
| Builds that pinch, of 1000 / median of those / worst | 1000 / 0.296 / 0.504 mm | 335 / 0.047 / 0.176 mm | - | simulated | same, `builds` |

30 whole solves agree with the added slopes within 0.03 mm, same verdict in all 30.

What was compared (`compare.txt`; margin = middle of catch and miss):

| Change | Pinch | Margin | Why not |
|---|---|---|---|
| Whole flange 0.40 / 0.45 / 0.50 mm smaller, old outline | 0.01 / 0 / 0 mm | 0.51 / 0.46 / 0.41 mm | keeps the corner: fits right only one way round; undercut |
| Cut on the nut side only, 0.2 to 0.6 mm | 0.29 to 0.16 mm | 0.94 to 0.79 mm | clears only about 1 mm deep: 0.5 mm wall left, margin 0.49 mm; undercut |
| Pin hole 0.45 mm forward | 0 | 0.49 mm | the pin leaves the middle of its slot on the stow curve; the old one-way flange stays |
| Round Ø5.2 / Ø5.15 | 0.02 mm / touching | 0.54 / 0.51 mm | Ø5.15 still shares about 0.001 mm3 in SolidWorks |
| **Round Ø5.1** | **0, 0.40° clear** | **0.46 mm** | taken |
| Ø5.4 with two flats 4.35 apart | 0 | 0.51 mm | nut runs on a sharp plastic edge that wears back; body would have to be almost square |

## Decisions
- 2026-12-24 Decided: plain round Ø5.1; it gives up 0.05 mm of margin against the best shape (the size below which the lock counts no difference)
  for a part that can't be put in wrong, has no edge on the nut, and is really clear in SolidWorks.
- 2026-12-24 Decided: the slot body is shortened with it, 5.9 to 5.0 mm; otherwise it sticks out past the flange and needs a second set-up (his one-op
  rule, 12-23). Width, depth and bore are the same. The pin is held by the carriage plates, the body only guides it in the slot. Its flats are 0.9 mm long, not 1.8.
- 2026-12-24 Decided: rehearsed on copies on this PC, Winder being blocked, then restarted (coordinator's message agrees).
- 2026-12-24 Decided: no twin file changed here; a new latch export would be refused at merge by three open refusals that are CAD-RESYNC-LAST's.

## Next steps
None for this task. CAD-RESYNC-LAST: put the two bushing files in the latch export and mesh set, run `docs/latch_margin/study.py` again (expected
0.45 mm, no pinch), and change `tests/test_latch_margin.py`, whose pinch test expects a pinch above 0. The copies in `C:/PX2work/sw_jobs/CLOSER-CLEAR-CAD` can go.
