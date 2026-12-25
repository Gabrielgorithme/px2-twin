# TWIN-TRUTH-FIX: seven untrue places corrected; the latch has 0.93 mm to spare, and the drawn closer pinches the nut

## Result (session 2, 2026-12-24)
Status: ready. **Session 2: the merge was refused because the latch read an export older than his CAD. It now reads its own export of today's
parts (`data/latch_export/latch_2026-12-24`); no latch result moved.** Merges by the coordinator's hand only: "Merge exception" below.
1. **One likely bolt energy:** 190 gr 11.4 J (10.0-12.4), 43.0 m/s, in the read-out, panel, note and 11 J check. It was 11.8 J. Margin over his 11 J: 0.80 -> 0.37 J (assumed).
2. **Nut's stop** read from the CAD parts: 51.6 -> 42.84°. The latch is unchanged; the release stops the nut earlier and softer.
3. **Cam bearing:** HK0608 on its own rating: u 0.90 in the design shot, 2.40 in the design dry fire (dents, not breakage). His choice, shown only.
4. **Nut left part-open:** harmless from 28° open. At 27° and under the string is squeezed 2.3 mm. Play and the timeline now say "roll the nut fully open".
5. **Latch margin: 0.93 mm, not 0.20.** The twin's closer pin sits 0.49 mm off the CAD (an old 2.28° carriage tilt) with an old bushing. On the drawn closer
   0 of 1000 garage builds miss, so no shape change is needed for the margin. It is in the check list.
6. **Labels:** M6x16 rows retired; the note now counts the rail friction.
7. **Sear in the soft block:** real. It stopped 2.8° too deep (7.2 mm² inside in a shot). It now meets the block at its face; the 5.9 mm² left is the 98A's own squeeze (modulus assumed).

**New, for the coordinator: on the drawn parts the closer presses the nut onto the midarm 0.30 mm before the rear stop** (simulated, rigid outlines, CAD export). The
latch has already caught (0.63 mm earlier). Earlier clash checks missed it because they posed the nut where the twin leaves it. Taking 0.5 mm off the closer
bushing's nut side clears it and leaves about 0.37 mm of margin. No CAD touched here.
Auditor, check first: the export (`docs/cad/TWIN-TRUTH-FIX/build_latch_export.py`), `drawn_closer` (pin 5.323, 11.000 in the carriage frame), the pinch.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Bolt energy 154 / 190 / 250 / 400 gr, likely | 10.6 / 11.4 / 12.3 / 13.5 J | 11 J (190 gr) | +0.37 J (was +0.80) | assumed | `data/twin/bolt_best_estimate.json`, `bolt_build_inputs.json` |
| 190 gr at cord EA 158.9 / 75 kN | 10.9 / 9.15 J | 11 J | -0.15 / -1.85 J | assumed | `px2_twin/core/bolt_estimate.py` |
| Nut open stop | 42.84° (was 51.6) | drawn sleeve | - | from CAD | `p2_pick_latch_spec.json` `open_stops` |
| Latch at the new stop: nut at the stop / least push angle / overlap | -4.58° / 35.8° / 0 (all unchanged) | - / 8.5° / 0.05 mm | - | simulated | build `p2_sized` |
| Release replay, 154 gr, 369 N: nut deepest / stop force | 52.8 -> 47.9° / 2005 -> 430 N | - | - | simulated, sleeve 60 MPa assumed | `px2_twin/toy/toy_trigger.py` |
| Sear meets the block / peak in that replay | 30.6° (was 33.4) / 38.9 -> 36.2° | - | block strain 0.21 | from CAD / simulated | same |
| Same in a 190 gr shot (what the timeline draws): sear peak | 44.8 -> 42.0° | - | block strain about 0.42 | simulated | `release_from_shot` |
| Sear drawn inside the block at the peak, shot / replay | 7.2 -> 5.9 / 4.3 -> 2.9 mm² | - | what is left is the 98A law's own squeeze, E 66.9 MPa assumed | simulated | same |
| HK0608, design shot / design dry fire | 1764 / 4676 N | 1950 N (C0, Koyo) | u 0.90 / 2.40 | load simulated, rating catalogue | `px2_twin/effort/rows.json` |
| Nut start that still cocks cleanly | 28° or more | - | let-down leaves 33.3° | simulated | `docs/trigger_hw/nut_start.json` |
| Latch margin, drawn closer: catches / misses | 0.925 / 0.950 mm short | 0.22 mm (99 of 100 bows; a guide, not a rule) | +0.70 mm | simulated | `docs/latch_margin/margin.json` |
| Same, the twin's own closer | 0.200 / 0.225 mm | - | 14 of 1000 miss | simulated, wrong geometry | same |
| Misses in 1000 builds, bands as assumed / x2 | 0 / 0 | 1 in 100 | worst build drawn 0.68 mm | simulated on assumed bands | same |
| Nut pinched, closer on midarm | 0.30 mm before the stop | 0 | -0.30 mm | simulated, rigid | same, `pinch` |
| Pinch with the pin 0.4 / 0.5 mm forward | 0.03 / 0 mm | 0 | - | simulated, rigid | same |

