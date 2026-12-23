# CAM-TRACKS: the smooth cam has a groove only where the string or cable needs one

## Why
Gabriel 12-23 ~23:15 on CAM-FLOW's shape f4: "Smoother cam : looks good, last thing to check is if there's unnecessary tracks being cut where the string doesn't go and the end mill doesn't need to go to reach where the string goes". So the look is a yes; this check comes before the CAD. f4's string groove is one closed loop round the whole string side (as his own original groove was), also along the neck, hub and waist; the cable groove runs round the whole cable post, over a nose, along the hub and out.

## Inputs to use, not re-derive
- `docs/handoffs/CAM-FLOW.md`, `docs/cam_flow/` (`shape.py` paths and tool, `passes.py`, `fe.json`, `clear.json`, `stills.py`), `docs/handoffs/BOW-JUMP.md` (how far cords swing after a shot), `docs/cam_dryproof/clear.py` (cord poses), `px2_twin/core/string_model.py`, `string_seat.py`.

## Lock lines
`run2/lock/6_solidworks.md` "Added metal follows the part", "Cam grooves are modelled as machined"; `run2/lock/2_build.md` cam lines; ledger #19.

## Steps
1. **Where a cord lies or can touch**, per groove and per cam, as arcs in the cam's own frame: over the whole range from unstrung or slack through brace, latching and its peak, full draw, over-travel, shot, jump after the shot and dry fire; both loop ends round their posts, serving thickness (cord radius from the lock) and the way the string is put on and taken off by hand. Then a stated allowance past each end (about 3 mm or 5 degrees, with the reason).
2. **Where the cutter must pass to get there:** entry and exit for each needed stretch, from open air, by the shortest way that touches no other metal; run-ins as the head really leaves them.
3. Everything else is unnecessary groove: table with place, length, metal it removes, and why nothing needs it. Fill it in the shape, so the wall there is the plain smooth outline. Keep a stretch only when removing it needs an extra set-up, leaves a worse end or an ugly break in the flow: say which.
3b. **Three sharp inside notches that lean, left from the original cam** (CAM-FLOW's audit, by horizontal sections; `tools/inside_corners.py` misses them because it reads only edges along the cutter axis): near (-9.6, 5.4) at z -0.5 rising to (-10.4, 4.35) at z -0.05; near (-12.3, 3.8) at z 0.05 to 0.5; near (-16.8, 24.0) at z -0.3 to 0. They are the chip and the step line Gabriel sees on the cable side. Smooth them into the neighbouring surface so a mill he has can leave the shape. Extend the script to leaning edges (by sections or face angles), with a test that finds these three on f4 and none on the new shape.
4. Check the filled shape: cords, eyes and tails clear by 0.2 mm or more in every pose (a free string beside a now full wall included), cutter reach, no sharp inside corner (`tools/inside_corners.py`), room to limbs and clamps, both cams mirrored.
5. Solve again, two densities, and the string post's foot blend (the R0.2 round, about (10.6, 4.95, 0.42)) with elements of 0.035 mm or finer: f4 converges there at 356 / 389 / 428 / 431 MPa for h 0.10 / 0.06 / 0.035 / 0.018, u about 0.94 (saved cam u 0.87), not mesh noise as CAM-FLOW said. A larger round there if it fits, by the geometry-first rule. The rest: dry fire at its own load, 190 gr shot; mass, inertia, bolt energy (over 11 J). Metal back at the neck should help the post neck, which is at u 1.00: say by how much. If mass or energy pays more than 0.05 J for it, take the metal off where it carries nothing, in one flow.
6. For him: one picture, the cam from both faces, groove that stays in one colour and what was taken out in another, plus the clean new cam beside f4. One line of result.

## Done when
Every millimetre of groove on the cam has a reason (a cord, its allowance, or the cutter's way in and out), the shape's STEP and named dimensions replace f4 for CAM-FLOW-CAD, and the solves are on it.

## Size and budget
- Size: 2.5 agent-hours. Test budget: 5 min. Memory class: heavy (Winder). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
Moving a floor line a cord lies on. A result weaker than f4.
