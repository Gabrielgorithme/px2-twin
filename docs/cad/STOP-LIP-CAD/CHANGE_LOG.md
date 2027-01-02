# STOP-LIP-CAD change log: a small lip on the sear's rubber stop block (2027-01-02)

Gabriel's yes: "Yes, put it in", on `docs/cards/STOP-LIP-CAD_lip.png`.

**Backup:** `PX2/_backups/PX2_backup_2027-01-01_KNURL-REAL_run2_round2.zip` (tested; its 243 SolidWorks files were byte-identical to his CAD just before the edit).
To restore, copy `Components/StopBlock98A.SLDPRT` out of it.

**Changed file:** `Components/StopBlock98A.SLDPRT` only (267 files compared). SHA-256 before and after: `data/cad_snapshots/2027-01-02_STOP-LIP-CAD.json`.

## The tree
| Before | After | What |
|---|---|---|
| `Sketch1`, 18 lines, sizes D1 to D46 | `Sketch_Block`, 8 lines, 7 named sizes | the lip's outline is in the sketch that makes the block's back. The 15 short pieces of the landing line (left from an old stepped shape) are one line |
| `Boss-Extrude1` | same | 8.1 mm, so the lip runs full length |
| `ClipSketch`, `BarClip` | same | the two lines they hang on were kept |
| `Congé1` (fillet), 9 edges | same feature, 12 edges | R0.2 also on the lip's two free edges and at its foot on the bar's side |

No feature added. `Lip_Step` 0.25, `Lip_T` 0.70, `Lip_H` 1.20 mm; `Block_Y`, `Block_W`, `Back_LowH`, `Back_HighH` are his old values with names.

Read back from the saved file: 0 rebuild errors, 1 body, both sketches fully defined, 166.667 -> 173.401 mm3. Landing face, sides and hook keep the same planes and areas
(only the back face and the two end faces change, by the lip). `StopBlock98A_saved.step` is its export.

## In `A. Slider` (closed unsaved), saved file, mm: `sw_check.py`
| | Gap |
|---|---|
| Lip to sear, sear turned -6 to 33 degrees | least 0.358 at -2 degrees (0.421 as drawn); past 20 degrees the nearest place is the lug coming onto the landing face, as meant |
| Spacer A / spring | 0.066 / 0.325, unchanged |
| Bar | the R0.2 at the lip's foot overlaps the bar's sharp-drawn edge by 0.054 mm3; the hook's two rounds already did, 0.040 each. The real bar's edges are broken 0.25 |

What's Wrong empty. The block hangs on a lock mate, so no mate used a face that was redrawn.
Not opened: PX2 (the Tensioner's gap is from the meshes, `docs/fe/stop_block/lip_room.json`).

**How:** `edit.py`, tried in memory on his open file and checked in `A. Slider` before any save, then replayed and saved. The sketch's name and the reasons for its two odd
sizes were added in two more saves. Nothing written in `OneDrive/PX2/STEP`. `record.py` wrote the change record.
