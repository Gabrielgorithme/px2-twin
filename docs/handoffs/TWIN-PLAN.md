# TWIN-PLAN: the full 3D digital twin (load, shoot, forces, effort colours, bolt-mass slider)

Planning task, 2026-12-03 night. Nothing was changed in the code; this file and `TWIN-PLAN_tasks.json` are the
only outputs. Numbers quoted here are read from the repository (handoffs, JSON results) or measured by running the
existing code tonight; each says which.

## 1. The plan in plain words (for Gabriel)

**What you already have.** The web app already has a 3D page: your real CAD (191 parts, the 2026-11-15 export) that
you can orbit, with a timeline at the bottom. But the parts do not move, nothing is coloured by load, and the shot is
missing. Separately, the simulations already know almost everything needed: the draw, the latch, the carriage, and
the shot in real time (bolt speed, string and cable forces, axle and limb-tip loads), dry fire included.

**The one real problem found.** The app cannot run the build you picked (cam D, 30 x 5 limbs). Through the app, the
"pick" preset silently runs on the old cam and gives 3.7 J instead of 15.2 J. The picked build's numbers only exist in
separate scripts. So the first job is one command that runs *your* build through all the sims together, with a test
that it gives the same numbers as the STR-03 and BAL-04 handoffs.

**What gets built: 13 small tasks, four of them can start tonight in parallel.** The viewer only plays back what the
sims computed. It never calculates a force or a stress itself, and a test checks that every number on screen is the
sims' number.

What you will see, milestone by milestone:

1. **Smooth playback** (tonight's tasks). Press Play: the loading sequence runs smoothly with a scrubber and speed
   control, with force arrows and a scale legend. Still the old build and static parts at this point.
2. **The parts move.** Lever, carriage, nut, sear and trigger move; the cams turn; the limbs bend; strings and
   cables follow. This uses your existing CAD shapes, driven by the sims.
3. **The shot, on your picked build.** Release, power stroke in slow motion (about 12 ms of real time), the bolt
   leaving, the limbs stopping. A **bolt-weight slider** re-runs the shot in 1 to 6 seconds. A **dry-fire** switch and a
   string-stiffness choice. Read-outs: draw force, stored energy, bolt speed, efficiency, peak loads.
4. **Colours by effort.** Each part goes from blue to red by how close it is to its limit (stress divided by
   allowable), with a legend. Click a part to see its numbers and where they come from. **A part nobody has
   calculated stays grey and says "no model"**: no guessed colours. One task then adds simple hand calculations
   for the main grey parts (midarm, lever, slotted plates, riser pocket).
5. **Polish and phone.** Camera presets, a clean heads-up display, a phone layout through the existing tunnel.
6. **Your current CAD** (late, after CAD-R). One small SolidWorks task exports the assembly once; a script that
   already exists turns it into the 3D model. Re-run it whenever the CAD changes. Until then the viewer shows a badge
   "geometry: CAD of 2026-11-15, not the picked build".

**No new software to install.** Everything needed (the 3D library, the CAD converter) is already on the PC.

**What stays honest on screen.** Nothing is measured yet, so nothing is called "validated". The dry-fire loads depend
strongly on the real string stiffness (unknown until a bench test); the viewer shows that as a choice of three
stiffness values, not as one confident number.

**Biggest risk.** Running the picked build through *all* sims as one chain has never been done (task TWIN-1). If the
latch sim does not behave on the pick's forces, the loading part of the animation on the pick waits for a fix, while
the shot part (already proven on the pick by BAL-04) goes ahead.

## 2. What exists (surveyed tonight)

| Item | State | Where |
|---|---|---|
| Sim DAG | `draw_force, carriage_statics, stow_kinematics, slider_beam, latch_contact, shot_energy, bolt, shot_dynamics`; first engine run 64 s, cached re-run 0.1 s (measured tonight, frozen cam) | `px2_twin/core/engine.py` |
| Cycle contract v1.1.0 | One time-indexed state in frame B: phases `return, catch, draw, latch, stow, trigger_pull, release, launch, after_shot`; per sample: rigid poses (lever, midarm, carriage, nut, sear, trigger, cams, limb tips), shapes (4 limbs, 2 primary halves, 2 cables), scalars, forces, contacts, `missing`, seams. **`launch` and `after_shot` are empty placeholders ("Not simulated: BAL-03/BAL-04"); the bolt is `not_simulated`** | `px2_twin/core/cycle.py`, `cycle_adapters.py`, `POST /api/cycle`, `tests/test_cycle_contract.py` (27 tests) |
| Shot model | BAL-03 time-domain model; `simulate(fields, m_bolt_g, e_shot, x_latched)` runs any bolt mass in 0.8 to 6 s (measured, `docs/ballistics/after_shot_pick.json`); output has a 50 µs `timeline` (nock, bolt x, speed, Tp, Ts, pin load, clamp load, axle, cam angle, tip angle, limb shape) to 3 ms after exit; dry fire supported; **not wired into the cycle contract** | `px2_twin/sims/shot_dynamics/` |
| 3D viewer | three.js r170 vendored (offline); real CAD as GLB, 191 nodes, 279 277 faces, baked in frame B at the Load pose; orbit, pick, part tree, two looks, overlay registry (frame, contacts, forces at 0.05 mm/N, sim lines, checks, provenance), scrubber that snaps to samples. **Meshes are static; it still reads its own draft adapter, not contract v1; the `stress` overlay is a greyed stub** | `px2_twin/web/3d/` |
| Geometry pipeline | `python -m tools.mesh_pipeline --step <file>`: STEP to GLB with `cascadio` + `trimesh` (both already in the venv), frame check on the 6X25 axle (0.05 mm), manifest, served mirror | `tools/mesh_pipeline.py` |
| Headless check | Edge/Chrome over CDP: in-page self-test from pytest, and a screenshot harness | `px2_twin/web/3d/test_viewer3d.py`, `checks/render_checks.py` |
| Picked build | **Not runnable through the engine or the API.** The preset `str03_pick_camD_30x5` holds no cam (its own description says so). Cam D enters only as `cam_polylines` in `string_opt.build_pick` and `shot_dynamics.after_shot_pick`, with string length kink 3.5236, nock kink 1.25, latched x −183.135. Engine run of the pick preset tonight: 3.73 J stored, brace-tension FAIL (frozen cam), against 15.24 J in STR-03 | `data/presets/`, `docs/strings/build_pick_metrics.json`, `docs/ballistics/after_shot_pick.json` |
| Final trigger | The latch on the final layout (TRIG-FIX geometry, one-piece steel nut of TRIG-NUT, pivot z 16.0) is run by scripts under `docs/trigger_*` through `LatchSpec.profile_spec_file`; no preset carries it | `docs/trigger_fix/trigfix_spec.json`, `docs/trigger_nut/tn_latch.py` |
| Stress results | Hand rows and FE per part in the handoffs, as tables and JSON, at fixed load cases; no code maps a load at time t to a utilisation | `docs/as_size/*.json`, `docs/handoffs/AS-SIZE.md`, `STR-08.md`, `STR-16.md`, `TRIG-*.md` |

## 3. Architecture

```
 build definition (data/twin/builds/p2_pick.json)
   preset + CAD snapshot + cam D + string/nock kinks + latch spec + bolt list + EA
        │
        ▼
 px2_twin/twin/build.py  run_build()            ── TWIN-1
   runs the SAME sim modules in DAG order, passing the pick's inputs;
   returns a TwinResult (same type as engine.run) ── disk cache in scratch/twin_cache/
        │
        ▼
 CycleModel.from_result()  (core/cycle_adapters) ── TWIN-5
   loading phases: as today
   launch, after_shot: shot_dynamics timeline samples, re-indexed (never recomputed)
   bolt pose; string/cable/tip forces as arrows
        │
        ├── px2_twin/effort  utilisation(part, loads)   ── TWIN-4, TWIN-12
        │     rows = k · load^n / allowable, each with its handoff source
        ▼
 px2_twin/twin/service.py + /api/twin/*            ── TWIN-6, TWIN-8
   GET  /api/twin/builds
   POST /api/twin/timeline {build, bolt_gr, dry_fire, ea_kN}
        → CycleTimeline + shot row + per-sample effort per part
        │
        ▼
 web/3d viewer (three.js)                          ── TWIN-2, 7, 9, 10, 11
   reads the payload; moves meshes by the part map (TWIN-3); draws arrows, colours, read-outs
```

### 3.1 Which sim supplies what, over the cycle

| Phase | Supplier | Coordinate | State today | Gap |
|---|---|---|---|---|
| return, catch | stow_kinematics (replayed backwards), draw_force at brace | stow progress | in the contract | none |
| draw | carriage_statics + draw_force | rear pin x | in the contract (cam angle, limb shapes, Tp, Ts, hook force, slot normals, midarm, hand) | string and cable tension, tip load as arrows (TWIN-5) |
| latch (close, pull-away) | latch_contact | latch frame | in the contract (nut, sear, trigger poses, contacts) | none |
| stow (return cocked, tilt) | adapter path (assumed) + stow_kinematics | rear pin x, progress | in the contract, marked assumed | no sim for the unloaded return stroke: stays marked |
| trigger pull, release | latch_contact (quasi-static) | latch frame | in the contract | no time scale: shown as "not to time scale" |
| **launch** | **shot_dynamics timeline** | **time (s)** | **empty** | TWIN-5 |
| **after-shot** | **shot_dynamics timeline after exit, to `t_end` (3 ms after exit, the stop peak included)** | **time (s)** | **empty** | TWIN-5; ring-down beyond `t_end` has no accepted load model (BAL-04: BAL-11's distributed runs are "indication only") and stays "no simulation" |
| dry fire | shot_dynamics, bolt mass 0, stops at the brace crossing | time (s) | a `dry_fire` row only | TWIN-5 (mode), TWIN-6 (API) |

Pre-computed and cached: the whole build (64 s cold) and the three reference bolts 154 / 250 / 400 gr plus dry fire,
at EA 75 / 300 / 1200 kN. Run live: one `simulate()` call per new bolt mass (0.8 to 6 s), on the cached static
family; the slider shows "computing" and never interpolates between masses.

Seams (two sims disagreeing at a boundary) are already reported by the contract and never smoothed. A new one is
expected between `release` (latch_contact, quasi-static) and `launch` (shot start at the latched x with the nut-held
energy); TWIN-5 reports it as a `Seam` with its size.

### 3.2 Correctness rules for every task

1. **One source of physics.** Only `px2_twin/sims/*` compute forces, energies, strains, speeds. `px2_twin/twin`,
   the cycle adapter and the API re-index, mirror and place. `px2_twin/effort` multiplies a sim load by a factor
   taken from a handoff. The viewer does geometry and drawing only.
2. **The viewer's numbers are payload fields.** A read-out shows the value of one payload sample (the one under the
   cursor), formatted. Meshes may be blended between two adjacent samples for smooth motion; numbers are not.
3. **No model, no colour.** A part with no effort row is grey, listed as "no model". A row whose driving load is
   absent at that sample gives no value at that sample (grey), not zero.
4. **Labels travel.** Every value keeps `source`, `provenance` (`assumed` / `simulated` / `measured`) and `basis`.
   Nothing is called "validated".
5. **Existing behaviour is untouched.** New arguments default to today's behaviour; existing endpoints, presets,
   golden tests and the 2D app keep working; frozen files stay frozen; superseded files go to `_archive/`.

### 3.3 The consistency tests (who writes which)

| Layer | Test | Task |
|---|---|---|
| build = handoffs | `run_build("p2_pick")` reproduces `docs/strings/build_pick_metrics.json` (stored energy, latched, hook, rear-stop and hand forces) and `docs/ballistics/after_shot_pick.json` (E 15.068 J; speed, Tp, Ts, axle, clamp for 154 / 250 / 400 gr and dry fire). Values are read from those files, not typed into the test | TWIN-1 |
| timeline = sims | every launch / after-shot sample equals the shot_dynamics timeline sample it came from; loading tests of `tests/test_cycle_contract.py` unchanged and green | TWIN-5 |
| effort = handoffs | each effort row, fed the handoff's load, returns the handoff's stress and margin to the printed precision | TWIN-4, TWIN-12 |
| API = timeline | `/api/twin/timeline` numbers equal `run_build` + `CycleModel` + `effort` computed directly; a bolt-mass change changes only the shot phases | TWIN-6, TWIN-8 (`tests/test_twin_consistency.py`) |
| screen = API | in the headless browser, `window.PX2V.readouts()` at chosen samples equals the payload sample; a part with no row reports `no model` | TWIN-9, TWIN-10 (in-page self-test, existing harness) |

## 4. Geometry

**What `web/3d` uses today:** the real CAD as one GLB (`meshes/px2_2026-11-15/px2.glb`, 8.1 MB), produced from the
STEP export by `tools/mesh_pipeline.py`. So real geometry is already there and the pipeline is already re-runnable.

| Option | Verdict |
|---|---|
| **STEP → GLB with the existing pipeline (recommended)** | Already built and tested; libraries already installed; one node per CAD occurrence in frame B. SolidWorks is needed only to save one STEP file. |
| SolidWorks export per part (STL / glTF) | More SolidWorks time, a second pipeline, no gain: rejected. |
| Parametric shapes from the sims' own geometry | Kept only for what the CAD does not have or cannot show moving: strings and cables (tubes along the sims' polylines), the bolt (cylinder and points from the bolt sim's design data). Not for the CAD parts. |
| **Cheap alternative for the export (Gabriel's choice)** | Gabriel does File > Save As > STEP himself on the Load configuration (2 minutes) and a non-SolidWorks worker runs the pipeline. Same result as TWIN-13 without a SolidWorks agent session. |

**Stand-in until the late export:** the 2026-11-15 mesh (frozen cam, 25 mm limbs). The viewer shows a badge saying
the geometry is that export and not the picked build. Moving it with the pick's poses is correct for placement
(pivots and pins are the same features) but the cam outline and the limb width on screen are the old ones.

**How parts move** (TWIN-3 builds the map, TWIN-7 applies it):

- The mesh is baked at the CAD Load pose. For each moving part the map stores `cad_pose` = that part's contract
  pose *in the mesh* (origin and angle). At cycle sample u the viewer applies the rigid transform
  `pose(u) ∘ cad_pose⁻¹` to the part's nodes. No reference geometry has to be re-exported.
- `cad_pose` is found by a Python tool from mesh features (pin and dowel bounding boxes from `parts.json`) and the
  CAD snapshot, and tested: each part's reference points, placed with `cad_pose`, land on the mesh feature within
  0.5 mm. A part that fails is listed `animated: false` with the reason and stays static with a "not animated" mark.

| Contract part | CAD nodes (2026-11-15 names) | Motion |
|---|---|---|
| `lever` | A. Arm: PlateArm, PlateArm_M, ArmSpacer, Tilt1/2 and their fasteners | rotation about the lever pivot (XZ) |
| `midarm` | PlateMidarmV2, PlateMidarmV2_M and pins | pose from joint to rear pin (XZ) |
| `carriage` | slider plates (PlateSliderV3), SliderSpacer, hook pins, bushings, dowels | translation along the slots plus tilt (XZ) |
| `nut`, `sear`, `trigger` | NutV2, sear parts, trigger halves and their pins | rotation about each pivot (XZ) |
| `cam_left`, `cam_right` | LeftCam, MirrorLeftCam | rotation about the axle (XY); the axle rides the limb tip |
| `limb_tip_left/right` | LimbClamp, ExtLimbClamp, LimbClampSpacer, 6X25, screws | rigid pose of the limb tip (XY) |
| `limbs` (4) | the four GFRP limb bodies | **deformed mesh**: each vertex keeps its arc-length station and its offset from the Load-pose centreline, and is re-placed on the sim's centreline (31 points) at sample u |
| `string` | LoadPrimaryString and cable bodies | CAD bodies hidden; tubes drawn along the sims' polylines (real diameters from the CAD bodies' bounding boxes) |
| `bolt` | none in the CAD | parametric, from `px2_twin/sims/bolt` design data for the chosen mass; placed at the sim's `bolt_x_B` |
| everything else | body, riser, plates, BoltGuide, grip | static |

## 5. Effort (utilisation = stress / allowable)

One module, `px2_twin/effort`, holds a table of rows. A row is: part group, check name, the driving load (a named
field of the cycle sample), a factor `k` and an exponent `n` so that `stress = k · load^n` (n = 1 for linear
elastic hand formulas and linear FE; the source's own exponent for contact stress), the allowable, material, the
source file and section, and the tag (`hand` / `simulated` / `assumed`). A part's colour is the largest utilisation
of its rows at that sample. Limits used are the handoffs' own (yield for metals, 0.77 % strain for limbs, break load
for cords); none is changed.

| Part | Number shown | Driving load | Source | State |
|---|---|---|---|---|
| Limbs | strain / 0.77 % | limb strain at the sample (draw_force; in the shot: the static family's strain at the sim's β) | draw_force, DESIGN_LOCK §2 | model exists |
| Limb root at the crown | contact pressure rows | root reactions | STR-08, `docs/strings/clamp_edge_pick_results.json` | model exists |
| Cam (7075-T6): primary post root, groove, lug | FE stress per N of Tp (post root 557 MPa per kN, mesh-converged) / 503 | Tp | AS-SIZE, `docs/as_size/cam_post_fe.json` | model exists |
| Cam: H1 boss root, lobe, hole wall, cable groove | FE stress per N of Ts (boss root 268 MPa per kN) / 503 | Ts | AS-SIZE, `cam_h1_fe.json` | model exists |
| Cam bore, sleeve, 6X25 axle pin, LimbClamp half-bore | hand rows | axle load | AS-SIZE, `hand_checks.json` | model exists |
| LimbClamp (7075, wall 3.0): slot wall, exit edge, end wall | plate FE and hand rows | tip-on-limb clamp load | AS-SIZE, `clamp_plate_fe.json` | model exists |
| CableKnob, M6 screw, Tensioner | hand rows | Ts | AS-SIZE (TENS-OPT will update the anchor: rows carry their source so they can be replaced) | model exists |
| Primary string, cables | tension / break load at the eye (6000 N, 7200 N, assumed) | Tp, Ts | AS-SIZE | model exists |
| PlateSliderV3 notch, SliderSpacer | FE (238 MPa worst case, R1.5 edge, 7075) | hook side load at the rear stop | STR-16, `docs/strings/plate_slider_notch_round_metrics.json` | model exists (rear-stop pose only) |
| Carriage pins, slider flanks, rear pin | sim stresses with their limits | per sample or per pose | carriage_statics, slider_beam, TRIG-22 | model exists |
| Nut (steel), sear, trigger halves, release block | contact stress vs 3000 MPa, section rows | nut-sear and sear-trigger normal forces | TRIG-CHK1, TRIG-CHK2, TRIG-MFG, TRIG-NUT (`docs/trigger_nut/tn_final.json`) | model exists |
| **Midarm, lever crank and grip** | none | midarm force, hand force (both already in carriage_statics) | — | **no model.** Cheapest correct: two-force member (axial stress, pin bearing, eye lug) and the crank in bending, AS-SIZE style (TWIN-12) |
| **Slotted body plates (slot flanks)** | none | slot normal forces (carriage_statics) | — | **no model.** Slot-flank bearing by hand (TWIN-12) |
| **Riser / limb pocket, limb retainers and their screws** | none | limb root reactions (STR-08 already computes them) | — | **no model.** Bearing and screw-group hand rows (TWIN-12) |
| **Trigger plates and pivot pins** | partly (TRIG-HW, CAD-D4 in progress) | pivot reactions (latch_contact) | — | **no model** until those tasks land; pin shear and bearing by hand (TWIN-12 if their geometry is final, otherwise listed) |
| **BoltGuide, grip, body covers, general fasteners, TPU pads, bolt** | none | — | — | **no model**, stays grey; no load path worth a model now |

Limits of the scaling, stated on screen in the part's detail panel: FE rows were solved for one load direction (the
handoff's case); during the shot the row uses the load's magnitude with that direction (assumed). Dry-fire values
depend on the string EA (assumed 75 to 1200 kN, AS-SIZE).

## 6. Tech

- **Stack:** the existing FastAPI app and the existing three.js viewer. New viewer features go in new ES modules
  (`animate.js`, `shot.js`, `hud.js`, `effort.js`) with small hooks in `viewer.js`, so tasks do not fight over one file.
- **New dependencies: none.** three.js 0.170 with OrbitControls, GLTFLoader, RoomEnvironment is already vendored;
  `cascadio` and `trimesh` are already in the venv; response compression uses Starlette's built-in `GZipMiddleware`.
  Not planned, listed for the coordinator in case more glow is wanted later: three.js post-processing addons
  (`EffectComposer`, `UnrealBloomPass`, `OutlinePass`), about 60 kB of MIT files from the same three 0.170.0 package,
  which would have to be downloaded.
- **Local only.** Served by `px2-twin serve`; nothing published. The existing tunnel can point at it later; nothing
  in the plan needs it.
- **Performance:** 279 k triangles is light for the PC's GPU. Per frame: about 12 rigid transforms, 4 limb meshes
  re-placed (vertex stations pre-computed once), 4 tubes. Payload about 3.3 MB for 241 samples with shapes
  (measured tonight), gzip on. Cold build 64 s once, then a disk cache; the server warms the default build at start.
- **Phone:** responsive layout (panels collapse into drawers, timeline full width), touch orbit (OrbitControls has
  it), pixel ratio capped at 2, MSAA off on small screens. Cheap, in TWIN-11. The 3D page at 570 px wide today
  shows only the part tree, so this is needed.

## 7. Tasks

Thirteen tasks. `spec` of each queue entry points to this file and the section below. File ownership is exclusive
within a wave. Wave 1 has no dependencies and can run tonight in parallel.

| ID | Title | Tier | SW | Deps | Wave |
|---|---|---|---|---|---|
| TWIN-1 | The picked build runs through all sims in one call | 3 | no | — | 1 |
| TWIN-2 | Viewer reads cycle contract v1; smooth playback, arrows with a legend | 2 | no | — | 1 |
| TWIN-3 | Part map: CAD nodes to sim bodies, with each part's pose in the mesh | 2 | no | — | 1 |
| TWIN-4 | Effort model: utilisation rows from the handoffs | 3 | no | — | 1 |
| TWIN-5 | Shot in the cycle contract: launch, after-shot, bolt, dry fire, tension arrows | 3 | no | TWIN-1 | 2 |
| TWIN-7 | The CAD parts move: rigid parts, bending limbs, strings | 2 | no | TWIN-2, TWIN-3 | 2 |
| TWIN-12 | Hand stress rows for the parts with no model | 3 | no | TWIN-4 | 2 |
| TWIN-6 | Twin API: builds, timeline, shot re-run by bolt mass, cache | 2 | no | TWIN-5 | 3 |
| TWIN-8 | Effort in the payload and the end-to-end consistency test | 3 | no | TWIN-4, TWIN-6 | 4 |
| TWIN-9 | Shot mode in the viewer: slow motion, bolt slider, dry fire, read-outs | 2 | no | TWIN-6, TWIN-7 | 4 |
| TWIN-10 | Effort colours, legend, part detail panel, final force arrows | 2 | no | TWIN-8, TWIN-9 | 5 |
| TWIN-11 | Polish, phone layout, screenshots, performance | 2 | no | TWIN-10 | 6 |
| TWIN-13 | SolidWorks: export the current assembly once; rebuild the mesh set | 2 | **yes** | CAD-R, TWIN-3 | late |

Every task: frame B; LF line endings; no existing test edited or removed; no threshold changed; `README.md` of
`px2_twin/web/3d` updated when the viewer changes; handoff `docs/handoffs/<ID>.md` with what was built, what is
still missing and a `## Decisions` section.

### TWIN-1

**Goal.** `run_build("p2_pick")` returns a `TwinResult` (same type as `TwinEngine.run`) for Gabriel's picked build:
cam D, 30 x 5 limbs, the CAD Load string, the final trigger. Today no code path does this.

**Owns.** New: `px2_twin/twin/__init__.py`, `px2_twin/twin/build.py`, `px2_twin/twin/test_build.py`,
`data/twin/builds/p2_pick.json`, `data/twin/builds/p2_pick_latch_spec.json`, `docs/handoffs/TWIN-1.md`. Additive edit
only: `px2_twin/sims/shot_dynamics/sim.py` (see below). Nothing else.

**Spec.**
- A build definition file names: preset `str03_pick_camD_30x5`, CAD snapshot, cam = D (built with
  `string_opt.build_pick.cam_polylines_d`, the function STR-03 and BAL-04 used), string length kink 3.5236, nock
  kink 1.25, latched x −183.135, bolts 154 / 250 / 400 gr, EA 300 kN nominal with the band 75 / 1200, and the latch
  profile spec. Each value carries its source (handoff and section).
- `run_build` runs the registered sim modules in DAG order (`TwinEngine.execution_order`), passing each sim its
  inputs from the definition (`draw_force.run(..., length_kink_y, cam_polylines)` exists already), then
  `target_checks` and the same summary as the engine, and returns a `TwinResult`. The engine itself is not edited.
- `ShotDynamicsSim.run` gets one new optional argument `cam_polylines=None`, passed to its own draw_force solves
  (the family and the nut probe), as `after_shot_pick._init` does by hand. Default None changes nothing; bump the
  sim's minor version and say so in its version comment. Check that the other sims take cam D only through
  `upstream["draw_force"]`; if one re-solves draw_force on its own, give it the same additive argument and list it.
- Latch: the final layout. Build the spec the way `docs/trigger_nut/tn_latch.py` does (TRIG-FIX spec with the
  steel-nut outline, nut pivot z 16.0), commit it as `p2_pick_latch_spec.json`, and set it through a copy of the
  design (`latch.profile_spec_file`, `latch.nut_pivot_B`, and the materials of DESIGN_LOCK §3). If the steel-nut
  outline cannot be produced in the session, use `docs/trigger_fix/trigfix_spec.json` unchanged and write that
  limit in the build's `notes` (it is then shown in the viewer).
- Disk cache: results stored under `scratch/twin_cache/` keyed by a hash of the definition, the preset, the
  snapshot and the sim versions; `python -m px2_twin.twin.build p2_pick` warms it and prints a summary.
- If the latch sim does not capture or release on the pick, do not tune anything: keep the result, report it in the
  handoff with the failing checks, and still deliver the bow side.

**Acceptance.**
- `run_build("p2_pick")` reproduces, read from the files in the test: `docs/strings/build_pick_metrics.json` pick
  row (stored energy 15.24 J, latched 331.1 N, hooks 370.7 N, rear stop 388.0 N, hand 92.4 N at E 35) within 1e-6
  relative, and `docs/ballistics/after_shot_pick.json` `bal03` runs (E 15.068 J; 154 / 250 / 400 gr and dry fire:
  speed, Tp, Ts, axle, clamp) within 1e-3 relative.
- `TwinEngine().run` on every committed preset gives byte-identical output before and after (shown for
  `frozen_2026_11_29` and `cad_baseline` in the test).
- `CycleModel.from_result(run_build("p2_pick"))` builds a timeline; the handoff lists its seams and every check that
  is not PASS, with one line each on why.
- The handoff states the cold and cached run times.

**Tests.** `tests/test_line_endings.py tests/test_golden.py tests/test_gabriel_limits.py px2_twin/twin px2_twin/sims/shot_dynamics/test_sim.py`

### TWIN-2

**Goal.** The 3D viewer reads the real cycle contract (v1, `POST /api/cycle`) instead of its draft adapter, and
plays it smoothly.

**Owns.** `px2_twin/web/3d/cycle.js`, `viewer.js`, `overlays.js`, `index.html`, `viewer.css`, `README.md`,
`test_viewer3d.py`; new `px2_twin/web/3d/playback.js`; `docs/handoffs/TWIN-2.md`. The draft adapter is moved to
`px2_twin/web/3d/_archive/` only if nothing uses it any more; otherwise it stays as the fallback.

**Spec.**
- Reader for contract v1: phases, segments, samples (poses, shapes, scalars, forces, contacts, missing), seams,
  events, validation. Unsimulated segments show "no simulation"; `basis` other than `sim` or `derived` is drawn
  dashed or amber as today, with the same badges.
- Playback: play / pause, speed 0.25x to 4x, loop, phase chips on the timeline that jump to a phase, keyboard
  (space, arrows). Motion between two adjacent samples is blended for drawing only; every number on screen is the
  value of one payload sample (rule 3.2-2).
- Force arrows: 3D arrows (shaft and head, not thin lines) with length proportional to force, one global scale with
  a legend ("this length = 100 N"), a scale control, and a label with value, unit and provenance chip on hover or
  selection. Colour by what the force acts on.
- `window.PX2V` gains `readouts()` (the values currently shown, as data) and `sampleIndex()`, for the tests.
- The preset and overrides behaviour of the page, the embed mode and the 2D app are unchanged.

**Acceptance.**
- The page loads `/api/cycle` (v1) and plays all simulated phases of the default preset without a console error.
- pytest: a Python test loads the same payload the viewer loads and checks the reader's expectations (every sample
  has the fields the viewer reads; every force has a point and a direction or is skipped with a reason).
