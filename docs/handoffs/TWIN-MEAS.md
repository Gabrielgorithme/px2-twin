# TWIN-MEAS: the twin shows the measured inputs; the carriage close-up draws the CAD slots, curves included

Build `p2_pick` (the twin's default), 250 gr, EA 300 kN, smooth answer n 241. Frame B, mm. Numbers only, no picture.

## Plain summary (for Gabriel)

- **Measured inputs.** The header tile no longer says "measured 0 / bench tests pending". It now reads
  **measured 3 · limb E, first damage, string datasheet**. Hovering over it lists what was measured and where it is
  written down. The count comes from the answer: an input only counts when its stored label says `measured` and the
  build actually uses it. The subtitle, the brand tooltips and the recorder captions ("nothing measured yet", "0 bench
  tests yet") follow the same list.
- **No value changed.** E stays 35.0 GPa, the string numbers are unchanged, and the 0.77 % strain limit stays as you
  decided. I compared every number of the build and of the 250 gr and dry-fire answers before and after the change (section 3).
- **Carriage close-up.** The close-up now draws the slots as the plates are cut: the straight rear and front slots,
  the stow curve and the closer branch. The pins and the carriage turn with the carriage's tilt, so in the stow they go
  down the curve as they do in the 3D view. Before, the front pin stayed on a straight line at z 17 while the carriage
  tilted, up to 21.1 mm away from the stowed slot. The linkage panel uses the same slots and pins.

## 1. Where "measured" is stored now

| input | value (unchanged) | where the label lives | source |
|---|---|---|---|
| limb E | 35.0 GPa (Instron 35.5, mean 34.0, kept 35 ± 2) | `limbs_strings.E_provenance = measured` in `str03_pick_camD_30x5` and `str03_fallback_camD_25x5`, written by their generator `px2_twin/sims/string_opt/build_pick.py` (`apply_measured_E`, refuses any E but 35.0) | `docs/tests/limb_bending_2026-12-09.md` |
| first damage | 0.78 % (260 N measured, strain derived) | `data/twin/measured_inputs.json`; cited in the presets' `limb_strain_target` note (same generator) | same doc; Gabriel kept 0.77 % |
| string datasheet | Dynaflight 97 6700 ft/lb (0.2221 g/m per strand), Halo .017 / .030 serving d, break, g/m | `data/string_spec.json` `materials.string.provenance` (measured: fibre, ft/lb, g/m) and `materials.servings.*.provenance`, written by `docs/strings/str_size.py` (output identical apart from the labels, checked) | BCY Bowstring / Crossbow / Serving pages |

- The answer's `build` block carries `measured_inputs` (count, names, items with value, what was measured, source, why it
  is in force), built by `px2_twin/twin/measured.py`. A digest of that block is part of the answer's request key, so a
  cached answer can never show stale labels. It adds labels only.
- `draw_force`'s `draw_brace_tension` note now names the bench test when E is measured at 35.0. An assumed E keeps the
  old note word for word. **No `validation_level` flipped**: since STR-06 the draw_force rows are `simulated` whatever
  `E_provenance` is (a computed force is not a measurement). That rule stays.
- No new DesignSpec field (nothing to classify in `drift.py`). Regenerating the presets also wrote the schema's
  `stow.arc_centre_x_B: null` (TWIN-COCK's field, default None). The build overrides it, so it makes no difference.

## 2. Carriage close-up: the checker `tools/twin_motion_check.py --slots2d` (opt-in)

Thresholds stated before checking (`PANEL_PATH_MM`, `PANEL_PIN_MM`):

| check | what | threshold |
|---|---|---|
| centreline vs CAD | every point (0.05 mm steps) of the CAD pin paths (`slot_paths`, the PinPaths sketch TWIN-COCK uses) to the slot centreline the panel draws for that pin | 0.05 mm (the stow curve is drawn on its walls' mid radius R 17.033, the pin path is R 17.0: 0.033 mm; 0.05 mm is 0.3 px at the close-up's ~6 px/mm) |
| pins on the drawn slots | each pin the panel draws (rear, front, closer rod) to the drawn centreline of its slot, every sample and the midpoint to the next | 0.1 mm (TWIN-COCK's PATH_MM) |

Geometry: `px2_twin/twin/slot_geometry.py` (served as `mechanism_geometry.slot_paths`). It reads the MidPlate cuts from
`2026-12-01_asbuilt_2.json slots_all_plates` and the closer branch from the closer rod's locus (`pin_paths` +
`closer_rod_C`) up to the CAD end cap. The panel strokes each centreline with round caps at the slot width, which is exactly
the shape a cutter of that width leaves. The rear slot is still drawn as built (6.2, from the mesh read) when that read is there.

Results on the live answer (p2_pick, 250 gr, smooth, n 241; 743 poses = samples and midpoints):

```
carriage close-up slots: centrelines vs CAD pin paths PASS (threshold 0.05 mm), pins on the drawn slots PASS (threshold 0.1 mm, 743 poses)
  centreline vs CAD path, max: rear 0.0000 mm, front 0.0330 mm, closer 0.0001 mm
  pin vs drawn centreline, max: rear 0.0000 mm (after_shot.ring_down #371), front 0.0485 mm (catch.unstow #24), closer 0.0045 mm (catch.unstow #18)
```

- **The workstation's own JS, run in headless Edge on the served answer** (`mech.js` `carriagePins` / `slotCuts`,
  `series.js` `measuredOf`, scratch script `scratch/meas/jscheck.py`, browser closed and server killed in `finally`):
  pins vs the slots the JS draws at the 241 samples, max rear 0.0000, front 0.0328 (stow.tilt #170), closer 0.0000 mm.
  CAD pin paths vs JS-drawn centrelines, max rear 0.0000, front 0.0330, closer 0.0001 mm. All four changed JS files parse.
  `measuredOf` gives "measured 3: limb E, first damage, string datasheet".
- **Before:** the panel drew the front pin at (rear x + 20, z 17) whatever the tilt. On this answer that is up to
  **21.12 mm** from the pin's place in the stowed carriage. With the old straight bands, the synthetic test
  `test_straight_band_panel_slots_fail_the_check` fails the pins check by more than 20 mm.
- TWIN-COCK's 3D check on the same answer is unchanged: tuck, pins/cushions and cushion axis PASS, with the same worst values as
  its handoff (front 0.016 mm, cushion axis 0.95 deg).

## 3. Results identical before and after (p2_pick)

`scratch/meas/snap.py` was run on main's code and on this branch, each with an empty build cache. It compares every
number of the build (summary and all sim outputs) and of the 250 gr ring-down smooth answer and the dry-fire answer,
with only the text fields left out:

| | values compared | different |
|---|---|---|
| build summary | 27 | 0 |
| build sim outputs | 227 327 | 0 |
| answer 250 gr (smooth, ring-down) | 295 770 | 0 |
| answer dry fire | 94 513 | 0 |
| build checks (value, status, limit, validation_level) | 54 | 0 (48 PASS, 6 WARN, 0 FAIL both) |

Shot energy 15.0677 J and bolt speed 41.221 m/s at 250 gr (simulated, on measured E and otherwise assumed inputs);
full-draw strain 0.761 % against 0.77 % (PASS, simulated). **No validation_level flipped** (see section 1).

## Decisions

- **Labels in the stored fields plus one record file, not a calibration file.** A `CalibrationData` item would have to
  carry the value 35.0 as `measured` and send the build through the calibrated-run path. The bench measured 35.5, and
  Gabriel keeps 35.0, so a calibration item would misstate the measurement. `E_provenance` in the presets (the
  field the spec names) plus `data/twin/measured_inputs.json` for what was measured keeps the values and the run path untouched.
- **Only the Run 2 build presets flipped** (`str03_pick`, `str03_fallback`, both E 35.0, generated by `build_pick.py`).
  The frozen and historical presets keep `assumed`: they are Run 1 records, and `cad_baseline` is at E 40, which is
  not the measured value. `apply_measured_E` refuses to label any E other than 35.0.
- **String datasheet: maker's figures measured, the rest assumed.** BCY's ft/lb (and the g/m derived from it) and
  the serving sizes, breaks and masses are labelled measured. The 125 lb strand break stays assumed: it is a retailer's listing,
  and BCY no longer publishes it. Strand EA, packing and wax are typical values, not datasheet ones, so they stay assumed too. Labelling too few inputs measured is the safer error.
- **First damage is in force when limb E is** (same bench test, same limb material) and the build judges strain at
  the 0.77 % it was compared against. It feeds no simulation. It is the evidence behind the limit Gabriel kept.
- **The pins follow the carriage pose, not the payload's cushion origins.** The panel uses the same pose turned by its tilt as the 3D view
  (TWIN-COCK places the cushions on exactly these points). Each slider's long axis comes from the cushion pose when the
  answer has one, else +X. The closer rod is drawn as a pin circle without its trimmed oblong (no 2D outline of it
  in `slider_outlines`).
- **Window.** The close-up's window now extends down to the lowest pin (the stowed front pin is at z -4.1), so in the
  stow the view zooms out slightly. Upright, the window is unchanged.
- **`measured_inputs` lives in the answer's `build` block, not at the top level** (rework after the merge suite failed).
  The first attempt spliced a top-level `measured_inputs` key into every served answer. `tests/test_twin_api.py` compares
  the answer, minus its service blocks (`shot`, `build`, `cache`, `twin_request`), field for field with
  `CycleModel.timeline()`, so the extra key failed 5 tests. The alternative was to add the key to the test's list of
  service blocks, but rule 6 forbids editing a test so that it passes, and the labels describe the build anyway. They now
  sit in `build.measured_inputs` (`series.js` `measuredOf` reads them there), and their digest joins the request key.
  Cost: each answer cached on disk before this change is computed once more. No number changes.
