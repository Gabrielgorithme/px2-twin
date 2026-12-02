# Audit STR-15 #1 — PASS

Branch `task/STR-15`, commit c83cfb0 (base e96c7cb), audited 2026-12-02 on MSI by AUD-M. Round 1.

## What it has to do (A.1, my words)

The twin's draw curve comes from the primary string wrapping on the cam's primary groove and the cable on the cable groove. CAD-11 read the LeftCam sketches. The part's primary groove is R33, then the 6.879 flat, then R6 only to 132.079°, then a tangent 23.046 straight and an R8 hub to −21.794°. The twin runs R6 on to 61.9°. The cable is R28 to 56.528°, then an R5 corner. A cord sits seated on that corner only to 148.798°.

The task has to do three things:
1. Solve the STR-11 build on the CAD tracks against the twin's, at E 30/35/40: whole curve, energy, nut at the latch, hooks at the rear stop on both CAD-11 seats.
2. Say whether the primary's tangent point ever goes past 132.079°, on today's build and on the STR-02 / STR-13 builds.
3. Give the load and the needed radius where the string turns about 83° over the sharp |y| 10.000 edge of each PlateSliderV3, as a proposal for CAD-06.

It must not change the cam or the frozen snapshot. The SliderSpacer 2.89 → 2.728 correction is made in place.

## Assumptions: mine vs the builder's

| Item | Primary source (my read) | Builder | Match |
|---|---|---|---|
| Primary segments, ends, 108.264 mm | snapshot `cam.primary_track.pitch_curve_for_twin` | same keys, polyline rebuilt; test checks length, end, start | yes |
| Cable R8 / R28 / R5 to 148.798, 69.073 mm | `cam.cable_track.R5_corner.a_to_deg`, `length_fixed_point_to_last_seated_cord_mm` | same; 17.113 + 43.907 + 8.052 = 69.072 | yes |
| Hook seats | `hooks.seat_points`: (−2.6559, 18.6693) for μ < 0.1795, (−2.7851, 19.3888) above it (`assumed`) | both run: rear stop −186.176 / −186.305 (rear pin −183.52 + C x) | yes |
| Hook kink | `hooks.kink_construction.hook`: y 10.000, R1.5, sharp | `HOOK_KINK_Y` 10.0 | yes |
| Nut kink | CAD-11 rule: 2.900, R2.0 | 3.5236, R1.5 (STR-11 build, disclosed; draw_force has one kink radius) | differs, disclosed, within the acceptance text ("build string of STR-11"); see O4 |
| Build string, E, positions | STR-11 report: latched −183.135, 506.6 N / 19.567 J at E 35 | same numbers reproduced | yes |
| Spacer | `between_and_behind_hook_plates`: 2.728 above, 4.84 forward, corner hypot 5.556; gaps 5.605 / 5.327 | baseline.md and `rear_stop_study.PLATE_SPANS` corrected; δ 0.083 → 0.081 (× (5.556/5.64)²) | yes |
| `flat_at_180` grooved (baseline.md l.224) | key exists, `grooved: true` | cited | yes |
| Frames/units | cam frame (part x-y), B for positions, mm/N/deg | same | yes |

## Findings

No finding that changes a part, a Prototype-2 number or a mechanism's safety.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | none blocking | | |

## Checked and fine

- **C, reproduction.** `PY -m px2_twin.sims.string_opt.cad_grooves_study --workers 6 --out <scratch>/repro` ran in 2 min 28 s. `cad_grooves_metrics.json` is numerically identical to the committed file (0 differing values) and `cad_grooves_curve_E35.csv` is byte-identical (`cmp`).
- **The tangent search on the new track is independent of the builder's tests.** I computed the analytic tangent from an outside point to the composite CAD curve, arc by arc: λ = √(|q−c|² − R²), contact angle range-checked, furthest contact kept. I compared it with `draw_force._tangent_from_point_cam` on `build_cad_polylines` for 3000 random points 40–250 mm from the axle.
  - Wrap length L agrees to ≤ 1.3e-4 mm at step 0.05 and ≤ 8e-5 at step 0.0125.
  - The tangent-point position agrees to ≤ 0.042 mm (0.05 step) and ≤ 0.006 mm (0.0125 step); the worst case is at the straight/hub jump.
  - The only None mismatches are points whose tangent would fall at the very ends of the track (270°, −21.8°), which no pose reaches.
  - Script: `C:\PX2work\run\AUD-M.scratch\s\tan_check.py` (run with `PYTHONPATH=<clone>`).
- **D, convergence on today's build (my run; the builder halved steps only on the STR-02 main pick).** Draw step, RK4 steps and polyline step were changed together, ×1 / ÷2 / ÷4, on the CAD track at E 35:
  - nut latched: 506.5716 / 506.5715 / 506.5715 N;
  - hooks at the rear stop: 628.6093 and 630.1546 → 630.1547 N;
  - full-draw ΔU on the hooks: 22.83003 / 22.83023 / 22.83028 J;
  - furthest wrap: 151.574 / 151.513 / 151.483°. It moves only through draw-step sampling of the minimum and stays 19.4° short of 132.079.
  - Script: `scratch\s\conv.py`.
