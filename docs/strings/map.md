# Strings, cable anchors and limb section: the design-space map (STR-02)

2026-12-01, WINDER. Preset `frozen_2026_11_29`, snapshot `2026-11-29_baseline`, solver `draw_force` 1.0.0, cams frozen.
Every number is `simulated` unless marked otherwise. E is `assumed` (35 GPa, range 30 to 40). The section is `scaled_25mm` (`assumed`, see STR-01 §6.1). The cam-rotation limit of 120° is `assumed` (lane brief). The lever hand force comes from `carriage_statics` (`simulated`, not audited for this use).

## 1. Answer

**With the cams frozen, a fatter curve under the same 517 N peak is possible, but not enough.** The fill factor can rise from 0.2625 to **0.351** at 1.0 % strain, and the stored energy from 19.8 to **24.8 J** at most (E 35). That is about 16 J at the bolt at 65 % (assumed), against the 41 J stored (27 J at the bolt) aim. 41 J at 517 N needs a fill of 0.545.

| At 517 N, E 35, strain ≤ 1.0 %, width ≤ 30 mm, t 5 | Fill | Stored J (E 30 / 35 / 40) | Hand force, N |
|---|---|---|---|
| Today's build | 0.2625 | 16.9 / 19.8 / 22.6 | 100.9 |
| Strings only, CAD anchor | 0.260 | 16.7 / 19.5 / 22.3 | 101.9 |
| Anchor moved, max energy | 0.330 | 21.3 / **24.8** / 28.3 | 119.8 |
| Anchor moved, max fill | **0.351** | 19.4 / 22.6 / 25.9 (stroke only 124.8 mm) | 120.0 |
| Anchor moved, hand force held at today's | 0.299 | 18.2 / 21.3 / 24.3 | 100.5 |

**What limits it, in order of how hard the limit is:**
1. **Limb material, at the strain limit.** The stored energy is ΔU = η·EI·κ_max²·L, where κ_max = 2ε/t and η measures how evenly the bending fills the limb (§5). Four 30 × 5 limbs at 1.0 % give EI·κ²·L = 58.5 J. The best η in any solved geometry is 0.68, so no string or anchor setting can store more than 39.8 J. 41 J needs η ≥ 0.70. That holds even if fill were free.
2. **The fatter curves use the limb less evenly.** η falls as the fill rises (correlation −0.41). Moving the anchor turns the limb loading from column toward bending: the column angle at full draw goes from 23° to 36°, and the moment diagram goes from nearly uniform toward triangular. The best-energy point has η 0.44 against today's 0.51, and it needs 29.5 mm limbs instead of 20 mm to carry 517 N. **The 30 mm stock width binds.** Without that cap, the best fill at 1.0 % would be 0.387.
3. **Strain.** Best fill against the strain cap, t 5, width ≤ 30: 0.80 % → 0.246; 0.90 % → 0.328; 1.0 % → 0.351; 1.1 % and 1.2 % → 0.386 (what-if); 1.3 % and above → 0.392. With 6 mm limbs, 1.0 % → 0.340. With STR-05's draft limit of 0.77 % (unaudited), the best is **14.3 J**, below today's build.
4. **The cam's secondary track (cam frozen).** The fill grows as the anchor moves forward and inward, up to the line where the cable can no longer leave from the R8/R28 track at the Load pose. Forty of the 106 anchors searched have no tangent at all. The best fill per anchor sits right next to that boundary (figure 2).
5. **Cam rotation.** The max-fill point turns the cam 117.9° of the ~120° allowed. Cases over 120° reach a fill of 0.378 at 1.0 %.
6. **Hand force (not frozen, but already at its default).** Over the valid geometries, every joule above today's costs about 4.5 N at the lever grip (fit 0.224 J/N, figure 5). Holding the hand force at today's 100.9 N caps the gain at 21.3 J.

A cam change is the only route to the 41 J aim with these limbs at 1.0 %. A cam must give fill ≥ 0.545, which means a curve that holds force through the stroke, with let-off or a rising lever ratio. It must also keep η ≥ 0.70 with 30 × 5 limbs, or ≥ 0.58 with 30 × 6. With 30 × 5 at 1.2 % the bound is η ≥ 0.49 (what-if). STR-03 writes the proposal. None is implemented here.

## 2. What was swept

