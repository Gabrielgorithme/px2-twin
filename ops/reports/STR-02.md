# STR-02 Design-space map: string lengths, cable anchors, limb section
Branch `task/STR-02`, third submission (rework after audit STR-02.2), 3 commits in this rework, 2026-12-01, WINDER. Commits by px2-winder only. Earlier reports: `ops/reports/_archive/STR-02.submission1.md`, `STR-02.submission2.md`.

All numbers are `simulated` unless marked; E 35 GPa and the `scaled_25mm` section are `assumed`. The primary track past the R6 corner is read from the CAD export mesh and is `assumed` until CAD-11 reads the sketch.

## Result
`docs/strings/map.md` is the map, third issue (second issue in `docs/strings/_archive/`). Data: `docs/strings/map_sweep.csv`, 8 006 rows, 6 710 of them full `draw_force` solutions (1 945 rows new in this rework). Picks, limits, frontier: `docs/strings/map_summary.json`; generated tables: `docs/strings/map_tables.md`; five figures `docs/strings/map_*.png`. Code in `px2_twin/sims/string_opt/`: new `mesh_track.py` and `primary_track_mesh_2026-11-30_v1.json`, changed `sweep.py`, `sweep_stages.py`, `map_report.py`; new `test_track.py` (13 tests). `draw_force`, the snapshot and the existing tests are untouched.

| 517 N at the nut, E 35, strain ≤ 1.0 %, t 5 | Anchor B | Width | Fill | Stored J E30 / 35 / 40 | Hand N |
|---|---|---|---|---|---|
| Today's build | −188.2, 27.7 | 20.0 | 0.2625 | 16.9 / 19.76 / 22.6 | 100.9 |
| Strings only | −188.2, 27.7 | 20.5 | 0.2635 | 17.0 / 19.80 / 22.6 | 102.5 |
| **Best, anchor on its own side (y ≥ 21.5)** | −130, 25 | 29.9 | **0.333** | 21.2 / **24.78** / 28.3 | 121.5 |
| Same, primary never on the cam's flat | −135, 21.5 | 29.6 | 0.3323 | 21.2 / 24.68 / 28.2 | 119.8 |
| Own side, limbs ≤ 25 mm (CAD stack) | −140, 37.5 | 24.9 | 0.296 | 18.8 / 21.87 / 25.0 | 110.2 |
| Any anchor (cable through the body: upper bound) | −210, −80 | 29.9 | 0.338 | 21.5 / 25.06 / 28.6 | 125.3 |

- **Best fill reachable with the cams frozen: 0.333** with the cable anchored where the CAD knob can sit, 0.338 with the cable through the body. Today 0.2625. The aim (41 J at 517 N) needs 0.545: out of reach.
- Best fill and best energy are now the same builds. The second issue's 0.373 was on a piece of primary track the cam does not have; that build gives 0.319 on the real track.
- Energy: 19.76 → 24.8 J (+25 %) with 29.6–29.9 mm limbs, 21.9 J (+11 %) on the 25 mm stack. Strings alone gain nothing.
- What limits it (map.md §1): the material bound (η ≤ 0.68 sampled → 39.8 J with 30 mm limbs); the fat curves using the limb less evenly; limb width (30 mm → 25.1 J, 25 mm → 22.3 J); strain; where the knob can sit (the body plates cut 0.3 J off the ridge); the catch; hand force (3.7 N per joule). The cable track and the 120° rotation are **not** limits.

## Answers to audit STR-02.2

