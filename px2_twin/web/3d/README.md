# PX2 3D viewer (VIS-01 skeleton, TWIN-2 contract v1 reader and playback)

Served by the existing local app (`px2-twin serve`, FastAPI mount `/web`). Open
`http://127.0.0.1:<port>/web/3d/index.html`, or the **3D** button in the main app
(`/#3d`, the viewer runs in an iframe with `embed=1` on the run the 2D panels show: same preset
and same sidebar overrides; it reloads when "Run Twin" is pressed while it is open, and the bar
says `preset X + N overrides`).
No network access: three.js r170 and its addons are vendored in `vendor/three/` (see `VENDOR.md`).

## Files

| File | Role |
|---|---|
| `index.html` | layout, import map onto `vendor/three/` |
| `viewer.js` | scene, part tree, orbit, picking/selection, timeline, read-outs, force hover/pin, badges, notes, self-test |
| `looks.js` | realistic (PBR: brushed aluminium, steel, GFRP, Dyneema, iglidur, TPU) and engineering (flat colour per material class + edges) |
| `overlays.js` | overlay registry and the default overlays (below) |
| `cycle.js` | contract v1 reader (`readV1`, `V1_READS` field list), the VIS-01 draft adapter (fallback), timeline lookup |
| `playback.js` | play / pause, speed, loop, keyboard; blend between two samples for drawing only |
| `checks/render_checks.py` | headless Edge/Chrome over CDP: one screenshot per claimed feature into `docs/show/checks/` plus `render_checks.json` |
| `test_viewer3d.py` | pytest: mesh manifest, frame check, materials, offline serving, import map, in-browser self-test |
| `meshes/` | the mesh set the app serves: a committed, byte-identical copy of `data/meshes/<id>/` (see "Mesh set") |

## Geometry

`tools/mesh_pipeline.py` converts the CAD STEP (default `<onedrive_px2>/STEP/PX2.STEP`, 2026-11-15)
to `data/meshes/<id>/px2.glb` + `parts.json`: one node per CAD occurrence named
`<product>#<occurrence>`, vertices baked in frame B mm. The frame is checked: the cam axle
dowel `6X25` must land on the snapshot's `load_pose.axle_B` within 0.05 mm, or the manifest
says FAIL. Materials are name rules (`assumed`); VIS-02 replaces them with the CAD's.

## Mesh set

The app only mounts `px2_twin/web/`, so the viewer loads `/web/3d/meshes/<id>/`. That folder is
committed, so a fresh clone shows the 3D view with no command to run; git stores the identical
files once. `python -m tools.mesh_pipeline` rewrites both places; `--check-mirror` and
`test_served_mesh_copy_is_tracked_and_identical` fail if they differ. The viewer looks at
`/meshes/` first: once the API mounts `data/meshes` there (request to CORE), the copy can go to
`_archive/`.

## URL parameters

| Param | Effect |
|---|---|
| `preset` | preset passed to `POST /api/run` (default `cad_baseline`, which matches PX2.STEP) |
| `overrides` | URL-encoded JSON of parameter overrides, passed to `POST /api/run` as is and named in the bar and the Notes |
| `aa` | `0` switches MSAA off (software WebGL) |
| `look` | `realistic` \| `engineering` |
| `view` | `iso`, `side`, `top`, `front`, `rear` |
| `zoom`, `pad` | frame the camera on a node (`NutV2#1`) with padding in mm |
| `hide` | comma-separated product or assembly names to hide |
| `sel` | select a node |
| `phase`, `k`, `u` | timeline position: phase key and frame index, or u in [0, 1] |
| `ov` | comma-separated overlays to switch on |
| `contract` | `draft`: use the VIS-01 draft adapter instead of contract v1 |
| `mesh` | mesh set id (default: newest in `meshes/index.json`) |
| `embed` | iframe mode used by the main app |
| `selftest` | runs the in-page self-test and writes JSON into `<pre id="selftest">` |