| Axis | Range | How |
|---|---|---|
| Primary half, from the Load string 166.50 | −10 to +75 mm (today +20) | grid 10–15 mm, plus root-finding (§3) |
| Cable, from its reference (below) | −20 to +20 mm | grid 5–7.5 mm |
| Cable anchor x in B | −240 to −85 (CAD −188.187) | 14 values |
| Cable anchor y in B | −40 to +75 (CAD +27.677) | 15 values; 106 anchors searched |
| Limb width | 20 to 30 mm, and whatever width gives 517 N | exact scaling (below) |
| Thickness | 5 and 6 mm | exact scaling |
| E | 30, 35, 40 GPa | exact scaling |

**4 453 full solutions** (`draw_force`, whole limb–cam–string system at every hook position, brace to the nut). Each one also gets a `carriage_statics` run for the hand force on the 2 078 valid rows that matter. That is 3 746 grid points plus 707 root-finding solves. Data: `docs/strings/map_sweep.csv`, one row per solve.

**Section and E are exact scalings, not approximations.** The equilibrium is homogeneous in forces, moments and E·I. Positions, cam angles, curvature, stroke, fill and cam rotation therefore depend only on the string lengths and the anchor. Every force and energy, the hand force included, scales with E·I. The bending strain is (t/2)·κ. `test_sweep.py` re-solves a moved-anchor geometry at 30 × 6 mm with E 40 and at 24 × 5 mm rectangular with E 30. The scaled values match the direct solves to 10⁻⁶. So each geometry is solved once, at 20 × 5 and E 35. For each thickness the width is then sized to put 517 N at the nut at E 35. That is the North Star's fixed-peak question.

**Cable length convention.** Moving the anchor at a fixed cable length either slackens the cable or overloads it. For each anchor the reference length is the one that puts the cam exactly at the CAD Load pose (axle, φ) with that anchor. With the CAD post this is the Load secondary, 165.02 mm (tested). The absolute lengths Lp (per half) and Ls are in the CSV. The Load strings are used throughout. Nothing comes from the Preload configuration.

## 3. Method

1. `coarse`: 6 × 6 anchors × 7 primary × 9 cable lengths.
2. `fine`: 7 × 8 anchors around the frontier × 4 × 5 lengths. Coarse had put the best point on its own edge (anchor y −15, primary +50).
3. `edge`: 4 × 5 anchors forward and outboard. Fine had put the max fill on its forward edge, x −115.
4. `contour_*`: for each (anchor, cable) pair, a secant search on the primary length puts the peak strain exactly on the cap (t 5 at 1.0 % and 0.77 %, t 6 at 1.0 %; tolerance 0.003 %). The frontier is therefore not set by the grid spacing.
5. `hand`: re-solves the valid rows up to 1.3 % strain, to add the lever hand force. The merge checks that peak, fill and strain reproduce to 10⁻⁶.
6. `details`: full curves of the picks. Draw step halved twice, E 30/40 and a rectangular rip solved directly.

Feasibility of a geometry, for thickness t:
- not slack: brace Tp > 0 and Ts > 0;
- cam rotation ≤ 120°;
- solved, with the work on the hook equal to ΔU within 0.01 J + 0.1 %, and the first solved point within 6 mm of brace;
- width ≤ 30 mm at 517 N;
- strain ≤ cap.

The strain compared with the cap is the bending strain plus an upper bound on the membrane term: the full axle load taken as axial force on the two limbs (audit STR-01.1 O1, the larger definition). This adds 0.006–0.009 %. On this definition today's build sits at 1.009 %, just over 1.0 %. The best string-only point at ≤ 1.0 % is therefore 19.5 J, slightly under today's 19.8 J.

## 4. Excluded combinations (shown, not hidden)

| Status | Cases | Where |
|---|---|---|
| valid | 2 078 | |
| slack at brace (Tp or Ts ≤ 0) | 854 | long primary with long cable, anchors rearward/outboard (grey ×, figures 1 and 3) |
| cam rotation > 120° | 168 | short primary with short cable, forward anchors (orange) |
| no cable tangent at the Load pose | 1 118 | anchor too close to the cam: the cable would leave the R8/R28 track. 40 anchors are entirely in this class |
| not solved | 131 | long cables (dLs ≥ +10: 82 of the 100 coarse cases), next to slack or other unsolved cases. A longer cable lowers the fill in 826 of 914 neighbouring pairs and lowers the strain in all of them. The best valid fill next to any unsolved case is 0.314 < 0.351, so these cases are unlikely to hide the optimum. Not proven |
| energy not conserved / sweep stopped early (discarded) | 104 | primary +60/+75 with a short cable: the sweep from the nut stops 25–85 mm before brace. One coarse case is plainly a wrong branch (W − ΔU = −9 kJ). All 104 have fill ≤ 0.30 |