- The headless self-test passes with new steps: play advances the sample index; `readouts()` equals the payload
  sample at three chosen indices; the arrow legend's scale equals the arrows' length per N.
- All existing tests of `test_viewer3d.py` pass unchanged.

**Tests.** `tests/test_line_endings.py tests/test_cycle_contract.py tests/test_api.py px2_twin/web/3d/test_viewer3d.py`

### TWIN-3

**Goal.** A re-runnable tool that maps every mesh node to a contract part and finds each moving part's pose in the
mesh, so the viewer can move the CAD.

**Owns.** New: `tools/twin_partmap.py`, `tests/test_twin_partmap.py`, `px2_twin/web/3d/twin/partmap_px2_2026-11-15.json`,
`docs/handoffs/TWIN-3.md`. Reads only: `data/meshes/*/parts.json`, the GLB (through `trimesh`), CAD snapshots, the
contract's `parts()`.

**Spec.**
- `python -m tools.twin_partmap --mesh <id> [--preset cad_baseline]` writes `partmap_<id>.json`: for each contract
  part id (`lever, midarm, carriage, nut, sear, trigger, cam_left, cam_right, limb_tip_left, limb_tip_right`):
  the node names, `cad_pose` (origin_B, axis_B, angle_deg: the part's contract pose in this mesh), how it was found
  and the residual; for `limbs`: the node of each of the four limbs and the contract shape id it follows; for
  `string`: the CAD string and cable nodes to hide, with their measured diameters; `static`: every other node.
- Name rules live in one table in the tool (product-name patterns per part), so a new export with renamed parts
  needs one edit. Every node lands in exactly one group; unknown nodes inside a moving sub-assembly are listed under
  `unassigned` (they stay static and are reported).
- `cad_pose` comes from mesh features: pin, dowel and bore bounding-box centres for origins; the direction between
  two features for angles (lever: pivot to joint pin; midarm: joint pin to rear pin; carriage: rear pin to front
  pin; cams: `cad.load_pose.phi_deg` checked against a mesh feature; nut, sear, trigger: pivot pin plus the
  snapshot's latch polygons at the CAD pose). The preset used is the one that matches the mesh (`cad_baseline` for
  the 2026-11-15 export, as the viewer's README says).
- Check, in the tool and in the test: reference points of each part placed with `cad_pose` land on the mesh
  features within 0.5 mm. A part that fails is written with `animated: false` and the reason; the tool does not fail.
- `--check` exits 1 if the committed map differs from a fresh run.

**Acceptance.**
- The committed map covers all 191 nodes exactly once; the handoff gives the table part, node count, residual.
- At least lever, midarm, carriage, both cams and both limb-tip groups are `animated: true` with residual
  ≤ 0.5 mm; any part that is not is named in the handoff with what is missing.
- The four limbs are matched to their shape ids by side and height, and the test proves it from bounding boxes.
- The tool runs on a second mesh id without code changes other than the name table (shown by a unit test on a
  renamed synthetic manifest).

**Tests.** `tests/test_line_endings.py tests/test_twin_partmap.py px2_twin/web/3d/test_viewer3d.py`

### TWIN-4

**Goal.** One table and one function that turn a sim load into stress, allowable and utilisation per part, using
only numbers from the handoffs.

**Owns.** New package `px2_twin/effort/` (`__init__.py`, `model.py`, `rows.json`, `test_effort.py`),
`docs/twin/effort_model.md`, `docs/handoffs/TWIN-4.md`. Nothing else.

**Spec.**
- `rows.json`: one row per check in section 5's "model exists" lines. Fields: `part` (a contract part id or a named
  static group such as `plate_slider_notch`), `cad_products` (CAD product-name patterns it colours), `check`, `load`
  (one of the load names below), `k`, `n`, `stress_unit`, `allowable`, `allowable_basis` (yield, strain limit,
  break load, contact allowable), `material`, `source` (file and section or JSON key), `tag`, `valid_for` (shots,
  dry fire, static draw, rear stop only), `note`.
- `k` is derived in the test from the source JSON where one exists (`docs/as_size/hand_checks.json`,
  `cam_post_fe.json`, `cam_h1_fe.json`, `clamp_plate_fe.json`, `docs/strings/plate_slider_notch_round_metrics.json`,
  `clamp_edge_pick_results.json`, `docs/trigger_nut/tn_final.json`, the TRIG-CHK tables), not typed twice. A row
  whose source gives stress at one load only uses `k = stress / load^n` with the exponent of the source's own
  formula; a row whose source does not allow scaling (for example a contact pressure solved on one shape) is marked
  `valid_for` that case only and is not scaled.
- Load names (the contract of this module; TWIN-5 and TWIN-8 fill them): `Tp_N` (per primary half), `Ts_N` (per
  cable), `axle_N`, `clamp_N` (tip on limb), `limb_strain_pct`, `hook_N` (string on the carriage hooks),
  `nut_string_N` (string on the nut), `N_ns_N`, `N_st_N` (latch contact normals), `midarm_N`, `hand_N`, plus sim
  stresses passed through as they are (`carriage flank`, `pin bending`, `rear pin`) with their own limits.
- `utilisation(loads: dict) -> dict[part, {u, governing_row, rows: [...]}]`; a row whose load is missing returns
  no value. `parts_without_model(cad_products) -> list` gives the grey list with the reason.
- `docs/twin/effort_model.md`: the table for humans, and the list of parts with no model.
- TENS-OPT is changing the cable anchor: rows for CableKnob and Tensioner carry their source and are replaced when
  it lands; say so in the note.

**Acceptance.**
- For every row, the function fed the handoff's load returns the handoff's stress and margin to the printed
  precision (for AS-SIZE: all five load cases of its table 2 for each row taken from it).
- No row without a source file that exists in the repository; no allowable that is not the handoff's.
- The limb row gives 1.00 at 0.770 % strain; the string rows use 6000 N and 7200 N.
- `parts_without_model` lists at least midarm, lever, slotted body plates, riser limb pocket, BoltGuide, bolt.

**Tests.** `tests/test_line_endings.py tests/test_gabriel_limits.py px2_twin/effort`

### TWIN-5

**Goal.** The cycle contract carries the shot: `launch` and `after_shot` come from shot_dynamics, the bolt has a
pose, and string, cable and tip forces are arrows. Dry fire is a mode.

**Owns.** `px2_twin/core/cycle.py`, `px2_twin/core/cycle_adapters.py`, `docs/core/cycle_contract.md`,
`docs/core/cycle_contract.schema.json`, `tests/test_cycle_contract.py` (new tests added, none edited),
`docs/handoffs/TWIN-5.md`. Additive edit allowed in `px2_twin/sims/shot_dynamics/sim.py` and `schema.py` only if a
field the contract needs is computed by the model and not exported (for example the limb strain at each timeline
sample, or the bolt position after exit); never a new computation in the adapter.

**Spec.**
- Contract 1.2.0, additive: `launch` = shot_dynamics timeline samples from release to exit, coordinate `time_s`;
  `after_shot` = samples from exit to the sim's `t_end`. Samples are re-indexed, never recomputed; between two
  native samples linear, as the contract already says. `CycleModel.from_result(..., shot="timeline" | "dry_fire")`
  selects which shot_dynamics result is used; the default keeps today's bolt.
- Per sample from the shot timeline: cam and limb-tip poses (left as given, right mirrored and marked `mirrored`),
  limb shapes, string and cable shapes, nock, bolt pose (`bolt` becomes `rigid` with `bolt_x_B`; after exit only if
  the sim carries it, otherwise `missing`), scalars (time, speed, Tp, Ts, contact flag, energy items if exported).
- Forces, in loading and in the shot: `string_tension_<side>` and `cable_tension_<side>` (value from the sim,
  direction along the leg from the shape, basis `derived`), `pin_load_<side>`, `tip_on_limb_<side>`, in addition to
  the forces already there. The trigger, carriage and lever keep their held state during the shot, marked `held`.
- The seam between `release` and `launch` (string x, energy basis) is reported as a `Seam`.
- With the frozen and `cad_baseline` presets everything before `launch` is unchanged sample for sample.

**Acceptance.**
- New tests: every `launch` and `after_shot` native sample equals its shot_dynamics timeline sample exactly;
  nothing in those phases has basis `adapter` except what is listed in the handoff; dry-fire timeline ends at the
  brace crossing; the bolt is absent in dry fire.
- All 27 existing tests of `tests/test_cycle_contract.py` pass unchanged; the schema file test passes with the
  regenerated schema.
- `POST /api/cycle` still answers as before for callers that do not ask for the shot mode.
- On `run_build("p2_pick")` the launch samples give the BAL-04 peaks (Tp 447.1 N at 250 gr) at the sample that
  holds the peak, within the timeline's 50 µs resolution; the handoff states the difference.

**Tests.** `tests/test_line_endings.py tests/test_cycle_contract.py tests/test_trajectory_continuity.py tests/test_api.py px2_twin/twin px2_twin/sims/shot_dynamics/test_sim.py`

### TWIN-6

**Goal.** The API the viewer uses for the twin: builds, one timeline per shot setting, live re-run for a new bolt
mass.

**Owns.** New: `px2_twin/twin/service.py`, `px2_twin/twin/test_service.py`, `tests/test_twin_api.py`,
`docs/handoffs/TWIN-6.md`. Edit: `px2_twin/api/server.py` (new routes only, GZip middleware).

**Spec.**
- `GET /api/twin/builds`: the build definitions with their notes. `POST /api/twin/timeline {build, bolt_gr,
  dry_fire, ea_kN, n}`: the cycle timeline for that shot, plus `shot` (the ShotRow: speed, energy, efficiency, peaks
  with their times), `build` (definition and notes) and `cache` (hit or computed, seconds).
- A new bolt mass re-runs only `shot_dynamics.model.simulate` on the build's cached family and fields (one per
  EA), then rebuilds the two shot phases; the loading phases are reused. Limits: 100 to 600 gr, step 1 gr; EA one of
  75 / 300 / 1200. Results cached in memory and on disk. Requests are serialised (one solve at a time).
