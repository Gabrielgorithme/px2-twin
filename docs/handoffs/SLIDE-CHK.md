# SLIDE-CHK: iglidur W300 sliders, per-slider flank pressure along the whole stroke on the drawn pins

Build `p2_pick` (STR-03 pick, E 35, mu 0.2 assumed). All pressures are **simulated** (Winkler beam per pin on
carriage_statics' loads, which rest on assumed mu and simulated string forces). Geometry is from CAD (CAD-C as built,
asbuilt_2 for the sliders). Nothing is measured.

## What changed

- `px2_twin/sims/slider_beam/per_slider.py` (new): the 8 sliders at every carriage_statics point (`points`,
  `hook_points`, `overtravel_points`). The front pin is the preset's Ø3 (across flats 4.1). The rear pin is the build's
  CAD-C override, Ø5 dowel with sliders of bore 5.0 and across flats 6.1 (the 6.2 slot). The midarm bands come from
  CAD. Flat 3.0 on every slider (asbuilt_2 `sliders.stadium`, CAD-C). Output: `slider_beam.per_slider`, an additive
  field. slider_beam goes to 1.4.0. No existing field or check row changed and no row was added.
- The cycle payload is additive and contract 1.2.0 is kept. `samples[i].line_contacts` holds the 8 sliders at every
  sample that has carriage forces (draw and latch phases while the string is on the hooks; 65 of 201 samples at
  n = 201). The shape is the one TWIN-UI reads: `{id, on_pin, y_range_B, load_N, p_mean_MPa, p_peak_MPa, pv_MPa_mps,
  wall, net_N, source}`. Values come from carriage_statics `points` at the sample's rear-pin x, interpolated exactly
  like the carriage forces. `slidersOf()` switches the carriage windows to per-slider values with no change to it.
- UI: "Two models, one slider" table in the energy window (`panels.js sliderCrossTable`), from
  `/api/twin/mechanism_geometry` `slider_beam.per_slider`. The point series are left out of that copy because the
  samples already carry them.
- Bench page cross-check: `per_slider.bench_beam` is a line-for-line port of the page's `beam()`.
  `docs/carriage/SLIDE-CHK/bench_js_run.py` runs the page's own JavaScript in headless Edge.
  `bench_js_fulldraw.json` holds the result; the port matches it to 2e-9 relative.

## Per-slider flank pressure (simulated)

Worst per path, slider and draw (limit 60 MPa static, igus; target 30 MPa; both assumed limits from the preset):

| path | worst slider | p_peak MPa | at draw mm | margin to 60 | margin to 30 |
|---|---|---|---|---|---|
| `points` (CAD Load kink, brace -> full draw) | front 2x2 | 15.76 | 141.0 | 44.2 | 14.2 |
| `hook_points` (string on the hooks) | front 2x2 | 17.50 | 141.0 | 42.5 | 12.5 |
| `overtravel_points` (full draw -> rear stop) | front 2x2 | **18.35** | 143.7 (rear stop) | **41.6** | **11.6** |

The rear sliders on the drawn Ø5 pin reach at most 17.65 MPa (2x2, at the rear stop) and 10.25 MPa (4.3x0, at 125.4 mm
on the hooks). On the rear pin the midarm pushes between the 4.3x0 sliders and the plates push outside them. The 4.3x0
and the 2x2 sliders therefore bear on opposite slot walls (`wall` in the payload; at full draw the 2x2 are on the upper
wall and the 4.3x0 on the lower).

carriage_statics' uniform per-pin estimate (x1.1 uneven) reads 11.0 MPa at full draw and 12.81 MPa at the rear stop.
The per-slider peak is 1.43x that (15.76 / 18.35). Its rows still pass, but they understate the worst slider.

### Sensitivity (worst slider, hooks and rear stop; base 18.35 MPa)

| input, range | worst | change |
|---|---|---|
| mu 0.1 / 0.3 (assumed 0.2; carriage_statics re-solved) | 17.42 / 19.37 | -5.1 / +5.5 % |
| W300 modulus 2500 / 4500 MPa (3500, igus flexural) | 17.53 / 19.07 | -4.5 / +3.9 % |
| dowel E 200 GPa (210) | 18.48 | +0.7 %, negligible |
| grid dy 0.0125 (0.025) | 18.35 | 0.0 %, converged |
| rear slot 6.2 in carriage_statics' solve (it uses 4.2) | N2 0.92 %, N1 0.45 %, C 0.14 %, hand 0.14 % | negligible, checked |
| midarm bands preset vs CAD (rear pin only) | rear 2x2 17.65 -> 17.08 | front worst unchanged |

