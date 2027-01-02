# PX2 3D viewer (VIS-01 skeleton, TWIN-2 contract v1 reader and playback, TWIN-7 moving parts, TWIN-9 shot mode, TWIN-10 effort colours, TWIN-11 polish and phone layout)

Served by the existing local app (`px2-twin serve`, FastAPI mount `/web`). Open
`http://127.0.0.1:<port>/web/3d/index.html`, or the **3D** button in the main app
(`/#3d`, the viewer runs in an iframe with `embed=1`). TWIN-11: on the app's default run (preset
`frozen_2026_11_29`, no sidebar override) the button opens the twin build `p2_pick` (`&build=p2_pick`, shot mode);
once the 2D run has another preset or an override, it shows that run as before (same preset and same sidebar
overrides; it reloads when "Run Twin" is pressed while it is open, and the bar says `preset X + N overrides`).
How to start, rebuild the meshes and the part map, add an effort row or a build: `docs/twin/HOWTO.md`.
No network access: three.js r170 and its addons are vendored in `vendor/three/` (see `VENDOR.md`).

## Files

| File | Role |
|---|---|
| `index.html` | layout, import map onto `vendor/three/` |
| `viewer.js` | scene, part tree, orbit, picking/selection, timeline, read-outs, force hover/pin, badges, notes, self-test |
| `polish.js` | TWIN-11: camera presets and eased moves, follow the bolt, lights, ground and soft shadow, first-load card and errors in plain words, panels and drawers, frame-time meter |
| `looks.js` | the realistic look (PBR: brushed aluminium, steel, GFRP, Dyneema, iglidur, TPU), the only one since TWIN-CLEAN-UI |
| `viewcube.js` | TWIN-CLEAN-UI: the view cube (faces, edges and corners give their views; home = hero), replaces the camera buttons except Trigger |
| `overlays.js` | overlay registry and the default overlays (below) |
| `cycle.js` | contract v1 reader (`readV1`, `V1_READS` field list), the VIS-01 draft adapter (fallback), timeline lookup |
| `retry.js` | PLAY-EDGES: a failed request asked again (6 more times, about half a minute), then one plain line on the page |
| `playback.js` | play / pause, speed, loop, keyboard; blend between two samples for drawing only |
| `animate.js` | TWIN-7: moves the CAD meshes with the contract (rigid parts, bent limbs, string tubes) by the part map |
| `twin/partmap_<mesh>.json` | TWIN-3 part map: CAD nodes to contract parts, each part's `cad_pose` in the mesh |
| `test_animate.py` | pytest: expected node positions from `cycle.place_rigid` vs the page's `partMatrix`, limbs, tubes, badge, play-through |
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
| `look` | ignored since TWIN-CLEAN-UI (realistic is the only look) |
| `nocube` | no view cube |
| `slowload` | ms the run is held back (a slow start, for the startup-settings check `ws_v/a/boot_check.js`) |
| `view` | `iso`, `side`, `top`, `front`, `rear` (fixed views, no move); without it the page opens on the **Hero** preset (TWIN-11) |
| `shadows` | `0` switches the soft ground shadow off (it is off by itself on a software rasteriser) |
| `zoom`, `pad` | frame the camera on a node (`NutV2#1`) with padding in mm |
| `hide` | comma-separated product or assembly names to hide |
| `sel` | select a node |
| `phase`, `k`, `u` | timeline position: phase key and frame index, or u in [0, 1] |
| `ov` | comma-separated overlays to switch on |
| `contract` | `draft`: use the VIS-01 draft adapter instead of contract v1 |
| `mesh` | mesh set id (default: newest in `meshes/index.json`) |
| `embed` | iframe mode used by the main app |
| `selftest` | runs the in-page self-test and writes JSON into `<pre id="selftest">`; `selftest=anim` runs only the TWIN-7 block; `shot`, `effort`, `polish` (TWIN-9, 10, 11); `smooth` (TWIN-SMOOTH: the smooth answer is played, the bolt on the rail and in flight, the drawing blended across a stage change) |
| `anim_samples` | comma-separated sample indices at which the TWIN-7 self-test reports every rigid part's matrix |

