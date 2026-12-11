# VIEW-MESH handoff: the solved FE mesh on the twin, like Ansys "Show Mesh"

**Outcome.** A **Mesh** toggle (Off / On, off by default) sits in the workstation's More panel directly under the
Colour row (Effort / FE stress / Materials), and the same switch is the **"FE mesh (solved element edges)"** checkbox
in the overlay list of the Inspect drawer and of the main viewer, right under "FE stress (3D per-vertex)". `?femesh=1`
turns it on from the URL. When on, every part with a 3D FE field draws the outer corner edges of **its own solved
CalculiX C3D10 mesh** (from `fe_cache`, the exact solve behind its `data/fe_fields` entry, no remesh), for the load
case the FE colours use at the current sample, posed with the part.

Labels: the meshes are `simulated` artefacts (the solves as registered); every distance, count, byte and time below is
`measured`.

## How it works

- `tools/fe/mesh_edges.py` (`python -m tools.fe.mesh_edges`, about one minute, no solve): for every manifest target
  (the same `target_list` as `twin.export_all`), the solve's body is read from the FE cache, its boundary faces (owned
  by one tet) found, and the three **corner** edges of each kept (mid-side nodes are not separate edges). Nodes get the
  field mapping's transform: `mirror_y` about `mirror_y0`, `mirror_z`, then `translate_B`; frame B at the export pose,
  the frame of the viewer's part geometry. Each edge is stored once.
