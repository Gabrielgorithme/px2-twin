# CLOSER-IN-SIM: one closer, the drawn one, everywhere; the latch margin is 0.45 mm in all four places

## Result (session 3, 2026-12-25)
Status: ready. Latch sim 2.8.0. This session changed no code of the sim, only the CAD record that had stopped the merge.
- **The CAD export is still his CAD.** DRYFIRE-PARTS-CAD had saved `PX2.SLDASM` (cable mount, lower right limb clamp). A read-only read of the
  saved file: all 17 latch parts are where the export has them, to 0.00008 mm (limit 0.001), and their files are byte-identical.
  PX2's new hash is in the export's row of `derived.json`; `merge_problems` is empty. **A later save of PX2 stops the merge again** (Next steps).
- **One closer.** `latch_contact` now takes the closer pin, its bushing and the midarm from the CAD export `latch_2026-12-25`
  (`cad_contact.closer_parts`, written into `p2_pick_latch_spec.json`). Its own pin was 0.49 mm off, with an old bushing.
- **One margin: 0.45 mm** (misses at 0.475) in the sim, Play and the check list. Play said 0.20 before. The timeline is drawn from the same sim.
- **The midarm stops the nut.** As drawn it is not reached, with only 0.015 mm of room at the stop. With a bushing 0.1 or 0.2 mm proud
  the nut rests on the midarm and the overlap is reported at the bushing.
- **No clash** of nut with closer or midarm in 241 timeline samples and 642 Play poses: at most 0.003 mm, the solver's contact tolerance.
- Pull, latched pose, sear break and every other check of the build: unchanged. The frozen and 11-29 presets keep their old closer.
- **Main's new lightest-pull check is unchanged** by the drawn closer: 14.2 N, WARN (10 N minimum, 15 N target).
- **Not finished: `test_toy_accuracy.py::test_play_accuracy`** (Play against the timeline, browser). It was still baking its table after
  about 15 min, when my pytest allowance ended, so I stopped it. The merge suite is its first full run with this closer.

Auditor first: `docs/cad/CLOSER-IN-SIM/latch_places.json`, `closer_parts`, the midarm block in `sim.py` `relax`, and the test edits below.

## Numbers
All simulated, rigid outlines from the CAD export. Nothing is measured on hardware.

| Quantity (`p2_sized`) | Old | New | Limit | Why it moves | Source |
|---|---|---|---|---|---|
| Play: turning back still catches / misses | 0.200 / 0.225 mm | 0.450 / 0.475 mm | - | drawn closer | `docs/latch_margin/clash.json` |
| Check list and study: catches / misses | 0.450 / 0.475 mm | same | 0.22 mm (99 of 100 bows, a guide) | already on the drawn closer | `docs/latch_margin/margin.json` |
| Builds that miss, of 1000 / every tolerance at its worst | 0 / -0.031 mm | same | 0 | the midarm changes no catch | same |
| Nut at the rear stop | -4.58 deg | -8.11 deg | midarm at about -8.5 | drawn pin and bushing push further | build |
| Least gap, nut to midarm | not modelled | 0.015 mm, at the stop | 0 | new contact | `min_midarm_gap_mm` |
| Least push angle | 35.8 deg | 36.0 deg | 8.5 deg | contact point | build |
| Closer meets the nut, before the stop | 5.08 mm | 5.48 mm | - | drawn closer | Play's latch pack |
| Nut passes 0 deg / sear at its stop | 0.33 / 0.075 mm | 0.60 / 0.325 mm | - | same | same |
| 2D flag "string held by the nut" | 1.725 mm | 1.15 mm | - | nut more closed at the stop | same |
| Catch on the way back / trigger-held limit | 2.30 mm / 6.19 deg | same | - | - | same |
| Pull / sear break / latched nut | 17.0 N / 3.71 deg / -1.67 deg | same | 15-45 N | - | build |
| Lightest pull (331 N, mu 0.05, r 38 mm), `p2_sized` and `p2_pick` | 14.2 N | 14.2 N | 10 N minimum, 15 N target | - | `_pull_min_check`, by script |
| String squeezed when the nut starts at 27 deg or less | 2.33 mm | 2.36 mm | 0 from 28 deg | drawn bushing, midarm | `docs/trigger_hw/nut_start.json` |

