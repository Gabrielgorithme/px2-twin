# PX2 twin workstation (`/web/3d/ws.html`)

The twin's main screen: the 3D assembly in the middle, the physics plots on the left, the mechanism sections under
the 3D view, the trigger section, the energy split and the validation table on the right, and one timeline at the
bottom that drives every window. Light engineering style (boxed axes, banded contour legend, colour only where it
means something).

**Nothing on this page is computed in the browser.** Every number is read from the twin's answer (the cycle payload,
`POST /api/twin/timeline`) or from the build's own data (`/api/twin/run_info`, `/api/twin/latch_geometry`,
`/api/twin/mechanism_geometry`, `/api/twin/audits`). The page only places, scales and colours those numbers.
Where the data has a gap, the window says so (hatched "no stress model", "no simulation", "no value now") rather
than filling it in.

"Audited" below means an independent reviewer passed the analysis. Nothing has been measured on a bench yet, so no
window shows a validated value. The status of each simulation is the payload's own (`validation.sims`), read live:
on 2026-12-04 `shot_energy` was audited, `slider_beam` was unaudited, and the others were "changed since the last
audit". The Sources badge in the tool strip shows the live count.

## Opening it

| URL | What you get |
|---|---|
| `ws.html` | the workstation, build `p2_pick` |
| `ws.html?build=<name>` | another build |
| `ws.html?present` | 16:9 presentation: 3D view, trigger section, shot plot, carriage and pin sections, energy, five-lane strip |
| `ws.html?present=shot` | 16:9 shot view: 3D view, string/cable tension, bolt speed, energy split, validation table |
| `ws.html?present=trigger` | 16:9 trigger view: the trigger section beside the 3D view and the latch forces (pick the Trigger camera for the cut-away) |
| `ws.html?present=45` | 4:5 crop (phone / social): 3D view, trigger, carriage, pins, cam |
| `ws.html?record` / `?record=45` | the scripted 45 s tour (plays by itself after 1.5 s) |
| `...&grab` | record mode without autoplay, for the frame grabber |
| `...&nodense` | skip the dense re-fetch (faster first paint, coarser curves) |

The tool strip also has the viewer's camera presets (Hero, Side, Top, Trigger with its cut-away, Cam) and
"follow bolt"; a chip over the 3D view names the parts a cut-away hides, with "show all".

On a phone (narrower than 768 px) the windows stack: 3D view first, then the sections, then the plots. The timeline
stays at the bottom; the "Shot" button next to it opens the shot controls and phase chips.

## Windows

| Window | Data source | Status | What it shows |
|---|---|---|---|
| Header tiles | `shot_energy`, `shot_dynamics`, run_info checks, `validation` | as the sims | shot energy, bolt speed, checks passed/warned/failed, number of coupled sims, bench tests (0) |
| Assembly (3D) | CAD meshes posed by the cycle payload's poses; colour = effort `u` (load / allowable) | as the sims | the crossbow at the cursor, parts coloured by how close they are to their allowable, in 10 bands; grey = no stress model, outline = no value now |
| Load / allowable legend | effort block of the payload | — | the banded contour scale (Abaqus style) and the most loaded part now |
| Readouts row | payload scalars at the cursor | as the sims | phase, draw force, hand force, string and cable tension, limb strain, stored energy, iglidur front pin pressure, latch forces, time since release, bolt speed |
| Draw force vs draw | `draw_force` | changed since audit | force on the string vs draw; shaded area = work stored in the limbs |
| Hand force at the grip vs draw | `carriage_statics` | changed since audit | hand force on the lever vs draw, with the hand-force limit |
| Iglidur W300 flank pressure vs draw | `carriage_statics` (`carriage_p1_MPa`, `carriage_p2_MPa`) | changed since audit | front and rear pin flank pressure along the stroke, W300 target 30 MPa and static limit 60 MPa lines |
| Limb strain vs draw | `draw_force` | changed since audit | peak limb strain vs draw, with the strain limit |
| Latch contact forces | `latch_contact` | changed since audit | nut-on-sear, sear-on-trigger and finger force through the trigger pull, trigger pull limit |
| Shot: string and cable tension | `shot_dynamics` | changed since audit | Tp and Ts vs time after release, first-taut and bolt-exit marks |
| Shot: bolt speed | `shot_dynamics` | changed since audit | bolt speed vs time |
| Carriage in its slots (side section) | `carriage_statics` forces and pressures; CAD slot ends from the 2026-12-01 as-built snapshot; carriage and slider sizes from the build | changed since audit | the carriage moving in the plate slots, sliders coloured by flank pressure / 60 MPa, string, midarm and pin-normal arrows; a GO / Over target / NO-GO line for the worst flank now; the whole-stroke check results in the footer |
| Pin section (W300 sliders) | `slider_beam` (full draw, per slider) + `carriage_statics` (live, per pin) | slider_beam unaudited | both pins in section through the plates; slider fill = pressure now; grey numbers = slider_beam's per-slider peak at full draw; live normal force per pin |
| Cam and limb tip (plan) | `draw_force` poses and shapes; cam tracks from the build | changed since audit | the cam turning, primary string and cable legs, axle load, limb tip coloured by the limbs' effort |
| Trigger section | `latch_contact` outlines and contact forces | changed since audit | nut, sear and trigger in section at y = 0; nut and trigger filled by effort, sear hatched (no stress model); layer stack across y |
| Cocking linkage (side) | `carriage_statics` poses and forces | changed since audit | crank, midarm and carriage at the cursor, lever angle, hand force, midarm force |
| Where the shot energy goes | `shot_energy`, `shot_dynamics` | shot_energy audited | the energy split at bolt exit and the cross-check between the two shot models |
| Validation status | run_info checks, `docs/established` audit lines, subsystem map | as listed | per subsystem: checks, peak effort, audits, first open item |
| Five-lane strip and timeline | the payload | — | draw force, iglidur pressure, latch forces, string/cable tension, bolt speed across the whole cycle, one cursor; phase bands; "no simulation" where the latch gap is |

