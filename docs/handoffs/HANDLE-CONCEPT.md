# HANDLE-CONCEPT: three folding handles that seat, release and stay under u 0.85; the button stays the favourite

## Result (session 1, third rework, wording only, 2026-12-24)
Status: ready.
- Three complete mechanisms on one interface: 1 Button, 2 Hook, 3 Pull and turn. All in `docs/handles/fold/CONCEPT.md`. **The designs use Hook 3** of the handle catalogue instead of the hook drawn here (named there with its leftovers).
- **Key:** the catch pin is loose in its strip and stays square; it lifts 3.1 mm, 0.6 mm clear of the hub. Side plates 6.5 mm at the neck: u 0.80 (was 1.04).
- **Button:** the wood has room for the yoke's and rod's full travel; the yoke's pocket is open on the right, because only 1.5 mm of wood would be left.
- **Corner on the bow (x -320, z -14):** R4 in hub and ears. Ear lowered u 0.73, hook's hub lowered u 0.52, both converged.
- **Checks:** `clashes()` moves 3D bodies, wood and tilting parts included. No overlap above 0.5 mm³ in the poses tried (locked; opening and pulling in ten steps; swinging every 5°). It does report the two faults of the audit when they are put back.
- **Files:** every STEP solid, both positions, is within 0.04 % of its drawn volume; `solids()` stops above 0.5 %. STEP, GLB, masses and renders made again.
- **Tightest spot:** the button's left ear, folded, is u 0.84 as solved (R1.5 corner above the folding pin). That is conservative: about 0.76 with the folding pin's force (estimate from audit 2, not solved). The button's neck, u 0.82, is then the tightest.
- Not proven: right ear not solved; the necks folded not solved on their own; springs under button, hook and pad not drawn; nothing stops the key's swing while the grip is pulled; in all three the metal stands out of the oval wood near the top. The 400 N knock is assumed and sets most thicknesses. Comfort and thumb reach need a mock-up.
- Audit first: `Part.section`, `clashes`, `occ_part` in `mechanisms.py`; `held` and `ear_case` in `fe_check.py`.

Picture for Gabriel: `docs/cards/HANDLE-CONCEPT_three.png`.

## Numbers
All stresses: 400 N knock at the grip end (assumed), limit 460 MPa, target u 0.85.

| Quantity | Value | Margin or u | Label | Source file |
|---|---|---|---|---|
| Cocking torque on the lock, peak | 15.8 N·m; 21.5 at his 120 N | - | simulated; scaled | `docs/handles/fold/interface.json` |
| Button: neck, 12 mm | 376 MPa | u 0.82, × 1.22 | simulated, converged | `fe_check.json` |
| Button: left ear, lowered / folded | 334 / 388 MPa | u 0.73, × 1.38 / u 0.84, × 1.18 | simulated, converged | same |
| Hook: neck, two 5 mm plates | 278 MPa | u 0.60, × 1.66 | simulated, converged | same |
| Hook: hub, lowered / folded | 241 / 233 MPa | u 0.52, × 1.91 / u 0.51, × 1.97 | simulated, converged | same |
| Key: neck, two 6.5 mm plates | 368 MPa | u 0.80, × 1.25 | simulated, converged | same |
| Key: hub, lowered / folded | 193 / 192 MPa | u 0.42, × 2.4 | simulated, converged | same |
| Key: catch pin 5 mm, 400 N straight pull | needs 3.3 mm | u 0.24, × 4.2 | hand calc. | `sizing.json` |
| Base plate: pull per M6×20 8.8 | 3560 N | u 0.31 | hand calc. | same |
| Fixed parts to the arm's sweep (limit 2 mm) | 3.2 / 24.6 / 21.1 mm | + 1.2 mm at least | geometry | `model/mechanisms.json` |
| Play at the grip end | none / none / 0.15 to 0.4 mm | - | geometry; hand calc. | same, `sizing.json` |
| Release force | about 30 / 34 / 62 N | - | hand calc. | `sizing.json` |
| Mass in, for 343 g out | 314 / 286 / 312 g | - | block models | `model/mechanisms.json` |

FE keys: `04a4e8efee2d6f1b` (button's neck), `25b28b1dc0fe1ee4`, `3d991c39735874fb` (ear), `8970436a9e25b9b9` (hook's plate), `985e7f835ec36bd4`, `58eea577aeeec6db` (its hub), `459708d0905c19fa` (key's plate), `f9a8fb2063334d9c`, `10e5130f9b3b619f` (its hub). Geometry: CAD export `px2_2026-12-22`.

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

- 2026-12-24 Decided: free the key's catch with a loose joint, not the catalogue's thumb hook; why: smaller change, and that hook is at u 0.88.
- 2026-12-24 Decided: key's plates 6.5 mm at the neck, milled to 5 mm inside the wood; alternative 6.5 mm all along; why: the grip is only 32 mm wide.
- 2026-12-24 Decided: the yoke's pocket is open on the right; alternative 1.5 mm of wood over it; why: it would break.
- 2026-12-24 Decided: GLB bodies come straight from the drawn sections, no longer from a mesh of the STEP; why: same shape, volume checked, minutes faster.

## Next steps
1. Design 1: R4 or more at the ear's corner (x -337, z -2), check the room, solve the folded ear again; solve the right ear.
2. Design 2: draw Hook 3 with the leftovers listed in `CONCEPT.md`, section 4.
3. Design 3: round the top of the strip's post, choose the spring under the pad.
4. All: trim the metal at the top of the grip, or let it show.

For HANDLE-DESIGN-1, -2, -3: start from "For the design tasks" in `CONCEPT.md`; run `mechanisms.py` after any change to a lock.
