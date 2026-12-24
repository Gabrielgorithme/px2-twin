# HANDLE-DESIGN-4: the folding handle, option 4: free of his style

## Why
Gabriel 12-23 ~22:57: "incorporating the folding handle ... to avoid having the handleSwivel thing and the rear cocking handle which is too small. The idea I chose is having the handle fold back and up". Then: "First , a concept with the structural parts and mechanical needs laid out; what needs to be what thickness to be strong enough, how it snaps shut and stays snug etc. Then a design that keeps the current aesthetic and maybe improves on it. Then I validate. Then cad and so on". And: "Until I validate, develop in parallel several options so i can pick and select" (Gabriel 12-23 ~23:05). This is the second step, one of four options drawn at the same time. **It ends with his validation: no CAD, no twin work follows by itself.**

## Inputs to use, not re-derive
- HANDLE-CONCEPT: `docs/handles/fold/CONCEPT.md` (parts, thicknesses, latch, stops): the structure stays; what he said on it, if anything, in `docs/handoffs/HANDLE-CONCEPT.md` or the lock.
- Today's look: HandleLeft/Right, HandleMiddle, TopHandle, Tensioner, risers, plates and limbs in the newest export; the twin's materials and colours.

## Lock lines
DESIGN_LOCK rule 2 (looks are his): this option is free by his own request, to compare; "His shop"; internal corners R1.1 or more.

