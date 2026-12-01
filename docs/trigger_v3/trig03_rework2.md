# TRIG-03 rework 2: nut catch insert, variant A4 (answers to audit TRIG-03.2)

2026-12-01, TRIG lane, Winder. Gabriel's option A stands as he decided it (request SUP-1796120682):
- hardened ground insert 1.0 thick;
- rebate h 0.35 on its back, so the tip is 0.65;
- blade lengthened inboard.

What changes is what the lane chose inside that decision: where the shoulder sits (the rebate length), how far the insert runs inboard, the corner sizes, the seat and the method per feature.

Loads are `simulated` (2D latch twin, TRIG-01 solver, true runs at 517 and 600 N). Every stress is an `assumed` hand calc. Nothing is validated.

The checks use N_ns max 823.8 / 956.0 N (517 / 600 N, μ 0.30) from runs before main (TRIG-11) was merged. The merged code gives 817.9 / 949.2 N, so the stresses here are 0.7 % conservative. Chosen parameters: `trig03_optA4_params.json`. Generated spec: `trigger_v31_nut_optA4_spec.json`.

Commands (run from the clone root):

| What | Command | Time |
|---|---|---|
| tip root, shoulder | `python docs/trigger_v3/trig03_tip_root.py` | 1 min |
| its grid convergence | `python docs/trigger_v3/trig03_tip_root_convergence.py` | 1 min |
| bond area as built, R11, R5, lip, outline | `python docs/trigger_v3/trig03_bond_asbuilt.py` | 10 s |
| dowel path over the whole cycle, released vs A4 | `python docs/trigger_v3/trig03_dowel_path.py` | 6 runs, 3 min |
| true runs | `python docs/trigger_v3/r9c_runs.py audit_out/r9c_optA4.json 4 docs/trigger_v3/trig03_optA4_params.json` | 4 processes, 1 min |
| specs, latch audit, render | `python docs/trigger_v3/trig03_optA_spec_and_render.py` | 2.5 min |
| tests | `python -m pytest -q px2_twin/sims/latch_contact/test_trig03_rework2.py` | |

## Variant A4

| Feature | Value |
|---|---|
| Insert | 1.0 × 6.6 × 4.845. Contact face = catch face, same plane and position as released. Inboard end at s_in 3.4 from the latched contact. |
| Rebate | 0.35 deep × 2.2 long on the back of the outboard end. Tip 0.65, as released. Shoulder at s −0.755. |
| Rebate root radius | ≤ 0.02, as milled before hardening |
| Pocket | 1.0 below the face (0.85 below the land) from s −3.4 to −0.755. Then the step top, 0.65 below the face, out to the R8 periphery. |
| Step | Clipped to the R8 periphery sector, so nothing stands outside the released outline. Top inboard edge broken 0.04 ± 0.01. Its root is filed ≤ 0.03. |
| Insert shoulder-bottom edge | broken 0.04 ± 0.01 (stoned) |
| Inboard wall | 0.85, filed square |
| Land relief | filed, to 0.05 past the insert (as in A2) |
| Unchanged | catch face and edge, nut outline outside the insert and relief, sear, trigger, pivots, contact features (tested) |

At the latched contact the insert is the 0.65 tip on the 7075 step: the same section as the released blade on its floor. The 1.0 heel is inboard of everything the dowel touches.

## Audit TRIG-03.2: findings and answers

### F1: step outside R8, in the dowel's path (fixed)

The step is now the pocket footprint ∩ rebate ∩ **the R_p periphery sector**, the same polygon the nut body is built from. It cannot stand outside the periphery, for any variant or face tolerance.

A first version clipped the step to the pre-pocket body instead. That body also carries the notch-recess cut, which reaches 0.5 below the face near the catch edge, inside the old blade footprint. It notched a thin-tip step (the h 0.25 variant: a 0.238 gap under the tip, caught by `test_trig03.py`). A4's step top lies at 0.65 and was unaffected (0.00026 mm between the two clips).

- **Largest radius of the nut outline in the 8° CCW of the catch face:** released 8.0552. A2 had 8.1759 before the fix and has 8.0551 now. A4 is 8.0549.
- **7075 outside the released outline and outside the insert:** 1e-5 mm² (A4, numerical noise; A2 before the fix: 0.0493).
- **Tests:**
  - `test_F1_no_7075_outside_the_released_outline`: 4 variants × face tolerance ±0.08 / 0.
  - `test_F1_the_check_sees_the_tab_when_the_clip_is_off`: with `clip_to_periphery: false` the tab returns, 0.049 mm² and +0.12 in radius.

