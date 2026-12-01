# PX2 3D viewer (VIS-01 skeleton)

Served by the existing local app (`px2-twin serve`, FastAPI mount `/web`). Open
`http://127.0.0.1:<port>/web/3d/index.html`, or the **3D** button in the main app
(`/#3d`, the viewer runs in an iframe with `embed=1` and the preset selected in the sidebar).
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
| `meshes/` | git-ignored mirror of `data/meshes/<id>/` (`python -m tools.mesh_pipeline --mirror-only`) |

## Geometry

`tools/mesh_pipeline.py` converts the CAD STEP (default `<onedrive_px2>/STEP/PX2.STEP`, 2026-11-15)
to `data/meshes/<id>/px2.glb` + `parts.json`: one node per CAD occurrence named
`<product>#<occurrence>`, vertices baked in frame B mm. The frame is checked: the cam axle
dowel `6X25` must land on the snapshot's `load_pose.axle_B` within 0.05 mm, or the manifest
says FAIL. Materials are name rules (`assumed`); VIS-02 replaces them with the CAD's.

## URL parameters

| Param | Effect |
|---|---|
| `preset` | preset passed to `POST /api/run` (default `cad_baseline`, which matches PX2.STEP) |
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
nearest computed sample.

CORE-04 has since published contract v1.0.0 (`docs/core/cycle_contract.md` on `task/CORE-04`,
in audit at the time of writing). It differs from this draft: `POST /api/cycle`, samples
interpolated in u with `source`/`provenance`/`basis` on every value, part poses as
pivot + angle, and limb/string shapes. A GET on that endpoint returns 405, so the viewer keeps
using the draft adapter until VIS-03 switches the reader to v1.

Validation flags: every sim is shown `not validated` until CORE-05 provides the audit registry.

## Overlays

| Key | Draws | Status |
|---|---|---|
| `frame` | frame B axes, 10 mm grid, 50 mm scale | on |
| `contacts` | contact points from the contract frame | when the frame has contacts |
| `forces` | force vectors, 0.05 mm per N | when the frame has forces |
| `simlines` | simulated lines and points (limbs, string, pins) | when the frame has them |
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
```
