# EFFORT-EYE-AXLE: the Effort view judges the cable eye on 4777 N and the cam axle on fatigue

## Result (session 1, 2026-12-25)
Status: ready.
- **Cable eye:** judged on 4777 N (assumed), 7200 N named as the other estimate. Dry fire u 0.70 -> **1.06, may break**, the same as DRYFIRE-SETTLE; design shot 0.21 -> 0.32.
- **String eye:** the same check moved it from 6000 N to 3091 N (assumed), DRYFIRE-SETTLE's own basis. Dry fire 0.44 -> 0.85, shot 0.15 -> 0.28.
- **Cam axle:** new bolt-only fatigue row, 526 MPa at 1814.5 N on 951.6 MPa. Design shot u 0.24 -> **0.62**, as SHOT-CORD's table; dry fire stays 0.56 on yield.
- **No skip left** in `test_rows_are_not_below_the_design_table`; the cords are now in that table and test too.
- No load, sim or other row's limit changed. All other parts read the same u in both design cases (compared row by row).
- **Not run to the end:** the browser self-test `test_effort_selftest_p2_pick` (nightly) was stopped at 595 s on a busy PC with no result. Instead the page's own `effort.js`
  was run in headless Edge on the new design-case numbers: colours, tags and the "where parts are judged" text are right (below).
Auditor first: `px2_twin/effort/rows.json` (3 rows), `test_effort.py` diff, the `axle` and `string` entries of `effort_src.py`.

## Numbers
| Part, case | Load | u old | u new | Limit | Label | Source file |
|---|---|---|---|---|---|---|
| Cable eye, shot | 1520 N | 0.211 | 0.318 | 4777 N | load simulated, strength assumed | `docs/ballistics/cord/parts.json` |
| Cable eye, dry fire | 5050 N | 0.701 | **1.057** | 4777 N | same | `docs/dryfire/settle/parts.json` |
| String eye, shot | 880 N | 0.147 | 0.285 | 3091 N | same | `docs/ballistics/cord/parts.json` |
| String eye, dry fire | 2630 N | 0.438 | 0.851 | 3091 N | same | `docs/dryfire/settle/parts.json` |
| Cam axle, shot | 2020 N | 0.240 (yield) | **0.615** (fatigue) | 951.6 MPa | simulated; limit of a sister steel (M2 for ASP23, assumed) | `docs/ballistics/cord/parts.json` |
| Cam axle, dry fire | 4750 N | 0.564 | 0.564 | 3150 MPa | simulated | `docs/dryfire/settle/parts.json` |

- The cable's 1.06 is DRYFIRE-SETTLE's known verdict on rule 28 (real limit: "One accidental dry fire: no yield, no fracture"), now visible on the page; not a new breach.
- The axle line is linear from one solve. AXLE-BEND's run at 10 % more load reads 575 MPa where the line gives 579 (tested).
- **Page, read from `effort.js`:** shot, axle "u 0.62"; dry fire, both cords "u 1.06", over-limit red. String and cable are one part on the page, so both take the worse cord's colour; that was so before.

## Where else 7200 N was the verdict
| Place | Done |
|---|---|
| `docs/twin/effort_model.md`, the table of these rows | both cord rows moved, axle row added (the rest of that table predates CAD-RESYNC-LAST) |
| `docs/strings/BUILD_STRINGS.md` section 6, his workshop sheet: "3481 N, 0.48 of 7200 N" | moved: 5050 N, 1.06 of 4777 N, a dry fire may break a cable |
| Page, panels, scorecard code | no other place holds it |
| Older studies: AS-SIZE, AS-SIZE-FE, TWIN-4, TWIN-PLAN, TWIN-RING, DRY-PAST, `dryfire/rejudge`, `dryfire/sign`, BUILD-STRINGS handoff | history, left as written |

## Test edits, old -> new
- `test_strings_and_pass_through`: 6000 / 7200 N -> 3091 / 4777 N, read from DRYFIRE-SETTLE's table, with its u and the other estimate checked.
- `test_table_has_no_threshold_of_its_own`: list 6000, 7200 -> 3091, 4777.
- `test_rows_are_not_below_the_design_table`: skip removed, "string" added; bounds unchanged. `test_the_design_table_is_the_two_studies_own`: axle and cable added.
- `test_knob_screw_fatigue_is_the_parts_table`: the list of non-7075 fatigue rows gains the axle's. New: `test_axle_fatigue_row_is_the_shot_table`.

## Decisions
- 2026-12-25 Decided: the string's eye moves to 3091 N too; alternative keep 6000 N; why: same source and same method as the cable's 4777 N, and DRYFIRE-SETTLE judges on it.
- 2026-12-25 Decided: AS-SIZE's 6000 and 7200 N stay in the rows as `source_allowable`; why: the test that reproduces AS-SIZE's table still needs them.
- 2026-12-25 Decided: the design table (`effort_src.json`) gains the axle's shot value and the cords, written by its own script; every older number in it came out unchanged.
- 2026-12-25 Decided: the workshop sheet's dry-fire line corrected; why: it told him the cable holds with half its strength to spare.

## Next steps
None.
