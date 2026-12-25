# CUSHION-ONE-OP: every iglidur cushion of the carriage can be milled in one set-up

## Why
Gabriel 12-23 ~16:50, on the carriage stills: "I noticed on the carriage pictures that one of the iglidur sliding bushings can't be machined in 1op, to be fixed". The coordinator read the 12-07 meshes (the part files are older, 11-29 and 12-03): three shapes have the fault, not one. On each, the round flange stands out past the oblong body at the sides, and the body stands out past the flange at the ends, so there is an undercut from either face.

| Part, configuration | Flange | Body along the slot | Body past the flange |
|---|---|---|---|
| `Bearings/2x1 Oblong Slider` | round, 6 mm, 1 mm thick | -3.55 to 3.55 | 0.55 mm at both ends |
| `Bearings/2x2 Oblong Slider`, Default | round, 6 mm, 2 mm thick | -3.55 to 3.55 | 0.55 mm at both ends |
| `Bearings/2x2 Oblong Slider`, RearPin_D5 | round, 8 mm, 2 mm thick | -5.55 to 3.55 | 1.55 mm at one end |

`2x1 Oblong Slider Trimmed`, its mirror and `4.3x0 Oblong Slider` have no undercut: leave them.

## Inputs to use, not re-derive
- His CAD now (read back first: which configurations exist, which are used, the table above).
- `docs/handoffs/SLIDE-CHK.md` (cushion material and loads), `docs/established/CUSHIONS-BACK.md`, `docs/handoffs/CAD-CARW.md`, `run2/lock/6_solidworks.md`; helpers `sw_interference.py`, `clearance()` first, the interference tool last.

## Lock lines
DESIGN_LOCK "Design target and limits" (geometry first, without asking), "CAD and hardware".

## Files
- Change: the two part files above, with a backup; `docs/cad/CUSHION-ONE-OP/`, `docs/cards/CUSHION-ONE-OP_done.png`, `docs/handoffs/CUSHION-ONE-OP.md`
- Must not change: the oblong body (its length, width and end radii bear in the slot), the bore, the flange thickness, the plates, the pins, the three good shapes

## Steps
1. Read the parts back and list every configuration with its undercut faces. Output: table.
2. Make the flange cover the whole body: its outline becomes the old round flange and the body's outline joined (straight tangent sides, no notch), so every step faces the same way and body, flange and bore are cut from one side, then parted off. Nothing gets smaller. Alternative only if there is no room at an end: say how much is missing and choose the smallest change to the flange, not to the body.
3. Room: the longer flange against the plates' slot ends, spacers, screws, pins, the lever and the other cushions through the whole travel (straight slot and stow curve, both ends), at least 0.2 mm from anything it doesn't slide on, on a copy first.
4. Prove "one set-up" with numbers for all the cushions' configurations: no face looks away from the tool except the bottom one. Output: area of undercut faces before and after (after: 0).
5. Apply in his CAD with a backup; rebuild with no error, interference list as before. One simple 3D picture, old against new, for him.

## Done when
No carriage cushion has an undercut from its machining side, in his CAD, with the room it needs and one old-against-new picture.

## Size and budget
- Size: 1 agent-hour.
- Test budget: 5 min
- Memory class: sw
- needs_sw: edit
- Audit tier hint: full

## Depends on
- Nothing; the SolidWorks lane only.

## Out of scope; stop and park if
A plate or a pin would have to change, or the body would have to get smaller. The twin's shapes follow in CAD-RESYNC-LAST.
