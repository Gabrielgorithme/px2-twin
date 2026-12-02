# CORE-37 Register the bolt sim's CAD inputs in core/validation.py CAD_INPUTS
Branch `task/CORE-37`, 2 commits on top of main `0ad332bd`, 2026-12-02. Alternative branch: `alt/CORE-37/b`.

## Result
`px2_twin/core/validation.py` now has `CAD_INPUTS["bolt"]`. It uses the patterns from request CORE-1796168982: `data/cad_snapshots/2026-12-01_asbuilt.json` (design.NUT_SNAPSHOT, NutV2 `latch_polygons`) and `data/cad_exports/*{mass_properties.json}/**`, which is the folder rule `shot_energy.masses.latest_cad_export()` reads and the same pattern as shot_energy. The entry is added only while `px2_twin/sims/bolt/sim.py` exists. A plain entry fails the coverage test on main (see Acceptance). On the scratch merge (main + this branch + task/BAL-05), the bolt fingerprint has 103 files:
- the snapshot;
- every file of each export folder holding `mass_properties.json`, including `2026-11-30_v1/transforms.json`, `meshes/BoltGuide__Default.stl` and `meshes/BoltSpring__Default.stl` (checked against `transforms.json`).

That set is exactly shot_energy's set plus the snapshot.

Also fixed while there: `docs/core/validation.md`, "What the flag does not see", now lists that bolt reads `docs/strings/cad_string_path_metrics.json` (design.STR11_METRICS, STR-11 output). That file is neither code nor CAD, so a change to it moves bolt results without changing the flag. Follow-up filed as request SUP-1796171618.

## Acceptance
| # | Line | Result |
|---|---|---|
| 1 | Entry `"bolt"` with the asbuilt snapshot and the newest-export glob | PASS. Same globs as the request. No Bolt component exists in export `2026-11-30_v1`'s `transforms.json`. BoltGuide-1 and BoltSpring-1 meshes are both in the fingerprint. |
| 2 | `test_cad_inputs_cover_the_cad_files_sims_name` on main with the entry | PASS on branch `task/CORE-37` (main + this): `python -m pytest -q tests/test_validation.py` gives all pass. `CAD_INPUTS` keys on main: latch_contact, shot_dynamics, shot_energy, stow_kinematics. The guard keeps bolt out because the package is absent. |
| 2 | Same test on the scratch merge main + task/CORE-37 + origin/task/BAL-05 (`77ca633f`), merge `7dd8fb48`, no conflicts | PASS: `python -m pytest -q tests/test_validation.py px2_twin/sims/bolt` gives all pass. `CAD_INPUTS` keys: bolt, latch_contact, shot_dynamics, shot_energy, stow_kinematics. |
| 3 | Other tests objecting to an entry for a package not on main | One test objects: the same test's last line, `assert set(V.CAD_INPUTS) <= set(ups)`. With a plain entry (alt b) on main it fails with `Extra items in the left set: 'bolt'`. Resolved by the folder guard (alt a), without editing the test or its check. `test_cad_inputs_match_the_registry_patterns` skips sims not in the registry, so it does not object. No existing `CAD_INPUTS` entry or test was changed. |
| 4 | Full suite green | NOT RUN here, as lane.md now says (2026-12-02 rule change, commit 6b5beec on main): the single full run happens in `merge-audited` on MSI. Targeted set on `task/CORE-37`: `python -m pytest -q tests/test_validation.py tests/test_drift.py tests/test_line_endings.py tests/test_golden.py` gives 101 passed, exit 0. |

A first full-suite run started before the rule change was stopped at the 10-minute background limit, still all dots at that point.

In the first targeted run, `tests/test_golden.py::test_finer_steps_and_string_continuity` failed once, at line 90: `res.timings_ms["slider_beam"] < 100.0`. That is a wall-clock assertion, and Winder was CPU-loaded by other lanes. The test passed alone twice and in the rerun of the whole set. This diff touches no sim or engine code (`git diff 0ad332bd --stat`: validation.py +13, validation.md +1), so the failure is load, not this change. It is reported here so the auditor sees it.

## Assumptions
None numeric. The bolt package's CAD reads were found by grep of `origin/task/BAL-05:px2_twin/sims/bolt` (design.py, sim.py, study.py, rail_study.py). It reads:
- `NUT_SNAPSHOT`, the 2026-12-01_asbuilt snapshot;
- `latest_cad_export()` (BoltGuide-1, BoltSpring-1 meshes and `transforms.json`);
- `load_snapshot()`, the engine snapshot, which the registry's `cad_snapshot_audited` already fingerprints;
- `STR11_METRICS`, which is not CAD (see Result).

## Alternatives considered
| | a: entry added when `sims/bolt/sim.py` exists (picked, `task/CORE-37`) | b: plain entry in the dict (`alt/CORE-37/b`) |
|---|---|---|
| Coverage test on main | pass | **fail**: `'bolt'` not a discovered sim |
| Coverage test on main + BAL-05 | pass | pass (same `CAD_INPUTS` content) |
| Merge order | any | must merge with or after BAL-08/BAL-05 |
| Stale-entry detection | a renamed bolt sim still fails the test (guard is on the folder). Only a deleted folder drops the entry, and then there is no sim to fingerprint. | full |

Pick a: it meets line 2 on main without touching the test. Once the package is on main the guard is inert. Folding it into the dict is part of request SUP-1796171618. Decision logged (CORE).

## What I did not do or check
- I did not run the full suite, on this branch or on the scratch merge (lane rule as of 2026-12-02). On the scratch merge I ran only `tests/test_validation.py` and `px2_twin/sims/bolt`. The merge step runs it on MSI.
- I did not run alt b on the scratch merge. It gives the same `CAD_INPUTS` dict there as alt a, so the result is the same by construction.
- I did not reseed `data/validation.json`. bolt has no audit yet, and `merge-audited` seeds at merge.
- I did not add a fingerprint for non-CAD data inputs (STR11_METRICS). It is documented and requested instead.

## For the next lane
- BAL-08 and BAL-05 can merge after this branch. Nothing for BAL to change.
- If a future bolt export layout drops `mass_properties.json`, `latest_cad_export()` and this pattern both stop seeing it. They stay consistent.
