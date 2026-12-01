# VIS-01 wip (session 2026-12-01 03:34)

Done: viewer, mesh pipeline, tests, README, report draft `ops/reports/VIS-01.md` (placeholders `__X__` still to fill from a full render-check run and the full pytest).

Blocker: Winder at 100 % CPU (string_opt sweep 4 workers, AUD-W study 4 workers, full pytest). `python -m px2_twin.web.3d.checks.render_checks` (1600x1000, MSAA) passed steps 01-03 then timed out at step 04 (CDP 600 s), twice (02:59 and 03:55). Event logged.

Tried: `--lite` (1280x800, `?aa=0` = no MSAA in the viewer; pass criteria unchanged) added 04:00 and started.

Next: when render checks pass (lite or full), fill the report placeholders from `docs/show/checks/render_checks.json`, run `python -m pytest -q px2_twin/web/3d/test_viewer3d.py`, then the full suite once, then submit. Screenshots 04-09a in docs/show/checks are from 2026-11-30 21:27 on code before commit 8383789 (pose check/preset selector), so a fresh full run is required before submitting.
