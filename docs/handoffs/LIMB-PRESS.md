# LIMB-PRESS: the clamp presses the limb within a sourced limit once the pocket's two ends open by 0.10 mm towards the mouth

## Result (session 1, 2026-12-28)
Status: ready.
**Yes to the one-piece clamp, with one small change: towards the mouth the pocket gets 0.10 mm longer at each end. Its flat walls stay as they were.**
- **Limit (sourced, whole-coupon means):** 129 MPa once (91-185), 77 MPa at 25 000 cycles (47-119, inferred from fatigue slopes). Judged on the mean over the worst 1 x 1 mm; that size is assumed, no source gives one.
- **Every shot (1815 N), no friction / friction 0.15:** today 78 / 45 MPa, one-piece 78 / 50, **opened 48 / 35**: u 1.01 / 0.58, 1.01 / 0.65, **0.62 / 0.46**.
- **One dry fire (4750 N):** today 73, one-piece 82, opened 77 MPa: u 0.57, 0.64, **0.59**.
- **At the weakest end of the limit's band** the opened pocket reads u 1.02 in the shot, 0.86 at the lighter clamp's own load, 0.84 in the dry fire. So: good at the middle value, no reserve if the limb is poor glass.
- **Where it pressed hardest was not the flat wall.** The axle's bending turns the limb flat-wise in the pocket and wedges its cam-side edge at the mouth. Opening the ends removes that; a crown on the flat walls barely helps there and lets the limb lean 0.5 deg more.
- **LIMBCLAMP-ONE's 421 / 234 / 185 MPa were node peaks on a coarse mesh** whose pressures add up to 12-85 % more than the load. They don't show today's clamp to be worse: the two are level.
- **Not done:** the opened shape in CalculiX. My two Winder requests were set aside in the queue (not by me). See Next steps.
CAD, limits and tests unchanged. Auditor: check first the comparison with CalculiX (`press.json`, `against_calculix`) and the twist.

## Numbers
All simulated on assumed inputs unless said; limb E 37 GPa along, 9 across, G 3.8 (assumed, LIMB-ROOT). Fine grid; "->" is coarse to fine. MPa.
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Shot, 1 mm mean, no friction: today / one-piece / opened | 78.5->77.9 / 77.8->78.1 / 46.4->48.0 | 77 (47-119) | 1.01 / 1.01 / 0.62 | two densities, 3 % | `press.json` |
| Same, friction 0.15 | 44.7 / 49.7 / 35.2 | 77 | 0.58 / 0.65 / 0.46 | two densities, 6 % | `press.json` |
| Shot at the one-piece clamp's own load (x 0.827, 154 gr): one-piece / opened | 69.8 / 40.4 | 77 | 0.91 / 0.52 | one density | `press.json` |
| Dry fire, no friction: today / one-piece / opened | 76.2->73.1 / 82.9->82.0 / 72.1->76.5 | 129 (91-185) | 0.57 / 0.64 / 0.59 | two densities, 4 / 1 / 6 % | `press.json` |
| Dry fire, friction 0.15 | 68.2 / 64.9 / 67.3 | 129 | 0.53 / 0.50 / 0.52 | two densities, 7 % | `press.json` |
| Harsher measure, mean over 0.5 x 0.5 mm, opened: shot no friction / 0.15; dry | 78.6 / 54.1; 116 | 77; 129, at u 1.0 | 1.02 / 0.70; 0.90 | still rising with the mesh, 10-16 % | `press.json` |
| Same, today: shot; dry | 123 / 75.5; 124 | same | 1.60 / 0.98; 0.96 | rising | `press.json` |
| Highest node | 90 to 220, all shapes | not judged | - | not converged, tight edge | `press.json` |
| Opened, limb soft to stiff across (E2 6.5-12) | shot 44-48, dry 66-80 | 77; 129 | 0.63; 0.62 at most | one density | `press.json` |
| Opened, play 0.05 to 0.15 | shot 46-48, dry 67-73 | same | 0.62; 0.57 at most | one density | `press.json` |
| Opened by 0.03 / 0.05 / 0.07 / 0.10 / 0.12 / 0.15, shot | 68 / 51 / 47 / 46 / 47 / 48 | 77 | 0.88 / 0.67 / 0.61 / 0.60 / 0.61 / 0.62 | one density | `press.json` |
| Opened, cut in 0.5 mm steps, shot / dry | 46.7 / 72.0 | same | as smooth | one density | `press.json` |
| Crown all round instead, 0.03 / 0.07 / 0.12 deep, shot | 81 / 56 / 59; dry 88 / 69 / 62 | same | 1.05 / 0.73 / 0.76 | one density | `press.json` |
| Shear along the fibres (1 mm3 mean): today / one-piece / opened | dry 22.3 / 21.8 / 22.3; shot 14.5 / 13.8 / 12.4 | 25 if polyester, 35, 55 (assumed) | dry 0.89 at worst, any shape | one density | `press.json` |
| Limb's turn in its plane, one-piece -> opened, shot | 0.51 -> 0.82 deg; friction 0.15: 0.34 -> 0.60 | - | lean the other way unchanged (under 0.1) | simulated | `press.json` |
| Clamp's weight | 12.12 -> 12.11 g | within 1 g | - | geometry | `shape.json` |
| Against CalculiX, one-piece, fine mesh, same inputs: mouth / free end | 97 / 95 here, 116 / 109 there; 103 / 97 once its pressures add up to the load | - | within 7 % | simulated | `press.json` |
| Same against its four coarse runs, worst spot, here / scaled there | one-piece 97 / 117, today 104 / 150, R20 mouth 181 / 144, limb 12 GPa 81 / 88 | - | 8 to 31 % apart: those meshes can't settle it | simulated | `press.json` |

