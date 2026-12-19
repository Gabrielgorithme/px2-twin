# CAD-STALE handoff (2026-12-19)

## Plain summary

The studies were reading a trigger shape from 12-03 while the real part had been re-cut on 12-16. Now every
derived geometry file the studies or the twin load is listed in one manifest, with the CAD file it came from and
that file's fingerprint (SHA-256) when it was read. One command, `python -m px2_twin.cad_stale`, compares those
fingerprints with Gabriel's CAD folder (read-only, no SolidWorks) and lists what is behind. The shared trigger loader
(`hw_geom`) refuses a file that is behind unless the script says on purpose that it wants the old file.

A `cad_sync` refusal is no longer hidden in the git-ignored `audit_out/`: it is committed under
`data/cad_sync/pending/` as a list of refused parts and the task that caused them, and the stale command shows it.

The trigger outline, the frame plates near the trigger, and the sear body and roller were re-read from Gabriel's
untouched CAD today (read-only; his 177 CAD files identical before and after, by size, time and SHA-256), and
`hw_geom` now loads them. The pad's contact point B(-205.187, 2.248) lies on the old 12-03 outline but 1.023 mm
outside the real trigger material: the real edge lies 1.02 mm inside the old outline (a pocket), the 1.0 mm the
incident found. The plates' top over the trigger goes from 23.0 to 25.4 mm (the STOPS-CAD
boss). What is left needs a follow-up task: the twin's 3D mesh set and the guard reference can only be refreshed once
a reviewer accepts the backlog of changed parts, and a few other derived files (latch spec, string spec, FE STEP
copies) need their own re-runs. Gabriel (coordinator 12-19 21:50, option a) had this task handed in as it is; the
coordinator queues **CAD-RESYNC-1219** (after SEAR-CAD and CAD-STALE merge) for the 19 pending parts and the 15 stale
rows, starting from the list under "Follow-up" below.

![old vs new](../cards/CAD-STALE_outline.png)

## What was done

### Part 1: manifest (`data/cad_sync/derived.json`, built by `docs/cad/CAD-STALE/build_manifest.py`)
26 rows: the report's 14 sources plus the other loaders found by grep (twin: `docs/cad/CAD-STR/string_geometry.json`,
`data/cad_snapshots/2026-12-01_cam_grooves_hooks.json`, `2026-12-03_CAD-D1_nut.json`, the FE STEP copies in
`docs/fe/inputs/`, the cam export, both mesh sets), the three pinned files (frozen baseline, drift's 11-30 export pack
and 12-01 as-built reference) and the three CAD-STALE re-extractions. Each row: derived path, what, task, read time,
readers, and per source the CAD path (relative to the CAD folder), SHA-256 and mtime, or `unknown` with why.
- Back-fill rule (no per-file hash was kept before): a CAD file not saved since the read has its present hash as its
  hash at the read; a file saved after gets `unknown`. Read times: STEP export time of a `cad_sync` read, a time in
  a report, else the start of the read's day (conservative).
