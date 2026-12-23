# HANDLE-CONCEPT: how the folding rear handle works and how thick each part must be

## Why
Gabriel 12-23 ~22:57: "incorporating the folding handle ... to avoid having the handleSwivel thing and the rear cocking handle which is too small. The idea I chose is having the handle fold back and up". Then: "First , a concept with the structural parts and mechanical needs laid out; what needs to be what thickness to be strong enough, how it snaps shut and stays snug etc. Then a design that keeps the current aesthetic and maybe improves on it. Then I validate. Then cad and so on". This is the first step: mechanics only, no styling. And: "Until I validate, develop in parallel several options so i can pick and select" (Gabriel 12-23 ~23:05), so this task sizes **several complete mechanisms**, not one.

**The idea:** one handle does two jobs. Down: the pistol grip, instead of `HandleSwivel` between the two lower cheeks. Folded back and up: what the holding hand pulls against while cocking, instead of the finger loop at the back (`TopHandle`, 90 mm wide, three M6x16), which is too small.

## Inputs to use, not re-derive
- Concept A of 12-13: `docs/handles/3d/REAR_HANDLE_3D.md`, `docs/handles/HANDLE_SKETCHES.md` (hand data, today's grip measured, the arm's sweep, 2 mm rule), their scripts; `docs/handoffs/HANDLES.md` (what each handle part carries, wood study), `FE-HANDLE.md`, `TWIN-UI4-C.md`, `TENSIONER-CORNER.md`. A kept `TopHandle` and did not check the folded grip as a cocking handle: both are new here.
- Today's geometry: the newest export or mesh of HandleLeft/Right (changed 12-22), HandleMiddle, TopHandle, Tensioner, PlateArm, riser and limbs, not the 12-07 one.

## Lock lines
Hand force at the ArmSpacer grip <= 120 N; design target u <= 0.85, 25 000 cycles; "His shop"; bought parts are stock; 2 mm to the moving arm.

## Steps
1. **What it must do**, one list with a number each: every job of HandleSwivel, TopHandle (loop, swivel stop, "slider guide" in SAFE-NEW: find what that is) and the lower cheeks, so none is lost; grip size and angle down (hand data); grip size, angle and hand room folded, with a 95th-percentile hand, clear of limbs, cams, string and cables; the arm's whole sweep.
2. **Loads**, each labelled: holding and aiming; cocking (the pull on the lever comes back into the folded handle: size and direction along the stroke, from the linkage); a knock or the bow leaned on the handle in both positions; the shot's jerk; the lever pulled by mistake with the grip still down (what gives, what must not break).
3. **The structural parts and their thickness:** pivot pin, ears, grip core, latch, both stops, screws into HandleMiddle and the cheeks. For each: the load path in one line, the thickness needed for u 0.85 (hand calculation; FE only where u is over 0.6 or the shape decides), the thickness chosen, the margin. In 7075, and in wood with a metal core or sleeves where the hand is, so the design can pick.
4. **How it snaps shut and stays snug:** at least three latch principles compared (spring plunger that clicks by itself on a ramp, over-centre, spring ball with a wedge face, or better), on: closes with one hand without looking, release within reach of the thumb without letting go, cannot open under any load of step 2, no rattle and no play at the grip end (a wedge or taper that takes up wear and garage tolerance of 0.1 mm), force to open and close, 5 000 cycles, bought parts with source and price class, wear, and what a failure does. The same for the folded position: it must stay up by itself, and take the cocking load on a solid stop, not on the latch.
5. **What changes on the parts he has:** cheeks, HandleMiddle, TopHandle, Tensioner corner, screws; what disappears; mass before and after.
6. **At least three complete mechanisms**, really different in how they lock, stay snug and stop (and in pivot or grip construction where that helps), each worked through steps 3 to 5 to the same depth. All on one shared interface (same mounting faces and screws, arm sweep, hand positions), so he can take the latch of one with the shape of another. A table of what each is good and bad at; your favourite named with the reason, none dropped. Write the shared part first (steps 1, 2 and the interface) and commit it early. Name what is assumed and what a cardboard, wood or printed mock-up would settle (his own hand).

## Output
`docs/handles/fold/CONCEPT.md`; a script with the numbers; `docs/handles/fold/render.py`, which draws any set of solids on today's bow with fixed cameras, light and materials (rear three-quarter down and folded, side, latch close-up, with the hand, fold motion) for the three design tasks; a simple block model (STEP and mesh) of each mechanism's structural parts, both positions; one picture for him, the mechanisms side by side: the section through pivot, latch and stops, down and folded, each part with its thickness and what it carries in plain words, the arm's sweep, and the hand. No question needed: the coordinator shows it to him while HANDLE-DESIGN-1, -2 and -3 go on.

## Done when
A reader can say for each structural part what loads it, how thick it must be and why, and how the handle locks without play in both positions.

## Size and budget
- Size: 3.5 agent-hours. Test budget: 5 min. Memory class: light (an FE solve goes to Winder). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
Styling, CAD, the twin, buying. If the folded grip cannot be both clear of the arm and a good cocking handle: say so with the best compromise, in the handoff.
