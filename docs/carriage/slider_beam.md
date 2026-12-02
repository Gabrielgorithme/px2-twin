# slider_beam: what the whole sim computes (TRIG-22, version 1.1.0)

Owner: CORE (moved from TRIG on 2026-12-01, request SUP-1796142270). Code: `px2_twin/sims/slider_beam/`.
Every number below is `simulated`. E (limb modulus), mu (slot friction), the plate fixity bounds and the dowel
material are `assumed`. Nothing here is validated.

## 1. The two pins and what carries them

The carriage rides on two 3x33 dowels across the body (y is the bow's lateral axis, frame B):

| pin | CAD instance | load | stack along y (CAD-09, `data/cad_snapshots/2026-12-01_asbuilt_2.json` carriage_pins) |
|---|---|---|---|
| D1 front | 3x33 Dowel-1 | slot normal N1 | 2x2 slider 10.5..14.5 (OutPlate slot), PlateSliderV3 Ø3.0 8.1..10.0, 2x1 slider 2.5..7.5 (MidPlate slot), mirror |
| D2 rear | 3x33 Dowel-2 | midarm pull C, slot normal N2 | 2x2 slider 10.5..14.5, PlateSliderV3 Ø3.0 8.1..10.0, 4.3x0 slider 3.2..7.5, midarm pair (CAD-02: -2.0..0.5 and 0.5..3.0, bores Ø3.1), mirror |

The sliders (E_slider 3500 MPa, polymer) slide along x in straight slots of the body plates (MidPlate,
OutPlate). They react loads normal to the slot (z) and cannot react x. The carriage plates PlateSliderV3
(8.1..10.0 each side) hold the string at their outer faces and are the only parts that react the pin along x.

## 2. Existing outputs (unchanged since CORE-09; bit-identical on every preset)

At ONE point of carriage_statics `points`, the one with the largest |N1| or |N2|:

- **D1, D2**: Euler-Bernoulli pin on a Winkler foundation (slider flanks, k = E_slider * flat / wall, wall =
  (across flats - bore)/2), free ends, grid `solver.beam_dy_mm` (0.025). Loads: D1 -N1/2 on each plate band;
  D2 fm = -C u_z spread over the two midarm bands ±(0.5..3.0) (preset stations, symmetric) and fp = -N2 - fm over
  the plate bands. z plane only. Outputs: flank load, mean and peak flank pressure (q / flat), bore pressure
  (q / d), max moment and bending stress (M from the twice-differentiated deflection).
- Rows: `beam_flank_peak` (W300 limit 60 MPa FAIL, 30 MPa target WARN), `beam_dowel_bending` (500 MPa),
  `beam_midarm_clash` (midarm vs 2x1 slider overlap along y).

## 3. Added by TRIG-22 (fields only; the scorecard is unchanged)

- `path_max`: the D1/D2 quantities above, same model, same stations, at **every** point of `points`,
  `hook_points`, `overtravel_points` and of the cocking path on the hooks to the rear stop
  (`hooks_to_rear_stop` = hook_points + overtravel_points), with the point of each maximum.
- `rear_pin` (hook path to the rear stop) and `rear_pin_points` (`points`): the rear pin D2 in **both planes**.
  - x plane: the midarm pull -C u_x (string force plus slot friction, 450-1000 N) uniform over the CAD midarm bands
    (-2.0..0.5, 0.5..3.0); the slot friction mu |N2| (+x while cocking, carriage_statics' own total) split between the
    four sliders by their net z load and spread over each slider's flank; reacted only by the carriage plates.
  - Plate fixity bounds (the CAD gives a Ø3.0 bore on a Ø3.0 pin, PlateSliderV3 1.9 mm thick; no fit tolerance):
    **stiff** = clamped at the plate inner faces |y| 8.1 (rigid plate, line-to-line bore), **loose** = pinned at the
    plate outer faces |y| 10.0 where the string bears (plate free to yaw, bore clearance). Two more cases in the
    study only: pinned at 8.1 (`pin_inner`) and pinned at 9.05 (`pin_centre`, the audit's hand estimate).
  - z plane: slider_beam's Winkler model, with the CAD midarm bands instead of the symmetric preset stations.
  - sigma = sqrt(Mx^2 + Mz^2) (d/2) / I, max over y (both element ends, exact for nodal loads) and over the path.
  - Rear stop end caps: if the hand pushes past the stop up to `limits.hand_force_limit_N` (150 N, assumed
    overshoot), the extra pull goes to the slider end caps (`sigma_cap_mid_MPa`, `sigma_cap_out_MPa`). The caps
    add load to the pin; they never relieve the string path.
- Rows: `beam_flank_peak_path`, `beam_dowel_bending_path`, `beam_flank_peak_hooks`, `beam_dowel_bending_hooks`,
  `rear_pin_bending_stiff`, `rear_pin_bending_loose`, in the scorecard after the three original rows
  (run2/DESIGN_LOCK.md section 5, Gabriel 2026-12-02 08:30). `proposed_rows` stays in the schema, empty.

Path maxima are exact over every point: the models are linear in a few per-point coefficients, and
`pathmax.path_max` bounds blocks of y and evaluates every (point, block) pair that could hold the maximum
(test: equal to the dense point-by-point maximum and its point). slider_beam takes about 45 ms per run on a loaded
Winder (budget 100 ms, `tests/test_golden.py`).

## 4. Inputs and sources

| input | value | source | label |
|---|---|---|---|
| carriage loads C, u, N1, N2, F per point | | carriage_statics (`points`, `hook_points`, `overtravel_points`) | simulated |
| pin d, E | 3.0 mm, 210 GPa | preset plates_sliders; CAD-09 shank Ø3.0 | CAD / assumed E |
| plate band | 8.1..10.0 | preset; CAD-02 y_extents PlateSliderV3-4 | CAD |
| slider flanks | 3.5..7.5, 10.5..12.5 (preset) | preset plates_sliders | preset |
| midarm bands (rear pin model) | -2.0..0.5, 0.5..3.0 | `2026-12-01_asbuilt.json` y_extents | CAD |
| E_slider, flat, wall | 3500 MPa, 3.0, 0.55 | preset | assumed |
| mu | 0.1 / 0.2 / 0.3 | preset 0.2, study range | assumed |
| limb E | 30 / 35 / 40 GPa | study range | assumed |
| pin bending limit | 500 MPa | `limits.pin_bending_limit_MPa` | twin rule, not changed |
| pin material | none in any snapshot | CAD read barred by the 2026-12-02 01:42 freeze | assumed bounds (rear_pin_study.MATERIALS) |

## 5. What it does not model

- The front pin's x bending from mu N1 friction (D1 stays z only).
- Shear deformation (Timoshenko): the span is short (L/d about 2.7 between plate faces); Euler-Bernoulli
  over-predicts deflection slightly but the statically determinate (loose) moment is exact.
- Contact in the bore clearances: the bounds bracket it; plate yaw stiffness between the bounds is not computed.
- Pin tilt about x, carriage yaw, plate bending; stress concentration at the plate edge.
- Fatigue: one cocking per shot; a static limit is used.
- The old D2 rows use the symmetric preset midarm stations ±(0.5..3.0); the CAD has the pair at -2.0..3.0.

## 6. Numbers (docs/carriage/rear_pin_metrics.json, `python -m px2_twin.sims.slider_beam.rear_pin_study`)

The rows, maxima and margins per preset, E, mu and support bound are in `docs/carriage/rear_pin_metrics.json`.

The fixes side by side (Ø4, Ø5 = A3, A6; both levers, mu 0.1–0.3, both bounds, 517 / 600 N, end caps at the hand
limit) are in `docs/carriage/pin_options.json` (`python -m px2_twin.sims.slider_beam.pin_options`). The comparison,
the walls and the recommendation are in `docs/handoffs/TRIG-22.md`.
