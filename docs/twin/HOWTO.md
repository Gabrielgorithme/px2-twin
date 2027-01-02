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

## Play: the lever and the trigger by hand (TOY-SHELL .. TOY-POLISH)

Play is a second mode beside the timeline, off by default. Open it with `?play=1` in the address
(`/web/3d/ws_v/a/index.html?build=p2_sized&play=1`) or with **More > Modes > Play**; **Timeline** on its strip goes
back. Without `?play=1` the page loads no Play file and looks as before. The flag is never remembered: the page always
opens on the timeline.

You drag the cocking lever and the trigger and the sims' forces answer: the lever snaps back when you let go, the latch
catches at the rear stop, the trigger is pushed back by the string until you pull it past the break, then the shot
sim's own run is replayed in slow motion. The lever and the trigger are live models in the page (fixed 50 µs and 10 µs
steps on tables baked from the sims); everything from the break on is a replay of the sims' runs.

Controls

- Mouse or one finger on the lever or the trigger: grab, drag, let go. A finger may land up to 22 px beside the
  part (44 px touch targets). One finger anywhere else orbits, two fingers zoom and pan, as on the timeline. The cursor
  shows a hand over a part you can grab and a closed hand while you hold it; the part keeps its usual outline.
- The folding handle too: drag its grip to fold it or bring it down. Let go between the ends, it goes to the nearer one;
  with the lever out it stops before the lever. Folded by hand, it stays folded until you unfold it or press Reset.
  Untouched, the lever's swing folds it, as on the timeline. A display rule: no force and no hand feel is simulated.
- Strip buttons: **Reset** (back to rest, lever stowed), **Half draw** (lever held at half the draw), **Cocked**
  (latched, lever stowed), **Ready** (cocked with the chosen bolt on the rail). They are teleports, not motions.
- **real time** (strip, beside the launch time): one click puts the lever, the trigger and the shot at 1× (real
  time: the shot then lasts a few ms on screen, the ring-down about a tenth of a second); a second click puts back the
  slow-motion settings you had. `?stime=1` in a link does the same for the shot.
- After a shot, the lever can be grabbed again as soon as the bolt has left (the ring-down or the settle): the grab
  ends the replay at rest, uncocked, and you cock and shoot again without reloading the page.
- The sear turns with its simulated angle (marked "sim angle", like the trigger): the part map leaves it static
  because its CAD outline is 0.73 mm off the sim's profile at worst.
- Keys: **Escape** lets go of the part you hold (otherwise Escape does what it did), **R** resets to rest. The
  timeline's keys (Space, the arrow keys) do nothing in Play and work again after leaving it. Leaving Play puts the
  timeline back exactly where it was (same point, and playing again if it was playing).
- The first time, one line under the lever says what to do; it goes at the first grab and is not shown again in
  that browser.
- The strip's **?** holds Play's tools: **Save session** (a file with the event lists and the final state),
  **Replay session…** (reads such a file, replays it and says whether it reproduced the saved state bit for bit),
  **Copy link** (this page with the start point and the settings: build, `play`, `toystart`, `toytime`, `ttime`,
  `stime`, `bolt`, `ea`, `haptic`; nothing else), and, on a device that can vibrate, the **haptic tick** switch.
- `?haptic=1`: a 12 ms vibration at the catch and at the break, on a device with `navigator.vibrate` (a phone). Off
  by default; it changes no number and draws nothing.
- `?toystart=rest|half_draw|cocked|ready`, `?toytime=20` (lever free flight 1/20×), `?ttime=auto|100|20|1`,
  `?stime=400` (shot 1/400×), `?bolt=250`, `?ea=300`: what a Play link carries; `?toylite=1`: lite drawing.

What the markers mean (click or tap one for the explanation; nothing else is written on the screen)

- **≈** beside a chip, a gauge or a HUD row: an assumption or a reduced model is in play right now (the latch's
  "no model" stretches, what plays after the break, the release seam, how far to trust the efficiency).
