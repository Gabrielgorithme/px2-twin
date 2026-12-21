# CAD toolbox: how a CAD task uses SolidWorks (Run 2, from CAD-TOOLS 2026-12-03)

The helpers live in GG-SolidWorks-MCP `sw2025/cad_tools.py` (branch `cad-toolbox`, commit `b2b4a00`, local only). `sw_helpers.py` loads them, so every name below can be called directly inside `sw_run_script`, like `sketch_define`.
- Units: metres and radians in; keys ending `_mm`, `_mm3`, `_g` or `_deg` say otherwise.
- Self-test, on copies only: `exec(open(r"C:\Users\gabri\Documents\GitHub\GG-SolidWorks-MCP\sw2025\tests\cad_tools_selftest.py", encoding="utf8").read())`. It needs about 10 min (several `sw_job_result` calls) and passed 26/26 on 12-03.
- Each helper writes one line per call to `%LOCALAPPDATA%\GG-SolidWorks-MCP\toolbox_calls.jsonl`. `tools/sw/cad_log_review.py` measures the builder transcripts.

**Since the 12-21 audit (GG-SolidWorks-MCP `main`, its `sw2025/README.md` is the reference; read it before your first script):**
- Every tool returns compact JSON: `ok`, `state` (`done`, `running` with `job_id`: call `sw_job_result(job_id)` once, `queued`), `stdout`, `data` (your script's `result` variable), and on a failure `error.kind` with a `hint` (and the installed `signature` on a type mismatch). Read `error.hint` before retrying; never resend a near-copy of a failed script. `raw=True` gives the old text.
- `sw_run_script(path=...)` runs a `.py` file; `sw_tree(detail="summary")`; `sw_ping` says what to do next (`next`).
- Use the toolbox instead of hand-written API code: `comp` (exact component lookup), `dim` / `set_dim`, `mass`, `bodies`, `interference`, `clearance(s)`, `sweep` (pose or dimension sweep, restored and verified), `reload`, `rename`, `dialogs()` (real modal dialogs only; balloon tips no longer count). `FeatureByName` on a document: use `feature(doc, name)`.
- SolidWorks gone (`error.kind` `sw_gone`, or `sw_ping` `next: sw_not_running`): stop with needs_human, do not start a copy; `run2/coord/sw_watchdog.py` restarts a crashed one.
- A read-only task (`needs_sw: read`) gets `read_only` / `read_only_server` refusals for saves and edits: that is the lane, not a bug.

## The standard recipe for a CAD task
```python
# 0. before anything: SolidWorks answers, no dialog waiting, few windows open
print(dialogs(), open_windows())          # dialogs() must be [] ; keep windows <= 5
# 1. backup: already made. The orchestrator zips the CAD before it starts a needs_sw task (one zip per CAD state,
#    run2/coord/cad_backup.py) and gives its path as CAD_BACKUP in your prompt: put that path in your result block.
#    Do not zip again. Only a task run by hand with no CAD_BACKUP path makes its own, never over an existing zip:
#    print(backup_zip(CAD_FOLDER, CAD_FOLDER + r"\_backups\PX2_backup_<date>_<TASK>_hand.zip"))
# 2. before the edit, per part you will touch (keep them in `state`)
d = open_doc(path)                        # or: with opened(path) as d:
state["inv0"] = inventory(d)              # features, fillet edge counts, radii, volume
state["fr0"]  = fillet_record(d)          # if the edit touches a sketch under fillets/chamfers
state["pos0"] = snapshot_all(asm)         # assembly: positions in every configuration
# 3. the edit, always inside quiet()  (no What's Wrong / Modify window)
with quiet():
    ...  # sketch_define, dimension edits, feature edits
# 4. repair and check
print(fillet_reapply(d, state["fr0"]))    # if fillets/chamfers lost edges
print(part_check(d))                      # clean, volume, mass, material, under-defined sketches
print(inventory_diff(state["inv0"], inventory(d)))   # every line must be intended
print(flat_mill_check(d, "all"))          # plates and Gabriel's aluminium parts
print(save_verified(d))                   # after each feature (memory is short)
print(nothing_moved(state["pos0"], snapshot_all(asm)), asm_check(asm))
# 5. close what you opened; export after the LAST save
print(export_step(d, r"...\STEP\Part.step"))
close_doc(d)
```
Rules this recipe enforces:
- **At most about 5 document windows** (Gabriel, 12-03: SolidWorks has about 8 GB working set and 4.6 GB free). Use `with opened(path) as d:` to work on one copy, scan it and close it before opening the next.
- Never close a live PX2 document that has unsaved changes you did not make.
- **Run every edit inside `quiet()`.** Each toolbox helper already does.

## Helpers

### Session
| Helper | Example | Pitfalls |
|---|---|---|
| `open_doc(path, readonly=False)` | `d = open_doc(r"C:\PX2work\cad_scratch\scr_Tensioner.SLDPRT")` | Returns the open document if already open. Raises with the decoded `swFileLoadError_e`. **65536 `swFileWithSameTitleAlreadyOpen`:** SolidWorks can't open two files with the same name: copy under a new name (`copy_to_scratch`) |
| `opened(path, keep=False)` | `with opened(p) as d: print(part_check(d))` | Closes on exit **and discards unsaved changes** (prints a warning): call `save_verified(d)` inside if they matter. Warns above 5 windows |
| `open_windows()` | `print(open_windows())` | `docs()` also lists every component the open assembly loads (≈100 for PX2). This lists only windows |
| `activate(doc or title or path)` | `d = activate("PX2")` | `ActivateDoc3` returns a tuple, not a document: this returns the `IModelDoc2` |
| `close_doc(d, only_if_clean=True)` | `close_doc(d)` | Refuses (returns False) when the document has unsaved changes |
| `feature(d, name)`, `ftype(f)` | `f = feature(d, "Fillet4"); print(ftype(f))` | Works on parts **and** assemblies (`FeatureByName` doesn't exist on `IModelDoc2`). Also finds sub-features |
| `quiet()` | `with quiet(): d.ForceRebuild3(False)` | Turns off `swShowErrorsEveryRebuild` (77) and `swInputDimValOnCreate` (10), then restores them. Raises up front if a dialog is already open |
| `dialogs()` | `print(dialogs())` | Visible windows of the SolidWorks process other than the frame: `[(hwnd, class, title)]`. **Non-empty: stop and report.** Don't click blindly |
| `rebuild(d)` | `print(rebuild(d))` | Force-rebuilds inside `quiet()` and returns `whats_wrong(d)` |
| `dim_input_off()` | `with dim_input_off(): ...AddDimension2(...)` | `quiet()` already includes it |
| `copy_to_scratch(paths, dest, prefix="scr_")` | `copy_to_scratch([live], r"C:\PX2work\cad_scratch")` | Copies are renamed (same-title rule) and made writable. Mirror / derived copies still reference the live parent |
| `backup_zip(src, zip)` | see recipe (hand-run tasks only: the orchestrator already zipped a run task's CAD) | Skips `~$` lock files (two audits flagged them) and **refuses to overwrite** (CAD-A2 overwrote its zip twice). Use `_roundN` names |
| `save_verified(d)` | `print(save_verified(d))` | Checks the file's mtime changed and that nothing is left dirty |
| `timed_log(label)` | `with timed_log("cut slot"): ...` | Prints and logs the block's duration |

### Checks
| Helper | Example | Pitfalls |
|---|---|---|
| `part_check(d, rebuild=True, sketches=True)` | `print(part_check(d))` | Returns `clean`, What's Wrong, feature errors, `volume_mm3`, `mass_g`, material, bodies, under-defined sketches and dirty. **`rebuild=True` marks the document dirty:** on live PX2 documents you are only reading, pass `rebuild=False`. Mass comes from `CreateMassProperty2`, because `CreateMassProperty` reported density 1.0 on the Tensioner copy (mass = volume) |
| `asm_check(asm, configs=None)` | `print(asm_check(active_doc()))` | Switches through every configuration and restores the active one. Returns What's Wrong, mate errors, suppressed mates and positions. **Not exercised by the self-test** (no scratch assembly yet). Switching configurations rebuilds: do it on the task's own assembly, not on a read-only pass |
| `snapshot_all(asm)` / `nothing_moved(a, b, tol=1e-7)` | `nothing_moved(state["pos0"], snapshot_all())` | `{}` means nothing moved in any configuration. Untested like `asm_check` |

### Inventory and fillets that survive an edit
| Helper | Example | Pitfalls |
|---|---|---|
| `inventory(d)` | `inv = inventory(d)` | Per fillet / chamfer: radius, edge count, suppressed, error. Per body: face-type counts and concave / convex radii. About 13 s on a 100-face part |
| `inventory_diff(before, after)` | `print(inventory_diff(inv0, inventory(d)))` | Lists every fillet or chamfer that disappeared, is suppressed, is in error or has fewer edges, and every face type or radius whose count dropped. **Every line must be explained in the change log.** Face-count drops can be benign (a merged B-spline face): read them, don't hide them |
| `fillet_record(d)` | `rec = fillet_record(d)` | Records each fillet and chamfer edge by **role**: the features that made the two adjacent faces, their surface types, and the curve kind and direction. Also records its position, and whether the feature took every edge of that role. About 55 s on the Tensioner (12 features, 269 edges). Variable-radius and face fillets are recorded by type only |
| `fillet_reapply(d, rec, max_dist_mm=5, dry_run=False)` | `print(fillet_reapply(d, rec))` | After a sketch or profile edit, puts edges back by role, then by nearest position (never by stale IDs). If SolidWorks refuses the whole set, it adds edges one at a time and lists `refused_edges` (status `partly repaired` / `modify failed`). A second pass retries dependants. About 100 s on the Tensioner. **Always follow it with `inventory_diff` and `part_check`.** If a role's feature was deleted and re-created under a new name, the role no longer matches: re-create that fillet by hand |

### Manufacturability
| Helper | Example | Pitfalls |
|---|---|---|
| `flat_mill_check(d, tool_axis=None or (x,y,z) or "all", r_min_mm=1.1, r_strict_mm=0.6)` | `print(flat_mill_check(d, "all"))` | Part milled lying flat. **FAIL:** sharp internal corner along the tool; internal corner < R0.6; concave round **not along the tool** that isn't a full hole (a "circle between two walls", e.g. a U-slot bottom). **WARN:** corner < R1.1. **INFO:** cross holes, concave tori (groove corners). The default axis is the plate normal with the largest area; `"all"` tries x, y, z and gives `best_axis`. Built for plates and Gabriel's aluminium parts. On turned, wire-EDM or bought parts read it as a list, not a verdict (DESIGN_LOCK section 6). **Blind spots:** convex rounds that don't run along the tool are not flagged, though they need 3D contouring (e.g. LimbClamp's rounded end-cap top). Reach, blind or through, is not checked. Compare `"all"` against the backup before blaming an edit for a FAIL |

### Geometry and output
| Helper | Example | Pitfalls |
|---|---|---|
| `find_faces(d, type="cylinder", radius_mm=1.49, normal=None, feature_name=None, near=None)` | `find_faces(d, type="plane", normal=(0,0,1))` | Returns `[(IFace2, face_info)]`. `face_info` gives the type, the feature that made the face, area, axis, radius, `concave` and `full` |
| `find_edges(d, kind="line", along="z", radius_mm=None, feature_name=None, near=(x,y,z))` | `find_edges(d, kind="circle", radius_mm=5.0)` | Returns `[(IEdge, edge_info)]`. `near` sorts by distance (metres) |
| `export_step(d, path)` | `export_step(d, r"...\STEP\NutV2.step")` | Saves an AP214 copy; the document keeps its path. **Export after the last save** (CAD-D1's STEP was older than the part) |

## API dead ends (measured in the 9 CAD tasks: 62 script errors, 61 signature look-ups)
- **`IModelDoc2.FeatureByName` does not exist** (6 tasks). It lives on `IPartDoc` / `IAssemblyDoc`: use `feature(d, name)`.
- **Uncast objects.** `f.GetTypeName2()` fails with `'str' object is not callable` (5 tasks), and `f.GetNextFeature()` with `Member not found` (4 tasks). Cast every object first (`cast(x, "IFeature")`), or use `features(d)` / `ftype(f)`.
- **`ActivateDoc3` returns a tuple** (`cast(...)` on it fails): use `activate()`.
- **`ISelectionManager` does not exist:** the interface is `ISelectionMgr`.
- **`IModelDocExtension.ReloadOrReplace(False, path, True)`** gives a type mismatch (3 tasks). Close and reopen with `open_doc` instead.
- **`math` / `os` not imported** in a script (5 errors in CAD-A2): they are now in the script namespace.
- **`ISurface.EvaluateAtPoint`** returns `[nx, ny, nz, du(3), dv(3), ...]`: the normal comes first, not the point.
- **`IFace2.FaceInSurfaceSense()`** behaves the opposite of the API help on this install (False means "same as the surface normal" for planes and cylinders). The toolbox calibrates it per body on a bounding-box face. Don't hand-code the sign.
- **`IMassProperty` (`CreateMassProperty`)** gave density 1.0 on the Tensioner copy: use `CreateMassProperty2`, or `part_check`.
- **Suppressing a parent suppresses its children; `SetSuppression2(1, …)` brings back only the parent.** This is how CAD-A lost the cam's groove fillets: a "measure a feature's volume by suppressing it" probe. Use action 2 (`swUnSuppressDependent`), or don't probe by suppression. Run `inventory_diff` before saving.
- **"What's Wrong" windows** open when a rebuild with errors happens while `swShowErrorsEveryRebuild` is on. That includes rebuilds triggered by `ModifyDefinition`, `ReleaseSelectionAccess` and `SetSuppression2` on a part with errors, not only `ForceRebuild3`. They stack (two were open on 12-03 and Gabriel closed them by hand). Work inside `quiet()`, read errors with `whats_wrong()`, and check `dialogs()` before and after.
- **The "Modify" dimension box** opens on every `AddDimension2` while `swInputDimValOnCreate` is on (handled by hand in 26 scripts, 6 tasks): `quiet()` / `dim_input_off()`.
- **A fillet's `data.Edges`** contains `None` for references lost in an edit: filter them out (the toolbox does).
- **A failed dimension change can leave errors after the value is reverted.** Edge-offset relations re-bind to other geometry: seen on the Tensioner copy, where Ø15 → Ø17 → Ø15 left 8 errors. Test a risky dimension on a copy first.
- **A sketch redraw changes face IDs, and every fillet on those faces loses its edges** (`Fillet11`, `Fillet25` in the self-test): record with `fillet_record` before, run `fillet_reapply` after.

## Proposed DESIGN_LOCK section 6 paragraph (the coordinator applies it)
> **CAD toolbox (CAD-TOOLS, 12-03).** Every CAD task follows the recipe in `docs/cad/toolbox/CAD_TOOLBOX.md`:
> - check `dialogs()` and `open_windows()` first and keep at most about 5 document windows open (`with opened(path) as d:`);
> - make the backup with `backup_zip`, then take `inventory`, plus `fillet_record` when a sketch under fillets or chamfers changes, and `snapshot_all` for assemblies, before the first edit;
> - edit inside `quiet()`;
> - after the edit run `fillet_reapply` where needed, `part_check`, `inventory_diff` against the before-inventory, and `flat_mill_check(d, "all")` on plates and Gabriel's aluminium parts; then `save_verified`, and export STEP after the last save.
>
> Every line `inventory_diff` prints, and every FAIL of the best set-up, is either fixed or explained in the change log. The CAD auditor re-runs `inventory_diff` against the backup and `flat_mill_check` on each edited part. Never measure a feature by suppressing it.