| # | Finding | Answer | Where |
|---|---|---|---|
| F1 | Best fill 0.373 is on track the cam does not have | Fixed, both ways the audit offered. **(a)** The primary track is rebuilt from the LeftCam mesh in a new file (R6 to 131.82°, flat 23.04 mm, corner R 6.51 + 1.5; my read equals the auditor's) and used through `mesh_track.primary_track("mesh")`; snapshot and `draw_force` untouched. Every twin-track point on a strain line whose brace or full-draw pose left past 131.8° was solved again on it and the strain line found again (637 solves). A twin-track row past the groove is no longer valid (`reject = primary_track`, 2 165 rows). **(b)** On rows that never use the flat: 0.3357 / 24.95 J (any anchor, B(−150, 0)), 0.3323 / 24.68 J (own side). Reproduces the audit: max-fill build 0.3733 → 0.3188 (audit 0.3187), brace −59.38 → −40.12. Limit 6 and the 0.400 sentence are gone: valid rows turn 118.0° at most, the best 100–103°; rows over 120° reach 22.7 J. Acceptance line 3 restated | map.md §1, §3.1, §5.2, §6; `mesh_track.py`; tests `test_track.py` |
| F2 | "No cable tangent" is the cable-length convention | Fixed. `solve_case(ls_abs=)`: absolute cable length, no Load-pose reference. All 40 anchors solved (914 solutions; 5 mm cable steps over a 40 mm window, one 2.5 mm round where neighbours failed differently). 13 have a valid point, best 25.01 J at B(−180, −40) (audit: 25.07 J with a finer cable there; 15 anchors on the twin track). The other 27 fail on width > 30 mm, rotation > 120°, the catch or the cam keep-out, listed in map.md §3.2. Cable off its track is read from the solved poses (`sec_leave_max_deg`): 52.3° at most over 1 899 rows, 25.6° among valid; arc ends 56.5°. Limit 5 rewritten: it is the body, not the cam. Figure 2 redrawn. **Edge:** the any-anchor optimum is the far end of a flat ridge (25.01 → 25.04 → 25.06 J at y −40, −60, −80); that end is across the body, an upper bound. On the own side both ends of the ridge are physical (plate at y 21.5, cam keep-out) | map.md §3.2, §5.4; stages `abs_notan`, `abs_notan_wide`, `abs_gap1`, `abs_ridge` |
| F3 | Own side tested on the post centre | Fixed. `OWN_SIDE_Y_MIN` = 12.50 + 9.0 = 21.5. Anchors added on y 21.5 and y 23.5. Own-side picks re-made and headlined: 24.78 J at B(−130, 25) (3.5 mm from knob cable to plate; also passes CAD-10 r2's y ≥ 23.5), 24.68 J at B(−135, 21.5) (cable loop touching the plate). ≤ 25 mm: 21.87 J at B(−140, 37.5) | map.md §1, §3, §5.1; `sweep.py`, `map_report.ANCHOR_SETS` |
| O1 | Twin and HANDOFF carry a primary curve the mesh contradicts | Recorded in map.md §3.1 and §7.2; CAD-11 reads the sketch. Today's build is the same on both tracks to the last digit (tested) | `test_frozen_build_is_the_same_on_both_tracks` |
| O2 | Long-primary builds brace near −40 on the real track | Confirmed: valid mesh-track rows brace at −38.1 to −44.7. The return-path note is removed | map.md §4 |
| O3 | Anchor axis nearly degenerate | Confirmed and used: §5.4 gives the ridge along the cable's line of action. The map itself is not re-parametrised; STR-13 can | map.md §5.4 |
| O4 | 30 mm limb peaking below 517 N | Added as a table: 25.15 J any anchor, 24.83 J own side, at 516 N. At 0.77 % it is the only way to get a build: 15.65 J at 498 N | map.md §5.5; `best_width_capped` |

## Found in the rework, not in the audit

1. **The fill of a build that braces on the flat depends on the radius the solver gives the flat.** The flat is solved as an arc of 400 mm radius (the auditor's device). Radii 200 / 400 / 800 / 1600 / 3200 / 6400 give 0.3359 / 0.3345 / 0.3336 / 0.3332 / 0.3330 / 0.3329 on the best own-side pick: 1/R convergence, straight-flat limit **0.3328**. Energy moves 0.004 J, the brace 0.69 mm. So the headline fills are the limits (0.333, 0.338), not the sweep values (0.3345, 0.3396). 460 of the 914 valid rows brace on the flat and carry a fill about 0.5 % high in the CSV; none is within 0.7 mm of the catch line, so no validity changes. The pick that never touches the flat gives 0.3323 with no correction.
2. **At 0.77 % no geometry reaches 517 N with limbs ≤ 30 mm.** The second issue's 14.4 J point was on the non-existent arc.
3. **The least cable tension over the stroke can be below the brace tension** (by up to 10 N at the reference section). The slack rule is applied at brace as written; the least over the stroke is now recorded and is positive in every valid new row (≥ 5.1 N cable, ≥ 3.0 N primary, at 20 × 5, E 35). Rows of the first two issues do not have the column.

## Acceptance
| Line | Status | Number | Command |
|---|---|---|---|
| swept: primary and secondary length, cable anchor position, limb width 20–30 mm, thickness 5 and 6 mm, E 30–40 GPa | PASS | Primary −10 to +80, cable 34 to 255 mm absolute, 175 anchors in x −240…−85, y −80…+75. Width, thickness and E are exact scalings, checked against direct solves to 10⁻⁶. E 30/35/40 for every pick | `python -m pytest -q px2_twin/sims/string_opt` (30 passed); `docs/strings/map_sweep.csv` |
| slack (negative brace tension) and cam-rotation-limited combinations excluded and shown | PASS | 859 slack, 567 over 120°, 178 unsolved, 148 discarded; of the 5 136 `ok` rows: 1 807 on the twin's arc past the groove, 78 post inside the cam, 689 brace forward of the catch, 977 width, 671 strain, 914 valid. In the CSV with status and `reject_1.0_w30`; figures 1 to 3 | `python -m px2_twin.sims.string_opt.map_report --details audit_out/str02/details.json`; `map_tables.md` → Counts |
| the best fill factor reachable with cams frozen is stated, with what limits it | PASS | **0.333** own side (0.3328 at B(−130, 25) on the flat, straight-flat limit; 0.3323 at B(−135, 21.5) off the flat); 0.338 any anchor (upper bound, cable through the body). Best energy 24.78 / 25.06 J. Limits in map.md §1, each with its number; cost of each constraint in §5.2 | same; `map_summary.json` → `limiting`, `flat_radius`, `picks` |

Full suite: see the last section.

## Assumptions
- E 35 GPa (30–40): `assumed`. Section `scaled_25mm`: `assumed`; the rectangular-rip width is given next to it.
- Primary track past 131.82°: flat and corner read from the display mesh of export 2026-11-30_v1, `assumed`. The flat is laid along the arc's tangent (41.82°); the mesh gives 42.10°. What the string bears on along the flat (groove walls or a bare edge) is not known.
- Flat solved with a 400 mm radius; fills of the two headline picks extrapolated to a straight flat.
- Cam-rotation limit 120°: `assumed` (lane brief). Strain cap 1.0 %: North Star default. 0.77 %: STR-05 draft, `assumed`.
- Keep-out 42.57 mm: twin cam geometry + CableKnob dimensions from CAD-02. Catch seat x −38.01: HANDOFF 3.3 and 4.
- Own side y ≥ 21.5: OutPlateV2 outer face y 12.50 (export mesh, auditor's read; not re-read by me) + knob with cable R 9.0. The y ≥ 23.5 variant is from CAD-10 r2, not audited.
- z stack: CAD export meshes, hand calculation, `assumed`.
- Membrane strain: upper bound, the full axle load taken as axial. Hand force: `carriage_statics` with the frozen lever, not audited for this use.
- 41 J aim and 65 % efficiency: North Star, derived / `assumed`.

## Alternatives considered
- F1: restating on confirmed rows only (audit option b) against re-solving on the mesh track (option a). Both done; they agree on the own side (0.3323 against 0.3328) and the mesh track adds the builds that brace on the flat (+0.1 J).
- The map is the comparison of builds (map.md §1, §5.1): own side against any anchor, on and off the flat, ≤ 30 and ≤ 25 mm, hand force held, 6 mm, 1.2 %, 0.77 %. No pick is made here. For STR-13 / STR-03: the own-side ridge from B(−135, 21.5) to B(−115, 45) gives 24.6–24.8 J anywhere along it, so the anchor can be chosen for the carrier, not for the energy.

## What I did not do or check
- The independent check and the cable-through-cam check that auditor AUD-W ran on ten cases were not repeated on the new picks.
- No full re-run of the map on the mesh track: twin-track rows whose brace and full draw are inside the groove are kept (same curve there). Twin-track rows past the groove that were **not** on a strain line were not re-solved; they are simply not valid. The frontier at caps other than 1.0 % is therefore thinner than before and is a lower bound.
- The flat-radius extrapolation was run on two picks. For the other rows on the flat the 0.5 % is inferred, not computed.
- Cable resolution is 2.5 mm at the leading anchors and 5 mm elsewhere; bests are ± 0.1 J. The 27 anchors of §3.2 without a valid point were searched at 2.5–5 mm in the cable, not root-found on the width and catch lines.
- Hand force of kept twin-track rows whose string passes the groove end in mid-draw may be off by about 1 % (auditor's −3 N on the curve).
- Why 148 rows stop before brace, and the 178 unsolved: not investigated.
- No 3D beyond the limb–cam z gaps and the knob against the plate: Tensioner, handles, limb holders, a bracket. That is CAD-10 / STR-13.
- −Y side asymmetry (0.1 mm) not solved. Uniqueness of the equilibrium branch not examined.
- Tests were not mutation-checked.
- The cam proposal is STR-03's. Its required numbers are in map.md §1.

## For the next lane
- **STR-13 / STR-03:** use `solve_case(dLp, None, post, ls_abs=..., track="mesh")` and `abs_root_job` (strain-line root search at an anchor and absolute cable length); `sweep_stages._window_jobs` places the cable window. `map_summary.json` → `picks` keys `t5_cap1.0[_own|_own235|_cady|_cadpost][_pri][_w25][_maxenergy|_hand]`; `_pri` = brace and full draw inside the groove. CSV columns `track`, `track_ok`, `own_side`, `pri_ends_in_groove`, `sec_leave_max_deg`, `min_Ts_N`. A row with `track = mesh` and `pri_leave_brace_deg` < 131.8 braces on the flat: take 0.5 % off its fill, or re-solve it with `detail_case(..., flat_radius=6400)`.
- **STR-01 / STR-11:** today's build and the strings-only pick are inside the groove; nothing changes for the baseline.
- **CAD-11:** the keys the twin needs are those of `primary_track_mesh_2026-11-30_v1.json` (`r6_end_deg`, `flat_len_mm`, `flat_dir_deg`, `corner_center`, `corner_bottom_r_mm`, `corner_sweep_deg`), plus whether the groove walls continue along the flat.
- **CORE:** hand force, request CORE-1796089056, unchanged: best picks 120–125 N at E 35, 137–143 N at E 40.
- **BAL:** at 517 N the stored energy is 517 × fill × stroke. Use the pick's curve, not a scaled baseline.

PC: 4 workers, about 60 solves a minute; 1 945 new rows in about 55 min of sweeps. Nothing abnormal.

Full suite: `python -m pytest -q` from the repository root on WINDER: exit code 0, 228 progress dots, no F or E (this run prints no count line; one third-party deprecation warning). Log `C:\PX2work\run\STR.scratch\r3\pytest_full.log`. It ran on the committed tree before the last edits, which touched only the text of `docs/strings/map.md` and this report.