`window.PX2V` exposes the state (`S`), `select`, `setView`, `pickAt`, `setU` for the checks, and (TWIN-2)
`readouts()` (what the read-out shows, as data: sample index, u, phase, segment, every scalar and force
with value, unit, provenance, basis, source and the text shown), `sampleIndex()` (index of the payload
sample whose numbers are on screen), `setSample(i)`, `playback`, `pinForce(id)`.

## Cycle contract v1 (TWIN-2)

The viewer reads contract v1 (`docs/core/cycle_contract.md`): `POST /api/cycle` with the same preset
and overrides as `/api/run`, `n` 241 samples uniform in u, shapes included (`V1_READS.request` in
`cycle.js`; about 3.2 MB, 2.4 to 3.4 s once the engine has the run cached). `/api/run` is still
called first: it gives the checks, the design (limb-width note) and the draft fallback, and warms
the engine cache the cycle call reuses.

`readV1()` copies payload values as they are; nothing is rounded, clamped or interpolated in the
reader. `V1_READS` in `cycle.js` lists every field the reader uses; `checkV1Payload()` checks them on
load (problems go to the Notes) and `test_v1_payload_has_every_field_the_reader_reads` checks the same
list on the payload the viewer loads by default.

| Contract item | Shown as |
|---|---|
| sample scalars, forces (value) | read-out under the timeline: value of **one payload sample**, the nearest to the cursor, with its provenance chip and basis |
| `segments` with `simulated: false` (stow.return_cocked, launch, after_shot) | hatched "no simulation" zone on the timeline; read-out badges `no simulation` and `ASSUMED · not simulated` with the segment description |
| `basis` `mirrored` / `held` / `adapter` | lines dashed and labelled with the reason and an `assumed` chip; points amber, labelled `held` / `adapter`; arrows amber and translucent; the word next to the value in the read-out |
| `shapes` (limbs, string halves, cables, bushing outlines) | `simlines` overlay |
| pose origins of lever, midarm, carriage, nut, sear, trigger, cam_left, limb_tip_left; nock (string_x_B, string_z_B at y = 0) | `simlines` points (the right side is shown by its mirrored shapes) |
| `forces` with point and direction | 3D arrows (`forces` overlay) |
| `hand_on_lever`, `trigger_finger` (value only in the contract) | read-out only, "no arrow: value only" |
| `contacts` (active, with a point) | `contacts` overlay |
| `seams` | red ticks on the timeline, tooltip with every jump (kept, never smoothed) |
| `missing`, `notes` | collapsible list under the read-out |
| `validation` | audit badges per sim: audited only if status `audited` and audit and chain current; otherwise `not audited · not validated` |

Playback: Play / Pause (button or space), ◀ ▶ (or the arrow keys) by one sample, speed 0.25× to 4×,
loop. u is a presentation scale, not time: at 1× the cycle lasts 20 s. Between two samples of the
same segment, points, lines and arrows are blended for drawing (`blendFrame` in `playback.js`); the
numbers, labels and hover tips are the nearest sample's (TWIN-PLAN 3.2-2). Across a segment boundary
nothing is blended, so a seam stays a jump. Phase chips under the timeline (and the bands) jump to
the first sample of a phase.

Force arrows: shaft + cone, length = |F| x scale, one scale for every arrow (default 0.02 mm/N, chosen
in the panel: 0.005 to 0.1 mm/N). The legend arrow next to the 50 mm scale bar has the same scale and
a round value (the 1-2-5 force nearest 40 mm: 2000 N at 0.02 mm/N). Colour = body the force acts on
(`on`): carriage red, cams blue, nut yellow, trigger purple, lever green; amber translucent = not a sim
output at that point. Hover an arrow for value, unit, provenance; click to pin its label (or click the
force in the read-out). Arrows shorter than 0.05 mm (a 0 N friction) are not drawn.

### Draft adapter (fallback)

`adaptRunToDraft()` (VIS-01) builds the older draft structure from `/api/run`. It is used only when
`POST /api/cycle` fails or with `?contract=draft`, and the self-test still runs its checks (frame
counts and raw values against `/api/run`, the replayed Return marked assumed). It re-indexes sim
samples only and never interpolates. What it marks as assumed:

