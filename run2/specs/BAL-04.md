# Spec for BAL-04: what Run 1's board said

Frozen copy made on 2026-12-02 from `ops/BOARD.json` (commit f3cedb7d), so that nobody has to open that 477 kB file.
These lines are background and constraints learned in Run 1. Your acceptance lines are the ones in your prompt; where the two differ, your prompt and `run2/DESIGN_LOCK.md` win.
Mentions of lanes, requests, the helper, `ops/reports/<ID>.md` as an output, or the supervisor describe Run 1's process: ignore the process, keep the engineering.

## Board task BAL-04: After-shot loads, dry fire included

Outputs named by the board: peak loads after departure

- peak string and cable tension, axle load, limb strain after departure, with and without a bolt
- each compared with the static value the parts were sized for (ratio)
- request BAL-1796077288 (STR): peak reversed limb surface strain per shot (the largest strain of sign opposite to the full-draw strain on the same face, during the ringing after departure), in % and as a fraction of the full-draw strain, with a bolt and in dry fire, with the number of reversals above half that peak per shot; set against the fully reversed (R = -1) allowable STR-05 gives for 1e5 cycles (0.78 %, assumed, literature, not audited when this line was written)
- SUP 2026-12-01 06:55 (audit BAL-02.1, out of scope 1 and 2; auditor's scratch model, simulated, not audited): the after-shot string tension at 154 gr is four to five times the static load (1034 to 1338 N per primary half against 264 N at full draw) and a heavier bolt roughly halves it. This task gives the peak tension in each string half, each end loop, each cable and at the cam anchors and the cable post, for the bolt grid and for dry fire, each against the strength of that element with the strength's source and label (assumed until a string material is chosen); a load above a strength is reported with alternatives (bolt mass, string material, anchor), nothing is re-sized here
- SUP 2026-12-01 15:40: the ringing after departure (limb strain reversals, after-shot string and cable peaks) comes from BAL-11's limb modes and string mass. BAL-03 has neither, so it cannot give the reversals this task reports