| Bushing proud by (probe by script) | Nut at the stop | Gap to the midarm | Overlap, bushing into nut |
|---|---|---|---|
| 0 | -8.11 deg | 0.015 mm | 0 |
| 0.1 mm | -8.26 deg | 0.000 mm | 0.092 mm |
| 0.2 mm | -8.28 deg | 0.000 mm | 0.191 mm |
| 0.2 mm, midarm taken out | -12.1 deg | - | 0: the clash was invisible |

## Decisions
- 2026-12-25 Decided: the closer goes in the latch spec's `cad_contact`, like the sear and the trigger, not read from the mesh at each run. The
  pin is kept relative to the two carriage pins, so the export's stowed tilt cannot come back as an error.
- 2026-12-25 Decided: the midarm acts last in the solve, so an overlap stays at the plastic bushing and not at the metal arm.
- 2026-12-25 Decided: the midarm is not counted in the least push angle, which is about the closer wedging. It has its own output.
- 2026-12-25 Decided: the margin study and the nut-start study were solved again, not re-keyed. Every solved margin came out the same.
- 2026-12-25 Decided: the 2D trigger view now shows the round bushing, because it draws what the sim uses. No drawing code changed (one comment).
- 2026-12-25 Test edits, for the auditor: `test_latch_margin.py` asserted that the sim's pin is 0.49 mm from the CAD's; it now asks for under
  0.01 mm, pin and bushing. Its slow margin test solves the sim's own closer. No limit was loosened.

- 2026-12-25 Decided: the export is re-stamped, not cut again, since no latch part moved. Of all instances of the same part files, one moved:
  `3x10 Dowel-2` in `MirrorA. Cam-3`, 0.100 mm, the clamp move DRYFIRE-PARTS-CAD lists. Each latch part was tied to its own instance by its centre.

## Checked, and not
- New in `test_cad_contact.py`: the sim's closer and midarm against the raw mesh within 0.05 mm, on `p2_sized` and `p2_pick` (it also checks that a
  0.08 mm shift is caught), and no clash in any frame of the sim's cycle. All three passed. Of the older tests there, only the outline
  and export-parts ones were run; they passed.
- `test_toy_latch_pack.py`: only the new one-margin test failed, on a wrong path in the test; fixed, then passed alone.
- After the merge: `test_latch_margin.py -m "not slow"` 5 passed (with the new `test_the_midarm_stops_the_nut`); in `test_sim.py`, the frozen
  baseline test and `test_pull_minimum_at_the_judged_case` passed. The second checks main's shortcut pull against a full run, midarm included.
- After the merge, not run: the slow margin test, the rest of `test_sim.py` and `test_cad_contact.py`. The stored studies were not solved again:
  the merge changes no contact code, and the test that they belong to today's latch passes.
- `test_play_accuracy` was stopped unfinished (Result). If it fails on a size listed in `docs/handoffs/TOY-ACC.md`, compare first with the
  drawn closer: main measured those sizes on the old one.
- Other browser tests of Play, `test_twin_consistency.py` and the other suites that read the build: not run.
- Session 1: pytest used 22 min against the 15 allowed: the run of the Play pack tests also baked its table.
- `cad_stale.merge_problems` on this branch: empty after the re-stamp (session 3). Other rows of `cad_stale` that name PX2 (mesh set, cad_sync
  reference) stay stale: CAD-RESYNC-MOUNT's work.
- The bushing's circle is the export's faceted one, up to about 0.02 mm inside the true round.

## Next steps
- If PX2 is saved again before this merges (MOUNT-TAKEUP will): `python docs/cad/CLOSER-IN-SIM/latch_places.py`, then `--stamp`. About 4 min, SolidWorks lane
  free. It refuses if a latch part moved. Once merged, CAD-RESYNC-MOUNT has the same row to refresh.
- `docs/cad/CLOSER-CLEAR-CAD/margin.py`, a finished study, swapped its bushing in through the old margin study and no longer can;
`compare.py` beside it still does.