- **!** beside the stow-stop energy or after a shot: something there is not modelled (the stop itself, the bow's
  motion after the end of the sim's run).
- **?** at the end of the chips: what is live in Play, its sources, and the tools above; **?** beside Load bolt: why
  no bolt can go on the rail now.
- The gauges at the lever's grip and at the trigger: the hand or finger force now (live model), the sims'
  quasi-static value at that angle, and the limit; "virtual hand" (assumed) explains how the part follows you.

How far Play is from the full sims (TOY-ACC)

- **accuracy** in the strip opens the accuracy card. For the state on screen it lists:
  - each model in use (table, reduced model, replay or assumption);
  - its source sim and version, and whether that sim was audited;
  - its tested bounds (T-grid, T-step, reduced against full; T-port is "not recorded in the pack": the toy tests check it);
  - the integrator and its step;
  - whether the state is inside the model's valid range;
  - the physics time per frame on this device;
  - the live energy ledger with its residual.

  The lever and trigger entries say in words what the assumed inertias change: held values come from the sims'
  statics; the inertias only change the speed. Everything in the card is read from the packs' manifests or the live
  state. Escape or a click outside closes it.
- Each assumption active now has one quiet marker at its place:
  - virtual hand;
  - stop not modelled;
  - unloaded lever;
  - latch kinematic rule;
  - friction-held band;
  - release replay not coupled;
  - dry-fire settle;
  - lever-chain stress not direction-true;
  - BAL-03 upper estimate.

  Click a marker for its explanation.
- `PX2V.toy.readouts()` lists every number Play shows (strip, gauges, HUD, effort, FE) with its value, unit,
  provenance (simulated or assumed; nothing in Play is measured), basis and source.
- How far Play is from the timeline, sample by sample, with each difference and its cause: `docs/handoffs/TOY-ACC.md`.
  The proof is `test_toy_accuracy.py`: it walks Play through the whole cycle with `toy/agree_walk.js` and fails on any
  difference that is not in that table.

Tests (from the repository root, one at a time; they use the session server of `px2_twin/web/3d/conftest.py`):

```
python -m pytest -q px2_twin/web/3d/test_toy_polish.py     # touch, phone layout, keys, hint, session replay, link, haptic
python -m pytest -q px2_twin/web/3d/test_toy_shell.py px2_twin/web/3d/test_toy_lever.py px2_twin/web/3d/test_toy_latch.py
python -m pytest -q px2_twin/web/3d/test_toy_trigger.py px2_twin/web/3d/test_toy_shot.py px2_twin/web/3d/test_toy_loads.py
python -m pytest -q px2_twin/web/3d/test_toy_accuracy.py   # accuracy card, markers, read-outs, agreement walk
```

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
   python -m tools.twin_partmap --mesh <id> --build p2_sized   # a CAD resync: writes px2_twin/web/3d/twin/partmap_<id>.json
   python -m tools.twin_partmap --mesh <id>                    # an old export of cad_baseline
   python -m tools.twin_partmap --mesh <id> --preset <preset>  # when the export is another build than cad_baseline
   python -m tools.twin_partmap --mesh <id> --check            # exit 1 if the committed map is stale
   ```
   With `--build <build>` the map also gets the carriage's plastic sliders as parts of their own, along their slots
   (`tools/twin_cushions.py`); it stops with an error if it finds none.
   Then the contact rules of the small parts no simulation poses (bolt-hold arm, trigger plunger, springs), which read
   that map: `python px2_twin/web/3d/checks/small_movers.py --mesh <id>` writes `twin/movers_rule_<id>.json`. Without it
   they stand still again; `px2_twin/web/3d/test_small_movers.py` fails for a served set that has none.
   Renamed parts in the new export: edit `NAME_TABLE` in `tools/twin_partmap.py` (the only place CAD names live).
   With `--build` the cam's holes come from its current export (`CAM_FACES_DEFAULT` in the tool); after a CAD change
   that moves them, export the cam's faces again and set it there, or pass `--cam-faces <file>`.
   If a part that must move (lever, midarm, carriage, nut, sear, trigger, cams, limb tips) cannot be placed within the
   tolerance, the tool names it with its residual, writes no map and ends with an error. `--allow-still <part> "<reason>"`
   lets it stand still and writes the reason into the map.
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

## Measured points

Readings taken on the real bow go in `data/twin/measured_points.json`, one line per reading. While the list is empty the
page shows nothing; no simulation reads the file. Reload the page after a change.

```json
{"points": [
  {"kind": "draw_force", "draw_mm": 100, "force_N": 170, "way": "pull", "date": "2027-01-10", "tool": "luggage scale"},
  {"kind": "hand_force", "force_N": 92, "date": "2027-01-10", "tool": "luggage scale"},
  {"kind": "bolt_speed", "bolt_gr": 190, "speed_mps": 43.2, "date": "2027-01-10", "tool": "chronograph"}]}
```

- `draw_force`: the pull on the string, with the string `draw_mm` behind its rest position. Shown on the draw curve: a dot
  while drawing (`"way": "pull"`), a ring while letting down (`"let_down"`).
- `hand_force`: the highest force on the lever, at the ArmSpacer grip. `bolt_speed`: one bolt weight, m/s.
- `note` is free text; `build` is needed only for another build than `p2_sized`. A scale reading in kg: multiply by 9.81.
- Click the draw force, hand force or bolt speed on the page: the note lists the readings with their difference from the
  page's value. A draw force read past about 103 mm (where the page's draw phase ends) is drawn on the curve, but its
  difference is not given yet. A line that breaks the format is left out and named there.

The same click shows each main output's likely range. After a change to the build, the note says the ranges are out of
date: `python -m docs.twin.RANGES.study` works them out again (move the old `docs/twin/RANGES/runs.json` to `_archive/`
first; about 15 builds, half an hour).

## Checks

```
python -m pytest -q px2_twin/web/3d                                             # viewer, shot, effort, TWIN-11 (desktop and 390 x 844)
python px2_twin/web/3d/checks/render_checks.py --backend d3d11                  # screenshots and checks on the GPU
python px2_twin/web/3d/checks/render_checks.py --backend d3d11 --size 390x844   # the same on a phone-sized page
```
