# STR-MODEL CAD change log: string parts at the sized cords' diameters (partial; finished by STR-MODEL-CAD)

Backup: `OneDrive\PX2\_backups\PX2_backup_2026-12-06_STR-MODEL_run2.zip` (05:21, before the first edit). Snapshot:
`data/cad_snapshots/2026-12-06_STR-MODEL_strings.json`. Tool: `docs/cad/CAD-STR/` (`HOWTO.md` updated).

## Inputs (Python, no SolidWorks)

`docs/cad/CAD-A3/string_paths.py`, `SIZED = True`. Each path radius is the seat's groove bottom plus the cord's
centreline offset (`data/string_spec.json`):

| path | Ø3 radius (CAD-STR) | sized radius | cord drawn |
|---|---|---|---|
| primary track R8 hub / R6 / R33 / R10 | 8 / 6 / 33 / 10 | each −0.164 | end serving Ø2.673 |
| R4.0 primary post eye | 4.0 | 3.559 | loop leg Ø2.117 |
| R11 cable disc | 11.0 | 10.621 | bare body Ø2.243 |
| H1 boss eye | 8.0 | 7.682 | cam eye Ø2.363 |
| CableKnob eye | 7.5 | 7.479 | knob eye Ø2.957 (Halo .030) |
| NutV2 bend (Load) | corner at \|y\| 3.3125 + 1.5, R2.0 bend | arc r 1.836 about y 2.8125 (R0.5 roll-out + 1.336); centre run 0.133 further forward | centre serving Ø2.673 |

Primary main path zones (along the cord from each eye throat): end serving 139, bare 75.25 (Preload 75.63), centre
serving 100 about the centre plane. Sketches: `Path_EndMinus`, `Path_BareMinus`, `Path_Main` (centre), `Path_BarePlus`,
`Path_EndPlus`, `Path_EyePlus`, `Path_EyeMinus`. `string_geometry.py`: `PRELOAD_DX = 0` (CAD-GND, Preload at frame B).

Lengths drawn (`string_geometry.json`): primary half 229.648 (Load) / 230.025 (Preload); fixed point → throat 34.602;
eye loop 36.244 (STR-SIZE 36.24); finished with eyes 600.99 / 601.74 (STR-SIZE 601.76 at brace); cable knob centre →
H1 throat 165.10 (Load, +y) / 163.07 (Preload, +y); H1 eye 53.245 (53.24); knob eye 55.596 (55.59).

## Per part

| part | state | check |
|---|---|---|
| LoadPrimaryString_ext | **redrawn in place, saved** (`resize_string_part`) | 7 bodies; sweeps Cord_EndMinus 2.673, Cord_BareMinus 1.895, Cord_Main 3.0 → 2.673, Cord_BarePlus 1.895, Cord_EndPlus 2.673, Cord_EyePlus / EyeMinus 3.0 → 2.117; every sketch length read back = JSON (diff 0.0000); every sketch fully defined (`sketch_audit`); part_check clean, 0 errors, volume 2800.8 mm³; saved, 0 errors / 0 warnings |
| PreloadPrimaryString_ext | not saved | SolidWorks stopped answering inside `resize_string_part` (busy, "not responding", more than 45 min). The same function ran in under 3 min on LoadPrimaryString_ext and on a scratch copy. Left running for the coordinator |
| LoadCableP_ext, LoadCableM_ext, PreloadCableP_ext, PreloadCableM_ext | not started | three sweeps each; only redraws and diameter changes, no new zone |
| A. Strings | not edited | Preload parts still fixed at x +231.7239 (read 12-06); to set to identity once their geometry is in B |
| PX2 | not opened or saved | |

`inventory_diff` on LoadPrimaryString_ext (every line intended): solid bodies 3 → 7 (zones); convex R1.500 faces → 0
(Ø3 → zone diameters); cylinder and torus face counts change with the split zones.

## Interference at brace and full draw

**Not run**: it needs all six parts at their sizes and PX2 rebuilt. What to expect from the geometry: each cord sits
on its groove bottom by construction (Ø3 cords were coincident with the outline), so the contact volumes CAD-STR read
on the cams and knobs (≤ 0.19 mm³) are expected to fall to touching or zero. Clearances grow by the radius reduction:
0.16 (primary end serving) to 0.55 mm (bare primary). The open one is the Preload primary on the BoltGuide walls,
2.02 mm³ per side with Ø3 (BAL-05's cut, BOLT-G's redesign). It shrinks with the 1.895 bare cord but is not measured.

## Round 2 (12-06, morning)

Backup for this round: `OneDrive\PX2\_backups\PX2_backup_2026-12-06_STR-MODEL_run2_round2.zip` (06:51). SolidWorks
was still frozen when the round started: the same SLDWORKS.exe (PID 17156, started 12-05 21:32), `Responding = False`,
and `sw_ping` failed ("System call failed", not in the running object table). DESIGN_LOCK §6: a frozen SolidWorks
is the coordinator's, and no second copy may be started, so no CAD edit was made in round 2. The snapshot
`2026-12-06_STR-MODEL_strings.json` was added to `data/cad_snapshots/classification.json` ("not read yet"), so that
`tools/drift.py` no longer stops on it (exit 3).

## To finish (task STR-MODEL-CAD)

Coordinator 12-06 07:50: the task is split. STR-MODEL is the twin half only; these steps move to STR-MODEL-CAD
(needs_sw). SolidWorks was force-restarted at 07:45, after STR-MODEL's last CAD action.

1. Before any edit: new backup zip, `sw_ping`, and check LoadPrimaryString_ext still has its 7 zone bodies (the
   force-restart came after its save, so it should; PreloadPrimaryString_ext was never saved and is still Ø3).
2. `resize_string_part` on PreloadPrimaryString_ext and the four cable parts, one call each, saved after each. If
   PreloadPrimaryString hangs again, run it with `_define` skipped and define afterwards to find the culprit.
3. A. Strings, configuration Preload: set the three Preload parts' transforms to identity, keep them fixed; rebuild,
   save A. Strings.
4. PX2: rebuild Load and Preload (zero errors apart from the known `MirrorA. Cam-3` warning), `nothing_moved`, save.
5. Interference and clearance table of each string against the cam grooves, posts, NutV2, sliders, BoltGuide and
   knobs, in Load (full draw) and Preload (brace). List any contact that is not a designed seat.

## Decisions

1. **Path radius = groove bottom + the seat's cord centreline offset** (`string_paths.SIZED`), the same offsets as the
   twin (`px2_twin/core/string_model.py`, `data/string_spec.json`). Alternative: keep the Ø3 paths and only thin the
   sweep profiles. Rejected: the cords would float off their seats by 0.16 to 0.55 mm and the CAD would disagree with
   the twin's lever arms (R10.621).
2. **One sweep body per build zone on the primary** (end serving, bare, centre serving, eyes), not one body at a mean
   diameter. The zones are what is built (STR-SIZE) and their clearances differ (bare Ø1.895 against served Ø2.673).
3. **Parts redrawn in place** (`resize_string_part`: same files, same sketch names, diameters and paths changed), not
   rebuilt from scratch. It keeps every reference A. Strings and PX2 hold to the parts.
4. **`PRELOAD_DX = 0`; Preload parts to be fixed at identity in A. Strings, not mated** (CAD-GND frame B; CAD-STR
   decision 6: a fix has no mate to break). Not applied yet (step 3 above).
5. **SolidWorks not killed in this task** (DESIGN_LOCK §6: a frozen SolidWorks is the coordinator's). The CAD half
   was split off to STR-MODEL-CAD (coordinator 12-06 07:50, option a) rather than held open.
