# HANDLE-ERGO: which fold angle is best for the hand, and is the folded handle comfortable at all

## Why
Gabriel 12-24 ~01:50: "There should be a study for what angle it should fold be to be most ergonomic and if it's going to be ergonomic, also you have all night for the catalogue". HANDLE-CONCEPT folds 150 degrees because that clears the lever by 30 mm and leaves room for a large hand, not because a hand likes it. Its own numbers are a warning: if the lever is pulled square, the holding wrist sees 19.1 N m, against 17.0 at today's loop. The four designs wait for this answer.

## Inputs to use, not re-derive
- `docs/handles/fold/interface.py`, `interface.json` (branch run2/HANDLE-CONCEPT or main): pivot, 150 degrees, 18 degree rake, the lever's sweep (-7 to -139.7 degrees about (-229.9, 6)), the hand force along the stroke (88.4 N peak, 120 N his limit), clearances.
- `docs/handles/HANDLE_SKETCHES.md`: hand data (ANSUR II), today's grip measured, sources. Masses and balance of the bow: `docs/ballistics/masses.md` and what the concept uses.

## Lock lines
`run2/lock/2_build.md` "Rear handle: folds back and up" with its sub-lines; hand force at the ArmSpacer grip <= 120 N; DESIGN_LOCK rule 1 (every number labelled, failures reported as they are).

## Steps
1. **How he can hold it.** The bow is pistol-sized; one hand holds the folded handle, the other works the lever. Nobody recorded his posture: work out the 3 or 4 likely ones (bow level in front of the chest, nose down, held low against the hip or thigh, bow on its side), holding hand left and right, and say which the lever's path favours. Mark them `assumed`.
2. **A simple model of both arms** (shoulder, elbow, wrist, palm; 5th, 50th and 95th percentile sizes, sourced): for every fold angle from 60 to 200 degrees in 5 degree steps, and over the whole lever stroke: wrist bend and side bend against comfortable ranges, turning load on the wrist, forearm and shoulder against published strength for that posture, how much of the pull the two hands can take straight against each other, the grip's angle in the palm, whether the knuckles, wrist or forearm touch the bow, the limbs, the string or the lever. Real sources (hand tools, push and pull strength, pistol grip and crank studies), read, linked and quoted in your own words; no invented comfort score: show the parts it is made of.
3. **More than the angle:** move the folding pin (30 mm each way), the folded grip's lean, a sideways tilt of the pin, hand height above or below the bow's axis. Which of them helps most for the wrist? Is the best grip shape the same down and folded (thickness, which edge the pull presses on)? And the load on the lock at each angle, since a comfortable angle that doubles it is a trade to show.
4. **Down position too:** is 18 degrees of rake the best for aiming with this trigger reach and weight balance?
5. **The honest answer:** is a folded pistol grip a good cocking handle at all? Compare on the same scale with today's 90 mm loop, a plain T or bar across the bow (hand turned 90 degrees), and holding the bow by the front. If folding is only as good as today, or worse in some posture, say so in the first line. He chose folding, so also say what would make it good.
6. **Robustness:** the best angle with its band ("anything from A to B feels the same"), per posture and hand size, what flips the answer, and whether two or three folded stops would be worth it.
7. **A 20 minute check at home, optional for him:** one cardboard or scrap wood mock-up with the angle adjustable, what to feel for, what result would change the angle. No force test needed.
8. Attack it: a subagent tries to break the recommendation (other posture, other sizes, a wrong sign, a wrong source) before you hand in.

## Output
`docs/handles/fold/ergo/`: `ERGO.md` (one page, answer first), `ergo.py`, `result.json` (`fold_deg`, `band_deg`, pin, rake, tilt, what each option scores), one phone-readable picture for him (720 px wide: the arms at the best angle and at 150 degrees, wrist angle marked, a small curve of comfort against angle with the band), and `card.json` in the catalogue's format if it helps (`C:/PX2work/scratch/handle_catalogue/BRIEF.md`).

## Done when
A recommended folded angle with its band and a plain yes, no or "yes if" on comfort, for his likely postures, with sources; the effect on clearances and on the lock's load checked with the concept's own functions.

## Size and budget
- Size: 2.5 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: full
- Subagents: up to 3 at a time (Gabriel 12-24 allowed them for the handle work); they start none of their own. Every geometry or picture script runs through `C:/PX2work/scratch/handle_catalogue/kit/slot.py`, one at a time, under 1 GB.

## Out of scope; stop and park if
His CAD, the twin, buying, choosing a lock. The folding idea itself stays his choice.
