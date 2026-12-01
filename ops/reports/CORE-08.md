# CORE-08 Limb section mode for a strip ripped on one edge
Branch `task/CORE-08`, 2 commits on top of `origin/main` 535388b, 2026-12-01.

## Result
`LimbsStringsSpec.section_mode` accepts `'ripped_one_edge'`. The formula lives in the new `px2_twin/core/sections.py` (`limb_second_moment(width, thickness, mode)`, all four modes), derivation in `docs/core/sections.md`.

Mine: **I = (w − t/2)·t³/12 + π·t⁴/128**. STR's (docs/strings/baseline.md §6.1, task/STR-01): I = (w − 2.5)·t³/12 + π·t⁴/128.

| w 20 mm | scaled_25mm | stadium | **ripped_one_edge** | rectangular |
|---|---|---|---|---|
| t 5, I mm⁴ (simulated) | 191.21 | 186.93 | **197.63** | 208.33 |
| t 6, I mm⁴ (simulated) | 330.41 | 315.62 | 337.81 (STR form: 346.81) | 360.00 |

- At t 5 both forms agree for every w (test, rel 1e-12). At t ≠ 5 STR's form describes a section of width w − 2.5 + t/2, not w; the core uses t/2. STR should use the core function in STR-06.
- Independent check: area, centroid, I and I_xy computed by Green's theorem on the section outline (20 000-point arc) match the closed form to 1e-6 at six (w, t) pairs, including w = t/2 (half disc only) and w = 22.5 (rip at the far tangent line).
- The section is symmetric about mid-thickness: centroid on the bending axis, I_xy = 0, extreme fibre still t/2. Strain formulas need no change. The centroid moves sideways in width (no effect on in-plane bending).
- Identity, held by a test: ripped_one_edge = mean(stadium, rectangular) at equal w, t.
- I ratio ripped/scaled at 20×5 = 1.0336 (+3.4 % on limb stiffness; STR's +3.4 % force figure is consistent).
- Valid range t/2 ≤ w ≤ 25 − t/2; outside it the function raises rather than return a wrong I (a wider rip cuts into the stock's far round end).

## Acceptance
| Line | Verdict | Evidence |
|---|---|---|
| section_mode accepts 'ripped_one_edge'; I derived independently of STR's formula, both stated | PASS | 197.63 mm⁴ at w 20 t 5; both formulas above and in `docs/core/sections.md`. `python -m pytest tests/test_sections.py` (16 passed) |
| default mode unchanged; frozen presets untouched; results bit-identical | PASS | default `scaled_25mm` (test); `git diff --name-only origin/main` touches no preset. Full engine results of all 5 presets (cad_baseline, frozen_2026_11_29, frozen_cad_nut_z16, asbuilt_2026_11_30, trigger_v3_candidate) hash-identical before/after with only `timings_ms` (wall clock) removed: `PYTHONPATH=. python docs/core/check_presets_bit_identical.py out.json` on 535388b (schema stashed) and on the branch; files byte-identical. E.g. frozen_2026_11_29 sha256 88186bfc…f5f in both |
| no change under px2_twin/sims/draw_force/ | PASS | `git diff --stat origin/main -- px2_twin/sims` empty |
| all tests green | PASS | `python -m pytest` full suite, 146 collected, 0 failed (`.pytest_cache/v/cache/lastfailed` = `{}`), 8 min 24 s on Winder under load. I passed an extra `-q` on top of the pyproject `addopts = -q`, which hid the count line |

## Assumptions
- Stock is the 25 mm × t pultruded stadium strip with full half-round edges of radius t/2 (assumed, from the North Star stock list and STR's description; the edge profile has not been measured). If the real edge is a smaller radius or a chamfer, I changes by less than the π·t⁴/128 term (15.34 mm⁴ at t 5).
- Kerf and the sawn edge's straightness are not modelled; w is the finished width.

## Alternatives considered
None needed beyond the t/2 vs 2.5 choice above (picked t/2: keeps w the overall width at every thickness).

## What I did not do or check
- Did not run draw_force with the new mode: `draw_force/sim.py::_compute_I` (and `string_opt/metrics.py`, which imports it) raises `ValueError` on `ripped_one_edge` until STR-06. A preset or UI override selecting the mode will fail in draw_force until then; the API's `design_schema` now lists it.
- No new preset uses the mode; choosing the section for a build preset is STR's call.
- Did not measure the strip's edge profile.

## For the next lane
- STR-06: replace or extend `_compute_I` with `from px2_twin.core.sections import limb_second_moment`; it is bit-identical for the three existing modes (`test_existing_modes_bit_identical_to_draw_force`), so switching keeps every existing result.
- `SECTION_MODES` and `STOCK_WIDTH_MM = 25.0` are exported from `px2_twin/core/sections.py`. A 30 mm stock would need `ripped_one_edge_I(w, t, stock_width=30.0)`; the schema has no stock-width field.