## 5. Results by pick

Width is sized to 517 N at E 35. "Rect." is the width for a rectangular rip (STR-01 §6.1). Forces at E 40 are 40/35 of the E 35 values, and so are the energies. Every pick is at 591 N at E 40, the same as today's build.

| Pick (t, cap) | Anchor B | Primary half Lp / Δ | Cable Ls / Δref | Width (rect.) | Fill | ΔU J E35 | Stroke | Strain % (bend / +membr.) | Cam rot. ° | Brace Tp / Ts N | Ts full, E40 | Hand N E35 / E40 | Column ° | η |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| today | −188.2, 27.7 | 186.50 / +20 | 165.02 / 0 | 20.0 (18.4) | 0.2625 | 19.76 | 145.6 | 1.000 / 1.009 | 85.5 | 18.7 / 25.0 | 412 | 100.9 / 115.3 | 23.1 | 0.51 |
| strings only, 5, 1.0 | −188.2, 27.7 | 196.50 / +30 | 160.02 / −5 | 21.3 (19.6) | 0.260 | 19.49 | 144.9 | 0.968 / 0.977 | 83.9 | 15.6 / 21.7 | 421 | 101.9 / 116.5 | 23.5 | 0.50 |
| **max energy, 5, 1.0** | −165.0, −15.0 | 195.49 / +29.0 | 171.66 / +2.5 | 29.5 (27.1) | 0.330 | **24.80** | 145.4 | 0.994 / 1.000 | 99.8 | 43.2 / 57.0 | 420 | 119.8 / 136.9 | 36.2 | 0.44 |
| max fill, 5, 1.0 | −115.0, 45.0 | 217.57 / +51.1 | 76.79 / −15 | 27.1 (24.8) | **0.351** | 22.63 | 124.8 | 0.994 / 0.999 | 117.9 | 48.4 / 43.7 | 355 | 120.0 / 137.2 | 36.3 | 0.43 |
| hand ≤ today, 5, 1.0 | −95.0, 75.0 | 206.50 / +40 | 49.05 / −15 | 25.3 (23.2) | 0.299 | 21.27 | 137.6 | 0.989 / 0.995 | 109.9 | 46.2 / 46.3 | 404 | 100.5 / 114.9 | 30.1 | 0.44 |
| max energy, 6, 1.0 | −95.0, 75.0 | 206.50 / +40 | 64.05 / 0 | 24.0 (22.1) | 0.315 | 23.01 | 141.5 | 0.990 / 0.996 | 100.5 | 41.5 / 47.5 | 429 | 112.0 / 128.0 | 44.0 | 0.42 |
| max energy, 5, 1.2 (what-if) | −95.0, 60.0 | 196.50 / +30 | 61.80 / −5 | 28.8 (26.4) | 0.374 | 27.43 | 142.0 | 1.099 / 1.104 | 115.2 | 66.1 / 71.8 | 411 | 129.4 / 147.9 | 42.9 | 0.40 |
| max fill, 5, 0.77 (STR-05 draft) | −165.0, 37.5 | 234.16 / +67.7 | 119.86 / −20 | 28.3 (26.0) | 0.236 | 14.26 | 116.9 | 0.752 / 0.759 | 102.4 | 1.8 / 3.0 | 306 | 89.5 / 102.3 | 28.1 | 0.46 |

Notes:
- A 6 mm limb does not help at 1.0 %. For the same geometry it reaches the cap at 5/6 of the curvature, and its best is 23.0 J against 24.8 J. No 6 mm case is valid at 0.77 %.
- The max-fill point gets its fill partly from a shorter stroke: brace moves back to x −58.9. It stores 2.2 J less than the max-energy point. **Energy, not fill, should rank the picks (STR-03).**
- The 0.77 % point is nearly slack at brace (Tp 1.8 N). A creep of a millimetre would slacken it.
- Positions in this table do not depend on E. Its forces are at E 35 unless marked.

## 6. Convergence and cross-checks (main pick, max energy)

