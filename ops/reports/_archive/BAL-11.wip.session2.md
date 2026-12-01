# BAL-11 wip (rework after audit BAL-11.1), session 2026-12-01 ~22:15
Done: losses.py options ringdown / seg_no_push / stop_outside_tables, residual tracked after BAL-03's end, speed
reported at BAL-03's end; model.build_wrap_table(s_min=...) (default -25 unchanged); study jobs for F1 (ring-down on
an s_min -400 table), F2 (EA 75-1200 kN), F3 (no-push), obs 1 (hysteresis 1.2 %), obs 4 (400 gr peaks). Three new tests.
Next: run the study (`python -m px2_twin.sims.shot_dynamics.losses_study out.txt --workers 4 --json x.json`),
archive the old frozen txt to docs/ballistics/_archive, rewrite losses.md sections 6-8 and the report, answer
F1-F4 in the report, full suite, submit.
Key fact: the CellPoly extrapolation of delta past s = -25 mm is garbage (delta -26000 mm at beta 1, s -300), so
every post-departure number past ~13 ms in submission #1 and in the audit's long windows ran on it.
