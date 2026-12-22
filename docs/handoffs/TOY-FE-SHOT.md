# TOY-FE-SHOT: Play showed four parts at a fixed load early in a shot; now they wait for their data and follow the shot

## Result (session 1, 2026-12-22)
Status: ready. `test_toy_fe` itself has no completed run on the fix yet: the orchestrator's run decides.
- The page was wrong, not the test. No test, tolerance or registry entry was touched.
- Cause: merge 20398f6c (PLAY-FIRST-PULL-SMOOTH, 12-22 14:03). The two risers and the two rear limb holders need a second
  set of files (stress tensors) before they can follow the load. That merge cut the loading into small steps in one
  queue (`fe_stress.js` `_basisRec`, `_attachBasis`; commits bfca215e and 1cec5d7b), so the tensors came seconds after
  the field, and Play drew the field at its reference load meanwhile. Its parent f0253a85 gives 0 mismatches.
- What Gabriel would have seen since 14:03, only in a shot fired soon after opening Play: those four parts frozen for
  3.5 to 4.7 s, riser u 0.067 (0.21 live at one frame read, so too low), holders 0.39 (0.26 live, too high). The part
  panel did say "basis tensors not loaded, shown at its baked load". Afterwards the colours were right.
- Fix (`fe_stress.js` only): in Play such a part keeps the existing "still loading" grey until its tensors land, and
  the tensors load ahead of the other work. Also fixed: a failed or short tensor download was never asked again
  (coordinator's lead; a real gap, not this failure's cause).
- Not hidden: 3 of 9 first pulls with the fix had a frame over 50 ms (worst 90.5 ms), 5 of 9 without it (worst 75.7 ms).
- `test_toy_fe`: my one run was cut off by my own 595 s limit with no verdict. The test's Play steps, run by a script with
  its own checks, give 0 mismatches twice and clean counters. Its parts 1 to 3 (maths against the server) were not re-run.
- `test_play_accuracy`: 1 passed, 713 s. The PC was not quiet (33 to 66 % at the start, then about 100 %), so it passed under
  harder conditions than asked; the earlier websocket timeout did not come back in this one run.
- Auditor first: the new block in `paint()` and `_attachBasis`.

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
| Mismatches, test's steps, f0253a85 / 20398f6c on / fixed | 0 / 8 / 0 and 0 | 0 | met | measured | session script with the test's `_play_check` |
| Fixed: state of the four parts at the first shot frame there | drawn at live scale, not grey | - | - | measured | same |
| Reference load on screen, real card, before, 2 pages | 3.5 to 4.7 s per part | 0 | missed | measured | session script |
| Same, fixed, 3 pages (1 loading at the shot, 2 already loaded) | 0 s | 0 | met | measured | same |
| Live colours after firing, parts still loading, before / fixed | 6.9 to 8.1 / 3.6 to 4.4 s | - | - | measured | same |
| First answer of all 8 tensor files cut short, fixed | all four live at 5.6 to 5.8 s | recovers | met | measured | same |
| Shader builds / uploads / programs added, scripted session | 0 / 0 / 0 | 0 | met | measured | test's `COUNT_JS` |
| First pull, pages with a frame over 50 ms incl. browser's own work, fixed / before | 3 of 9 / 5 of 9 | 0 (task target) | both missed | measured | `checks/play_contact_probe.py --case at_once --no-profile` |
| Same, longest frame, fixed / before | 90.5 / 75.7 ms | 50 ms | both missed | measured | same |
| Same, page's scripts only, longest, fixed / before | 43.1 / 67.2 ms | 50 ms | 6.9 ms / missed | measured | same |
| `test_play_accuracy` | 1 passed | pass | - | measured | pytest, 713 s |

First pulls: 3 then 6 pages per version, in blocks, with other jobs loading the PC unevenly. That shows no clear slowdown,
not that there is none. The fixed code's three long frames (62.8, 83.3, 90.5 ms) held 33 to 58 ms of the browser's own work
with no page script running, up to 28 ms in the old code's; the cause of that difference is not known.

## Decisions
- 2026-12-22 Decided: wait in grey; alternative: keep the reference picture with its note; why: a colour that is not the shot's stress breaks rule 1, and this grey is already what a loading part shows.
- 2026-12-22 Decided: only in Play; why: the timeline page and its self-check (`fe_check.js`) use the noted reference picture on purpose.
- 2026-12-22 Decided: tensors go first in the loading queue, in steps of the same size; why: halves the wait without bigger steps.
- 2026-12-22 Decided: up to 6 more tries for a failed tensor file, as the moving plates have; after that the reference picture with its note, as before.

## Next steps
None in this task. If `test_toy_fe` fails at the orchestrator, start from `audit_out/toy_fe_report.json`, `play_errors`.
