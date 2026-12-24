# HANDLE-DESIGN-3: the folding handle, option 3: the boldest improvement

## Why
Gabriel 12-23 ~22:57: "incorporating the folding handle ... to avoid having the handleSwivel thing and the rear cocking handle which is too small. The idea I chose is having the handle fold back and up". Then: "First , a concept with the structural parts and mechanical needs laid out; what needs to be what thickness to be strong enough, how it snaps shut and stays snug etc. Then a design that keeps the current aesthetic and maybe improves on it. Then I validate. Then cad and so on". And: "Until I validate, develop in parallel several options so i can pick and select" (Gabriel 12-23 ~23:05). This is the second step, one of four options drawn at the same time. **It ends with his validation: no CAD, no twin work follows by itself.**

## Inputs to use, not re-derive
- HANDLE-CONCEPT: `docs/handles/fold/CONCEPT.md` (parts, thicknesses, latch, stops): the structure stays; what he said on it, if anything, in `docs/handoffs/HANDLE-CONCEPT.md` or the lock.
- Today's look: HandleLeft/Right, HandleMiddle, TopHandle, Tensioner, risers, plates and limbs in the newest export; the twin's materials and colours.

## Lock lines
DESIGN_LOCK rule 2 (looks are his); `run2/lock/6_solidworks.md` "Added metal follows the part"; "His shop"; internal corners R1.1 or more.

