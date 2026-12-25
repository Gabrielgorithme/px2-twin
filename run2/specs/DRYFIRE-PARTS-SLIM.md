# DRYFIRE-PARTS-SLIM: the dry-fire-proof cable mount made slimmer, inside 15 mm stock

## Why
DRYFIRE-PARTS' shape `s9` holds a dry fire but is 16.6 mm tall (today 12.6) and looks heavy. Gabriel, 2026-12-25 10:18, on its picture (question DRYFIRE-PARTS-LOOK): "Slimmer shape and make sure it fits within 15mm stock". More finger room at the safety button was in the option we recommended to him, not in his words: an aim, not his limit. He sees the result before it goes in his CAD.

## Inputs to use, not re-derive
- `docs/handoffs/DRYFIRE-PARTS.md`, `docs/dryfire/parts/README.md` (2 session 5, 3 dimensions of `s9`, 7 room), `tens.json`, `root.json`, and its scripts `geom.py`, `tens.py`, `root.py`, `clear.py`, `overlap.py`: extend them, don't rewrite them.
- Today's part: `docs/cad/DRYFIRE-GAINS/Tensioner_c325.step`, 12.6 mm tall (measured on the export). `s9`: 16.6 mm.
- Load 5050 N in the cable, upper case 5350 N, real rope load. The weak spots are known: slot edge, slot's lower rim, arm root front edge, rear corner, middle pocket corner.

## Lock lines
`run2/lock/3_trigger.md` (Tensioner mount: its two M4 screws and seat stay), `run2/lock/2_build.md` (dry fire). Gabriel 12-24 on the cams: "don't add material only where it's needed breaking the flow of the part, keep it coherent as a whole".

## Files
- Read: `docs/dryfire/parts/`, `docs/cad/DRYFIRE-GAINS/`
- Change: `docs/dryfire/parts/` (new rows and shapes beside the old), `docs/cards/DRYFIRE-PARTS-SLIM_look.png`, the handoff
- Must not change: his CAD, the cam, NutV2, the handles

## Numeric rules
- **Whole height of the finished part at most 14.5 mm** (15 mm stock, Gabriel 12-25, a real limit; 0.5 mm is left for facing both sides).
- u 0.85 target at 5050 N (guideline); no yield, u < 1, at 5050 and 5350 N (real limit).
- Gap from the safety button to the arm: today 3.9 mm, `s9` 0.5. Aim for 2 mm or more, as much as the strength allows. The safety bolt must stay free at Safe, Fire and over-push.

## Steps
1. Hand estimate first, a table of at most four ways and what each gives in height, strength, look and finger room. Ideas to weigh, not orders: thicken the arm upwards instead of only downwards (its top is about 5 mm below the plate's top) with the knob sunk or lower so the cable height stays right; a tapered or bevelled lower edge on the free nose; a smaller nose where the stress is low; a lower screw head or a shorter knob, stock parts only.
2. Linear or one-density runs to sort them, then a contact solve of the winner on two meshes at 5050 N and one at 5350 N.
3. Clearances over the whole cycle (cable, carriage, sear, plates, handle, safety bolt), tool access with his cutters, cable length against today, bolt energy, mass.
4. STEP files and a table of named round dimensions, today against new, for DRYFIRE-PARTS-CAD.
5. One picture for Gabriel in the manner of `C:/PX2work/run2_state/cards/DRYFIRE-PARTS_look.png`: today, `s9` and the slim one, on the bow, same camera, plus the cut through the safety button with the gaps and the total heights (15 mm stock drawn as an outline). No codes or file names in it.
6. If no shape reaches u 0.85 within 14.5 mm, give the best one that stays under 1.0 at 5350 N with its numbers. Do not go over the height.

## Done when
A shape at most 14.5 mm tall with its strength on two meshes, clearances, dimensions, STEP files and the picture; or the best that fits, with what it lacks said plainly.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: heavy (solves on Winder, at most 250,000 nodes, one at a time). needs_sw: none. Audit tier hint: full

## Depends on
- none (DRYFIRE-PARTS is merged)

## Out of scope; stop and park if
His CAD (DRYFIRE-PARTS-CAD draws it after his yes); the cable and its strands; lowering a limit; made-to-order steel parts.
