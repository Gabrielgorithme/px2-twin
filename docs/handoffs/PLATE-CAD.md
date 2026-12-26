# PLATE-CAD: the inner plates' rounded notch, closed pockets and the guide's longer lugs

## Result
**Not finished; paused by the coordinator 12-26 10:59. Nothing has been saved to his CAD files.**
- The edit script `docs/cad/PLATE-CAD/edit.py` works on copies for the rounded notch (plates, liner) and for the bolt guide. The plate's closed pockets draw; the shallow step at the rear pocket's mouth does not draw yet (an arc flips; a fix is written, not run).
- Notch on copies: plate 12688.291 -> 12675.162 mm3, liner 1195.086 -> 1195.179 mm3, 0 rebuild errors, all sketches fully defined.
- Room to the carriage on that draft (simulated): plate 0.207 mm, mirror plate 0.206 mm, at the edge of the second step. That is only just above 0.2, so the step's radius went from 29.85 to 29.8 mm; not measured again.
- Guide on copies: 3139.865 -> 3745.302 mm3, 8.48 -> 10.11 g, 0 rebuild errors.
- Not done: strength of the new pockets and lugs, room with the guide, rehearsal, replay, picture, snapshot.

## Numbers
| what | value | kind | where |
|---|---|---|---|
| room to the carriage, plate / mirror (needs 0.2) | 0.207 / 0.206 mm | simulated, draft, may read 0.01 too large | `check.py` |
| CAD notch against the solved shape, largest | 0.132 mm at an old, unchanged line; 99 % within 0.03 | simulated, draft | `check.py` |

## Decisions
- No screws (Gabriel 12-26: closed pockets).
- Step 2 radius 29.8 mm for room.
- The liner's relief slot is shortened to 1.15 mm so it does not cut the new rear wall.
- Rear lug: R0.6 reliefs only at its rear end, R1.0 round at its front root; front lug R2.0 ends in an 11.5 mm pocket.

## Next steps
1. Run `pockets()` on a copy, then the whole script on copies; sketch, dimension and patch checks.
2. Room, then the solve of plate and guide at 0.05, 0.10 and 0.15 mm play (aim u 0.85 or less at 9 in 10).
3. `tools/cad_rehearse.py` rehearse, then replay on his files; picture, change log, snapshot.
