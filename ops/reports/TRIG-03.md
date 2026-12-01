# TRIG-03 Nut insert pocket closed at the outboard end (B3)

Branch `task/TRIG-03`, rework 2 after audit TRIG-03.2 (AUD-W, 6 findings), 2026-12-01, Winder. Loads and angles are `simulated` (2D latch twin, TRIG-01 solver, true runs at 517 and 600 N). Every stress is an `assumed` hand calc; nothing is validated.
- Design note: `docs/trigger_v3/trig03_rework2.md`.
- Earlier submissions: `ops/reports/_archive/TRIG-03.submission1.md` and `TRIG-03.submission2.md`.

## Result

Variant **A4** (`docs/trigger_v3/trig03_optA4_params.json`) is Gabriel's option A as he decided it:
- insert 1.0 hardened ground;
- rebate h 0.35, tip 0.65;
- blade lengthened inboard.

The lane chose:
- the rebate runs 2.2 long, so the shoulder sits at s −0.755, inboard of the whole contact path (creep −0.015 to release 1.345);
- s_in 3.4;
- the 7075 step is clipped to the R8 periphery sector.

The catch face, catch edge and the nut outline outside the insert are the released ones. The dowel path over the whole cycle matches the released run at three μ.

Both drag directions are backed by 7075:
- outboard, the step face (0.35 high, flat ≥ 0.21);
- inboard, the end wall (0.85).

| A4, worst case | Number | Limit |
|---|---|---|
| R9c bond alone, generated floors, w 6.4, 600 N μ 0.30 | **9.71 MPa** (w 6.5: 9.56; 517 N: 8.37) | 10 |
| tip-root peak, sharp-notch bound Kt 12.8, 600 N / 517 N | **533 / 459 MPa** | 1000 static / 764 fatigue (R = 0, infinite life) |
| tip-root peak, r 0.03 (Kt 3.32) | 138 / 119 MPa | same |
| unnotched bending anywhere, 600 / 517 N | 751 / 647 (released blade 703 / 606) | 1000 / 764 |
| R9b shoulder flat, all 286.8 N of drag, h 0.31 (stacked low) | **206.9 MPa** (h 0.35: 173.8) | 250 |
| R9b inboard wall, all the drag | 57.9 | 250 |
| R9b under the latched contact / under the tip at the end of the slide | 103.6 / 181.3 (both as released) | 250 |
| R11 nut bore wall | 1.559 | ≥ 1.5 |
| R5 behind the heel | ≥ 2.90 | ≥ 1.0 |
| 7075 outside the released outline (outside the insert) | 1e-5 mm² (A2 before the fix: 0.049, out to r 8.176) | 0 |
| latch, μ 0.05 / 0.15 / 0.30 (merged main, TRIG-11 exact nut-sear contact) | captured, released, break 3.378 / 3.759 / 4.311°, pull 18.15 / 27.14 / 36.67 N, min push 26.15°, interference 0: identical to released (before the merge: 3.376 / 3.757 / 4.307°, 18.36 / 27.51 / 37.28 N) | |

Audit TRIG-03.2, all six findings answered (details and numbers: `trig03_rework2.md`):
- **F1, tab beyond R8 (fixed).** The step is clipped to the same R_p sector polygon the nut body is built from, so it stops at R8 for every variant and face tolerance. Two tests cover it, one of which shows the tab returns when the clip is off. Dowel path released vs A4, every frame of every phase: approach ≤ 0.034° sear, fire ≤ 0.012°, pull-away and trigger pull ≤ 0.001°. The tab had shifted the sear 1.43–1.54°. The approach and fire maxima sit at the inboard end of the insert and land relief (dowel at r 4.96–4.99 from the nut pivot, s −2.0 to −5.6), as on A2, not at the step or the catch edge.
  - A first clip to the pre-pocket body also took in the notch-recess cut. That notched a thin-tip step, which `test_trig03.py` caught (0.238 gap with the h 0.25 variant). It moves A4 by only 0.00026 mm; replaced.
- **F2, tip bending at a sharp root (fixed by moving the root).** At shoulder s +0.445 (A2) the release slide carries the full load over the root: 459 MPa nominal, and no root radius passes together with the shoulder flat (the auditor was right). At s −0.755 the root never sees the load: 41.5 MPa nominal, worst of 48 foundation cases (24 per load). With a stated allowable and source (Shigley, R9(d) form) any root radius passes, so none is required. The FD beam matches the closed forms to 1.000.
- **F3, bands (decided and logged).** At h 0.35, D12's 0.20 breaks leave no flat whatever the design. Two non-contact edges at the shoulder get 0.04 ± 0.01 (method and inspection stated; decisions TRIG, rework 2). The step height comes from two surfaces of the Ø2 finishing pass (D12 milled ±0.02 each); the checks run at the stacked 0.31, with 17 % margin. The seat is a fit (rebate lapped to the measured step, 0.00 to +0.02, no-rock check), not a stack.
- **F4, as-built bond area (fixed).** The floors are taken from the generated outline: 4.615 for A4, against 4.385 for A2. s_in 3.4 instead of 3.2 brings the bond alone to 9.71 at the brief's narrowest width, with no wall credit.
  - Both margins are small and I say so: R9c 2.9 % (9.71 against 10, at 600 N, μ 0.30 dry, width 6.4) and R11 3.9 % (1.559 against 1.5).
  - The nut does not give both more. A longer insert eats the bore wall; the width is the nut's 6.6 (D2).
  - The bond-alone figure is an upper bound: the 7075 walls take part of the drag and are not credited.
  - If more margin on R9c is wanted, the routes are a wall-share model (to be checked) or a larger nut, which is Gabriel's call.
