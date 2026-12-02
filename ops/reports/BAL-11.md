# BAL-11 The losses the shot models lack: limb modes, string mass and axle friction, against BAL-06's efficiency gap at 154 gr
Branch `task/BAL-11`. Third submission, after audit BAL-11.2 (REWORK). 2026-12-02, WINDER, lane BAL. 17 commits incl. this one
ahead of origin/main. The second submission's doc and study are in `docs/ballistics/_archive/losses.audit2.md` and
`losses_study_frozen_2026_11_29.audit2.txt`, its report in git history.

## Result
`px2_twin/sims/shot_dynamics/losses.py` is an option module on BAL-03's model. It adds:
- Craig-Bampton limb modes;
- a segmented string;
- axle friction on the Ø6 pin;
- hysteresis.

Also in this task: `losses_study.py`, `test_losses.py` (8 tests), `docs/ballistics/losses.md` and
`losses_study_frozen_2026_11_29.txt`. Everything is `simulated` on `assumed` inputs: an estimate, never validated.
The efficiency results are unchanged since the first submission. Study §1–4 and §6–8 regenerate byte for byte;
only §5, the strain, changed.

| bolt | BAL-03 v / η | BAL-11 nominal v / η | high-loss η | BAL-06 low / mid / ceiling | unexplained to mid |
|---|---|---|---|---|---|
| 154 gr | 58.39 / 0.869 | **57.74 / 0.850** | 0.821 | 0.35 / 0.54 / 0.86 | **6.07 J (0.31 of E)** |
| 250 gr | 47.45 / 0.932 | 47.18 / 0.921 | 0.887 | 0.55 / 0.70 / 0.86 | 4.33 J |
| 400 gr | 38.08 / 0.961 | 37.74 / 0.943 | 0.907 | – | – |

At 154 gr each term costs:
- modes 0.03 J;
- string mass 0.14 J;
- axle friction 0.15 J;
- hysteresis 0.08 J.

Together they explain 5.8 % of the gap (14.5 % at high loss).

**Limb strain per shot (third submission, for BAL-04).** All bolt runs ring down on exact geometry, with residual
≤ 0.9 mJ.

| case | peak reversed | reversals above half, per shot |
|---|---|---|
| 154 gr | **0.098 %** (0.098–0.107) | **49** (40–75) |
| 250 gr | 0.084 % | 34 |
| 400 gr | **0.033 %** | 36 |
| dry fire (indication) | 0.31 % (0.28–0.31) | ≥ 26 |

