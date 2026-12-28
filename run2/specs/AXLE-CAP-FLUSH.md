# AXLE-CAP-FLUSH: hold the cam axles with nothing sticking out, and survive a shot without a bolt

## Why
The small caps that hold the cam axles have two flush M3x8 each. In a dry fire they are over yield even in 12.9 (u 1.14, bending 566 of 1256 MPa; the thread's real 2.05 mm at u 1.00; `docs/handoffs/FRONT-SAFE.md`, `docs/dryfire/cap_screws/`). M4 socket heads hold (u about 0.8) but stand 4 mm out. Gabriel 12-28: **"It really looks back [bad] with the screws sticking out so I'd like to try other options"**. The look is his: this task ends with a choice for him, not with a CAD edit.

## What counts, in this order
1. Nothing sticks out: flush, clean, in the flow of the part. 2. Holds one dry fire with no yield and no fracture (u at most 0.85 on yield) and 25 000 shots. 3. Fewest set-ups and parts on his 3-axis mill (4 mm cutters or smaller, T-cutter, drill press; no sharp inside corner, no square hole); fewer screws are welcome, steel pins are fine. 4. Light: this mass sits on the limb tip and costs arrow energy (give grams and J). 5. Cam room 0.4 mm and string room 1.3 mm kept. 6. The cam, bearing and axle can still be taken out.

## Ideas to start from, look for better ones
- **No cap at all.** The clamp becomes one piece anyway (LIMBCLAMP-ONE, pocket of LIMB-PRESS) and slides onto the limb end along the limb. So the axle can sit in a plain closed bore in each clamp: cam, bearing, axle and both clamps go together first, then slide onto both limbs as one set. That would drop 4 caps and 8 screws. Prove or refute: the order of assembly with string and cables, room to slide both clamps on at once, which face the bore is cut from and whether that adds a set-up, wall thickness round the closed bore, what keeps the axle in, taking a cam out again at the bench.
- Cap kept, flush: countersunk M4 12.9 in a thicker cap; low heads sunk in a deeper cap; steel pins across instead of screws; a step, key or dowel that stops the cap from leaning, so the M3 no longer bend (its lean is 4.32 mrad, the bending is nearly half the stress); deeper thread than 2.05 mm where the clamp has the metal.
- Say why today's cap exists before removing it.

## How
- Design first, solve second. Use subagents side by side, each on another family, and one that attacks the results (a Fable 5.2 agent). Drop weak ideas on hand sums.
- Solve the best two in contact with `docs/dryfire/cap_screws/model.py`, on Winder, on LIMBCLAMP-ONE's clamp with LIMB-PRESS's pocket. Dry fire 4750 N, shot 2020 N, friction 0.10 and 0.20, two mesh densities on the governing number. Check it on today's M3 (u 1.14) first.
- AXLE-PLAY works on the same clamp's axle length and limb play: read its handoff if it is there; a closed bore changes how the axle ends are held, so say what that does to its numbers.

## Done when
- One table: today, M4 raised, and the two or three that pass: u in a dry fire and shot, parts, screws, set-ups, grams, J, how it goes together.
- One picture for Gabriel in the style of `C:/PX2work/scratch/handle_pics/out/axle cap screws.png` (script `caps.py` beside it in `handle_pics/`): today and the passing options side by side, same view, same light, shapes as solved.
- A recommendation in one sentence. No question asked by you: hand the picture path and the sentence to the coordinator in the handoff.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full
