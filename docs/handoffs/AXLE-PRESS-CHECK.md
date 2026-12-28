# AXLE-PRESS-CHECK: CalculiX backs the clamp's pocket; the 0.10 mm opening and the 26.3 axle stay

## Result (session 1, 2026-12-28)
Status: ready. Solved on the solid clamp Gabriel picked at 14:32 (`docs/axle_cap_flush/closed_clamp.step`, no cap; its pocket already has the 0.10 opening, checked on the solid). `press.json` is the capped clamp, so LIMB-PRESS's own solver was also run on the solid one.
- **Measured as the spec asks (CalculiX's printed pressures, scaled): the shot agrees, the dry fire does not.** Shot 67.4 against 63.9 MPa (+5 %). Dry fire 129.5 against 96.8 (+34 %).
- **Why the dry fire is off:** the printed pressures add up to 2489 N on a wall that carries 1542 N (shot: 1677 for 620), and one factor for the whole wall doesn't correct a peak. Read instead from forces that balance the load, **CalculiX gives 104 MPa in the dry fire (+7 % on `press.json`) and 64.1 in the shot (+0.3 %)**.
- **On the same solid clamp** the two solvers are 3 % apart in the dry fire (104 / 101) and **16 % apart in the shot (64.1 / 55.1)**. 8 % of that is more force on the wall in CalculiX; the rest is not traced.
- **Nothing changes:** on the cases LIMB-PRESS judges, the solid clamp reads 48.5 MPa in the shot (u 0.63) and 71.3 in the dry fire (u 0.55), against 48.0 and 76.5 with the cap. Raised by the worst gap between the solvers, on either reading, they stay at u 0.77 and 0.71.
CAD, limits and tests unchanged. Auditor first: `docs/axle_play/contact_forces.py` (it replaces the spec's scaling) and the one-piece row below, where it does not agree.

## Numbers
Mean over the worst 1 x 1 mm, MPa. All simulated, one density in CalculiX (44 600-44 800 nodes, about 1 mm at the pocket), friction 0.15, limb 37 GPa in every direction. These compare solvers; they are not judged against the limit.
| Quantity | Shot | Dry fire | Source file |
|---|---|---|---|
| `press.json`, capped clamp | 63.9 | 96.8 | `docs/limb_press/press.json` |
| Same solver, rerun, capped / solid | 63.9 / 55.1 | 96.8 / 100.8 | `docs/axle_play/crosscheck_own.json` |
| CalculiX, solid: printed | 158.4 | 186.9 | `crosscheck_shot.json`, `crosscheck_dry.json` |
| CalculiX, solid: printed, scaled as the spec says | 67.4 | 129.5 | same |
| **CalculiX, solid: from balanced forces** | **64.1** | **104.0** | `contact_forces.json` |
| Mean over 2 x 2 mm, CalculiX from forces / own solver, solid | 33.9 / 29.7 | 70.6 / 67.6 | same |
| Limb's turn in its plane, CalculiX / own solver, solid | 0.52 / 0.59 deg | 0.20 / 0.20 deg | `crosscheck_*.json` |

| Judged cases (limb 9 GPa across, no friction, own solver, two densities) | Capped | Solid | Limit | u, solid | Raised by the worst gap |
|---|---|---|---|---|---|
| Shot, coarse -> fine | 46.4 -> 48.0 | 45.9 -> 48.5 | 77 (47-119) | 0.63 | x 1.22: 59, u 0.77 |
| Dry fire, coarse -> fine | 72.1 -> 76.5 | 68.2 -> 71.3 | 129 (91-185) | 0.55 | x 1.28: 92, u 0.71 |

Source: `docs/axle_play/crosscheck_judged.json`; limits from LIMB-PRESS. At the weak end of the limit's band the shot is at u 1.03 (1.02 with the cap): as LIMB-PRESS said, no reserve if the limb is poor glass.

**How the forces are read.** The limb's displacements in CalculiX give the force on each of its nodes. Inside the limb they cancel to 0.4 N. The pressure that fits them best is then averaged as LIMB-PRESS does.

**How sure.**
- A known pressure put on the same mesh comes back within 5 % on the flat wall (100.8 -> 98.5, 55.1 -> 52.6).
- The fit leaves 37 % (dry) and 47 % (shot) of the node-to-node force pattern unexplained, so a single 1 mm value is worth about 10-20 %, not 3 %. The free end's rounded edge is not covered by that test.
- **It does not agree everywhere.** On LIMBCLAMP-ONE's unopened pocket, dry fire, forces give 70.8 MPa where LIMB-PRESS's solver gives 96.9 (27 % lower; coarse mesh 69.9). LIMB-PRESS's "within 7 %" there used the scaled printed pressures. The own solver is on the high, safe side in that case.
- The point spring that steadies the limb carries 57 N (2.4 % of the load) in the dry fire; no warning in the shot.
- No finer CalculiX mesh was run: these solves took 59 min (here) and 73 min (Winder), and the judged u stays under 0.85 either way.

**Axle length:** AXLE-PLAY found that a pocket turning 25 % more moves the clamp by 0.01 mm. The turns here differ by 12 % at most, so 26.3 +-0.1 stands. The solid clamp's own weight was not put back in the axle model.

## Decisions
- 2026-12-28 Decided: solid clamp, not the capped one; why: Gabriel's pick, passed on by the coordinator, and the spec's own condition.
- 2026-12-28 Decided: LIMB-PRESS's solver also run on the solid clamp; why: otherwise the change of shape and the change of solver are mixed.
- 2026-12-28 Decided: pressures read from balanced forces, the spec's scaled value kept beside; alternative a finer mesh (2 h or more per solve); why: the printed ones break the balance by 60 to 170 %.
- 2026-12-28 Decided: opening stays 0.10, axle stays 26.3 +-0.1.
- 2026-12-28 Coordinator: dry fire solved on this PC, peak allowed up to 4.5 GB (it took 3.96); the shot on Winder.