**Dowel path, whole cycle, released vs A4** (`trig03_dowel_path.py`, μ 0.05 / 0.15 / 0.30):
- The frame counts are equal (333 / 336 / 341). Capture, release, break (3.378 / 3.759 / 4.311°), pull (18.15 / 27.14 / 36.67 N) and max interference 0 are identical. Min push is 26.1526° against 26.1525°.
- These are on the code merged with main, including TRIG-11's exact nut-sear contact. Before the merge they were 3.376 / 3.757 / 4.307° and 18.36 / 27.51 / 37.28 N, with the same differences.
- Largest differences:
  - pull-away and trigger pull: ≤ 0.001° (output rounding);
  - fire: ≤ 0.012° sear;
  - approach: ≤ 0.027° nut and 0.034° sear.
- The tab had pushed the sear out by 1.43–1.54°.
- Where the small differences sit (`trig03_dowel_path_tables.json`, `at_sear_deg`, `at_nut_deg`; the angle sign convention fitted on every contact frame to 0.0005 mm):
  - approach maximum: nut open 44.9°, dowel 4.99 from the nut pivot at s −5.6;
  - fire maximum: s −2.0, r 4.96.

  Both are at the inboard end of the longer insert and its filed land relief, which A2 already had. Neither is at the step (s ≥ −0.755, r ≥ 6.4) or the catch edge.

### F2: hardened tip bending at the rebate root (fixed by moving the root off the contact path)

**Model.** `trig03_tip_root.py` treats the insert as an Euler–Bernoulli beam, 1.0 heel and 0.65 tip, on the adhesive line (Winkler).
- The adhesive acts only where the generator has 7075 under the insert's back.
- Bond line 0.02 / 0.05 / 0.08 under the heel (D12). Under the tip, the same plus the fit (0.00 / +0.02).
- E_a 2 and 3 GPa.
- Three support cases:
  - `drawn`;
  - `no_wedge`: no support where the 7075 under the insert is thinner than 0.35 in the outboard half (the thin R8 wedge near the catch edge), same rule for every variant, released included;
  - `soft3`: every line × 3, a stand-in for the 7075 compliance.
- The load N_ns is swept over the whole contact path, s −0.015 to 1.345, at 517 N (823.8 N) and 600 N (956.0 N).
- The moment comes from statics of the discretised system and keeps its sign. Sagging puts the root fillet in tension.
- The FD solution matches the closed forms (infinite beam P/4λ; semi-infinite end load 0.3224 P/λ) to 1.000.
- **Convergence** (`trig03_tip_root_convergence.py`, grid 1461 → 2921 → 5841 nodes, load step 0.01 → 0.005):
  - A4 root sagging 32.12 / 32.22 / 32.13 MPa, unnotched max 750.6 / 749.5 / 747.5, peel 56.71 / 56.85 / 56.78;
  - A2 root sagging 432.5 / 432.3 / 432.6;
  - load-step halving changes nothing.

**Allowable** (`assumed`, hardened 1095 / O1 class, ~HRC 58, Sut 2000 MPa by hardness conversion):
- **Static at 600 N:** peak ≤ Sut / 2 = **1000 MPa**. This is the form of R9(d), root bending SF ≥ 2 at 600 N. Hardened steel is notch-sensitive, so Kt is applied.
- **Fatigue at 517 N, R = 0, one cycle per shot.** Shigley 10th ed. eq. 6-8: S'e 700 MPa for Sut > 1400. Ground, ka 0.83; 99 % reliability, ke 0.814. This gives Se 472 and Sf(10⁵) 700. Goodman for R = 0 gives:
  - **764 MPa** peak for infinite life;
  - **1037 MPa** at 10⁵ cycles.

**Kt.** Stepped flat bar in bending (Peterson / Roark 17b fit), read two ways (D = 1.0, and D = 0.65 + 2 × 0.35), larger value kept. For any radius, the sharp-notch bound is 1 + 2√(h/r) = 12.8 at r 0.01.