**Limit, pages opened this session:** 129 MPa static, glass/polyester at 45 % fibre, E 37.0 (Haugen thesis, Montana State, PDF p. 54, table 5; low end 90.8, same table). High end 185, epoxy, pressed through its thickness (Montana State 3-D report, p. 9). Repeated: 238.6 x N^-0.0434 gives 0.64 at 25 000 (Wilson thesis, p. 65; its 45 deg plies help it); 7 to 11 % per decade gives 0.69 to 0.52 (Sandia, OSTI 12694, pp. 19-20). Ratio used 0.6: 77. The limb's own resin is unknown. No row in `0_rules_and_sources.md` covers this strength; LIMB-ROOT's 100 (70-140) was an assumed value.

**Model** (`press.py`): both parts as finite elements, contact solved between them, loads and holds from `pocket.py`. "No friction" is the upper bound; 0.15 only takes the rubbing couple off the twist. The twist (10.4 N m shot, 22.4 dry) is AXLE-BEND's upper value; half of it gives 24 MPa in the shot. Left out, as in `pocket.py`: the 2.6 mm pin hole's pin.

## To draw it (follow-on of the one-piece clamp, after his yes to that)
LIMBCLAMP-ONE's pocket: 5.10 x 30.10, R2.55 ends, R1.5 mouth, floor at x 3. Change only this:
- from 9.0 mm below the mouth face (x 11) outwards, each end round's centre moves out along the limb's width on an R281 arc tangent to the straight pocket: 0.10 at 1.5 mm below the face (x 18.5), running out into the R1.5.
- pocket length at 9 / 7 / 5 / 3 / 1.5 mm deep: 30.10 / 30.11 / 30.16 / 30.23 / 30.30. Width 5.10 everywhere.
- 0.05 to 0.15 per end is good; 0.03 is too little (u 0.88). Same 4 mm cutter, same set-up; steps of 0.5 mm deep are fine.
Solids: `docs/limb_press/clamp_open.step`, `clamp_open_lower.step`.

**On the real limb ends after the first shots:** whitening or a dent about 15 mm from the limb's end on the axle-side face; a fine line along the limb 2.5 mm in from either edge; marks on the last 2 mm of the end, on the edges. A line along the fibres: stop using that limb.

## Decisions
- 2026-12-28 Decided: yes, with the ends opened 0.10; alternatives the pocket as it is (shot u 1.01 without friction), a crown all round (0.70, but the limb leans 0.5 deg more); why: lowest shot pressure and the flat walls stay flat.
- 2026-12-28 Decided: judged on the 1 mm mean; alternative 0.5 mm; why: the source values are coupon means. On 0.5 mm the frictionless shot is at 1.02, so that case is level with the limit, not clear of it.
- 2026-12-28 Decided: a contact model of our own beside CalculiX; why: pocket.py's meshes are too coarse for a 1 mm mean and a solve takes 20 to 45 minutes.
- 2026-12-28 Decided: no wall relief before z 12.55, no liner; why: relief on the as-crowned pocket moved 54 to 50 only, and nothing is left over the target.

## Next steps
Optional check when Winder has room: `python -m docs.limb_press.ccx open:dry:0.7 open:shot:0.7` (meshes, never solved; writes `ccx.json`). Expect 1 mm means near 97 and 64 MPa once scaled to the load: that model's limb is 37 GPa in every direction.
