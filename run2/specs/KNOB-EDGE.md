# KNOB-EDGE: the cable mount's knob hole in a dry fire, solved with its real edge and clamp

## Why
HOLDER-PINHOLE's washer study (12-27) read 306 / 332 / 347 / 377 MPa on four meshes at the lower edge of the arm's 10.1 mm knob hole, still rising (u 0.82 of 460 on the finest). MOUNT-TAKEUP read 212 to 235 there, with nut and washer in one piece. The study was built for the washer: it takes a 0.3 mm edge and 13 650 N of screw pull from a 9.2 kN clamp. His CAD has a 0.5 x 45 deg chamfer (`Chamfer_Slot`), and the torque gives 7.8 kN of clamp at most. The arm is not made yet, so its shape is still free.

## Inputs to use, not re-derive
- `docs/dryfire/parts/washer.py`, `washer.json`, `takeup.py`, `takeup.json` (key `hole_big`), `docs/handoffs/HOLDER-PINHOLE.md`
- `docs/cad/MOUNT-TAKEUP/Tensioner_hole.step` (0.000 mm from the saved part on 12-26) and its `CHANGE_LOG.md`: hole, chamfer, knob place
- `docs/established/MOUNT-TAKEUP.md`: loads, torque, clamp

## Lock lines
Rules 23, 24 and 28; u target 0.85; 7075-T6 460 MPa yield; the dry-fire cable force 5050 N.

## Files
- Change: `docs/dryfire/parts/` (a new script and its JSON), `docs/handoffs/KNOB-EDGE.md`
- Must not change: the CAD, `washer.json`, limits, checks

## Steps
1. First check that HOLDER-PINHOLE's edge and pull differ from the CAD and the torque as said above. Check that the STEP is still the saved part from `data/cad_snapshots/`; if you can't tell, say so.
2. Solve the hole's edge under the washer with the real chamfer, the screw pull at the highest clamp the torque gives, the cable's side load, and nut and washer as separate parts. Refine only at the peak until two densities agree within 5 %. If it keeps rising, say whether it is a contact edge (the washer's rim or bore on the arm) and judge it as such: size of the zone over 391 and over 460 MPa.
3. If u ends over 0.85: find the smallest geometry change that brings it under (larger chamfer, a round, a larger washer bore), solved the same way, within his milling. Give the CAD dimension and its value. Don't edit the CAD: the coordinator queues that.
4. The same spot at 25 000 shots, from the latched and shot loads, one density is enough below u 0.6.

## Done when
One u for the hole's edge in a dry fire with two densities within 5 % (or the contact-edge judgement), and either "stays as drawn" or one CAD dimension to change.

## Size and budget
- Size: 1 agent-hour. Test budget: 10 min. Memory class: medium (solves on Winder). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
Yield through the arm's thickness at the hole: stop and park with the numbers.
