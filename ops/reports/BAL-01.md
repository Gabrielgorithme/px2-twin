# BAL-01 Moving-mass model
Branch `task/BAL-01`, 3 commits on top of origin/main (fast-forwarded 2026-12-01), 2026-12-01.

## Result

A mass model of everything that moves in the shot. Each item carries value, unit, provenance and source. It is wired to the CAD-01 export (`data/cad_exports/2026-11-30_v1`), which has now landed, so the CAD numbers replace the handoff ones through a data change only. All masses are `assumed`, including the CAD ones: the export itself labels its masses CAD volume × database density. Virtual masses are `simulated`: draw_force kinematics applied to those masses.

| per side, CAD-01 | value | handoff-only estimate |
|---|---|---|
| tip assembly (cam + clamps + pin + fasteners) | 63.061 g | 63 g (fix list #21) |
| cam (6061 in the CAD) | 19.168 g, I_axle 7 710 g·mm², CoM (−2.39, 0.43) mm from the axle | 25 g, 9 216 g·mm², (−3.7, −4.5) |
| tip rest (24.15 g Al + 19.75 g steel) | 43.893 g, CoM (40.00, 2.58) in the tip frame, k 7.86 mm | 38 g, (30, 4), 15 mm |
| limbs, 2 per side, 20 × 5 mm | free 66.17 g, in the clamp 18.18 g | same |
| strings | 5 g/m (CAD solid: 6.89 g/m) | same |
| bolt | 9.979 g (154 gr); sweep to 400 gr | same |

Bow mass referred to the nock (both sides, `simulated`): 14.41 g at 50 mm, 74.13 g at 100 mm, **160.57 g at full draw**, i.e. 16.1 × the 154 gr bolt. 90 % of it is the tip: tip rest 48 %, cam 26 %, clamped limb 16 %. Handoff-only estimate: 164.00 g (−2.1 % with the CAD). Sensitivity band with the CAD in: about ±5 %, down from ±10 %.

Files: `px2_twin/sims/shot_energy/masses.py`, `moving_masses_v1.json` (inputs), `test_masses.py` (12 tests); `docs/ballistics/masses.md`, `moving_masses_resolved_frozen_2026_11_29.json` (resolved data file of masses and inertias), `virtual_mass_frozen_2026_11_29.csv`.

Noticed and fixed within the task:
- The earlier code placed CAD CoMs in the tip frame using the draw_force full-draw tip angle (−13.12°). The CAD Load pose is the pre-derating design, with the axle 18 mm away from the preset's full draw. The tip angle now comes from the CAD: LimbClamp-1 gives −25.00°, and the Load limb mesh confirms it (see the test).
- The earlier code labelled CAD masses `simulated`. They are `assumed`, per the export's own provenance block.
- Its CAD reader expected a format other than the one CAD-01 published (`groups.json`, suppressed parts with `mass_g: null`, `__assembly__` at the top level). It now handles both formats.

Noticed, not fixed (another lane's area): the CAD string bodies are 461 mm (primary) and 579 mm (both cables) long; draw_force carries 373 and 330 mm. This is probably loops and post wraps. Its mass effect is ≤ 0.7 %. See masses.md §7.

## Acceptance

| Line | Verdict | Evidence |
|---|---|---|
| limb effective mass, cam inertia, axle assemblies, strings, bolt: each with source and provenance | PASS | masses.md §2 (inputs) and §3 (limb effective mass 12.79 g free + 25.87 g clamped at full draw). Every item in `moving_masses_resolved_frozen_2026_11_29.json` has value/unit/provenance/source. `python -m pytest -q px2_twin/sims/shot_energy` → `test_every_input_has_provenance_and_source`, `test_required_groups_present`, `test_cad01_export_values` |
| values from the handoff are 'assumed' until CAD-01's export replaces them | PASS | `test_handoff_values_are_assumed_without_cad_export` (all `assumed` with `cad_export=None`). With CAD-01, `test_cad01_export_values` checks that its values replace the handoff ones (63.0608 / 19.1679 / 43.8929 g) and stay `assumed` |
| conservation / convergence (lane rule) | PASS | Derivative stencil halved twice: 160.60 / 160.57 / 160.69 g at full draw, ≤ 0.07 %. Rayleigh cantilever limit 33/140 within 0.2 %. String-span limits exact. `test_virtual_mass_frozen_build`, `test_rayleigh_cantilever_limit`, `test_span_limits` |

Whole suite: `python -m pytest -q` → 58 passed, exit 0 (2026-12-01, WINDER; about 25 min because the PC was saturated by other lanes' 10-worker jobs, event logged).

## Assumptions

All `assumed`:
- CAD-01 masses, CoMs and inertias: CAD volume × SolidWorks database density, with materials as the CAD assigns them (cam and clamps 6061-T6, hardware alloy steel 7.7). A 7075 case is in the sensitivity table: +2.1 %.
- Limb density 1.90 g/cm³ (band 1.80–2.05). Limb section 119.6 mm² × 20/25; CAD volume / 290 mm confirms the 25 mm section to 0.03 %.
- Limb length riding rigidly with the tip: 50 mm. The CAD mesh straight segment is 50.00 mm; the band is 40–60.
- String linear density 5 g/m (band 4.0–6.9).
- Bolt 154 gr (fix list #20); sweep grid 154–400 gr chosen by BAL.
- No cam bearing or bushing, thread-locker or real screw lengths (none of these are in the CAD).

## Alternatives considered

Provenance of the CAD values: `simulated` (the earlier session's choice) or `assumed`. I chose `assumed`, because the export states it and no material assignment is confirmed. Tip angle for the CAD CoM: draw_force full draw (−13.12°) or the CAD pose (−25.00°). I chose the CAD pose, verified on the mesh. The other choice rotates the tip-rest CoM by 12°.

## What I did not do or check

- Nothing weighed; no measured value exists.
- The draw_force step was not halved; only the derivative stencil over its output was. The virtual mass inherits draw_force's 0.5 mm draw sampling.
- Out-of-plane (z) motion and limb modes are not modelled; plan view, quasi-static shapes.
- The right-hand side is taken as the mirror image of the left (masses agree to 0.0001 g). Its own pose was not checked.
- Test change: `test_cad_export_replaces_handoff_values` (written by the earlier session, never committed) asserted `simulated` for CAD values. It now asserts `assumed` plus a CAD-01 source, which is stricter and true. No threshold was moved.

## For the next lane

- BAL-02/03: `load_mass_model(design, cad)` (auto-picks the newest CAD export) and `virtual_mass(draw_out, mm, secondary_post_B, free_length, pin_y)` give m_eq(draw) per term. KE = ½ m_eq v². The rigid-string 1-DOF launch gives 95 % efficiency, which is not credible (masses.md §5). BAL-02 must carry string elasticity.
- Mass levers: the steel in the tip is 19.7 g per side (6X25 pin 5.4 g, M4 screws, nuts and washers 12.4 g). Lightening the tip is the largest efficiency lever (fix list #21).
- STR / CORE: the CAD vs draw_force string length gap (461/579 against 373/330 mm).