- The server warms the default build in a background thread at start; until then the endpoint answers 202 with a
  progress text. Existing routes and their defaults are unchanged.
- No physics here: the service calls the sims and the adapter.

**Acceptance.**
- `tests/test_twin_api.py`: the 154 / 250 / 400 gr and dry-fire answers equal `run_build` + `CycleModel` computed
  directly; changing `bolt_gr` changes no sample before `launch`; a mass between the reference ones (for example
  300 gr) equals a direct `simulate` call with the same inputs.
- A warm request for a cached mass answers in under 1 s; a new mass in under 10 s on this PC (stated in the
  handoff with measured times).
- `tests/test_api.py` passes unchanged.

**Tests.** `tests/test_line_endings.py tests/test_api.py tests/test_twin_api.py tests/test_cycle_contract.py px2_twin/twin`

### TWIN-7

**Goal.** The CAD moves with the simulation: rigid parts, bending limbs, strings and cables.

**Owns.** New: `px2_twin/web/3d/animate.js`, `px2_twin/web/3d/test_animate.py`, `docs/handoffs/TWIN-7.md`. Edit:
`viewer.js` (hooks), `index.html`, `README.md`, `checks/render_checks.py` (new steps).

**Spec.**
- Rigid parts: for each `animated` part of the part map, apply `pose(u) ∘ cad_pose⁻¹` to its nodes. The same maths
  exists in Python (`cycle.place_rigid`); `test_animate.py` computes expected node positions for chosen samples in
  Python and the headless self-test compares them with the page's (`window.PX2V.partMatrix(id)`), within 0.01 mm.
