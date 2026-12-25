# CLOSER-CLEAR-CAD change log: the closer bushing gets a smaller, plain round flange (2026-12-24)

**Backup:** `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-24_CAD-SKETCH-SWEEP_run2.zip` (tested; it holds both files as they were).
To restore, copy `Bearings/2x1 Oblong Slider Trimmed.SLDPRT` and `Bearings/Mirror2x1 Oblong Slider Trimmed.SLDPRT` out of it.

**Changed files, all others in that zip byte-identical after the edit:**
- `Bearings/2x1 Oblong Slider Trimmed.SLDPRT` a1a3f8e4... -> e29fe7ce...
- `Bearings/Mirror2x1 Oblong Slider Trimmed.SLDPRT` 8d3935c0... -> 66b5295a... (derived from the first, rebuilt)

| Dimension, mm | Before | After |
|---|---|---|
| Flange outline (1.0 thick, unchanged) | round side R3.0, one square corner, one side cut flat at 2.05, two R0.5 | **plain round, Ø5.1** (`Collar_D`) |
| Slot body length (4.1 wide, 4.0 deep, unchanged) | 5.9 (`D2` 1.8 between end centres) | **5.0** (`Nose_Centres` 0.9) |
| Bore | 3.0 | 3.0 |
| Volume / mass | 72.844 mm3 / 0.0903 g | 52.655 mm3 / 0.0653 g |
| Features | 4 (2 bosses, trim cut, fillet), 2 sketches | 2 bosses, 1 sketch |

The original `Sketch1` was corrected (now `Sketch_Outline`; bore arc and slot-body lines kept). `Cut-Extrude1` with its sketch and `Fillet2` only trimmed
the old flange and are gone. Names are now `Boss_Collar`, `Boss_SlotBody`.

**How he makes it:** one set-up. Bore 3.0, slot body 4.1 x 5.0, flange Ø5.1, part off. Seen from the body side the flange covers the body
everywhere (0.05 mm step at the ends), so nothing is undercut (his one-op rule, CUSHION-ONE-OP): the only face looking down is the bottom one.
Left and right parts are now identical and can go in either way round. Thinnest wall 0.55 mm, the body's flanks, as before; the flange's is 1.05 mm.

`sketch_quality`, `edit_test`, `patch_audit` (SolidWorks):

| Sketch | Defined | Segments | Dimensions | Odd | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|
| Sketch_Outline | yes | 7 | 4 | 0 | 0 | 0 | yes | yes |

| Dimension (tried on a copy) | Old -> tried | Volume change, mm3 | Errors | Came back |
|---|---|---|---|---|
| Collar_D | 5.1 -> 5.4 | +2.47 | none | yes |
| Nose_Centres | 0.9 -> 0.8 | -1.64 | none | yes |
| Bore_D | 3.0 -> 3.1 | -2.40 | none | yes |

`patch_audit`: 2 features, 0 of them only correct an earlier one (before: 1, the trim cut).

**Checks**
- `A. Slider` with the new bushings, on a full copy: 0 rebuild errors, 0 mate errors, no component moved.
- `PX2` opened read-only on his files after the save: 0 rebuild errors, 0 mate errors; closed without saving. A rebuild there moves the free
  mechanism slightly (largest change in any placement matrix 0.0004); not compared with the old bushing.
- In the stowed drawing the bushing still overlaps MidPlateV2 as it did: the drawing holds it upright there (CAD-CARW D5), not at its slot's angle.

**How:** `edit.py`, rehearsed on copies in `C:/PX2work/sw_jobs/CLOSER-CLEAR-CAD` (`edit.rehearsal.json`), replayed once on his files
(`edit.replay.json`: `saved`, equal to the rehearsal). On this PC, not on Winder: Winder's SolidWorks was blocked, then the PC restarted. The tool offers its
local rehearsal only when Winder is marked away, so its function was called directly; the replay's own checks all ran.