Worst combination inside these bands: about 19.4 MPa, 0.32 of the static limit and 0.65 of the target. No sweep needed.

## pv (assumed speed)

The cocking speed is not modelled: the cycle's draw coordinate is the rear-pin x, not time. pv = p_mean x **0.1 m/s,
assumed**: about 147 mm of rear-pin travel, catch to rear stop, in about 1.5 s by hand. The limit is the igus iglidur
W300 material data, max pv dry **0.23 MPa m/s**, which igus gives for continuous running. Same source: 60 MPa static at
+20 degC, linear surface speed 4 m/s permanent (https://www.igus.eu/info/plain-bearings-w300-material-data;
`per_slider.W300_PV_SOURCE`).

- Largest pv: **1.73 MPa m/s** (front 2x2, p_mean 17.3 MPa at the rear stop), **7.5x** the continuous dry limit while
  the stroke lasts. Assumed speed.
- The pv limit guards against frictional heating in continuous running. One stroke dissipates **4.26 J** in all the
  slots (mu (|N1| + |N2|) over the 143.7 mm cocking travel on the hooks; simulated, mu assumed), then stops.
- Averaged over one assumed shot every 30 s, it is 1.73 x 1.5 / 30 = 0.087 MPa m/s, 0.38 of the limit (assumed duty).
- pv scales with speed: a fast 0.3 m/s stroke reads 5.2 MPa m/s.
- Plainly: pv over the continuous-running limit during the stroke is not a pass/fail. A bench wear check of the front
  2x2 sliders after a few hundred cocking cycles would settle it. No check row was added.

## Cross-check at full draw (draw 140.99 mm, rear pin -180.843, F 333.9 N, N1 360.0 N, N2 -113.7 N, C 494.3 N)

Peak / mean flank pressure, MPa (simulated):

| slider | twin (drawn) | bench engine, same inputs | diff | slider_beam (Ø3 rear) | diff | twin on slider_beam's geometry |
|---|---|---|---|---|---|---|
| front 2x2 -y | 15.76 / 14.84 | 15.14 / 14.20 | +4.1 / +4.5 % | 15.60 / 14.66 | +1.0 % | 15.76 / 14.84 |
| front 2x1 -y | 12.86 / 7.58 | 12.49 / 7.26 | +2.9 / +4.4 % | 12.77 / 7.53 | +0.7 % | 12.86 / 7.58 |
| front 2x1 +y | 12.86 / 7.58 | 12.49 / 7.50 | +2.9 / +1.0 % | 12.77 / 7.53 | +0.7 % | 12.86 / 7.58 |
| front 2x2 +y | 15.76 / 14.84 | 15.14 / 14.10 | +4.1 / +5.3 % | 15.60 / 14.66 | +1.0 % | 15.76 / 14.84 |
| rear 2x2 -y | 15.39 / 13.22 | 14.86 / 12.66 | +3.6 / +4.4 % | 18.67 / 18.28 | -17.6 % | 18.94 / 18.51 |
| rear 4.3x0 -y | 5.79 / 2.60 | 5.77 / 2.60 | +0.5 / +0.2 % | 18.56 / 7.56 | -68.8 % | 18.68 / 7.61 |
| rear 4.3x0 +y | 6.64 / 2.92 | 6.60 / 2.85 | +0.6 / +2.3 % | 18.56 / 7.56 | -64.2 % | 18.68 / 7.61 |
| rear 2x2 +y | 14.60 / 12.38 | 14.12 / 12.08 | +3.4 / +2.5 % | 18.67 / 18.28 | -21.8 % | 18.94 / 18.51 |

Reading:

- **Twin vs the bench engine (same method, same inputs): +0.2 to +5.3 %.** This is discretisation. The page integrates
  a flank's load by a rectangle rule that skips the flank's first node, which drops 1 of 21 nodes on a 2 mm flank at dy
  0.1. It also gives each flank-edge node a full node of foundation. The twin integrates the foundation exactly over
  the flank: the slider net loads sum to the pin load to 1e-6 (test). The page's -y / +y asymmetry on symmetric loads
  (14.20 / 14.10) comes from the same rule.
