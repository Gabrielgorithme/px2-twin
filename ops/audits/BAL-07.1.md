# Audit BAL-07 #1 — PASS

Branch `task/BAL-07`, commit `afb2b0f`, base `fd1dc08`, audited 2026-12-01 on WINDER by AUD-W2. Commands run from the repository root of my clone with the task's interpreter (`python` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`). Scratch scripts and their outputs are in `C:\PX2work\run\AUD-W2.scratch\BAL-07\`; the two probes need the repository root on `PYTHONPATH`.

The three observations of audit BAL-01 #3 are closed as the task asks, no nominal number moved, and I found no finding. Every number in the builder's report reproduces. Four observations are at the end; they do not change the verdict.

## What it has to do (A.1, my words)

This is a follow-up on the moving-mass model, which gives BAL-02/03 the mass seen at the nock, m_eq(draw). Nothing physical changes. Three things must become true:

1. The model must not show a value and a label that nothing computed follows. `tip_angle_cad_load` (the CAD Load tip angle, used inside the CAD swap to place the tip-rest CoM, the limb end and the clamp grip) and `tip_rest_aluminium_mass` (used only by the 7075 case) are read from the export. An override of either must be refused, or must really move everything that depends on it.
2. The test file must fail when the cam CoM is turned into the cam frame with the wrong sign of φ, and when the derivative window stops following the draw step. New tests only.
3. The string range written in the data file and in the resolved JSON must be the band that was run (4.0 to 6.9 g/m), and `masses.md` must stop saying every input has a range.

And m_eq must not move: 160.57 g at full draw, 74.13 g at 100 mm, simulated on assumed masses.

## Assumptions: mine vs the builder's

Written from the task, audit BAL-01 #3, `masses.py` and the data file before reading the builder's report.

| Item | Mine | Builder | Difference |
|---|---|---|---|
| Frames, units | B, mm, g, deg. No conversion touched | same | none |
| Where the tip angle is used | `_apply_cad` line 262: `r = _rot(tip_deg)` places `tip_rest_com_local`, and through `_apply_cad_tip_limb` the limb end (`limb_tip_rigid_length`) and `cad_tip_clamp_grip`, all before the override loop (line 506). `virtual_mass` takes its tip angle from `draw_force`, not from this item | same; the text names the CoM and the grip, not the limb end | none that matters |
| Where the aluminium mass is used | `_case_7075` only (line 821), read from the nominal model, never passed as an override | same | none |
| Refuse or take effect | Refuse both. A CAD pose angle is not weighed or measured; the CoM has its own input | refused both | none |
| Without a CAD export | the two items do not exist, so an override is already refused as an unknown item | not stated; behaves so | none |
| Band that was run for the strings | `SENSITIVITY_CASES`: 4.0 and 6.9 g/m, both strings together | same | none |
| Provenance | every mass `assumed`; m_eq `simulated` on `assumed`; the 4.0–6.9 band `assumed` | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | None | | |

## Checked and fine