- Limbs: on load, for each limb mesh, compute per vertex the arc-length station and the offset from the limb's
  centreline in the CAD pose (the centreline at the sample matching the CAD pose); per frame, place each vertex on
  the current centreline. Normals recomputed. The clamped root does not move (test: root vertices within 0.05 mm).
- Strings and cables: CAD bodies hidden; tubes along the contract shapes with the measured diameters. Where a
  shape is `mirrored` or assumed it keeps the dashed or amber style.
- Parts with `animated: false` stay static with a small "not animated" mark in the part tree.
- A badge shows the mesh set and whether it matches the build ("geometry: CAD of 2026-11-15, not this build").

**Acceptance.**
- Self-test: at full draw, each animated part's feature points sit on the sim's points within 0.5 mm (same
  tolerance as the part map); at brace the cams' angle equals the payload's.
- Playing the whole loading sequence produces no console error and no part jumps at a segment boundary beyond the
  reported seams.
- Screenshots of brace, half draw, full draw, latched and stowed are written by `render_checks.py`.
- Existing self-test steps (orbit, pick, looks, overlays, slider) pass.

**Tests.** `tests/test_line_endings.py tests/test_twin_partmap.py px2_twin/web/3d`

### TWIN-8

**Goal.** Each timeline sample carries the effort of every part, and one test file proves the chain sims → API.

