# HANDLE-ERGO: 150° stays, 130 to 165° feels the same; tolerable if the hands close, not easy

## Result (session 1, 2026-12-24)
Status: ready.
- **Fold angle 150°, band 130 to 165°** (simulated arm model, assumed postures). Under about 125° the hands meet at the end of the stroke; from 170° the lever hand needs his full 120 N. One stop is enough. Pin, rake 18°, no tilt, no extra lean: unchanged.
- **Comfortable? Yes, if** he pulls the hands towards each other. Even then the worst item is at 0.95 (level) and 0.94 (nose down) of its limit for a median man, 1.06 to 1.08 with DGUV's stricter forearm-turn limits. A small weak man is over (1.25 to 1.36). Pulled square, nobody holds it (1.45 to 1.51).
- **Against today's loop:** better with the bow upright (0.95 against 1.32 level); worse on its side (0.89 against 0.73) and at the hip (1.82 against 1.61). How big the gap is depends on the accepted forearm turn; it does not reverse.
- **Lock load does not depend on the fold angle** (statics): 15.8 N·m square, 21.5 at 120 N, 8 to 11 with the hands closing. Clearances at 150° rechecked with the concept's functions and equal to `interface.json`.
- For the four designs: a small shelf at the pin end of the grip (57 to 89 N along it), flat oval about 28 × 42 mm, front and back equally round, no finger grooves.
- Nothing measured. Nothing existing changed: no CAD, no twin, HANDLE-CONCEPT's files untouched.
- Audit first: `arms.py` (`torques`, `evaluate`), then the limits in the sources table of `ERGO.md`.

Page: `docs/handles/fold/ergo/ERGO.md`. Picture: `docs/cards/HANDLE-ERGO_angle.png`.

## Numbers
"Share" = worst load or bend divided by its own limit; 1 = at the limit.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Share at 150°, level / nose down / nose up / side / hip | 0.95 / 0.94 / 1.08 / 0.89 / 1.82 | 1 | - | simulated | `docs/handles/fold/ergo/result.json` |
| Same, today's loop | 1.32 / 1.39 / 1.17 / 0.73 / 1.61 | 1 | - | simulated | same |
| Bow leaned 45 to 75°, 150° / today | 0.83 / 0.77 | 1 | - | simulated | same |
| Lever hand force at 150° | 100 to 109 N (120 nose up) | 120 N | 11 to 20 N | simulated | same |
| Hand to pulling hand, 130 / 150 / 165° | 35 / 70 / 89 mm | > 0 | - | geometry | `clearance.json` |
| Hand to bow, 130 / 150 / 165° | 37 / 25 / 16 mm | > 0 | - | geometry | same |
| Grip to the arm's sweep, 120 to 200° | 30.1 mm | 2 mm | + 28.1 mm | geometry | same |
| Lock torque, square / at 120 N | 15.8 / 21.5 N·m | - | any fold | simulated; scaled | same |
| Aiming, 18° rake | bend +2 to -8°, 2.6 N·m | ±10° | - | hand calc. | `result.json` |

## Decisions
- 2026-12-24 Decided: keep 150°; alternatives 135 to 140°; why: same comfort within the search noise, more room between the hands, and three mechanisms are already drawn there.
- 2026-12-24 Decided: no weighted comfort score, the worst item against its own published limit, every item kept; why: the spec asks for no invented score.
- 2026-12-24 Decided: "best posture found by search", not one fixed posture; why: nobody recorded his; real use is a little worse.
- 2026-12-24 Decided: right hand holds in every run; why: the bow is symmetric, the other way is the mirror image.
- 2026-12-24 Decided: solves ran on Winder through `tools.fe.pyjob` (616 + 128 + 24 + 20 + 18 cases); why: this PC was full. Mesh and picture scripts went through `slot.py`. Short checks of the arm model (under a minute) ran here without the gate.
- 2026-12-24 Decided: the picture shows 150° against 180°, not "best against 150°"; why: the best is 150°.
- 2026-12-24 Decided: the five "front of the bow" rows of batch 1 were removed and rerun in batch 2; why: a bug when the grip points along the bow (fixed in `arms.py`); no other row used that case.
- 2026-12-24 Decided: no `card.json`; why: this is not a mechanism.

## Next steps
None. HANDLE-DESIGN-1 to -4 can keep 150°; take the grip notes above. Optional for Gabriel: the 20 minute mock-up in `ERGO.md`.
