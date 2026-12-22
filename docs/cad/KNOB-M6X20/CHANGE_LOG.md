# KNOB-M6X20-CAD: change log of Gabriel's CAD (2026-12-22, 10:00-10:09)

Backup: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-22_TRIG-CHEEK-REJUDGE_run2.zip`. Its fingerprint matched
the CAD folder before the edit, and `A. Handles.SLDASM` inside it has the "before" hash below.

| File | Edit | SHA-256 before | after |
|---|---|---|---|
| Fasteners/M6/M6x20 Countersunk.SLDPRT | **new file**: copy of `M6x16 Countersunk.SLDPRT` with `Sketch1` D5 (overall length) 16 -> 20 mm. Head, hex socket and Ø6 shank unchanged; 4.33 -> 5.20 g | - | cfa526ca09f5... |
| Assemblies/A. Handles.SLDASM | both `M6x16 Countersunk` instances replaced by `M6x20 Countersunk` (Replace Components, mates re-attached) | efeec19cee5a... | 7ca3d73ba85f... |

- 302 SolidWorks and STEP files hashed before, 303 after (outside `_archive*`, `_backups`, `Handoff*`): only these two differ.
  `M6x16 Countersunk.SLDPRT` is still there, unused by PX2. `PX2.SLDASM` was not saved: it reads the screws through `A. Handles`.
- Saved `A. Handles` against the backup's, both opened as copies: 37 components, 64 mates, all features the same. No
  component moved (1e-4 mm). Only the screws' file and name differ. Screw 2 is still driven by the pattern/mirror of screw 1.
- 0 rebuild errors in A. Handles, and in PX2 in Load and Preload.
- **SolidWorks crashed at 10:09**, about a minute after the save. Interference checks on the full PX2 had run earlier in that
  session, a known crash pattern. The watchdog restarted it. The hashes were the same before and after the crash, and the whole
  read-back was done after the restart. The later interference check ran on a copy of `A. Handles` only.
- Scripts: `readback.py`, `mesh_dump.py` (both run inside SolidWorks), `clearance.py`. Results: `readback.json`, `clearance.json`.
