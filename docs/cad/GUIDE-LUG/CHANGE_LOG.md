# GUIDE-LUG change log, 2026-12-26

Authority: margin by geometry without asking (Gabriel 12-21). Backup (before): `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-26_GUIDE-LUG_run2.zip`.
Saved by `edit.py` through `tools/cad_rehearse.py replay`, after a rehearsal on a copy in this PC's SolidWorks. Raw: `edit.rehearsal.json`, `edit.replay.json`. Picture: `old_new.png`.

| BoltGuide, `Sketch_LugFront` | Before | Now |
|---|---|---|
| LugRound_R | 2.0 | **4.0** |
| LugFront_L (the lug's flat side) | 8.0 | 6.7 |
| LugFront_X (keeps the lug's middle at 139.9) | 135.9 | 136.55 |
| Volume, mass | 3745.302 mm3, 10.11 g | 3743.118 mm3, 10.11 g |
| SHA-256 | fa8402548bbbffcb | 7721153ef90c11cd |

- Tree: the same features before and after, none added. No other file changed (235 files against the backup, compared after PX2 was closed).
- `sketch_quality`, `Sketch_LugFront`: fully defined, editable yes, agent standard yes, no odd value.
- `patch_audit`: no row. `inventory_diff`: "concave R2.000 faces 6 -> 2", the four rounds that are now R4.
- `flat_mill_check`, axis z: the same 3 FAIL as before (`Boss-Extrude1`, `Fillet2`, not edited); none at the front lug.
- PX2 opened read-only, `Preload`: 0 errors after a rebuild, the guide overlaps none of its 7 neighbours. `Load` not read (the slider is the same). Closed without saving.
  SolidWorks dropped the connection for a moment at the close; it is the same process as before, and the saved file reads back with the same hash.

| `edit_test` (on a copy) | Tried | Volume change | Came back |
|---|---|---|---|
| LugFront_L | 6.7 -> 7.0 | +1.02 mm3 | yes, 0 errors |
| LugRound_R | 4.0 -> 3.5 | -0.47 mm3 | yes, 0 errors |
| LugFront_X | 136.55 -> 136.4 | 0 (moves) | yes, 0 errors |

## Why this shape
The pocket's own corners are round (R0.6), so where it enters the plate the lug may reach 5.15 mm from its middle. R2.0 with 8.0 reached 5.11; R4.0 with 6.7 reaches the same 5.11.
The plates and their pockets stay as they are. The lug touches the pocket's ends only after more than 0.2 mm along the bow, as before; the rear lug still places the guide.

## Shapes compared (`strength.json`; simulated, 0.05 mm play, 9 in 10 / worst of 30, higher of the two spring fits)
| Shape | Fits today's pocket | Added at each point and moment | Two highest peaks added |
|---|---|---|---|
| R2.0, 8.0 long (before) | yes | 0.74 / 1.13 | 0.87 / 1.06 |
| R3.0, 8.0 | no | 0.75 / 1.07 | 0.86 / 0.98 |
| R4.0, 7.0 | no, by 0.1 | 0.66 / 0.95 | 0.88 / 0.97 |
| **R4.0, 6.7 (saved)** | **yes** | **0.65 / 0.97** | **0.89 / 0.98** |
| same, finer mesh; (before, finer mesh) | | 0.65 / 0.98; (0.71 / 1.10) | 0.87 / 0.97; (0.89 / 1.07) |
| R6.0, 6.5 | no | 0.66 / 0.90 | 0.91 / 1.00 |
| R6.0, 8.0 | no, pocket longer | 0.72 / 0.89 | 0.87 / 1.02 |

**The two readings.** PLATE-CAD's 0.87 adds the highest bending stress (underside, where the round starts, x -39) to the highest lug stress (top edge of the lug, its middle, x -32), 7 mm apart:
GUIDE-GLUE's shortcut for this lug only. No shape brings that sum under 0.85, a longer pocket included. The rear lug and both plate pockets are read point by point; the front lug now is too,
with its own load case for the bar's bending through the lug. That case reads a sharper bend peak (1.43 times the bar's stress, now 1.23; the shortcut had 1.17), so the new reading is not simply the milder
one: it gives the old lug a worse worst case (1.13, not 1.06).
