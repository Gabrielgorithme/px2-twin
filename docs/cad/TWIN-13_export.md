# How to export the CAD for the 3D twin (TWIN-13)

Repeat this after any CAD change, and after CAD-Z for the final pack. The SolidWorks part is read-only and
takes about 5 minutes. The rest runs without SolidWorks. First run: 2026-12-04, mesh set `px2_2026-12-04`
(`docs/handoffs/TWIN-13.md`).

Below, `<date>` is the export date (`yyyy-mm-dd`), `PY` is `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`,
`OD` is `C:\Users\gabri\OneDrive\PX2`, and everything runs from the repository root. The SolidWorks snippets are for
`sw_run_script` (GG-SolidWorks-MCP, `sw_helpers` loaded). By hand, the same steps are menu clicks.

## 1. Record the CAD files before you start (Git Bash)

```bash
find "$OD/Assemblies" "$OD/Components" "$OD/Fasteners" "$OD/Bearings" -type f -iname "*.SLD*" ! -name '~$*' \
  -printf '%p\t%s\t%TY-%Tm-%Td %TH:%TM:%.10TS\n' | sort > scratch/sw_files_before.tsv
```

## 2. SolidWorks: open from disk, Load, rebuild, export a copy

Close every document **without saving** first. A session that has been editing exports its unsaved state,
not the files. `CloseAllDocuments(True)` discards. If Gabriel has unsaved work open, ask him first.

```python
swApp.CloseAllDocuments(True)
d, err, warn = swApp.OpenDoc6(r"C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM", 2, 1, "Load", 0, 0)
doc = active_doc()
cm = cast(doc.ConfigurationManager, "IConfigurationManager")
print(cast(cm.ActiveConfiguration, "IConfiguration").Name)   # must be Load
print(doc.EditRebuild3(), whats_wrong(doc), dialogs())       # EditRebuild3, never ForceRebuild3 (it moves mechanisms)
```

- **Rebuild errors.** Compare `whats_wrong` with the list known at the last export (below). A new error means
  the CAD is broken: stop and report it, and don't export. Known on 2026-12-04, all predating TWIN-13 (CAD-A2,
  CAD-D1, CAD-FIX): `LoadPrimaryString^PX2-1` is an **error** (its sweep references dangle, so the body is missing
  from the STEP). `LoadSecondaryString^PX2-1` and `MirrorA. Cam-3` are **warnings**. CAD-A3 redraws the strings and
  should clear them. The twin draws the strings as tubes from the sims anyway.
- **Export** a dated copy (AP214). Never overwrite an older `STEP\PX2*.STEP`. If the name is taken, add
  `_b`, `_c`.

```python
import os
p = r"C:\Users\gabri\OneDrive\PX2\STEP\PX2_<date>.STEP"
assert not os.path.exists(p)
print(export_step(doc, p))            # SaveAs3 with swSaveAsOptions_Copy: the document keeps its path
```

By hand: File > Save As > STEP AP214 (*.step), name `PX2_<date>.STEP`, then **close without saving**.

## 3. SolidWorks: measure the frame reference (and the cam if it changed)

The pipeline's frame check compares the mesh's cam-axle dowel with a reference measured in SolidWorks, not
in the mesh. Still in Load:

```python
for c in find_components("6X25"):
    print(c.Name2, cylinders(c))      # origin (m) and axis of the r 3.0 cylinder
```

Write `data/cad_snapshots/<date>_<task>_export.json` like `2026-12-04_TWIN-13_export.json`:
`load_pose.axle_B` = the `A. Cam-1/6X25-1` axis x, y in mm. If the axle has not moved since the last export
(same numbers to 0.001 mm), reuse the last file.

**If the cam part changed** (holes moved, added or removed), export its faces for the part map's cam fit. Open
`Components\LeftCam.SLDPRT` read-only (`OpenDoc6(path, 1, 3, "", 0, 0)`), list every face (area, box, cylinder
origin/axis/radius, plane normal/point, mm, part frame) and write
`data/cad_exports/<date>_<task>_raw/<task>_cams_allfaces.json` in the format of
`2026-12-04_TWIN-13_raw/twin13_cams_allfaces.json` (the snippet that made it is in `docs/handoffs/TWIN-13.md`,
section 3). Check the volume against the last CAD change log (6170.655 mm³ on 2026-12-04).