**Owns.** New: `px2_twin/twin/effort_timeline.py`, `tests/test_twin_consistency.py`, `docs/handoffs/TWIN-8.md`.
Edit: `px2_twin/twin/service.py` (add the `effort` block to the answer).

**Spec.**
- For each sample, build the loads dict of `px2_twin.effort` from the sample's scalars, forces and contacts (a
  fixed name map, in one table), call `utilisation`, and attach `effort[part] = {u, row, stress, allowable, tag}`
  plus, once per timeline, the rows table and the list of parts with no model. Also the peak over the timeline per
  part with the sample where it occurs.
- A row is evaluated only where its `valid_for` matches the phase.
- `tests/test_twin_consistency.py`: (a) every scalar and force in the API answer equals the sim output it is
  labelled with (walk the payload by `source`); (b) the effort of each part at the 154 gr peak equals the AS-SIZE
  table value for that part and case; (c) dry fire at EA 300 and 1200 gives AS-SIZE's dry-fire columns;
  (d) no part has an effort value without a row, and every `no model` part has none.

**Acceptance.**
- The four checks above pass on `p2_pick`.
- The handoff lists, for 154 / 250 / 400 gr and dry fire, the governing part and its peak utilisation, next to the
  AS-SIZE figure it reproduces.

**Tests.** `tests/test_line_endings.py tests/test_twin_consistency.py tests/test_twin_api.py px2_twin/effort px2_twin/twin`

