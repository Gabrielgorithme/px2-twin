# RISER-CORNER-CAD change log: one window corner R3 to R6 on both riser halves (2026-12-30)

Backup before the edit: `OneDrive/PX2/_backups/PX2_backup_2026-12-29_CAD-RESYNC-BOW_run2_round4.zip` (the backup tool found the CAD unchanged since and reused it; tested, 212 files equal the CAD before the edit; the 3 in `Materials/` are not in it and were not touched).
Rehearsed twice on fresh copies with equal results, then the same script, `edit.py`, once on the real files (`tools/cad_rehearse.py replay`: equal to the rehearsal). The rehearsals ran on the main PC, not on Winder.
Three files changed; the 212 others keep their SHA-256 (`data/cad_snapshots/2026-12-30_RISER-CORNER-CAD.json`). No assembly saved.

| File | Dimension or relation | Old | New | Volume, mm3 |
|---|---|---|---|---|
| `RiserStock` | `BodyCorner_R@Sketch4`, new, on the corner by the body (`Arc36`) | 3.0, through `D1` | **6.0** | 34400.608 -> 34554.557 |
| `RiserLeft` | none: a copy of that body, it follows | - | - | 34400.608 -> 34554.557 |
| `RiserRight` | none: the same body mirrored, it follows | - | - | 34400.920 -> 34554.817 |

Mass of a half 96.67 -> 97.10 g. Only metal added, none removed (boolean of the old and new solids).

## What changed in `Sketch4` (all the riser's windows are drawn there)
- `Arc36` left the chain of equal radii that `D1` drives; `Arc35` = `Arc37` closes the chain again.
- "`Line42` = `Line52`" (two window floors equally long) also held the rib's direction through that corner. Left alone, R6 turned the rib by 3 degrees and pulled five other windows along. The relation now holds a construction circle and line that stand where the corner stood, so nothing else in the sketch moves (checked to 0.00001 mm) and `D1` drives what it drove.
- One loose point that belonged to nothing now sits on the post's axis: the sketch is fully defined, it was not before.

## Tree before and after
The same 77 entries, name for name (`readback.json`). No feature added, removed or moved. `Cut-Extrude1` cuts the windows from `Sketch4`; the 1 mm edges (`Chamfer10`, `Fillet22`) follow the new arc; the R6 clearance over the handle's nose (`Fillet18`) comes before the cut, so the added metal is already cleared.

## Small change he did not ask for
This window's upper edge break (`Chamfer10`) never came out at its nominal 1.0: 0.81 x 0.91 before, 0.73 x 0.87 now, round this one window. SolidWorks works it out from the rib's curved upper edge. Picking another wall gives 1.0 x 1.0, a larger change to the look: left alone.

## Can he edit it
| Sketch | Defined | Segments | Dimensions | Odd | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|
| `Sketch4` | yes | 33 | 19 | 0 | 18 | yes | no: his own dimensions keep their `D1` names |

`edit_test` on a copy, each changed and put back, the volume came back each time:

| Dimension | Value -> tried | Volume change, mm3 | Errors |
|---|---|---|---|
| `BodyCorner_R` | 6.0 -> 7 / 5 / 3.5 | +54.1 / -63.8 / -135.8 | 0 |
| `D1` | 3.0 -> 3.5 / 3.2 | -664.1 / -267.7 | 0 |
| `D1` | 3.0 -> 2.5 | +1097.8 | `Chamfer10`, `Fillet22`: the same two as before the edit |
| `D6`, `D9`, `D12`, `D13`, `D14` | 5.0 -> 5.5 | +42 to +180 | 0 |
| `D7` 9.0, `D11` 22, `D19` 24.5 | | -169 / -62.5 / +25.8 | 0 |

`Sketch2` is under-defined, as before. `patch_audit`: no feature made here, so no row of this task.

## Checks on his saved files (opened read-only)
- Volumes and `BodyCorner_R` as above, 0 errors, `Sketch4` fully defined.
- The STEP of each saved half against the rehearsed one: 0 mm3 added, 0 removed. So the rehearsal's solve stands.
- `PX2` in Load and Preload, handle down and folded: 0 errors, the same parts resolved as before (220 and 218), all 233 components and both cams where they were, every file from the CAD folder.
- Gaps equal to the rehearsal's (`gaps_saved.json`). Same corner cut, larger radius: no new cutter or set-up.

## Files here
`edit.py` (the edit, byte for byte as run), `readback.json`, `gaps.py`/`gaps_saved.json`, `motion.py` (moving parts, from the twin's timeline), `solve.py`, `read_u.py`/`fe.json`, `RiserLeft_drawn.step`, `RiserRight_drawn.step`, `record.py`, `hashes_before.txt`.
