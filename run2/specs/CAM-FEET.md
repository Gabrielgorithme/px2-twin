# CAM-FEET: the last three hot spots of the new cam, brought under the target at the corrected dry-fire load

## Why
CAM-TRACKS' shape t5 holds one dry fire (u 0.90 at cable 3421 N) but sits over the 0.85 target at the hub foot (0.90), the post neck (0.90) and the cable post's new foot (0.87). DRYFIRE-SIGN is about to raise the load by about 3 to 5 %, so t5 would read about 0.93 to 0.95. Gabriel's rule: a shape change that buys margin and is not much harder to machine is done without asking. The cam is drawn in his CAD right after this, so this is the moment.

## Inputs to use, not re-derive
- `docs/handoffs/CAM-TRACKS.md`, `docs/cam_tracks/` (`shape.py`, `geom/t5.step`, `fe.json`, `tracks.json`); its audit's note: a larger hub-foot round on the cable side near (-1.2, 12.0, -0.7) if there is room.
- `docs/handoffs/DRYFIRE-SIGN.md`: the corrected load and its band. Use its design case.
- `docs/handoffs/DRYFIRE-SETTLE.md`: settles 3585 N against about 4900 N in the cable. **Its load is the one to use.** If it is far above 3585 N, u 0.85 may need more than three small changes: then show what the cam needs, with picture, mass and energy, and stop before the look changes.

## Steps
1. t5 at the corrected load: the three places and the next three.
2. At most three changes, each in the flow of the part (Gabriel 12-23: one coherent shape, no added lumps): the hub-foot round, the neck, the post foot. Everything stays cut by his tools (T-cutter D6 R1.5, ball mill d 3 or larger); no sharp or leaning inside corner; cords clear as in CAM-TRACKS or better.
3. Solve dry fire at two densities and the 190 gr shot. Bolt energy, mass, clearances, `tools/inside_corners.py`, tool paths, as CAM-TRACKS did.
4. Stop at u 0.85 or when a change costs more than 0.05 J or hurts the look. If 0.85 can't be had, say what stands in the way and keep the best.
5. One picture, t5 beside the new shape, changed places coloured. If a person sees the difference at arm's length, say so plainly: Gabriel sees it before it goes in his CAD.

## Done when
A final STEP with named round dimensions replaces t5 for CAM-FLOW-CAD, or t5 is confirmed with the reason.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: light: every solve runs on Winder (at most 250,000 nodes), none on this PC; DRYFIRE-PARTS shares that lane. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
His CAD; the string and cable tracks; a new look.
