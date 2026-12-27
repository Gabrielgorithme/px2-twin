# GUIDE-PAD change log, 2026-12-27

Authority: spec GUIDE-PAD (12-27); geometry for room without asking (Gabriel 12-21). Backup (before): `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-27_GUIDE-LUG_run2.zip`.
Saved by `edit.py` through `tools/cad_rehearse.py replay`, after a rehearsal on a copy in this PC's SolidWorks (its local rehearsal called directly, as PLATE-CAD did).
Raw: `edit.rehearsal.json`, `edit.replay.json`. Picture: `old_new.png`.

| `Bearings/2x1 Oblong Slider.SLDPRT` (two pieces, front pin, inner side) | Before | Now |
|---|---|---|
| Flange outline | round of 6.0 joined to the body by four slanted sides | even 0.35 rim round the body: two R2.4 ends on the body's own centres, straight sides |
| Flange height x length x thickness | 6.0 x 7.1 x 1.0 | **4.8** x 7.8 x 1.0 |
| Slot body 4.1 x 7.1 x 4.0, bore 3.0 | - | unchanged |
| Volume, mass | 98.175 mm3, 0.1217 g | 99.163 mm3, 0.1230 g |
| SHA-256 | 30c8dd0a27421bba | c52a51eea91dc4c1 |

Only this file changed (the replay compares his whole CAD folder).

**Tree before:** Sketch1 (2 circles, 2 arcs, 6 lines, 1 construction line; D1 to D4), Boss-Extrude1 (8 areas of it), Boss-Extrude2, Point1.
**Tree after:** Sketch_Outline (1 circle, 4 arcs, 4 lines, 1 construction line), Boss_Flange (2 outlines of it), Boss_SlotBody, Point1. Same features, none added.
What goes, in the sketch: the 6.0 circle, its dimension and the four slanted sides. Names given: Body_R, Centres_L, Bore_D, Flange_R, Flange_T, Body_L.

| Sketch | Defined | Segments | Dimensions | Odd | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|
| Sketch_Outline | yes | 10 | 4 | 0 | 0 | 0 | yes | yes |

| `edit_test` (on a copy) | Tried | Volume change | Came back |
|---|---|---|---|
| Flange_R | 2.4 -> 2.5 | +2.14 mm3 | yes, 0 errors |
| Flange_T | 1.0 -> 1.2 | +5.09 mm3 | yes, 0 errors |
| Centres_L | 3.0 -> 3.2 | +4.24 mm3 | yes, 0 errors |

- `patch_audit`: 2 features, no row. `flat_mill_check`, tool along the bore: 0 FAIL. The body stays inside the flange, so it is still milled from one side; same top and bottom, so it cannot go in the wrong way up.
- A. Slider with the edited part, in memory before the save: 0 mate errors; only BoltGuide moved, 0.008 mm, the shift a rebuild of it gave before (PLATE-CAD). After the save A. Slider: 0 mate errors.
- PX2 opened read-only after the save (`Preload`): 0 errors after a rebuild, closed unsaved. `Load` was not opened: the pads and the guide are the same there.
- SolidWorks' own distance pad to guide, A. Slider as saved: 0.520 mm at both pads (before: overlap 0.061 mm3).

**Files:** `tess.py` (triangles of his CAD), `tools/pad_room.py` (the room check), `room_before.json` / `room_after.json` (every pad to every part, whole travel), `poses.py` -> `poses.json` (named poses, and with play), `picture.py`.
