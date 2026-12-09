# Spec for TWIN-COCK: the cocking motion in the twin (lever tuck, pins and cushions in their slots)

Added 2026-12-09 by the coordinator, from Gabriel's report on the cocking motion. He sent a screenshot of the
carriage/lever side plates with the Ø5 rear pins and their iglidur cushions. Gabriel reports three issues:
1. **The lever arm doesn't fully tuck in** at the end of the stow.
2. **The dowels and iglidur cushions don't line up with their tracks**: the pins and cushions are off the slot paths
   in the plates.
3. **The iglidur cushions don't rotate with the track.** They keep their start orientation, so they end up turned
   inside the slots.

### Find the cause with numbers, not pictures (CLAUDE.md, Gabriel 12-05)
- **Lever tuck.** Compare the twin's final stowed pose (lever, midarm and carriage angles and positions at the last stow
  sample) with the CAD's stowed assembly pose (CAD-STOW and CAD-Z: the stowed configuration or the stow groove
  contact) and with stow_kinematics' own end state.
  - Find where the shortfall comes from: the sim stops early, the cycle adapter clamps it, the viewer's pose
    interpolation, or a mesh pivot or origin offset.
  - Quantify it in degrees and mm.
- **Pins on their tracks.** For every sample from the start of cocking through stow, and for each slotted plate, compute
  the distance from each pin's and each cushion's centre to its slot's centreline, using the plate's slot geometry from
  the twin export meshes or the CAD. Report the worst value per pin and plate against a threshold you state (for
  example 0.1 mm).
- **Cushion orientation.** The cushion must take the slot's local tangent orientation, the way the real block slides
  in its slot. Report the worst angle between the cushion's long axis and the slot tangent over the stroke.
- **Tooling.** Extend TWIN-SMOOTH's checker (`tools/twin_motion_check.py`, `tests/test_twin_motion_check.py`) with
  these three checks rather than writing a new tool. It prints about 10 lines and writes the full table to a file.

### Fix
- **Where to fix.** Fix the pose source that is wrong: the stow end state, the adapter, the twin's rigid-part pose
  delta for pins and cushions (TWIN-7), or the viewer. Pins and cushions should be posed from the kinematics (pin centre
  on its slot path, cushion oriented along the slot tangent), not carried rigidly with a plate's start pose.
- **The sim is the truth.** If stow_kinematics itself ends short of the CAD's stowed pose, say so with numbers and fix
  it only if the fix is clear and stays inside the sims' tests. Otherwise stop with `needs_human` and give the numbers.
- **Nothing else changes.** Leave the string drawing, FE fields, colours and the other phases alone.

### Acceptance
- All three checks pass at thresholds stated up front:
  - the lever's final stowed pose within the stated tolerance of the CAD's;
  - pins and cushions on their slot centrelines over the whole cocking and stow stroke;
  - cushions aligned with the slot tangent.
- `tests/test_twin_motion_check.py` covers the three checks.
- The other motion checks stay green.
- `docs/handoffs/TWIN-COCK.md` with the checker's before/after summary and `## Decisions`.
