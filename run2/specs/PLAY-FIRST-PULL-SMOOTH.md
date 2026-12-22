# PLAY-FIRST-PULL-SMOOTH: the first lever pull in Play has no short stutters left

## Why
Gabriel 12-21: "In play mode first contact between carriage and string results in a freeze". PLAY-CONTACT-FREEZE removed the freeze (6 to 10 s when the worker was late); its audit measured two shorter ones left during the first pull.

## Inputs to use, not re-derive
- `docs/handoffs/PLAY-CONTACT-FREEZE.md` and its probe (frame times on a fresh page).
- Audit notes: (a) `px2_twin/web/3d/toy/fe_cand.js` `_start`: posting the second moving record copies its data on the main thread, frames of 107 and 346 ms (postMessage 81 and 301 ms) in 2 of 3 runs, 3 to 4.5 s into the pull. (b) `px2_twin/web/3d/fe_stress.js` `feClosed`: 80 to 100 ms per field when it first lands, frames of 140 to 200 ms, up to 520 ms.

## Lock lines
`run2/lock/2_build.md` (search "Play", "FE").

## Files
- Read: above
- Change: `px2_twin/web/3d/toy/fe_cand.js`, `px2_twin/web/3d/toy/fe_cand_worker.js`, `px2_twin/web/3d/fe_stress.js`, their tests, `docs/handoffs/PLAY-FIRST-PULL-SMOOTH.md`
- Must not change: any stress number, colour or peak position; no visual change

## Numeric rules
- Target of this task, not a sourced limit: the page's own work under 50 ms per frame during the first pull

## Steps
1. Measure today's frames on three fresh pages with the existing probe. Output: longest frame and what fills it, per run.
2. (a) The worker fetches the files itself, or the copy is split over frames. (b) The closed-mesh check is precomputed, or runs in the worker or in slices.
3. Measure again the same way. Output: before and after table; results bit-identical to the synchronous path.
4. A test that fails on today's code, judged on the page's own work per step, not on wall time.

## Done when
No page work over 50 ms in one frame during the first pull in three fresh runs, results identical, the new test red on the old code.

## Size and budget
- Size: 1.25 agent-hours.
- Test budget: 10 min.
- Memory class: browser
- needs_sw: none
- Audit tier hint: full

## Depends on
- PLAY-CONTACT-FREEZE: the worker and slices it builds on.

## Out of scope; stop and park if
A fix that needs a changed stress value or a changed look.