- **F5 (fixed).** The contours draw the insert seated; the text gives only the fit band.
- **F6 (fixed).** All writers use LF. Specs, tables, both reports and the option A note are LF.

Merged `origin/main` (61 commits, clean), which includes TRIG-11.
- TRIG-11 adds an exact nut-sear contact chain to `contact_features`. Its catch-face line starts at the insert's inboard end (`ns_blade_len_in_mm`).
- Three tests of this branch compared `contact_features` in full: `test_trig03_optA.py::test_other_parts_and_contacts_unchanged[A, A2]` and `test_trig03_rework2.py::test_A4_contacts_and_other_parts_unchanged`.
  - They now compare every contact feature except that one point (s −1.5 → −3.3 for A4, against a contact path at s ≥ −0.015).
  - They also assert the point sits exactly at the insert's inboard end plus the edge break.
  - Nothing else in them changed; no test from main was touched.
- The dowel path was rerun on the merged code: identical to released, as above.

Noticed and fixed within the task:
- The insert's peak unnotched bending is now computed with its sign over the whole contact path; before, there was a single end-of-slide figure. It shows where A2 failed.
- `trig03_optA.py` and `trig03_optionA.md` are marked superseded, so their old build spec (rebate 0.38, breaks ≤ 0.07) cannot be taken for the current one.
- Pre-existing and not fixed:
  - `docs/trigger_v3/make_asbuilt_geometry.py` and `asbuilt_geometry_tables.json` (TRIG-16) are CRLF. Not this task's files; the CORE-29 test will flag them.
  - Peel: see below.

## Acceptance

| Line | Verdict | Number | Command |
|---|---|---|---|
| bond shear ≤ 10 MPa during creep and at release | **PASS** (A4) | Bond alone (no wall credit) on the generated bonded floors (4.615), 600 N μ 0.30 (drag 286.8 N, the largest of creep and release): 9.42 / 9.56 / 9.71 MPa at w 6.6 / 6.5 / 6.4. 517 N: 8.11 / 8.24 / 8.37. Creep drags the insert both ways and release drags it outward; the bond-alone figure covers both, because it takes the full drag whatever its direction. | `python docs/trigger_v3/trig03_bond_asbuilt.py`; loads `python docs/trigger_v3/r9c_runs.py audit_out/r9c_optA4.json 4 docs/trigger_v3/trig03_optA4_params.json`; test `test_F4_bond_alone_on_the_generated_floors` |
| a 7075 wall backs the insert in the direction it is dragged | **PASS** | Outboard: step face 0.35 (accepted 0.31–0.39), flat ≥ 0.21 → ≤ 206.9 MPa with all the drag. Inboard: end wall 0.85 → 57.9 MPa. Face tolerance ±0.08. The step stands nowhere outside the released outline. The rebate root behind the shoulder stays ≤ 533 MPa even when sharp (limit 764 / 1000). | `python docs/trigger_v3/trig03_tip_root.py`; `python -m pytest -q px2_twin/sims/latch_contact/test_trig03_rework2.py px2_twin/sims/latch_contact/test_trig03_optA.py px2_twin/sims/latch_contact/test_trig03.py` |

## Assumptions