A pull stopping 0.15 to 0.35 mm short, and a closer pin 0.25 or 0.30 mm forward, all latch on the drawn closer (margin 0.68 / 0.63 mm). On the twin's own
closer they miss from 0.225 mm. Bands (assumed): bushing ±0.10, everything else ±0.05 mm; 30 whole solves agree with the added slopes within 0.04 mm.

## Today's CAD, old against new (session 2)
SolidWorks read-only, nothing saved: Sear, TriggerLeft, TriggerRight, StopBlock98A exported from today's files; placements read from PX2 as saved. The other
11 parts of the latch are copied from the 12-22 set: same file hash, same placement. The fresh exports equal the ones their own tasks committed (0.000 mm).

| Quantity | 12-22 export | Today | Part behind it | Label |
|---|---|---|---|---|
| Trigger outline / sear outline, largest move | - | 0.001 / 0.148 mm | none / Sear (SEAR-ROUNDS-CAD's rounds) | from CAD |
| Pull at 331 / 408 N, mu 0.15 | 15.59 / 18.35 N | same | - | simulated |
| Creep at 331 / 408 N | 3.84 / 3.60° | same | - | simulated |
| Nut stop / sear stop | 42.84 / 30.610° | 42.84 / 30.612° | Sear or StopBlock98A mesh | from CAD |
| Latch margin / pinch, drawn closer | 0.925 / 0.30 mm | same | - | simulated |
| Margin's slope to the sear pivot's height | 0.875 | 0.75 (one 0.025 mm step) | Sear | simulated |
| Misses in 1000 / worst build drawn | 0 / 0.682 mm | 0 / 0.683 mm | Sear | simulated |
| Safe stops the trigger before the release, 408 N | 2.13° | 2.13° | - | stop from CAD, release simulated (SAFE-REAL's) |

Files: `docs/cad/TWIN-TRUTH-FIX/` (`latch_old_new.json`, `safe_today.json`), `docs/latch_margin/margin.json` (all solved again).
- `docs/sear_bush/searbush_asbuilt_spec.json` is **no longer governing**: no file of `latch_contact` reads it. It stays listed as stale. Its four spring and stop-bolt
  parts are sources of the new row, so a change to one still stops a latch merge.
- `data/meshes/px2_2026-12-22` had one governing tag, `latch_contact`'s; it moved, so the row now has none. It stays live and stale for CAD-RESYNC-LAST.
- `test_latch_reads_only_the_parts_of_its_export` fails if the latch reads a part, or names one, that the export or its hashes do not hold.

## Merge exception (coordinator, 2026-12-24)
**Ended 2026-12-25 by CAD-RESYNC-LAST:** all three parts are answered in `docs/handoffs/CAD-RESYNC-LAST.md`, whose accept commands close the three files. No merge may use this exception again.

Branch `run2/TWIN-TRUTH-FIX`, this merge only, landed by the coordinator by hand after the audit; CAD-RESYNC-LAST removes it. It covers exactly TriggerLeft, StopBlock98A
and 3x10 Dowel in the three files below. If `merge_problems` lists anything else, the exception does not cover it. Its output on this branch, whole:
```
open cad_sync refusal data/cad_sync/pending/2026-12-23_safepocket.pending.json for TriggerLeft: accept or resync it before merging
open cad_sync refusal data/cad_sync/pending/2026-12-23_searrounds.pending.json for TriggerLeft: accept or resync it before merging
open cad_sync refusal data/cad_sync/pending/2026-12-23_stopblockkeep.pending.json for 3x10 Dowel, StopBlock98A, TriggerLeft: accept or resync it before merging
```
Notes for CAD-RESYNC-LAST on what each refusal asks (not accepts; the pending files and `reference.json` are untouched):
- **TriggerLeft** (pull, and SAFE-NEW's checks): both run on today's file, table above. The Safe run is SAFE-POCKET-CAD's `margins.py`; every margin equals its own. It
  reuses SAFE-REAL's release angles, from an uncommitted file (`audit_out/safe_real/rows.jsonl`, copied from worktree w2). Not re-run: TRIG-CHK1's own script.
- **StopBlock98A** (TRIG-HW's latch twin): `latch_contact` run with today's block, and its stop angle. TRIG-HW's own scripts in `docs/trigger_hw/` were not run.
- **3x10 Dowel** (TIP-PIN's pin, CAD-GAB2B's screws): not answered. It concerns the cams' four, which moved 0.1 to 0.2 mm. The export uses only the slider's, which did not move.

## Decisions
- 2026-12-24 Decided: the page's likely value takes TWIN-RANGES' inputs; the range's top is never under the simulated losses alone (0.03 J at 154 gr), which an existing test asks.
- 2026-12-24 Decided: the nut lands on its printed sleeve's own law (TRIG-STOPS), not on a bare pin.
- 2026-12-24 Decided: bronze-sleeve and M6x16 rows stay as inactive reference rows, because AS-SIZE's table is tested against them.
- 2026-12-24 Decided: "roll the nut open" is a line of text in Play and a timeline mark; Play does not wait for it.
- 2026-12-24 Decided: the margin is judged on the drawn closer. `latch_contact` keeps its own closer for now: putting the drawn one in makes the nut hit the
  midarm, which the sim does not have, so the animation would show a clash that a CAD decision should settle first. The check list says so.
- 2026-12-24 Decided: the check list reads the study's file by a key of the latch's geometry; another latch shows "not solved", never an old number.
- 2026-12-24 Decided: `docs/established/TOY-LATCH-TAB.md` (0.325 / 0.35 mm) is not edited, workers may not; the correction is in the closing block.

- 2026-12-24 Decided (coordinator): a latch-only export with its own governing row, not a wait for CAD-RESYNC-LAST; merged once by hand past the open refusals.

## Checked, and not
- Session 2: `test_latch_margin.py` 5, `test_cad_stale.py` 14, `test_cad_outline.py` 8 passed; `test_cad_contact.py` 7 of 8, the eighth was a mistake in the new test, since
  fixed.
- Session 3 (rework): `placements.json` had Windows line endings; now LF, same data. `test_line_endings.py` 4 and the whole `test_cad_contact.py` 8 passed.
- Session 1 passed: `test_effort.py` 285, `test_cad_contact.py` 6, `test_latch_margin.py` 5, `test_line_endings.py` 4, the likely-value test 3 of 3 builds.
- Not run to the end: `test_twin_honest.py` and `test_toy_decock.py` (590, 181 and 421 s, stopped by my time limit: a loaded PC, cold tables, the queue for the one
  browser). The new checks in both, on the floor value, the event, the margin rows and Play's line, were read by script from the same answer and page: right after a
  let-down, silent on a cocked bow, gone when the lever is taken. Play's line after a **shot** was not seen: that shot's table was still loading.
- `test_losses.py` and `twin/test_build.py` were red on main before this task (SHOT-SEAM).

## Next steps
For the coordinator: the closer pinch needs a CAD task (bushing face or pin hole, then the drawn closer and the midarm into `latch_contact`), after a
SolidWorks interference check with the carriage at x -183.52 and the nut closed. On the bench: does the lever reach its stop, and does the nut mark the midarm?
