# TENS-BAR-CAD change log: the new cable bar in `Tensioner.SLDPRT`, 2027-01-02

Approval: Gabriel, 1 January 2027, "Yes, last check, then my CAD"; 2 January 2027, 08:10, "Yes, keep this shape".
Backup: `OneDrive/PX2/_backups/PX2_backup_2027-01-02_TENS-BAR-CAD_run2.zip`. Zip test passed; its 267 CAD files equalled his CAD just before the edit.
Rehearsed on two full copies, then the same scripts run once on his files, with the same volume to 0.001 mm3.

| File | Before | After |
|---|---|---|
| `Components/Tensioner.SLDPRT` | 417cdd8490d8 | 6bccc96a6978 |
| `Assemblies/A. Handles.SLDASM` | a07ce9d54ddd | b8c8e44ef0b4 |

The other 265 files kept their hash, `NutV2` too (`files.json`). `PX2.SLDASM` was not saved: it needs nothing. Volume 28 001.8 -> 18 344.4 mm3, mass 78.7 -> 51.5 g (7075).

## Tree now
| Feature | What | Edit by a size? |
|---|---|---|
| `Sketch_Mount`, `Boss-Extrude1`, `Fillet12` | the mount (was `Sketch1`) | yes: `Mount_W`, `Mount_H`, `Front_R` |
| `Sketch8`, `Cut-Extrude2` | his two screw holes | yes |
| `Sketch_CornerPass`, `Cut_CornerPass` | round where the arm leaves the mount | yes: `Corner_D`, `Corner_X`, `Corner_Z` |
| `Chamfer1` | the mount's edge break | yes: `Edge_W`, `Edge_A` |
| `Skin_Arms`, `Join_Arms` | the sculpted arms, tips, bridge and window: one fixed body | **no** |
| `Sketch_KnobSlot`, `Cut-Extrude1`, `Plane_KnobAxis` | knob holes | yes: `Hole_D`, `Hole_X`, `Hole_Z` |
| `Sketch_CrossScrew`, `Cut-Extrude3` | cross screw (was `Sketch9`) | yes: `Screw_D`, `Screw_X`, `Screw_Y` |
| `Sketch_KnobSeat`, `Cut_KnobSeat`, `Mirror_Knob` | knob's seat, flare, screw cone, both sides | yes: `Flare_R`, `SpigotHole_L`, ... |
| `Sketch12`, `Cut-Extrude6` | bolt holder's two taps | yes |
| `Plane_ArmTop`, `Sketch5` | his plane and his unused sketch, kept | |

`Joint_X` (21.8, where mount and arms meet) must not change: the fixed body starts there.
Out: configurations `Tip B clean` and `Tip B Fusion` with their six features; the old arms, rib, hollow and low edge.

**To replace the sculpted body:** put the new STEP in `skin.py`, run it, then `skin_in.py`; in the part, replace `Skin_Arms` and redo `Join_Arms`. Not tried.

## A. Handles
Two mates lost their face on the old bar and were put on the same plane of the new one: `Coincident11` (bar's side against `HandleRight`), `Coincident_Knob_Arm` (now his `Plane_ArmTop`). 61 of 61 parts stayed where they were, handle down and folded.

## Checks
- Shape against `docs/tens_topo/result/Tensioner_final.step` (`compare.json`): 0.021 mm at most, volume +0.05 %. One exception: the hidden floor corner of the knob holes, 0.22 mm, where his own R0.5 is kept and the target was drawn sharp.
- Surface direction against the target (`normals.json`): median 0.04 degrees, 99 % under 0.98, about the same as the target against itself; worst spot 6.3.
- Bow, `PX2`, Load and Preload, handle down and folded (`check.json`): 0 errors, 0 warnings, nothing missing, moved or turned, no overlap new or larger beyond 0.0002 mm3.
- Stripes in SolidWorks, on the copy with the identical shape: the joint does not show.

## Undo
Put both files back from the zip.

## Files
`skin.py`, `skin_in.py` (the body), `edit.py`, `handles.py` (as run), `against.py`, `normals.py`, `bow.py`, `bow_diff.py`, `files.py`, `stripes_sw.py` (checks), `shots.py`, `card.py` (picture), `Tensioner_before.step` (the old bar).
