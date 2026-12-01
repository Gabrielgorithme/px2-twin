# VIS-01 wip (rework after audit VIS-01.1), 2026-12-01 08:10

Everything is done and committed except one number.

- Done: all 11 findings answered (see `ops/reports/VIS-01.md`, complete apart from the placeholders `@@COMMITS@@` and `@@FULL@@`), default render run 14/14 PASS (301.2 s, `docs/show/checks/render_checks.json`), viewer tests 14 passed, mutants killed, fresh clone checked, origin/main merged (07:38), request CORE-1796106214 and the decision entry filed.
- Pending: the full suite. `python -m pytest -q` was started at 07:53 on the final code (log `C:\PX2work\run\VIS.scratch\pt_full2.log`); it had 62 tests done at 08:10 with two other pytest runs on the PC. Nothing in the suite outside `px2_twin/web/3d/test_viewer3d.py` (14 passed) touches this lane's files.
- Next: read the end of that log (or rerun `python -m pytest -q`); put the count and time in the report at `@@FULL@@`, the commit count (`git rev-list --count origin/main..HEAD`) at `@@COMMITS@@`; `git mv ops/reports/VIS-01.wip.md ops/reports/_archive/VIS-01.wip2.md`; commit; submit.
- If a test outside the lane fails: it is not from this branch's diff (only `px2_twin/web/`, `tools/mesh_pipeline.py`, `docs/show/`, `ops/reports/`); say so with the failing name in the report and submit.