- **Acceptance 1, override refused.** With the CAD export, both items raise "is a record read from the CAD export, not an input of the model; it cannot be overridden" for `measured`, `assumed` and `simulated`, and also when the override has no provenance. Without an export both raise "override of unknown item". I then overrode every one of the 26 items of the resolved model in turn (+10 %, `measured`): 8 are refused (the 5 `cad_*` records, these two, `bolt_mass_candidates_g`); every accepted one either moves m_eq or a dependent item, except `bolt_mass`, `bolt_mass_candidates_gr` (they are the bolt, outside the bow total) and `crossbow_total` (recoil only, see the builder's own note). No other accepted-and-ignored item is left. `python C:\PX2work\run\AUD-W2.scratch\BAL-07\probe.py`.
- **Acceptance 2, tests fail on broken code.** My own mutation script on a scratch copy of the tree (`git archive HEAD`), whole test file per mutant: real code 26 passed; `_rot(phi)` for `_rot(-phi)` fails `test_cad01_cam_com_local_and_m_eq_at_100mm`; window fixed at 4 samples fails `test_derivative_window_is_in_mm_at_a_second_draw_step`; refusal removed fails both override tests; refusal kept for one item only fails the other item's test (two mutants); primary or secondary range put back to 6.0 fails `test_string_density_range_is_the_band_run` (two mutants). 8 of 8 mutants caught, each by the intended test only. `python C:\PX2work\run\AUD-W2.scratch\BAL-07\mutate.py C:\PX2work\run\AUD-W2.scratch\BAL-07\copy` (output `mutate.out`).
- **Mutant numbers in the report.** Recomputed without patching the code (the wrong-sign CoM is `_rot(2φ)` applied to the real one, φ = 79.921°): CoM (2.1007, −1.2246) against (−2.3940, 0.4257); m_eq at 100 mm 72.154 against 74.126 g (−1.972 g), cam term 17.762 against 19.734 g; full draw 160.596 against 160.572 g. Handoff masses, full draw: 163.996 g at 0.5 mm, 164.014 g at 0.25 mm with 8 samples, 164.052 g with the window forced to 4. All as the report says. `python C:\PX2work\run\AUD-W2.scratch\BAL-07\probe2.py`.
- **Pinned values come from the generator.** 74.126 g and 19.734 g at 100 mm and `cam_com_local` (−2.39400, 0.42569) are what the generator and the committed resolved JSON give; the pins are 74.13 ± 0.5, 19.73 ± 0.1 and ± 0.001 mm. The 0.5 g tolerance is the one the existing regression tests use.
- **Acceptance 3, range.** `moving_masses_v1.json` and the resolved JSON give [4.0, 6.9] for both strings. `masses.md` line 5 against the data file, item by item: the seven items it says have a `range` have one (limb density, tip assembly, cam mass, cam k, tip-rest k, two strings); the ones it says have none have none (25 mm section, rigid tip length, cam CoM, tip-rest CoM with its `range_note`, bolt and bolt candidates, whole crossbow). In the resolved JSON only the limb density and the two strings carry a range, as the new sentence says for the four CAD-replaced items. `sensitivity()` does not read `range` (code read). `python -c "import json; r=json.load(open('docs/ballistics/moving_masses_resolved_frozen_2026_11_29.json'))['items']; print({k:q['range'] for k,q in r.items() if q.get('range')})"`.
- **Acceptance 4, reproduction (C).** `python -m px2_twin.sims.shot_energy.masses frozen_2026_11_29 <csv> <json> --draw-convergence` into scratch (62 s): CSV identical to the committed file and to the base commit's (`cmp`); resolved JSON identical to the committed one; against the base commit's it differs at lines 110 and 120 only, 6.0 → 6.9. Generator prints bow total 74.13 g at 100 mm and 160.57 g at full draw.
- **Convergence (D).** Unchanged by this task; the generator still prints 160.572 / 160.590 / 160.604 g at steps 0.5 / 0.25 / 0.125 mm with windows ±4 / ±8 / ±16 samples, and 74.126 / 74.119 / 74.125 g at 100 mm. Same lines as audit BAL-01 #3.
- **Gaming (F).** `git diff --numstat fd1dc0810dd4 HEAD`: `test_masses.py` +69 −0, all after the last existing test; no existing test, tolerance or check touched. `masses.py` +14 −1 (the −1 is a docstring line). The only number changed in a data file is the string range upper end, which the task orders and which no code reads.
- **Provenance (H).** Every item of the resolved JSON is `assumed`; the diff touches no `provenance` field. "Validated" does not appear in the added text.
- **Lane, identity, frozen files, public repository.** Files changed are under `px2_twin/sims/shot_energy/` and `docs/ballistics/` (BAL's paths) plus `ops/reports/BAL-07.md`. Both commits carry `px2-winder@users.noreply.github.com` as author and committer. No frozen file, preset or snapshot in the diff. No address or personal data added.
- **Tests.** `python -m pytest -q -p no:cacheprovider` from the root of my clone, once, alone among my own runs: exit 0, 210 passing marks, no failure, no error (the builder's count). `px2_twin/sims/shot_energy/test_masses.py` alone: 26 passed. My clone is clean afterwards (`git status --short` empty).

## Not checked, and why

- **Part sanity (E), reality cross-check against the CAD (G).** No part, geometry or load is designed or changed. The masses, groups and poses were audited part by part in BAL-01 #3; I did not redo that.
- **`draw_force`, the CAD export pack, SolidWorks.** Used as given. Not a CAD task; SolidWorks is not on this PC.
- **A tree merged with `task/BAL-02` or with current main.** Not built. The builder says BAL-02 reads `tip_angle_cad_load` without overriding it; that file is not on this branch, so I could not check the statement. If BAL-02 or any later code does override either item, it will now raise at run time, which is the intended behaviour.
- **The fallback path of an export without `transforms.json`.** There the angle comes from the `tip_load_deg` argument of `load_mass_model`. I read the code; I did not build such an export to run it. The refusal does not depend on it.
- **Mutations beyond the eight above.** AUD-M's 18 single-line mutations of BAL-01 #3 (script on the MSI) were not rerun; no line they touch changed, except that the two survivors are now caught.
- **Full-suite timing.** The suite took more than twice the builder's 8 min 22 s because other lanes were running on WINDER at the same time. Not a defect of this task; no tool stopped answering.

## Out of scope / observations (do not change the verdict)

1. **"±3 mm" in the new sentence is shorthand.** `masses.md` line 5 says the tip-rest CoM is covered by cases "±3 mm in section 4". What is run is one direction per axis: 3 mm toward the limb root (x − 3) and 3 mm outboard (y + 3); the table at line 110 and the `range_note` say it exactly. Results −2.0 % and +0.2 % at full draw. `grep -n "3 mm" docs/ballistics/masses.md`.
2. **Other handoff ranges are not the bands that are run either.** In `moving_masses_v1.json`: `tip_assembly_total` [55, 70] g against ±10 % with the cam fixed = 59.2 to 66.8 g on the handoff value; `cam_radius_of_gyration` [15, 22] mm against ±10 % = 17.3 to 21.1 mm; `tip_rest_radius_of_gyration` [10, 20] mm against ±30 % = 10.5 to 19.5 mm; `cam_mass` [18, 32] g has no ± case (the 7075 case stands for it). The task covers the strings only, the builder discloses two of the four, and the file's note now says the ranges are documentation and not read. With the CAD export in, these four ranges are dropped from the resolved JSON. Worth one line in a later BAL task: either set them to the bands run or say in each `range_note` that they are not.
3. **Test 2b catches its mutant on the sample count only.** Its value check (full draw within 0.2 % between the two steps) would pass with the window fixed at 4 samples: 164.052 against 163.996 g is 0.03 %. The builder says so. The count check is what the task asked for.
4. **Commit message.** `2dfb95b` says "four new tests"; five were added. `masses.md` and the report say five.