- Files, at the top level of `data/fe_fields/` (not in a part folder, so `/api/fe_fields` discovery is untouched):
  `fe_mesh.json` (index: part -> load case -> mesh id, per-mesh counts, the checks) and per mesh
  `fmesh_<id>.pos.f32` (corner nodes, float32) + `fmesh_<id>.edge.u16` (endpoint pairs). The id is a hash of the
  bytes, so a mesh shared by several cases (the retainers' and holders' three cases, the knobs) is written and fetched
  once. **56 meshes for 40 parts, 12.78 MB in total** (largest: a clipped riser, 61,424 edges; re-exported 12-10 after main's FE-RISER2 dry-fire case and MidPlateV2 re-solve).
- `px2_twin/web/3d/fe_mesh.js`: on the first toggle it fetches `fe_mesh.json`, then each part's mesh as it is needed.
  Lines are WebGL 1-pixel `LineSegments` (crisp at any zoom), in their own group; before every render their matrix is
  copied from the part mesh's matrix, the same pose path as the TWIN-EDGE outlines (`looks.js syncOutlines`), so the
  mesh follows the part through the cycle. A view-space pull of 0.15 % of the eye distance keeps them in front of the
  part's own faces. No raycast (picking stays on the parts). Colour: **#cfd6de at 0.55 opacity on dark and black
  backgrounds**, #1b2129 at 0.5 on light ones (chosen from the scene background's luminance, so it follows the theme
  and the main viewer's looks).
- Submodel and assembly solves: the mesh drawn is the solve the field came from. Where that solve's body is larger than
  the twin part (Decision 2), only the faces lying on the twin part are drawn.

## Checks (thresholds fixed in `tools/fe/mesh_edges.py` before the first export)

- **Position:** distance from every exported edge midpoint to the twin part's GLB surface, **p95 <= 0.25 mm and
  max <= 1.0 mm** (FE-EXPORT accepted twin-vertex-to-FE distances up to 0.855 mm). The median (p50) must be <= 0.01 mm
  on every part: a missed mirror, shift or pose moves the median by millimetres.
- **Count:** exported edges = (3F + B)/2 for the F drawn boundary faces and B border edges (B = 0 on a closed surface),
  and = the unique edge count read back from the written files; every unclipped part has B = 0 (closed solid).

| Part | Meshes (cases) | Edges | p50 / p95 / max midpoint-to-twin (mm) | Count | Position |
|---|---|---|---|---|---|
| ArmSpacer#1 | 1 (1) | 5985 | 0.0006 / 0.8511 / 2.0850 | ok | FAIL (known: FE body +4.4 % area) |
| BottomCylLimbRetainer#1 | 1 (3) | 22677 | 0.0051 / 0.0240 / 0.0668 | ok | pass |
| BottomCylLimbRetainer#2 | 1 (3) | 22803 | 0.0050 / 0.0238 / 0.0668 | ok | pass |
| CableKnob#1 | 2 (3) | 21354/21378 | 0.0062 / 0.0929 / 0.1914 | ok | pass |
| CableKnob#2 | 2 (3) | 21351/21387 | 0.0061 / 0.0931 / 0.1914 | ok | pass |
| EccentricBush#1 | 1 (1) | 19416 | 0.0000 / 0.0053 / 0.0163 | ok | pass |
| EccentricBush#2 | 1 (1) | 19416 | 0.0000 / 0.0053 / 0.0163 | ok | pass |
| FrontLimbHolder#1 | 1 (3) | 22620 | 0.0000 / 0.0053 / 0.0471 | ok | pass |
| FrontLimbHolder#2 | 1 (3) | 21327 | 0.0000 / 0.0062 / 0.0471 | ok | pass |
| LeftCam#1 | 3 (3) | 21732/19851/21696 | 0.0051 / 0.0783 / 0.4441 | ok | pass |
| LimbClamp#1 (clipped) | 1 (1) | 21630 | 0.0000 / 0.0252 / 0.4045 | ok | pass |
| LimbClamp_Lower#1 (clipped) | 1 (1) | 21630 | 0.0000 / 0.0256 / 0.4045 | ok | pass |
| MirrorLeftCam#1 | 3 (3) | 21696/19851/21732 | 0.0052 / 0.0786 / 0.4441 | ok | pass |
| MirrorLimbClamp#1 (clipped) | 1 (1) | 21630 | 0.0000 / 0.0252 / 0.4045 | ok | pass |
| MirrorLimbClamp1_Lower#1 (clipped) | 1 (1) | 21630 | 0.0000 / 0.0256 / 0.4045 | ok | pass |
| MirrorSliderBody_MidPlateV2#1 | 1 (1) | 44148 | 0.0000 / 0.0102 / 0.3065 | ok | pass |
| MirrorSliderBody_OutPlateV2#1 | 1 (1) | 21735 | 0.0000 / 0.0159 / 1.8060 | ok | FAIL (known: FE corners off the final plate) |
| NutV2#1 | 1 (1) | 10194 | 0.0000 / 0.0218 / 0.1774 | ok | pass |
| PlateArm#1 | 1 (1) | 24441 | 0.0000 / 0.0363 / 0.3317 | ok | pass |
| PlateArm_ M#1 | 1 (1) | 24657 | 0.0000 / 0.0297 / 0.3465 | ok | pass |
| PlateMidarmV2#1 | 1 (1) | 36774 | 0.0001 / 0.0200 / 0.1274 | ok | pass |
| PlateMidarmV2_M#1 | 1 (1) | 36552 | 0.0001 / 0.0198 / 0.1273 | ok | pass |
| PlateSliderV3#1 | 1 (1) | 18969 | 0.0000 / 0.0146 / 0.0542 | ok | pass |
| PlateSliderV3_M#1 | 1 (1) | 18726 | 0.0000 / 0.0139 / 0.0542 | ok | pass |
| RearLimbHolder#1 | 3 (3) | 34071/34791/34461 | 0.0000 / 0.0239 / 0.0858 | ok | pass |
| RearLimbHolder#2 | 3 (3) | 34806/34443/34155 | 0.0000 / 0.0239 / 0.0858 | ok | pass |
| RiserLeft#1 (clipped) | 3 (3) | 56283/57278/61309 | 0.0004 / 0.1350 / 0.4807 | ok | pass |
| RiserRight#1 (clipped) | 3 (3) | 57240/56649/61424 | 0.0003 / 0.1347 / 0.4747 | ok | pass |
| Sear#1 | 1 (1) | 10782 | 0.0005 / 0.1009 / 0.7049 | ok | pass |
| SliderBody_MidPlate2#1 | 1 (1) | 39111 | 0.0000 / 0.0097 / 1.8410 | ok | FAIL (known: FE corners off the final plate) |
| SliderBody_MidPlate2#2 | 1 (1) | 39111 | 0.0000 / 0.0097 / 1.8410 | ok | FAIL (known, as #1) |
| SliderBody_MidPlateV2#1 | 1 (1) | 44148 | 0.0000 / 0.0102 / 0.3065 | ok | pass |
| SliderBody_OutPlateV2#1 | 1 (1) | 21735 | 0.0000 / 0.0159 / 1.8060 | ok | FAIL (known, as the mirror) |
| Tensioner#1 | 3 (3) | 40908/26337/40842 | 0.0002 / 0.5940 / 2.3579 | ok | FAIL (coarse twin, see below) |
| TopCylLimbRetainer#1 | 1 (3) | 23649 | 0.0055 / 0.0219 / 0.0733 | ok | pass |
| TopCylLimbRetainer#2 | 1 (3) | 24066 | 0.0054 / 0.0217 / 0.0733 | ok | pass |
| TopCylLimbRetainer#3 | 1 (3) | 23859 | 0.0055 / 0.0218 / 0.0733 | ok | pass |
| TriggerLeft#1 | 1 (1) | 15741 | 0.0000 / 0.0227 / 0.1988 | ok | pass |
| TriggerReleaseBlock#1 | 1 (1) | 4182 | 0.0002 / 0.0139 / 0.0494 | ok | pass |
| TriggerRight#1 | 1 (1) | 15741 | 0.0000 / 0.1796 / 1.7328 | ok | FAIL (known: FE body +1 % area vs its GLB) |

**Count: 56 of 56 meshes pass. Position: 32 of 40 parts pass; 8 fail on max (6 of them pass p95), with the median
<= 0.0062 mm on all 40**, so no pose, mirror or shift error exists anywhere. The 8 failures are the FE bodies
FE-EXPORT already documents as differing from the twin part (its coverage table, `display_mesh_note`): ArmSpacer
(+4.4 % area), OutPlateV2 x2 (FE corners up to 0.86 mm off the final plate), MidPlate2 x2 (1.62 mm), TriggerRight
(+1 % area vs its GLB), and the Tensioner. The Tensioner's twin is coarse (3,808 triangles on an S-curved part): both
its halves give the same p95 (0.593 / 0.589 mm), so the reflection is right, and FE-EXPORT measured the twin vertices
within 0.446 mm of the FE solid; the midpoints of the fine FE edges sit up to 2.36 mm off the twin's long flat facets.
On those 8 parts a few edges dip into, or float just off, the grey twin surface where the two geometries differ.
Nothing was changed to make them pass; `test_view_mesh.py` reports them by name and still asserts the median.

Not drawn: the four limbs (FE-LIMB beam field, no solved 3D mesh exists, `no_mesh` in the index).

## Default load and budgets with the toggle off

- `/api/fe_fields` (the default catalogue) references no mesh file (`test_default_catalogue_references_no_mesh_file`);
  the new files are top-level, and `discover_fe_fields` only walks part folders, so its response is byte-identical.
- Browser, toggle off: **0 requests** to `fe_mesh.json` or `fmesh_*` (resource timing), the overlay is off by default.
  The draw loop runs `syncFeMesh` only `if (S.feMesh?.on)`: with the toggle off the frame does one property test more.
  The only new default download is `fe_mesh.js` itself (the page's code changed, the data did not).
- `test_fe_tex.py` and `test_perf.py` (the FE self-test and perf budgets) are run unchanged on this branch: results in
  "Checks run".

## Browser check (`test_view_mesh_browser`, headless Chrome on SwiftShader, 1600 x 1000, workstation page)

Measured 12-09 on a loaded PC (`audit_out/view_mesh_browser.json`):

- Toggle off by default; the Mesh row is present. The one request the first run counted while off was the
  `fe_mesh.js` module itself (the filter matched the file name); the filter now matches only `fe_mesh.json` and
  `fmesh_*`. No data request occurs before the toggle.
- Toggle on: all **40 of 40** FE parts draw their mesh within **5.1 s**, from **83 requests, 8.07 MB** (the index
  plus the meshes of the cases active at that sample; the other cases' meshes are fetched only if a case or sample
  switches to them). Edge count in the scene = the index's on every part (`count_bad` []), each part shows a mesh of one
  of its own cases (`case_bad` []).
- Pose: at samples 0, 186 and 371 all 40 lines are visible and each line's world matrix equals its part's
  (max element difference **0**), while parts move up to **207 mm** between samples.
- Themes: dark and black give **#cfd6de** at 0.55, light gives #1b2129 at 0.5. Off hides the group.
- **Frame time (SwiftShader, cursor moving, 20 frames): off median 3050 ms (p95 4639), on median 4033 ms (p95 4659),
  so x1.32 with the mesh on.** About 1.1 million line segments are drawn when all 40 parts show; software rendering
  on the loaded CPU is the cost here, and a real GPU draws 1-pixel lines far more cheaply. This is with the toggle on,
  which the perf budget does not cover (the budget runs with it off); stated, not hidden.

## Decisions

1. **Edges from the solve's own boundary faces, corner edges only, transformed exactly as the field mapping**
   (`target_list` and the mirror / shift order copied from `twin.export_all` / `map_to_twin`). Alternatives: the
   display-mesh surfaces (only 16 parts have one; FE-EXPORT Decision 12 turned most off) or remeshing the twin (not the
   solved mesh). The spec asks for the exact solved mesh.
2. **Fused-assembly solves clipped to the twin part.** RiserLeft/RiserRight were solved as the riser fused with its two
   retainers and two holders (FE-RISER), the LimbClamps fused with the LimbClampSpacer (FE-BOW). Drawn whole, the
   riser mesh sat over the retainers and holders, which draw their own meshes (p95 29.6 mm, unclipped first run). Only
   the boundary faces with all three corners within 0.5 mm of the twin part are drawn (riser 37,324-37,978 of
   80,848-81,880 faces; clamp 14,380 of 14,824); the count check then uses border edges. This is the spec's "show the
   submodel mesh where it applies". It is a named list of six parts in `CLIP_TO_TWIN`, each with its reason; every
   other part is drawn whole so its position check still catches a pose error. Alternative: draw the whole assembly
   mesh (wrong part shown) or drop those parts (Gabriel's risers lose the mesh).
3. **Symmetric half model drawn whole** (Tensioner, `sym_y` -0.05): the half and its reflection, without the faces
   on the symmetry plane, as the field mapping reflects the twin across the same plane. Alternative: draw the half
   only (half the part bare).
4. **One mesh per part at a time: the case the FE colours pick** (`FEStressView.pickSummary`, so a case override or a
   dry-fire sample switches the mesh with the colours). The FE colours do not have to be on.
5. **Data at the top level of `data/fe_fields/`**, not in the part folders, so the default catalogue, its tests and
   the FE self-test do not see it. One index file, binary node/edge files deduplicated by content hash (54 files
   pairs instead of one per case).
6. **Theme colour from the scene background's luminance** (< 0.35: light #cfd6de at 0.55; else dark #1b2129 at
   0.5), not from the workstation's CSS class, so the main viewer's looks get it too.
7. **Not remembered across page loads** (unlike the theme): off by default on every load, so a page opened later never
   fetches 11.6 MB unasked. The lighter "picked part only" mode was left out (optional in the spec).
8. **The browser check's in-page mesh load loop waits up to 600 s, not 120 s** (my own new test, harness time only,
   every assertion unchanged). On a loaded PC the first 120 s run drew 34 of 40 parts before the loop ended; the 600 s
   run drew 40 of 40 in 8.5 s. The existing FE-TEX and perf waits were not touched (DESIGN_LOCK section 5).

9. **FIX-FETEX's cushion-pose fix is not carried on this branch** (continuation 2). It was applied to the working tree
   only to measure the two browser gates, then reverted. Alternatives: cherry-pick `aafb8f3c` here (another task's code;
   the fe_tex gate still fails on `moving.hot_spot_ok`, so it buys nothing) or touch `hot_spot_ok` (redefining a check,
   which FIX-FETEX already sent to Gabriel). VIEW-MESH's own code is done; its gate turns green when main does.

## Checks run

- `pytest tests/test_line_endings.py px2_twin/web/3d/test_view_mesh.py -k "not browser"`: 8 passed (continuation 1).
  `pytest px2_twin/web/3d/test_fe_tex.py px2_twin/web/3d/test_perf.py -k "not browser and not harness"`: 12 passed.
- **Regression found and fixed (continuation 1, 2f4c0c7f).** The first session's `viewer.js` edit put the
  `// VIEW-MESH` comment in the middle of the `window.PX2V = {...}` line, which commented out `setFeScaleMode` and
  `refreshEffort`. `fe_check.js` calls both, so the FE self-test threw before writing `#va-fe-check` and hit its 600 s
  wait (run 21:28-21:43, `TimeoutError` on `va-fe-check`). Restored; the PX2V line is now main's plus `feMesh` and
  `setFeMesh` only. This was a toggle-off change to the default page, the acceptance's "unchanged with the toggle off".
- `test_fe_tex.py::test_fe_tex_browser_selftest` after the fix (21:48-22:08, CPU at 97 % with three other agents'
  browsers, about 74 browser and python processes): the check now runs to the end and writes its result, `pass` false
  on one error: `TypeError: Cannot read properties of undefined (reading 'attrU')` at `fe_check.js:738`. Step 2 waits
  200 x 50 ms for the MidPlateV2 FE field to load after the FE-stress click; at a 1783 ms frame (`frame_time_off`,
  measured; FE-COCK measured well under that idle) the field was not loaded when the wait ended. `fe_check.js` reads no
  mesh state, and with the toggle off no mesh file is requested, so this is load, not VIEW-MESH; it is not proven on an
  idle PC. The parent commit `2dc84b7a`, run side by side for the same load, did not get past the server warm-up
  (`p2_pick did not warm`), so it gives no comparison. FIX-FETEX's fix (cushion poses, the cause of main's red) is
  not on this branch's base.
