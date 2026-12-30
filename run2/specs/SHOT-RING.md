# SHOT-RING: do the parts ring in a normal shot too, and what does that do to their fatigue

## Reduced on 2026-12-30 (replaces the steps below)
Gabriel, 12-30: "I think that's getting out of the hobby territory [...] I had in mind that by tonight the queue would be empty", then "Keep the findings already achieved from it". So: no new solves; write down what is found; the two fatigue rows get the root's load (solved if already there, scaled by the dry fire's ratio otherwise); ringing only if the existing script gives it in minutes, else "not studied" in the notes; over 0.85 is reported, not chased. The rear holder's pin-hole solve, the 250 gr variant and the full cycle count are dropped.

## Why
POST-SWING and PARTS-RING (12-30) showed that a dry fire makes the riser, the rear limb holder and the tensioner's arm swing, 1.2 to 2 times over the load followed at once. Nobody has asked it for a normal shot, which comes back 5000 times (25 000 cycles). Also, the riser's and rear holder's fatigue rows still use the limb end's load; the limbs' root pushes harder (yield rows were corrected). If the shot has the same ratio, the riser goes from u 0.47 to about 0.53 and the rear holder from 0.66 to about 0.73, before any ringing. The parts are cut after this.

## Inputs to use, not re-derive
- `docs/handoffs/POST-SWING.md`, `docs/dryfire/swing/posts/` (push at the root, `gives.py`), `docs/dryfire/ring_parts/` and its handoff (arm's modes, hold on the riser's lip, 2 % damping likely), SHOT-SWING's 190 gr crowds, `px2_twin/effort/rows.json`
- Today's shapes: riser with the R6 corner (RISER-CORNER-CAD, in his CAD since 12-30); the tensioner's low edge is being changed (TENSIONER-EDGE-CAD): judge today's shape and, when its handoff is there, the new one

## Steps
1. From the 190 gr crowd (250 gr beside it): push at the limbs' root, cable at the knob, axle, per swing. Correct the two fatigue rows' load.
2. Ringing on those histories for the same parts as in PARTS-RING, at 2 and 5 % damping; a part that follows at once gets one line.
3. Cycles: a ringing part swings many times per shot. Count them (rainflow, Miner) against the project's fatigue line for 7075 and 6061, with the mean stress; 5000 shots times 5. State u as the other rows do.
4. The rear holder's 10 mm pin hole: one contact solve at the ringing dry-fire load and one at the shot's, two mesh densities where u passes 0.6. Its row note says what ringing does, as the riser's does.
5. Over 0.85: the cheapest shape cure as a proposal, with its number.

## Files
- `docs/ballistics/shot_ring/` (scripts, json, one page), `px2_twin/effort/` rows and pins old against new, handoff. No CAD

## Done when
Every fatigue row whose load comes through the limbs' root or the cable has the right load and a ringing answer, counted in cycles, simulated on assumed damping.

## Size and budget
- Size: 4 agent-hours. Test budget: 15 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
A limit or the 5 times factor would have to move.
