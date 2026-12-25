# AXLE-LENGTH-CAD change log: the cam axles are 26.1 mm long (2026-12-23)

**Backup:** `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-23_AXLE-LENGTH-CAD_run2.zip`. To restore: the two files below out of it.

**Changed files (2; the other 206 CAD files in the backup are byte-identical to his folder after the edit):**
| File | SHA-256 before | after |
|---|---|---|
| `Bearings/6X25.SLDPRT` | 5c72e71f64ab9cfe... | 215a80ed8f3bd4db... |
| `Bearings/Mirror6X25.SLDPRT` | 02ae5afa452aef9e... | d1c10e610ae6053b... |

**Edit** (`edit.py`): in `6X25`, `D1@Boss-Extrude1` 25 -> 26.1 (mid-plane, so still centred on the cam) and `D1@Fillet1` R0.5 -> R1. `Mirror6X25` is
derived from it: rebuilt and saved. Diameter 6.00 and both file names unchanged. No sketch was touched.

**How:** `local.py` is `tools/cad_rehearse.py` with the rehearsal on a scratch copy on this PC (Winder reserved, coordinator 12-23).
`edit.rehearsal.json` = the copy, `edit.replay.json` = his files, saved because every feature, dimension, volume and extent matched the copy.

**Checks** (`readback.py`, `readback_after.json`): `A. Cam` and `MirrorA. Cam` rebuilt with 0 errors; axle ends +-13.05, bore floors +-13.1; the axle
overlaps nothing; the 14 screw overlaps that were there before are the same 14. The assemblies were not saved.

**Also shows the longer axle:** the old `SDSliderTest/SliderPlatesAssembly.SLDASM` uses `6X25` twice. Legacy, not opened, not checked; don't open-and-save it.