## Steps
1. Read the bow's own design language and write it in five lines: its curves, edge rounds, window shapes, line directions, how parts meet, the scalloped finger loop, black, aluminium and wood. Pictures of today's rear end from the angles used later.
2. Design the handle in it: a new handle that looks as if it had always been there, down and folded; the outline flows into the cheeks and the riser; the pivot, latch and thumb release are part of the shape, not blocks hung on it (the blue ears of 12-13 are what to avoid). Real grip shape for a hand. Parts may be merged if the concept's thicknesses hold.
3. **This task's direction: improve on the look.** Free to redraw the whole rear end around the handle (cheeks, rear cover, latch), so that folded it finishes the back line of the bow and down it is the best grip of the three. Still recognisably this bow, still machinable by him. Mechanism: Pull and turn, see "Locks" below.
   **Thin it (Gabriel 12-24 ~01:20):** "I did make the handles way wider for the lever to go through it, it's terrible ergonomically. The folding handle eliminates that constraint so we can, keeping my style, make it thinner. Another agent's task will be to not keep my style and just do their best so I can compare and see if it gives me ideas". Today's grip is 47.1 mm wide side to side (30 mm swivel for the lever's path plus two 8.3 mm cheeks) and 148 to 168 mm around; hands want 25 to 40 mm wide and 100 to 125 mm around (`docs/handles/HANDLE_SKETCHES.md`). That width is a leftover of the lever, not part of his style: don't carry it over. The concept's 42 x 32 mm oval is a start, not a target: find the width the hand likes best down AND folded, as thin as the concept's metal and 3 mm of wood allow. Taper the body into the slim grip so it doesn't look like a thin stick under a wide block; check whether the cheeks above z -24 can slim down too (what they hold: `docs/handoffs/HANDLES.md`). Give width, depth and girth next to today's.
   **Locks (Gabriel 12-24 ~01:00, after the concept's picture):** "I need a small animation for 2 and 3 to really see it. It's not urgent so I'll think about it during the night and tomorrow and agents can keep thinking about it too". No lock is chosen or dropped. So the three options each carry a different one, and each task also works on its lock's weak points (CONCEPT.md section 6). **This option: Pull and turn; one motion if possible, a lighter pull (64 N now), no play left along the slot, a catch that can't open by a straight pull**. If it can't be made good, say why with numbers before changing to another. Show the lock working in a cutaway in the motion of step 5.
   Other agents draw the other directions (HANDLE-DESIGN-4: free of his style, HANDLE-DESIGN-1: stays closest to today, HANDLE-DESIGN-2: wood grip, metal bones): don't look for a compromise, make this one as good as it can be. One finished design, on the concept's shared interface, so he can combine parts of the four. Machinable in his shop, set-ups counted; checked in 3D along the whole motion against the arm's sweep and the hand room.
   **Fold angle (Gabriel 12-24 ~01:50):** "There should be a study for what angle it should fold be to be most ergonomic and if it's going to be ergonomic, also you have all night for the catalogue". Use HANDLE-ERGO's result (`docs/handles/fold/ergo/result.json`: angle, band, pin, rake, tilt), not the concept's 150 degrees by habit; redo the clearance checks at that angle. If the study says the folded grip is uncomfortable, design for what it says would fix it.
4. Check what the styling changed: thinnest section of each structural part against the concept, and solve again where it got thinner. **Solve the handle's metal in both positions** (knock with the grip down; folded: over-folding knock and cocking with the lock in its second place), two meshes, on Winder: the concept solved only the grip-down knock, and hand values proved low there (0.44 by hand, 0.74 or more solved).
5. For him: clean 3D stills in the bow's real materials (rear three-quarter down and folded, side, a close-up of the latch, one with the hand), and a short motion of folding and locking, beside today's rear end. Little text. **Same cameras, light, size and names for all four options**: use `docs/handles/fold/render.py` (from HANDLE-CONCEPT), so the coordinator can put them side by side. The coordinator asks him.

## Subagents, CPU and RAM (Gabriel 12-24 ~01:25)
"Just pile them on and allow them to have subagents too so we go ham on tokens staying good on CPU and RAM and have a real handle mechanism catalogue tomorrow". So for this task the one-subagent rule of `CLAUDE.md` is lifted: up to 3 at a time, for sketches of variants, research, an attack on your own design, pictures. They start none of their own, and you check every number and picture yourself. Tokens are free, this PC is not: every geometry, solid or picture script runs one at a time through `C:/PX2work/scratch/handle_catalogue/kit/slot.py <script> [args]` (two at a time for all handle agents, low priority, waits for memory), under 1.5 GB and about 2 minutes, longer ones in the background in parts that save as they go.
A lock catalogue grows meanwhile in `C:/PX2work/scratch/handle_catalogue/cards/` (`BRIEF.md` beside it, read only): look at it once before you fix the lock. If a card there suits this design clearly better than the lock named above, draw that one and say so.

## Added 12-24 04:15 (from HANDLE-ERGO and the catalogue's independent checks)
- **The comfortable pull presses 57 to 73 N (89 nose up) along the folded grip, towards the hinge.** So the grip needs a small shelf or flare that stops the hand there, looking like part of the shape; and **no release may open when a hand slides or presses that way** (the repaired Hook had that fault: 34 to 49 N opened it at the lever's stop). Test the release with 105 N in that direction.
- Fold angle 150 degrees; 130 to 165 feels the same, so take another angle in that band only if it buys the design something. Grip: the same flat-sided oval works in both positions, about 1 : 1.5, 95 to 117 mm around, no finger grooves on the palm side when folded (palm and fingers swap sides). Where his style asks for scallops, keep them shallow and say what they cost.
- Cocking load at the pin: add the bow's own weight, about 2.1 N m (1.99 kg at 106 mm): 17.9 pulled square, 23.6 at 120 N on the lever; a jammed lever gives 33.1. Check the lock and the neck at these.
- Solve the NECK at the bow's corner and the foot of the folded notch, not only the lock: hand sums missed them on six catalogue cards. R4 at the neck's corner and R2 at the notch helped without width.
- The base plate of the concept was too weak in a rearward knock: use the strengthened one from HANDLE-CONCEPT.

## Output
`docs/handles/fold/option3/`: `DESIGN.md` (one page), solids (STEP) built from named round dimensions so the later CAD is easy, the pictures and motion.

## Done when
The option is shown with real shapes, checked against the concept and the arm's sweep, with its good and bad points in three lines. The coordinator asks it; CAD tasks are written only after his answer.

## Size and budget
- Size: 3.5 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
His CAD, the twin, buying.