`window.PX2V` exposes the state (`S`), `select`, `setView`, `pickAt`, `setU` for the checks, and (TWIN-2)
`readouts()` (what the read-out shows, as data: sample index, u, phase, segment, every scalar and force
with value, unit, provenance, basis, source and the text shown), `sampleIndex()` (index of the payload
sample whose numbers are on screen), `setSample(i)`, `playback`, `pinForce(id)`, and (TWIN-7)
`partMatrix(id)` (the 4x4 row-major matrix, mm, applied now to a rigid part's nodes; identity = CAD
Load pose), `anim` (the Animator) and `namedSamples()` (brace, half draw, full draw, latched, stowed).

## Moving parts (TWIN-7)

The meshes are baked at the CAD Load pose. `animate.js` moves them with the contract sample under the
cursor, using the part map of the mesh set (`twin/partmap_<mesh>.json`, built by
`python -m tools.twin_partmap`, TWIN-3). No map for the mesh set: parts stay static and the badge says so.

| What | How |
|---|---|
| rigid parts (lever, midarm, carriage, nut, sear, trigger, both cams, both limb-tip groups) | nodes move by `T = pose(u) ∘ cad_pose⁻¹`, the conventions of `cycle.place_rigid`; `partMatrix(id)` returns T |
| limbs (4) | per vertex, once on load: station and signed offset on the CAD limb's own centreline (mid-height section, midpoints across the 5.0 mm thickness). Per frame: station ≤ the contract's first limb point (the clamp exit) = root, static (bent with the simulated root on a crown + TPU build, `rootBend`); between it and the start of the CAD's straight 50 mm tip = re-placed on the contract's limb shape at the same arc length (CAD free length 181.99 mm, contract 182.00 mm) with the same offset; beyond = rides the limb-tip pose. Normals recomputed |
| primary string halves, secondary cables (4) | CAD bodies hidden (tree mark `tube`); tubes of the CAD cord diameter (2.996 / 2.994 mm) along the contract shapes |
| `animated: false` in the map | stays at its CAD pose; tree mark `not animated` with the reason |
| everything else | static |

Marks: shapes and poses that are not the sim's own (`mirrored`, `held`, `adapter`) are listed in the line
under the read-out (`drawn by assumption: …`); assumed string tubes are translucent with an amber dashed
centre line. Where the contract gives no pose or shape for a moving part (cams, limb tips, limbs and strings
in latch samples 108–130 where the string is beyond draw_force's range, and in launch / after-shot) the last
one is **held**: amber dashes under the timeline, `held` in the line under the read-out; the part jumps where
the contract resumes. Before any pose (none in this payload) a part stays at its CAD pose.

Blending: between two samples of one segment the pose (origin and angle) and the shapes are blended for
drawing; across a segment boundary or a hold edge nothing is blended, so seams stay jumps.

The badge `geometry: CAD of <date> (mesh set <id>)` says `matches this build` when the run's preset is the
map's preset with no override, otherwise `not this build`: parts are then placed where the simulation puts
them, with the CAD export's outlines (cam, limb width, plates).

## Shot mode on a twin build (TWIN-9)

`index.html?build=p2_pick` (or `?build`, default `p2_sized` since TWIN-FIX3, was `p2_pick`) opens a twin build instead of a preset. The header's
the Build selector is gone (TWIN-CLEAN-UI: `?build=` still picks one, default `p2_sized`); the **Preset** selector goes back to the preset
view, which stays the page's default without parameters (the 2D app, `?preset=`, `?overrides=`, the existing tests).

- Data: `GET /api/twin/run_info?build=` (the build's checks and the bolt sim's design data) and
  `POST /api/twin/timeline {build, bolt_gr, dry_fire, ea_kN, n 241, shapes}` (TWIN-6), polled on 202 while the
  server warms the build. The answer is read by the same contract v1 reader (`readV1`).
- `shot.js`: Load (return to stow), Shoot (trigger pull to the end), Load and shoot; slow motion 1/100 … 1/2000
  (default 1/400); bolt slider 100–600 gr with the reference bolts 154 / 250 / 400 marked (one API call when the
  slider is released, "computing" meanwhile); dry-fire switch (warning chip; no bolt); string EA 75 / 300 / 1200 kN
  (assumed). Two clocks: loading phases at the display pace, "not to time scale"; launch and after-shot in the
  payload's `time_s` slowed by the factor (playback.js `clock` hook). Event marks: catch, latched, sear break,
  string taut, bolt exit (dry fire: brace crossing), stop peak.
- The bolt: the nearest designed bolt (B154 / B250 / B400 by target grains) drawn from the bolt sim's design data
  (tang 2.5 × 4 × 18 with a round rear end, Ø5 shaft, 10 mm cone), at the payload's `poses.bolt` (the nock end,
  frame B), hidden where the payload has none.
