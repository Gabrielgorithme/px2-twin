# AXLE-LENGTH-CAD: parked before the edit; the axle file is also used by the old SliderPlatesAssembly

## Result (session 1, 2026-12-23)
Status: needs_human. **His CAD is unchanged: both axles are still 25 mm** (221 CAD files, same size and time before and after my reads).
- The spec says to stop and name it if anything besides the cam assemblies uses `6X25`. Something does:
  **`SDSliderTest/SliderPlatesAssembly.SLDASM`** holds it twice (`6X25-1`, `6X25-2`, both loaded), as the cam axle of an older whole bow.
- One of its mates, `Distance11`, is measured from a face of the axle to the HK0608 bearing. It was not read whether that is the end face;
  if it is, parts there shift by up to 0.55 mm at the next rebuild. The file itself would not be written.
- That assembly is already broken: 28 rebuild messages and missing part files. Earlier reports call it legacy (FE-1212, CAD-16).
  FE-1212 and DRYFIRE-GAINS changed `LeftCam` and `LimbClamp`, which it also uses, and left it alone.
- The edit itself is simple. On a scratch copy of `6X25`: 26.1 mm, ends at +-13.05 (centred), R1, 0 errors, 704.911 -> 730.472 mm3.
  `Mirror6X25` is derived from `6X25` and was not tried.
- Acceptance is not met: no edit, no read-back at 26.1, no note in the assembly sheet.

## Numbers
| Quantity | Value | Limit / target | Label | Source |
|---|---|---|---|---|
| Axle end to the bore floor, all four, today | 0.60 mm (ends +-12.5, floors +-13.1) | - | measured in CAD, `A. Cam`, `MirrorA. Cam` | this session |
| Same at 26.1 | 0.05 mm | 0.05 | computed from those floors, not read back | this session |
| Axle to clamp and cap, radial, today | 0.025 mm | - | measured in CAD | this session |
| Clamp to cam, axial | 0.40 mm (4.6 - 4.2) | - | measured in CAD | this session |
| Rebuild errors, `A. Cam` / `MirrorA. Cam` | 0 / 0 | 0 | measured in CAD | this session |

**"0 interferences" needs reading with care.** Before any edit each cam assembly already reports six overlaps: the M3 x 8 countersunk screws in the clamps (4 x 4.43 mm3) and
in the caps (2 x 0.07 mm3), known since DRYFIRE-GAINS (screw threads, countersink). The axle has none; it touches the HK0608 at 0.0 mm. The check is "no new one".

## Decisions
- 2026-12-23 Decided: stop although the assembly looks dead; alternative: edit and report it after; why: the spec names this case as a stop, and waiving it is not mine.
- 2026-12-23 Decided: no line added to the assembly sheet yet; why: the task is parked, the text is below.

## Next steps
On a yes, about 20 minutes:
1. `docs/cad/AXLE-LENGTH-CAD/edit.py` passes `cad_rehearse.py check` but has not been run: rehearse, then replay. SHA-256 today: `6X25` 5c72e71f..., `Mirror6X25` 02ae5afa....
   Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_AXLE-LENGTH-CAD_run2.zip` (made by the orchestrator; contents not checked here).
2. Open both cam assemblies: 0 errors, ends at +-13.05, floors at +-13.1, no new overlap, distance to cap and limb. Change log, `cad_sync` read.
3. `docs/procurement/SHOPPING_LIST.md`, "Assembly notes", before the Koyo bullet (the bow's assembly steps are there; `bench_sheet.md` is the trigger's):
   "**Cam axle length (P17), before the final grind of each axle:** measure the bore depth of its two clamps and the cam-to-clamp room, and grind the axle to the
   measured floor-to-floor distance less 0.1 (26.2 nominal, so 26.1). Never under 26.0: the clamps would touch the cam. The 17 mm by the punch's head are not used."

## Open for Gabriel
Are you okay for changing the cam axle file from 25 to 26.1 mm, although your old SliderPlatesAssembly uses it too, for keeping the limb clamps off the cam?
Picture: `docs/cards/AXLE-LENGTH-CAD_longer.png`.