| Item | Shown as |
|---|---|
| Return phase (stow_kinematics samples replayed backwards) | badge `ASSUMED · not simulated`, every value chip `assumed`, band tooltip, amber points |
| −Y limb and −Y string half (mirror of the +Y solution) | dashed lines, each labelled `mirror of +Y (symmetry assumed)` with an `assumed` chip |
| XZ results placed at y = 0 | point labels `· y = 0 assumed`, and the line "Drawn by assumption" under the readout |
| XY results drawn at CAD heights | the same line under the readout |
| Catch, launch, after-shot | `no simulation` |

Contract v1 differs from the draft: catch.unstow is stow_kinematics run backwards and counts as
`sim` there (quasi-static kinematics), the unsimulated motion is stow.return_cocked.

Audit badge: `auditState()` in `cycle.js` is the only reader. It fails closed: no registry, no
entry for the sim, or anything but `audited === true` gives `not audited · not validated`. An
audited sim reads `audited · not validated`. The viewer never calls a simulation "validated":
that word is for physical tests.

## Overlays

| Key | Draws | Status |
|---|---|---|
| `frame` | frame B axes, 10 mm grid, 50 mm scale bar (white on the dark look, dark on the light one) | on |
| `contacts` | contact points from the contract frame | when the frame has contacts |
| `forces` | 3D force arrows, one scale (default 0.02 mm/N) with a legend arrow; hover / pin labels | on, when the sample has a force with a point and a direction |
| `simlines` | sim lines and points (limbs, string, pins): solid = computed, dashed = assumed | when the frame has them |
| `checks` | check badges for the sims of the current frame | on |
| `provenance` | provenance chips on every number | on |
| `stress` | stress / pressure colouring | unavailable: no field in the contract yet (VIS-04) |

An overlay registers `{key, label, available(), update(frame), onToggle(on)}`; `available()`
returning `{ok: false, reason}` greys the toggle and shows the reason.

## Pose check

On load the viewer compares the simulated full-draw cam axle (contract v1: `cam_left` pose origin at
the sample with the largest `draw_mm` where that pose is `sim`; draft: last `draw` frame,
`cam_axle_pY_B`) with the CAD `6X25` axle bbox centre and shows the distance in the notes. It
warns above 1.0 mm: the meshes are not yet driven by the simulation (VIS-03), so overlays sit on
the CAD only when the preset and the export describe the same build.

## Checks

```
python -m pytest -q px2_twin/web/3d/test_viewer3d.py
python -m px2_twin.web.3d.checks.render_checks       # starts its own server; --url to reuse one
python -m px2_twin.web.3d.checks.render_checks --backend d3d11   # same steps on the PC's GPU
```

The pytest browser test runs the in-page self-test (TWIN-2 steps under `v1` in its JSON: read-outs
equal to a fresh copy of the payload at three samples, numbers from one sample between two samples,
"no simulation" on each unsimulated segment, arrow marks, legend length per N equal to every arrow's
at two scales, hover and pin, Play, speed, loop, keys, phase chips), which drives the real listeners with pointer,
click and key events: orbit drag, click-pick, look buttons, overlay checkboxes, slider. It fails
if any of them is dead. `render_checks.py` does the same from outside with CDP mouse input and
saves the screenshots. It was written for the draft (it reads `S.run.sims` and draft scalar names
such as `N_nut_sear_N`, `hook_N`): those steps fail on the v1 page until the script is moved to v1
or loads its pages with `contract=draft`. TWIN-2 did not change it (not in its file list).

A headless Edge with a new profile signs in with the Windows account and, 10 to 25 s after
start, opens tabs of its own (sync dialog, a synced extension's page). The viewer's tab is then
hidden: no frame is produced and every CDP mouse move returns after exactly 5.0 s (a 12-move
drag: 65.2 s) while the page sits idle. Both harnesses therefore start the browser with sync,
implicit sign-in and extensions off; `render_checks.py` also switches on CDP focus emulation and
fails any step taken on a hidden page. Rendering itself is slow only on the software rasteriser
(SwiftShader, 1600×1000 with MSAA: about 1.3 s per frame on a loaded Winder; 0.02 s per mouse
move on the GPU).
