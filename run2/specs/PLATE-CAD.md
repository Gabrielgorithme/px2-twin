# PLATE-CAD: the inner plates' rounded notch, and the bolt guide's screws if he said yes

## Why
MID-WEB (12-26, simulated): the inner plates' thin web beside the carriage's notch yields on a sharp corner in a dry fire; rounded, it stays at u 0.80 at the 9-in-10 load. It is easy to machine and adds margin, so it goes in without asking (Gabriel 12-21) and he sees old against new after. GUIDE-HOLD's screws touch the same files: one save for both, only if Gabriel said yes (his words are in the coordinator's release note and in `run2/lock/`).

## Inputs to use, not re-derive
- `docs/handoffs/MID-WEB.md`, `docs/dryfire/mid_web/README.md` 3 (exact dimensions)
- `docs/handoffs/GUIDE-HOLD.md`, `docs/dryfire/guide_hold/README.md` 3 (guide, screws, key holes, liner)

## Lock lines
`run2/lock/6_solidworks.md`; DESIGN_LOCK "Do it without asking"; correct the original sketch or feature, never stack one on top; editable named round dimensions.

## Files
- Change: both MidPlateV2 and SliderBody_SlotMaster (the liner follows); with the yes also BoltGuide and both OutPlateV2. Backup first
- New: `docs/cad/PLATE-CAD/` (read-back, `old_new.png`), its handoff with the `cad_sync` accept commands for the coordinator
- Must not change: the carriage, the nut

## Steps
1. Read-back, backup, rehearse on a copy.
2. Edit; 0 rebuild errors; masses old against new; nothing else moves.
3. Room over the carriage's whole travel and swing: at least 0.2 mm (0.209 expected); with the guide: 0.9 mm to the carriage's pin, 0.29 mm to the slot's edge.
4. The saved shape is the solved one within 0.05 mm (outline from the CAD export); otherwise solve it again.
5. With the screws: M2x6 set screws, plain steel 45H, not stainless, in the parts list and the assembly note, with threadlocker.
6. One picture, old against new, no codes.

## Done when
Saved, clean rebuild, room and picture in the handoff.

## Size and budget
- Size: 2 agent-hours. Test budget: 15 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
The room falls under 0.2 mm.
