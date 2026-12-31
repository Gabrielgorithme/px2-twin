# KNOB-B-CHECK: knob B's last two open points, so that the CAD gets its final shape

## Why
Gabriel picked B on 31 December: a separate `CableKnob` with a spigot, held by one flush M6 countersunk screw from below. KNOB-LOOK's auditor left two points:
the screw could jam in the knob's blind thread before it clamps, and the 0.88 at the bar's low rear edge was read on A's bar, not on B's.

## Inputs to use, not re-derive
- `docs/handoffs/KNOB-LOOK.md` and `docs/dryfire/knob_look/` (`model.py`, `ring.py`, `edges.py`, the STEP drafts, the notes on what failed and why).
- The auditor's two notes: `C:/PX2work/run2_state/FOLLOW_UPS.md`, the lines of KNOB-LOOK.
- `docs/handoffs/TENSIONER-EDGE-CAD.md` (the low rear edge on today's bar: the control).

## Lock lines
Dry fire 5050 N, no yield; design target u 0.85; geometry first. What he sees stays as on the picture he chose from (`docs/cards/KNOB-LOOK_shapes.png`).

## Steps
1. **Screw and thread.** M6 x 10 or a hole that suits x 12: full thread past the screw's end with a bottoming tap's lead, a real drill point (118 degrees or a flat-bottomed cut with
   an end mill he has), at least 1.0 mm of metal under the knob's top at the smallest and the largest knob. Bought stock size, ISO 10642. Thread engagement and stripping in 7075 by hand
   calculation at the solved clamp and dry-fire force. If the screw, bore or free length changes what was solved, solve the joint again (knob, screw, hole edge).
2. **Ringing on B's own bar**, with its D13 hole, spigot, screw hole and seat: dry fire level and 0.5 degree down, at 2 and 5 % damping, and the normal shot, beside today's bar in the same runs.
   Two densities where u is 0.6 or more. One figure to carry on, with what it rests on.
3. The final dimensions in one table, each with its tolerance where it matters (spigot and hole, seat depth, groove floor against knob size), ready to be drawn. New STEP files.
   Largest and smallest knob both. His soft visible edges as on the cams' posts, within the shape he saw.
4. Room for the largest knob (D22 rim) through the firing cycle: distance to the nearest parts, measured on the twin's or the CAD export's shapes, not by subtraction.

## Done when
The acceptance lines hold. A result over the target is reported as it is, with the cheapest cure in geometry solved.

## Size and budget
- Size: 1.5 to 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full.

## Depends on
- none (KNOB-LOOK is merged)

## Out of scope; stop and park if
A change that he would see against the picture he chose from; shape A; the cam; the bar's mount.
