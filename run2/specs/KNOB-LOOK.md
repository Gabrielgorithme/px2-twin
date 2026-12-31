# KNOB-LOOK: shapes for the cable knobs without the big screw heads, ready for Gabriel to choose from

## Why
Gabriel, 31 December: "the knob on which the strings attach have become horrendous visually, with the replacement of my countersunk screws by bigger
cylindrical head that protrude above and underneath. This needs to be fix to recover aesthetic harmony. Either make the knobs part of the riser like on
the cams with their posts, or find another solution. Consult me before putting it in cad".

## Inputs to use, not re-derive
- The parts: `CableKnob` (ring Ø18 x 5) on each arm of `Tensioner` (cable mount, 14.0 high, 15 mm stock), held by an M8 x 12 shoulder screw (head stands
  12 above the arm), washer Ø24 x 2 and nut below. Before 25 December: an M6 countersunk screw, flush in the knob; it bent in a dry fire.
- `docs/dryfire/parts/README.md` sections 1 (joints compared), 8 (heights: arm z 9 to 19, plate top z 23, cable z 21), 10 (plain hole, knob sizes);
  models `docs/dryfire/parts/*.py`; `docs/handoffs/TENSIONER-EDGE-CAD.md` (the bar as it is now, and its ringing loads).
- **What changed since a post in one piece was last turned down:** the long slot is gone (12-26). Without a hole the arm keeps all its metal there.
- Take-up (README 10, `docs/strings/knob_size.json`, `BUILD_STRINGS.md`): the cables are made first, then the knob is milled to them, groove floor Ø15.0 to
  17.4 for 2.7 mm. The same order can work for posts in one piece with the bar, milled last. Say what happens when the cables grow later.
- His T-cutter: D6 R1.5, shaft 2.7 (`run2/lock/2_build.md`, 12-23). The cable's eye is served in Halo .030, today's groove is 4.0 wide.

## Lock lines
`run2/lock/2_build.md`, search `12-25`, `Cable mount`, `T-cutter`; `run2/lock/0_rules_and_sources.md` row 28.

## Files
- Change: new folder `docs/dryfire/knob_look/` (models, numbers, STEP drafts, pictures), the handoff.
- Must not change: any CAD file (no SolidWorks in this task), the twin, the strings' sheet, the limits.

## Numeric rules
Row 28: one dry fire, 5050 N a cable, no yield, no fracture (real limit); u <= 0.85 is the target. Fatigue at 1520 N. Whole bar inside 15 mm stock with a
skim on both sides (14.5 at most). Known and accepted, not to be made worse: the low rear edge (0.97). Cam timing and limb strain stay: same knob axis; if
the cable's height changes, show the effect on the bar's twist and on the room to its neighbours over the cycle.

## Steps
1. **A, his idea:** posts in one piece with the bar, like the cams' posts: groove cut by the T-cutter, foot blended, no screw, nothing below the arm. Look for
   the best height of cable and rim inside 14.5, the cable sunk a little into the arm if that helps now that there is no slot. Can he cut it: cutter reach round
   the whole post, set-ups, order of work with take-up, what one wrong cut costs.
2. **B, a separate knob that carries the load itself:** a short spigot of the knob sits in the arm's round hole, a flush countersunk screw only holds it down.
   Nothing above the knob's top, nothing below the arm. Knob sizes stay swappable.
3. **C, only if it is better than A or B in some way:** another clean solution of your own, stock parts.
4. Quick solves to rank, then the whole bar with contact on two mesh densities for the best version of A and of B. A way that fails is shown as failing.
5. One picture, 3 views of the same corner side by side for each: **24 December (countersunk), today, A, B (C)**; seen from above as in
   `docs/cad/DRYFIRE-PARTS-CAD/old_new.png`, from the side so that what sticks out above and below is seen, and from below. Same light and colours as the bow, no
   orange. Under each: what sticks out in mm, grams saved, set-ups, parts to buy, each in everyday words.
6. A recommendation in three lines, and the list of CAD, string and order-list changes that the chosen one would need.

## Done when
The acceptance lines hold. The task ends `ready` with picture and handoff: the coordinator asks Gabriel. Don't park it for the choice.

## Size and budget
- Size: 2 to 3 agent-hours.
- Test budget: 10 min.
- Memory class: medium. needs_sw: none; geometry from `docs/cad/TENSIONER-EDGE-CAD/Tensioner_drawn.step` checked against the 31 December read.
- Audit tier hint: full.

## Depends on
- none

## Out of scope; stop and park if
Any CAD edit; changing the cams, limbs or cable. Park only if neither A nor B can hold a dry fire: then say how close each comes.
