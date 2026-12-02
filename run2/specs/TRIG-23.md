# Spec for TRIG-23: what Run 1's board said

Frozen copy made on 2026-12-02 from `ops/BOARD.json` (commit f3cedb7d), so that nobody has to open that 477 kB file.
These lines are background and constraints learned in Run 1. Your acceptance lines are the ones in your prompt; where the two differ, your prompt and `run2/DESIGN_LOCK.md` win.
Mentions of lanes, requests, the helper, `ops/reports/<ID>.md` as an output, or the supervisor describe Run 1's process: ignore the process, keep the engineering.

## Board task TRIG-23: Pull model cad_seat: string seat arm taken from the nut's own pivot, not the constant 9.0831

Outputs named by the board: the latch_contact pull model (wherever statics_cad_seat lives): seat arm computed from the groove centre and the nut's pivot of each design; tests; ops/reports/TRIG-23.md

- request SUP-1796183840 (TRIG, from TRIG-14 rework 3): CAD_STRING_SEAT_ARM_MM = 9.0831 (NutV2 groove about the z 16.0 bore) is used for every design. Either the arm is computed from the nut's own groove centre and pivot, or cad_seat is refused (raises or is not reported) for any nut that is not NutV2 about the bore. The report says which and why
- a test: on NutV2 about the z 16.0 bore the arm is 9.0831 ± 0.001 mm and statics_cad_seat is unchanged from TRIG-12's merged numbers; on v3c17 (bore at z 17) the arm is the geometric 8.083 ± 0.01 mm (or cad_seat is refused there)
- rerun at 517 and 600 N, μ 0.05 / 0.15 / 0.30, trigger 0°, on v3a16, v3c17 and asbuilt17: pull and N_st for every model, side by side with TRIG-14's tables (v3c17 517 N μ 0.15: cad_seat 34.32 N, statics 31.96 N; v3a16 35.48 / 25.87 / statics_flat 33.45). simulated
- R8 (15-30 N, never over 45 N) is not edited; if R8 still fails at μ 0.15 on every route, the report says so with the numbers
- if this changes numbers in a submitted or done study (TRIG-14, TRIG-03, TRIG-21), the report lists them; it does not edit those studies
- request SUP-1796188280 (TRIG, from TRIG-14 rework 3): on the merged simulator the v3b16 break angle at mu 0.30 is no longer step-independent to one lattice step (moves up to 0.0039 deg = 16 x 2^-12, R4 0.0006 mm, between step /1, /2, /4, both directions; mc777_102 517 N 4.3286 / 4.3286 / 4.3318, pre-merge 4.3318 at every level; 12 v3b16 mu 0.30 runs moved, nothing else). Trace which merged TRIG-12 change reaches _static_pull's break, and either restore step independence to one lattice step or state the bound with its cause. A test pins the break angle of mc777_102 517 N mu 0.30 at step /1, /2, /4 to within one lattice step. Data: audit_out/trig14r3/runs.jsonl on Winder, docs/trigger_v3/nut_pivot_compact.md section Independence on task/TRIG-14. No tolerance is widened to pass (North Star 7, review B4)

Notes: SUP 2026-12-02 05:35. Not held by the wrap-up: TRIG-10 (Gabriel list 1) must give the pull at the pivot TRIG-14 settles, and on route (c) / as-built z17 the constant arm overstates pull and N_st by up to 9.083/8.083 = 1.12. After TRIG-14 so two branches do not edit the simulator at once. SUP 06:25: request SUP-1796188280 (step dependence of the v3b16 break after TRIG-12's merge) added as a line; same simulator, same branch order.