### Answers to audit BAL-11.2
| # | answer | numbers |
|---|---|---|
| F1 the ring-down ran on extrapolated geometry | **Fixed, in three parts.** | |
| (a) table | The ring-down table is now computed at every grid point (`build_wrap_table(s_min=-150, band=None, keep_mask=True)`). New keyword `keep_mask` (default off, so BAL-03's default table and outputs are unchanged) returns the mask of computed cells. | Nock forward of brace with the exact wrap: 18 mm (154 gr), 38 mm (250 and 400 gr), 51 mm (dry fire). The 58–316 mm statements are withdrawn. |
| (b) guard | `simulate_losses` flags any state in a grid cell with an uncomputed corner (`flags["extrapolated_t_ms"]`, `extrapolated_at`) and stops there past BAL-03's end. | No bolt run visits one. The dry fire reaches one at 14.4 ms (s −51 mm, β 69 mm: the string re-draws the bow near full draw) and stops there. |
| (c) residual | The residual that stopped the 154 / 250 gr runs (audit observation 2) came from the string grid. Without segments the same run closes to 0.015 mJ. B(β) and the added mass were linear, with centred-difference derivatives, so the force was not the gradient of the potential counted. New option `seg_hermite` (cubic Hermite: value and derivative from one C1 function) is used by every ring-down run. Default off, so the runs to BAL-03's end are unchanged. | Bolt ring-downs close within 0.9 mJ and all ring down. With the old grid on the same table: 154 gr 0.0967 % / 67, residual guard at 82 ms; 250 gr 0.0863 % / 26, guard at 88 ms. These are the audit's own figures (study §5 `strain_oldslopes`). |
| F1 the test | `test_ringdown_on_the_extended_table` now runs on the band-free masked table and also asserts that no extrapolated cell is visited. Its speed reference uses the same string grid, so that only the table differs. New `test_ringdown_stops_on_extrapolated_geometry` asserts that the guard trips on the old banded table to 400 mm. | 8 tests in test_losses.py, all pass |
| F1 "say how the count is closed" | Every bolt run rang down: 15 ms with no node reversed by more than ¼ of the peak. New outputs `last_above_half_ms` and `tail10ms_reversed_pct` show it. | Last reversal above half at 75 / 55 / 59 ms after departure (154 / 250 / 400 gr); largest reversal in the last 10 ms 0.016 / 0.016 / 0.000 %, under 1/5 of the peak |
| obs 1 re-draw | Doc §7 says it: the dry fire re-draws the bow to β 69 mm, nearly full draw, with the nock 51 mm forward of brace. Whether the CAD lets the string get there (rail front, cams) is not checked. | |
| obs 2 residual guard as the stopping rule | No bolt run now ends at the guard. | |
| obs 3 the 2116 no-tangent cells | Now guarded. The dry fire is the only run that visits them, and it stops there. | |

### Answers to audit BAL-11.1 (second submission; still stands except where F1 above supersedes it)
- **F2 EA in the chronograph.** EA 75–1200 kN run. Overlap band 47.7–49.2 m/s. The shot decides only with stored energy and EA measured. Study §6, unchanged.
- **F3 segments push.** Compressive force stated: −58 / −628 / −387 / −15 N. The no-push variant counts the clip's work. Effect on η ≤ 0.0015. Study §7, unchanged.
- **F4 "BAL-03's peaks stand".** Withdrawn. BAL-03's snap and stop peaks are neither confirmed nor bounded.
- **Observations 1, 2, 4.** As in the second submission: hysteresis at BAL-06's 1.2 % also run (η 0.8446); the static strain under-read is stated (0.953 vs 1.015 %); the 400 gr modal peaks are refined (+5.6 %).

## Acceptance
| line | verdict | number | command |
|---|---|---|---|
| 1. Add what neither model has; say how much of the gap each term explains | PASS | table above; doc §5 term by term | `python -m px2_twin.sims.shot_dynamics.losses_study out.txt --workers 4` (861 s on Winder) |
| 2. Limb beam ≥ 2 modes, string segments, axle friction, hysteresis; off reproduces BAL-03 | PASS | modes 652 / 1798 / 3525 / 5827 Hz (theory within 0.2 %); off: speed and peaks identical (Δ 0) at 154 / 250 / 400 gr and dry fire | study §1; `test_off_reproduces_bal03` |
| 3. η and v at 154 / 250 / ~400 gr and dry fire, losses itemised in J, gap term by term | PASS | doc §4–5; unexplained 6.07 J (154 gr), 4.33 J (250 gr) | study §2–3 |
| 4. Limb strain after departure, bolt and dry fire: peak reversed, reversals above half (BAL-04) | **PASS with bolts. Dry fire: peak usable, count a lower bound** | per shot, all rung down on exact geometry: 154 gr 0.098 % / 49 (40–75); 250 gr 0.084 % / 34; 400 gr 0.033 % / 36. Dry fire 0.31 % / ≥ 26: the run stops 7 ms after brace on the first cell with no computed wrap (re-drawn bow, β 69 mm) | study §5; doc §7 |
| 5. Convergence: modes, elements, segments, dt each refined twice; energy closed; peaks' drift | PASS on speed, energy, closure, peak reversed strain and the 400 gr modal peaks. **The count does not converge** (154 gr 49 / 55 / 66 over dt; 40–75 overall; band handed on). **The distributed-string load peaks do not converge** (stated, not used). | residual ≤ 4.4 mJ to BAL-03's end; ≤ 0.9 mJ in the bolt ring-downs; dry fire 16.5 / 1.1 / 1.8 mJ over dt 0.5 / 0.25 / 0.125 µs | study §4–5, §8; doc §8 |
| 6. One chronograph reading, with the speed each hypothesis predicts | PASS | 154 gr: twin 57.7 m/s (47.7–63.7 over EA, E and losses); BAL-06 mid 46.0 (42.6–49.2). Decisive only with stored energy and EA measured | study §6; doc §6 |
| 7. No threshold, check or test edited; BAL-03 default unchanged; suite green | see Tests | `model.py`: two keywords on `build_wrap_table` (`s_min` −25 and `keep_mask` False by default); the default table is identical. No test outside this task's own `test_losses.py` touched. | `git diff origin/main --stat` |

## Assumptions
- **Masses** (`assumed`, BAL-01):
  - limb free mass 66.17 g per side;
  - string 5.0 g/m;
  - tip, cam and cable as BAL-03.
- **Limb** (`assumed`): E 35 GPa through draw_force; EI 13.38 N·m²; L 182 mm (draw_force's free length; BAL-01 notes 212 mm free in the CAD, which is upstream); t 5 mm. Straight uniform beam, clamped at both ends.
- **Axle**: r 3.0 mm (6X25 pin); μ 0.15, band 0.05–0.30 (`assumed`).
- **Hysteresis**: (π/4)η(30 Hz) = 0.50 % of E, band 0.38–3.24 %. BAL-06's 1.2 % also run. Modal η from Jamaludin, held above 320 Hz.
- **String**: EA 300 kN (band 75–1200 run), ζ 0.05. Bilateral segments in the headline; the no-push variant is also run.
- **E band in §6**: v scaled at constant η, i.e. η assumed independent of E.
- **Ring-down geometry**: plan view, with nothing in front of the string (no rail front, no cam stop).
- Everything else is BAL-03's: instant release, plan view, cam and tip slaved to the static family, rail μ 0.2.

## Alternatives considered
**String grid for the long runs (audit 2 F1).** 154 gr ring-down on the band-free table; dry fire residual over dt:

| grid | 154 gr peak / count / end | dry fire residual dt 0.5 / 0.25 / 0.125 µs | kept |
|---|---|---|---|
| original (linear B, centred slopes) | 0.0967 % / 67 / residual guard 82 ms | 2.3 / 1.9 / – mJ | headline runs to BAL-03's end only |
| cell slopes (exact, discontinuous) | 0.0970 % / 63 / rung down | 14.7 / 25.2 / 3.6 mJ | no: step-erratic |
| PCHIP B(β) | 0.0973 % / 53 / rung down | 1.3 / 21.4 / – mJ | no: step-erratic |
| **Hermite (C1, consistent)** | **0.0980 % / 49 / rung down, 0.4 mJ** | 16.5 / 1.1 / 1.8 mJ | **yes**, for every ring-down run |

The count moves 49–67 between the grids, inside the 40–75 band of the refinements. That spread is one more reason
to hand BAL-04 the band, not the nominal.

**Ring-down table.**
- Banded and extended to 400 mm, as in the second submission: extrapolated. Dropped.
- Band-free to 150 mm with the computed-cell guard: chosen. No bolt run comes closer than 112 mm to its edge.

**Unchanged from earlier submissions.** No-push string: clip and count, chosen over a rewrite. Limb modes:
Craig-Bampton on the static family.

## What I did not do or check
- **Snap and stop loads with a distributed string**: not determined. That needs a free tip/cam DOF. BAL-03's peaks are neither confirmed nor bounded.
- **Dry fire per shot**: not achieved. The re-drawn bow reaches geometry where the wrap has no tangent. The CAD was not checked for what the string would hit first.
- **The count**: not converged over dt (49 / 55 / 66). The 250 and 400 gr strain rows were not refined. Not swept over modal damping; the tip clamp is rigid.
- **Hermite grid in the headline runs**: not adopted there, to keep §1–4 reproducible. In a 154 gr ring-down it moves the departure speed by −0.0028 m/s (57.7347 against 57.7375).
- The static strain under-read (−6 %) is not corrected.
- The E band is applied by scaling, not by rerunning draw_force at 30 / 40 GPa.
- Not modelled: cam DOF, nut dynamics, out-of-plane motion, curved-beam modes.
- Not wired into the engine plugin. The option is study-only.

## For the next lane
- **BAL-04 / STR-07** (request BAL-1796077288). Per shot, at the tip clamp node (182 mm from the root clamp), all nominal. These replace the second submission's figures.

  | case | peak reversed | reversals above half | ringing amplitude |
  |---|---|---|---|
  | 154 gr | 0.098 % (0.10 of full draw) | **use 75**, the top of the 40–75 band; nominal 49 | 0.11 % |
  | 250 gr | 0.084 % | 34 (not refined) | – |
  | 400 gr | 0.033 % | 36 (not refined) | – |
  | dry fire (indication) | 0.31 % | ≥ 26 (lower bound) | 0.34 %; the root reverses to −0.215 % |

  The peak is the robust figure. Compare against STR-05's 0.78 % (R = −1, 1e5 cycles, `assumed`).
- **BAL-04 / #14**: BAL-03's snap and stop peaks are neither confirmed nor bounded (doc §8). A free tip/cam model is the open item.
- **BAL-08 / #14**: with limb modes, the 400 gr run maxima rise 5.6 %: Tp 460, pin 812, Ts 541 N. Converged.
- **Anyone running BAL-03's model past the bolt's departure**:
  - BAL-03's table is exact only within −40 / +15 mm of each bow state's static draw.
  - Use `build_wrap_table(s_min=..., band=None, keep_mask=True)`; `simulate_losses` then stops on extrapolated cells.
  - For long runs with string segments use `seg_hermite=True`.
- **CAD / BAL**: in a dry fire the plan-view string re-draws the bow to β 69 mm. What in the CAD stops the string forward of brace is unchecked. It decides the dry-fire ringing.
- **Gabriel**: the 154 gr chronograph shot decides only with the draw-force curve (stored energy) and a string pull test (EA) taken on the same bow (doc §6).
- **Interface**: `simulate_losses(f, setup, LossOptions(..., ringdown, seg_no_push, seg_hermite, stop_outside_tables, residual_tol_J), ...)` returns a `LossResult`, with:
  - `strain`, including `last_above_half_ms` and `tail10ms_reversed_pct`;
  - `flags`, including `extrapolated_t_ms` and `extrapolated_at`;
  - `seg_clip_J`, `seg_tension_min_N`, `residual_after_stop_max_J`.

## Tests
Package: `python -m pytest -q -p no:cacheprovider px2_twin/sims/shot_dynamics/test_losses.py` passes all 8 tests.
Changes to test_losses.py, a file this task created and which is not merged:
- the ring-down test asserts more than before;
- its speed reference now uses the same string grid, so that only the table extension differs;
- one test was added.

No tolerance was changed.

Also run: `python -m pytest -p no:cacheprovider tests/test_drift.py tests/test_line_endings.py`, 131 passed. The
line-ending test first failed on CR bytes in `losses.py` and the two archived `losses.audit*.md`. Those files were
converted to LF with no content change (`git diff --ignore-cr-at-eol` empty).

Full suite: not run, per the lane protocol change of 2026-12-02 01:38 ("leave the single full-suite run to
`merge-audited` on MSI"). A full run started before that change was stopped. The second submission's full suite
(528 passed at cb436bca) predates this rework.
