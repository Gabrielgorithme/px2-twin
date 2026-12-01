# Audit VIS-01 #1 — REWORK

Branch `task/VIS-01`, commit `c33ac74`, base `de17834`. Audited 2026-12-01 05:00–06:25 on WINDER by AUD-W2.
Scratch (reruns, screenshots, scripts): `C:\PX2work\run\AUD-W2.scratch\`. Nothing committed, branch untouched.
`PY` below is `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`; `S` is the scratch folder.

The viewer is real and mostly right: the geometry is the CAD, in frame B, to scale, and it regenerates bit for bit. The rework is for five things that mislead or do not hold outside the builder's own worktree (findings 1 to 5), plus six smaller ones.

## What it has to do (A.1, my words)

Show the real PX2 CAD (the STEP export) in a browser page served by the existing FastAPI app, with no file fetched from outside the PC. Every part of the assembly is listed under its CAD name and sub-assembly, in frame B millimetres, at true size and position. The user turns the model with the mouse and picks a part by clicking it; the pick is the front-most visible part. Two looks change appearance only. Overlays are registered through one mechanism, can be switched on and off, and an overlay with no data says so instead of drawing something. A timeline covers the whole cycle; at each position it shows values that a simulation computed, each with a truthful `assumed` / `simulated` / `measured` label, and says "no simulation" where there is none. No sim is shown as audited. The 2D app and the API keep their default preset, and the 3D view always says which preset it shows.

No loads or materials are sized here; the "physics" of this task is frames, units, scale and provenance.

## Assumptions: mine vs the builder's

Derived from `STEP\PX2.STEP`, `data/cad_snapshots/2026-11-29_baseline.json` and the code, before reading the report.

| Item | Mine, from primary sources | Builder | Difference |
|---|---|---|---|
| Source geometry | `PX2.STEP`, 16 574 354 bytes, sha256 `4f47468d…` (hashed from OneDrive), header 2026-11-15 | same hash in `parts.json` | none |
| Frame, x y | axle `6X25#1` centre (−69.259, 47.317) = snapshot `load_pose.axle_B` | same, the only frame check | none |
| Frame, z and other points (not checked by the builder) | axle z 23.279 = `cam.axle_z_B`; limb z centres 42.5 / 4.3 = `limb.z_centres_B`; primary string z 25.51 = `cam.primary_track_z_B`; `M6 Nut#1` at (−188.187, 27.677) = `secondary_post_B`; mirror axle at y −47.317 | not checked | none found; the one-point check is thin but the export is in B on all three axes |
| Units and scale | overall bbox x −378.23 … 0.11 mm | 378 mm | none |
| Part count | 197 STEP occurrences − 6 sub-assemblies = 191 | 191 | none |
| Return phase | no simulation of the return exists; the stow path played backwards is an assumption | report: `assumed`; viewer: 5 chips `simulated` | **finding 3** |
| −Y limb and string half | mirror of the +Y solution; the CAD itself is 0.1 mm asymmetric (limb centres y +58.96 / −59.06) | report: `assumed`; viewer: drawn under "Simulated lines and points", no mark | **finding 3** |
| A sim with no audit record | must read "not audited"; "validated" is for physical tests only | defaults to a green `validated` badge | **finding 5** |
| Where the meshes are served from | must work from a clone | served only from a git-ignored mirror that a tool has to create | **finding 1** |
| Default render run | must pass, or the reason must be shown | "timed out under load" | **finding 2**: fails at 15–66 % CPU |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **On a clone the 3D view does not load.** The viewer fetches `/meshes/` then `/web/3d/meshes/`; neither exists in the repository (`px2_twin/web/3d/meshes/` is git-ignored, `data/meshes/` is not mounted). The tests hide it: `test_served_by_existing_app` and the browser test call `mp.mirror()` first. After the merge, the 3D button in the main app shows an error until someone runs a command. Acceptance line 5 (served by the existing app) and line 1 are not met as shipped. No request to CORE to mount `data/meshes` was filed (`ops/requests/`). | `GET /web/3d/meshes/index.json` → 404, `GET /meshes/index.json` → 404; viewer `ready = "error"`, 0 tree items, text "No mesh set served. Run: python -m tools.mesh_pipeline --mirror-only" | `git clone --local C:\PX2work\wt\AUD-W2 S\fresh` at `c33ac74`, then `PY S\probe.py S\fresh S\probe_fresh fresh` → `S\probe_fresh\probe.json`, `fresh_clone_3d.png` |
| 2 | **The default render run fails at step 04, and load is not the cause.** Third failure in three attempts on the submitted code (builder 02:59 and 03:55, mine 05:02). The submitted evidence exists only with `--lite`. The report's explanation (100 % CPU) does not hold: my run failed with the CPU at 15–66 %, and the browser's GPU process used 269 s of CPU in the first 750 s. On the hardware GPU (same script, `--use-angle=d3d11`, Intel UHD 630) steps 01–07 pass but take 883 s with the CPU at 4–17 %; my harness limit stopped that run at 20 min inside steps 08–09, so no complete default run exists on either backend. A timing probe shows where the time goes: a 12-move CDP mouse drag takes 0.2 s, 6 s, 16 s or exactly 65.2 s (13 × 5.0 s) with no relation to window size or `aa`, on both backends, including in the `--lite` configuration. So `--lite` passing is not shown to be because it is lite. Either the harness stalls 5 s per input event, or the page does; nobody knows which, and the second case is what Gabriel would feel when orbiting. | Default (SwiftShader, 1600×1000, MSAA): 01 PASS 76 s, 02 PASS 604 s, 03 PASS 624 s, 04 `WebSocketTimeoutException` after 600 s; total 1232 s; CPU 15–66 % (AUD-W 4-worker study and two other pytest runs alongside). `--lite` rerun: 11/11 PASS, 131 s, same numbers as the report. | `cd S\repo` then `PY -m px2_twin.web.3d.checks.render_checks --out ..\render_default` → `S\render_default\render_checks.json`. GPU: `PY S\run_gpu.py S\repo --out S\render_gpu`. Timing: `PY S\timing.py S\repo swiftshader` and `… d3d11` → `S\timing_*.json` |
| 3 | **The Return phase is labelled `simulated`; nothing simulates it.** The adapter gives a reversed stow sample the provenance of `stow_kinematics` (weakest check level = `simulated`). The report itself lists the return as `assumed`. Same class: the mirrored −Y limb and string half and the y = 0 placement of the XZ sims are drawn by the overlay named "Simulated lines and points" with nothing that marks them as mirror or convention; the only statement is in a collapsed "Contract assumptions (5)" list. North Star §8: never present an assumption as a simulation. SUP asked for this check by name. | Return, first frame: 5 scalars, 5 chips `simulated` (progress, rear_pin_x_B −29.4 mm, rear_pin_z_B 6.000 mm, tilt −51.3°, plate_to_string_clr 15.7 mm); the readout is identical to Stow sample 360 except the phase name. Draw frame: polylines `limb_pY_0/1`, `limb_mY_0/1`, `primary_string`; labels on screen: `string_B`, `cam_axle_pY_B` only. | `PY S\probe.py S\repo S\probe_repo return` → keys `return`, `stow_last`, `draw_polylines`; `S\probe_repo\return_phase.png`. Code: `cycle.js` `stowFrame()` lines 101–104, `drawFrame()` lines 139–147 |
| 4 | **Embedded in the main app, the 3D view silently ignores the sidebar.** `view_switch.js` passes the preset only. After a knob change and "Run Twin" the same screen shows two different bows and the 3D view does not say so. The report admits it under "not done"; the screen does not. | Limb width 20 → 25, Run Twin: Key Metrics peak hook 646 N, stored 24.7 J; 3D readout beside it: hook_N 517.0 N, U 20.0 J; 3D notes: no mention of overrides | `PY S\probe.py S\repo S\probe_repo embed` → key `embed`; `S\probe_repo\embed_after_override.png` |
| 5 | **The validation badge fails open, and uses the reserved word.** `viewer.js:409`: a sim with no entry in `contract.validation` gets a green `validated` badge; `viewer.js:451`: "all sims validated"; `overlays.js:226`: the check panel shows no badge at all. Today the adapter fills every entry, so it is not reached; the merged CORE-04 contract v1.0.0 has no `validation` field (`docs/core/cycle_contract.md`), so it is reached the day the reader is switched (VIS-03's first line). And "validated" is for physical tests only (CLAUDE.md); the badge means "audited". | Remove one entry: readout goes from "Stow · stow_kinematics sample 10 … not validated" to "… validated"; check panel line "stow_kinematics 2P 0W 2F" with no badge | `PY S\probe.py S\repo S\probe_repo validated` → key `validated_fail_open`, `validated_fail_open.png` |
| 6 | **The pytest file does not see a broken orbit, a dead click-pick or dead overlay toggles.** Those three acceptance items are exercised only by `render_checks.py`, which is not in the merge gate and whose default run fails (finding 2). A broken look switch is caught. | Mutant A (`controls.enabled = false`, `pickAt` returns null, `setEnabled` returns at once): `9 passed`. Mutant B (look switch keeps the realistic material): `1 failed` (`res["pass"]`) | `S\mutA`, `S\mutB` (`grep -n MUTANT px2_twin/web/3d/*.js`); in each: `PY -m pytest -q px2_twin/web/3d/test_viewer3d.py` |
| 7 | **`test_step_structure_resolves_names` asserts constants on a file outside the repository.** It reads whatever sits at `<onedrive_px2>\STEP\PX2.STEP` and expects 92 products, 197 occurrences, header 2026-11-15. The next export to that path turns the shared suite red on that PC for every lane, and the merge gate runs the suite. It should run only when the file's sha256 equals `parts.json` `source.sha256` (skip otherwise), or compare against the manifest. | With another STEP at that path: `assert 13 == 92` | `cd S\repo`; `PY -c "import pytest; from pathlib import Path; from tools import mesh_pipeline as mp; mp.default_step_path=lambda: Path(r'C:\Users\gabri\OneDrive\PX2\STEP\Nut slider study 2.step'); pytest.main(['-q','px2_twin/web/3d/test_viewer3d.py','-k','step_structure'])"` |
| 8 | **The 50 mm scale bar is invisible in the engineering look.** The bar is drawn white (`overlays.js:136`, `0xffffff`) on the engineering background `0xf4f5f7` (`looks.js:96`). The label "50 mm" floats with no bar. The overlay is the only scale reference on screen. | line `#ffffff` on `#f4f5f7` | Open `docs/show/checks/06_scrub_draw_simulated_lines.png` (builder's own) or `S\render_gpu\04_look_engineering.png`: label at the grid edge, no bar; compare `01_part_tree_realistic.png` |
| 9 | **Two render-check criteria do not test what their step names say.** Step 09 passes only if the 2D status badge contains "FAIL" or "WARN" (`render_checks.py:308`): the check goes red the day the twin goes green. Step 11 passes if `d_mm >= 0` (`:323`), which is always true. | — | `sed -n 305,324p px2_twin/web/3d/checks/render_checks.py` |
| 10 | **`px2_twin/web/index.html` was rewritten LF → CRLF.** 9 lines added, 223 lines in the diff, in a file every web lane will touch; `.gitattributes` stores bytes as they are. New files are mixed too (`looks.js`, `view_switch.js`, `render_checks.py`, `mesh_pipeline.py` CRLF; the rest LF). The trial merge with `origin/main` (`ea44419`) is clean today. | `git diff --stat`: 223 lines; with `--ignore-cr-at-eol`: 9 | `git diff --stat de17834 HEAD -- px2_twin/web/index.html`; same with `--ignore-cr-at-eol`; `git ls-files --eol px2_twin/web tools/mesh_pipeline.py` |
| 11 | **The slider cannot reach every sample.** Step 0.0005 gives 259 positions per phase band; Return and Stow have 361 samples, Draw 292. The ◀ ▶ buttons reach all of them. Low; fix with the rest. | unreachable by dragging: 102 of 361 (Return, Stow), 33 of 292 (Draw, `cad_baseline`) | `index.html:71` (`step="0.0005"`), `cycle.js` `buildTimeline()`: band width 1/7.7 |

What I would expect back: 1 and 3–5 fixed; for 2, either a default run that passes with its elapsed time, or the measured cause of the stall and a statement of what the default run can and cannot do on this PC; 6–11 fixed or answered one by one.

## Answers to the supervisor's four points (task notes, 04:20)

1. Draft read instead of the merged contract: not a finding, as instructed. Labels: Return is shown `simulated` (finding 3). Mirror halves are not labelled at all (finding 3). Launch and After-shot show "no simulation … (BAL)", Catch shows "no simulation of the catch yet": fine.
2. Defaults: `POST /api/run {}` → `frozen_2026_11_29`; `px2_twin/api/server.py` and `app.js` are not in the diff; the 2D app opens on `frozen_2026_11_29` (`09a`, my embed probe). The 3D bar names its preset in both modes ("Sims: preset cad_baseline …" standalone, "… frozen_2026_11_29 …" embedded, plus its own selector). Fine. Related: finding 4.
3. Default render run: **FAIL at step 04**, 1232 s, CPU 15–66 %. Step 04 passes only with `--lite` on software WebGL: finding 2.
4. `requirements.extra.txt`: yes. `requirements.lock.txt` already has httpx (needed by `fastapi.testclient`). With the three extra packages made unimportable the non-browser viewer tests give 7 passed, 1 skipped (`trimesh`); with them installed the file gives 9 passed in 53 s. No pytest test imports `cascadio` or `websocket`.

## Checked and fine

- **Geometry reproduces bit for bit.** `PY -m tools.mesh_pipeline --out ..\mesh_regen` (16 s): 191 parts, 279 277 faces, frame check PASS 0.0005 mm, `px2.glb` sha256 identical to the committed one (`ec824a935ff74e17…`), all 191 manifest entries identical. Manifest bboxes match the GLB within 0.0005 mm.
- **Frame B on three axes and scale**, against five snapshot values the builder's check does not use (table above).
- **Look at the output.** Opened the builder's 12 PNGs and mine (`S\render_gpu\01…07`, 1600×1000 with MSAA on the GPU; `S\render_lite\`; `S\probe_repo\`). The model is the PX2, limbs, cams, strings, carriage and handle where they belong; the simulated limb lines of `cad_baseline` lie inside the CAD limbs in the top view; the top view is right-handed (+X up, +Y left). Selection highlights the clicked part in view, tree and info panel.
- **`--lite` reproduces:** 11/11, 131 s; camera move 1438.9 mm, click (764, 293) → `LeftCam#1`, N nut–sear 1939.9 N = run value, pose check 2.124 mm / 18.004 mm.
- **Timeline values are raw samples:** 1349 frames = 335 (latch_contact: 253 + 31 + 51) + 292 (draw_force) + 2 × 361 (stow_kinematics), as counted by the self-test; draw sample and trigger sample equal the `/api/run` values exactly; no interpolation in `frameAt()` (nearest sample).
- **No sim shown as audited** in the shipped path: 5 of 5 `not validated` (but see finding 5).
- **Offline:** no external URL in the lane's files; three.js r170 vendored with its MIT licence and a provenance note.
- **Gaming (F):** no test, threshold or tolerance outside the lane's new files is touched. The two edits to its own new checks (three.js revision test, CDP timeout, `--lite`) are in `ops/decisions/VIS.md` and accepted by SUP; no pass criterion moved.
- **Public repository:** no credential or personal data in the diff; commit identities are all `px2-winder@users.noreply.github.com`; largest file 8.1 MB.
- **Merge:** `git merge-tree --write-tree origin/main HEAD` is clean (main at `ea44419`).
- **Materials** are labelled `assumed` in the info panel; `NutV2` aluminium and `Sear` steel agree with the preset's `nut_material_name` 7075-T6 and `sear_material_name` 4140.
- **Full suite:** `PY -m pytest -q` in `S\repo` at `c33ac74`: 139 passed, 0 failed, 0 skipped, 576 s (06:10–06:20, two other lanes' pytest runs alongside). Same count as the report.

## Out of scope, no effect on the verdict

- The mesh is the 2026-11-15 STEP; the CAD changed on 2026-11-29 and 2026-11-30 (midarm, nut, plates). The bar gives the STEP date, and SUP told the lane to use this file until CAD-01 lands. VIS-02.
- The CAD-01 pack gives `NutV2` and `Sear` as 6061-T6 in the CAD (request `CORE-1796084709`, from audit CORE-01.3); the viewer's name rules follow the preset (aluminium, steel) and say `assumed`. VIS-02 takes materials from the CAD.
- In the embedded view the "After-shot" band label overflows its band at 1280 px (`09b`).
- In the top view the "+X fwd" label is clipped by the top edge of the view.
- The two preset selectors on the embedded screen (2D bar, 3D bar) can show different presets; each view stays truthful about its own.

## Not checked, and why

- **A headed browser on a real screen.** I cannot look at a screen; everything is headless Edge. Whether orbiting stalls for a user (finding 2) is therefore open. My in-page frame-time figures (3–9 ms) relied on `gl.finish()` and gave the same value on SwiftShader and on the GPU, so I do not trust them and do not report them as render times.
- **The cause of the 5 s stalls.** Measured, not explained. That is the lane's work.
- **Steps 08–11 at full size:** no default run reached them on either backend.
- **The MSI.** Nothing was run there; point 4 above is answered from the lock file and from a run with the packages blocked, not from a second PC.
- **Geometry beyond bounding boxes.** No comparison of the tessellation with the B-rep; the 0.05 mm chordal tolerance is taken as stated. Six reference dimensions and 191 bboxes only.
- **Material class per part** against the CAD: the STEP carries none; the labels say `assumed`.
- **The vendored three.js files against the npm tarball hash:** no download made.
- **Pan, zoom, tree checkboxes and filter, "Fit selection", Play, ◀ ▶:** read in the code, not driven.
- **The full suite after merging current main:** only the trial merge was done.
