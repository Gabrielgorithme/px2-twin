# PLATE-BAR-FIT: change log, 2027-01-02

Go-ahead: Gabriel 10:24 (redraw the original shape, no cut on top); coordinator 10:46 (as on the copy, bar unchanged).
Backup: `PX2/_backups/PX2_backup_2027-01-02_TENS-BAR-CAD_run2_round2.zip` (archive tested, 243 CAD files in it identical to his before the edit).

| File | Before | After | Volume, mm3 |
|---|---|---|---|
| `Components/SliderBody_MidPlateV2.SLDPRT` | 76f71ffe104f | 76ce64b9b352 | 12 625.62 -> 12 627.26 |
| `Components/MirrorSliderBody_MidPlateV2.SLDPRT` (rebuilt, follows by itself) | cef848eea07d | 69a98db29623 | 12 625.62 -> 12 627.26 |

The other 260 part and assembly files kept their hash, `NutV2` and `Tensioner` too. `PX2.SLDASM` was opened read-only, never saved.

## Tree
| Feature | What happened |
|---|---|
| `Sketch13` | redrawn: bar's underside as construction lines, plate's edge `Gap` under it; old curve, its offsets and `D12` out; `D4` renamed `Rear_Wall_Y` |
| `Cut-Extrude8` | same feature, follows the sketch |
| `Fillet7` | deleted: it only rounded the old edge, the round is in the sketch now |
| everything else | unchanged, same order (`applied.json` has both trees) |

`inventory_diff`: `Fillet7` gone; one R3.5 inside round fewer and the R13.05 outside round gone. All three are this edge, now R3.8 and R4.2.
`flat_mill_check` along the thickness: nothing from this edge. Its 3 FAIL (`Fillet_StowFront`, `Fillet_Step1Front`, `Fillet_Step2Front`, fold pocket rounds) and 14 WARN are older features.

## Undo
Put both files back from the zip.

## Files
`edit.py` (the redraw), `rehearse.py` (on a copy), `apply.py` (as run on his files), `bow.py` + `bow_cmp.py` (`check.json`), `slice.py` + `gap.py` (`gap.json`), `cycle.py` (`cycle.json`), `strength.py`, `card.py`; `plate_before.step`, `plate_after.step` (from the saved file).
