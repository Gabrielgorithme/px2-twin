# VIS-01 3D viewer skeleton
Branch `task/VIS-01`, 11 commits ahead of origin/main, 2026-12-01. PC Winder.

## Result

A 3D view inside the existing local app (`/web/3d/index.html`, and a 2D/3D switch in the main page; the 2D panels are unchanged). Everything is served from the repo: three.js r170 + 4 addons vendored, 0 external URLs.

| Item | Value | Label |
|---|---|---|
| Geometry | `PX2.STEP` (2026-11-15, 16.57 MB, sha256 4f47468d…) → `data/meshes/px2_2026-11-15/px2.glb` (8.1 MB) + `parts.json` | from CAD |
| Parts | 191 occurrences, 92 products, 7 sub-assemblies, named `<CAD product>#<n>`, vertices baked in frame B mm | from CAD |
| Frame check | `6X25` axle bbox centre (−69.259, 47.317) vs snapshot `load_pose.axle_B` (−69.259, 47.317): 0.000 mm, tol 0.05 mm, PASS; fails if shifted 5.24 mm (P frame), tested | from CAD |
| Materials | name rules → 6 classes (aluminium, steel, GFRP, Dyneema, iglidur, TPU), 0 unassigned | `assumed` |
| Timeline | 9 phases of the cycle; 1349 frames, each a raw sim sample (no interpolation); launch and after_shot shown as "no simulation" | values `simulated`/`assumed` per sim |
| Overlays | registry + 7 overlays: frame/grid/scale, contacts, forces, sim lines, check badges, provenance chips, stress (greyed, no field yet) | — |
| Badges | every sim shown `not validated` (5 sims) until CORE-05 | — |
| Pose check | sim full-draw cam axle vs CAD `6X25` axle: 2.12 mm on `cad_baseline`, 18.00 mm on `frozen_2026_11_29`; shown in the Notes panel with the warning that overlays will not sit exactly on the CAD parts | `simulated` vs CAD |

Fixed or added in this session (noticed, small, in my paths):
- `px2_twin/web/3d/README.md` was referenced by `cycle.js` but absent. Written: files, URL parameters, contract reader, overlays, pose check, commands.
- `test_importmap_points_at_vendored_three` had never passed: it searched for `REVISION="170"` while the minified build declares `const t="170"` and exports `t as REVISION`. The test now resolves the export alias and still fails on another revision.
- `ops/run/requirements.extra.txt` did not exist although this lane installed `cascadio 0.1.1`, `trimesh 5.2.2` and `websocket-client 1.9.2` (earlier session, `python -m pip install`). Added, so the other PC installs them before the tests.
- Preset selector in the 3D bar (uncommitted work from the earlier session, kept). Default preset changed to `cad_baseline` because PX2.STEP is the 25 mm-limb build (see pose check).
- Render checks: the pixel search for the click target now tries a 24 px grid before 6 px, the CDP socket timeout is 600 s instead of 120 s, and each step records its elapsed time `t_s`. Pass criteria unchanged. Reason: on Winder at 03:00 the run timed out twice (steps 3 and 4) on code that passed at 21:27; event logged.
- Render checks still timed out at step 04 (look switch, CDP over 600 s) at 03:35-03:55 with Winder at 100 % CPU (two 4-worker studies + pytest). Added `?aa=0` (no MSAA) to the viewer and `--lite` to the checks (1280x800 window + `aa=0`); same steps, same pass criteria, flag recorded in `render_checks.json` (`"lite": true`). With it the 11 steps ran in 131 s and all pass. The committed screenshots are therefore 1280x800 without antialiasing. Both edits are in the decision log (VIS).
- The Selection panel's "Look" row kept showing the realistic appearance source in the engineering look. It now shows the engineering colour and "display choice" (`04_look_engineering.png`).
- Screenshots 04-09a in `docs/show/checks/` dated from 2026-11-30 21:27, before the preset selector and pose check were added. All 12 PNGs are now from one run on the submitted code; `11_pose_check_frozen_preset.png` is new.

## Acceptance

