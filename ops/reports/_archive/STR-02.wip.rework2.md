# STR-02 work in progress (third session of the task, rework after audit STR-02.2)

Written 2026-12-01 05:48 on WINDER. Delete nothing; when the task is submitted this note moves to `ops/reports/_archive/`.

## What the audit asked (ops/audits/STR-02.2.md)
- F1: best fill 0.373 sits on a piece of primary track the cam does not have (twin: R6 arc 180 to 61.9 deg; mesh: R6 to 131.8, flat 23.0 mm, corner R 6.5).
- F2: the 1 118 "no cable tangent" rows are a cable-length convention (reference at the CAD Load pose), not a cam limit.
- F3: own-side rule must use the knob radius: post y >= 21.5 (plate face 12.5 + 9.0).

## Done in code (committed)
- `px2_twin/sims/string_opt/mesh_track.py` + `primary_track_mesh_2026-11-30_v1.json`: the primary track read from the LeftCam mesh (`assumed`), and `primary_track("mesh")`, which swaps draw_force's polyline builder for one solve. draw_force and the snapshot are untouched. Reproduces the auditor: max-fill build 0.3733 (twin) -> 0.3188 (mesh), brace -59.38 -> -40.12.
- `sweep.solve_case(..., ls_abs=, track=)`: absolute cable length, no Load-pose reference needed. Status `no_tangent` is now `no_reference`. New columns: `track`, `Ls_abs_req_mm`, `sec_leave_*_deg` (where the cable leaves the R28 arc, ends at 56.5), `min_Tp_N`, `min_Ts_N`.
- `sweep.abs_root_job` / `run_root_jobs`: strain-line root search at (anchor, absolute cable length, track).
- `sweep_stages`: stages `abs_notan` (the 40 anchors), `abs_own` (anchors on y 21.5 and 23.5), `mesh_resolve_<cap>_<t>[_valid]` (twin rows on the strain line whose brace or full draw leaves past 131.8 deg, re-solved on the mesh track).
- `map_report`: `track_ok` is a feasibility test (reject reason `primary_track`); anchor sets `own` (y >= 21.5), `own235` (y >= 23.5, CAD-10 r2 unaudited), `*_pri` = brace and full draw inside the groove; new pick keys `t5_cap1.0_own_maxenergy` etc.; details stage uses `ls_abs` and `track`.
- `test_track.py`: 10 tests, pass.

## Runs (raw CSVs in audit_out/str02/, git-ignored; logs in C:\PX2work\run\STR.scratch\r3)
1. `--stage abs_notan` then `--stage abs_own`: started 05:43, about 15 min.
2. Next: `--stage mesh_resolve_1.0_5` (364 searches, about 20 min), `mesh_resolve_1.0_6_valid`, `mesh_resolve_0.77_5_valid`.
3. Then a refinement around the best own-side and best any-anchor points (2.5 mm cable steps), `map_report`, `--stage details`, `map_report --details audit_out/str02/details.json`.
All stages are resumable (they skip the (anchor, cable) pairs already in their CSV).

## Still to do
- Rewrite docs/strings/map.md sections 1 to 5 and 7 from the new `map_tables.md` (best fill on CAD-shown geometry; limits 5 and 6 of the second issue removed or recomputed; the 0.400 sentence removed).
- ops/reports/STR-02.md with the answers to F1, F2, F3 and O1 to O4; archive the second report as `_archive/STR-02.submission2.md`.
- Decision lines through the helper; full test suite once; submit.

## Numbers the next session needs
- Dry run before the mesh re-solves (scratch r3/out_test): valid rows 438 (was 952); best any anchor 25.01 J at B(-180, -40) (mesh, absolute Ls 195.59); best own side 24.64 J, fill 0.3313 at B(-115, 45) (twin, inside the groove); twin-arc best fill 0.3733 is now rejected as `primary_track`.
- Solve rate with 4 workers: about 60 root-search solves a minute.
