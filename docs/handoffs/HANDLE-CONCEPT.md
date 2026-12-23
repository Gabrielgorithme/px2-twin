# HANDLE-CONCEPT: three working folding handles, sized; the push-button lock is the favourite

## Result (session 1, 2026-12-24)
Status: ready.
- Three complete mechanisms on one shared interface, each with parts, thicknesses, latch, stops and block model: 1 Button (tapered 8 mm pin), 2 Hook (back lock), 3 Pull and turn (tapered key). Favourite: 1; runner-up: 2. All in `docs/handles/fold/CONCEPT.md`.
- The folded grip works as a cocking handle in the CAD geometry: 30.1 mm from the grip to the arm's sweep, 102 mm of grip for a 96 mm hand. Comfort and wrist torque (19.1 N·m if the lever is pulled square, 17.0 today, simulated) need a mock-up.
- **Differs from the spec's wording:** cocking always tries to unfold the handle, so a plain stop cannot take that load. The locking part itself takes it, as a solid pin, hook or key loaded across its release direction; the spring never does.
- Governing part: button's neck at the lock-pin hole, u 0.74, margin 1.35 (simulated, two meshes, +2.8 %) under an **assumed** 400 N knock. Everything else is at u 0.68 or less.
- No play in 1 and 2; 3 keeps 0.15 to 0.4 mm along its slot (hand calc.).
- Mass: 343 g goes away, 297 to 299 g comes in (block models).
- Not done: the folded direction was not solved in FE (cocking scaled from the solved case: about 132 MPa, u 0.39). Tapered-plunger sizes and prices could not be read.
- Nothing existing was changed: no CAD, no twin.
- Audit first: loads in `interface.py`, then the "neck" rows of `sizing.py` against `fe_check.json`.

Picture for Gabriel: `docs/cards/HANDLE-CONCEPT_three.png`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Cocking torque on the lock, peak | 15.8 N·m; 21.5 at his 120 N | - | - | simulated; scaled | `docs/handles/fold/interface.json` |
| Knock at the grip end | 400 N = 55.4 N·m | no yield | - | assumed | same |
| Button: neck at the pin hole | 12 mm, needs 10.4 | u 0.85 | u 0.74, × 1.35 | simulated, converged | `fe_check.json`, `sizing.json` |
| Hook: neck, two plates | 2 × 5 mm, needs 6.6 | u 0.85 | u 0.56, × 1.78 | simulated, converged | same |
| Key: neck, two plates | 2 × 5 mm, needs 7.2 | u 0.85 | u 0.61, × 1.6 | hand calc. | `sizing.json` |
| Wood at the M5 sleeves (button) | Ø10, needs 8.0 | u 0.85 | u 0.68, × 1.5 | hand calc. | same |
| Button's lock pin | Ø8, needs 5.6 | u 0.85 | u 0.29, × 3.4 | hand calc. | same |
| Three M6×20 8.8 | 4360 N each | u 0.85 | u 0.34, × 3.0 | hand calc. | same |
| Fixed parts to the arm's sweep | 3.2 / 23.1 / 21.1 mm (button / hook / key) | 2 mm | + 1.2 mm at least | geometry | `model/mechanisms.json` |
| Folded grip to the arm's sweep | 30.1 mm | 2 mm | + 28.1 mm | geometry | `interface.json` |
| Force at the grip end before it moves | 14.8 / 5.9 / 11.0 N | - | - | hand calc. | `sizing.json` |
| Release force | about 20 / 34 / 55 N | - | - | hand calc. | same |

FE keys (cached): `8b06f7f76488c164` (button), `f8c9b3bfada976ec` (hook). Geometry: CAD export `px2_2026-12-22`.

## Decisions
- 2026-12-24 Decided: the locking part takes the cocking load, not a stop; alternatives a plain stop, a stop beyond 150°; why: cocking pulls towards unfolding over the whole stroke.
- 2026-12-24 Decided: base plate on TopHandle's three M6 holes, cheeks and HandleMiddle cut flat at z -24; alternative new holes; why: least change to his parts, and the cut is the down stop.
- 2026-12-24 Decided: 150° of folding about (-334, -16); why: clears the arm by 30 mm and leaves room for a large hand.
- 2026-12-24 Decided: size for a 400 N knock at the grip end (assumed), no yield; why: a hobby bow gets set down hard, and cocking alone would give thinner parts.
- 2026-12-24 Decided: 4° wedge with a spring in every mechanism; why: takes up 0.14 to 0.17 mm of error and cannot be pushed out by the load.
- 2026-12-24 Decided: over-centre toggle, ball plunger and toothed clamp are compared but not developed; why: slow, opens at a set force, needs two hands.
- 2026-12-24 Decided: SAFE-NEW's "slider guide" is not a job to keep; why: it belongs to an option that was never built.

## Next steps
None for this task. For HANDLE-DESIGN-1, -2, -3: start from "For the design tasks" in `CONCEPT.md`; round the notch at (-308.7, -23.9), bring the metal core to the grip's top front corner, or trim that corner.
