# CAD-RESYNC-RISER: the rounder riser corner and the new tensioner edge reach the twin

## Why
RISER-CORNER-CAD changed both riser halves. The twin, its stress pictures and the Effort rows still have the R3 corner; the dry-fire picture (310 MPa) also adds the post's push and the limb's pull at the same instant, which POST-SWING showed never happens.

## Steps
0. TENSIONER-EDGE-CAD changes both tensioners: one read for both parts; tensioner pictures and rows on its saved shape, a row for the low edge (with ringing in its note), PARTS-RING's table as the source.
1. Read the bow back, close the refusals, new mesh set, masses (as CAD-RESYNC-BOW, riser and tensioner).
2. Riser pictures latched, shot and dry fire solved on the saved shape: dry fire at the pull alone (POST-SWING's loads, 80 % on the 10 mm pin). Effort rows from the same solves; the ringing stays in the row's note.
   Confirm on the saved R6 shape with its real 1 mm rims both the window corner and the neighbour window's corner (-278.4, 23.6, z 26, tension), two meshes; expected u about 0.67 at both, about 0.8 ringing.
   Row note for `cam_h1_hole_wall_cf`: u 0.995 at rule 28's 5050 N, 1.02 at the 5162 N of nine dry fires in ten (SHOT-SWING): the small permanent mark Gabriel accepted on the cams; rule 28's cable stays 5050 N (coordinator, 12-30).
   The tensioner's new low-edge row carries both the dry fire's yield and the 25 000-cycle fatigue figure with ringing (TENSIONER-EDGE-CAD's handoff has them on the new shape, made with `docs/ballistics/shot_ring/arm.py`).
   Its note also gives the spread: level cable, 2 % damping, 0.967 nine in ten, 1.006 highest, 2 of 30 dry fires pass yield; cable 0.5 degree low, 15 of 30 (a hidden mark, no bend: known, left as is).
   Row note for `cam_post_neck_fatigue`: margin 1.47 for one pull a shot, 1.35 with every swing counted; with ringing 1.18 (2 % damping) to 1.25 (5 %) against Gabriel's 1.3, not settled: the string's short spikes may be the bow model's own (SHOT-RING). No new study.
3. Slow tests that pin the riser pass or have their pins shown old against new.

## Done when
`cad_stale` clean, `merge_problems` empty, no picture "older shape", Effort's riser row is today's shape.

## Size and budget
- Size: 2 agent-hours. Test budget: 20 min. Memory class: heavy. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
New studies (Gabriel 12-30, hobby scope): one read, the pictures, the rows and pins, done. A side finding is one line in the handoff.
A read shows a change nobody made on purpose.
