# CUSHION-ONE-OP change log: the cushions' flange covers the whole oblong body (2026-12-23)

**Backup:** `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-23_CLAMP-BORE_run2.zip` (all 209 CAD files in it equal to his folder by SHA-256
before the edit). To restore: the two files below out of it.

**Changed files (2; every other CAD file in his folder is byte-identical, 206 compared):**
| File | SHA-256 before | after |
|---|---|---|
| `Bearings/2x1 Oblong Slider.SLDPRT` | 7f8a758de46796d8... | 30c8dd0a27421bba... |
| `Bearings/2x2 Oblong Slider.SLDPRT` | 59132cc71605dd72... | bf9b834a33ef9f2c... |

**Edit** (`edit.py`, proven on a copy, then run once on his files):
- `2x1`: four straight sides in `Sketch1`, tangent to the round flange and the body's end rounds; `Boss-Extrude1` takes the areas they close.
- `2x2`: two small extrusions merged into the flange, `Flange-End1` and `Flange-End2`, each from its own sketch tied to `Sketch1`'s circle and
  body end, depth linked by equation to `Boss-Extrude1`. `Flange-End2` is suppressed in RearPin_D5 (that body end is inside the round flange).
- Why not in `Sketch1` for the 2x2 too: tried on the copy, it gave the flange's end face a new identity and broke four mates of A. Slider at the
  next rebuild (Coincident52, 53, 114, 115). With separate ends that face keeps its identity and A. Slider needs no edit.

**Checks:** every sketch fully defined, one body, no rebuild error in any configuration, volumes equal to the hand formula within
0.01 mm3 (`edit.py` `VOLUME`), `inventory_diff` clean, `flat_mill_check` with the tool along the bore 0 FAIL. PX2 (Preload and Load) and A. Slider,
opened read-only and rebuilt: no error. PX2 and A. Slider were not saved.

**Seen, not from this edit:** a forced rebuild of PX2 moves the cam assemblies 0.098 mm and the M6x20 knob screws 0.40 mm from where the saved file
shows them. The unedited files, rebuilt the same way on a copy, land on the same places within 0.001 mm (245 parts).

**Files:** `undercut.py` with `undercut_before.json` / `undercut_after.json` (all six cushion shapes); `tess.py` and `room.py` with `room.json`
(gaps through the travel); `px2_check.json` (SolidWorks clearances and interferences, before and after); `card.py` (the picture).
