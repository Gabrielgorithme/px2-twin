# BAL-11 wip (rework after audit BAL-11.1), 2026-12-01 late
Everything is done and committed (cb436bca): code, study, doc, report answering F1-F4 and observations 1, 2, 4.
Package tests: 7 passed (`python -m pytest -q -p no:cacheprovider px2_twin/sims/shot_dynamics/test_losses.py`).
Only missing: the full suite before submit. It was running on WINDER (very slow, ~34 python processes) when the
session ended. Next session: run `python -m pytest -q -p no:cacheprovider` once, replace TESTS_PLACEHOLDER in
ops/reports/BAL-11.md with the result, move this note to ops/reports/_archive/, commit, then
`<helper> submit BAL-11 --by BAL`.
Note: test_long_run_stops_where_the_wrap_table_ends was first written with 2 modes / 4 segments (that run stays
inside the table) and was switched to the nominal options before submission; it is a new test of this rework.