- From now on every `cad_sync` record carries `cad_files.files` (each CAD file's SHA-256 at the read), so future rows
  take their hash from the record.

### Part 2: `python -m px2_twin.cad_stale [--json] [--cad <folder>]`
Read-only, hashes the CAD files the rows name. Exit 0 = nothing behind and no open pending refusal, 1 otherwise,
2 = no CAD folder (plain message). Tests: `tests/test_cad_stale.py` (8: changed file shows up with its reader, unchanged
does not, unknown/missing sources stale, pinned/superseded listed apart, missing CAD folder is a message, the loader
refuses and names `PX2_ALLOW_STALE_GEOM`, the real manifest covers hw_geom's files, a refusal becomes an open pending
list and closes only when the guard passes).

### Part 3: refusals become committed pending lists (`tools/cad_sync.py`)
`park_refusal`: on a refusing fresh read, the record moves from `records/` to `data/cad_sync/pending/<date>_<tag>.json`
and `<date>_<tag>.pending.json` names the refused parts, the task (`--task` / `$RUN2_TASK`), the guard messages and the
clearing commands. `cad_sync pending` lists the open ones; `pending --close <file> --by <task>` closes one only when the
guard on its record passes against the reference. No threshold or check changed; `tests/test_cad_sync.py` unchanged
and passing (its `records/` assert still holds because a refusing record no longer sits in `records/`).
`docs/cad/CAD_SYNC.md` has the two new sections.

### Part 4: re-extraction (read-back `docs/cad/CAD-STALE/readback.py`, conversion `make_derived.py`)
PX2.SLDASM opened read-only in Load, as saved, no rebuild, closed without saving, 215 s. Numbers in
`docs/cad/CAD-STALE/before_after.json` (measured from CAD, triangulation chord about 0.01 mm):

| Source | New file | Place | Before | After |
|---|---|---|---|---|
| Trigger outline (CAD-D3, 12-03) | `trigL_faces_2026-12-19.json` (+ `trigR_…`) | edge distance at pad point B(−205.187, 2.248), split face | 0.000 mm (B on the old outline) | 1.023 mm: B outside the real material, real edge 1.02 mm inside the old outline |
| | | split-face area / silhouette | 717.3 / 728.0 mm² | 653.6 / 781.3 mm² (+97.9 / −44.6), new face level z −3.1 (121.2 mm²) |
| Plate envelope (11-30) | `trigger_zone_envelope_2026-12-19.json` | top z over x −205..−185, MidPlateV2 / OutPlateV2 / MidPlate2 | 23.0 / 23.0 / 23.0 mm | 25.397 / 25.379 / 25.379 mm |
| | | MidPlateV2 silhouette in the clip | 1298.7 mm² | 1208.8 mm² (+25.1 / −115.1) |
| trigfix_spec sear + roller (12-03) | `sear_rest_2026-12-19.json` | sear silhouette area, rest pose | 142.95 mm² | 123.55 mm² (Hausdorff 3.33 mm) |
| | | nose-dowel hole centre (pose check) | (−192.1337, 15.1907) | (−192.1337, 15.1908) |
| | | roller | Ø6.0 at (−201.864, 0.651) | Ø7.0 at (−201.845, 0.646), shift 0.020 mm |
| Guard reference | not written (reviewer's file) | accept commands below | | |
| Mesh sets 12-14 / 12-17 | follow-up CAD-RESYNC-1219 | | | |

Sear pose: TRIG-FIX's rest pose is the Sear model frame with no rotation (B = pivot + (−x, −y)); the nose-dowel hole
is 6.5000 mm from the pivot in both and lands on the old centre within 0.0001 mm, so the convention holds. The CAD's
Load pose has the sear 2.79° from it and the trigger 0.80° from CAD-D3's frame (rest per build, SEAR-CAD).

## Decisions
1. **One manifest file, not sidecars** (`data/cad_sync/derived.json`). Alternatives: a sidecar per derived file. One
   file is one place for the stale command, CUT-READY and the coordinator, and leaves the derived files untouched
   (several are frozen or other tasks' records).
2. **New files beside the old ones, hw_geom re-pointed; old files kept as `superseded_by` rows.** Alternatives:
   overwrite `trigL_faces_after.json` and the 11-30 snapshot. Overwriting would change frozen/dated records that drift
   and CAD-D3's own check read; keeping them and naming the newer file disturbs least. `historical=True` in hw_geom
   loads the old files on purpose and says so on stderr.
3. **Pinned and superseded rows do not count in the exit code**; they are listed apart. Alternative: count them, which
   would make the command red forever on the frozen baseline and drift's dated references (drift compares those with
   the CAD itself).
4. **Back-fill by mtime** (present hash when the CAD was not saved since the read, else `unknown`). It is exact for
   "unchanged" and conservative otherwise; read times at the start of the day where no time is recorded.
5. **Refusal handling: move the record to `pending/` instead of committing it in `records/`.** This keeps
   `test_reference_holds_every_part_of_the_newest_read` true without editing it or loosening the guard, and keeps the
   refusal committed and visible. Closing is computed from the guard, not hand-set.
6. **Sear: whole-sear silhouette re-extracted; `sear_vs_nut_B()` (the centre plate the nut sees) stays on the TRIG-FIX
   spec and refuses** while the Sear is behind it. Slicing the centre plate by y needs a section read; the Sear is
   also under SEAR-CAD's edits today (saved 12-19 21:06), so that belongs to the follow-up after SEAR-CAD merges.
7. **The `cad_sync` read for the pending demo ran with `--no-step --no-mesh`**: nothing is written into Gabriel's CAD
   folder (the STEP export would add a file there); the mesh needs a guard PASS anyway.
8. **No mesh-set refresh here.** `cad_sync cosmetic` builds a mesh set only after a guard PASS, which needs the
   reference backlog accepted by a reviewer (the task may not accept parts). Named as the follow-up task.
9. **Handed in at this scope (Gabriel's option a, 12-19 21:50)** instead of re-extracting the remaining stale rows
   here: they depend on SEAR-CAD's still-moving parts and on a reviewer's accepts; CAD-RESYNC-1219 does them.

## Today's stale list (`python -m px2_twin.cad_stale`, 2026-12-19 21:45, exit 1)

Live rows behind the CAD (15; `unknown` = no hash was kept at the read and the CAD was saved since):

| Derived file | Read / by | Behind (CAD files) |
|---|---|---|
| data/cad_sync/reference.json | per part, CAD-SYNC .. LIMB-TWIN | 34 of 117 files (backlog below) |
| data/meshes/px2_2026-12-14 (p2_pick) | 12-14 15:50 TWIN-MESH | 38 of 111 |
| data/meshes/px2_2026-12-17 (p2_sized, front page) | 12-17 05:56 LIMB-TWIN | 15 of 117 (12-17 23:02 saves, SEAR-CAD's 12-19 parts) |
| docs/fe/inputs/SliderBody_MidPlate2_frameB.step, SliderBody_OutPlateV2_frameB.step | 12-09 FE-COCK | the plates (SEAR-CAD 12-19) |
| docs/fe/inputs/Tensioner.step | 12-04 FE-CCX | Tensioner (12-14) |
| docs/fe/inputs/TriggerLeft.step, TriggerRight.step | 12-04 FE-CCX | trigger halves (12-16) |
| docs/sear_bush/searbush_asbuilt_spec.json | 12-16 11:07 SEAR-BUSH | TriggerLeft, Sear, TriggerSpring, TriggerPlunger, SafetyStopBolt |
| data/string_spec.json | 12-10 STR-SIZE | the six string parts (12-17 04:xx) |
| docs/sear_chk/cad_profiles.json | 12-16 14:47 SEAR-CHK | Sear (12-19) |
| data/cad_snapshots/2026-12-03_CAD-D1_nut.json | 12-03 CAD-D1 | NutV2 (saved 12-03 20:25, read time that day not recorded: unknown, conservative) |
| data/cad_exports/2026-12-14_TWIN-MESH_cam | 12-14 15:50 TWIN-MESH | LeftCam, MirrorLeftCam (12-14 23:28) |
| docs/cad/CAD-STR/string_geometry.json | 12-04 CAD-STR | LoadPrimaryString_ext, LoadCableP_ext |
| data/cad_snapshots/2026-12-01_cam_grooves_hooks.json | 12-01 CAD-11 | LeftCam |

Current (5): the four CAD-STALE re-extractions and `data/limb_path`. Pinned (3): frozen baseline, drift's 11-30 pack
and 12-01 as-built. Superseded (3): CAD-D3 trigger faces, 11-30 envelope, trigfix sear/roller (newer files named).

Of the report's 4 "may be stale": plate STEPs, Tensioner STEP, latch spec and string spec are all confirmed behind
(source changed after the read). The report's "current" cam export lists as behind only because no hash was kept
and LeftCam was saved 7.6 h after the read (report: volume +0.00 %); the follow-up confirms it by one hash.

**Open pending refusal (committed):** `data/cad_sync/pending/2026-12-19_cadstale.pending.json`, from this task's
read-only `cad_sync cosmetic --no-step --no-mesh` (12-19, 177 CAD files identical before and after, rebuild OK, What's
Wrong empty). 19 parts refused:
- SEAR-CAD's 12-19 edits (Gabriel's "apply all"): Sear (42CrMo4 -> 7075-T6, 6.932 -> 2.663 g), SearSpring (+81.6 %),
  SearSpringSpacerA/B and StopDowel3x24 (moved 2.51 mm), SearNeedle (moved 0.117 mm), the six slider plates
  (bores moved or gone). Re-validation named by the registry: TRIG-CHK1 latch checks at 517 / 600 N, TRIG-HW latch twin.
- The 12-17 23:02 saves: ArmSpacer, PlateArm, PlateArm_ M, PlateMidarmV2(_M), PlateSliderV3(_M) placements moved
  0.0001-0.0003 mm, M4x14 rotation 3.2e-4: no handoff found that explains these saves; a reviewer checks them.

**Accept commands for the reviewer** (not run here; the reference is a reviewer's file), after each re-validation:
```
python -m tools.cad_sync accept Sear SearSpring SearSpringSpacerA SearSpringSpacerB StopDowel3x24 SearNeedle SliderBody_MidPlateV2 MirrorSliderBody_MidPlateV2 SliderBody_OutPlateV2 MirrorSliderBody_OutPlateV2 SliderBody_MidPlate2 --by SEAR-CAD --record data/cad_sync/pending/2026-12-19_cadstale.json
python -m tools.cad_sync accept ArmSpacer PlateArm "PlateArm_ M" PlateMidarmV2 PlateMidarmV2_M PlateSliderV3 PlateSliderV3_M M4x14 --by <task that checked the 12-17 23:02 saves> --record data/cad_sync/pending/2026-12-19_cadstale.json
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-19_cadstale.pending.json --by <task>
```

## Follow-up: CAD-RESYNC-1219 (queued by the coordinator 12-19 21:50, Gabriel option a)
Start list = the 15 stale rows of "Today's stale list" above plus the 19 parts of the open pending refusal
(`data/cad_sync/pending/2026-12-19_cadstale.pending.json`); re-run `python -m px2_twin.cad_stale` first, since
SEAR-CAD may have saved more parts by then.
**CAD-RESYNC-1219** (size M, `needs_sw`, after SEAR-CAD and CAD-STALE merge): clear the pending refusal above (TRIG-CHK1 latch
checks and the latch twin on SEAR-CAD's sear and spring, then the accepts); run `cad_sync cosmetic` to a PASS so it
builds a new mesh set for p2_sized and p2_pick (the 12-14 and 12-17 sets); re-export the four `docs/fe/inputs` STEP
copies; refresh `searbush_asbuilt_spec.json` (springs, plunger, stop bolt), `string_spec.json` and
`CAD-STR/string_geometry.json`, `sear_chk/cad_profiles.json`, and `sear_vs_nut_B`'s centre plate; one hash read
of LeftCam / NutV2 for the two rows that are `unknown` only for lack of a recorded hash. Each refresh updates its row
in `data/cad_sync/derived.json` with the hash of its own read (records now carry `cad_files.files`).

## Files
- `px2_twin/cad_stale.py`, `tests/test_cad_stale.py`, `data/cad_sync/derived.json`, `data/cad_sync/pending/`
- `tools/cad_sync.py` (`park_refusal`, `close_pending`, `pending`, `--task`, per-file hashes in records)
- `docs/trigger_hw/hw_geom.py` (loads through the manifest; `historical=True`, `ALLOW_STALE`)
- `docs/cad/CAD-STALE/`: `readback.py`, `make_derived.py`, `build_manifest.py`, the four `*_2026-12-19.json`,
  `before_after.json`
- `docs/cad/CAD_SYNC.md` (two sections), `docs/cards/CAD-STALE_outline.png`
- CAD backup zip (taken by the run before the task; nothing saved): `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-19_CAD-STALE_run2.zip`