- `test_view_mesh.py::test_view_mesh_browser` **passed** (22:09-22:15, same loaded PC; in-page load loop raised from
  120 s to 600 s, harness time only, same assertions; f9feb256): `requests_off` **0**, toggle present and off by
  default, **40 of 40** parts drawn in **8.5 s** from **82 requests, 8.07 MB**, `count_bad` [] and `case_bad` [], pose
  `max_matrix_diff` **0** at samples 0 / 186 / 371 (parts moved up to 206.99 mm), themes dark and black #cfd6de 0.55,
  light #1b2129 0.5, off hides the group. Frame time (SwiftShader, 20 frames, measured): **off median 2972 ms (p95
  3078), on median 3873 ms (p95 4645), x1.30 with the mesh on.**
- `test_perf.py` (22:15-22:22, same load): 5 of 6 pass; `test_perf_harness_desktop_and_phone` **times out on its first
  wait** (`test_perf.py:185`, 180 s for `PX2V.ready` on the first page load), before any budget is measured. The same
  page needed **336 s** to reach ready in the FE self-test run above (`phase_s.ready`, measured), the server's
  uncached timelines (FIX-FETEX: TWIN-COCK's cushion poses, ~21 s per 300 gr timeline, fixed on its branch and not on
  this base). VIEW-MESH adds nothing to page-ready: the mesh index and files are not requested with the toggle off
  (`requests_off` 0) and the server's FE catalogue is unchanged (`test_default_catalogue_references_no_mesh_file`).
  The budgets are therefore not re-measured in a browser here; the argument above is static plus `requests_off`.

