# HANDLE-EASY-CAD: the easier key and bow piece drawn in his CAD

## Why
HANDLE-EASY-MILL's result, before the parts go into the assembly. Gabriel, 12-27: "Key and bow piece look like hell to machine, but I'll do it if it's needed".

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-EASY-MILL.md`, `docs/handles/fold/easy_mill/`; `docs/cad/HANDLE-CAD-PARTS/` (`common.py`, `key.py`, `bow_piece.py`, `compare.py`, `fit.py`); HANDLE-CAD-BODY's handoff for the joint face

## Lock lines
`run2/lock/6_solidworks.md`, all of it: named round editable dimensions, the original corrected and nothing stacked, copies first, backup.

## Files
- Change: `HandleKey`, `HandleBowPiece` in his `Components` (backup first); new files only for new pieces; `docs/procurement/shopping_list.csv` if stock or screws change
- New: `docs/cad/HANDLE-EASY-CAD/`, a change record in `data/cad_snapshots/` with its line in `classification.json`
- Must not change: every other file of his (hashes before and after)

## Steps
1. Draw them as short clean trees. If a part changes a lot, a fresh tree in the same file name after a backup, not cuts over the old one.
2. Compare with the solved solids: 0.05 mm at pins, joint, seat and lock faces, 0.2 elsewhere. Fit against the bones, links and body, down and folded.
3. `sketch_quality`, `edit_test`, `patch_audit`, `flat_mill_check` old against new in the change log.

## Done when
Both saved with 0 errors, compared, fitted; `flat_mill_check` fails fewer than before (12 and 4) or each one left has its reason.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
HANDLE-EASY-MILL kept both parts as they are: then close with that and change nothing.
