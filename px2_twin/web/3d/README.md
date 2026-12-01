# PX2 3D viewer (VIS-01 skeleton)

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
| `viewer.js` | scene, part tree, orbit, picking/selection, timeline scrubber, badges, notes, self-test |
| `looks.js` | realistic (PBR: brushed aluminium, steel, GFRP, Dyneema, iglidur, TPU) and engineering (flat colour per material class + edges) |
| `overlays.js` | overlay registry and the default overlays (below) |
| `cycle.js` | cycle contract reader and the draft adapter |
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
| `mesh` | mesh set id (default: newest in `meshes/index.json`) |
| `embed` | iframe mode used by the main app |
| `selftest` | runs the in-page self-test and writes JSON into `<pre id="selftest">` |

`window.PX2V` exposes the state (`S`), `select`, `setView`, `pickAt`, `setU` for the checks.

## Cycle contract (draft)

The viewer reads one structure (format at the top of `cycle.js`). `loadCycle()` tries
`GET /api/cycle` and accepts the answer only if it carries `contract: "px2.cycle"`; otherwise
`adaptRunToDraft()` builds the draft from `/api/run`. The adapter re-indexes simulation samples
only: it never interpolates and never invents a frame. Phases with no simulation (launch,
after_shot) keep zero frames and the timeline shows "no simulation". Scrubbing snaps to the
computed sample that owns the slot under the cursor; every sample is reachable (slider step
`any`, arrow keys and the ◀ ▶ buttons move by one sample).

What the draft shows that no simulation computed is marked on screen, not only in a list:

| Item | Shown as |
|---|---|
| Return phase (stow_kinematics samples replayed backwards) | badge `ASSUMED · not simulated`, every value chip `assumed`, band tooltip, amber points |
| −Y limb and −Y string half (mirror of the +Y solution) | dashed lines, each labelled `mirror of +Y (symmetry assumed)` with an `assumed` chip |
| XZ results placed at y = 0 | point labels `· y = 0 assumed`, and the line "Drawn by assumption" under the readout |
| XY results drawn at CAD heights | the same line under the readout |
| Catch, launch, after-shot | `no simulation` |

CORE-04 has since published contract v1.0.0 (`docs/core/cycle_contract.md` on `task/CORE-04`,
in audit at the time of writing). It differs from this draft: `POST /api/cycle`, samples
interpolated in u with `source`/`provenance`/`basis` on every value, part poses as
pivot + angle, and limb/string shapes. A GET on that endpoint returns 405, so the viewer keeps
using the draft adapter until VIS-03 switches the reader to v1.

Audit badge: `auditState()` in `cycle.js` is the only reader. It fails closed: no registry, no
entry for the sim, or anything but `audited === true` gives `not audited · not validated`. An
audited sim reads `audited · not validated`. The viewer never calls a simulation "validated":
that word is for physical tests.

## Overlays

| Key | Draws | Status |
|---|---|---|
| `frame` | frame B axes, 10 mm grid, 50 mm scale bar (white on the dark look, dark on the light one) | on |
| `contacts` | contact points from the contract frame | when the frame has contacts |
| `forces` | force vectors, 0.05 mm per N | when the frame has forces |
| `simlines` | sim lines and points (limbs, string, pins): solid = computed, dashed = assumed | when the frame has them |
| `checks` | check badges for the sims of the current frame | on |
| `provenance` | provenance chips on every number | on |
| `stress` | stress / pressure colouring | unavailable: no field in the contract yet (VIS-04) |

An overlay registers `{key, label, available(), update(frame), onToggle(on)}`; `available()`
returning `{ok: false, reason}` greys the toggle and shows the reason.

## Pose check

On load the viewer compares the simulated full-draw cam axle (last `draw` frame,
`cam_axle_pY_B`) with the CAD `6X25` axle bbox centre and shows the distance in the notes. It
warns above 1.0 mm: the meshes are not yet driven by the simulation (VIS-03), so overlays sit on
the CAD only when the preset and the export describe the same build.

## Checks

```
python -m pytest -q px2_twin/web/3d/test_viewer3d.py
python -m px2_twin.web.3d.checks.render_checks       # starts its own server; --url to reuse one
python -m px2_twin.web.3d.checks.render_checks --backend d3d11   # same steps on the PC's GPU
```

The pytest browser test runs the in-page self-test, which drives the real listeners with pointer,
click and key events: orbit drag, click-pick, look buttons, overlay checkboxes, slider. It fails
if any of them is dead. `render_checks.py` does the same from outside with CDP mouse input and
saves the screenshots.

A headless Edge with a new profile signs in with the Windows account and, 10 to 25 s after
start, opens tabs of its own (sync dialog, a synced extension's page). The viewer's tab is then
hidden: no frame is produced and every CDP mouse move returns after exactly 5.0 s (a 12-move
drag: 65.2 s) while the page sits idle. Both harnesses therefore start the browser with sync,
implicit sign-in and extensions off; `render_checks.py` also switches on CDP focus emulation and
fails any step taken on a hidden page. Rendering itself is slow only on the software rasteriser
(SwiftShader, 1600×1000 with MSAA: about 1.3 s per frame on a loaded Winder; 0.02 s per mouse
move on the GPU).
