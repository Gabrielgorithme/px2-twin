# Tip axial force at the LimbClamp, through the shot (p2_pick, BAL-03 shot model)

N = load of the clamp + axle + cam assembly on the limb tip, resolved on the limb tangent at the tip.
Values are per cam (both limbs of that cam). **N < 0 = pushes the limb end into the end cap (good); N > 0 = pulls the clamp off.**
Script: `tip_axial.py` (same folder). Raw output: `run_log.txt`, `tip_axial_results.json`, `tip_axial_series.json`.

Sign check (draw_force statics, same expression at zero speed): brace −73.2 N, full draw −575.5 N (E 35, p2_pick).
STR-08 gives −79 / −733 N (E 40, rear stop). The sign matches.

| case (EA 300 kN unless noted) | least compressive N, N | time, ms (phase) | most compressive N, N | reverses? |
|---|---|---|---|---|
| 154 gr | −52.6 | 1.63 (stroke, string slack for a moment) | −1319 at 7.64 (stop) | no |
| 250 gr | −51.5 | 1.82 (stroke, string slack) | −865 at 8.18 (stop) | no |
| 400 gr | −10.1 | 9.50 (bounce back through brace after the stop, string slack) | −526 at 9.00 | no |
| dry fire | **+7.4** | 5.18 (stroke, 22 mm before brace); positive for 0.40 ms | −3321 at 6.57 (stop) | **yes, slightly** |
| dry fire, dt 0.125 µs | +7.4 | 5.18, 0.40 ms | −3321 | yes (converged in dt) |
| 154 gr, EA 75 | −2.4 | 4.56 (stroke, string slack) | −1010 | no (on the line) |
| 154 gr, EA 1200 | −8.7 | 7.82 (bounce back after the stop) | −1277 | no (on the line) |
| dry fire, EA 75 | **+30.5** | 5.96 (stroke); positive for 1.37 ms | −3335 at 7.13 (stop) | **yes** |
| dry fire, EA 1200 | **+7.6** | 5.16, 0.41 ms | −6925 at 6.41 (stop) | **yes, slightly** |

What drives it: the cable (and string, when taut) always push into the cap, but the string goes slack for moments
during the stroke. At release it also drops at once from −575 N to −63 N, because the string moves from the
nut kink to the nock kink. The tip assembly speeds up forward, and its inertia pulls outward by up to +60 N
(dry fire). With no bolt, the string carries almost nothing, so the inertia wins for a fraction of a millisecond.

Not covered: limb vibration modes and string waves (BAL-11's distributed model: unconverged clamp loads), ring-down
after the first stop (the lumped model ends there). The EA 75 dry fire run past the first stop leaves the tables
(nock s −295 mm, energy residual 0.51 J), so its +4167 N at 32.6 ms is discarded. All inputs are assumed (masses
BAL-01 + TWIN-1C cam, EA, damping, E 35 GPa); nothing is measured.
