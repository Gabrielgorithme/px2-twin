# HANDLE-CAD-BODY: the bow body's three parts rebuilt for the folding handle

## Why
Gabriel chose grip A with the wood on top (12-26), decided the handle and not the trigger adapts to his hand, and on 12-27 morning, after the 3D page of the raised handle: "My one last request before putting the handle in cad is the thumb button, have it easy to grip with the thumb, right now it's all smooth". The button is done (`scratch/hinge_up/1/result_thumb/`), so this is the CAD work. Also his (12-26): "make sure cad changes happen cleanly when it does", not "15 operations in the cad tree just erasing them with a cut extrude".

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-GRIP.md`, `docs/handles/fold/grip_a/DESIGN.md` (part 5 making, part 6 CAD list), `docs/established/HANDLE-GRIP.md`
- Shapes: `C:/PX2work/scratch/grip/mockup/final/` (handle.json, motion.json: the solids of the strength check) and `C:/PX2work/scratch/handle_grip/solids/` (clean solids); lever: `C:/PX2work/scratch/hinge_up/1/result_thumb/` (NOTES.md: break outside edges 0.45, 20 % stiffer springs: together about 20 N with the key home, 30 N pulled); body corner: `C:/PX2work/scratch/hinge_up/1/result_clean/`. Placement in frame B.

## Lock lines
`run2/lock/6_solidworks.md`, all of it: named round editable dimensions from real datums; the feature that makes a wall is the one edited; old shapes removed, never erased with a cut; nothing suppressed or dead left; no sharp vertical inside corner; machined shapes as his mills leave them. Rehearse on copies, then replay. "no custom steel parts" (12-23). No STEP export for machining.

## Files
- Change: HandleLeft, HandleRight, HandleMiddle (and HandleStock's Sketch1, only as DESIGN.md part 6 says). Backup first
- New: `docs/cad/HANDLE-CAD-BODY/` with the feature tree before and after, a change record in `data/cad_snapshots/` WITH its line in `classification.json`, the `cad_sync` accept commands for the coordinator
- Must not change: file names, the riser, the side plates, the nut, the trigger's place, every hole that stays

## Steps
1. Read the three trees and their outside references back first; the list in DESIGN.md part 6 came from a scan. Table: each old feature goes, is edited, or stays.
2. On copies, rebuild the three parts as short clean trees with the same outside references, body 21 mm shorter, tongue in HandleMiddle's own outline sketch, cheek pockets, front corner one ellipse 13 x 15 (R2 inside). The three cross M4 that go leave no hole, seat or nut room.
3. HandleMiddle to 7075-T6; the BOM and order list source with it.
4. Compare with the solved solids: 0.05 mm at the joint, tongue, screw seats and side plates' faces; 0.2 elsewhere. Everything that should stay within 0.001 mm of the backup.
5. Replay on his files, save, read back. PX2 may show errors at the old swivel handle until HANDLE-CAD-ASM: list them; no other new error.
6. The export and the solve must agree on volume within 0.5 %.
7. **From HANDLE-CAD-PARTS' audit (12-27):** `Components/HandleLinkLong.SLDPRT`, configuration `Right`, has no material (density 1000, 3.37 g; `Left` is 7075-T6, 9.48 g). Set 7075-T6 (SN) on it and save. Read the material of every configuration of the other two-configuration parts (`hardware.py`) and fix the same slip there. Make `finish()` in `docs/cad/HANDLE-CAD-PARTS/common.py` go over all configurations, and update the files' SHA-256 in the change record.
8. The bow body's lower surface is the cheeks' `FLOW` (`docs/cad/HANDLE-CAD-PARTS/cheek.py`), its pocket the cheek's outline.

## Done when
Three clean trees without a leftover of the old grip, saved, compared, table of features before and after.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A mate or reference of another subassembly hangs on a face that goes and has no replacement.
