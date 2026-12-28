# HANDLE-KEY-SEAT: does the folding handle's key lock tight on both sides with real milling errors?

## Why
The key (sliding wedge that locks the handle, down and folded) holds the folded handle at u 0.37 when it touches both flanks of its slots on both grip halves. Where the CAD draws it, 0.058 mm off the low flank, it tilts and reads u 0.89 and still climbs with the mesh (258, 314, 351 MPa; about 1.08 carried on by hand, x 1.17 included). HANDLE-EASY-CAD's audit (12-29 00:36): a difference of 0.05 mm between the left and right slot, ordinary milling for Gabriel, can leave one side loose, and nobody has shown that the springs push the key the extra 0.67 mm. Handle down, the same question.

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-EASY-CAD.md` and `docs/cad/HANDLE-EASY-CAD/saved_fe.json` (`lock_folded*`, `tongue_down`), its STEP exports; `docs/handoffs/HANDLE-GRIP.md`, `HANDLE-DESIGN-6.md`, `docs/handles/fold/mill/PLAN.md` (springs, wedge angle, reserve of 1 mm, how the slots are cut, pins as gauges)

## Steps
1. Springs: the force on the key, friction on the wedge (0.1 to 0.2, assumed), the lever and crank's drag: does it go home the extra 0.67 mm, down and folded? With how much to spare?
2. Errors: his mill holds about 0.03 to 0.05. Left against right slot height, slot against pin holes, key flank: which combination leaves one side open, by how much, and does the halves' own give (they are screwed together) close it at the design load? Solve the worst one: one side touching first, load rising. One load case, two meshes only if u is 0.6 or more.
3. If the worst combination is over 0.85, the cheapest cure, in this order: both slots cut in one clamping or with the halves pinned together, so that they can't differ; a fitting step at assembly (blue on the low flanks, file the high side) that a person can do in ten minutes; a small change of shape of key or slot in the same set-ups (a slightly rounded flank that still seats when tilted, a stronger stock spring). No added set-up, no made-to-order part, thumb force as it is.
4. The bench check in plain words: blue on both low flanks, handle folded, a mark on both sides, no rattle. It says "at least 0.89" for a loose key, never as a value to accept.

## Files
- Change: `docs/fe/handle_key_seat/`, `docs/handles/key_seat/`, `docs/cad/HANDLE-EASY-CAD/changes.md` and `CHANGE_LOG.md` (the bench line only), `docs/handoffs/`
- Must not change: any CAD file, NutV2

## Done when
One line: the key seats on both sides with his errors, or the change or fitting step that makes it so, with numbers; sizes for HANDLE-LOOK-CAD if a part changes.

## Size and budget
- Size: 3 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: light

## Out of scope; stop and park if
A new kind of lock.