- `hud.js`: draw and hand force, stored energy, E_shot, time since release, bolt speed (now and at exit), kinetic
  energy, efficiency, Tp, Ts, axle and tip load (now and per-shot peak with its time), limb strain, the checks
  summary with a link to the list. Every value is one payload field with its unit and provenance chip; the only
  arithmetic is the display conversions in `DISPLAY` (s → ms, fraction → %), listed in `docs/handoffs/TWIN-9.md`.
- Self-test: `?build=p2_pick&selftest=shot` (`test_shot.py`); screenshots: `render_checks.py --only 15`
  (`docs/show/checks/15a…15l`).

## Polish and phone layout (TWIN-11)

`polish.js`, with small hooks in `viewer.js`. Drawing and layout only: it reads no payload number.

- **Camera presets** (header): Hero (three-quarter from the front left), Side, Top, Trigger (box of NutV2, Sear and
  TriggerLeft as drawn now, so it follows the moving parts), Cam (LeftCam). Moves ease in and out (cubic, 750 ms); a
  drag during a move cancels it. The fit accounts for the screen's aspect (a tall phone screen fits the width).
  **Fit sel.** moves onto the selected part keeping the view direction. **follow bolt** (shot mode): the orbit target
  rides on the bolt's middle at every sample (eased onto it the first time); the camera keeps its offset, so orbit
  and zoom still work; where the payload has no bolt the camera holds.
- **Lights and ground**: key light with a soft shadow (PCF, 2048 px map, 1024 on a phone) on a ground plane under the
  model, hemisphere, fill and a rim light; ACES tone mapping in the realistic look as before. No shadow on a software
  rasteriser (`isSoftwareRenderer`) or with `?shadows=0`. Arrows and string tubes have more facets (20 / 28 / 16).
- **Timeline**: one colour per phase (top edge of the band, dot on the chip); "assumed" and "no simulation" bands keep
  their amber and hatching; the TWIN-9 event marks are unchanged.
- **First load**: a card over the view lists each step (CAD parts with a MB bar, the build warming with the server's
  progress text, the timeline); it closes when the page is ready. **Errors in plain words** (`plainError`): server not
  answering, mesh set missing, unknown build, still warming after 5 min, a refused request, a sim error, no WebGL;
  each with what to do and the raw error under "details". Shot API errors in the shot bar use the same words.
- **Panels**: **☰ Parts** and **Panels ☰** collapse the side panels on a desktop. **Under 768 px** (a phone) the page
  is one column: the panels are drawers over the view (one at a time, closed by the scrim, the same button or Escape),
  the header scrolls sideways, the timeline takes the width, the HUD read-outs fold (folded at start), no MSAA,
  pixel ratio capped at 2, larger touch targets on touch screens. Touch orbit is OrbitControls' own (one finger
  orbits, two zoom and pan); a tap selects.