Then `swApp.CloseAllDocuments(True)` (no save), and check that no CAD file changed:

```bash
find ... > scratch/sw_files_after.tsv      # same command as step 1
diff scratch/sw_files_before.tsv scratch/sw_files_after.tsv && echo IDENTICAL
```

The folders' own timestamps do change: SolidWorks creates and deletes its `~$` lock files on open and close.
The file list (size and modification time of every SLDPRT / SLDASM) is the check.

## 4. Mesh set (no SolidWorks)

```bash
PY -m tools.mesh_pipeline --step "$OD/STEP/PX2_<date>.STEP" --id px2_<date> \
   --snapshot data/cad_snapshots/<date>_<task>_export.json --build p2_pick
```

- `frame check: PASS` is required (tolerance 0.05 mm). A FAIL by tens of mm usually means the reference is
  stale (the axle moved: step 3). A FAIL by about 5 mm in x means the export is in the Preload configuration.
- `--build p2_pick` keeps the index's `default` (the preset view's mesh, `px2_2026-11-15` for `cad_baseline`) and
  maps the build to the new set in `px2_twin/web/3d/meshes/index.json` (`"builds": {"p2_pick": ...}`).
  `?build=p2_pick` loads it. Older sets stay selectable with `?mesh=<id>`.
- `material class unassigned: [...]`: add the new part names to `MATERIAL_RULES` in `tools/mesh_pipeline.py`
  (material from the CAD change log), rerun, and check that the older sets' classes do not change.
- `PY -m tools.mesh_pipeline --check-mirror` must print `in sync`.

## 5. Part map (no SolidWorks)

```bash
PY -m tools.twin_partmap --mesh px2_<date> --build p2_pick \
   --cam-faces data/cad_exports/<date>_<task>_raw/<task>_cams_allfaces.json
```

- `unassigned` must be 0. A new or renamed CAD part goes in `NAME_TABLE` (`tools/twin_partmap.py`): its group
  (which contract part it rides with) from the CAD change logs. Rows for old names stay, so older exports map the
  same.
- Every rigid part `animated True` with residual ≤ 0.5 mm; otherwise the tool ends with an error and writes no map.
  A part may stand still only with `--allow-still <part> "<reason>"`, also named in the handoff. `--cam-faces` can be
  left out while the cam's holes are those of its current export (the tool's default with `--build`). Never raise the tolerance. On 2026-12-04 only the trigger is static: the build's trigger outline
  (TRIG-FIX profile) and the drawn halves differ by up to 1.6 mm at the finger and rear. They agree to 0.48 mm at
  the release block.
- Adding table rows changes the `name_table` field recorded in the older maps: regenerate them
  (`PY -m tools.twin_partmap --mesh px2_2026-11-15`) and check that nothing but `name_table` changed
  (`git diff`). Then `--check` on each map, with the `--build` / `--cam-faces` it was made with.

## 6. Viewer check

`PY -m uvicorn px2_twin.api.server:app`, then open `/web/3d/index.html?build=p2_pick`.

- The mesh badge reads `geometry: CAD of <date> (mesh set px2_<date>) · matches this build (preset build:p2_pick)`.
- Notes, "pose": the simulated full-draw cam axle against the CAD axle must be ≤ 1.0 mm.
- Headless: `?build=p2_pick&selftest=anim` writes `mesh_id`, `pose_check` and the badge into `<pre id="selftest">`.

## 7. Tests and commit

```bash
PY -m pytest tests/test_line_endings.py tests/test_twin_partmap.py tests/test_drift.py px2_twin/web/3d -q
```

Every new file in `data/cad_snapshots/` and every new entry of `data/cad_exports/` needs a line in
`data/cad_snapshots/classification.json` ("snapshots" / "exports") saying what drift does with it, otherwise
`tools/drift.py` exits 3 and `tests/test_drift.py` fails at merge. For a re-export: add
`<date>_<TASK>_export.json` and `<date>_<TASK>_raw` with "drift reads nothing from it".

Commit `data/meshes/px2_<date>/`, its served copy `px2_twin/web/3d/meshes/px2_<date>/`, the index, the part
map(s), the snapshot and the cam-face export. Every file must be under 50 MB: `px2.glb` is about 8 MB at the
default tessellation, 0.05 mm. The STEP stays in OneDrive (`STEP\`), not in git.
