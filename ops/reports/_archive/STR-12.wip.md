# STR-12 wip (rework 1, session of 2026-12-01 afternoon, WINDER)

State: rework done and committed (HEAD 98fc0b9 or later, pushed to origin task/STR-12). Report `ops/reports/STR-12.md` is final except its last line (full suite result). NOT submitted.

Done:
- Audit STR-12.1 finding 1 fixed: draw_force 1.3.0 `hook_points` (whole draw on the hooks, additive), carriage_statics 1.2.0 `hook_points`, `hand_peak_*` over one holder (hooks), row `carriage_hand_force_hooks`; coverage guard (95c4f52). As-built 127.07 N, frozen 112.42 N; equal to the study in all 36 cases (4.8e-13 N).
- Bit identity on 7 presets vs origin/main 829606e incl. draw_force output: only the lever row display differs (`docs/strings/bit_identity_STR-12_rework.txt`).
- Study rerun (only `engine` entries of the JSON changed), baseline.md 10.8, requests CORE-1796132778 and SUP-1796132908, decision logged.
- Package tests: `PY -m pytest -q px2_twin/sims/carriage_statics px2_twin/sims/draw_force/test_hook_points.py` 19 passed.

Next (only this is left):
1. Full suite on the committed tree: `PY -m pytest -q -p no:cacheprovider` from the clone root. A run on 95c4f52 (code identical to HEAD; later commits are docs) was at 40 % after 35 min with no failure, WINDER loaded (22 python processes, an auditor's suite in parallel); output in `C:\PX2work\run\STR.scratch\fullsuite2.txt` if that run finished.
2. Put the result on the report's last line ("Full suite: ..."), move this wip note to `ops/reports/_archive/`, commit, push, then `<helper> submit STR-12 --by STR`.