- **Today's build never passes 132.079°.** Confirmed: the furthest wrap is 151.5° and the cable reaches at most 20.55° on R28. CAD minus twin is ≤ 0.003 N.
- **B, the acceptance lines as written.**
  - Both seats are run at E 30/35/40.
  - The nut at the latch and the hooks at the rear stop are run on both tracks.
  - The STR-02 and STR-13 builds that pass are listed, with draw ranges.
  - R5 is used to 148.798, not 166.119.
  - The merged snapshot is cited.
  - baseline.md is corrected in place with no correction paragraph. No stale 2.89 / 5.64 / 5.85 / 5.487 is left in `docs/strings`, `string_opt` or `carriage_statics`.
- **Hook edge arithmetic.** Resultant 2·316.1·sin(41.915°) = 422.3 N. Side 316.1·(1 − cos 83.83°) = 282.2 N. Along x 314.3 N, and ×2 = 628.6 N, the hook force. Pressure on the sharp edge: 316.1 / 4.5 = 70.2 MPa. The option-A kink is R3.0 about y 8.5, per the CAD-11 rule. D/d is defined consistently (cam R6 bottom R4.5 → 3.0).
- **E-scaling claim.** 513.0 / 598.5 / 684.0 N = 17.10 N/GPa × E. The 600 N crossing at E 33.41 follows from it.
- **F, gaming.**
  - Nothing changed under `tests/`, `data/presets`, `data/cad_snapshots` or `ops/state`.
  - The one constant change (`PLATE_SPANS`) is the CAD correction that SUP asked for.
  - The new tests check lengths, ends, convexity, the swap scope and memo, and segment location. They would fail if the track were the twin's (`test_primary_is_the_twin_curve_up_to_the_R6_end_and_not_after`).
- **Lane paths.** Every changed file is under `docs/strings/`, `string_opt/`, `carriage_statics/` or `ops/reports/`, all STR-owned. Requests CAD-1796174717 and CORE-1796174733 exist on main.
- **Tests (no full suite, per protocol).** `PY -m pytest -q -p no:cacheprovider px2_twin/sims/string_opt/test_cad_grooves.py px2_twin/sims/carriage_statics tests/test_drift.py tests/test_line_endings.py`: 153 passed, 0 failed. The builder's full suite was not run on Winder, per lane.md line 32; it is left to merge-audited.
- **H, provenance.** Solve outputs are labelled `simulated`. E, seat choice, contact width and literature figures are labelled `assumed`. "Validated" does not appear.

## Out of scope (do not change the verdict)

- **O1. The size quoted for STR-02's 188 twin-track mid-draw rows uses the wrong base.** The doc (§3) and report say "§4 gives the size: up to 5 N on the curve, 1.6 N on the hand peak". Those are mesh→CAD differences. Those rows were solved on the twin's R6 arc, so the right comparison is twin→CAD. I re-solved three STR-02 picks on all three tracks (`scratch\s\twin_vs_cad.py`):
  - "not on the flat, ≤ 25" (twin-track, mid-draw only): twin→CAD 1.83 N on the curve, hand 0.00 N. §4 lists this pick with "mesh" as its base, but it was solved on twin; the numbers are identical.
  - "own side, ≤ 30" (passes at brace): twin→CAD 8.5 N; mesh→CAD 3.2 N.
  - "t6, own side": twin→CAD 19.4 N, hand 119.9 → 114.0 N; mesh→CAD 5.1 N.

  Rows that go deeper into the straight in mid-draw can therefore differ by more than 5 N from their stored curve. Stored energy, peak and strain are unaffected, as the builder says. For STR-03: re-solve the chosen pick with `cad_grooves.cad_track()` and take its hand force from that solve, not from map_sweep.csv.
- **O2. Option B moves the kink outward, and the hooks are already over 600 N.** They are over 600 N at the rear stop from E 33.4 (628.6 N at E 35). The builder's estimate is +14 N per mm of kink y. A saddle about 4.5 mm out would add roughly 60 N. The proposal says the hook force must be re-solved; it should carry that estimate as a number for CAD-06 and SUP.
- **O3. "Half length measured at kink y 3.5236"** (doc §2) means measured on the CAD sketch. Elsewhere "measured" is a provenance label, so "taken from the CAD sketch" would avoid confusion. Wording only.
- **O4. The nut is run on the STR-11 kink (3.5236, R1.5), not on CAD-11's rule (2.900, R2.0).** This is disclosed and within the task text. The nut is non-negotiable (North Star §4), so the latch nut load on CAD-11's rule should get its own task once draw_force takes a kink radius.
- **O5. A pre-existing thin section.** PlateSliderV3 is 1.9 mm 6061 under the side load. That is under the 2.0 mm trigger and past yield on the upper bound (baseline.md §10, STR-12). The edge-break proposal (A) removes more material at that same notch. CAD-06 should look at the two together.

## Not checked, and why

- **Literature bend-ratio figures** (RYA, Cortland, Seahorse). The sources were not opened. They are labelled `assumed` and only feed a proposal.
- **The 5 462 STR-02 map rows.** Not re-solved, by me or by the builder. Only the counting logic was read; the counts reproduce from map_sweep.csv.
- **STR-13 rows.** Read from unmerged `origin/task/STR-13`. They reproduce identically, but I did not check that branch's own correctness.
- **Clearance of a string leaving on the R8 hub** against other cam features in z (cable groove level, axle), and any 3D / z effect of the 0.72 mm seat height difference. The plan solve has no z.
- **Fit of option B against the outer sliders (y 10.5–14.5) at the rear stop.** That is CAD-04/CAD-06's job.
- **SolidWorks.** Not opened. This is not a CAD task; every track value comes from the merged CAD-11 snapshot, which has its own audits.
- **Full pytest suite.** Not run, per the auditor protocol.