| Variant | Peak N | ΔU J | Fill | Strain % | Cam rot. ° | Hand N |
|---|---|---|---|---|---|---|
| nominal (draw step 0.5) | 516.96 | 24.803 | 0.32999 | 0.9940 | 99.79 | 119.8 |
| draw step 0.25 | 516.96 | 24.803 | 0.32999 | 0.9940 | 99.79 | 119.8 |
| draw step 0.125 | 516.96 | 24.803 | 0.32999 | 0.9940 | 99.79 | 119.8 |
| E 30 (direct) | 443.11 | 21.260 | 0.32999 | 0.9940 | 99.79 | 102.7 |
| E 40 (direct) | 590.81 | 28.346 | 0.32999 | 0.9940 | 99.79 | 136.9 |
| rectangular rip at the scaled_25mm width | 563.25 | 27.024 | 0.32999 | 0.9940 | 99.79 | 130.5 |

- W − ΔU is −2.5 mJ on the pick and −0.45 mJ on today's build. Every pick is monotonic, and the peak is at the nut.
- The 517 N sizing holds to ±0.1 N in the direct solves (516.91 to 517.07), as the scaling predicts.
- The rectangular line shows that the rip matters: at the scaled_25mm width a rectangular strip puts 563 N at the nut at E 35. The "rect." width in §5 corrects for it.

## 7. What needs a CAD check before any of this is used

- **Every moved anchor.** The real envelope (Tensioner, handles, body plates) is not in the twin. CAD-02 has not delivered it. The search was deliberately generous.
- **The max-energy anchor B(−165, −15)** is across the centreline. The +Y cam's cable would cross to the −Y side, through the band (|y| < 15) where the carriage and string run at the cable's height (string z 25.5, plates top 23). It needs a z offset or another routing.
- **Anchors at y ≥ 15.** The best is fill 0.351 / 22.6 J at B(−115, 45). Anchors near x −95 to −115 and y 45 to 75 sit under the limb's sweep. A post there must sit between the two limbs of the pair (z 4.3 and 42.5) and be carried by a bracket the limbs and the cam clear.
- **Cable–limb clearance.** The XY centreline clearance between the cable span and the limb is in `details.json`. Today's build already "crosses" in XY: the cable runs between the two limbs. So XY clearance is not a criterion and was not used to exclude anything. Only the CAD can settle it.
- **The anchor with the hand force held at today's** is on the edge of the searched region (y 75). It was not extended further, because y > 72.7 puts the anchor outboard of the limb clamp line.

## 8. Figures

1. `map_fill_vs_strain.png`: every solved geometry, fill against strain (t 5), status by colour, frontier.
2. `map_anchor_best_fill.png`: best valid fill per anchor (t 5, 1.0 %, ≤ 30 mm).
3. `map_string_plane.png`: primary × cable plane at the CAD anchor and at the max-energy anchor, with the root-found 1.0 % strain line.
4. `map_draw_curves.png`: draw curves of the picks.
5. `map_energy_vs_hand.png`: stored energy at 517 N against lever hand force.

## 9. Reproduce

From the repository root. Each stage is resumable, and about 1 case/s with 10 workers on Winder.

```
python -m px2_twin.sims.string_opt.sweep --stage coarse
python -m px2_twin.sims.string_opt.sweep --stage fine
python -m px2_twin.sims.string_opt.sweep --stage edge
python -m px2_twin.sims.string_opt.sweep --stage contour_coarse_1.0_5
python -m px2_twin.sims.string_opt.sweep --stage contour_fine_1.0_5
python -m px2_twin.sims.string_opt.sweep --stage contour_fine_1.0_6
python -m px2_twin.sims.string_opt.sweep --stage contour_fine_0.77_5
python -m px2_twin.sims.string_opt.sweep --stage contour_edge_1.0_5
python -m px2_twin.sims.string_opt.sweep --stage hand
python -m px2_twin.sims.string_opt.map_report            # writes map_summary.json (picks) and the figures
python -m px2_twin.sims.string_opt.sweep --stage details # reads the picks from map_summary.json
python -m px2_twin.sims.string_opt.map_report --details audit_out/str02/details.json
python -m pytest -q px2_twin/sims/string_opt
```

The raw stage CSVs go to `audit_out/str02/` (git-ignored). `docs/strings/map_sweep.csv` is their merge.
