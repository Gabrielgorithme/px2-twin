# CUSHION-ONE-OP: every plastic slider of the carriage can be milled from one side

## Result (session 1, 2026-12-23)
Status: ready. Saved in his CAD.
- The three faulty shapes (`2x1`, `2x2` Default, `2x2` RearPin_D5) have no undercut any more: 3.13, 3.13 and 8.09 mm2 before, **0** after. The other
  three shapes were already at 0 and are untouched.
- The flange outline is now the old round flange and the body end joined by straight tangent sides. Body, bore, flange thickness and the overall
  size are unchanged; nothing got smaller. Added plastic: 3.2 to 16.8 mm3 per part.
- **Room:** over the whole travel (rear stop to stowed, 507 poses) the new flange is no closer to any part than the old one. Closest: the bolt
  guide, 0.41 mm (limit 0.2), same as before.
- Only the two part files changed. PX2 and A. Slider rebuild with no error and were not saved; no new interference.
- Backup: `OneDrive/PX2/_backups/PX2_backup_2026-12-23_CLAMP-BORE_run2.zip`, checked equal to his folder before the edit.
- Picture for him: `docs/cards/CUSHION-ONE-OP_done.png`.
Auditor first: `docs/cad/CUSHION-ONE-OP/CHANGE_LOG.md`, `edit.py`, `undercut_after.json`, `room.json`.

## Numbers
"CAD" = read from SolidWorks; "simulated" = computed from CAD tessellation and the slot geometry. Nothing is measured on hardware.
| Quantity | Before | After | Limit | Label | Source (`docs/cad/CUSHION-ONE-OP/`) |
|---|---|---|---|---|---|
| Undercut, `2x1` | 3.13 mm2 | 0 | 0 | CAD | `undercut_before.json`, `undercut_after.json` |
| Undercut, `2x2` Default | 3.13 mm2 | 0 | 0 | CAD | same |
| Undercut, `2x2` RearPin_D5 | 8.09 mm2 | 0 | 0 | CAD | same |
| Undercut, `4.3x0`, `2x1 Trimmed` and its mirror | 0 | 0 | 0 | CAD | same |
| Overall size `2x1` / `2x2` / RearPin_D5, mm | 7.10x6x5 / 7.10x6x4 / 9.55x8x4 | same | unchanged | CAD | same |
| Volume `2x1` / `2x2` / RearPin_D5, mm3 | 94.94 / 79.28 / 117.04 | 98.18 / 85.75 / 133.83 | - | CAD | same |
| `2x1` flange to bolt guide, travel minimum | 0.41 mm | 0.41 mm | 0.2 | simulated | `room.json` |
| `2x1` flange to FrontLock | 1.61 mm | 1.61 mm | 0.2 | simulated | `room.json` |
| `2x2` Default flange to M3 nut / lever plate | 1.61 / 2.73 mm | same | 0.2 | simulated | `room.json` |
| RearPin_D5 flange to lever plate | 3.75 mm | 3.75 mm | 0.2 | simulated | `room.json` |
| Stowed pose, SolidWorks against `room.py`, lever plate | - | 2.731 / 2.73, 3.745 / 3.75 mm | - | CAD | `px2_check.json` |

Left out of the travel check: each slider's own pin and the spacer stacked on it (touching by design), the plate face it slides on, and the strings
(the new flange reaches no higher than the old one). SolidWorks confirms the gaps in the stowed pose only: A. Slider opened alone does not reach
the rear stop, so there the 0.41 mm rests on `room.py`.

Known and unchanged: the two Trimmed sliders overlap MidPlateV2 in the CAD's stowed pose (2.22 + 2.67 mm3 each), the drawing artefact of CAD-CARW D5.

## Decisions
- 2026-12-23 Decided: flange = round flange and body joined by tangent sides, at every faulty end; the alternative (a smaller change where room is
  missing) was not needed, no end is short of room.
- 2026-12-23 Decided: on the `2x2` the flange ends are two small extrusions instead of an edit of `Sketch1`; why: the sketch edit broke four mates of
  A. Slider on the copy, and the tangent sides have no solution at one end of RearPin_D5. A. Slider stays untouched.
- 2026-12-23 Decided: edit rehearsed on a local copy, not on Winder; why: the rehearsal tool compares the active configuration only, and the
  fault is in both.
- 2026-12-23 Decided: no `cad_sync` read or accept here; why: the twin's shapes follow in CAD-RESYNC-LAST (spec). Until then
  `data/cad_sync/derived.json` still names the old hashes of these two parts.

## Next steps
None for this task. The rehearsal copy (47 MB, `C:/PX2work/cad_scratch/cushion_one_op`) can go. CAD-RESYNC-LAST takes the two parts into the mesh set.
