# TWIN-9: shot mode in the viewer on the picked build

Branch `run2/TWIN-9`. Spec: `docs/handoffs/TWIN-PLAN.md` section 7 "TWIN-9" (rules 3.2, tests 3.3). Uses TWIN-6's
twin API, TWIN-5's shot phases and TWIN-7's moving parts. The viewer computes no physics: every number on screen is
a payload field; the conversions listed below are for display only.

## What was built

- **`px2_twin/web/3d/shot.js`** (new): `ShotMode`. Build loading through the API (202 polled while the server warms
  the build), the shot controls, the slow-motion clock, the bolt mesh, the event marks.
  - Controls (`#shot-bar`): **Load** (first sample to the last stow sample), **Shoot** (first trigger-pull sample to
    the end), **Load and shoot**; slow motion 1/100, 1/200, 1/400 (default), 1/1000, 1/2000; **bolt slider** 100–600 gr,
    step 1, reference bolts 154 / 250 / 400 gr marked (datalist ticks and three buttons); `input` only moves the
    label, `change` (release) makes one `POST /api/twin/timeline` and shows a pulsing "computing … gr" chip;
    **dry-fire** switch (one call; red chip "DRY FIRE: no bolt on the string"; bolt hidden); **string EA**
    75 / 300 / 1200 kN with an `assumed` chip. A change made while a call runs is queued and sent after it.
  - Two clocks on one timeline: loading phases play at playback.js's display pace and the clock line says
    "<phase>: not to time scale (quasi-static sims, display pace)"; inside the timed shot samples (launch and
    after-shot samples with `time_s`) one wall second is 1/factor s of the shot; the clock line says
    "SHOT · slow motion 1/400 · t = 3.725 ms since release" (the nearest sample's `time_s`). Dry fire's after-shot
    has no simulated time: "no simulated time here · display pace".
  - Bolt: the nearest designed bolt by target grains (B154 / B250 / B400) from `GET /api/twin/run_info` (the bolt
    sim's `rows` of run_build and `bolts_v1.json`'s shaft, tang and point), drawn as a round-ended tang 2.5 × 4 × 18,
    a Ø5 shaft and a 10 mm cone, at the payload's `poses.bolt` (nock end, frame B); hidden where the sample has no
    bolt pose or lists `bolt` as missing. The status line says which design is drawn and that it is the nearest one.
  - Event marks on the timeline: catch, latched ("string now held by nut"), sear break ("held by free"), string
    taut (`shot.row.t_first_taut_ms`), bolt exit (dry fire: brace crossing; point result `t_exit_ms`), stop peak
    (point result `Tp_peak_t_ms`).
- **`px2_twin/web/3d/hud.js`** (new): `HUD_ROWS` (one table, the field each row reads), `hudData`, `renderHud`.
  Rows: draw force (`string_force_N`), hand force (`carriage_hand_N`), stored energy (`limb_energy_J`), E_shot,
  time since release (`time_s`), bolt speed (now `v_bolt_mps`, at exit point `v_bolt_mps`), bolt kinetic energy
  (`shot.row.KE_bolt_J`), efficiency (`shot.row.efficiency`), Tp, Ts (now and peak with its time), axle load (force
  `pin_load_left`, peak `axle_peak_N`), tip load (force `tip_on_limb_left`, peak `clamp_peak_N`), limb strain
  (`limb_strain_pct`), and the checks summary (pass / warn / fail counts of run_build's checks) with a link that
  opens the checks list. Each cell: value, unit, provenance chip, a tooltip with the field path, source and basis;
  a field the sample does not have shows "—" with the reason. `readouts()` carries the HUD data (`hud`).
- **`viewer.js`** (hooks): `?build=` mode (`loadBuild`, `applyPayload`, `renderShotHud`, `finishRun` shared with
  the preset path), the header Build selector, bolt update in `setU`, event marks in `renderBands`, animator hold
  gaps limited to what the animator draws (the payload's bolt pose is not a held part), the self-test
  `selftest=shot`, `PX2V.shot` and `PX2V.hud()`.
- **`playback.js`**: a `clock(u, dt)` hook (the shot's physical time) and `playRange(u0, u1)` / `stopAt`.
- **`cycle.js`**: `fetchTwin` (202 polling), `loadTwinTimeline`, `TWIN_REQUEST` (n 241, shapes on, the v1
  reader's request); readV1's launch assumption line says "shot_dynamics timeline samples" when the payload has a
  simulated shot.
- **API**: `GET /api/twin/run_info?build=` (`px2_twin/twin/service.py run_info`, a copy of run_build's checks and
  the bolt design; 202 while warming). The timeline answer has no checks list and no bolt geometry; adding them to
  it would break TWIN-6's payload-equality tests, so they come from this route.
- `index.html`, `viewer.css`, `README.md` (section "Shot mode"), `checks/render_checks.py` step 15,
  `test_shot.py` (new, 5 tests).

## Results (p2_pick, EA 300 kN; simulated values from the payload on assumed inputs: limb E, masses, EA)

| check (acceptance) | result |
|---|---|
| slider 262 → 281 → 300 gr (`input`), then release (`change`) | 0 calls while moving, **1** `POST /api/twin/timeline` on release, "computing" chip shown; answer 300 gr computed in 7.1 s under the headless browser (TWIN-6 measured 3.3 s alone) |
| HUD bolt speed at exit vs the answer's `shot.row.v_bolt_mps` (300 gr) | **37.992841887339075 = 37.992841887339075 m/s** (exact), shown "37.99 m/s"; the HUD "now" speed at that sample equals the sample's `v_bolt_mps` |
| `readouts()` vs the payload (fetched again by the test) at launch samples 217, 222, 227 (t 0.692, 4.150, 7.608 ms) | every scalar and force equal (value, unit, provenance, basis); 15 HUD values per sample equal their payload field, text = formatted value, each with a provenance chip; clock line t equal |
| bolt (300 gr) | B250 drawn (nearest to 300 gr), at the payload pose to 1e-9 mm, hidden in the draw phase (no pose) |
| two clocks, Shoot at 1/400 and 1/1000 | shot time per wall second 0.0025000 and 0.0010000 (1/400, 1/1000 within 1e-6) over 69 / 173 steps; trigger pull and release at display pace; Load stops on the last stow sample, Shoot and Load-and-shoot on the last sample |
| event marks | catch, latched, sear break, string taut, bolt exit, stop peak, all on the timeline |
| checks summary | 48 pass, 5 warn, 0 fail of run_build's 53 checks (equal to the list); link opens the checks panel |
| dry fire | 1 call; bolt shown at 0 of 12 launch samples; warning chip; HUD "Nock speed (dry fire, no bolt)": brace-crossing speed 122.968 m/s = point result |
| screenshots (`render_checks.py --only 15`, real clicks on the 154 / 400 buttons and the dry-fire switch, top view) | `docs/show/checks/15a…15d` 154 gr, `15e…15h` 400 gr, `15i…15l` dry fire: release, mid-stroke, exit, stop peak; one API call per setting; no console error |
| speeds shown in those screenshots | 154 gr 50.216 m/s at exit, Tp peak 679.0 N; 400 gr 33.262 m/s; dry fire nock 122.97 m/s at brace, Tp 858.4 N (all `simulated`, the TWIN-6 / BAL-04 numbers) |
| existing self-tests (`selftest=1` with the limb-width-22 override; `selftest=anim`) | pass, unchanged |

Dry-fire screenshots "exit" and "stop peak" are the same sample (227, t 5.80 ms): in a dry fire both are the brace
crossing (6.338 ms), which falls after the last launch sample of the 241-sample payload, and after-shot has no
simulated time.

## Display-only unit conversions and other arithmetic in shot.js / hud.js (TWIN-PLAN acceptance)

Conversions of unit for display (the raw payload value is kept next to the shown one in `readouts().hud`):

1. `hud.js DISPLAY.s_to_ms`: `time_s` (s) × 1000 → ms, the HUD's "time since release".
2. `hud.js DISPLAY.fraction_to_pct`: `shot.row.efficiency` (fraction) × 100 → %.
3. `shot.js renderClock`: the clock line's "t = … ms since release" = the sample's `time_s` × 1e3.

Arithmetic that places things, not numbers shown:

4. `shot.js uOfTime / timeOfU`: piecewise-linear map between a sample's `u` and its `time_s` (timed shot samples
   only), for the cursor (`clock`: + dt / slowmo) and for placing the event marks.
5. `shot.js renderEvents`: `t_first_taut_ms`, `t_exit_ms`, `Tp_peak_t_ms` ÷ 1e3 (ms → s) to place their marks.
6. `shot.js shotSamples`: the screenshot samples, nearest by time to 0, `t_exit_ms` / 2 (mid-stroke), `t_exit_ms`,
   `Tp_peak_t_ms`.
7. `shot.js buildBolt`: the bolt's drawn parts from the design dimensions (shaft length = length − tang − point;
   part centres); `boltDesign`: nearest target grains.
8. `shot.js updateBolt`: the bolt origin blended between two samples of one segment (drawing only, as TWIN-2).
9. `hud.js checksSummary`: counts of the checks by status.
10. Formatting (`toFixed`) of shown values and tooltip texts.

## Decisions

1. **The page without parameters stays the preset view; the build opens with `?build` (default `p2_pick`), and the
   header's Build selector lists the builds with `p2_pick` as default.** Alternative: open p2_pick by default.
   Rejected: `test_animate.py` (`?selftest=anim`, compared with Python on cad_baseline), `test_viewer3d.py`'s
   payload fixture and render steps 1–14 are defined on the parameter-less page, and the 2D app embeds it on its
   own preset; changing the default would break existing tests (never edited here) and the 2D link.
2. **Checks and bolt design come from a new `GET /api/twin/run_info`**, not from the timeline answer. Adding fields
   to the answer breaks TWIN-6's whole-payload equality tests; `/api/run` on the build's preset is a different run
   (no cam D), so its checks would not be the build's. The checks are run_build's (reference bolts, EA 300) and the
   HUD and the notes say so: a slider mass or EA re-runs the shot only.
3. **Dry fire: the HUD shows no "now" speed.** The payload's `v_nock_mps` is 0.0 at every dry-fire sample while the
   nock moves (string_x_B −183.1 → −89.7 mm in 5.8 ms; 122.97 m/s at brace in the point result):
   `shot_dynamics.model` records `v_nock_mps`, but `sim.timeline()` exports only `v_bolt_mps` (0 with no bolt) and
   the adapter relabels that as the nock's speed. Alternatives: show the payload value (a false 0 m/s labelled
   simulated), or fix the sim's timeline and the adapter (audited TWIN-5 code, changes the engine-output hash test,
   outside this task). The cell shows "—" with the reason; the per-shot brace-crossing speed stays. The generic
   read-out under the timeline (TWIN-2) still lists the payload's `v_nock_mps` as it is. Listed in ideas.
4. **Start setting 250 gr, EA 300 kN** (the API's default timeline bolt, the build's own run). Alternative: 154 gr.
   250 gr needs no re-run at start (answer from the run itself).
5. **The bolt is drawn at the payload's pose as given**: its axis at the nock's z (24.95 mm), which is the string's
   z at the nock, not BAL-08's bolt-axis z (25.50 at the latch). The pose is the payload's convention
   (contract part `bolt`: "origin = the nock end, the nock's z"); the 0.55 mm is not corrected in the page.
6. **Shot clock only on samples with `time_s`**; between release and the first launch sample and in an untimed
   after-shot (dry fire) the display pace applies. Alternative: invent a time scale for the latch sim's release
   (quasi-static, no time): rejected, it would show a time no sim computed.
7. **Event mark "string taut" from `shot.row.t_first_taut_ms`** (the row has no labelled copy in the point result):
   placed only, its value appears in the tooltip with its source.

No sensitivity study: the task adds no physics and no number.

## Still missing

- Effort colours per part (TWIN-8, TWIN-10) and the final force arrows (TWIN-10).
- The dry-fire nock speed per sample (shot_dynamics timeline does not export `v_nock_mps`; Decisions 3).
- Per-sample kinetic energy and energy partition: per shot only in the payload (its own `missing` entry); the HUD
  shows the row's values at exit.
- The 241-sample payload has 12 launch samples (0.62 ms apart at 154 gr): motion is blended between them for
  drawing; `n` can be raised in `TWIN_REQUEST` at the cost of payload size.
- The CAD outlines remain the 2026-11-15 export (frozen cam, 25 mm limbs) until TWIN-13; the badge says so.

## Tests

`python -m pytest -q tests/test_line_endings.py tests/test_twin_api.py px2_twin/web/3d` plus `tests/test_api.py`
and `px2_twin/twin` (server and service changed); result in the run2_result block. `render_checks.py --only 15`:
PASS (`docs/show/checks/render_checks_15.json`).
