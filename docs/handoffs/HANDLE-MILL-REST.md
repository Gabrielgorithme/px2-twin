# HANDLE-MILL-REST: 15 clampings instead of 28, four drawing faults repaired, links and tongue at u 0.70 or less

## Result (session 2, 2026-12-27)
Status: ready.
Design: `docs/handles/fold/mill/rest/DESIGN.md` (features and reasons, changes as CAD dimensions, set-ups, old against new), picture `setups.png`. The CAD is untouched.
- **Faults in the drawn parts, repaired by shape:** the bow piece's M6 holes cut into the riser's M4 holes; the short link's upper set screw can't be reached; the long link with its set-screw holes is over the limit in the knock (495 MPa, u 1.08); the long links have almost no stop on their pins.
- **A mistake of session 1, corrected:** its link solves used the forces of the lower handle (option 6), 13 to 18 % too small. With the right ones its 45 degree screw holes were at u 0.91 and 0.92. At **30 degrees**: long link 319 MPa (u 0.69), short link 289 (u 0.63), still one clamping each.
- **Tongue's hollow corner R2.1 stays**, with the key's R2.4 and its rounder top: tongue 354 -> 286 MPa (u 0.62), key 319 (0.69), grip half 307 (0.67).
- **Clampings 28 -> 15, tilted 10 -> 3**; hands at the machine about 12 -> 7 h (assumed).
- **From the bench walk:** the handle can be opened again (middle wood on one half, pin B without compound, pins 8 x 30 with a pulling thread), second set screws, two pin fits, a 1.5 mm key gets at every set screw with the handle down.
The auditor should check first: `pull.py` against `cross.py`'s forces, the opening steps in DESIGN.md section 2, `m6.py`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Long link, knock folded, pull 1950 N: as drawn / new | 495 / 319 MPa | 460; u 0.85 | **1.08** / 0.69 | simulated; drawn one density, scaled from 1700 N; new two (317, 319) | `fe.json` |
| Short link, pull 3670 N: as drawn / new | 388 / 289 MPa | same | 0.84 / 0.63 | same; new two (289, 289) | `fe.json` |
| Both pushed the other way, 2016 / 3568 N, new | 205 / 209 MPa | same | 0.45 | simulated, one density | `fe.json` |
| Links in cocking, 25 000 times, 735 / 1473 N | 119 / 86 MPa | 338 | 0.35 / 0.26 | scaled from the above | DESIGN.md section 5 |
| Tongue, knock down: drawn / new | 354 / 284, 286 MPa | 460; u 0.85 | 0.77 / 0.62 | simulated, new two densities | `fe.json`, HANDLE-EASY-MILL's |
| Key / grip half, same solve | 326, 319 / 312, 307 MPa | same | 0.69 / 0.67 | same | same |
| M6 hole to the riser's M4 hole, drawn / 13 deep | -0.8 / 1.75 mm | > 0 | | simulated on CAD triangles / hand calc. | `m6.py` |
| Notch wall that stops a long link, pin 28 / 30 long | 0.15 / 0.42 of 0.5 mm | | | hand calc., chamfer 1.6 assumed | DESIGN.md change 13 |
| Key 1.5 mm at the six set screws, handle down | full turn, long arm in | 60 degrees | | simulated, 4 fold angles | `keyreach.json` |
| Surface not reached, worst part | 9.4 of 6525 mm2 | grid noise | | simulated, 0.08 mm grid, parts as drawn | `reach.json` |

All knock values rest on the assumed 400 N at the toe. The set screw's thread notch is in no solve.

## Decisions
- 12-27 Decided: screw holes 30 degrees off the link's line; alternatives 45 (u 0.91), 20 to 25 (285 to 293 MPa, but too deep for a normal tap); why: strength in one clamping.
- 12-27 Decided: tongue R2.1 with key R2.4 / R60; fallback R1.6 / 1.9 not solved, not needed.
- 12-27 Decided: long pins 8 x 30 with M5 thread, 8 x 32 if the bought chamfer is longer than 1.6; ends stand 0.6 proud (seen from the side).
- 12-27 Decided: links reamed H7, bow piece and grip halves 8.02 to 8.03; why: there the pin turns.
- 12-27 Decided: pin A keeps its screw, no blind bores; crank pin stays in the lever; why: play and unsolved bearings; three parts to change for 17 to 30 N of spring.
- 12-27 Decided: middle wood 8.2, on the right half only, rear spring's room closed to the left.
- 12-27 Decided (session 1): three body parts bolted for the top edge; rear M6 with a drill guide, now on his drill press; M6 13 deep; no ledge, the M6 holes' room is the lock's adjustment; short link's side with 0.2 of stock, fitted last; windows of the middle wood go; cheeks 0.1 short.

## Fable review
Session 2 (Fable 5.2, on today's additions), all sums checked again here:
1. Second screw stood out of the short link: right. At 30 degrees the hole is deep enough (7.6 at its shortest side, screws take 7).
2. Long links can't just swing away: right, the left one slides off pin B0, no compound there.
3. Pin's chamfer may be longer: right, rule for the bought pin added. 4. Fits and trials: taken. 5. Crank pin's sum was the wrong one: right, replaced, decision stays.
6. Nut pocket needs only the 4 mm cutter: taken. 7. Upper pin tightened from behind: can't work, said so. 8. Small mismatches: corrected; following up "3.7 kN" led to the force mistake above.
9. Short link's hole nearer the crown: taken for both links, without the second clamping.

Session 1 and the coordinator's review: set-screw holes solved, locating faces and pin fits named, riser holes tapped bolted. Not taken: ledge for the bow piece, blind crank-pin hole, washers under the springs, nut pocket as a slot; reasons in DESIGN.md.
The "equilibrium deviation 43 %" of the tongue solve is a hold that also reports x and z (HANDLE-EASY-MILL proved it).

## Next steps
None for this task. For the redraw (HANDLE-EASY-CAD): DESIGN.md section 1 is the list; afterwards the fold, `keyreach.py` and the left half's way off once more on the saved parts.
