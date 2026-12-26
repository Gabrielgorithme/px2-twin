# PLATE-CAD: the inner plates' rounded notch, and the bolt guide's closed pockets

## Why
MID-WEB (12-26, simulated): the inner plates' thin web beside the carriage's notch yields on a sharp corner in a dry fire; rounded, it stays at u 0.80 at the 9-in-10 load. It is easy to machine and adds margin, so it goes in without asking (Gabriel 12-21) and he sees old against new after. Gabriel said yes on 12-26 (`run2/lock/2_build.md` "Bolt guide, settled") to GUIDE-GLUE's closed pockets and longer lugs instead of GUIDE-HOLD's screws: same plates, one save for both.

## Inputs to use, not re-derive
- `docs/handoffs/MID-WEB.md`, `docs/dryfire/mid_web/README.md` 3 (exact dimensions)
- `docs/handoffs/GUIDE-GLUE.md`, `docs/dryfire/guide_glue/README.md` 3 (exact dimensions), 4 and 5 (loads, room), `shapes.py`. Until merged: branch `run2/GUIDE-GLUE`

## Lock lines
`run2/lock/6_solidworks.md`; DESIGN_LOCK "Do it without asking"; correct the original sketch or feature, never stack one on top; editable named round dimensions.

## Files
- Change: both MidPlateV2 and SliderBody_SlotMaster (the liner follows); and BoltGuide. Backup first
- New: `docs/cad/PLATE-CAD/` (read-back, `old_new.png`), its handoff with the `cad_sync` accept commands for the coordinator
- Must not change: the carriage, the nut, both OutPlateV2

## Steps
1. Read-back, backup, rehearse on a copy.
2. Edit; 0 rebuild errors; masses old against new; nothing else moves.
3. Room over the carriage's whole travel and swing: at least 0.2 mm (0.209 expected); with the guide: about 1.40 mm to the carriage's pin, 0.79 mm to the slot's edge, nut 0.94 mm when it turns; string over the guide unchanged. The guide goes in with the second plate: check that path.
4. The saved shape is the solved one within 0.05 mm (outline from the CAD export); otherwise solve it again.
5. The guide: edit the existing lug and pocket sketches and features, with named dimensions; the old open-pocket cuts are changed or deleted, never covered by a new feature. Play up and down 0.05 mm, noted for the fit (keep under 0.1). Pocket corners R0.6 for a 1.2 mm end mill. Assembly note: guide in before the second plate, comes out only with one plate off.
5b. One solve of the inner plate with both changes together (web and pockets) at the 9-in-10 and worst loads: they were solved apart.
6. One picture, old against new, no codes.

## Done when
Saved, clean rebuild, room and picture in the handoff.

## Size and budget
- Size: 2 agent-hours. Test budget: 15 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
The room falls under 0.2 mm.
