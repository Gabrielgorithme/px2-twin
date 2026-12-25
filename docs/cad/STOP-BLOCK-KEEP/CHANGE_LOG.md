# STOP-BLOCK-KEEP change log: a clip on the sear's printed stop block (2026-12-23)

**Backup:** `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_STOP-BLOCK-KEEP_run2.zip` (it holds the exact file that was edited, 36ad6015).
To restore, copy `Components/StopBlock98A.SLDPRT` out of it.

**Changed file:** `Components/StopBlock98A.SLDPRT` only. SHA-256 36ad6015fae06df6... -> 2f701f4e8783a3ff.... The other 205 SolidWorks files outside
`_backups` and `_archive` are byte-identical.

| New | Value | What |
|---|---|---|
| `ClipSketch` | on Sketch1's plane, fully defined | outline of the clip, hung on the block's back and side edges |
| BarPastBlock | 0.3655 mm | the bar's end past the block's side, as drawn in the assembly |
| BarThickness | 2.0 mm | the bought flat |
| LipOverBack | 2.5 mm | reach over the bar's back (the bar is 4.0 wide) |
| ClipWall | 1.2 mm | wall, rounded round both bar corners |
| `BarClip` (boss, merged) | starts 3.45 mm from the +y end, 4.65 mm long | ends flush with the block's -y end; B y -0.85 to -5.5 |

`Sketch1` and `Boss-Extrude1` are untouched. Why a second sketch: the clip is shorter than the block (the spring's coil fills the rest).

Read back from the saved file: 0 rebuild errors, 1 body, both sketches fully defined, 126.885 -> 166.927 mm3. The landing face is the same plane and
the same 30.375 mm2 (3.75 x 8.1 mm). `StopBlock98A_saved.step` is its export.

In `A. Slider` (closed unsaved): What's Wrong empty; block and bar touch and do not overlap (0.0001 mm3). Sear-spring 0.411 mm3 is the drawn leg preload,
as in `docs/cad/SEAR-BACKER.md`. In PX2: no new rebuild error in the `cad_sync` read (`data/cad_sync/pending/2026-12-23_stopblockkeep.json`).

**How:** `edit.py`, worked out on a copy in this PC's SolidWorks and checked in `A. Slider` against that copy, then run once on his file with the same result.
The Winder rehearsal (`tools/cad_rehearse.py`) was not possible: Winder's SolidWorks bridge did not answer. Nothing was written in `OneDrive/PX2/STEP`.
`sw_check.py` / `.json`: gaps in the assembly on the saved file. `sw_tess.py`, `room.py` / `.json`: gaps of the clip alone over the travel.
`shape.py`, `stiffness.py` / `.json`: outline and FE. `card.py`: the picture.