| Line | Verdict | Number | Command / evidence |
|---|---|---|---|
| loads a part tree, orbits, selects parts | PASS | tree 191 = manifest 191; drag moved camera 1438.9 mm; click at (764, 293) px selected `LeftCam#1` in view, info panel and tree | `python -m px2_twin.web.3d.checks.render_checks --lite` steps 01–03; `docs/show/checks/01_*.png`, `02_*.png`, `03_*.png` |
| look switch: realistic / engineering | PASS | `MeshStandardMaterial` + environment ↔ `MeshLambertMaterial` + edges on 191 parts, and back | step 04/04b; `04_look_engineering.png`, `01_part_tree_realistic.png` |
| overlay toggle framework | PASS | 7 overlays registered; toggles hide provenance chips and check badges; stress greyed with its reason | step 05, 07; `05_*.png`, `07_overlays_toggled_off.png` |
| timeline scrubber reading the cycle contract draft | PASS | band click → trigger_pull frame, N nut–sear 1939.9 N = run value; slider drag in Draw → draw_force sample (137.855 mm, 884.319 N) bit-equal to `/api/run`; self-test frames 1349 = expected | steps 05, 06, 08, 10; `pytest px2_twin/web/3d/test_viewer3d.py::test_viewer_selftest_in_headless_browser` |
| served by the existing local app; no external hosting | PASS | iframe same origin, ready; 2D status still `2 FAIL, 5 WARN`; 0 external scripts/URLs | step 09; `test_served_by_existing_app`, `test_no_external_urls`; `09a_*.png`, `09b_*.png` |

Tests: `python -m pytest -q px2_twin/web/3d/test_viewer3d.py` → 9 passed (headless Edge self-test included). Full suite: `python -m pytest -q` → 139 passed, 0 failed, 0 skipped, 599 s on a loaded Winder (2026-12-01, after merging origin/main).

## Assumptions

- Material class per part from product-name rules (`assumed`); STEP AP203 carries no material. VIS-02 takes them from the CAD.
- XZ sims (latch_contact, stow_kinematics, string point) drawn on y = 0 (`assumed`, drawing convention).
- The −Y limb and string half drawn mirrored from draw_force's +Y solution (`assumed`).
- Return phase = stow_kinematics path played backwards (`assumed`; no time or inertia simulated).
- Provenance of a sim's values = weakest `validation_level` among that sim's checks (draw_force → `assumed` because E is not measured).
- Meshes are static in the CAD Load pose. Nothing moves the CAD parts yet; overlays are the moving, simulated content.

## Alternatives considered

None needed for an acceptance line. Default preset: `cad_baseline` (closer to the export: pose check 2.12 mm) over `frozen_2026_11_29` (18.00 mm): the overlays should sit as close as possible to the parts they describe. Neither preset is the exported CAD; the 2.12 mm gap stays visible in the viewer until the twin and the CAD agree (CAD-01 export, VIS-02).

## What I did not do or check

- Browser path verified only with headless Edge + SwiftShader (no GPU). Not opened in a headed browser. The final render run is `--lite` (no MSAA, 1280x800); the full-size run with MSAA passed steps 01-03 at 03:35 and timed out at 04 under load, and passed in full on 2026-11-30 21:27 on earlier code.
- CORE-04 has published contract v1.0.0 (`task/CORE-04`, in audit). The viewer still reads its own draft (adapter over `/api/run`); `GET /api/cycle` on CORE's POST-only endpoint returns 405 and the viewer falls back. Differences that VIS-03 must absorb: POST with u-samples interpolated by CORE; poses as pivot + angle; limb/string shapes; `basis` per value; and the phase split: CORE puts the reversed stow in `catch` (unstow) and a dwell in `return`, the draft puts the reversed stow in `return` and leaves `catch` empty.
- Parts are not driven by the simulation (VIS-03) and limbs/strings are drawn as sim polylines, not deformed meshes.
- CAD-01's export pack is done but not used here; the mesh pipeline still reads PX2.STEP (VIS-02).
- Sidebar overrides of the 2D app are not passed to the 3D view (preset only).
- Layers of the 2.5D trigger parts are not shown (VIS-07).

## For the next lane

- VIS-02: `python -m tools.mesh_pipeline --step <CAD-01 export>`; the frame check refuses an export that is not in B. Mirror for serving: `--mirror-only` (served copy under `px2_twin/web/3d/meshes/` is git-ignored).
- VIS-03: replace `loadCycle()` in `cycle.js` with a reader of CORE's v1 timeline (`POST /api/cycle`, `n` samples); keep `buildTimeline`/`frameAt` semantics or swap to u directly. The pose-check note in `viewer.js` shows whether a preset matches the export.
- `window.PX2V` and `?selftest=1` are the hooks the tests and render checks use; keep them.