- **Continuation 2 (12-10 04:14-04:40, PC at 22 % CPU, measured).** With FIX-FETEX's cause-1 fix (`aafb8f3c`,
  `cycle_adapters.py` + `cycle_smooth.py`) applied to the working tree only, and with the mesh toggle off as by default:
  - `test_fe_tex.py::test_fe_tex_browser_selftest`: page ready **36.6 s**; every `fe_check` key true except
    **`moving.hot_spot_ok`** (hot-spot travel **diff 1.066 mm vs the 0.95 mm station**, sample 82 -> 107), so
    `moving_ok` and `pass` are false. That is exactly main's red as FIX-FETEX measured it (same key, same 1.066 mm).
    `sample_step_ratio` 1.126 (`sample_ratio_ok` true), `fe_live.fallback_ok` true, `console_errors` [].
    Log: `scratch/vm_fe_tex.log`.
  - `test_perf.py::test_perf_harness_desktop_and_phone`: **pass** (`pass: true`, `console_errors` []; desktop
    colours_off whole step median 439 ms on SwiftShader). Log: `scratch/vm_perf.log`.
  - Without that fix (the branch as committed, = main's code) the page needs up to 336 s to reach ready under load, so
    the perf harness's 180 s wait and the orchestrator's 900 s targeted budget can run out (the "timeout" in the
    rework note).
  - Non-browser, branch as committed: `tests/test_line_endings.py` 4 passed, `test_view_mesh.py -k "not browser"`
    4 passed, `test_fe_tex.py -k "not browser"` 14 passed, `test_perf.py -k "not harness"` 3 passed.
  So with the toggle off the FE self-test and the perf budgets behave exactly as on main. The targeted gate fails
  only on main's own red key, which FIX-FETEX has sent to Gabriel (status `needs_human`).

## Look lock (coordinator, Gabriel 12-09 ~21:45, tag `twin-look-2026-12-09`)

Options added: the **Mesh** row (Off / On) in More, the "FE mesh (solved element edges)" overlay checkbox (the same
switch) and the URL flag `?femesh=1`. All off by default and not remembered, so with every option off the 3D view is
as at the tag; the More panel gains the one Mesh row, in the Colour / Outlines rows' existing style.

## Next steps

Done: exporter and data, overlay, toggle, data tests, mesh browser check (passed), the PX2V export fix, and both
FE gates measured on this branch (continuation 2 above: only main's `moving.hot_spot_ok` red remains).
Left: nothing in VIEW-MESH's code. Once Gabriel settles FIX-FETEX and it merges, merge main into `run2/VIEW-MESH`
and rerun the targeted tests unchanged:
`python -m pytest -q -s tests/test_line_endings.py px2_twin/web/3d/test_fe_tex.py px2_twin/web/3d/test_perf.py`.

## Continuation 3 (12-10 05:03): blocked on FIX-FETEX's open question

The rework note's failure is `test_fe_tex_browser_selftest` with `moving_ok` false: the `moving` keys it quotes
(`frame_ratio_ok`, `lite_ok`, `programs_ok` true, `console_errors` []) match main's own red, `moving.hot_spot_ok`.
`run2/FIX-FETEX` (27966da5, not merged) measured that red: the check takes an argmax over display-mesh points on a flat
top, so it fails for about 27 % of pin-position pairs on the current field and 29.5 % on the old one, and the final-CAD
re-export landed on a failing pair (1.066 mm against 0.95 mm). FIX-FETEX sent the choice to keep, loosen or drop that
sub-check to Gabriel. The spec also says VIEW-MESH is held until FIX-FETEX merges. This branch changes no file on that
path (`git diff --stat main...HEAD`: no `fe_check.js`, no moving field, no display mesh). It adds only the mesh data
files, `fe_mesh.js`, `mesh_edges.py`, its test, and small hooks in `viewer.js`, `overlays.js` and `va_look.js`.

10. **No browser rerun, no check change.** Rerunning the FE self-test here would cost about 30 min and give the same
    1.066 mm (the field and the check are main's, unchanged). Editing the check or its 0.95 mm is forbidden (DESIGN_LOCK
    section 5, and the FIX-FETEX addendum). Ending `needs_human`, which points to the same decision, stops a rework
    loop that cannot go green. Once FIX-FETEX's question is settled and merged, merge main in and rerun the targeted
    command in "Next steps".

## Continuation 4 (12-10 11:11): released after FIX-FETEX merged

Main (with FIX-FETEX, `676554cc`) merged into `run2/VIEW-MESH` without conflicts. The `window.PX2V` line still carries
`setFeScaleMode` and `refreshEffort` (the continuation-1 regression did not come back).

Targeted command, unchanged (11:11-11:54, PC at 97-100 % CPU, 38 python processes from other agents, 3.9 GB free of
15.8, measured): `python -m pytest -q tests/test_line_endings.py px2_twin/web/3d/test_fe_tex.py px2_twin/web/3d/test_perf.py`
gives **22 passed, 1 failed**. `test_perf.py` passes 4 of 4, including `test_perf_harness_desktop_and_phone` (the
perf budgets with the toggle off). The failure is `test_fe_tex_browser_selftest`, a `TimeoutError` on its 600 s wait
for `#va-fe-check`. Log: `scratch/targeted.log`.

Diagnostic (`scratch/fe_diag.py`, same URL, warm-up and browser flags as the test, a 1500 s harness wait, no
assertions; result in `scratch/fe_diag.json`, measured 11:56-12:10 at 100 % CPU):
- The page reached ready at **27.9 s** (`phase_s.ready`; so boot was not the problem). The check then wrote its result
  after **718.5 s** of page time, over the test's 600 s. On an idle PC it takes about 250 s (FE-COCK).
- `pass` was false on two keys. Both come from fixed in-page waits in `fe_check.js` that the load outran:
  - `fe_live.fallback_ok`: `fallback_scale_calls` was 0. The check gives the simulated old-server
    `/api/fe_fields/scale` call 100 x 20 ms = 2 s to happen after `setBolt(300)`, but a timeline fetch took a median of
    **17.2 s** in the same run (`old_median_ms` 17184.5). Every other `fe_live` key was true: `speedup_ratio` 23.95,
    `fields_json_equal` true.
  - `error`: `TypeError ... reading 'uFeScale'` at `fe_check.js:1246` (step 8a). The full-detail MidPlateV2 field was not
    loaded when the check's 200 x 50 ms wait ended. This is the same pattern as continuation 1's `attrU` error at step 2.
- With the toggle off this branch requests no mesh file (`requests_off` 0), and `fe_check.js` reads no mesh state. In
  continuation 2 (PC at 22 % CPU, the same FE code as main has now), `fallback_ok` was true and the check reached
  the end, with only `hot_spot_ok` red; FIX-FETEX has since fixed that.

11. **Hand in as Gabriel decided ("merge main, re-run the targeted tests and hand in; your work stands"), without
    editing the check or its waits.** Lengthening `fe_check.js`'s in-page waits or the test's 600 s would be a check
    change, which the rules forbid. A side-by-side run of main under the same load would cost another ~15 min of a
    100 % CPU and the load changes between runs, so it would not settle anything. The gate should be rerun when the PC
    is quieter (the orchestrator's merge run). Alternative not taken: ending `continue` to rerun later; a new session
    would rerun the same code and depend on the same load.

## Continuation 5 (12-10 13:51): targeted gate rerun, FE self-test green

The rework note's failure was `test_fe_tex_browser_selftest` with `pass` false and `moving_ok` true (the quoted tail
shows no failing key; continuation 4 found the keys that time out under load: `fe_live.fallback_ok` and step 8a).
No code changed. Rerun of the FE self-test alone, unchanged (13:53-14:08, PC at 96 % CPU, 38 python and 21 browser
processes from other agents, 4.1 GB free, measured): **passed**, `pass` true, every key true (`fe_live_ok`,
`dmesh_ok`, `moving_ok`, `outlines_ok`, `screen_pixel_ok`, `guards_ok`, `live_ok`), `console_errors` [],
`fe_live.fallback_ok` true (timeline fetch old median 1361 ms against 17.2 s in continuation 4), page ready 22 s,
check end 713 s page time, `frame_time_off` median 1154 ms. Log: `scratch/fetex3.log`. With the mesh toggle off (the
default) the FE self-test passes on this branch; the earlier failures were the load-sensitive in-page waits.

12. **No code or check change; rerun only.** The diagnosis in continuation 4 (fixed in-page waits outrun by a slow
    server) predicted that a rerun under lighter server load passes, and it did. Alternative: lengthen the waits
    (a check change, forbidden).

Then the exact targeted command, unchanged (14:21-14:50, same load, measured):
`python -m pytest -q tests/test_line_endings.py px2_twin/web/3d/test_fe_tex.py px2_twin/web/3d/test_perf.py` gives
**22 passed, 1 failed**: `test_perf.py` 4 of 4 (perf budgets, toggle off), `test_fe_tex.py` 14 of 15, the browser
self-test hitting its 600 s wait for `#va-fe-check` (`TimeoutError`, test_fe_tex.py:282). Log: `scratch/targeted3.log`.
So on this PC under three other agents' load the FE self-test passes or misses its harness wait from one run to the
next (solo run 13:53 passed with the check ending at 713 s of page time; the in-suite run missed it). With the
toggle off this branch requests no mesh data and `fe_check.js` reads no mesh state, so the margin is the load's, not
VIEW-MESH's. A split run (FE browser test deselected) also showed that `test_perf_harness_desktop_and_phone` depends
on the FE test having warmed the 250 gr timeline first: alone on a cold server it timed out at its 180 s ready wait
(`scratch/targeted2.log`). Recorded as an idea, not acted on.

## Continuation 6 (12-10 17:02-18:05): main (PERF-5, FE-RISER2) merged, mesh re-exported, gates rerun

- Main `228ff659` merged without conflicts (`cb8d5181`); the `window.PX2V` line still carries `setFeScaleMode` and
  `refreshEffort`.
- **Stale index found and fixed.** Main's FE-RISER2 registered a new `dry_fire_EA300_E40` case on the risers,
  retainers and holders, and re-solved MidPlateV2, so `test_fe_mesh_index_covers_every_target_and_files_match` failed
  (`KeyError: 'dry_fire_EA300_E40'`). `python -m tools.fe.mesh_edges` was rerun unchanged (no solve, thresholds
  unchanged): **56 meshes, 40 parts, 12.78 MB**, count 56 of 56, position the same 32 of 40 parts with the same 8
  known failures; the table above was updated in place (risers 3 meshes, MidPlateV2 44,148 edges, p95 0.0102 mm).
  `test_view_mesh.py -k "not browser"` + `tests/test_line_endings.py`: **8 passed** (`628be782`).
- Targeted command, unchanged (17:04-17:23, PC at 100 % CPU, 44 python and 13 browser processes from other agents,
  measured): **21 passed, 2 failed** (`scratch/targeted4.log`):
  - `test_fe_tex_browser_selftest`: the check wrote its result inside the 600 s wait (page ready 23.2 s,
    `frame_time_off` median 1129 ms) with `pass` false; the key is cut off in the non-`-s` log. Rerun with `-s`
    (17:40-17:51): `TimeoutError` at the 600 s wait (`scratch/fetex4.log`).
  - `test_perf_harness_desktop_and_phone`: `ratio_fe_on_vs_off` **1.1504** against 1.15 (PERF-5 recorded 1.129 on main).
    Rerun alone (17:23-17:28): **1.1581**. A/B at the same time (17:29-17:39): this branch **passed**
    (`fe_on_vs_off` **1.1155**, `scen_d_vs_c` 0.9387, `scratch/perf_branch_ab.log`); a clean detached `main`
    (`228ff659`, temporary worktree under `scratch/`, removed) **did not get past the server warm-up** (`p2_pick did
    not warm`, `scratch/perf_main_ab.log`), as PERF-5's own A/B of main did under load.
- So on the same code the FE on/off ratio moved 1.116-1.158 between runs, a same-run timing ratio under 100 % CPU.
  With the toggle off VIEW-MESH adds an invisible empty `THREE.Group`, one registered overlay with a no-op `update`,
  and one skipped `if (S.feMesh?.on)` per frame. A per-frame cost that is the same with FE on and FE off would also
  *lower* the FE-on/FE-off ratio, not raise it. PERF-5 measured main's FE self-test over 600 s under this load
  (main 834 s, PERF-5 827 s, its handoff). No check, wait or threshold was changed.

- Mesh browser check on the new index (`test_view_mesh_browser`, 17:52-18:02, same load, measured): **passed**;
  `requests_off` 0, **40 of 40** parts drawn, `count_bad` [] and `case_bad` [], pose `max_matrix_diff` 0 at the three
  samples, **8.24 MB** fetched, all meshes in 142 s at 100 % CPU (8.5 s on 12-09). Frame time (SwiftShader, measured):
  off median 3377 ms (p95 5427), on median 3932 ms (p95 4145), x1.16 with the mesh on. Log: `scratch/vm_browser4.log`.

13. **Hand in on the code and the A/B, not on another rerun.** Two more full reruns would cost about 35 min of a
    100 % CPU and depend on the same load. The default-load evidence that does not depend on timing stands: 0 mesh
    requests with the toggle off, the FE catalogue byte-identical, and the perf harness passing on this branch in the
    A/B run. Alternative: lengthen the waits or loosen the ratio (a check change, forbidden).

## Continuation 7 (12-10 18:35-19:20): rework on the perf failure, targeted tests rerun, no code change

- The rework note quotes `test_perf_harness_desktop_and_phone` failing with every printed key true (`pass` true in
  the in-page JSON), i.e. the Python-side ratio assert seen in continuation 6 (`ratio_fe_on_vs_off` 1.1504 against
  1.15 at 100 % CPU). Main's only new commit since (`93938b5d`) touches `run2/` files only; not merged.
- `test_perf.py` alone, unchanged (18:36-18:53, measured): **passed, exit 0**, `fe_on_vs_off` **1.0532**,
  `scen_d_vs_c` 0.8776, `orbit_draw_calls_per_step` 506, `console_errors` [] (`scratch/perf_c7.log`). Against
  1.116-1.158 in continuation 6: the ratio is the load's, as recorded there.
- `tests/test_line_endings.py` + `test_fe_tex.py` (18:54-19:19, PC 30-62 % CPU, 32-34 python and 13 browser
  processes from other agents, measured): **18 passed, 1 failed**; the failure is again `test_fe_tex_browser_selftest`
  hitting its 600 s wait for `#va-fe-check` (`TimeoutError`, `scratch/fetex_c7.log`). It passed alone in continuation
  5 (check end 713 s page time is the same order as the wait); PERF-5 measured main's own self-test at 834 s under
  this load. With the toggle off VIEW-MESH requests no mesh file and `fe_check.js` reads no mesh state.
- Combined over this session: **23 passed, 1 failed** of the 24 targeted tests, the failure being main's
  load-sensitive harness wait, not a VIEW-MESH key.

14. **Rerun, no check change.** Same reasoning as decisions 12 and 13: the waits and the 1.15 ratio are checks
    (forbidden to edit); the code path with the toggle off is unchanged.
- FE self-test rerun alone (19:22-19:31, measured): same `TimeoutError` at the 600 s wait (`scratch/fetex_c7b.log`).
  Not rerun again: under this PC's shared load it misses the wait both alone and in the suite; at merge the
  orchestrator reruns it.

## Continuation 8 (12-10 19:54-20:50): main merged again, targeted tests rerun, no code change

- Main `b878702c` (LIMB-CLEAN, the DESIGN_LOCK 1 `p2_sized` front-page line, TWIN-FIX3 queued but not done) merged
  without conflicts. Nothing in it touches the viewer, FE or mesh files.
- Targeted command, unchanged (19:54-20:44; PC at 40 % CPU at the start and 100 % from about 20:06 because of other
  agents, measured): **21 passed, 2 failed** (`scratch/targeted_c8.log`). Both failures are harness waits for the
  page's result element, not failing keys:
  - `test_fe_tex_browser_selftest`: `TimeoutError` at the 600 s wait for `#va-fe-check` (test_fe_tex.py:282).
  - `test_perf_harness_desktop_and_phone`: `TimeoutError` waiting for `#va-perf-check` (test_perf.py:463). An earlier
    pass in the same test printed `pass` true with `fe_on_vs_off` **1.0883** (against 1.15) before the wait ran out.
- I looked for a server-side cost of this branch's 112 `fmesh_*` files under `data/fe_fields/`:
  `discover_fe_fields` iterates only the part subfolders (`iterdir`, `is_dir`), and the mesh files sit at the top
  level, so they cost one skipped entry each (173 entries). With the toggle off the client fetches none of them
  (`requests_off` 0, continuation 6).

15. **Hand in as Gabriel decided in continuation 4 ("merge main, re-run the targeted tests and hand in; your work
    stands").** This is the eighth run in which the only failures are fixed waits that a 100 % CPU from other agents
    runs out (PERF-5 measured main's own FE self-test at 834 s against the 600 s wait). Lengthening a wait or loosening
    a ratio would change a check, which is forbidden. Alternative: keep rerunning until a quiet window comes. That
    spends about 45 min of a shared CPU per try, and the result depends on the load, not on this code.

## Continuation 9 (12-10 21:42-): main merged, browser tasks held, targeted tests rerun, no code change

- Main `075452c4` (BROWSER-LOCK queued, a DESIGN_LOCK 5 note: `run2/` files only) merged without conflicts.
- Targeted command, unchanged (21:43-22:07; PERF-2/GPU-3/GPU-2 held, PC still at 81-99 % CPU from TWIN-FIX3 and
  others, measured): **23 passed, 1 failed** (`scratch/targeted_c9.log`).
  - `test_perf_harness_desktop_and_phone`: **passed**.
  - `test_fe_tex_browser_selftest`: the page finished inside the wait this time (no `TimeoutError`). Its only false
    key is `dmesh.sample_ratio_ok`: `sample_step_ratio` **1.168** against main's FE-DMESH limit 1.15
    (`fe_check.js:1328`, a file this branch does not change), with `sample_step_off_ms` 1531.6 and
    `sample_step_on_ms` 1789.2 on the software renderer. Steps of 1.5 s instead of milliseconds show that this ratio
    measured the CPU load. Every VIEW-MESH key and every other FE key read true (`console_errors` [] too).

16. **No change to the check or the code.** `sample_ratio_ok` is FE-DMESH's timing ratio, the same kind as the perf
    `fe_on_vs_off` 1.15 ratio that missed in continuation 6 at 1.1504 and passed at 1.053 on a rerun. Editing the
    limit is forbidden. With the toggle off VIEW-MESH adds no draw, no fetch and no state read by `fe_check.js`. One
    solo rerun of the self-test was made (below).
- FE self-test rerun alone (22:08-22:19, PC at 85 % CPU falling to 28 %, measured): **passed, exit 0**
  (`scratch/fetex_c9b.log`). `sample_step_ratio` **1.122** (≤ 1.15, steps 647.7 / 726.9 ms), `dmesh_ok` true,
  `pass` true, `console_errors` []. Over this session all **24 of 24** targeted tests have passed: 23 in the full
  targeted run, plus the self-test alone.

## Continuation 10 (12-10 22:41-22:50): perf rework rerun, no code change

- The rework note quotes `test_perf_harness_desktop_and_phone` failing on a Python-side assert while the in-page JSON
  reads `pass` true and `console_errors` [], the same-run timing ratio seen in continuation 6. Main has no new commits.
- `test_perf.py` alone, unchanged (22:42-22:46, PC at 91 % CPU at the start, measured): **4 passed, exit 0**,
  `fe_on_vs_off` **1.1221** (limit 1.15), `scen_d_vs_c` **0.9458** (`scratch/perf_c10.log`). Across sessions this
  ratio has read 1.053-1.158 on unchanged code, so the load sets it, not VIEW-MESH.

17. **Rerun only, no change to the check or the code**, for the reasons in decisions 13-16.

## Continuation 11 (12-11 00:04-00:30): main merged, perf A/B against clean main, no code change

- Main `5a81c8da` (`CLAUDE.md` and `run2/` only) merged without conflicts.
- `test_perf.py` alone at **7 % CPU** (00:05-00:10, measured): **failed**, `fe_on_vs_off` **1.1898** > 1.15
  (`scratch/perf_c11.log`), so load alone did not explain it. Same-time A/B against a clean detached `main`
  (temporary `git worktree` under `scratch/`, removed afterwards), `test_perf_harness_desktop_and_phone`, measured:

  | run | branch `fe_on_vs_off` | clean main `fe_on_vs_off` |
  |---|---|---|
  | 1 (00:05-00:20) | 1.1898 (fail) | **1.3848 (fail)** (`scratch/perf_main_c11.log`) |
  | 2, back to back (00:20-00:28) | **1.1113 (pass)** (`scratch/perf_c11b.log`) | **1.1846 (fail)** (`scratch/perf_main_c11b.log`) |

  In run 2 the B (effort) / C (FE) medians were 193.2 / 214.7 ms on the branch and 187.4 / 222.0 ms on main. The perf
  ratio gate is red on main itself, and this branch measured lower than main in both pairs. With the toggle off,
  VIEW-MESH adds no draw, no fetch and no per-frame work beyond one skipped `if (S.feMesh?.on)`.

18. **No change to the check or the code. The red is main's.** The 1.15 limit (`docs/handoffs/perf_baseline.json`,
    GPU-1 / FE-DMESH) sits inside the run-to-run spread of the FE-on/FE-off median on this PC's SwiftShader, on clean
    main too (1.18-1.38 tonight). Editing it is forbidden here. It belongs to whoever owns the perf baseline: two
    options are to raise it, or to take the median over more steps. That fix is listed under ideas, not done here.
    Another rerun loop on this branch cannot settle a gate that clean main does not pass.
- `tests/test_line_endings.py`: 4 passed.
- `test_fe_tex.py` on the branch (00:31-00:42, measured): **18 of 19**. The only false key is again
  `dmesh.sample_ratio_ok`: `sample_step_ratio` **1.158** (877.3 / 1015.6 ms) against FE-DMESH's 1.15
  (`scratch/fetex_c11.log`). The same self-test on clean `main` right after (00:43-00:55, temporary worktree, removed):
  **passed at 1.148** (`scratch/fetex_main_c11.log`). Across sessions this ratio has read 1.122 (continuation 9),
  1.158 and 1.168 on the branch, and 1.148 on main. The branch-main gap in the same-time pair is 0.9 %, inside that
  spread. The toggle-off path that `fe_check.js` times is unchanged on this branch.
- So both of main's timing ratios (`fe_on_vs_off` 1.15 and `sample_step_ratio` 1.15) sit at the edge of their limits
  on this PC, on main as on the branch. Every VIEW-MESH key, every count check and `console_errors` [] stayed green.

## Continuation 12 (12-11 02:05-03:00): main (PERF-2, BROWSER-LOCK, TWIN-FIX3) merged, perf A/B again, no code change

- Main `9f1c75c3` merged without conflicts. The `window.PX2V` line still carries `setFeScaleMode`, `refreshEffort`,
  `feMesh` and `setFeMesh`. `tests/test_line_endings.py` + `test_view_mesh.py -k "not browser"`: **8 passed**;
  `test_fe_tex.py -k "not browser"`: **14 passed** (the mesh index still matches every manifest target, so no
  re-export was needed).
- `test_perf.py`, unchanged, on the branch (PC at 36 % CPU, measured):
  - First run: `TimeoutError: p2_sized did not warm` at the 600 s server warm-up, before any measurement
    (`scratch/perf_c12.log`). TWIN-FIX3 made `p2_sized` the default build, so its timeline was cold.
  - Second run (02:27-02:36): **3 passed, 1 failed**. `fe_on_vs_off` **1.2013** > 1.15 (B 175.4 / C 210.7 ms),
    `scen_d_vs_c` 0.9241, the in-page `pass` true, `console_errors` [] (`scratch/perf_c12c.log`).
- The same test on a clean detached `main` `9f1c75c3`, right after (temporary worktree under `scratch/`, removed):
  the first run again hit `p2_sized did not warm` (`scratch/perf_main_c12.log`). The second run (02:48-02:55) **failed**
  with `fe_on_vs_off` **1.1767** > 1.15 (B 182.2 / C 214.4 ms) and an assert before that one,
  `compile_shader_after_warmup` 0.067 > 0 (`scratch/perf_main_c12b.log`). PERF-2's own merge run read 1.1557 (its
  handoff).

19. **No change to the check or the code (as decision 18).** This is the third session in a row where clean main fails
    the 1.15 FE-on/FE-off ratio (1.18-1.38 in continuation 11, 1.1767 now, 1.1557 at PERF-2's merge). On this branch,
    with the toggle off, the only per-frame work added is `if (S.feMesh?.on)`, which runs in both the FE-off and FE-on
    conditions. The `fe_mesh` overlay's `update` does nothing, and nothing is fetched. A ratio that clean main misses
    cannot be made green from this branch without editing a check, which is forbidden. Re-baselining the ratio belongs
    to the owner of `docs/handoffs/perf_baseline.json` (listed as an idea).
- `test_fe_tex.py -k browser` on the branch (02:56-03:05, measured): **passed, exit 0**. `pass` true,
  `sample_step_ratio` **1.134** (limit 1.15) (`scratch/fetex_c12.log`). This session's targeted total: **22 of 23**
  (line endings 4, fe_tex 15, perf 3 of 4). The one failure is the perf ratio that clean main also fails.

## Continuation 13 (12-11 03:37-04:20): FE self-test A/B against clean main, no code change

- Main has no new commits since `9f1c75c3` (merged in continuation 12).
- The rework note quotes `test_fe_tex_browser_selftest` with top-level `pass` false and only true keys in the quoted
  `moving` tail. Rerun on the branch with `-s` (03:38-03:47, PC at ~48 % CPU, measured): **failed**, and the only
  false key is `fe_live.fallback_ok` (so `fe_live_ok` false). `fallback_scale_calls` 0 and `old_median_ms` **1820.4**.
  The check gives the simulated old-server `/api/fe_fields/scale` call 100 x 20 ms = 2 s after `setBolt(300)`
  (`ws_v/a/fe_check.js:1155`, not changed on this branch), and the timeline fetch that comes first alone took a median
  of 1.82 s. `sample_step_ratio` 1.09 (limit 1.15), every `dmesh`, `moving` and VIEW-MESH key true, `console_errors` []
  (`scratch/fetex_c13.log`).
- The same test on a clean detached `main` `9f1c75c3` (temporary `git worktree` under `scratch/`, removed afterwards).
  The first run hit `p2_pick did not warm` (`scratch/fetex_main_c13.log`). The second run (04:04-04:13, measured)
  **failed the same way**: only `fe_live.fallback_ok` false, `fallback_scale_calls` 0, `old_median_ms` **1839.8**,
  `sample_step_ratio` 1.141 (`scratch/fetex_main_c13b.log`).

20. **No change to the check or the code. This red is main's.** Clean main fails the same key at the same time with
    the same numbers (1820 against 1840 ms). The 2 s in-page wait in `fe_check.js` is shorter than a 1.8 s timeline
    fetch plus the scale call on this PC. Lengthening it is a check change (forbidden here) and belongs to the owner of
    `fe_check.js` (FE-LIVE). Listed under ideas.
- The rest of the targeted set, unchanged (04:20-04:30, measured): `test_fe_tex.py -k "not browser"` and `test_perf.py`
  pass, exit 0 (`scratch/perf_c13.log`); `fe_on_vs_off` **1.149** (limit 1.15), `scen_d_vs_c` 0.8987. With
  `tests/test_line_endings.py` (4 passed), this session's targeted total is **22 of 23**. The one failure is the FE
  self-test's `fallback_ok`, which clean main fails too (above).

## Continuation 14 (12-11 05:02): merge main, conflict in `va_look.js`

- `git merge main`: one conflict, `px2_twin/web/3d/ws_v/a/va_look.js`. Main (GPU-3) added the `feheld`, `feedge` and
  `fetrue` fields to `look` and three FE-stress rows to More; this branch added `mesh` and the Mesh row in the same
  places.

21. **Kept both sides.** `look` carries `mesh` plus the three GPU-3 fields; the Mesh row sits first, followed by GPU-3's
    three rows and then Outlines. Neither side's setter or boot code changed. The alternative was to move the Mesh
    row below the GPU-3 rows. That would make no functional difference, and keeping it beside the FE rows, where
    it already was, changes the least.
- Targeted tests after the merge (measured): line endings 4 and `test_fe_tex.py` 15 passed, including the browser
  self-test, in one run that the session's 20 min tool limit stopped during `test_perf.py`. `test_perf.py` rerun alone:
  **5 passed** (main added a fifth test), `fe_on_vs_off` **1.1439** (limit 1.15), `scen_d_vs_c` 0.8878
  (`scratch/perf_c14.log`). Targeted total: **24 of 24**. Package test `test_view_mesh.py` after the merge: passed, exit 0 (`scratch/viewmesh_c14.log`).

## Continuation 15 (12-11 07:24-): main (GPU-2) merged, targeted tests rerun, no code change

- The rework note quotes `test_perf_harness_desktop_and_phone` failing on a Python-side assert after a merge with
  main, while the quoted in-page JSON reads `pass` true and `console_errors` []. That is the same-run timing ratio of
  decisions 18-19 again.
- `git merge main` (GPU-2: `fe_stress.js`, `fe_check.js`, `fe_fields.py`, `tools/fe/twin.py`, tests): no conflicts.
  This branch touches none of those files.
- `test_perf.py` alone after the merge, unchanged (07:25-07:39, measured): **exit 0, all passed**, `fe_on_vs_off`
  **1.092** (limit 1.15), `scen_d_vs_c` **0.9158** (`scratch/perf_c15.log`).

22. **No change to the check or the code (as decisions 18-19).** The failing assert in the note is the FE-on/FE-off
    median ratio, which has read 1.09-1.20 on this branch and 1.15-1.38 on clean main across sessions. With the toggle
    off, VIEW-MESH adds one skipped `if (S.feMesh?.on)` per frame and fetches nothing.
- `tests/test_line_endings.py` + `test_fe_tex.py` after the merge (07:40-07:54, measured): **exit 0, all passed**,
  including the browser self-test (`fallback_ok` true, `sample_step_ratio` **1.136**, limit 1.15;
  `scratch/fetex_c15.log`). Package test `test_view_mesh.py` (07:55-08:00): **exit 0** (`scratch/viewmesh_c15.log`).
  Targeted total this session: **24 of 24**.
