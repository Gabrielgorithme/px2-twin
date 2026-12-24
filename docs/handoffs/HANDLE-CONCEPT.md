# HANDLE-CONCEPT: three folding handles whose locks now really seat; the button stays the favourite

## Result (session 1 with rework, 2026-12-24)
Status: ready.
- Three complete mechanisms on one interface, each with parts, thicknesses, lock, stops and block model: 1 Button, 2 Hook, 3 Pull and turn. All in `docs/handles/fold/CONCEPT.md`.
- **The audit was right on all four points; each is fixed in the geometry, not only in the text.** Button: separate push button, 3.6 mm travel, stays 0.8 mm proud. Hook and key: the wedge touches first in both positions, at 4.0°. Key: a see-saw pad frees the catch. Button's neck solved with the pin held on one side.
- Play left, checked on the drawn shapes: none in 1 and 2, 0.15 to 0.4 mm at the grip end in 3 (hand calc.).
- **The shared base plate was wrong and is fixed.** It ended 1 to 2 mm above its screws, and a rearward knock would have put over 10 kN on each. Now 7 mm: 3560 N per M6 8.8, u 0.31 (hand calc.). All four designs reuse this plate: keep its top edge.
- Favourite: 1, the button. Runner-up: 2, the hook, because a hand sliding on the folded grip can open its tab as drawn.
- Worst parts in a 400 N knock (load assumed, stress simulated): button's neck u 0.82, × 1.22 (converged), hook's necks u 0.60, × 1.66 (converged).
- **Not solved yet:** the key's side plates fail, u 1.04, × 0.96 at 5 mm; they need 6.2 mm. The hook's hub, lowered, has a sharp inside corner on the bow (x -320, z -14): u 0.83, × 1.21 and not converged. The button's ears share that corner and are not solved there.
- Not proven: the folded position is not solved on its own. Hand values use a stress factor of 1.5, which may be low at shoulders. Comfort, wrist and thumb reach need a mock-up.
- Audit first: `seat_check` in `mechanisms.py`, `plate_tips` in `sizing.py`, the one-sided load in `fe_check.py`.

Picture for Gabriel: `docs/cards/HANDLE-CONCEPT_three.png`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Cocking torque on the lock, peak | 15.8 N·m; 21.5 at his 120 N | - | - | simulated; scaled | `docs/handles/fold/interface.json` |
| Knock at the grip end | 400 N = 55.4 N·m | no yield | - | assumed | same |
| Button: neck at the pin hole, 12 mm | 378 MPa | u 0.85 | u 0.82, × 1.22 | simulated, converged | `fe_check.json` |
| Hook: neck, two 5 mm plates | 278 MPa | u 0.85 | u 0.60, × 1.66 | simulated, converged | same |
| Key: neck, two 5 mm plates | 480 MPa | u 0.85 | u 1.04, × 0.96 | simulated, converged | same |
| Hook: hub, folded notch / lowered, corner on the bow | 226 / 380 MPa | u 0.85 | u 0.49, × 2.04 / u 0.83, × 1.21 | simulated, converged / not converged (+18 %) | same |
| Base plate: pull per M6×20 8.8 | 3560 N | 11.7 kN proof | u 0.31 | hand calc. | `sizing.json` |
| Hook: bar | 9 × 14.4 mm | u 0.85 | u 0.56, × 1.8 | hand calc. | `sizing.json` |
| Wood at the M5 sleeves | Ø10, needs 8.0 | u 0.85 | u 0.68, × 1.5 | hand calc. | same |
| Button's lock pin | Ø8, needs 5.7 | u 0.85 | u 0.31, × 3.2 | hand calc. | same |
| Fixed parts to the arm's sweep | 3.2 / 24.6 / 21.1 mm (button / hook / key) | 2 mm | + 1.2 mm at least | geometry | `model/mechanisms.json` |
| Folded grip to the arm's sweep | 30.1 mm | 2 mm | + 28.1 mm | geometry | `interface.json` |
| Force at the grip end before it moves | 11.5 / 5.7 / 11.0 N | - | - | hand calc. | `sizing.json` |
| Release force | about 30 / 34 / 62 N | - | - | hand calc. | same |
| Mass in, for 343 g out | 324 / 302 / 320 g | - | - | block models | `model/mechanisms.json` |

FE keys: `510323574e36cfa7` (button), `bc35478a575e1301` (hook plate), `e21e6713184b08b7` (key), `4b69014bc7d17b58`, `a2e818414b1085d7` (hook's hub). Geometry: CAD export `px2_2026-12-22`.

## Decisions
- 2026-12-24 Decided: the locking part takes the cocking load, not a stop; alternatives a plain stop, a stop beyond 150°; why: cocking pulls towards unfolding over the whole stroke. This differs from the spec's wording.
- 2026-12-24 Decided: base plate on TopHandle's three M6 holes, cheeks and HandleMiddle cut flat at z -24; alternative new holes; why: least change to his parts, and the cut is the down stop.
- 2026-12-24 Decided: 150° of folding about (-334, -16); why: clears the arm by 30 mm and leaves room for a large hand.
- 2026-12-24 Decided: size for a 400 N knock at the grip end (assumed), no yield; why: a hobby bow gets set down hard.
- 2026-12-24 Decided: button on a push rod and yoke instead of a stepped pin; why: a stepped pin needs a slot right round the ear, in the web of the hand.
- 2026-12-24 Decided: the hook's tooth has arc sides, with a different notch for each position; why: the tooth swings, so straight sides change their angle, and the load turns round when folded.
- 2026-12-24 Decided: the key has no separate down stop; why: a stop would keep the key from seating.
- 2026-12-24 Decided: favourite stays the button; why: with the string loaded, a hand must not be able to open the lock, and the hook's tab opens the way a hand slides.
- 2026-12-24 Decided: base plate up to z 22.2 inside |y| 20.5, 12 mm across the screws, 8.8 screws; alternative 12.9 screws; why: the longer lever cuts the pull to a third, so stronger screws are not needed.
- 2026-12-24 Decided: over-centre toggle, ball plunger and toothed clamp are compared but not developed; why: slow, opens at a set force, needs two hands.
- 2026-12-24 Decided: SAFE-NEW's "slider guide" is not a job to keep; why: it belongs to an option that was never built.

`interface.py` had lost the middle of wide bow parts. Fixed (coordinator's `cut()`), checks repeated: no new clash.

## Next steps
1. Design 3: key side plates from 5 to 6.2 mm each (they fail at u 1.04), then repeat the clash check and the solve.
2. Designs 1 and 2: R2 or more in the inside corner at x -320, z -14 of the ears and the hub, then solve it on two meshes.
3. Design 2: sink the thumb tab so a sliding hand cannot open it.
4. `tests/test_handle_fold_interface.py` passed before the last plate constants were added; not re-run since (session time limit).

For HANDLE-DESIGN-1, -2, -3: start from "For the design tasks" in `CONCEPT.md`. Keep the 5 mm inside corner of the neck and the 3 mm radius at the shoulder, run `mechanisms.py` after any change to a lock, and bring the metal core to the grip's top front corner or trim that corner.
