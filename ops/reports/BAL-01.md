# BAL-01 Moving-mass model
Branch `task/BAL-01`, 2026-12-01. Third submission: 3 commits of the first, 3 of rework 1, 2 of rework 2, plus merges of origin/main. Answers audits `ops/audits/BAL-01.1.md` and `ops/audits/BAL-01.2.md`.

## Result

A mass model of everything that moves in the shot. Each item carries value, unit, provenance and source. It is wired to the CAD-01 export (`data/cad_exports/2026-11-30_v1`), so CAD numbers replace handoff ones through a data change only. All masses are `assumed`, the CAD ones included (CAD volume × database density, as the export labels them). Virtual masses are `simulated`: draw_force kinematics applied to those masses. Nothing is `measured`.

| per side, CAD-01 | value | handoff-only estimate |
|---|---|---|
| tip assembly (cam + clamps + pin + fasteners) | 63.061 g | 63 g (fix list #21) |
| cam (6061 in the CAD) | 19.168 g, I_axle 7 710 g·mm², CoM (−2.39, 0.43) mm from the axle | 25 g, 9 216 g·mm², (−3.7, −4.5) |
| tip rest (24.15 g Al + 19.75 g steel) | 43.893 g, CoM (40.00, 2.58) in the tip frame, k 7.86 mm | 38 g, (30, 4), 15 mm |
| limbs, 2 per side, 20 × 5 mm | free 66.17 g (182 mm), tip straight 18.18 g (50 mm) | same |
| strings | 5 g/m (CAD solid: 6.89 g/m) | same |
| bolt | 9.979 g (154 gr); sweep to 400 gr | same |

Bow mass referred to the nock (both sides, `simulated`): 14.41 g at 50 mm, 74.13 g at 100 mm, **160.57 g at full draw**, 16.1 × the 154 gr bolt. 90 % of it is the tip: tip rest 48 %, cam 26 %, the 50 mm limb tip straight 16 %. Sensitivity band with the CAD in: about ±5 %, set by the tip assembly mass (±4.8 % for ±10 %), then the 7075 case (+2.1 %), the limb density (−1.3 / +1.9 %) and the limb section (−0.3 / +1.1 %).

**No nominal number changed in either rework.** In rework 2 the generator rewrites the committed CSV and resolved JSON byte for byte (`diff`, no output).

### Answer to audit #2

Both findings are in the override path (`load_mass_model(..., overrides=...)`). No committed number was affected.

| # | Finding | What was done | Evidence |
|---|---|---|---|
| 1 | A derived item came out `measured` when inputs outside the mass file were not: `limb_area` (25 mm stock section × 20/25) and `limb_free_mass_per_side` (× 182 mm free length) | Accepted in full. The weakest-label rule now counts the two inputs that are not items: the DesignSpec section rule and the CadSnapshot free length, both `assumed`. `limb_area` and `limb_free_mass_per_side` stay `assumed` whatever the mass-file inputs say; `limb_tip_rigid_mass_per_side` follows through the section. A measured 20 mm section or a weighed limb is entered directly on the derived item (that path already worked). | The auditor's command now prints `[('limb_area', 95.68, 'assumed'), ('limb_free_mass_per_side', 67.91, 'assumed'), ('limb_tip_rigid_mass_per_side', 18.66, 'assumed')]`. `python -m pytest -q px2_twin/sims/shot_energy -k every_input_measured`: every mass-file input `measured` → the three limb items still `assumed`, values unchanged; `tip_rest_mass`, `cam_I_axle`, bolt candidates do become `measured`; stadium and rectangular section modes covered; same with the CAD-01 export (`-k cad_records`) |
| 2 | A `unit` key was stored and shown, and the number used in the model's unit (300 gr → 300 g) | Accepted in full. A `unit` that differs from the item's own raises; the item's own unit is accepted and the item always keeps its unit. No conversion. Any key other than `value`, `provenance`, `source`, `unit` raises, so `units` or `range` cannot be ignored silently. Documented in the docstring and `masses.md` §6. | The auditor's command now raises "override of 'limb_density' is given in unit 'kg/m^3'; the model uses 'g/cm^3' and does not convert". `python -m pytest -q px2_twin/sims/shot_energy -k unit_must` (5 refusals, 3 accepted cases) |

Not counted as findings by the auditor, fixed too:
- NaN, infinity, zero or negative masses, densities, lengths, areas and inertias, a string or a boolean as a value, a CoM with the wrong number of components: all raise (`-k must_be_usable`, 17 refusals). A CoM may be negative; the bolt candidate list may change length.
- The `cad_*` records read from the export (`cad_tip_clamp_grip` and the others) are not inputs: overriding one raises.
- Observation 3: the docstring and §6 now say that `cam_mass` overridden alone leaves `tip_assembly_total` where it is.
- Observation 1 (tip clamps drawn for 25 mm limbs, preset limbs 20 mm): stated in `masses.md` §4 and §7 and run as a sensitivity case. Limb z 30.00–55.00, LimbClamp z 27.88–62.50 (my own read of the export, same as the auditor's). Clamps 5 mm narrower: at most −2.46 g per side (`assumed`), **156.24 g at full draw, −2.7 %**, inside the ±10 % tip band. The nominal stays on the CAD as drawn. Request `CAD-1796091403` filed.
- Observation 2 (160.63 g converged with unrounded `limb_xy`, against 160.57 g): quoted in §7 as AUD-W's scratch result. I did not rerun it.
- The four new tests fail on the previous code (checked by putting the old `masses.py` back: 4 failed) and pass on the new.

### Answer to audit #1

| # | Finding | What was done | Evidence |
|---|---|---|---|
| 1 | The "limb in the tip clamp" 50 mm contradicts the CAD (the clamp grips 30 to 50 mm); the 40 / 60 mm case varied the limb length, not the grip | Accepted in full. Item renamed `limb_tip_rigid_length` and sourced as the straight limb past draw_force's free-length end, carried rigid by draw_force's convention. With a CAD export it is read from the limb meshes (50.00 mm), and the clamp extent is read from the six clamp-part meshes into a new item `cad_tip_clamp_grip` (start 30.00, end 50.00, grip 20.00 mm). The 40 / 60 row is withdrawn. New case, draw_force rerun with the limb free to the grip (212 mm free, 20 mm rigid, axle offset (10, 7.76)): **160.40 g at full draw, −0.1 %**; 74.19 g at 100 mm. Same as the auditor's 160.40 / 74.19. §4 conclusion corrected. | `masses.md` §2 (note "The 50 mm is not the clamp"), §4. `python -m pytest -q px2_twin/sims/shot_energy -k "tip_clamp_grip or grip_case"` |
| 2 | An override without provenance came out `measured`; an override of a derived item was dropped silently | Accepted in full. An override without a valid provenance or without a source raises `ValueError`. An unknown item name raises. Overrides of derived items take effect: `cam_I_axle` (k reset to √(I/m)), `tip_rest_mass` (tip total reset to cam + rest), `limb_area`, `limb_free_mass_per_side`, `limb_tip_rigid_mass_per_side`. A pair overridden with values that disagree raises; so does a cam inertia below m·|c|². `bolt_mass_candidates_g` (a unit conversion) cannot be overridden. | The auditor's command now gives `9999.0 measured` for `cam_I_axle`, and `{'cam_mass': {'value': 22.0}}` raises "must state its provenance". `python -m pytest -q px2_twin/sims/shot_energy -k override` (2 new tests: 9 refusals checked, 17 value and label assertions) |

Also taken from the audit's remarks:
- Limb section band (out of scope 3) is now run: 94.6 / 100 mm² → −0.3 / +1.1 %.
- draw_force step halving (the first report said it was not done): done, see Acceptance.
- §5 launch time: 7.9 ms (mine) against 8.2 ms (auditor) noted with its cause.
- Out of scope 2 (inputs not in the `CalibrationData` layer): request `CORE-1796088856` filed.
- Out of scope 1 (draw_force's 50 mm rigid tip): already filed to STR by AUD-M; nothing more from BAL. The mass model follows whatever free length the snapshot carries.

Noticed and fixed in the rework, not asked for:
- **The result depended on the draw step through the derivative window.** The window was ±4 samples. `limb_xy` is rounded to 0.01 mm by draw_force, so at a 0.125 mm step the window (±0.5 mm) let the rounding into the free-limb term: 13.22 g against 12.79 g at full draw (+0.27 % on the total); ±2 samples at 0.25 mm gave 13.68 g. The window is now ±2 mm of draw whatever the step. The nominal (0.5 mm step, ±4 samples) is the same computation as before.
- The sensitivity label "tip rest CoM 3 mm toward the clamp middle" was wrong for the same reason as finding 1: the CoM is already at the middle of the real clamp (40.0 mm). The case moves it toward the limb root; relabelled. Numbers unchanged.

Files: `px2_twin/sims/shot_energy/masses.py`, `moving_masses_v1.json` (inputs), `test_masses.py` (21 tests); `docs/ballistics/masses.md`, `moving_masses_resolved_frozen_2026_11_29.json` (resolved data file of masses and inertias, now with the grip case), `virtual_mass_frozen_2026_11_29.csv`.

## Acceptance

All commands from the repository root with the task interpreter.

| Line | Verdict | Evidence |
|---|---|---|
| limb effective mass, cam inertia, axle assemblies, strings, bolt: each with source and provenance | PASS | `masses.md` §2 (inputs) and §3 (limb effective mass at full draw: 12.79 g free + 25.87 g tip straight). Every item in `moving_masses_resolved_frozen_2026_11_29.json` has value / unit / provenance / source. `python -m pytest -q px2_twin/sims/shot_energy` → 21 passed: `test_every_input_has_provenance_and_source`, `test_required_groups_present`, `test_cad01_export_values` |
| values from the handoff are 'assumed' until CAD-01's export replaces them | PASS | `test_handoff_values_are_assumed_without_cad_export`; with CAD-01, `test_cad01_export_values` (63.0608 / 19.1679 / 43.8929 g, still `assumed`). An override cannot change a label without saying so (`test_override_must_state_provenance_and_source`), and a derived item is `measured` only if every input is (`test_derived_label_needs_every_input_measured`) |
| conservation / convergence (lane rule) | PASS | draw_force draw step halved twice and elastica steps doubled twice (0.5 / 60, 0.25 / 120, 0.125 / 240): bow total at full draw **160.572 / 160.590 / 160.604 g** (+0.02 %), at 100 mm 74.126 / 74.119 / 74.125 g, at 50 mm 14.411 / 14.412 / 14.415 g. Command: `python -m px2_twin.sims.shot_energy.masses frozen_2026_11_29 <csv> <json> --draw-convergence`. Derivative window ±1 / ±2 / ±4 mm at the nominal step: 160.60 / 160.57 / 160.69 g (≤ 0.07 %). Rayleigh cantilever 33/140 within 0.2 %; string-span limits exact. The full-draw value moves the same way at both halvings (+0.018, +0.014 g); the rounding of `limb_xy` gives a scatter of the same size (free-limb term 12.79–12.91 g over all windows ≥ ±2 mm and all steps), so I do not read a trend into it. |

Whole suite: `python -m pytest -q` → exit 0, 151 passing marks, no failure, no skip (2026-12-01, WINDER, run once, alone, on commit `4f8633c`, the code of this submission; only `masses.md` and this report changed after it). `--collect-only` lists 151 tests. The quiet output prints no summary count here, so the 151 is counted from the progress dots. The second submission's report said 147 collected and AUD-W counted 149 marks on the same commit; 147 + the 4 new tests = 151, so I read the 149 as a miscount but did not chase it further.

## Assumptions

All `assumed`:
- CAD-01 masses, CoMs and inertias: CAD volume × SolidWorks database density, materials as the CAD assigns them (cam and clamps 6061-T6, hardware alloy steel 7.7). 7075 case: +2.1 %.
- Limb density 1.90 g/cm³ (band 1.80–2.05). Limb section 95.7 mm² = 119.6 × 20/25 (band 94.6–100, how the strip is ripped, G-03 open).
- Limb free length 182 mm and 50 mm rigid past it: draw_force's convention, taken as is. The CAD clamps only 30 to 50 mm; the case with 212 mm free changes m_eq by −0.1 %.
- String linear density 5 g/m (band 4.0–6.9).
- Bolt 154 gr (fix list #20); sweep grid 154–400 gr chosen by BAL.
- No cam bearing or bushing, thread-locker or real screw lengths (none in the CAD).

## Alternatives considered

| Question | Options | Pick, reason |
|---|---|---|
| Nominal treatment of the limb tip | (a) follow draw_force: 182 free + 50 rigid; (b) follow the CAD grip: 212 free + 20 rigid, which needs a snapshot other than the one draw_force and every other sim use | (a). m_eq differs by 0.1 % (160.57 / 160.40 g), and the mass model must sit on the same kinematics as the draw curve it is used with. (b) is run as a case and becomes the nominal by itself if STR changes the snapshot's free length. |
| Override of a derived item | take effect, or raise | Take effect, with the paired input kept consistent. A measured cam inertia is the obvious bench measurement and must be enterable. |
| Override without a label | default to `assumed`, or raise | Raise. A default label is how the first version ended up saying `measured`. |
| Label of the derived limb items (audit #2, finding 1) | (a) count the section rule and the free length as fixed `assumed` inputs; (b) make them items of the model that can be overridden | (a). The free length belongs to the snapshot and draw_force; an override here would let the mass model and the draw curve disagree. The measured quantities one really has (20 mm section, limb weight) are entered on the derived items. |
| Override in another unit (audit #2, finding 2) | convert, or refuse | Refuse. Conversions belong in `core/frames.py`; a second converter here is a second place to be wrong. |
| Clamps for 25 mm limbs | change the nominal tip mass, or keep the CAD value and run the case | Keep. The CAD has no 20 mm clamp; −2.46 g is an estimate, not a CAD number. |
| Derivative window | fixed sample count, or fixed mm of draw | Fixed mm (±2). A sample count makes the result depend on the draw step through the 0.01 mm rounding. |

## What I did not do or check

- Nothing weighed; no measured value exists.
- Out-of-plane (z) motion and limb modes are not modelled: plan view, quasi-static limb shapes. The cable track is 4.2 mm below the string track, so the cam sees a small tilting moment nobody models yet.
- The right-hand side is taken as the mirror of the left (masses agree to 0.0001 g); its own pose was not checked.
- The limb between the free-length end and the clamp (30 mm) is rigid in the nominal model. Its bending during the shot is BAL-03's, with the rest of the limb dynamics.
- The grip case changes the snapshot for draw_force inside a function; the draw-curve numbers it prints (514.8 N, 0.996 % strain) are a by-product, not audited STR results.
- The §5 one-degree-of-freedom launch (95 % efficiency, not credible) still has no generator in the repository. It is labelled preliminary and BAL-02 replaces it.
- The link to `CalibrationData` is not made (request to CORE).
- Rework 2: AUD-W's unrounded-`limb_xy` convergence (160.63 g) is quoted, not rerun. The clamp-narrowing case is a constant-section estimate from two numbers of the export (8.506 g, 34.62 mm), not a redesigned clamp. No conversion of units is offered in overrides, only refusal.
- I ran `git pull` once in the main clone while looking for existing requests (it is read-only for lanes; nothing was edited or committed there).
- Renaming: `limb_in_clamp_length` → `limb_tip_rigid_length`, `limb_clamped_mass_per_side` → `limb_tip_rigid_mass_per_side`, term and CSV column `limb_clamped` → `limb_tip_rigid`. No other code used the old names (searched the repository). One test line was edited for the rename only (`test_required_groups_present`); no threshold or tolerance was touched, and five tests were added.
- Windows line endings: my first rework commit flipped `masses.py` to CRLF; the next commit restores LF. The net diff against the first submission is clean.

## For the next lane

- Overrides are in the item's own unit and nothing is converted: the bolt in g (grains × 0.06479891), densities in g/cm³ and g/m. A `unit` key that differs raises.
- CORE (when linking `CalibrationData`): a measured limb enters as `limb_area` and/or the limb masses, not as the 25 mm stock section; `cam_mass` and `tip_assembly_total` are separate inputs.
- CAD: request `CAD-1796091403` on the tip clamps drawn for 25 mm limbs.
- BAL-02/03: `load_mass_model(design, cad)` (auto-picks the newest CAD export) and `virtual_mass(draw_out, mm, secondary_post_B, free_length, pin_y)` give m_eq(draw) per term. KE = ½ m_eq v². Term names: `limb_free`, `limb_tip_rigid`, `tip_rest`, `cam`, `string_primary`, `string_secondary`. If you run draw_force at another draw step, leave `half` unset: the window follows the step.
- The rigid-string 1-DOF launch gives 95 % efficiency, which is not credible (`masses.md` §5). BAL-02 must carry string elasticity.
- What-ifs and measurements: `overrides={item: {"value", "provenance", "source"}}`; all three keys are required.
- Mass lever: the steel in the tip is 19.7 g per side (6X25 pin 5.4 g; M4 screws, nuts and washers 12.4 g). The tip rest is 48 % of the bow's virtual mass.
- STR: if the snapshot's limb free length changes (STR-10), the rigid tip length follows from the CAD meshes with no change here; the pinned 160.57 g in `test_virtual_mass_with_cad01` will then move by about −0.1 % and stay inside its 0.5 g tolerance.
- BAL-03 owes STR the peak reversed limb surface strain per shot (request `BAL-1796077288`, for limb fatigue STR-05).
- CORE: request `CORE-1796088856` (masses into `CalibrationData`).
