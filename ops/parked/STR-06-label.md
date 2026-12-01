# STR-06-label

2026-12-01T07:02:20+01:00 by STR

STR-06 acceptance line SUP 06:55 (brace-tension labels): done on task/STR-06, draw_force 1.1.1 labels draw_brace_tension and draw_brace_cable_tension validation_level 'simulated' whatever E_provenance. No test on main or on task/STR-06 pins the old label. One test on the unmerged branch task/CORE-03 does: tests/test_calibration.py::test_measured_E_flips_provenance_on_affected_checks asserts (lv0, lv1) == ('assumed', 'measured') for those two checks and that exactly those two labels move. It will fail when both branches are on main. STR did not edit it (not STR's path, and the task says not to). Question for SUP: CORE-03 rework updates that assertion to the SUP 06:55 decision (labels stay 'simulated'; check_inputs flips), or merge order is otherwise arranged. Request CORE-1796104919 says the same.
