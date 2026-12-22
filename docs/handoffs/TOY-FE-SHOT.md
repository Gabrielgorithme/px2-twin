# TOY-FE-SHOT: Play showed eight parts at a fixed load while their data loaded; now they wait for it, then follow the load

## Result (session 1, rework 1, 2026-12-22)
Status: ready. `test_toy_fe.py` 5 passed on the final code (508 s), every assertion as it was.
- The page was wrong, not the test. No test, tolerance or registry entry was touched.
- Cause: merge 20398f6c (PLAY-FIRST-PULL-SMOOTH, 12-22 14:03) cut loading into small steps in one queue (bfca215e,
  1cec5d7b). The second data set a part needs to follow the load then came seconds after its field, and Play drew the
  field at its reference load meanwhile. Parent f0253a85: 0 mismatches.
- Two groups. Risers and rear limb holders (`_attachBasis`), the reported failure. Mid and outer plates
  (`_attachMoving`), found in the rework: same fault on main at half draw, hidden behind the first failing assertion.
- What Gabriel would have seen since 14:03, only soon after opening Play: riser u 0.067 (0.21 live at one frame read) and
  holders 0.39 (0.26 live) for 3.5 to 4.7 s of a shot; plates at their cocking load for 1.0 to 2.8 s of a pull.
- Fix (`fe_stress.js` only): in Play such a part keeps the existing "still loading" grey until that data lands, and the
  data loads first. A failed tensor download is now asked again (coordinator's lead; a real gap, not the cause).
- `test_play_accuracy`: 1 passed (713 s) before the rework's plate change, on a PC that was not quiet (mostly about 100 %).
- Not hidden: first pulls still have frames over 50 ms, with and without the fix; see Numbers.
- Auditor first: `waits` in `paint()`, `_attachBasis`, `_attachMoving`.

## Mismatches before the fix
Test's own steps, state `shot_running`; the other six states had none. Same eight as on main (12d116bb).

| Part | Status shown / expected | Scale shown / expected | u at reference load |
|---|---|---|---|
| RiserLeft#1 | not_scalable / scaled | 1 / 1.427815 | 0.0674 |
| RiserRight#1 | not_scalable / scaled | 1 / 1.427815 | 0.0676 |
| RearLimbHolder#1 | not_scalable / scaled | 1 / 1.427815 | 0.390 |
| RearLimbHolder#2 | not_scalable / scaled | 1 / 1.427815 | 0.389 |

## Numbers
Times measured 2026-12-22 in headless Edge; u values simulated. "Real card" is D3D11 with the page's own clock, bolt loaded
and fired as soon as Play is ready. Session scripts, not committed.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Mismatches, test's steps, f0253a85 / 20398f6c on / fixed | 0 / 8 / 0 | 0 | met | measured | `test_toy_fe`, session script |
| Riser and holders at the first shot frame there, fixed | drawn at live scale, not grey | - | - | measured | session script |
| Riser and holders at reference load, before (2 pages) / fixed (3) | 3.5 to 4.7 s / 0 s | 0 | met | measured | session script |
| Same parts, live colours after firing, still loading, before / fixed | 6.9 to 8.1 / 3.6 to 4.4 s | - | - | measured | same |
| All 8 tensor files cut short once, fixed | all four live at 5.6 to 5.8 s | recovers | met | measured | same |
| Plates at reference load, half draw at once, before / fixed (9 pages each) | 1.0 to 2.8 / 0 s | 0 | met | measured | same |
| Plates, live colours after, before / fixed (6 pages each, alternating) | 2.8 to 6.0 / 2.9 to 4.8 s | - | about equal | measured | same |
| Shader builds / uploads / programs added, scripted session | 0 / 0 / 0 | 0 | met | measured | `test_toy_fe` |
| First pull, pages with a frame over 50 ms, before / fixed (alternating) | 2 of 6 / 3 of 6 | 0 (task target) | both missed | measured | `checks/play_contact_probe.py --case at_once --no-profile` |
| Same, longest frame, before / fixed | 76.8 / 89.0 ms | 50 ms | both missed | measured | same |
| Same, page's scripts only, longest, before / fixed | 45.1 / 47.2 ms | 50 ms | 4.9 / 2.8 ms | measured | same |

First pulls: most of each worst frame is the browser's own work with no page script running (46.8 ms before, 47.5 ms fixed). Six pages
each show no clear slowdown, not that there is none. An earlier batch without the plate change gave 5 of 9 before, 3 of 9 fixed.
`test_first_contact_does_not_freeze` 2 passed on the final code. `test_first_pull_loads_in_steps` was not run (test budget).

## Decisions
- 2026-12-22 Decided: wait in grey; alternative: keep the reference picture with its note; why: a colour that is not the shot's stress breaks rule 1, and this grey is already what a loading part shows.
- 2026-12-22 Decided: only in Play; why: the timeline page and its self-check (`fe_check.js`) use the noted reference picture on purpose.
- 2026-12-22 Decided: tensors and moving lines go first in the loading queue, in steps of the same size; why: a shorter wait without bigger steps.
- 2026-12-22 Decided: up to 6 more tries for a failed tensor file, as the moving plates have; after that the reference picture with its note, as before.

- 2026-12-22 Decided (rework): the plates wait only while they carry a live load; at rest their colours are right without that data.

## Next steps
None in this task.