- **Twin vs slider_beam: +0.7 / +1.0 % on the front pin** (method only, same geometry). **-18 to -69 % on the rear
  pin**: that is the drawn Ø5. On slider_beam's own geometry the twin gives slider_beam's values within 1.4 % (last
  column). The stiffer Ø5 pin carries the midarm-vs-plate load in bending instead of pressing it into the 4.3x0
  sliders.
- **The bench page as saved** (its own evaluate at its own full draw, `page_as_is` in the JSON) gives C 1320 N, N1
  1982 N, hand 220 N, flanks 138-165 MPa. That is its 11-29 machine: lever pivot -235.13, coupler 114.75, dowel pitch
  12.22 mm against the twin's 22.8 mm, flats 1.8. It is not this carriage. Only its method is used as a check.

## CAD material for CAD-R (do not edit here)

The task was told that the sliders are "iglidur G" in the custom DB. What the files show:

- The CAD reads of 12-02 (`2026-12-02_dowels_fits.json`, "iglidur W300 (PX2 Materials)") and 12-03 (CAD-C) already
  give **iglidur W300** on the 2x2 Oblong Slider (Default and RearPin_D5), the 4.3x0 Oblong Slider and IgliCoating.
- **Never read:** 2x1 Oblong Slider (front-pin mid sliders, 2 instances), 2x1 Oblong Slider Trimmed and Mirror2x1
  Oblong Slider Trimmed (closer-rod bushings).
- The "iglidur G" the twin shows (`data/meshes/*/parts.json`, viewer) is a name rule in `tools/mesh_pipeline.py`
  (`MATERIAL_RULES`, provenance assumed). It was never read from SolidWorks.
- **CAD-R:** set or confirm **iglidur W300 (PX2 Materials)** on every slider part (the three above, and check the 2x2,
  4.3x0 and IgliCoating once more). Give the W300 entry in the PX2 Materials database igus' W300 density. Then the mesh
  pipeline's rule label should become W300 at the next mesh export.

## Decisions

1. **The per-slider values live in slider_beam as an added field, not in carriage_statics.** slider_beam already holds
   the per-slider beam; carriage_statics has no beam. The payload takes them from carriage_statics `points` at the
   sample's rear-pin x, the same list and interpolation as the carriage forces, so the two never disagree in a sample.
   Alternative: compute them in the cycle adapter, which would put physics in the adapter.
2. **carriage_statics keeps its single 4.2 slot (rear slot not set to 6.2).** Checked: the 6.2 rear slot moves N2 by at
   most 0.92 %, N1 0.45 %, C and hand force 0.14 % along every path. Changing it would move merged, audited rows
   (hand force, flank, strain notes) for under 1 %. The flank model uses the drawn pin, where the difference is large
   (-18 to -69 % on the rear sliders). Its carriage_pin_bending row still uses Ø3 for the rear pin; the TRIG-22
   `rear_pin_bending_*` rows are the rear pin's real check (in ideas).
3. **No new check row.** Acceptance asks for the values, pv and the cross-check. A row would change scorecard counts
   that other tasks rely on (TWIN-1B 48 / 5). Worst 18.35 MPa, margin 41.6 MPa to the static limit (in ideas).
4. **Midarm bands from CAD for the rear pin**, as TRIG-22's rear-pin model does (`rear_pin.CAD_MIDARM_BANDS`, -2.0..0.5
   and 0.5..3.0; CAD-C kept the y extents). The ±y rear sliders therefore differ slightly (5.79 / 6.64 MPa). slider_beam's
   symmetric preset bands are kept for its own rows.
5. **Foundation integrated exactly over each flank** (trapezoid weights at the edges, p = E w / wall). slider_beam and the
   page give edge nodes a full node of foundation. Kept within 1.4 % of slider_beam on its geometry (test), and the
   slider loads balance the pin load exactly.
6. **pv uses p_mean** (igus' pv is load over projected area times speed), at an assumed 0.1 m/s, marked assumed in
   the payload source and in `speed_note`. No pass/fail: igus' limit is for continuous running and the stroke is
   short. The figures are given against it.
7. **Bench cross-check through a port, verified once against the real JavaScript.** The twin cannot run a browser per
   build. The port is checked against the Edge run to 1e-6 (`test_per_slider.py`), and the Edge run is recorded with its
   script.
8. **Energy window scrolls (`.win-energy { overflow: hidden auto }`)** so the 8-row slider table below the shot table is
   not clipped on short screens. Alternative: a new window, which would change the layout.