- **Loads (`simulated`).**
  - The checks use N_ns max 823.8 N (517 N) and 956.0 N (600 N), μ 0.30, from true runs before main was merged. The A4 runs reproduce the A2 and released numbers frame by frame (≤ 0.001°, ≤ 0.1 N, output rounding).
  - On the merged code (TRIG-11's exact nut-sear contact) the same runs give 817.9 N and 949.2 N, so every stress quoted is 0.7 % conservative. Bond alone at w 6.4 would be 9.64 MPa.
  - Command: `python docs/trigger_v3/r9c_runs.py audit_out/r9c_optA4_merged.json 4 docs/trigger_v3/trig03_optA4_params.json`.
- **Adhesive (`assumed`).** E_a 2–3 GPa, ν 0.38. Bond line 0.05 ± 0.03 (D12) plus the fit (0.00 / +0.02) under the tip.
- **Foundation.** Winkler, 7075 compliance ignored; × 3 softer as a sensitivity case.
- **Hardened stock (`assumed`).** 1095 / O1 class, ~HRC 58, Sut 2000 MPa (hardness conversion).
  - Static: peak ≤ Sut / 2 at 600 N (the form of R9(d)).
  - Fatigue at 517 N, R = 0 (Shigley 10th ed. eq. 6-8, ka ground 0.83, ke 0.814; Goodman): infinite life 764 MPa, 10⁵ cycles 1037 MPa.
- **Kt (`assumed`).** Peterson / Roark stepped flat bar in bending, the larger of two readings, and the sharp-notch bound 1 + 2√(h/r).
- **Build spec.** The numbers rely on it; it goes to TRIG-10. Full list in `trig03_rework2.md`:
  - shoulder edges 0.04 ± 0.01;
  - step accepted 0.31–0.39;
  - rebate root ≤ 0.02, milled before hardening;
  - rebate lapped to fit, 0.00 to +0.02;
  - back long edges ≤ 0.05.
- **Insert.** 1.0 hardened ground stock is Gabriel's decision, a departure from brief 2.1 logged by SUP.

## Alternatives considered

| | s_in | shoulder s | tip-root peak 600 N (r 0.03 / sharp) | shoulder flat at h 0.31 | bond alone w 6.4 | R11 | pick |
|---|---|---|---|---|---|---|---|
| A (Gabriel's 2.88) | 2.88 | +0.445 | 1523 / 5891 | 229* (no flat at D12) | 11.03 | 1.703 | no |
| A2 (audit #2) | 3.2 | +0.445 | 1523 / 5891 | 229* | 10.22 | 1.703 | no |
| rebate 1.6 | 3.4 | −0.155 | 1451 / 5613 | 207 | 9.71 | 1.559 | no |
| rebate 2.0 | 3.4 | −0.555 | 308 / 1193 | 207 | 9.71 | 1.559 | no: needs a defined minimum root radius |
| **A4, rebate 2.2** | **3.4** | **−0.755** | **138 / 533** | **207** | **9.71** | **1.559** | **yes** |

\* With the old build-spec breaks (≤ 0.07).

Rejected without a run:
- **A thicker insert (h = tb − 0.65) or a thinner tip.** Either departs from Gabriel's h 0.35, and none was needed, so nothing is parked.
- **s_in > 3.4.** R11 falls toward 1.5.

A and A2 stay as parameter files with their numbers.

## What I did not do or check

- **Peel and epoxy compression, pre-existing.** The Winkler model puts parts of the bond line in tension (`assumed`), against "never peel":
  - A4: 37.1 MPa drawn, 56.7 in the worst support case;
  - released blade: 37.9 / 58.1;
  - A2: 24.0 / 34.8.

  Point-load bond compression peaks reach about 550–700 MPa on A4 and the released blade alike. The model overstates both peaks; a contact FE with the Hertz patch and the epoxy's nonlinearity is needed. Not TRIG-03's acceptance; listed for TRIG-09. With the same support rule for every variant, A4 is no worse than the released blade on peel (56.7 against 58.1) or on compression (697 against 700).
- **No FE.** The tip study is a 1D beam with assumed constants; the shoulder is a bearing hand calc.
- **Third direction.** Dowel tilt of 2–5.6 mrad loading one y end of the tip and of the shoulder: not computed.
- **Tolerance Monte Carlo and latch convergence** on the A4 spec: not redone. The face, contacts and the dowel path are those of the released geometry. The beam model's own convergence was done: grid halved twice and load step halved, A4 root 32.12 / 32.22 / 32.13 MPa (`trig03_tip_root_convergence.py`).
- **R5 under the tip near the catch edge** (< 1.0 beyond s ≈ 0.94): as released, TRIG-09.
- **CAD.** Not checked; Winder, not a CAD task.
- **Full suite.** `python -m pytest -q` on the merged branch (code as in commit f844548; later commits are docs only): 474 tests, all passed, exit 0, 25 min 19 s on Winder (15:24–15:49, 34 python processes on the PC at the start; logged as an event). Only warnings: scipy IntegrationWarning in `draw_force/test_sections_ripped.py`. Log: `audit_out/trig03_full_suite_rw2.txt` (git-ignored).

## For the next lane

- **TRIG-10 handoff.**
  - Parameters `docs/trigger_v3/trig03_optA4_params.json`; spec `docs/trigger_v3/trigger_v31_nut_optA4_spec.json`.
  - Build spec in `docs/trigger_v3/trig03_rework2.md` (insert 1.0 × 6.6 × 4.845, rebate 0.35 × 2.2, fitted seat, edges, method per feature).
  - Generator keys under `ns_blade_end_step`: `root_r_mm`, `top_break_mm`, `shoulder_break_mm`, `clip_to_periphery` (default true).
- **CAD-05.** The nut pocket is 1.0 below the face from s −3.4 to −0.755 (s from the latched contact along the face, + outboard). From there the step top is 0.65 below the face out to the R8 periphery. The step is clipped to R8, so the outline outside the pocket is unchanged. The land is filed to 0.05 past the insert's inboard end.
- **TRIG-09.** Bond peel and epoxy compression, numbers above. R5 under the tip near the catch edge.
