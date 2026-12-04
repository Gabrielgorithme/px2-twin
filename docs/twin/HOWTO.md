# The PX2 3D twin: how to

Everything runs locally on the PC, served by the same FastAPI app as the 2D panels. Nothing is published. Run all
commands from the repository root with the project's Python (`C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`,
written `python` below; Windows blocks pip's `.exe` shims, so always `python -m ...`).

## Start it

```
python -m px2_twin.cli serve              # same as: px2-twin serve   (http://127.0.0.1:8765, --port to change)
```

- Open `http://127.0.0.1:8765/` and press **3D view**: the twin of the Prototype 2 pick (build `p2_pick`) opens,
  in shot mode. If you changed the preset or a sidebar knob in the 2D panels, the 3D view shows that run instead
  (its bar says `preset X + N overrides`); go back to the default preset with no override to get the twin again.
- Or open the 3D page alone: `http://127.0.0.1:8765/web/3d/index.html?build=p2_pick`. Without `?build` it is the
  preset view (`?preset=cad_baseline`, the CAD export's build).
- First start: the server prepares `p2_pick` in the background (about a minute cold: run_build, the shot's static
  family, the string table). The page shows each step in its loading card and waits. Later starts read
  `scratch/twin_cache/` and take seconds. A changed bolt mass or string EA is one API call (one to six seconds).
- Something wrong: the card says what, in plain words, and what to do (server not answering, mesh set missing,
  unknown build, a sim error); the raw error is under "details", the server's console has the trace.
- On a phone: same address over the LAN or the tunnel. Under 768 px wide the parts tree and the panels become
  drawers (**☰ Parts**, **Panels ☰**), the read-outs fold (tap **read-outs**), one finger orbits, two fingers
  zoom and pan, a tap selects a part.

Camera: **Hero** (three-quarter), **Side**, **Top**, **Trigger** (nut, sear and trigger close-up), **Cam** (left
cam close-up) move smoothly; **follow bolt** makes the camera ride with the bolt during the shot (orbit and zoom
still work). The URL keeps the older fixed views (`?view=iso|side|top|front|rear`, `?zoom=<node>&pad=<mm>`).
All URL parameters: `px2_twin/web/3d/README.md`.

## After a CAD change: the mesh set and the part map

The 3D parts are a mesh set made from a STEP export of the assembly, plus a part map that tells the viewer which
CAD nodes are the lever, carriage, cams and so on and where each one sits in the export.

1. Export the assembly from SolidWorks as STEP (AP214, mm) in the **Load** configuration and pose, to
   `OneDrive\PX2\STEP\PX2.STEP` (the default path) or anywhere else.
2. Rebuild the mesh set (writes `data/meshes/<id>/px2.glb` and `parts.json`, and the copy the app serves under
   `px2_twin/web/3d/meshes/`):
   ```
   python -m tools.mesh_pipeline                      # the default STEP
   python -m tools.mesh_pipeline --step <file.STEP>   # another export
   python -m tools.mesh_pipeline --check-mirror       # exit 1 if the served copy differs from data/meshes
   ```
   The frame is checked on the way: the cam axle dowel `6X25` must land on the CAD snapshot's axle within 0.05 mm,
   or `parts.json` says `FAIL` and the badge in the viewer turns red. Materials are name rules in
   `tools/mesh_pipeline.py` (`material_for`); a new part name may need a rule.
3. Rebuild the part map for the new mesh id:
   ```
   python -m tools.twin_partmap --mesh <id>                    # writes px2_twin/web/3d/twin/partmap_<id>.json
   python -m tools.twin_partmap --mesh <id> --preset <preset>  # when the export is another build than cad_baseline
   python -m tools.twin_partmap --mesh <id> --check            # exit 1 if the committed map is stale
   ```
   Renamed parts in the new export: edit `NAME_TABLE` in `tools/twin_partmap.py` (the only place CAD names live).
   A part the tool cannot place within its tolerance is written `animated: false` with the reason and shows
   `not animated` in the tree; it does not fail.
4. Check: `python -m pytest -q px2_twin/web/3d tests/test_twin_partmap.py`, then open the viewer; the badge says
   `geometry: CAD of <date> (mesh set <id>) matches this build` when the map's preset is the one shown.
5. Commit `data/meshes/<id>/`, `px2_twin/web/3d/meshes/` and the part map together (the served copy is committed on
   purpose: a fresh clone shows the 3D view with no command to run). The viewer opens the newest set in
   `meshes/index.json`; `?mesh=<id>` picks another one.

## Add an effort row

The colours are utilisation = stress / allowable, one row per checked feature, in `px2_twin/effort/rows.json`
(handoff rows) or `rows_hand.json` (TWIN-12 hand rows, written by `python docs/twin/hand_rows.py`). The viewer
computes nothing: it shows what the API's effort block says.

1. Take the stress and its load from a handoff or an FE result file that is already in the repository; the row
   copies the source's own numbers, it never re-derives them.
2. Add the row next to its part's rows. Fields: `id` (unique), `part` (an effort part, e.g. `cams`),
   `contract_parts`, `cad_products` (regular expressions on CAD product names: these decide which 3D parts take the
   colour), `check` (what is checked, in words), `load` (one of the sim loads listed under `loads` at the top of
   the file, e.g. `Tp_N`), `mode` (`scaled`: stress = k |load|^n; `cases`: only at the source's named states),
   `k`, `n` (the source's exponent: 1 linear, 0.5 Hertz line contact), `stress_unit`, `allowable`,
   `allowable_basis`, `material`, `source_file`, `source_key`, `tag` (`simulated` / `assumed` / `measured`),
   `valid_for`, `active` (false = superseded row kept as a reference, never colours), `note`, and `derive`, which
   tells `px2_twin/effort/test_effort.py` how to re-derive `k` from the source file.
3. A part that had no model is listed under `no_model` with its reason: take it off that list once the row covers
   it (`test_effort.py` checks that every CAD product is either coloured by an active row or listed grey).
4. Run `python -m pytest -q px2_twin/effort tests/test_twin_consistency.py px2_twin/twin` (every `k` re-derived from
   its source, every source case reproduced, the API equal to the model), then reload the viewer: the part takes
   its colour and its panel lists the row with the source file.

## Add a build

A build is one JSON file in `data/twin/builds/` that `px2_twin/twin/build.py` (`run_build`) runs through every sim.

1. Copy the closest build (`p2_pick.json`) to `data/twin/builds/<name>.json` and change `name`, `label`, `note` and
   the values that differ (`preset`, `cad_snapshot`, `cam`, `length_kink_y`, the latch and lever data files
   `<name>_latch_spec.json` / `<name>_lever_profile.json` if they change). Every value keeps its `source` and
   `provenance`. File names ending in `_latch_spec` or `_lever_profile` are data, not builds.
2. Run it once: `python -m px2_twin.twin.build <name>` (warms the cache and prints a summary; about 70 s cold, the
   result is cached in `scratch/twin_cache/`).
3. The API lists it at once (`GET /api/twin/builds`) and the viewer's **Build** selector shows it; open it with
   `/web/3d/index.html?build=<name>`. The server warms only `p2_pick` at start; another build warms on first use
   (the loading card shows its progress).
4. If the build must reproduce a handoff, add a test next to `px2_twin/twin/test_build.py` that reads the handoff's
   numbers from its file (never typed in) and compares.

## Checks

```
python -m pytest -q px2_twin/web/3d                                             # viewer, shot, effort, TWIN-11 (desktop and 390 x 844)
python px2_twin/web/3d/checks/render_checks.py --backend d3d11                  # screenshots and checks on the GPU
python px2_twin/web/3d/checks/render_checks.py --backend d3d11 --size 390x844   # the same on a phone-sized page
```
