# Audit BAL-08 #2 — REWORK

Branch `task/BAL-08`, commit `668114dca75f6a9dc86c5f3ab8676deaa1b777fd` (base `dbdc593addb0`), 2026-12-01, auditor AUD-M2 on MSI.
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Run the commands from `C:\PX2work\wt\AUD-M2` (the audited commit) unless marked otherwise. Scripts are in `C:\PX2work\run\AUD-M2.scratch\`.

All four findings of audit #1 are fixed and reproduce. The plugin, study and checks regenerate byte for byte. All 7 presets give 5 PASS / 2 WARN. No test, threshold or check outside the new package changed.

**One new finding (F5), introduced by the F1 fix.** The new Ø5 argument uses the stroke-mean force (129 N, which is KE_bolt / 145.3 mm) as "the force over the guide". The string rides on the walls from 1 mm of travel, where the force is nowhere near the mean. BAL-03's own force history, the source the doc cites, gives a nose-down moment over the guide of **199 / 208 / 291 N·mm** (B154 / B250 / B400). The doc says 107. For B154 the over-guide moment is the larger of the two phases, so "the force peaks at the snap" does not decide the comparison. Ø5 still comes out smallest, so the decision stands. The numbers given to BAL-05 and the decision log are wrong by 1.9 to 2.7×. So is the rear hold-down force: 2.2 to 3.3 N, not 1.2 N.

## What it has to do (A.1, my words)

A solid bolt lies in the BoltGuide trough (A. Slider, x −172.15 to −15.99). Its rear end is a flat tang that sits in the 3.0 mm NutV2 slot, between the two 1.9 mm claws, on the front of the string at the latch. At release the nut turns top-forward about B(−185.99, 16.0). The string first takes up the slack between the claw path and the nock path. It then pushes the bolt about 143 mm to brace, along a line of action set by the cams and by whatever lifts the string at the nock. The bolt has to:
- fit the groove (width and floor) at the latch and clear the nut as it rotates away;
- keep the string on the tang face for the whole stroke;
- carry the nock force (peak about 500 N class, 600 N design) in the tang and the shaft;
- stay on the trough, or say what holds it down;
- be made with Gabriel's tools.

Speed, energy at the bolt and efficiency are given for 154, 250 and ~400 gr, on a stated energy basis, labelled. Nock width and y are designed here and labelled `assumed`; the CAD has no bolt (CAD_CHANGES §10).

## Assumptions: mine vs the builder's

Primary sources: `Handoff_2026-11-29/CAD_CHANGES_2026-11-29.md` §4 and §10, Gabriel's answers of 2026-12-01, the CAD-01 export meshes (via the plugin's readers, cross-checked against audit #1's independent mesh reads), STR-11 metrics. They are unchanged since audit #1, and audit #1's table holds: slot 3.0 with R 1.5 floor at z_B ≈ 22.5; claws 1.9; nock intent 2.5 × 12 flat tang; trough R 3.57; BoltSpring hump about z 28.2 at x −174.2; strain cap 0.77 %. The builder now agrees on every row. One row is new:

| Item | Mine | Builder | Agree? |
|---|---|---|---|
| Force on the bolt while the string rides the guide walls (1 to 143 mm) | BAL-03 as submitted (origin/task/BAL-03 207b5ed): the string separates from the nock after the snap and strikes it again at 10 to 12 mm with **241 to 354 N**, offset +0.82. Quasi-static draw force at 1.5 to 10 mm: 415 to 496 N. Rigid energy balance (BAL-02 as merged): up to 219 to 292 N at 95 to 113 mm | "the stroke mean (117 to 129 N)" | **no → F5** |

## Earlier findings (audit BAL-08.1)

| # | Fixed? | Evidence |
|---|---|---|
| F1 string z over the stroke | **Yes** | My run of the plugin's `string_at_nock`: offset +0.621 at 4 mm, +0.818 to +0.828 from 6.5 mm to brace, lift-off 0.99 mm. Matches audit #1's 0.61 / 0.82. `bolt_string_on_tang` now spans latch to brace: 0.972 on frozen, 0.967 on cad_baseline. The new mutation (2 mm tall tang) passes at the latch and FAILs over the stroke. **But the restated Ø5 reason carries a new error, F5.** |
| F2 BoltSpring read | **Yes** | `read_spring` now profiles the underside every 0.25 mm: hump 28.20 at −174.13, gap 0.676 (audit #1: 0.685). The old remedy is withdrawn. String-under-spring is 0.35 mm, matching audit #1's O2. |
| F3 lateral play | **Yes** | Play 1.068, contact at 13.5 / 10.8 / 5.4°; `NockDesign.fit` text corrected. |
| F4 strain of the energy case | **Yes** | 1.000 / 1.009 % is stated in §0, in `E_shot_basis`, in `E_shot_strain_pct` and in a plugin note. The 11 J sentence is qualified. The 0.77 % figures are labelled `assumed`. |
| O1–O3 | Addressed | O1 and O2 are in the doc and with SUP (closed into BAL-05, SUP 17:16). O3: the gate now writes "WARNING" into the basis. |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F5 | **The over-the-guide pitching moment uses the stroke-mean force, not the force while the string rides the walls** (standard A.4: loads; the F1 fix restated the Ø5 reason on it).<br>• Doc §3 l. 159 says "over the guide the force is the stroke mean (117 to 129 N)". The moment table (l. 161–165) gives 107 N·mm for Ø5. l. 145 says "the peak force on the bolt falls before that". l. 170 gives the rear hold-down as "1.2 N at 129 N × 0.83 mm". l. 185 calls the tang stress "conservative twice over… over the guide the force is the 117 to 129 N stroke mean".<br>• Report l. 8, 76, 83 and 102 ("over the guide about 129 N × 0.82–0.83", handed to BAL-05); `ops/decisions/BAL.md` 17:16 ("107 over the guide"); `bolts_v1.json` shaft.source ("at the mean force (117-129 N)").<br>• The 117 to 129 N is `0.5·m·v²/0.1453` (`bolt_bal03_crosscheck.py` l. 47), an average over 145 mm. The walls lift the string from 0.99 mm. In BAL-03 the string leaves the nock after the snap and strikes it again at 10 to 12 mm, at well over the mean, with the string already 0.82 above the axis.<br>• **The decision survives:** Ø6 over the guide is 354 × 0.32 = 114 N·mm with 561 at the snap, so Ø5 is still the smallest largest moment (299 vs 291 for B400). What is wrong are the numbers and the claim that the snap governs. | BAL-03 as submitted (207b5ed; its peaks 298 / 401 / 525 N match the doc's 298 / 400 / 524), force m·dv/dt in contact × the plugin's offset, guide as drawn, Ø5. Largest nose-down moment after lift-off:<br>• **B154: 199 N·mm** at x 113.9 mm (241 N). Its snap moment is 298 × 0.57 = 170, so **here the guide phase governs**.<br>• **B250: 208 N·mm** at x 10.5 (254 N). Snap 228.<br>• **B400: 291 N·mm** at x 11.7 (354 N). Snap 299.<br>• Doc: 107 for all.<br>Cross-checks, same offsets:<br>• Rigid energy balance (BAL-02 as merged, F = d(KE_bolt)/ds): 241 / 208 / 180 N·mm at 95 to 113 mm.<br>• Quasi-static draw force (upper bound): 447 N × 0.818 = 366 N·mm at 6.5 mm.<br>Consequences, with the doc's own lever (1.2 N ↔ 107 N·mm):<br>• Rear hold-down for nose-down: **2.2 / 2.3 / 3.3 N**, not 1.2 N.<br>• Tang at 354 N × 0.821: 79 MPa nominal. Still under the 135 MPa design case, so the strength conclusion holds, once over and not twice. | Dump the offsets: `PY C:\PX2work\run\AUD-M2.scratch\dump_offsets.py C:\PX2work\run\AUD-M2.scratch\offsets.json`.<br>BAL-03 run (in a `git archive origin/task/BAL-03` export, at `C:\PX2work\run\AUD-M2.scratch\bal03`): `cd C:\PX2work\run\AUD-M2.scratch\bal03` then `PYTHONPATH=. PY ..\bal03_moment.py ..\offsets.json` (16 s).<br>Energy balance: `PY C:\PX2work\run\AUD-M2.scratch\moment_dyn.py` (34 s).<br>Static: `PY C:\PX2work\run\AUD-M2.scratch\force_offset.py frozen_2026_11_29` (38 s).<br>Source of 129 N: `sed -n 47p docs/ballistics/bolt_bal03_crosscheck.py` |

**What would close F5.**
- Take the over-guide force from the same source as the snap: BAL-03's force history over the stroke at this nock. Give the largest moment per mass and per OD in both phases.
- Correct doc §3 (l. 145, 159–165, 170), §3 "Tang root" (l. 185), the report rows, `bolts_v1.json` shaft.source and the decision-log line.
- Restate the hold-down figure for BAL-05 (2.2 to 3.3 N at the rear, nose-down, at 10 to 114 mm of travel, where the spring is no longer over the bolt).
- Ø5 can stay; say that it wins by 299 vs 291 for B400, not by a factor of 3.

## Checked and fine

- **C. Reproduction.**
  - `PY -m px2_twin.sims.bolt.study frozen_2026_11_29 <out>` is byte-identical to `docs/ballistics/bolt_study_frozen_2026_11_29.txt` (49 s).
  - `PY docs/ballistics/bolt_checks.py` is byte-identical to `bolt_checks.txt` (1 min 31 s). The builder had not rerun it after `design.py` changed; it still matches.
- **All 7 presets** through `TwinEngine` (`all_presets.py`, 2 min 52 s): 5 PASS / 2 WARN on each, no FAIL.
  - String-on-tang margin 0.972 (0.967 on cad_baseline, 0.799 on trigger_v3_candidate).
  - Spring gap 0.676 to 0.679.
  - Frozen 57.57 / 47.35 / 38.16 m/s at 19.567 J, as reported.
- **The string-over-guide model.** Taking the cord at the nock level with its highest wall contact on either side is the minimum-length path when the nock face is free in z and the two halves are symmetric. That is right for a flat tang. Sampling the circular cord section in x-planes ignores the 15° obliquity of the cord (ellipse factor 1/cos 15° = 1.035). That is under 0.02 mm, consistent with audit #1's independent 0.61 / 0.82.
- **Moment arithmetic as written.** 524 × 0.57 = 299, 129 × 0.83 = 107, Ø6 561 / 43, Ø7 823 / 23: correct for the inputs chosen. The inputs are F5.
- **Tang stress at 600 N × 0.83.** 60 + 74.7 = 134.7 MPa. Matches 135.
- **Tests.** The edits are to `test_sim.py`, which is new on this branch. The wrong-read assertions (gap > 2.0, nose > 30) became the corrected ones (hump 28.21 ± 0.05, gap 0.6 to 0.8). F1, F3 and F4 gained assertions and one new mutation. Nothing was weakened. `bolt_string_on_tang` was widened to the whole stroke, which is stricter.
- **F. Gaming.** `git diff --name-status dbdc593addb0 HEAD`: 14 files, all `A`. No threshold, check definition or tolerance band changed outside the new package. No nominal sits on a limit (fit 0.10, floor 0.28, on-tang 0.97, cad_baseline string-shaft 0.32).
- **Requests.** SUP-1796141757 and SUP-1796141771 were filed and closed into BAL-05 (SUP 17:16). BAL-05's 17:25 line carries the corrected offsets and spring figures. BAL-05's board lines do **not** quote the 107 N·mm or 1.2 N figures. The error reaches BAL-05 only through this report's "For the next lane" section and doc §3.
- **H. Provenance.**
  - The 0.77 % energies are `assumed`.
  - The BAL-03 figures are "not merged, not audited".
  - The launch rows are `simulated` on assumed inputs.
  - Nothing is `measured` or "validated".
- **Commit identity.** All commits are `px2-winder@users.noreply.github.com`. No personal data in the diff.
- **Decision log.** The Ø5 decision (BAL.md 17:16) is logged as reversible, in the lane's own file.
- **Full suite** (`PY -m pytest -q -p no:cacheprovider` on 668114d, MSI, 17:49 to 18:15 with three other lanes' pytest runs sharing the CPU): every test a dot, no F or E, exit 0. Warnings only: starlette/httpx, and the scipy quad roundoff in `test_sections_ripped`. Log: `C:PX2work
unAUD-M2.scratchull_suite.txt`.

## Not checked, and why

- **Part sanity (E) of the bolt.** Not redone: the bolt, tang and materials are unchanged since audit #1, which covered them. Only the tang stress was rechecked.
- **BAL-03 itself.** It is unmerged and unaudited. I used it as the doc does, as the source of the force history, at 207b5ed (the builder used 2c23975; the peaks agree within 1 N). Its post-snap separation and re-strike are its own physics, and I did not audit them. The quasi-static and rigid-energy cross-checks bracket the result either way: 180 to 366 N·mm against 107.
- **Hold-down lever arm.** I scaled the doc's own 1.2 N ↔ 107 N·mm. I did not derive the support points of the bolt in the trough.
- **Bolt dynamics** (pitch, lift, string climbing the wall step). This is BAL-05's work, as before.
- **The 0.77 % ε² scaling.** Not checked beyond its label. It is a rough `assumed` figure, and Gabriel's interview figures (15 to 18 J at 25 mm) disagree with it by 30 to 55 %. Both are labelled.
- **SolidWorks.** Not opened. BAL is not a CAD lane and the doc reads only exports.
- **No images rendered.** Geometry was checked numerically.

## Out of scope (do not change the verdict)

- **O5.** In BAL-03 the string separates from the nock after the snap (force 0.2 to 0.3 N from 2 to 7.5 mm for all three masses) and then strikes it again in short impacts (B250 229 N at 10.0 mm, B400 354 N at 11.7 mm, B154 117 N at 10.0 mm, with near-zero force between them at the sampled stations). If that is physical, the nock sees a second impact while the string rides the walls. That is worth BAL-05's attention for the nose-down phase, and BAL-03's audit should confirm it is not a contact-model artefact.
- **O6.** Doc §0 says B400 at 0.77 % (`assumed` ε² scaling) gives 11.19 J, implicitly clearing the 11 J floor by 0.19 J on an assumed figure. The text does not say "clears", but a reader may. Phrase it as "at the floor".
