# HANDLE-DESIGN-5: his picks in one handle: wood on two metal bones, folding on the swing links

## Why
Gabriel's swipes, 12-24 23:31 to 23:37, called "my answers for the handle" on 12-25: kept "Wood on two metal bones" (HANDLE-DESIGN-2), "Swing links" and "Thumb ledge" ("Keep as backup"); dropped the other three handles and 13 locks, among them Thumb bolt, the lock design 2 is drawn with. His order (12-23): a design, "Then I validate. Then cad and so on". So: one drawn, checked design for him to validate.

## Inputs to use, not re-derive
- `docs/handles/fold/option2/` and `docs/handoffs/HANDLE-DESIGN-2.md`: the look, wood, bones, base, scripts, clearance and strength cases
- `C:/PX2work/scratch/handle_catalogue/` (read only): `cards/move_swing-links/` (notes.md, model.py, calc.py), `cards/knife_thumb-ledge/`, `check/halflock/REPORT.md`, `check/STEEL.md`
- `C:/PX2work/run2_state/HANDLE_PICK_NOTES.md`: what the audits left open for option 2
- `run2/specs/HANDLE-DESIGN-2.md`: ergonomics, loads (knock 55.4 N m, cocking 23.6, jammed lever 33.1), hand and arm room

## Lock lines
DESIGN_LOCK rule 2; "no custom steel parts" (12-24): milled parts 7075, bought dowels and screws as sold; "His shop"; internal corners R1.1 or more; added metal follows the part; u 0.85 or less.

## Files
- New: `docs/handles/fold/option5/`, `docs/handoffs/HANDLE-DESIGN-5.md`
- Must not change: his CAD, the twin, the other options

## Steps
1. Fit the swing links to option 2: same grip, wood and two visible bones; the bones are the handle plates of the links if that works. The links, key and thumb lever belong to the shape.
2. Work on the card's weak points first: 28.8 mm at the links (33 over the screw heads) and 11 parts with about 20 set-ups; the short links' stubs only 0.2 mm beside the long link (0.5 fits at the same width; he asked about this contact himself on 12-24); play from four pins; the 3 to 5.6 mm short-of-home band; a 390 g mass. Say what each cost or gained.
3. Whole motion in 3D: no contact, 2 mm or more to the arm's sweep, finger room at the links (no pinching), release not opened by a hand pressing or sliding (105 N along the grip).
4. Solve in both positions, knock and cocking, with real contact at the pins: ears on the bow (0.84 by hand), the cam's horn (0.80 in 2D), stubs, short links, bones, base. Two meshes where u is 0.6 or more. Big solves on Winder.
5. If it can't hold 0.85, or is clearly worse in the hand than option 2: draw the same handle with Thumb ledge, his backup, and show both. Compare the two in a short table either way: width, parts, set-ups, mass, play, how it feels to use.
   **Grip finish (Gabriel 12-25, required):** the knurl of his first prototype (crossed ball-end-mill passes, zones with flowing borders, a smooth band between) "or something better". Photo: `C:/PX2work/run2_state/cards/handle_ref/first_prototype_ball_mill_knurl.jpg` (local only).
6. For him: one picture, down and folded side by side, bow's real materials, almost no text. No film, no picture series (Gabriel 12-25: "Let's stop with the images and animations"). Park with it: is this the handle to put in the CAD?

## Done when
One design with solids (STEP, named round dimensions), checked clearances and strength, and the one picture; parked for his yes. CAD tasks are written only after it.

## Size and budget
- Size: 4 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
His CAD, the twin, buying.
