# KNOB-EDGE: the knob's hole stays as drawn

## Result (session 1, 2026-12-27)
Status: ready. **Stays as drawn: 0.5 x 45 deg edge, no CAD dimension to change.** All stresses simulated, elastic, at 5050 N of cable and the highest clamp 10 N.m gives (7.84 kN solved for 7.8).
- **It is a contact edge.** The arm's peak sits where the flat washer ends on the 45 deg edge, on the side the cable pulls to. It does not settle: 216 / 254 / 290 MPa on three meshes (0.3 / 0.15 / 0.07 mm). Do not quote 290 as converged.
- **The metal beside it is settled:** 0.2 to 0.3 mm from the edge 223 then 220 MPa, 1.4 % apart: **u 0.48**, target 0.85.
- **Zone over 391 and over 460 MPa: none, in any mesh**, edge as drawn or with its corner broken. Highest value read anywhere at this clamp: 353 MPa, u 0.77 (slice, corner broken 0.2, not settled). A still finer mesh could pass 391 only in a strip thinner than its elements, about 0.03 mm.
- **The clamp makes this stress, not the cable:** 217 MPa with the clamp alone, 216 with 5050 N, same mesh size.
- **Why the washer study read 306 to 377:** it pulled 13 650 N on a 0.3 mm edge. With nut and washer apart the screw pulls 7.9 kN in a dry fire. The 13 650 N came from the older model with nut and washer in one piece.
- **25 000 shots:** u at most 0.51, one density, even if every shot swung to 5050 N; 0.44 with the swing scaled to 1520 N. Read on the 0.3 mm mesh, so without the sharp peak.
- **Geometry is his CAD:** the saved Tensioner's hash equals the 12-26 record, whose STEP is the one solved.

Weak point: the clamp rests on an assumed nut factor (0.16 at the strong end). At 11.4 kN (factor about 0.11, a greased thread) the metal beside the edge reads 302 MPa, u 0.66, and the edge itself would read about 410 MPa on the finest mesh (scaled, not solved).
Auditor first: `knob_edge.json` keys `clamp`, `dry`, `dry_s15`, `dry_s07`.

## Numbers
Files in `docs/dryfire/parts/`. 7075-T6: 460 MPa (rule 24), fatigue 338 MPa 0 -> max, target u 0.85 (rule 23), load rule 28. Friction 0.2 assumed.
| Quantity | Value | u | Label | Source |
|---|---|---|---|---|
| Clamp without cable, overlap 0.0415 mm | 7.84 kN (7.8 aimed) | - | simulated, nut factor assumed | `knob_edge.json` clamp |
| Screw's pull at 5050 N | 7.90 kN | - | simulated | dry |
| Arm, 0.2 to 0.3 mm from the edge, mesh 0.3 / 0.15 / 0.07 | 212 / 223 / 220 MPa | 0.48 | simulated, last two 1.4 % apart | dry, dry_s15, dry_s07 |
| Arm, the edge itself, same meshes | 216 / 254 / 290 MPa | 0.47 / 0.55 / 0.63 | simulated, **not converged**, contact edge | same |
| Arm over 391 / 460 MPa, same meshes | 0 / 0 mm3 | - | simulated | same |
| 4 deg slice, clamp only, edge as drawn, mesh 0.3 / 0.15 / 0.07 / 0.035 | 232 / 251 / 274 / 298 MPa | up to 0.65 | simulated, not converged | `knob_edge_slice.json` |
| Slice, corner broken 0.2, mesh 0.05 / 0.025 | 307 / 353 MPa | 0.67 / 0.77 | simulated, not converged | same |
| Slice, corner broken 0.1, mesh 0.03 | 327 MPa | 0.71 | simulated, one density | same |
| 11.4 kN of clamp, edge / 0.2 to 0.3 mm beside, mesh 0.3 | 308 / 302 MPa | 0.67 / 0.66 | simulated, one density | dry_06 |
| 25 000 shots, bound / scaled to 1520 N | amplitude 30 / 9 on a mean of 207 / 212 MPa | 0.51 / 0.44 | simulated, one density | shots |

Model: the arm's end held at y 24, as MOUNT-TAKEUP's `tip` cases; largest knob; washer 24 x 1.8 (thinnest), 200 HV; nut's seat at its smallest. Forces balance.

## Decisions
- 2026-12-27 Decided: stays as drawn; alternatives a larger 45 deg edge or a round; why: under the target everywhere read, and on the slice breaking the corner raised the peak (a narrower contact strip), so rounding is no clear gain.
- 2026-12-27 Decided: judge the edge as a contact edge, by the size of the zone over 391 and 460 MPa, as the spec allows; why: it rises 8 to 18 % at each halving and does not settle.
- 2026-12-27 Decided: fatigue from the dry-fire and clamp-alone solves, not a 1520 N solve; why: the bound already passes, and it saved a slot on Winder.
- 2026-12-27 Decided: a 4 deg slice for the finest meshes; why: the full model took 34 min at 0.07. The slice reads 7 % over it at 0.3, 1 % under at 0.15, 5 % under at 0.07. Its solver warning is about holds and loads sharing nodes in turned axes; the load is along z, which is not turned.
- 2026-12-27 Decided: solves withdrawn before they ran (0.035 on the full model, 1520 N, 11.4 kN at 0.07, slice at 0.018); why: the coordinator needed Winder.

## Next steps
None.
