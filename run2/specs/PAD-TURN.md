# PAD-TURN: the four rear-pin pads the right way round, and staying so

## Why
GUIDE-PAD (12-27) found in his CAD that the four pads on the carriage's rear pin (`4.3x0 Oblong Slider-2/-3`, `2x2 Oblong Slider-2/-4`) are turned end for end in PX2.SLDASM: their long end meets the slot's end 2.0 mm early at the rear stop. CAD-GAB2 cured the same fault once; the mesh set of 12-25 still had them right, so an edit or a rebuild since then flipped them. The pads and slots themselves are right. If the next read-in takes it over, the twin's rear stop is 2 mm off.

## Inputs to use, not re-derive
- `docs/handoffs/CAD-GAB2.md` and `docs/cad/CAD-GAB2.md` (the fix and what it checked), `docs/handoffs/GUIDE-PAD.md`, `docs/cad/GUIDE-PAD/room_after.json`, `tools/pad_room.py`
- The CAD backups since 12-25 (`PX2_backup_2026-12-25*` to today) to find which save flipped them

## Lock lines
`run2/lock/6_solidworks.md`: correct the original mate, never stack one on top; read the subassembly's flexible and path mates before adding an orientation mate (two crashes); log the time of the carriage steps; whole-assembly checks each in their own call.

## Files
- Change: the mates of these four pads only (PX2.SLDASM, or the subassembly that owns them). Backup first
- New: `docs/cad/PAD-TURN/`, a change record in `data/cad_snapshots/` WITH its line in `classification.json`, handoff with the `cad_sync` accept commands for the coordinator
- Must not change: any part's shape, the positions and limits of the carriage, the other pads, the saved pose

## Steps
1. Read the four pads' orientation in the backups since 12-25: first save with the flip and the likely cause (alignment "closest", a reload, a carriage drive past the stop).
2. Turn them back and make the mate hold it: a fixed alignment on the existing mate, or a reference that is not symmetric. Only a new mate if no existing one can do it.
3. Prove it stays: rebuild with Ctrl+Q, close and reopen from disk, drive the carriage from the rear stop to stowed and back on a COPY, read the orientation each time.
4. Rear stop at pin B as CAD-GAB2 gives it (-183.52); no other component moved by more than 0.001 mm.
5. Add the orientation of these pads to a check the run already does on a CAD read (the pad check of GUIDE-PAD, for example), so a third flip is reported.

## Done when
All four pads right after rebuild, reopening and a full carriage travel; the cause named (or "not found", with what was ruled out); the check in place.

## Size and budget
- Size: 1 agent-hour. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
The mate solver loops or SolidWorks crashes twice on the same step.
