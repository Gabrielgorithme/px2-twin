# Spec for STR-16: what Run 1's board said

Frozen copy made on 2026-12-02 from `ops/BOARD.json` (commit f3cedb7d), so that nobody has to open that 477 kB file.
These lines are background and constraints learned in Run 1. Your acceptance lines are the ones in your prompt; where the two differ, your prompt and `run2/DESIGN_LOCK.md` win.
Mentions of lanes, requests, the helper, `ops/reports/<ID>.md` as an output, or the supervisor describe Run 1's process: ignore the process, keep the engineering.

## Board task STR-16: PlateSliderV3 notch under the rear-stop side load: plate FE in 6061-T6 and 7075-T6

Outputs named by the board: px2_twin/sims/carriage_statics/ (plate notch FE, new module); docs/strings/plate_slider_notch.md; ops/reports/STR-16.md

- request CAD-1796125316 (STR-12): STR-12's hand bracket for the notch edge of each PlateSliderV3 under the side load at the seat (271.0 N per plate at the rear stop at E 35, 309.7 N at E 40, 250.9 N at full draw, simulated) is 225-450 MPa at E 35 and 257-515 MPa at E 40 (t 1.9). Replace the bracket with a plate FE of the notch: geometry from the CAD (merged snapshot or export pack, named), supports from CAD-11's backing read (SliderSpacer strut, MidPlate gap) as merged, load at the string seat as STR-12 places it
- peak von Mises at the notch at E 30/35/40 and in the 600 N overload case, mesh halved twice with the peak given at each level; compared against 6061-T6 (yield 240 min) and 7075-T6 (yield 503 min; datasheet values labelled assumed); fatigue at 1e5 cycles stated for the material that passes
- the report states which material passes with what margin; if neither passes at E 40 or at 600 N, two geometry alternatives inside the current y stack (Gabriel excluded a spacer between the plates at string height and a raised seat), with numbers
- no existing test or limit edited; new tests for the FE (convergence and a closed-form check on a plain strip)

Notes: CAD-14 sets the plate to 7075-T6 now (reversible, stronger); this task says whether that is enough. Use at most 4 worker processes. Run only targeted tests (`CLAUDE.md`).

State at the end of Run 1: `doing`, 0 audit(s).