The 4:5 and 16:9 presentation modes and the record tour use the same windows.

## The tour (`?record`)

**Videos dropped for now (Gabriel, 2026-12-04).** The record mode stays in the page, but no videos are kept up to
date. The last renders are archived in `_archive/px2_twin_tour_16x9.mp4` and `_archive/px2_twin_tour_4x5.mp4`.
They predate TWIN-11's trigger cut-away: their trigger shots use the older push towards the grip.

45 s, muted, large captions whose numbers are the payload's values at the cursor:

| s | shot | camera / focus |
|---|---|---|
| 0–4 | title, number of coupled simulations, "nothing measured yet" | whole assembly |
| 4–15 | cocking: draw, string force, hand force | whole assembly |
| 15–19 | latched and stowed: nut-on-sear and sear-on-trigger forces (a short stretch with no simulation shows as "no value") | whole assembly |
| 19–22 | towards the trigger group | the camera moves to the viewer's Trigger preset; the right-side parts in front of the latch are hidden (cut-away) |
| 22–27 | trigger pull, up to the last sample before the sear lets go: finger force, sear-on-trigger force | 3D cut-away close-up, then the trigger section window enlarged |
| 27–36 | release and the shot in slow motion: time, bolt speed, string tension | back to the whole assembly (parts shown again) |
| 36–45 | validation: checks passed, warnings, bolt speed, 0 bench tests | the validation table, enlarged |


## Iglidur sliders: what the data gives today

- **Live, along the stroke:** one flank pressure per pin (`carriage_statics`, uniform across the pin's sliders,
  with a ×1.1 allowance for uneven sharing). The carriage and pin sections fill every slider on a pin with that
  value and say so in the footer.
- **Per slider:** only at full draw (`slider_beam` line contacts), shown as grey numbers.
- **When the payload carries per-slider values at every sample** (`samples[i].line_contacts` with `id`, `on_pin`,
  `y_range_B`, `load_N`, `p_mean_MPa`, `p_peak_MPa`, optional `pv_MPa_mps`), the same windows switch to them by
  themselves (`slidersOf` in `ws/series.js`) and the footer reads "per slider".
- Not in the data yet: pv (pressure × sliding speed) and sliding temperature. The rear pin in both flank models is
  the old Ø3 / 4.2 mm slot, while the CAD has Ø5 / 6.2 mm.

## Tools

- `px2_twin/web/3d/checks/ws_stills.py`: screenshots of the page at any sample, size and mode (hero stills, reviews).
- `px2_twin/web/3d/checks/ws_record.py`: renders the record tour to an MP4 frame by frame (deterministic, any fps),
  16:9 or 4:5, H.264, muted.
- `px2_twin/web/3d/checks/browser_life.py`: the one headless browser both scripts use. It is closed with its whole
  process tree (found by its own profile folder) even when a capture fails; `leftovers("px2")` lists any capture
  browser still alive. Run one capture script at a time (one browser, about 0.5 GB).
- **Run the viewer self-tests (`px2_twin/web/3d`) from PowerShell, not from a Claude Bash (Git Bash) tool.** Under
  that tool, `msedge.exe --dump-dom` hands over to a detached browser and returns at once with empty output, so every
  `--dump-dom` self-test reads "self-test did not run" (12-04: 9 failed, 6 errors there; 73 passed from PowerShell
  with the same code). The CDP-based capture scripts are not affected.
- `tests/test_twin_ui.py`: the read-only routes copy the build's data, the cam frame matches the payload's
  tangent points, the audit lines parse, and the routes answer 202 while the build warms.

## Files

`ws.html`, `ws/ws.css`, `ws/workstation.js` (layout and wiring), `ws/plot.js` (boxed plots and strip lanes),
`ws/sec2d.js` (2D section drawing), `ws/section.js` (trigger), `ws/mech.js` (carriage, pins, cam, linkage),
`ws/panels.js` (energy, validation), `ws/series.js` (reading the payload), `ws/record.js` (the tour),
`ws/_archive/` (the dark checkpoint).

## Hero stills (3840 × 2160, 2× of 1920 × 1080)

- `hero_1_workstation.png`: the full workstation at full draw (sample 100, latched), Hero camera.
- `hero_2_trigger_sear_release.png`: `?present=trigger` with the Trigger cut-away camera at sample 205, the last trigger-pull sample before the sear
  lets the nut go (nut on sear 534 N, sear on trigger 185 N, finger 0.7 N).
- `hero_3_shot_energy.png`: `?present=shot` at sample 222, mid-launch (bolt at 15 m/s, 4 ms after release).
