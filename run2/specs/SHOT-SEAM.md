# SHOT-SEAM: a one-step force spike in the simulated shot, where the string passes straight

## Why
`px2_twin/twin/test_build.py::test_shot_timeline_holds_the_bal04_peaks` fails on main since DRYFIRE-SIGN (3c9c7e19). On the STR-03 pick with the 250 gr bolt the run's highest clamp force is 932.3 N at 7.6085 ms, but the 50 us samples there read 801 N (7.60 ms) and 783 N (7.65 ms) and the smooth peak is 904 N at 8.10 ms (coordinator's probe: `C:/PX2work/scratch/coord_red/probe.py`, `out.txt`). So a spike of a step or two, near the point where the string leaves its bend on the nock and the two ways of counting its length meet. Before DRYFIRE-SIGN the same case read 937.0 N, so the spike may be older and only the smooth peak fell below it. The clamp load and maybe others in the design tables may come from the spike and not from the bow.

## Steps
1. The forces step by step from 7.4 to 7.8 ms: which forces jump, how wide, does it shrink with the time step; same for 154, 190 and 400 gr, EA 222.5 and 313 kN, and the dry fire.
2. The cause: a seam between two tables, a slope jump in the string's length, the bolt leaving the string, or a real knock. Say it with evidence.
3. If it is numerical: cure the seam (`draw_force/sim.py`, `shot_dynamics/past_brace.py`), not the test. If it is a real, short knock: say so, and make the timeline show its true highest value; propose the test change to the coordinator with old against new, don't make it.
4. Rerun the BAL-04 reference by its own path; every load and u that changes, old against new. Does DRYFIRE-SETTLE's 5050 N use this path? (It has its own model: say yes or no.)

## Done when
test_build.py passes on its own evidence, the cause is shown, and the table of changed loads is in the handoff for SHOT-CORD.

## Size and budget
- Size: 2 agent-hours. Test budget: 25 min (test_build.py takes about 5; run it in the background). Memory class: light. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
Any limit or tolerance; the shot model's physics beyond the seam; the CAD.
