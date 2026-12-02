# TRIG-03 rework 6: work in progress (parked on R9c)

Session 2026-12-02 03:52–04:40, Winder. Scope from SUP 02:14 (audit TRIG-03.4): F1, F2, R9c on the segment rule, the O1 statement. A7 geometry and FE as audited are not reopened. The note is `docs/trigger_v3/trig03_rework6.md`; the report's top section has the rework 6 status.

## Done (committed)

- **F1.** Every chamfer whose size follows filing fails R9b at its brief band (295.6 N, w 6.4):
  - filed ±0.05: 307.9;
  - filed and stopped by the dry fit: 277.4;
  - milled 45° on the filed face: 413.4.

  **Pick: variant A7n**, a notch milled in a second setup (plate on edge, Ø2 axis normal to the deep floor), with the land read by the DTI against the deep floor: c + d 0.11–0.13. Worst flat 0.21, so 219.9 MPa; never fouls. The step face, the inboard wall and the floor strips are milled in the same setup: nothing in the pocket is filed. End-mill corner ≤ 0.02.
  - Generator: opt-in `root_notch` in `trigger_v3.py`; default and A4/A6/A7 outputs regenerate byte-identical.
  - Files: `trig03_optA7n_params.json`, `trigger_v31_nut_optA7n_spec.json`, render `trig03_optA7n_nut.png` (opened).
  - Latch audit: identical to A7 on the merged code (break 3.759°, pull 35.48 N at μ 0.15).
  - FE (patched foundation, mesh 0.001): root lost 692.7 / 804.0, tip 754.2 / 875.3, the same as A7.
  - A7n rows: R5 2.864, R11 1.5586, outline as A7.
- **e.** R9b reaches 250 only at e 0.045, against the spec's e ≤ 0.02.
- **F2.** Ground gauge key 1.0 wide at three stations; a 0.12 stack must enter at each. Full-width parallel as the upper bound (0.13 must not enter); dry fit.
- **O1.** The bond-lost root check covers s ≤ 0.6 only (note §4).
- **Tests.** `test_trig03_rework6.py` (6). With the TRIG-03 package tests, drift and line endings: all pass, 1 xfail (option A, strict).

## Why parked

R9c at 600 N μ 0.30, 983.8 N, w 6.4. FAIL on both readings:

| Reading | A7 | A7n |
|---|---|---|
| Segment rule (judged) | 10.65 | 10.32 |
| Station rule | 9.88 | 10.07 |

The bonded length needed is 4.611; A7n has 4.471 (segment) and 4.580 (station). s_in is capped by R11, the outboard end by the outline, and the width by the plate.

## Next (after Gabriel's answer)

1. Apply his R9c ruling. If it changes the geometry (a longer insert means a bore move; a nut layout change), regenerate A7n and rerun:
   - `trig03_rework6.py flat`, then `fe 2`;
   - the geometry rows;
   - the render.
2. **Merged code.** The branch now carries main's `sim.py` (merged at 87d79918). Rerun `r9c_runs.py` for the N_ns maxima on merged code (4 processes) and check that 983.8 / 847.7 still hold. Not done this session.
3. **Report.** Rewrite `ops/reports/TRIG-03.md` as a whole for rework 6: acceptance table on A7n; option A numbers beside it (from rework 5); the O2 tip face at w 6.55 (760.0–762.3 against 763.5).
4. **Not done:**
   - O4: de-duplicate the zero-length outline segments in `trig03_root_fe.local_insert` (for TRIG-21), and drop the stale r 0.10 rows in the rework-5 tables.
   - Update `docs/trigger_v3/trig03_rework5_A7.md` §4 to point at the rework 6 spec.
