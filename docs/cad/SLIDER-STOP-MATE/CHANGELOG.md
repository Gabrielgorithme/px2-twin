# SLIDER-STOP-MATE change log: the stop block's backer held by three mates (2026-12-23)

**Backup:** `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_SLIDER-STOP-MATE_run2.zip` (testzip clean; every CAD file in it equal to
his folder before the edit). To restore, copy `Assemblies/A. Slider.SLDASM` out of it.

**Changed file:** `Assemblies/A. Slider.SLDASM` only, saved 12-23 03:58. SHA-256 35069f93326d304b... -> 29f59964b909e3fb.... The other 210 CAD files
are byte-identical. PX2.SLDASM was opened read-only and not saved.

**Edit** (`edit.py`, run once, SHA-256 d1a94983...): 154 -> 156 mates, BackerFlatHSS2x4-1 to SliderBody_MidPlateV2-1.
| Mate | Kind | Holds |
|---|---|---|
| `Lock1` | lock | deleted |
| `Backer_Side` | distance 0.1 mm, end face to the plate's outer face | place across the slider, and square to it |
| `Backer_SearPivot` | concentric, backer origin on the plate's sear pivot hole | place along and up |
| `Backer_SlotWall` | parallel, back face to its slot wall | the last turn |

`Lock2` (block to backer) stays. No part, sketch or other mate was touched.

**Files here:** `check_px2.py` (three rebuilds per configuration, saves nothing) and its results: his files `px2_after.json`, copies `copy_before.json`, `copy_after_reopen.json`;
`carriage_travel.py` (copies only); `restamp.py` (coordinator, after the accepts).
The full CAD read after the edit is `data/cad_sync/pending/2026-12-23_slidermate.json`.
