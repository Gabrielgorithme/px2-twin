# CLOSER-IN-SIM: the latch simulation uses the closer as drawn

## Why
`latch_contact` runs its own closer: pin 0.49 mm off the CAD (an old 2.28 degree carriage tilt) with an old bushing, and no midarm contact. So the animation and Play show a latch margin of 0.200 mm while the check list says 0.93 mm on the drawn closer (TWIN-TRUTH-FIX handoff).

## Steps
1. Read pin place and bushing outline from the CAD export after CLOSER-CLEAR-CAD, as `cad_contact.py` does for the sear and trigger; no typed numbers.
2. Midarm as a stop for the closing nut.
3. One latch margin in sim, animation, Play and check list; old against new for every pinned value that moves, with the reason.
4. A test that fails when the sim's closer and the CAD's differ by more than 0.05 mm.

## Done when
All four places give the same margin; no clash of closer, nut and midarm in any frame of the animation.

## Size and budget
- Size: 2.5 agent-hours. Test budget: 15 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
Shape changes; trigger and sear contact.
