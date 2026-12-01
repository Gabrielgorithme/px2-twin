# VIS-01 3D viewer skeleton
Branch `task/VIS-01`, 24 commits ahead of origin/main (merged at `37d0406`), 2026-12-01. PC Winder. Third pass: SUP sent the audited branch (audit #2 PASS, `ops/audits/VIS-01.2.md`) back at 09:46 because the tests failed on main after the merge. Audit #1's answer is below. The audit #2 report is in `ops/reports/_archive/VIS-01_v2_2026-12-01.md`, the first report in `ops/reports/_archive/VIS-01_v1_2026-12-01.md`.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`; `S` = `C:\PX2work\run\VIS.scratch` (probes, logs, mutants; not committed).

## Result

## Rework 09:46 (tests fail on main after merge, `networkx`)

| Item | Value | Label |
|---|---|---|
| Cause | `ModuleNotFoundError: networkx`, raised inside trimesh. It comes from `px2_twin/sims/string_opt/test_track.py` (STR-02): `trimesh.Trimesh.section()` needs networkx. It is not VIS code. VIS's own trimesh test loads the GLB scene, and that still works with networkx blocked (`sys.modules['networkx']=None`: 191 geometry nodes). SUP's note on CORE-19 says the same: the MSI venv lacked networkx. | measured |
| Fix | merged origin/main (`37d0406`). The one conflict was `ops/run/requirements.extra.txt` (add/add); it now holds the union: `cascadio==0.1.1`, `networkx` (main's line, unpinned as SUP wrote it), `trimesh==5.2.2`, `websocket-client==1.9.2`. No code or test changed. | — |
| Full suite after the merge | `PY -m pytest -q`: 379 tests, 379 passed, 0 skipped, 0 failed, exit 0, 22 min 45 s (12:16:40 to 12:39:25). The trimesh tests and `test_track` ran because networkx 3.7 and trimesh 5.2.2 are in the Winder venv. Log: `Sull_suite_merge3.txt`. The pyproject `addopts=-q` plus `-q` means pytest prints no summary line, so the counts are taken from the progress dots and the exit code. | — |
| Render run | not rerun: no file under `px2_twin/web/`, `tools/` or `data/meshes/` changed since `50f1519` (audit #2 reran it: 14/14, 274.8 s). | — |


The 3D view of the first submission, with the eleven audit findings answered. Headline numbers:

| Item | Value | Label |
|---|---|---|
| Default render run (1600×1000, MSAA, software WebGL) | 14/14 steps PASS, 301.2 s, CPU 17 % at start and end; three earlier runs today on the same criteria, all 14/14: 342.2 s (42 → 23 %), 341.4 s (19 → 8 %), 320.5 s (37 → 24 %) | measured on Winder |
| Cause of the earlier "timeouts" | the viewer's tab was in the background: headless Edge opened tabs of its own 10 to 25 s after start; hidden page, 0 frames, 5.0 s per mouse move | measured |
| Fresh clone | 3D view loads: `/web/3d/meshes/…/px2.glb` 200, sha256 `ec824a935ff74e17…` = `data/meshes` | measured |
| Viewer tests | 14 passed (was 9); the three audit mutants (dead orbit, dead pick, dead toggles) each fail | — |
| Full suite | `PY -m pytest -q` after merging origin/main: 293 passed, 0 failed, 0 skipped, exit 0, 30 min (07:53 to 08:24, two to four other pytest runs on Winder, CPU 8 to 37 %) | — |
| Geometry, parts, frame check, materials | unchanged: 191 parts, frame check 0.000 mm, 6 material classes | from CAD / `assumed` |
| Timeline | 9 phases, 1351 frames (main's latch_contact now gives 337 frames: 253 + 33 + 51), every one a raw sim sample | `assumed` per sim, Return all `assumed` |

Answers to the audit, one by one:

| # | Finding | Answer |
|---|---|---|
| 1 | No meshes on a clone | Fixed. The served copy `px2_twin/web/3d/meshes/` is committed (it was git-ignored); git stores the identical 8.1 MB once. Tests no longer call `mirror()`; `test_served_mesh_copy_is_tracked_and_identical` fails if the copy is untracked, ignored or differs from `data/meshes`; `python -m tools.mesh_pipeline --check-mirror` does the same from the shell. Request `CORE-1796106214` asks CORE to mount `data/meshes` at `/meshes` (the viewer looks there first); then the copy goes to `_archive`. |
| 2 | Default render run fails at step 04; load is not the cause | Cause measured, fixed in the harness, default run passes. See "The stall" below. |
| 3 | Return labelled `simulated`; mirror halves unmarked | Fixed. Return: every value chip `assumed`, badge `ASSUMED · not simulated` in the readout, band drawn dashed amber with "361 assumed". −Y limbs and −Y string half: dashed, each labelled `mirror of +Y (symmetry assumed)` + `assumed` chip. XZ results at y = 0: point labels `· y = 0 assumed`. A line "Drawn by assumption: …" sits under the readout for every frame that has such items. `12a_…png`, `12b_…png`. |
| 4 | Embedded view ignores the sidebar | Fixed. `app.js` publishes the run it shows (`window.PX2_APP.lastRun`, event `px2:run`); `view_switch.js` passes preset and overrides to the 3D view and reloads it when "Run Twin" is pressed while it is open. The 3D bar says `preset frozen_2026_11_29 + 1 override` and the Notes list them. Limb width 20 → 25: 2D peak hook 646 N, 3D 646 N (step 13, `13_…png`). In embedded mode the 3D bar's own preset selector is hidden: one selector, the main one. |
| 5 | Badge fails open and says "validated" | Fixed. One reader, `auditState()` in `cycle.js`: no registry, no entry, or anything but `audited === true` → `not audited · not validated` (red). An audited sim → `audited · not validated` (grey). No green badge, no "validated" said of a sim anywhere; the check panel uses the same function. Tested with a missing registry, a missing entry and a truthy non-boolean. |
| 6 | pytest blind to orbit, pick, toggles | Fixed. The in-page self-test now drives the page's own listeners with pointer, click and key events (12-move drag on the canvas, click on a pixel of `LeftCam#1`, look buttons, overlay checkboxes, slider input and arrow key) and pytest asserts each. Mutants in `S\mutA1..3`: orbit `assert (0 > 50)`, pick `assert None == 'LeftCam#1'`, toggles `assert (False is False and False is True)`. |
| 7 | STEP test asserts constants on an outside file | Fixed. It runs only if the file's sha256 equals `parts.json` `source.sha256`, skips otherwise, and compares with the manifest. |
| 8 | Scale bar invisible in the engineering look | Fixed. Bar and end ticks: white on the dark look, `#111827` on the light one. Contrast ratio against the background 17.81 and 16.26 (self-test requires ≥ 3). `04_look_engineering.png`. |
| 9 | Steps 09 and 11 do not test their names | Fixed, both tightened. 09: the 2D run has finished (badge is `n FAIL, m WARN` in either order, any counts) and both 2D canvases are painted (25 and 51 distinct colours sampled, ≥ 4 required). 11: the page's distance equals a recomputation in Python from `/api/run` and `parts.json` within 1e-6 mm (2.124 and 18.004 mm), the Notes show it, the warning is on exactly when d > 1.0 mm, and the bar names the preset. |
| 10 | CRLF in `index.html` and mixed endings | Fixed. `index.html` diff against main is 9 lines; all text files of the lane are LF; `test_lane_text_files_have_lf_endings`. Not converted: the two generated JSON files of the mesh set (written CRLF by the pipeline on Windows, byte-identical in both places). |
| 11 | Slider cannot reach every sample | Fixed. Slider step `any`; each sample owns an equal slot of its band (`frameAt` = floor, `uOfFrame` = slot centre); arrow keys move one sample. Self-test: 0 of 1351 unreachable. With the first mapping two samples at band edges were lost to the slider's 15-digit rounding; that is why the slots. |

### The stall (finding 2)

Measured with `S\stall_probe.py`, `S\vis_fix.py`, `S\targets.py` (per-event wall time of `Input.dispatchMouseEvent`, in-page heartbeat, frame count, `document.visibilityState`, list of the browser's tabs):

| Case | 12-move drag | Per move | Frames during drag | Page |
|---|---|---|---|---|
| GPU (d3d11), 1600×1000 MSAA | 0.2 s | 0.02 s | 18 | visible |
| software, 1280×800 no MSAA | 3.6 s | 0.31 s | 21 | visible |
| software, 1600×1000 MSAA (default) | 18.0 s | 1.3 s | 30 | visible |
| any backend, tab in background | 65.2 s | 5.01–5.03 s | 0 | hidden |

- In the hidden case the page's main thread is idle (timers throttled to one tick per 32–45 s, no frame), and the mouse move is delivered to the page 5.02 s after it was sent. The page does not stall; the browser holds the event until a frame that never comes, then flushes it after 5 s.
- Why hidden: a headless Edge with a new profile signs in with the Windows account. 25 s after start the tab list holds `edge://sync-confirmation-dialog/` next to ours, later also the sign-in page of an extension synced from the account. Our tab is then the background tab. `S\rc_gpu.log` is a run caught in that state (step 02 took 7 min).
- With `--disable-sync --disable-extensions --disable-features=msImplicitSignin` the browser keeps its one tab: 100 s in the probe, and `tabs: 1`, `page: visible` at all 14 steps of four full runs of 301 to 342 s. Both harnesses now start the browser that way. `render_checks.py` also turns on CDP focus emulation (it brought a hidden page back to visible in 1.5 s, drag 0.04 s) and records `page` and `tabs` at every step; a step on a hidden page fails.
- So `--lite` passed earlier because it was quicker than the extra tab, not because it was lite, and "under load" was wrong. The default run needs no `--lite`: 14/14 in 301 to 342 s. About 200 s of that is waiting for first-time sim runs (steps 01, 09 and 13: 65 + 74 + 64 s in the run of record; a cold `POST /api/run` takes 53 s, latch_contact 49 s of it) and about 14 s is the software-rendered drag.
- What this says about a real user: nothing new. A visible window on a GPU takes 0.02 s per mouse move. A headed browser is still unverified (I cannot look at a screen).

Noticed and fixed besides:
- Embedded 3D view left the bottom 165 px of a 1000 px window blank (the workspace fell into an `auto` grid row when the 2D cycle bar was hidden). `body > .workspace { grid-row: 3; }`; `13_…png`, `09b_…png`.
- Rendering is now at most once per animation frame (it was once per pointer move).
- The Return band is marked on the timeline itself, not only in the readout.
- Request `VIS-1796101193` from CORE (limits become sub-objects): the web panels read only `limits.w300_static_limit_MPa` (`panels/beam_y.js:7`) and each check row's own `limit`; none of the four new sub-objects is printed. Nothing to change; the three new `core_targets` rows will appear in the 3D check panel through the existing code.

## Acceptance

| Line | Verdict | Number | Command / evidence |
|---|---|---|---|
| loads a part tree, orbits, selects parts | PASS | tree 191 = manifest 191; CDP drag moved the camera 1274.8 mm at constant radius 746.0 mm; click at (956, 347) px selected `LeftCam#1` in view, info panel and tree. On a fresh clone: same, no command run first | `PY -m px2_twin.web.3d.checks.render_checks` steps 01–03; `PY -m pytest -q px2_twin/web/3d/test_viewer3d.py`; clone: `git clone --local . S\fresh_clone`, same pytest there → 14 passed |
| look switch: realistic / engineering | PASS | `MeshStandardMaterial` ↔ `MeshLambertMaterial` + edges on 191 parts, by button click; scale bar contrast 17.81 / 16.26 | steps 04, 04b, 10; `04_look_engineering.png` |
| overlay toggle framework | PASS | 7 overlays; checkbox click shows and hides `simlines` (8 objects) and the provenance chips; stress greyed with its reason | steps 05, 07, 10; `07_overlays_toggled_off.png` |
| timeline scrubber reading the cycle contract draft | PASS | band click → trigger_pull sample 253, N nut–sear 1938.1 N = run value; slider drag in Draw → sample 273 (138.355 mm, 892.825 N) bit-equal to `/api/run`; 1351 frames = expected; 0 unreachable; Return shown `assumed`; launch, after-shot, catch "no simulation" | steps 05, 06, 08, 10, 12; `12a_return_phase_assumed.png` |
| served by the existing local app; no external hosting | PASS | iframe same origin, ready; 2D run finished (`2 FAIL, 5 WARN`), canvases painted; 0 external URLs; API and 2D default preset still `frozen_2026_11_29` | steps 09, 13; `test_served_by_existing_app`, `test_no_external_urls`, `test_default_preset_of_the_app_and_api_unchanged` |

Render run of record: `docs/show/checks/render_checks.json` (`"lite": false`, `"backend": "swiftshader"`, window 1600×1000, `elapsed_s` 301.2, `cpu_load_pct_start` 17, `cpu_load_pct_end` 17, `profile_removed` true, every step `"page": "visible"`, `"tabs": 1`; taken while this lane's full pytest run was going, 3 pytest processes on the PC). All 14 PNGs are from that run, on the submitted code. No `--lite` run is part of the evidence any more.

SUP's four points (04:20): (1) Return and the mirror halves are now labelled `assumed` on screen; launch and after-shot show "no simulation". (2) API and 2D defaults unchanged and now tested; the 3D bar names its preset, and its overrides. (3) Default run: PASS, 301.2 s, load above. (4) `requirements.extra.txt`: cascadio, trimesh, websocket-client (this lane), plus networkx (main, for STR-02's test). No package was installed this session.

## Assumptions

- Material class per part from product-name rules (`assumed`); STEP AP203 carries no material.
- XZ sims drawn on y = 0 (`assumed`, drawing convention); shown on screen.
- −Y limb and string half = mirror of draw_force's +Y solution (`assumed`); shown on screen. The CAD itself is 0.1 mm asymmetric (audit: limb centres y +58.96 / −59.06).
- XY results drawn at CAD heights read from the mesh (limb z 42.5 / 4.3, string track 25.51, axle 23.279 mm).
- Return = stow_kinematics path replayed backwards (`assumed`, no simulation); shown on screen.
- Provenance of a sim's values = weakest `validation_level` among that sim's checks.
- Meshes are static in the CAD Load pose; overlays are the moving, simulated content.
- Scale-bar contrast threshold 3.0 is the WCAG minimum for graphics (`assumed` as a display criterion).

## Alternatives considered

Finding 1, where the app gets its meshes from:

| Option | Works on a clone | Cost | Needs another lane |
|---|---|---|---|
| a. commit the served copy under `px2_twin/web/3d/meshes/` | yes | 8.1 MB more in the work tree, 0 in the repository (same blobs); a sync test | no |
| b. CORE mounts `data/meshes` at `/meshes` | yes | none | yes (`px2_twin/api/server.py`) |
| c. make `px2_twin/web/3d/meshes/` the only location | yes | breaks the lane's stated output path `data/meshes/` | no |

Picked a now and requested b; a is removed when b lands.

Finding 2, how to keep the page visible: start flags that stop the extra tabs (cause removed; picked), CDP focus emulation (recovers a hidden page; kept as a second guard), `--inprivate` (also clean for 100 s, but Edge only). Not picked: raising timeouts or keeping `--lite`.

## What I did not do or check

- A headed browser on a real screen. Everything is headless Edge. On the GPU backend (`--backend d3d11`) only the timing probes were run to the end; the one full d3d11 run of the 14 steps was started before the extra-tab cause was known and was stopped in step 02. The run of record is software WebGL.
- The viewer still reads its own draft (adapter over `/api/run`), as the acceptance line says; `GET /api/cycle` answers 405 and the viewer falls back. Switching to CORE's v1 (`POST /api/cycle`) is VIS-03's first line. CORE's v1 puts the reversed stow in `catch` and a dwell in `return`; the draft differs.
- Parts are not moved by the simulation (VIS-03); limbs and strings are sim polylines, not deformed meshes.
- The mesh set is still the 2026-11-15 STEP; CAD-01's export is not used (VIS-02). Materials still by name rule.
- The cold first `POST /api/run` (53 s on Winder at about 50 % CPU, latch_contact 49 s) is CORE/TRIG code; reported in request `CORE-1796106214`, not touched.
- Audit's out-of-scope notes left as they are: the "+X fwd" label is clipped in the top view; the "After-shot" band label is tight at 1280 px.
- In a top view the two `limb_mY` labels sit on top of each other (the two limbs differ only in z).
- `parts.json` and `index.json` of the mesh set are CRLF (generated on Windows); regenerating them LF would change the audited `data/meshes/…/parts.json` bytes, so not done here.
- The MSI: nothing run there.
- A process `python -m uvicorn px2_twin.api.server:app --port 8765` started 2026-11-30 21:18 is still running on Winder; probably this lane's first session. Not stopped: I could not tell whose it is.
- **For the operator.** 70 folders `px2v_*` (and 10 `px2aud_*` from the audit) are left in `%TEMP%` on Winder: browser profiles of earlier headless runs that the harness failed to remove because the browser still held them. Those made before this fix were signed in to the Windows account and may hold synced browser data. They are outside `C:\PX2work`, so I did not remove them; they can be deleted. From now on the harness signs in to nothing, keeps its profile in the repository's git-ignored `scratch/`, retries the removal and records `profile_removed` in `render_checks.json`.

## For the next lane

- VIS-02: `PY -m tools.mesh_pipeline --step <CAD-01 export>` writes `data/meshes/<id>/` and the served copy; commit both. `--check-mirror` tells if they differ.
- VIS-03: replace `loadCycle()` in `cycle.js` with a reader of CORE's v1. Keep three things the audit asked for: `frame.basis` (anything but `"sim"` is shown `ASSUMED · not simulated`; map CORE's `basis` `held`, `mirrored`, `adapter` onto it), `frame.derived` (dashed + labelled), and `auditState()` as the only audit reader (CORE-05's registry goes into `contract.audit[sim] = {audited: true|false, reason}`).
- Anyone driving headless Edge on these PCs: start it with `--disable-sync --disable-extensions --disable-features=msImplicitSignin`, or the page goes hidden after 10 to 25 s and every mouse move costs 5 s (`render_checks.py`, `QUIET_FLAGS`).
- `window.PX2V` (state, `select`, `setView`, `pickAt`, `setU`, `draw`, `auditState`) and `?selftest=1` are the hooks of the tests; `?overrides=<url-encoded JSON>` is how the 2D app passes its knobs.
- CORE: request `CORE-1796106214` (mount `/meshes`; cold run time).