- **Frame time**: `PX2V.frameTime(n, moving)` renders n frames (after 10 warm-up frames), each followed by a one-pixel
  read-back that waits for the GPU; `moving` steps the cursor one sample per frame (every part re-placed, read-outs
  rebuilt). Results in `docs/handoffs/TWIN-11.md`.
- **Hooks for TWIN-UI** (the coordinator moved layout, HUD, phone layout and lighting to TWIN-UI, 12-04; the parts of
  them above stay as they are, not extended): `PX2V.setCameraPreset(name, ms)` (a `CAM_PRESETS` key; returns a promise
  resolved when the camera is there; trigger cut-away included), `PX2V.followBolt(on)`, `PX2V.frameTime(n, moving)`,
  the `LoadCard` class (`step(key, text)`, `bar(frac)`, `done()`, `error(err, where)`) and `plainError(err)` in
  `polish.js`; `CameraRig` and `measureFrameTime` are independent of the page and can be imported as they are.
- Self-test `?build=p2_pick&selftest=polish` (`test_twin11.py`, desktop and 390 x 844); render step 17 (screenshots
  in `docs/show/twin/`).

## Play mode: the lever and the trigger by hand (TOY-SHELL .. TOY-POLISH)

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
- **!** beside the stow-stop energy or after a shot: something there is not modelled (the stop itself, the display blend
  to rest after the end of the sim's run).
- **?** at the end of the chips: what is live in Play, its sources, and the tools above; **?** beside Load bolt: why
  no bolt can go on the rail now.
- The gauges at the lever's grip and at the trigger: the hand or finger force now (live model), the sims'
  quasi-static value at that angle, and the limit; "virtual hand" (assumed) explains how the part follows you.

Tests (from the repository root, one at a time; they use the session server of `px2_twin/web/3d/conftest.py`):

```
python -m pytest -q px2_twin/web/3d/test_toy_polish.py     # touch, phone layout, keys, hint, session replay, link, haptic
python -m pytest -q px2_twin/web/3d/test_toy_shell.py px2_twin/web/3d/test_toy_lever.py px2_twin/web/3d/test_toy_latch.py
python -m pytest -q px2_twin/web/3d/test_toy_trigger.py px2_twin/web/3d/test_toy_shot.py px2_twin/web/3d/test_toy_loads.py
```

Files: `toy/` (loaded only in Play): `core.js` (clock, events, replay), `lever.js`, `latch.js`, `trigger.js` (the live
models), `tables.js`, `linkage.js`, `live_sample.js`, `input.js` (grab, the 44 px pad), `mode.js` (enter / leave,
strip, frame loop, `PX2V.toy`), `polish_play.js` (keys, hint, haptic, session, link), `gauge.js`,
`trigger_gauge.js`, `handle.js` (the folding handle by its grip), `shot_play.js` / `replay.js` / `shot_live.js` (the shot), `loads.js` (effort rows), `arrows.js` (the
timeline's string, cable, nut and latch arrows in Play), `toy.css`.
`PX2V.toy` adds for TOY-POLISH: `session()` (the session as JSON text), `replaySession(text, { apply })` (null per
core = bit for bit), `link()`, `settings()`, `hitTest(x, y)`, `hint()`, `haptic`.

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
| `seams` | red ticks on the timeline, tooltip with every jump (kept, never smoothed: the values; TWIN-SMOOTH blends only the drawing across them, marked `blend_window` where two models meet) |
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
| `forces` | 3D force arrows, one scale (default 0.02 mm/N) with a legend arrow; hover / pin labels; per-family toggles and the latch-contact, hand and finger arrows (TWIN-10, below) | on, when the sample has a force with a point and a direction |
| `simlines` | sim lines and points (limbs, string, pins): solid = computed, dashed = assumed | when the frame has them |
| `checks` | check badges for the sims of the current frame | on |
| `provenance` | provenance chips on every number | on |
| `stress` | effort colours: every CAD part by its utilisation = stress / allowable (TWIN-10, below) | on in a twin build (`?build=`); unavailable in the preset view (no effort in that contract) |

An overlay registers `{key, label, available(), update(frame), onToggle(on)}`; `available()`
returning `{ok: false, reason}` greys the toggle and shows the reason.

## Effort colours and the complete force arrows (TWIN-10)

`effort.js`, on a twin build. The page asks `POST /api/twin/timeline` with `"effort": true` (cycle.js
`loadTwinTimeline`) and reads the answer's `effort` block (TWIN-8, `px2_twin/twin/effort_timeline.py`); it computes no
stress and no utilisation.

- **Colour** of a CAD part = the largest u of the effort parts whose rows' `cad_products` match its product.
  Mode **now**: `effort.samples[i][part].u` at the sample under the cursor. Mode **peak of this shot**:
  `effort.peaks[part].u`, the largest u over the answer (loading samples and the shot's run maxima). Scale (Gabriel 12-09,
  "Yes, same rainbow"): the FE stress scale's Abaqus 12-band rainbow, blue -> cyan -> green -> yellow -> red, no purple,
  from the one table both read (`colour_scale.js` `SCALE_STOPS`; `EFFORT_STOPS` and fe_stress.js `FE_STOPS` are it):
  12 stops over 0..1 at u = k / 11, linear in sRGB between them; banded on the workstation (12 bands, band k = stop k,
  as FE); above 1.0 dark red `#8B0000` (`OVER_LIMIT`, as FE) the scale never reaches; text on a value tag is black or
  white per colour (`tagText`, at least 4.5:1); was viridis, 11 stops, over-limit `#e8112d`; `NO_MODEL` ("no model" tag: no active row covers the part) and `NO_VALUE` ("no value here": no row valid
  in this phase or no driving load at this sample) are both **plain grey `#6f747c`, no hatch, white tag text** (Gabriel 12-09, a shade darker than the first `#8a8f98`; the
  TWIN-UI4-B hatched 0.0 purple of 12-05 is switched off by `NO_SIM_HATCH_ON = false`, its code kept; the workstation's
  2D sections draw a part with no value in the same opaque grey, `sec2d.js` `NO_SIM_STYLE`, no longer light hatched grey); a real 0.0 is
  the scale's first colour (blue `#0000FF`), never grey. Engineering
  look: flat colour; realistic: the PBR material tinted. The part tree tags every part (`u 0.80`, `no model`, ...).
- **Legend** (right panel, "Effort"): the colour bar, ticks 0 / 0.5 / 1.0, "stress / allowable", the over-limit and the
  two grey no-value swatches and the line "grey = no sim value (not a 0.0)", the mode switch, and every effort part's u now (or at its peak), largest first.
- **Part panel** (click a part): its effort parts' rows: check, load now (or at the peak), stress / allowable = u,
  source file (source key and allowable basis on hover), tag; reference rows listed, marked as not colouring; the
  scaling note of TWIN-PLAN section 5. Row values are `effort.sample_rows[i]` (now) or, at the part's peak, the shot's
  point-result rows or `sample_rows` at the peak sample. A grey part: the grey group, why, and what it would take.
- **Force families** (checkboxes under the force scale), all at one scale with one legend arrow: string and cable
  tensions, limb-tip loads, axle loads, hook and nut loads, latch contacts (the payload's nut-sear and sear-trigger
  contacts: point, normal, normal force, drawn on `normal_on`), slot normals and friction, midarm, hand, trigger
  finger. Hand and finger have no point in the payload ("value only"): the page places them (amber, translucent,
  labelled "placed by the viewer"): hand at the grip radius the force's note gives, on the lever radius through the
  ArmSpacer, normal to the lever, in the cocking sense; finger on the trigger blade's front edge at the finger radius,
  normal to it, pulling rearward.
- Self-test `?build=p2_pick_strbal&selftest=effort` (and `p2_pick`): `test_effort.py`. Screenshots: render step 16.

## Pose check

On load the viewer compares the simulated full-draw cam axle (contract v1: `cam_left` pose origin at
the sample with the largest `draw_mm` where that pose is `sim`; draft: last `draw` frame,
`cam_axle_pY_B`) with the CAD `6X25` axle bbox centre and shows the distance in the notes. It
warns above 1.0 mm: the simulated design and the CAD export differ. Since TWIN-7 the parts are
placed where the simulation puts them, so overlays sit on the moved parts; the outlines stay the CAD's.

## Checks

```
python -m pytest -q px2_twin/web/3d/test_viewer3d.py
python -m px2_twin.web.3d.checks.render_checks       # starts its own server; --url to reuse one
python -m px2_twin.web.3d.checks.render_checks --backend d3d11   # same steps on the PC's GPU
python -m px2_twin.web.3d.checks.render_checks --only 14         # TWIN-7 step only -> render_checks_14.json
python -m pytest -q px2_twin/web/3d/test_animate.py              # TWIN-7: page vs place_rigid, limbs, tubes
python -m px2_twin.web.3d.checks.render_checks --backend d3d11 --size 390x844   # TWIN-11: every step on a phone-sized page
python -m px2_twin.web.3d.checks.render_checks --only 17 --shots17 docs/show/twin  # TWIN-11 step, screenshots for docs/show/twin
```

TWIN-11 brought the old steps back to green: steps 5 to 8 compare the draft reader's frames with `/api/run`'s raw sim
samples, so they load their pages with `contract=draft` (the v1 page is checked against its payload by step 10's
self-test); step 3 clicks a pixel of the cam that no force arrow covers (a click on an arrow pins it, TWIN-2), as
the in-page self-test does. `--size 390x844` emulates a phone (mobile, touch, 3x screen); a click on a control in a
closed drawer opens the drawer first, as a user would.

Step 14 (TWIN-7) saves `14a_brace` … `14e_stowed` (the page's `namedSamples()`), checks that the lever
matrix differs between every pair of states, that 4 tubes are shown and the CAD string bodies hidden, plays
the cycle with the Play button at 4× for 8 s and then sets every sample once, and fails on any console error.

The pytest browser test runs the in-page self-test (TWIN-2 steps under `v1` in its JSON: read-outs
equal to a fresh copy of the payload at three samples, numbers from one sample between two samples,
"no simulation" on each unsimulated segment, arrow marks, legend length per N equal to every arrow's
at two scales, hover and pin, Play, speed, loop, keys, phase chips), which drives the real listeners with pointer,
click and key events: orbit drag, click-pick, look buttons, overlay checkboxes, slider. It fails
if any of them is dead. `render_checks.py` does the same from outside with CDP mouse input and
saves the screenshots. It was written for the draft (it reads `S.run.sims` and draft scalar names
such as `N_nut_sear_N`, `hook_N`): those steps fail on the v1 page until the script is moved to v1
or loads its pages with `contract=draft`. TWIN-2 did not change it (not in its file list); TWIN-11 did (above).

A headless Edge with a new profile signs in with the Windows account and, 10 to 25 s after
start, opens tabs of its own (sync dialog, a synced extension's page). The viewer's tab is then
hidden: no frame is produced and every CDP mouse move returns after exactly 5.0 s (a 12-move
drag: 65.2 s) while the page sits idle. Both harnesses therefore start the browser with sync,
implicit sign-in and extensions off; `render_checks.py` also switches on CDP focus emulation and
fails any step taken on a hidden page. Rendering itself is slow only on the software rasteriser
(SwiftShader, 1600×1000 with MSAA: about 1.3 s per frame on a loaded Winder; 0.02 s per mouse
move on the GPU).
