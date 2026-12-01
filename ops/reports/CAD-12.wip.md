# CAD-12 wip (session 1, 2026-12-01, MSI)

## Done
- All SolidWorks reads are done and committed in `data/cad_exports/2026-12-01_CAD-12_raw/` (12 part documents, read-only, mtimes unchanged; deps.json; trigger_sections_extra.json). **No further SolidWorks work is needed.** The lock is released.
- Builder `data/cad_exports/tools/build_cad12.py` (+ `cad12_geom.py`): 150/150 checks. The snapshot `data/cad_snapshots/2026-12-01_asbuilt_3.json` rebuilds byte-identical from `git archive HEAD data` (sha256 0dce708d…).
- Doc `docs/cad/CAD-12_latch_read.md`, figures in `docs/cad/CAD-12_figures/`, report `ops/reports/CAD-12.md` (complete except the pytest line, which is marked PYTEST_RESULT).
- Requests filed: TRIG-1796122867, VIS-1796122873, SUP-1796122879 (pivot screws reach no thread), CORE-1796122930 and CORE-1796123591 (classify the new files).

## Why not submitted
`python -m pytest -q -x` fails in `tests/test_drift.py`: `test_cli_exit_codes`, `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, `test_missing_positions_file_is_a_failure_not_a_skip`, `test_unparsable_snapshot_is_exit_2` and `test_quoted_matches_are_tagged_in_the_cli`. In each, the drift CLI exits 3. The cause is the two new entries, which are not classified in `px2_twin/core/drift.py` (CORE's path, not mine): `KNOWN_SNAPSHOTS['2026-12-01_asbuilt_3.json']` and `KNOWN_EXPORTS['2026-12-01_CAD-12_raw']`. Check with:
`PY -c "from px2_twin.core.drift import unclassified_exports, KNOWN_SNAPSHOTS, SNAPSHOTS_DIR; print(unclassified_exports(), [p.name for p in SNAPSHOTS_DIR.glob('*.json') if p.name not in KNOWN_SNAPSHOTS])"`
Before this run, the first 224 tests passed. I did not change the test or drift.py. Request CORE-1796123591 asks CORE to pre-register both files, as it did for CAD-09.

## Next session
1. Check whether `origin/main`'s `px2_twin/core/drift.py` lists both names. If it does, merge `origin/main`.
2. Run `PY -m pytest -q`. Replace `PYTEST_RESULT` in `ops/reports/CAD-12.md` with the result.
3. Run `PY data/cad_exports/tools/build_cad12.py` again; it must print 150/150 and leave the file unchanged.
4. Commit and run `submit CAD-12 --by CAD`.
5. If CORE has not acted, do not edit drift.py and do not move the outputs to dodge the gate. Leave this note and end the session, or park the task if it is the fourth session.