## Steps
1. **This task's direction: forget his style, do your best.** Gabriel 12-24 ~01:20: "I did make the handles way wider for the lever to go through it, it's terrible ergonomically. The folding handle eliminates that constraint so we can, keeping my style, make it thinner. Another agent's task will be to not keep my style and just do their best so I can compare and see if it gives me ideas". This is the comparison piece: the best folding rear handle you can design for this bow, as a good product designer and a good engineer would, with your own outline, proportions, surfaces, material mix and details. Do not read the other options' folders, and do not imitate today's handle. Three quick, clearly different directions first (rough 3D or outline, half an hour in all), pick the strongest, say in one line why, and keep the other two as small pictures: they may give him ideas.
2. Start from the hand, not from the bow. Down: rake, reach to the trigger, palm swell, web of the hand, thumb rest, room for four fingers. Folded: what the holding hand pulls against. `docs/handles/HANDLE_SKETCHES.md` has the hand data (25 to 40 mm wide, 100 to 125 mm around; today 47.1 mm wide and 148 to 168 mm around, only because the lever had to pass through it).
3. Free: every outline, the lock (any of the concept's three, or a better one you size to the same loads), the cheeks below the plate stack, the rear cover, wood or metal. Not free: it folds back and up as he chose, the concept's loads and thicknesses (or your own sizing to u 0.85 or less), 2 mm to the arm's sweep, hand room, HandleMiddle's and the plate stack's jobs, the trigger, the Tensioner, what sits on frozen parts. Machinable in his shop (wood and 7075, 3-axis; no 3D printing unless you make the case), set-ups counted, bought parts from stock. One finished design, on the concept's shared interface where you keep it, so he can take parts of it.
   **Fold angle (Gabriel 12-24 ~01:50):** "There should be a study for what angle it should fold be to be most ergonomic and if it's going to be ergonomic, also you have all night for the catalogue". Use HANDLE-ERGO's result (`docs/handles/fold/ergo/result.json`: angle, band, pin, rake, tilt), not the concept's 150 degrees by habit; redo the clearance checks at that angle. If the study says the folded grip is uncomfortable, design for what it says would fix it.
4. Check what the styling changed: thinnest section of each structural part against the concept, and solve again where it got thinner. **Solve the handle's metal in both positions** (knock with the grip down; folded: over-folding knock and cocking with the lock in its second place), two meshes, on Winder: the concept solved only the grip-down knock, and hand values proved low there (0.44 by hand, 0.74 or more solved).
5. For him: clean 3D stills in the bow's real materials (rear three-quarter down and folded, side, a close-up of the latch, one with the hand), a short motion of folding and locking with the lock in a cutaway, and the two directions not taken, small, beside today's rear end. Little text. **Same cameras, light, size and names for all four options**: use `docs/handles/fold/render.py` (from HANDLE-CONCEPT), so the coordinator can put them side by side. The coordinator asks him.

## Subagents, CPU and RAM (Gabriel 12-24 ~01:25)
"Just pile them on and allow them to have subagents too so we go ham on tokens staying good on CPU and RAM and have a real handle mechanism catalogue tomorrow". So for this task the one-subagent rule of `CLAUDE.md` is lifted: up to 3 at a time, for sketches of variants, research, an attack on your own design, pictures. They start none of their own, and you check every number and picture yourself. Tokens are free, this PC is not: every geometry, solid or picture script runs one at a time through `C:/PX2work/scratch/handle_catalogue/kit/slot.py <script> [args]` (two at a time for all handle agents, low priority, waits for memory), under 1.5 GB and about 2 minutes, longer ones in the background in parts that save as they go.
A lock catalogue grows meanwhile in `C:/PX2work/scratch/handle_catalogue/cards/` (`BRIEF.md` beside it, read only): look at it once before you fix the lock. If a card there suits this design clearly better than the lock named above, draw that one and say so.

## Added 12-24 04:15 (from HANDLE-ERGO and the catalogue's independent checks)
- **The comfortable pull presses 57 to 73 N (89 nose up) along the folded grip, towards the hinge.** So the grip needs a small shelf or flare that stops the hand there, looking like part of the shape; and **no release may open when a hand slides or presses that way** (the repaired Hook had that fault: 34 to 49 N opened it at the lever's stop). Test the release with 105 N in that direction.
- Fold angle 150 degrees; 130 to 165 feels the same, so take another angle in that band only if it buys the design something. Grip: the same flat-sided oval works in both positions, about 1 : 1.5, 95 to 117 mm around, no finger grooves on the palm side when folded (palm and fingers swap sides). Where his style asks for scallops, keep them shallow and say what they cost.
- Cocking load at the pin: add the bow's own weight, about 2.1 N m (1.99 kg at 106 mm): 17.9 pulled square, 23.6 at 120 N on the lever; a jammed lever gives 33.1. Check the lock and the neck at these.
- Solve the NECK at the bow's corner and the foot of the folded notch, not only the lock: hand sums missed them on six catalogue cards. R4 at the neck's corner and R2 at the notch helped without width.
- The base plate of the concept was too weak in a rearward knock: use the strengthened one from HANDLE-CONCEPT.
- **Lock, coordinator 12-24 04:40:** the catalogue in `C:/PX2work/scratch/handle_catalogue/cards/` has checked and repaired versions now, better than the concept's first drawings. For this option, free choice, as before; the checked cards with state ok are listed in `page/checks.json` and `check/*/verdicts.json`. Gabriel has chosen none yet; copy the model, not only the idea, and keep its notes' open points.

- **Half-locked is the dangerous case (12-24 05:50, `C:/PX2work/scratch/handle_catalogue/check/halflock/REPORT.md` and `kit/FINDINGS.md`):** if he pulls before the lock has dropped in, almost every lock can hold and then slip in mid-pull. Measure this slip zone (mm short of home at the grip end, friction 0.08 to 0.3, both positions) with their engine, make it as small as you can (45 degree lead-in, corner of 0.2 mm at most on the loaded side; no 23 degree nose), and give the lock a mark that only the home position covers. Say the zone in DESIGN.md.
- Also from the catalogue's 3D sweep: a pin on a tilting lever walks sideways in its slot (Button 2 could stay locked): size the slot from the real tilt. No wood under 3 mm over a moving part: open a window as part of the shape.
- If you use the button layout (lock pin in one ear): its neck (u 0.82) is the tightest spot, then the left ear's folded corner (0.84 recorded, about 0.76 with the folding pin's force included): put added metal there first.
- Before you fix the lock, read its card again in `cards/`: the versions still improve tonight (Thumb bolt's nose, Button 2's slot, Hook 3's window).

## Output
`docs/handles/fold/option4/`: `DESIGN.md` (one page), solids (STEP) built from named round dimensions so the later CAD is easy, the pictures and motion.

## Done when
The option is shown with real shapes, checked against the concept and the arm's sweep, with its good and bad points in three lines. The coordinator asks it; CAD tasks are written only after his answer.

## Size and budget
- Size: 3.5 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
His CAD, the twin, buying.
