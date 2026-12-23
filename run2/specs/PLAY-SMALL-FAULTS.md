# PLAY-SMALL-FAULTS: the page's own animation self-test is green again, and the last known hitch in a shot is gone

## Why
Known since 12-23 00:50, never fixed: `selftest=anim` fails on both builds. `p2_sized` animates 8 parts where the test wants 10 (sear and trigger "frozen" in the part map); `p2_pick` draws a limb 0.55 mm off where the limit is 0.5. And in two runs of PLAY-PROGRAMS (8c6e740e) the stress program `px2-fe-2` was first built by a draw during the shot, which can cost one hitch.

## Inputs to use, not re-derive
- `index.html?build=<b>&selftest=anim`, `px2_twin/web/3d/animate.js`, `docs/handoffs/LIMB-TWIN.md`, commit 69af2a17 (drawn root against simulated root) and 01fb2461.
- `px2_twin/web/3d/fe_stress.js` (`feCompile`, `_compiled`), `test_toy_fe.py::test_fe_programs_do_not_depend_on_the_load_order`.

## Lock lines
DESIGN_LOCK "Gabriel's two rules"; "Tests: who may change what".

## Files
- Change: the page's animation and part map, `fe_stress.js`, tests that add a check, `docs/handoffs/PLAY-SMALL-FAULTS.md`
- Must not change: the 0.5 mm limit, the count of 10 animated parts, the program limit of 4. If one of them is wrong on today's design, write why and leave the change to the coordinator.

## Steps
1. Run the self-test on both builds on today's main; list each failing row with its number. Output: table.
2. Sear and trigger: are they really still in `p2_sized`'s timeline, or is only the part map wrong? Fix what is wrong.
3. Limb of `p2_pick`: where along the limb and at what draw the 0.55 mm is, and which side is wrong (mesh, bend, reference). Fix it there.
4. `px2-fe-2`: built ahead of the shot like its siblings; a test that fires a shot and counts programs built after the trigger breaks (zero).
5. The self-test joins the nightly or slow tests, so it cannot stay red unseen.

## Done when
`selftest=anim` passes on both builds with its limits as they are, no stress program is first built during a shot, and both are covered by a test the run executes.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 25 min
- Memory class: browser
- needs_sw: none
- Audit tier hint: full

## Depends on
- nothing open

## Out of scope; stop and park if
Speed work, new features.
