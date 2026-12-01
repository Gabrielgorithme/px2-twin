# BAL-07 Mass model: two overrides that do nothing, two thin tests, one range (audit BAL-01.3 observations)

Branch `task/BAL-07`, 2 commits on `origin/main` (fd1dc08), 2026-12-01, WINDER.

## Result

The three observations of audit BAL-01 #3 (request BAL-1796096210) are closed. No nominal number changed.

| Obs. | Change | Where |
|---|---|---|
| 1 | `tip_angle_cad_load` and `tip_rest_aluminium_mass` now refuse an override, with the same message as the `cad_*` records ("is a record read from the CAD export, not an input of the model"). New constant `CAD_RECORD_SCALARS`. The angle message points to `tip_rest_com_local`, which is how the tip-rest CoM is moved. | `masses.py` (`load_mass_model` override loop, docstring) |
| 2a | New test pins `cam_com_local` = (−2.3940, 0.4257) mm ±0.001, bow m_eq at 100 mm = 74.13 g ±0.5 and the cam term at 100 mm = 19.73 g ±0.1 (CAD-01 export). The values come from the generator on the merged code (resolved JSON, CSV). | `test_masses.py::test_cad01_cam_com_local_and_m_eq_at_100mm` |
| 2b | New test runs draw_force at a 0.25 mm step: the window must be 8 samples (±2 mm), the 0.5 mm run 4, and the full-draw m_eq must agree within 0.2 %. | `test_masses.py::test_derivative_window_is_in_mm_at_a_second_draw_step` |
| 3 | String `range` is [4.0, 6.9] g/m in `moving_masses_v1.json`, with a `range_note`, and therefore in the resolved JSON. A test ties it to the `strings 4.0 / 6.9 g/m` sensitivity cases. `masses.md` no longer says every input has a range. It names the seven that have one and the ones that do not (25 mm section, rigid tip length, cam CoM, tip-rest CoM, bolt, whole crossbow), says where each one's band is run instead, and says that ranges are documentation: `sensitivity()` runs `SENSITIVITY_CASES` and does not read them. The data file's `note` is corrected to say the same. | data file, `masses.md` top, section 6, revision note |

Noticed and fixed within the task: once the CAD export replaces an item (tip assembly, cam mass, cam k, tip-rest k), the resolved JSON shows no range for it, so the handoff range no longer applies. `masses.md` now says this and points to section 4 for the band run on the CAD value. Values unchanged.

## Acceptance

| # | Line | Verdict | Evidence |
|---|---|---|---|
| 1 | Override of `tip_angle_cad_load` or `tip_rest_aluminium_mass` raises like the `cad_*` records; one test per item | PASS | `test_tip_angle_cad_load_cannot_be_overridden`, `test_tip_rest_aluminium_mass_cannot_be_overridden`. Neither is made to take effect. The angle is used inside `_apply_cad` to place `tip_rest_com_local` and the clamp grip before overrides are read. It is a CAD pose and nobody measures it; a different CoM is entered as `tip_rest_com_local` (shown in the first test, which comes back `measured`). The aluminium mass feeds only the 7075 sensitivity case. |
| 2 | New tests only, none edited, no tolerance touched; (a) fails with `_rot(phi)`; (b) runs a second draw step and fails with the window fixed at 4 samples; each test shown failing on mutated code and passing on real code | PASS | `git diff origin/main -- px2_twin/sims/shot_energy/test_masses.py`: 69 lines added after the last existing test, 0 removed. Mutation run below. |
| 3 | String range is the 4.0–6.9 run in the data file and the resolved JSON; the "every input has a range" sentence corrected | PASS | `python -c "import json; print(json.load(open('docs/ballistics/moving_masses_resolved_frozen_2026_11_29.json'))['items']['string_primary_linear_density']['range'])"` → `[4.0, 6.9]` (same for secondary); `masses.md` line 5 |
| 4 | No nominal number changes: CSV byte for byte, resolved JSON differs in range fields only; 160.57 g full draw, 74.13 g at 100 mm stand | PASS | generator diff below; generator prints bow total `… 74.13 | 119.87 | 160.57` (simulated on assumed masses) |
| 5 | `python -m pytest -q` green; provenance labels unchanged | PASS | `python -m pytest -q px2_twin/sims/shot_energy`: 26 passed (21 before + 5 new). The resolved-JSON diff touches no `provenance` field. |

