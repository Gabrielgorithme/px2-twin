# HOLDER-SLIP: the rear limb holder's thin edge yields a little, in a dry fire and already in a normal shot; 1 mm more thickness and a smaller end round fix it

## Result (session 2, 2026-12-25)
Status: ready (design only; a CAD task draws it after his yes, question below).
**In one line: with the real, slipping joint his holder as drawn does not hold a dry fire without yielding (0.13 % strain at the thin edge behind the rear screw); the screws (12.9, u 0.60) and the riser's threads (u 0.40) hold.**
- **The same edge also yields slightly in a normal shot** (284 MPa, 0.05 % strain; 1608 N, E 40, older 154 gr load, so a little high). That makes the fix worth more than a dry-fire repair.
- **Proposed: holder 1 mm thicker on its outer face (n 7.5 -> 8.5), counterbores still 1 mm deep, rear end round R5 -> R2.** Same M4x8, same holes, same machining.
  Dry fire: edge 216 MPa, **u 0.79**, slot corner 173 MPa, **u 0.63** (two mesh sizes, within 3 %). Normal shot: 200 MPa, u 0.72 on yield, 0.76 on 25 000 cycles. Screws 0.66, threads 0.59.
- What stays: a contact line under the middle screw's shank, 0.03 % strain (0.29 % today); mean bearing there u 0.28. So "no yield" is met everywhere except that contact mark.
- Alternative: his shape unchanged in 7075-T6: 365 MPa worst, u 0.79, no yield anywhere, not even that line. Costs a piece of 7075, so it is his choice.
- The screws must be 12.9: 8.8 reaches u 1.02 today and 1.13 in the thicker holder. The joint slips in every shot (0.02 mm), so blue threadlocker on these three (reasoned).
Auditor first: `docs/dryfire/holder/model.py` (joint, preload), `variants.py` (`t1r2`), force balance: joint friction + screws = 3920 N.

## Numbers
Simulated on assumed friction (0.1, worst), preload (3500 N per screw) and yield curves. Whole holder. u on yield 276 MPa (6061-T6) unless said.
| Quantity | Glued (FIELDS-TODAY) | Real joint, today | Real joint, proposed | Source |
|---|---|---|---|---|
| Dry fire, slot corner | 224 MPa, 0.81 | 227-231 MPa, 0.84 (3 meshes) | 168 / 173 MPa, **0.63** | `docs/dryfire/holder/results.json` |
| Dry fire, former glued corners | 368-391 MPa, 1.42 | 94-126 MPa, 0.46 | 73 MPa, 0.26 | same |
| Dry fire, edge behind the rear screw | 62 MPa | yields, 0.126-0.133 % strain (3 meshes) | 217 / 216 MPa, **0.79** | same |
| Dry fire, line under the shanks | - | up to 0.29 % strain | 0.03 % strain (middle) | same |
| Shot 1608 N, that edge | 55 MPa | 284 MPa, 0.05 % strain, u 1.03 | 200 MPa, 0.72 (one density) | same |
| Shot, slot corner | 104 MPa | 130 MPa, 0.47 | 87 MPa, 0.32 | same |
| Fatigue at 25 000 cycles, edge (allowed 264 MPa, assumed) | - | 1.07 | 0.76 | `shot.json` |
| M4 12.9 worst (middle), dry fire: static | - | 0.60 (8.8: 1.02) | 0.66 (8.8: 1.13) | `results.json` |
| M4 12.9, shot: amplitude against 302 MPa (assumed) | - | 51 MPa, 0.17 | 51 MPa, 0.17 | `shot.json` |
| Hole bearing, middle (386 MPa, assumed) | - | 0.23 | 0.28 | `hand.json` |
| Riser threads: pull / sideways | - | 0.25 / 0.40 | 0.29 / 0.59 (1 mm less engaged) | `hand.json` |
| Friction carries, of 3920 N | all | 970 N (1870 at friction 0.2) | 922 N | `results.json` |
| Movement, dry fire | 0 | 0.05 mm, comes back to under 0.01 | 0.035 mm | same |

Riser, first thread's rim: 0.4-0.5 % strain in 0.1-0.4 mm3 (dry fire), 0.03-0.11 % (shot). It is the sharp edge of the bonded thread in the model; not converged, not judged.

One screw touching first (0.1 mm play on the others, friction 0.2, today's shape): worst M4 0.56 instead of 0.51. Not solved at friction 0.1; scaled by the same +10 %: about 0.66 today and 0.73 proposed (estimate).

| Other fixes tried, dry fire, friction 0.1 | edge behind the screw | slot corner | verdict |
|---|---|---|---|
| R2 only | 275 MPa, 0.004 % | 224 | just at yield |
| R2 + rear screw 1 mm forward | 262 MPa | **246** (0.89) | slot corner gets worse |
| R5 + rear screw 1 mm forward | 0.138 % strain | 254 | no |
| R2, rear screw without its counterbore | 202 MPa | 202 | hole rim under the head 292 MPa, u about 1 |
| 1 mm thicker, R5 kept | 273 MPa | 173 | u 0.99 |
| **1 mm thicker + R2 (`t1r2`)** | **216 MPa** | **173** | **pick** |
| Today's shape in 7075-T6 (`m7`, yield 460) | 354 MPa, 0.77 | 227, 0.49 | works, his choice |

Room: nothing within 20 mm of the thicker outer face except its own riser and limbs (`docs/dryfire/holder/room.py`, twin mesh px2_2026-12-25, export pose only). Mass +6.4 g per holder (computed).
Geometry: holder and riser CAD files' SHA-256 are the ones in `data/cad_sync/derived.json`.

## Decisions
- 2026-12-25 Decided: half model on the plane of symmetry, rear 40 mm of the riser, screws as plain 4.0 mm bars joined to the riser from 0.35 mm down; why: solver time.
- 2026-12-25 Decided: M4 judged on the thread section (8.78 mm2) with pull, bending and shear together. 12.9 is needed; HW-BUY already lists it.
- 2026-12-25 Decided: 1 mm thicker plus R2, over 7075, dowels or moving the screw; why: geometry first (lock 12-21), one part changes, no new hole or tool, u under 0.85 at every spot that is not a contact line.
- 2026-12-25 Decided: M4x8 kept in the thicker holder (4.15 mm of thread instead of 5.15); why: already on the list, threads at u 0.59. M4x10 would give the mm back.
- 2026-12-25 Decided: gmsh is not repeatable here, so a finished solve is read back from its folder (`run.py <case>@<folder>`), never re-run.
- 2026-12-25 Decided: normal shot at friction 0.2 not solved; why: 0.1 is the worse one in every dry-fire case.

## Next steps
For the CAD task, after his yes: both rear holders, outer face +1 mm, counterbores 1 mm deep, rear round R2; check the head room over a whole shot; re-export the twin and the holder's fields.
The FE redraws only the last 12 mm; the last 4 mm at each arm's tip keep R5 there, far from the stressed spots.

## Open for Gabriel
"Are you okay for changing the two rear limb holders to 1 mm thicker with a smaller round at the back, so the thin edge behind the last screw stops bending?" Picture: `docs/cards/HOLDER-SLIP_edge.png`.
The other way: same shape, made in 7075.