| Rebate length (shoulder s) | root sagging, nominal, 600 N (worst case) | where the load is | peak at r 0.03 (Kt 3.32) | peak, sharp bound (Kt 12.8) |
|---|---|---|---|---|
| 1.0 (s +0.445, A / A2) | 459 MPa | on the root (s 0.446), during the release slide | 1523 | 5891 |
| 1.6 (s −0.155) | 437 | creep, s −0.015 | 1451 | 5613 |
| 2.0 (s −0.555) | 93 | creep | 308 | 1193 |
| **2.2 (s −0.755, A4)** | **41.5** (drawn 29.1); 517 N: 35.8 | creep | **138** (517 N: 119) | **533** (517 N: 459) |

The rebate 1.6 and 2.0 rows are the same parameters as A4 with only `len_mm` changed (s_in 3.4): `trig03_tip_root.study(params)`.

At Ls 1.0 the release slide carries the full load straight over the root. A radius big enough to pass (≥ 0.15, Kt 1.92 → 881 / 759) needs a step-top break ≥ 0.17, which leaves 0.33 − 0.17 − 0.07 = 0.09 of shoulder flat (→ 483 MPa). The auditor's conclusion holds there.

At Ls 2.2 the root is 0.74 inboard of the furthest inboard point the contact reaches. The sharp-notch bound passes both limits with 40 % (517 N, 459 against 764) and 47 % (600 N, 533 against 1000) margin, so no minimum radius is needed and the root radius only has to clear the step-top break.

**Unnotched bending anywhere in the insert** (ground faces, Kt 1):

| | 600 N, drawn | 600 N, all cases | 517 N, all cases |
|---|---|---|---|
| A4 | 557 | 751 | 647 |
| released 0.65 blade, same model | 515 | 703 | 606 |

Limits: 1000 static at 600 N; 764 for infinite life at 517 N. A4 is 7–8 % above the released blade; both pass.

### F3: bands (decided and logged: decisions TRIG, 2026-12-01, rework 2)

At h 0.35, D12's breaks (up to 0.20 each) leave no flat: 0.35 − 0.40 < 0. Nothing at h 0.35 passes at D12's band, so the two edges that meet at the shoulder get a tighter callout:
- the insert shoulder-bottom edge, stoned;
- the 7075 step top inboard edge, filed.

Both are 0.04 ± 0.01, inspected with a measuring loupe or USB microscope against a 0.1 reference. Neither is a contact edge; D12 is unchanged everywhere else.

The step height is set by two surfaces cut in the Ø2 finishing pass of the profile (deep floor and step top), each within D12's milled ±0.02. Stacked independently that is ±0.04: the step is measured after milling and accepted 0.31–0.39. The generator text no longer says ENGRAVE + FILE for the step top. Only the step face, its root and the inboard wall root are filed.

| step h | flat (h − 0.05 − 0.05) | all the drag (286.8 N) | R9b |
|---|---|---|---|
| 0.31 (stacked worst) | 0.21 | **206.9 MPa** | 250 |
| 0.33 | 0.23 | 188.9 | 250 |
| 0.35 | 0.25 | 173.8 | 250 |

**Seat.** The rebate is lapped after hardening to the measured step: rebate − step 0.00 to +0.02, checked by no rocking under thumb pressure on the tip and a 0.02 shim that does not enter under the tip. It is a fit, not a stack, so there is no band corner at which the insert can land on the step and rock. The tip line is at most 0.02 thicker than the heel line, and the tip study includes it (fit +0.02 rows).

### F4: bond area as built (fixed with s_in 3.4)

The bonded floors are taken from the generated outline: segments on the 7075, parallel to the face. They exclude every break, the root and the step-top break, and stop where R8 leaves the tip without 7075 under it.

| 600 N μ 0.30 (drag 286.8 N) | floors | w 6.6 | w 6.5 (back edges deburred ≤ 0.05, spec) | w 6.4 (stoned 0.1, brief 2.1) | R11 |
|---|---|---|---|---|---|
| A (s_in 2.88) | 4.065 | 10.69 | 10.86 | 11.03 | 1.703 |
| A2 (s_in 3.2) | 4.385 | 9.91 | 10.06 | 10.22 | 1.703 |
| **A4 (s_in 3.4)** | **4.615** | **9.42** | **9.56** | **9.71** | **1.559** |