**Mutation run** (`python C:\PX2work\run\BAL.scratch\BAL-07\mutate.py .` from the repository root; it patches one line, runs the named tests and restores the file; output in `mutate.out` beside it):

```
MUTANT 2a cam CoM _rot(phi) for _rot(-phi): test_cad01_cam_com_local_and_m_eq_at_100mm: FAILS
MUTANT 2b window fixed at 4 samples: test_derivative_window_is_in_mm_at_a_second_draw_step: FAILS
MUTANT 2b window fixed at 4 samples: test_derivative_window_is_in_mm_of_draw: passes   (the old test, kept as is)
MUTANT 1 refusal of the two CAD scalars removed: test_tip_angle_cad_load_cannot_be_overridden: FAILS
MUTANT 1 refusal of the two CAD scalars removed: test_tip_rest_aluminium_mass_cannot_be_overridden: FAILS
MUTANT 3 string range back to [4.0, 6.0]: test_string_density_range_is_the_band_run: FAILS
REAL CODE: 6 passed
```

Mutant 2a numbers, simulated on assumed CAD-01 masses: `cam_com_local` becomes (2.1007, −1.2246) instead of (−2.3940, 0.4257). m_eq at 100 mm becomes 72.154 g instead of 74.126 g (−1.972 g, all in the cam term: 17.762 against 19.734 g). Full draw becomes 160.596 g instead of 160.572 g. This matches the audit's −1.97 g.

Mutant 2b numbers (handoff-only masses, full draw): at a 0.25 mm step the result is 164.014 g with an 8-sample window and 164.052 g with the window fixed at 4. The 0.5 mm run gives 163.996 g. The fixed-4 mutant changes the value by only 0.02 %, so the test catches it on the sample count, not on the value.

**Regeneration**: `python -m px2_twin.sims.shot_energy.masses frozen_2026_11_29 <scratch>/vm.csv <scratch>/resolved.json` (16 s):

```
cmp vm.csv docs/ballistics/virtual_mass_frozen_2026_11_29.csv  -> identical
diff committed_resolved.json resolved.json
110c110   <     6.0   >     6.9      (string_primary_linear_density.range[1])
120c120   <     6.0   >     6.9      (string_secondary_linear_density.range[1])
```

The regenerated JSON was copied over the committed one. `range_note` is not carried into the resolved JSON, because `Quantity` has no such field, so the diff stays at these two lines.

**Full suite**: `python -m pytest -q` from the repository root, run once alone on WINDER in 8 min 22 s: exit 0, 210 passing marks, no failure, no error. `addopts = "-q"` in pyproject plus `-q` on the command line prints no summary line; the count is the dots in the output.

## Assumptions

None new. Every mass is still `assumed` and the virtual masses are still `simulated` on assumed masses. The 4.0–6.9 g/m string band is `assumed`: 6.9 g/m is solid UHMWPE, which is how the CAD models the cord.

## Alternatives considered

Observation 1, make the angle take effect instead of refusing it. Rejected: it would mean re-placing `tip_rest_com_local`, the clamp grip and `limb_tip_rigid_length` from an angle that is a CAD pose, which nobody measures. A tip-rest CoM is already entered directly through `tip_rest_com_local`.

Observation 3, give every input a range (also allowed by the task). Rejected: a CoM band is a 2D move, not a [lo, hi] scalar range, and the bolt is a design sweep. I corrected the sentence instead and named the inputs that have no range.

## What I did not do or check

- `crossbow_total` can also be overridden and nothing in the mass model uses it. It is a mass-file input kept for recoil (BAL-03 or later), so I left it overridable; refusing it would block a weighed whole crossbow. The audit did not raise it.
- The handoff `range` of `tip_assembly_total` ([55, 70]) and `cam_mass` ([18, 32]) in the data file are not the bands run on the CAD values (±10 % on the tip; the 7075 case for the cam). These are documented, not changed: the ranges are not read by any code.
- I did not run the suite on a tree merged with `task/BAL-02`. BAL-02 reads `tip_angle_cad_load` (study.py line 82) but does not override it, and its `masses.md` change (section 5) does not overlap with mine.

## For the next lane

- `CAD_RECORD_SCALARS` in `masses.py` lists scalars read from the export that cannot be overridden. A new CAD-read scalar that the model does not consume should go there.
- To move the tip-rest CoM, override `tip_rest_com_local` in the tip frame, in mm.
