# TOY-LOADS-MAX: with the trigger still, Play shows the larger of the pull and return loads

## Result (session 1, 2026-12-22)
Status: ready.
With the string on the nut and the trigger still, Play now feeds the effort rows and the FE colours the larger of the
trigger pack's pull and return loads, separately for the nut-sear and the sear-trigger contact. Before, it used the pull
sense and called it a bound, which it was not: the return sense is higher at the nut-sear contact below 2.19 deg (up to
1.10 x) and at the sear-trigger contact above it (up to 1.28 x). Shown = max at all 251 pack rows up to the break
(p2_sized), and the new test fails at all 251 when the pull row alone is used.
No u goes over 1. The highest u on a row fed by these two loads is 0.552 (nut_riser_fatigue), unchanged; the old rule only
under-showed at some angles (release dowel bending: lowest 0.322 before, 0.412 now).
Audit first: `trigLoadsStill` in `toy/trigger.js`, its use in `toy/mode.js` `liveLoads`, and
`test_toy_loads.py::test_trigger_still_loads_are_the_larger_sense`.

## Numbers
p2_sized, string 369 N, break at 3.90 deg. All simulated (latch_contact statics, friction assumed).

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Pack rows compared (up to the break) | 251 | all | shown / max differs by 0 | simulated | `audit_out/toy_trigger_still.json` (written by the test) |
| Nut-sear, largest max / pull | 1.10 (141 rows, 0 to 2.19 deg) | - | - | simulated | same |
| Sear-trigger, largest max / pull | 1.28 at 3.89 deg (110 rows, 2.19 deg to the break) | - | - | simulated | same |
| Nut-sear shown while still | 564 N at every angle (pull alone: 510 to 564) | - | - | simulated | same |
| Sear-trigger shown while still | 194 to 206 N (pull alone: 152 to 206) | - | - | simulated | same |
| Highest u of the rows these loads feed | 0.552, nut_riser_fatigue (before: 0.552) | 0.85 | 0.552 | simulated | rows.json on the loads above |
| Release dowel bending, over the travel | 0.412 to 0.436 (before: 0.322 to 0.436) | 0.85 | 0.436 | simulated | same |

The highest u of any part in these states is 0.940, the same with the old and the new rule: it comes from a row these two
loads do not feed, so this task does not touch it.

## Decisions
- 2026-12-22 Decided: the maximum is taken per contact, not one sense for both; the larger sense differs between the two
  contacts at every angle, so a single sense could not be the bound. The pair is therefore an envelope, not one friction state.
- 2026-12-22 Decided: "still" is speed 0, as before: held by the finger (checked in Play's own loop at 1.98 deg) or
  stopped by friction. A moving trigger keeps the sense of its motion, unmarked (tested at every row).
- 2026-12-22 Decided: the untouched trigger at rest keeps latch_contact's own values (another state in the spec's terms).
- 2026-12-22 Decided: the marker's text, the `PLAY_LOADS` table and the one wrong row in `TOY-LOADS.md` say "larger of the two".

## Tests
`test_toy_loads.py -k "still or pure or name_map or default"`: 4 passed. The new test with the pull row alone put back:
failed, 251 mismatches; code then restored. `test_line_endings.py`: see the closing block. The long `test_toy_loads`,
first-pull and first-contact tests were not run here (left to the orchestrator).

Rework 1 (merge suite): `test_toy_shell.py::test_toy_warm_starts_the_lever_bake_once` failed once in the merge suite (0 idle
cores). Run alone on this branch, unchanged: 5 of 5 passed (5 runs cannot exclude a rare failure). It tests the server's
bake queue (`px2_twin/api/toy_bake.py`), which this branch does not touch. Likely cause: the test waits for the pack file to
exist, then asks for its status once; if another process holds the new file at that moment (`_readable` names a virus scan),
the status is "baking" until the next poll. Reproduced by holding the file open on purpose (2 of 2): exists, "baking", one
bake started; "ready" on release. What held it in the suite was not observed. No code or test changed here.

## Next steps
None for this task. Proposed to the coordinator: let that test poll the status until "ready" within its 60 s, still
requiring one bake.