At 517 N μ 0.30, A4 gives 8.11 / 8.24 / 8.37 MPa. The walls are not credited, so R9c does not depend on any wall model. s_in is bounded by R11: the filed land shoulder approaches the bore, giving 1.559 at 3.4 against 1.5. Both margins are small (R9c 2.9 % at width 6.4, R11 3.9 %). That is the nut's size, not a tuned limit. The shoulder and the inboard wall still carry the drag if the bond lets go: 207 MPa and 58 MPa.

### F5: one seating geometry (fixed)

The contours draw the insert seated: tip back on the step top, rebate = step. The feature text gives the fit band (0.00 to +0.02) and nothing else. "0.03 deeper" is gone (test `test_F5_one_seating_geometry`).

### F6: LF (fixed)

All spec writers and table writers use `newline="\n"`. The specs, tables and report are LF (test `test_F6_generated_files_are_LF`).

## Alternatives

| | s_in | shoulder s | tip root peak, 600 N (r 0.03 / sharp) | shoulder at h 0.31 | bond alone, w 6.4 | R11 | pick |
|---|---|---|---|---|---|---|---|
| A (Gabriel's figure) | 2.88 | +0.445 | 1523 / 5891 | 0.19 → 229* | 11.03 | 1.703 | no |
| A2 (audit #2) | 3.2 | +0.445 | 1523 / 5891 | 0.19 → 229* | 10.22 | 1.703 | no |
| Ls 2.0 | 3.4 | −0.555 | 308 / 1193 | 207 | 9.71 | 1.559 | no: needs a defined root radius |
| **A4** | **3.4** | **−0.755** | **138 / 533** | **207** | **9.71** | **1.559** | **yes** |

\* With the old build spec breaks (0.07, top sharp); at D12's band, no flat.

Departures from h 0.35 (thicker insert with h = tb − 0.65, or a thinner tip) were not needed, so nothing is parked.

## Build spec (for TRIG-10; every number `assumed`, the checks rely on it)

1. **Insert stock.** Ground flat stock 1.0 (O1 / 1095 class), cut to 6.6 × 4.845.
2. **Rebate.** Mill the rebate 0.35 × 2.2 on the back at the school mill with a sharp end mill (root ≤ 0.02) before hardening. Harden to ~HRC 58 and temper. Lap the contact face and the tip back after hardening; lap the tip back to fit the measured step (rebate − step 0.00 to +0.02).
3. **Insert edges:**
   - catch edge and contact-side edges per brief 2.1 (stoned ~0.1);
   - shoulder-bottom edge 0.04 ± 0.01;
   - back long edges deburred ≤ 0.05.
4. **Pocket (7075 nut):**
   - Deep floor and step top in the Ø2 profile finishing pass. Measure the step height and accept 0.31–0.39.
   - File the step face, the step root (≤ 0.03) and the inboard wall root square.
   - Break the step top inboard edge 0.04 ± 0.01.
   - File the land relief to 0.05 past the insert's inboard end, with a square shoulder.
5. **Assembly.** Butter the floors and walls, seat the insert, push it outboard against the step face while it cures, and check for squeeze-out at both ends.

## What is left (not TRIG-03's acceptance; for TRIG-09 or the release audit)

- **Bond normal stress (peel), pre-existing.** The same Winkler model puts parts of the line in tension (`assumed`), against "never peel" (brief 2.1). At 600 N:
  - A4: 37.1 drawn, 56.7 worst case (`no_wedge`, E_a 3, line 0.02);
  - released blade: 37.9 / 58.1;
  - A2: 24.0 / 34.8.

  Bond compression peaks are about 550–700 MPa in this point-load model, on A4 and on the released blade alike (A4 697, released 700). A4 is no worse than released on either. A Winkler line under a point load overstates the peak. A real check needs a contact FE with the Hertz patch and the epoxy's nonlinearity. Not done here; flagged for TRIG-09.
- **R5 under the tip near the catch edge**, below 1.0 beyond s ≈ 0.94, as on the released nut (TRIG-09).
- **Third direction.** Dowel tilt of 2–5.6 mrad loading one y end of the tip and the shoulder: not computed.
- **Tolerance Monte Carlo on the A4 spec:** not run. The face, catch edge and contacts are those of the released geometry (tested; the dowel path matches).
