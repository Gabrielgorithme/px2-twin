# Spec for TWIN-FIX3: three places where the twin disagrees with later work (Gabriel 12-10)

Added 2026-12-10 by the coordinator. The approximations review (`C:\PX2work\run2_state\APPROXIMATIONS_2026-12-10.md`)
found three mismatches, and Gabriel said "Queue a task to fix the three things".

## 1. Front-page build: p2_pick → p2_sized
- Today: `px2_twin/twin/service.py:37` `DEFAULT_BUILD = "p2_pick"`, and `px2_twin/api/server.py:84` redirects the front page
  to `?build=p2_pick`. Many API defaults are also `build: str = "p2_pick"`.
- p2_pick carries the 300 kN placeholder string EA, 5.0 g/m strings and the Ø3 centreline. `p2_sized` carries the BCY
  sizing: EA 222.5 kN, real string masses.
- Known effect: 331.1 → 317.6 N, 15.108 → 14.554 J, 50.32 → 48.x m/s (STR-MODEL decision 2).
- Make p2_sized what the twin opens with and what the default API build is (Gabriel 12-10, DESIGN_LOCK §1).
  - Keep p2_pick selectable.
  - Before changing, find every place that relies on p2_pick being the default:
    - FE fields keyed to a build;
    - the FE export;
    - warm and build caches (`conftest.py` `wait_build("p2_pick")`);
    - perf baselines;
    - drift;
    - the dashboard;
    - the Build selector labels;
    - `run_info`, `latch_geometry`, `mechanism_geometry`.
  - Say what you did with each.
- Tests that name p2_pick on purpose keep it. Only tests that check "the default" move.
- **Do not** loosen any budget. If the perf test's warm build changes, its baseline must be reproduced, not edited by
  hand. If that would change a test's thresholds, stop and hand in (the coordinator asks Gabriel).
- Twin look unchanged (DESIGN_LOCK §1): numbers change, layout and colours don't.
- State every headline number on the front page before and after.

## 2. Carriage seat: string leaves the carriage at y ±10 mm, the CAR-W CAD tooth is at y ±3.9–5.9 mm
- Source: `docs/handoffs/TWIN-SNAP.md:131-137`, the CAR-W established facts and CAD.
- Find where the sims place the string's carriage contact: rear-stop force, hand/cocking force, cocking strain.
- Measure the tooth position from the CAR-W data in the repo; no SolidWorks is needed if the repo has it.
- Update the sims to the CAD contact.
- State before/after for rear-stop force, hand force, cocking strain and any margin that uses them.
- Reference point: on the old build, the hook band moving 8.1 → 10.0 mm moved the rear-stop force from 572.9 to 600.8 N.

## 3. Carriage side load: twin 197.5 N vs CAR-W audited 142.9 N
- Find where each comes from, which load case and which definition, and which is right for the current build.
  Show both derivations.
- If the twin's is wrong, fix it. Either way, re-check the carriage joint's preload margin (1.03 now) with the right load.
- If the margin goes under 1.0, say so plainly in the handoff's first lines. Do not change the CAD or the screws;
  that is Gabriel's call.

## Rules
- Labels stay honest: simulated / measured / assumed.
- No threshold, check or test is loosened.
- Frozen files stay frozen.
- p2_pick's own numbers stay byte-identical, except where item 2 or 3 changes them deliberately; then state it.

## Acceptance
- The twin opens on p2_sized, with p2_pick still selectable.
- The carriage seat matches the CAD, with before/after numbers.
- The side load is reconciled and the joint margin re-checked.
- `docs/handoffs/TWIN-FIX3.md` has a `## Decisions` section and before/after tables for all three items.
