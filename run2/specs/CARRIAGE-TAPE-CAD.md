# CARRIAGE-TAPE-CAD: the carriage gets room to slide, with tape on the two outer plates

## Why
Gabriel asked for a check of the carriage's side friction (12-29). It found that the carriage as drawn has no play outward, that four 0.5 mm iglidur sheets can't be built without jamming in about 6 builds of 10, and that nothing holds them. His answers, 12-29: "Yes, find the price and ask me again" to thin tape on the two outer sides, then yes to PTFE tape at about 20 euros. His "no added friction on the carriage" (lock 4, 12-28) still holds.

## Inputs to use, not re-derive
- `docs/carriage_friction/LINERS.md` sections 3 and 4 (sizes, gaps, what follows, bench step), `RESULT_A.md`, `RESULT_B.md` (loads), `TAPE_PRICE.md`
- The tape is PTFE-coated glass cloth with a silicone glue on one side: 0.25, 0.295 with its glue. Not thread-seal tape. Draw it 0.30
- `docs/handoffs/TWIN-FIX3.md` and CAR-W's spacer joint script; `docs/cad/HANDLE-LOOK-CAD/` for the way of saving PX2 with both cams read before and after

## Files
- Change in his CAD: `SliderSpacer`, `IgliCoating` (and its instances: outer two shown, inner two out), the assemblies that hold them; `docs/cad/CARRIAGE-TAPE-CAD/`, change records with their lines in `classification.json` (twin side waits for CAD-RESYNC-BOW)
- Also: shopping list rows only for the tape and the old liner, bench sheet steps 9 and 11, the liner section of the machining notes
- Must not change: every other file (hashes before and after), `NutV2`, the carriage plates' shape and 1.90 thickness, the body plates; no hole in outer plates or liner (12-26)

## Steps
1. On a copy: spacer 7.80 to 8.00 in its own feature; liner 0.30 thick on the outer plates' inner faces, material name PTFE glass-cloth tape, the loose front chip gone, slots 0.5 wider all round so that no carriage pin meets an edge of the tape. Rename nothing that other files point to; a new display name is enough.
2. Measure on the copy, in every carriage position of the draw and folded: play each side (0.05 to 0.25 wanted), tooth to nut, plate to bolt guide, tooth to the side of its folding groove (0.30 to about 0.20), closer bushing's overlap on the nut (0.81 to about 0.71: does it still close the nut surely?), carriage plate to the bare inner plate. Say for each what a 0.1 build error leaves.
3. Spacer screw's joint: margin 1.08 now. Move the spacer's rear edge 0.5 back as LINERS.md section 3 describes, only if nut, hold arm and fold stay clear and it is cut in the same set-up; new margin by CAR-W's formula, for string seat at the new place.
4. Does the tape stay on? Shear at the glue from the side friction, and the carriage folding over its front and top edge: a hand estimate, and which edge to round or cut back.
5. On his files with a backup, saved one by one, 0 errors, cams in place. Then "SolidWorks free" to COORDINATOR, one small picture old against new, records, handoff with a line for CAD-RESYNC-BOW: `plate_y_band`, `sliders_edge_y_B`, liner checks in `drift.py`.

## Done when
Saved with 0 errors, the gaps table is in the handoff, the bench step says how to cut the spacer to the measured body.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
The closer no longer closes the nut surely, or a gap goes under 0.15 without a cheap cure.
