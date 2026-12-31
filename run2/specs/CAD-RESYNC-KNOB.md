# CAD-RESYNC-KNOB: the new cable knob reaches the twin

## Why
KNOB-B-CAD changes `Tensioner`, `CableKnob` and their screw. The twin, its stress pictures and the Effort rows still show the big shoulder screws.

## Inputs to use, not re-derive
- `docs/handoffs/KNOB-B-CAD.md`, `KNOB-B-CHECK.md`, `KNOB-LOOK.md`; `docs/handoffs/CAD-RESYNC-RISER.md` (how the last read of this bar was done).

## Steps
1. One read of the bow, refusals closed, new mesh set, masses (about 60 g less).
2. Stress pictures and Effort rows of the bar, the knob and the screw on the saved shape, from the solves of KNOB-B-CHECK where the shape is the same, solved again where it is not: latched, shot, dry fire.
   The shoulder screw's and nut's rows go; the low rear edge keeps its row with the ringing and its spread in the note.
3. The cable's path in the twin lies in the new groove, at its height and round its floor, not through the knob to its centre (`checks/string_clearance.py`: "drawn cable inside the knob" was 2.36 mm on 12-26, called
   drawing only). Gabriel saw the same fault in the CAD on 31 December: here it is fixed, not noted. Numbers from the scene through the whole cycle, both sides.
4. Tests that pin these parts pass, or have their pins shown old against new.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 2 agent-hours. Test budget: 20 min. Memory class: heavy. needs_sw: edit. Audit tier hint: full.

## Depends on
- KNOB-B-CAD (the saved parts)

## Out of scope; stop and park if
New studies. A read that shows a change nobody made on purpose.