### TWIN-9

**Goal.** Shooting in the viewer, on the picked build.

**Owns.** New: `px2_twin/web/3d/shot.js`, `px2_twin/web/3d/hud.js`, `docs/handoffs/TWIN-9.md`. Edit: `viewer.js`
(hooks), `cycle.js` (loader for `/api/twin/timeline`), `index.html`, `viewer.css`, `README.md`, `test_viewer3d.py`
(new tests), `checks/render_checks.py`.

**Spec.**
- A build selector (default `p2_pick`; the plain presets stay reachable as today).
- Two clocks on one timeline: loading phases play at a display pace and are labelled "not to time scale"; launch
  and after-shot play in real time slowed down, with the factor shown ("slow motion 1/400") and the time since
  release in ms. Slow-motion control from 1/100 to 1/2000.
- Controls: Load, Shoot, Load and shoot; bolt-mass slider with the three reference bolts marked (154 / 250 / 400 gr)
  that calls the API on release of the slider and shows "computing"; dry-fire switch (the bolt disappears, a
  warning chip says dry fire); string stiffness 75 / 300 / 1200 kN marked `assumed`.
- Bolt: parametric shape from the bolt sim's design data for the nearest designed bolt, labelled as such; placed at
  the payload's bolt pose; hidden where the payload says `missing`.
- HUD read-outs, all payload fields with unit and provenance chip: draw force, hand force, stored energy, time,
  bolt speed, kinetic energy, efficiency, Tp, Ts, axle and tip loads now and at their peak, limb strain, the checks
  summary (pass / warn / fail counts) with a link to the list.
