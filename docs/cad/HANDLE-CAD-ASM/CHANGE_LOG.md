# HANDLE-CAD-ASM change log, 2026-12-27

Authority: spec HANDLE-CAD-ASM. Full record: `data/cad_snapshots/2026-12-27_HANDLE-CAD-ASM.json`.

**Backups** (`OneDrive/PX2/_backups/`, both tested):
- To go back: `PX2_backup_2026-12-27_HANDLE-CAD-BODY_run2_round2.zip`, every part and assembly as it was right before this edit.
- `PX2_backup_2026-12-27_HANDLE-CAD-ASM_run2.zip` was made after the save: it holds the finished state.

| File (SHA-256, first 16) | Before | After |
|---|---|---|
| Assemblies/A. Handles.SLDASM | 2d09ec0610cf0de2 | e21170535250cfd3 |
| Assemblies/PX2.SLDASM | 889902286391aecf | cfdfa246a8953342 |
| Components/HandleCheekLeft.SLDPRT | cf1a77417fa8b181 | b7e3b4d0e8e9b0bb |
| Components/HandleCheekRight.SLDPRT | 6550d8382745a5d5 | 08966663c4059818 |
| Components/HandleStock.SLDPRT | 91bd6de38448e351 | f5bafe70f2890924 |

The other 204 files are unchanged, NutV2 included.

## What changed
- **A. Handles, out:** HandleSwivel, TopHandle, three M6x16 (pattern), one M4x30, with their mates. The files stay on disk.
- **A. Handles, in:** 37 components of the folding handle, no new subassembly. `Default` is now `Down`; `Folded` is new. `Fold_A@Handle_Fold` drives (6 / 118.75 deg), `Handle_Limits` holds it, the key follows by one equation.
- **PX2:** Load and Preload use `Down`; the dead, suppressed mate `Concentric21` is out.
- **HandleStock:** `Sketch16` out, the three derived parts keep their volumes. **Cheeks:** R2 at the step, `StepCorner_R@Sketch_Step`.

## Read back from disk
- Rebuild errors: 0 in A. Handles (Down, Folded) and in PX2 (Load and Preload, handle down and folded, after one rebuild). On opening, PX2 shows the known `A. Slider-1` warning, older than this task; one rebuild clears it and nothing moves.
- 145 mates in A. Handles, none in error or without a part. One is suppressed: `Coincident13` of the suppressed BoltSpring, older than this task.
- All new components fully held. Folding moves 28 handle parts and nothing else in PX2.

| Mass and centre of gravity (own frame, mm) | Before | Down | Folded |
|---|---|---|---|
| A. Handles | 552 g, (19.7, -1.4, -28.2) | 734 g, (22.7, -0.8, -33.2) | 734 g, (62.3, -0.8, -13.3) |
| PX2, Preload | 1875 g, (-217.5, 0.4, 11.0) | 2057 g, (-223.3, 0.3, 7.7) | 2057 g, (-237.4, 0.3, 14.9) |
| PX2, Load | not read | 2073 g, (-221.6, 0.3, 7.9) | 2073 g, (-235.6, 0.3, 15.0) |

**Cock with the handle folded:** down, the arm meets the grip about 96 degrees from its rest (`clearances.json`).

Scripts: `cheeks.py`, `run_asm.py`, `stock.py`, `px2_edit.py`; read-back `readback.py`. Do not replay them on his files.
