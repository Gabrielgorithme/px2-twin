# CAD-11 wip (session 1, 2026-12-01 MSI)

Done and pushed on task/CAD-11: all reads (SolidWorks not needed again), raw files, builder `data/cad_exports/tools/build_cad11.py` (24/24, deterministic), snapshot, doc + 2 figures, report `ops/reports/CAD-11.md`, requests STR-1796117535, TRIG-1796117545, CORE-1796117554, SUP-1796117578 (findings), SUP-1796119442 (blocker).

Blocked only by: tests/test_drift.py 5 failures because `2026-12-01_cam_grooves_hooks.json` and `2026-12-01_CAD-11_raw` are not in drift.py KNOWN_SNAPSHOTS / KNOWN_EXPORTS (CORE's path). Main passes that file.

Next session:
1. Check that a CORE task classifying the two names has merged (like CORE-19 / CORE-23).
2. `git merge origin/main`, rerun `python data/cad_exports/tools/build_cad11.py` (expect 24/24, byte-identical), then `python -m pytest -q` (takes > 10 min on MSI: use a long background timeout).
3. In the report, replace the pytest section and set acceptance line 5 to PASS with the count; delete this wip note (move it to an `_archive/` folder, do not delete), commit, submit.
Do not edit drift.py or any test.

## Session 2 (2026-12-01, MSI)
Still blocked. origin/main (bbeaf75) has no KNOWN_SNAPSHOTS / KNOWN_EXPORTS entry for either name, and no CORE task on the board classifies them (CORE-23 is CAD-10's). SUP-1796119442 and CORE-1796117554 are still open. Merged main; builder still 24/24 with byte-identical output; tests/test_drift.py still has the same 5 failures (STALE on the two CAD-11 names only). SolidWorks not opened, lock not taken. Next session: same three steps as above, once a CORE task has merged.

## Session 3 (2026-12-01 ~11:15, MSI)
Still blocked, nothing else to do. SUP decided at 11:07 (ops/decisions/SUP.md, "Tick 11:03, part 3") to create CORE-25 "CAD-11 drift rows", but at origin/main 804faf4 CORE-25 is not in ops/BOARD.json and has no state file, so nothing classifies the two names yet. CORE-23 (CAD-10's equivalent) has been `doing` since 10:59. Branch merged with origin/main (up to date); tests/test_drift.py: same 5 failures (exit 3 on the two CAD-11 names only). SolidWorks not opened, lock not taken. This is the third session without submit; one more and the task is parked as stalled. Next session: if CORE-25 is merged, do steps 2-3 above and submit; if not, end immediately with a one-line note (do not edit drift.py or any test).

## Session 4 (2026-12-01 ~14:15, MSI)
CORE-27 merged (classifies both names). Branch up to date with origin/main. tests/test_drift.py passes. CAD-09 had merged after the reads: added cross_check_CAD_09 (5 checks, 29/29) and adopted its friction-dependent hook seats. Report finalised, this note archived, submitted.