- An event strip on the timeline: catch, latched, sear break, string taut, bolt exit, stop peak (from the payload's
  events and the shot row's times).

**Acceptance.**
- Self-test: moving the slider to 300 gr triggers one API call and the HUD speed equals the answer's `v_bolt_mps`;
  `readouts()` equals the payload sample at three samples in launch; dry fire hides the bolt.
- pytest on the data the viewer loads: the answer for `p2_pick` has every field the HUD reads.
- Screenshots: release, mid-stroke, exit, stop peak, for 154 and 400 gr and dry fire.
- No number in `shot.js` or `hud.js` is computed from other numbers (reviewed by the auditor; conversions of unit
  for display are allowed and listed in the handoff).

**Tests.** `tests/test_line_endings.py tests/test_twin_api.py px2_twin/web/3d`

### TWIN-10

**Goal.** Parts change colour with effort; forces are complete and readable.

**Owns.** New: `px2_twin/web/3d/effort.js`, `docs/handoffs/TWIN-10.md`. Edit: `overlays.js` (the `stress` overlay
becomes real), `viewer.js` (hooks), `hud.js`, `viewer.css`, `README.md`, `test_viewer3d.py`, `checks/render_checks.py`.

**Spec.**
- Colour map on utilisation: a perceptually even scale from cool to hot, 0 to 1.0, with a distinct colour above 1.0
  (over the allowable) and neutral grey with a hatch or "no model" tag for parts without a row. Legend with ticks at
  0, 0.5, 1.0 and the words "stress / allowable". Two modes: "now" (this sample) and "peak of this shot".
- Colouring is per part (the governing row). Limbs may show a gradient along their length only if draw_force
  exports the strain per station; otherwise one colour from the peak strain.
- Click a part: panel with its rows (check, load now, stress, allowable, utilisation, source file, tag) and the
  scaling note of section 5. A grey part's panel says "no model" and what it would take.
- Force arrows: string and cable tensions, limb-tip loads, axle loads, hook and nut loads, nut-sear and
  sear-trigger contact forces, slot normals, midarm force, hand force and trigger finger force; toggles per family;
  one scale with the legend; values on hover.
- "Engineering" look uses the colour map on flat shading; "realistic" look tints the PBR materials.

**Acceptance.**
- Self-test: for three samples, each part's displayed utilisation equals the payload's `effort`; a part without a
  row has the no-model state; the legend's stops equal the colour function's.
- At the 154 gr stop peak the cam shows the AS-SIZE post-root utilisation (0.75); in dry fire at EA 1200 it is above
  1 and shown in the over-limit colour.
- Screenshots: full draw, stop peak (154 gr), dry fire EA 1200, a no-model part selected.

**Tests.** `tests/test_line_endings.py tests/test_twin_consistency.py px2_twin/web/3d`

### TWIN-11

**Goal.** It looks finished, works on the phone, and is easy to open.

**Owns.** `px2_twin/web/3d/*` (styling, camera, layout), `px2_twin/web/index.html` and `view_switch.js` (entry
point only), `docs/show/twin/` (screenshots), `docs/twin/HOWTO.md`, `docs/handoffs/TWIN-11.md`.

**Spec.**
- Camera presets (hero three-quarter, side, top, trigger close-up, cam close-up) with smooth moves; optional
  "follow the bolt". Ground grid and soft shadow, tuned lighting, anti-aliased arrows and tubes, motion that eases.
- Layout: HUD cards, collapsible side panels, timeline with phase colours and event marks; phone layout under
  768 px (drawers, large touch targets, pixel ratio cap, MSAA off).
- First load: progress text while the build warms; errors shown in plain words.
- `docs/twin/HOWTO.md`: how to start it, how to rebuild the mesh set and the part map after a CAD change, how to
  add an effort row, how to add a build.
- Frame time measured in the headless GPU run and on a 390 px viewport; stated in the handoff.

**Acceptance.**
- All viewer tests and render checks pass at desktop size and at 390 x 844.
- The main app's 3D button opens the twin on `p2_pick`; the 2D panels are unchanged.
- Screenshot set committed under `docs/show/twin/` (each under 1 MB).

**Tests.** `tests/test_line_endings.py tests/test_api.py px2_twin/web/3d`

### TWIN-12

**Goal.** Fewer grey parts: hand stress rows for the main loaded parts nobody sized.

**Owns.** New: `docs/twin/hand_rows.py`, `docs/twin/hand_rows.json`, `docs/twin/hand_rows.md`,
`px2_twin/effort/rows_hand.json`, `px2_twin/effort/test_rows_hand.py`, `docs/handoffs/TWIN-12.md`. Edit:
`px2_twin/effort/model.py` only to load the second rows file.

**Spec.**
- Parts: midarm (axial stress, pin bearing at both eyes, eye lug net section), lever crank (bending at the pivot
  from the hand force and the midarm force, pivot bearing), slotted body plates (slot-flank bearing from the slot
  normals), riser limb pocket and retainers (bearing and screw group from STR-08's root reactions), trigger pivot
  pins and their plate bores if CAD-D4's geometry is final (otherwise list them as still "no model").
- Method as AS-SIZE: closed-form rows, geometry read from the CAD snapshots named in the row, material and
  allowable from the CAD-D materials table and DESIGN_LOCK, loads from the sims (static draw, rear stop, and the
  shot peaks where the load path carries them). Every dimension cites its snapshot file and key.
- Each row is a result, not a redesign: a utilisation above 1 is reported in the handoff with its numbers and is
  not "fixed" here.

**Acceptance.**
- Each new row: formula, inputs with sources, stress, allowable, margin, tag; reproduced by `hand_rows.py` into
  `hand_rows.json`, and the effort test derives `k` from that file.
- No geometry value typed without a snapshot reference; any dimension not found in a snapshot leaves that row out
  and the part stays "no model" (listed).
- The handoff's first table: part, worst case, utilisation, and any part above 0.77 flagged for the coordinator.

**Tests.** `tests/test_line_endings.py tests/test_gabriel_limits.py px2_twin/effort`

### TWIN-13

**Goal.** The viewer shows the current CAD. One small SolidWorks job, re-runnable.

**Owns.** New mesh set under `data/meshes/<id>/` and its served mirror, `px2_twin/web/3d/meshes/index.json`,
`px2_twin/web/3d/twin/partmap_<id>.json`, a STEP file in the OneDrive PX2 `STEP` folder with a dated name,
`docs/cad/TWIN-13_export.md`, `docs/handoffs/TWIN-13.md`.

**Spec.**
- SolidWorks, read-only on the model: open `Assemblies\PX2.SLDASM`, activate the Load configuration, check zero
  rebuild errors, Save As STEP AP214 to `STEP\PX2_<yyyy-mm-dd>.STEP` (a new file; the 2026-11-15 `PX2.STEP` is not
  overwritten). No part, sketch, mate or configuration is edited or saved. Close without saving.
- Then, no SolidWorks: `python -m tools.mesh_pipeline --step <file>` (frame check on the 6X25 axle must PASS),
  `python -m tools.twin_partmap --mesh <id> --preset <the build's>`; update the name table if parts were renamed.
- The old mesh set stays selectable (`?mesh=px2_2026-11-15`).
- `docs/cad/TWIN-13_export.md`: the exact steps as a how-to, so the export is repeated after any later CAD change.

**Acceptance.**
- Frame check PASS; part map residuals ≤ 0.5 mm for every animated part, or the part listed with the reason.
- The viewer's badge reads the new mesh id and "matches this build" for `p2_pick`: the simulated full-draw cam
  axle is within 1.0 mm of the mesh's (the viewer's existing pose check).
- CAD files unchanged: modification times of the Assemblies and Components folders before and after, in the handoff.
- Committed files under 50 MB each.

**Tests.** `tests/test_line_endings.py tests/test_twin_partmap.py px2_twin/web/3d/test_viewer3d.py`

## 8. Risks and what is missing

**Risks.**
1. **The picked build as one chain is new (TWIN-1).** The latch sim has only been run on the pick's forces through
   separate scripts. Mitigation: TWIN-1 delivers the bow side regardless and reports the latch state; nothing is tuned.
2. **Stand-in geometry is not the picked build** until TWIN-13 (old cam outline, 25 mm limbs). Mitigation: badge on
   screen; TWIN-13 or Gabriel's two-minute STEP export fixes it.
3. **The shot model's limits become very visible when animated:** instant release, lumped string, EA assumed. Dry-fire
   loads swing five-fold over the EA band (BAL-04). Mitigation: EA is a labelled choice; BAL-11's non-converged
   loads are not shown; "simulated, not validated" stays on screen.
4. **Effort scaling.** FE rows are linear in load only for the handoff's load direction; contact rows are not
   linear. Mitigation: exponent and `valid_for` per row, direction note in the panel, test against every tabulated
   case, audit at tier 3.
5. **Viewer tasks share `viewer.js`.** Mitigation: new modules per feature and a serial chain 2 → 7 → 9 → 10 → 11.
6. **Headless browser tests are slow** (software rendering, up to 240 s). Mitigation: the numeric checks run in the
   in-page self-test once per test; screenshots stay in `render_checks.py`, outside pytest.
7. **CAD is still changing** (CAD-A3, D4, R, Z; TENS-OPT). Mitigation: the mesh set, the part map and the effort
   rows are all regenerated by commands; rows carry their source.

**Missing sims or data (shown as "no simulation" or "no model", not filled in).**
- Trigger and nut dynamics at release (latch_contact is quasi-static; the shot starts from an instant release).
- Ring-down after the stop with accepted loads (BAL-11's distributed model does not converge on pin and clamp loads).
- The unloaded return stroke of the carriage and the hand force on it (adapter path, assumed).
- Bolt flight after it leaves the string, unless shot_dynamics already carries it (TWIN-5 checks).
- String wrap on the cam as a drawn arc (the contract draws straight legs to the tangent point).
- Stress models for the grey parts of section 5 (TWIN-12 covers the main ones).
- Any measured value: string EA, limb E, masses, efficiency. The calibration path (CORE-03) already exists for when
  bench numbers arrive.

## Decisions

- **Build on the existing viewer and the cycle contract** (alternatives: a new viewer, a separate animation data
  format). The contract already carries poses, shapes, forces, provenance and 27 tests; extending it undoes nothing.
- **A build definition plus `run_build`, engine untouched** (alternatives: put the cam into `DesignSpec` or the CAD
  snapshot; add sim arguments to `TwinEngine.run`). The definition reuses exactly the calls STR-03 and BAL-04 made,
  so their numbers are reproduced, not re-derived; the schema, the presets and the golden tests are not disturbed.
  Making the cam a first-class design input is the cleaner long-term fix and is left for after CAD-Z.
- **Geometry: existing STEP → GLB pipeline, one late export** (alternatives: per-part SolidWorks export, parametric
  shapes). Next to it, the cheap option: Gabriel saves the STEP himself. Coordinator or Gabriel picks.
- **Parts move by a rigid delta from the CAD pose; limbs by re-placing the mesh on the sim's centreline**
  (alternatives: segmented limbs, parametric limbs). Uses the real shapes and only the sims' poses.
- **Effort = handoff stress scaled by the sim's load, per row, with the source's exponent** (alternative: new FE in
  the loop). Cheapest correct; every colour traces to a handoff line. Parts without a row are grey.
- **Bolt mass runs live, never interpolated** (alternative: a pre-computed mass table with interpolation). One solve
  takes 0.8 to 6 s; interpolating peaks between masses would be a second model.
- **No new dependency.** Post-processing addons listed as optional for the coordinator.
- **TWIN-13 depends on CAD-R, not CAD-Z.** CAD-Z waits for Gabriel's manual edits (GAB-EDITS); the export is
  re-runnable, so it is not worth blocking on. If the coordinator prefers the final pack, move the dependency.
- **Tier 3 for TWIN-1, 4, 5, 8, 12** (numbers that feed what Gabriel reads); tier 2 for viewer and tooling tasks.
