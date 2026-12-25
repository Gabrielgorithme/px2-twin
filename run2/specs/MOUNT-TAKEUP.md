# MOUNT-TAKEUP: the cable mount holds a dry fire wherever its take-up slot is used

## Why
The slim mount in his CAD holds the 5050 N dry fire with the knob near the front of its take-up slot (pocket corner u 0.81 at the very front, about 0.86 at the drawn place, 0.53 mm back). Slid back it doesn't: 462 MPa of 460 yield at 2 mm, 814 at the rear end (arm alone, linear, scaled). His string sheet tells him to slide it back to take up a long cable. DRYFIRE-PARTS-CAD's audit, 12-25. Any use the sheet allows must meet rule 28.

## Inputs to use, not re-derive
- `docs/handoffs/DRYFIRE-PARTS-CAD.md`, `docs/dryfire/parts/` (`drawn.py`, `drawn_sub.json`, "places"), the contact solve at the slot's rear end `drawn_rear` (cache key c3c6ae27e3ff50aa): read it first.
- `docs/strings/BUILD_STRINGS.md` sections 3, 4 and 6 (aim 178.7 to 180.7 mm; 1.0 of slot = 0.77 of cable; growth in use), `docs/established/CAD-A3.md` (slot, setting b).

## Lock lines
Rule 28; `run2/lock/2_build.md` "Tensioner in 15 mm stock" (approved `w13`: 14.0 mm tall, arm 10.0, 2.5 mm above the safety button); limb strain 0.77 % at full draw (real limit).

## Files
- Change: his `Tensioner` (and knob parts if needed), `docs/strings/BUILD_STRINGS.md` and its script, `docs/dryfire/parts/`, `docs/handoffs/MOUNT-TAKEUP.md`
- Must not change: outline seen from above beyond what step 3 allows, the riser mount, the cam

## Numeric rules
- Ledger #28; target u 0.85; stock 15 mm

## Steps
1. How much slot is really needed: cable making tolerance (2.0 mm window), bedding, growth in use, limb and part tolerances. Sourced from the string sheet, one number with its parts.
2. Stress at the drawn place (0.53 mm back) and at the end of that needed travel, with contact, two densities where u is 0.6 or more; the cable's real vertical pull.
3. Pick the least change that meets u 0.85 over the needed travel, or no yield if 0.85 costs too much. In this order: a shorter slot (only what step 1 needs, the rest filled with metal); more metal at the middle pocket and rear corner; the slot moved forward. Within 14.5 mm height, 2 mm above the safety button, his milling.
4. If it looks the same as the approved picture at arm's length: draw it (copies first, backup, his sketch corrected, nothing stacked), rebuild clean, solve the drawn part. If the look changes: park with one picture.
5. The string sheet: new pin-to-pin length for the new mount (path 2.4 mm longer per cable by hand; measure it in his CAD; a cable made to the old length would strain the limbs about 0.79 %, over 0.77), slot limits, what to do past them (make the cable again, never extra twist).

6. **Before saving in his CAD, ask the session COORDINATOR (SendMessage) and wait for its go:** each save of `PX2.SLDASM` stops merges that read it (CLOSER-IN-SIM, STRETCH-ON). Compare the places of all parts you did not touch before and after the save (limit 0.001 mm) and put that in your branch as JSON.

## Done when
The slot's whole travel in the CAD meets rule 28, and the sheet matches the CAD's cable path within 0.1 mm.

## Size and budget
- Size: 3 agent-hours. Test budget: 15 min. Memory class: medium (solves on Winder). needs_sw: edit. Audit tier hint: full

## Depends on
- DRYFIRE-PARTS-CAD: the part it corrects

## Out of scope; stop and park if
A new look, a new bought part, or a slot too short for the tolerance of step 1.
