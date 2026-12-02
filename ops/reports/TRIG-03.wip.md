# TRIG-03 rework 6: work in progress (parked on R9c)

Session 2026-12-02 morning, Winder. Scope from SUP 02:14 (audit TRIG-03.4): F1, F2, R9c on the segment rule, the O1 statement. A7 geometry and FE as audited are not reopened.

## Done (committed)

- **F1 analysis**, `docs/trigger_v3/trig03_rework6.py flat` → `trig03_rework6_tables.json`, note `trig03_rework6.md` §1.
  - Every chamfer whose size follows filing fails R9b at its brief band (295.6 N, w 6.4):
    - filed ±0.05: 307.9;
    - filed and stopped by the dry fit: 277.4;
    - milled 45° on the filed face: 413.4.
  - A land whose height is read by the DTI against the deep floor, accepted at c + d 0.11–0.13, passes: worst flat 0.21, 219.9 MPa, never fouls.
- **Pick: option d.** Notch milled in a second setup: plate on edge, Ø2 axis normal to the deep floor.
  - The tool end cuts the land, and the tool side cuts a riser 0.06–0.14 from the face.
  - The tool side also mills the step face and the inboard wall in that setup, and the tool end cleans the R1 floor strips. No 7075 pocket feature is filed.
  - The end-mill corner must be ≤ 0.02; the 0.02 bond line and the dry fit cover it.
- **FE of the candidate (tip 0.74, r 0.12) on the c and d foundations**: `trig03_rework6.py fe 2`. Results in §1 of the note (see below whether they were filled in).
- **F2:** narrow ground gauge key (1.0 wide, from the insert stock) at three stations across the width; a 0.12 stack must enter at each. The full-width parallel stays as the upper bound (a 0.13 blade must not enter), and the dry fit confirms clearance. Note §2.
- **e:** R9b reaches 250 only at e 0.045 (land option), so e ≤ 0.02 has 0.025 of slack. Seen at both side faces against a 0.02 blade.
- **O1 statement:** the bond-lost root covers s ≤ 0.6 only (note §4).
- **Test:** `px2_twin/sims/latch_contact/test_trig03_rework6.py` (3 tests).

## Why parked

R9c, judged on the segment rule as SUP 02:14 requires:
- 10.65 MPa at 983.8 N, w 6.4; 10.33 even at w 6.6. FAIL against 10.
- The station rule reads 9.88 with the filed chamfer, but **10.01–10.19 with the milled notch** that F1 needs.
- Inside the A7 nut no geometry adds the 0.28 mm of bonded length a pass needs: s_in is capped by R11, the outboard end by the outline, and the width by the 6.6 plate.

This is Gabriel's call. The park note gives the options.

## Next (after Gabriel's answer)

1. **Generator.** Add an opt-in `root_clearance: "milled_notch"` to `trigger_v3.py`:
   - polygon: land at step top − (c + d) 0.12 drawn, riser 0.10 from the face, no step-side or wall reliefs;
   - feature texts: second setup, DTI land 0.11–0.13 below R, gauge key, end-mill corner ≤ 0.02.
   - Regenerate the A7 params/spec and render (`trig03_optA_spec_and_render.py optA7`), then open the render.
2. **Rerun with the notch:** `trig03_A7.py fast` (R5, R11, outline); `r9c_runs.py` is not affected (the latch kinematics do not see the pocket).
3. **Report.** Rewrite `ops/reports/TRIG-03.md` for rework 6: acceptance table with R9c FAIL or Gabriel's ruling; option A numbers beside A7, from rework 5.
4. **Not done, from audit #4's out-of-scope items:**
   - O4: de-duplicate the zero-length outline segments in `trig03_root_fe.local_insert` before TRIG-21 reuses it. Not touched, because the A7 FE is kept as audited.
   - The stale r 0.10 rows in the rework-5 tables.
   - O2: tip face at w 6.55 is 760.0–762.3 against 763.5.
5. **Merge `origin/main`** (TRIG-12's `sim.py`) before resubmitting; rerun the latch runs on merged code (4 processes).
