# TENS-TOPO-SETUP: everything a shape optimiser needs to know about the Tensioner

## Why
Gabriel, 1 January 2027: "As an experiment : agents should to a topological optimization for the tensioner in Fusion, then adapt it into a version that's machinable, and show it to me".
This task prepares the problem, so that TENS-TOPO can set it up in Fusion in minutes and nobody optimises the wrong problem. An experiment: nothing goes in his CAD.

## Inputs to use, not re-derive
- His bar as saved on 1 January: `docs/dryfire/knob_b/Tensioner_B.step` (0.015 mm from his file, KNOB-B-CAD), its frame and dimensions in `docs/dryfire/knob_b/README.md`.
- Models and loads: `docs/dryfire/knob_look/model.py`, `docs/dryfire/knob_b/model.py`, `ring.py`, `docs/dryfire/knob_mesh/judge.json`, `ringfactor.json`. Handoffs KNOB-B-CHECK, KNOB-B-MESH, TENSIONER-EDGE-CAD.
- Room round the bar over the cycle: `docs/dryfire/knob_b/room.py`, `docs/tens_opt/clearance.py`, mesh set `px2_2027-01-01`.

## Lock lines
Dry fire 5050 N a side with no yield; fatigue over 25 000 cycles at 1520 N; design target u 0.85. 7075-T6, 15 mm stock, 14.0 mm tall at most. "Tensioner mount : let's keep it as is" (12-14).

## Steps
1. **Keep bodies** (solid bodies, mm, one frame): the seat of each knob (hole, screw seat, the face the knob's foot sits on, with the metal the joint needs), the mount as it is today (faces that touch the riser or body, screw holes, heads' seats).
2. **Outer box** the optimiser may fill: 14.0 tall, and in plan as wide as the room allows, not today's outline. Say where it may grow past today's bar and by how much.
3. **No-go bodies:** every other part over the whole cycle (Load, Preload, draw, latched, shot, ringing, lever folded), cables and string with their thickness, the largest knob, the way in for the hex key and for the cable's eye. Simple closed solids, 1.0 mm gap to moving parts, 0.3 to fixed ones; few enough for Fusion (aim under 15 bodies).
4. **Load cases**, each a force vector at a named face with the fixing that goes with it: dry fire level and 0.5 degree up and down, the shot with its swing, ringing as a static factor with its source. The fixing must be one that Fusion has (fixed, pinned, frictionless): show on today's bar, in our own solver, that this simple set gives the known stresses at the rear corner, the low rear edge and the hole's edge within 10 %, or say where it does not and which safety factor covers it.
5. Everything as STEP files plus `setup.json` (body, role, load, fixing, units) and a one-page recipe for Fusion: objectives (least mass at the safety factor; most stiffness at a given mass), 3-axis milling from above and below with a 4 mm cutter, unrestricted beside it.
6. Today's bar as the yardstick: mass, u at each spot, sink of the arm at the knob in a dry fire.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: full.

## Depends on
- none

## Out of scope; stop and park if
Running an optimiser; Fusion; any CAD file of his; the knobs, cams and cables.
