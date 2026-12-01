# Audit STOW-01 #2 — PASS
Branch `task/STOW-01`, commit `6d8e86d89992` (base `eba0f4cfc58c`; `git diff eba0f4cfc58c HEAD`: 11 files, all new, no existing file changed), 2026-12-01, AUD-W on WINDER. Re-audit after STOW-01.1 (rework), and per the SUP 16:15 line the audit of the whole `stow_kinematics` sim as merged (inputs, checks, convergence, tests). All numbers `simulated` on CAD geometry unless marked `assumed`; nothing measured.

## What it has to do (A.1, my words)
Unchanged from STOW-01.1. After the latch, the lever pushes the rear pin forward along the straight rear slot (z 6.0). The front pin C(20, 11) leaves the z 17 straight and runs 104° down an R 17 arc. The rigid carriage (pin pitch 22.825, one degree of freedom) ends nose down at about −55°, with the whole carriage at or below z 23.0, under the string at brace (underside 24.0 Preload, 23.889 Load). On the return, with the bow at brace, nothing but the seat may touch the string. The crank/midarm toggle must stay ≥ 1.0 mm off dead centre, and the front slot must clear the stowed lever. In the hardware the slot end caps stop the stow, and the sliders have play in the slots. The sim is path geometry only.

## Assumptions: mine vs the builder's
| Item | Primary source (mine) | Builder (rework) | Status |
|---|---|---|---|
| Linkage, pin paths, arc, pitch, pivot, lever | `2026-12-01_asbuilt.json` | same (§3.1) | agree (unchanged since #1) |
| Catch / arc centre | CAD −15.2097 | sim derives it from the brace (−15.2473); listed, CORE-32 | agree, listed |
| Plate | PlateSliderV3 face by the CAD component transform | sim: 11-29 outline + bar, listed; studies on the as-built face | agree, listed |
| **What stops the stow** | slot end caps: rear (−17.7297, 6) R 2.1, front (0.9062, −5.5136) R 2.133; slider end R 2.05, flat 3.0 | `stops.py`, same CAD values, read from `end_caps_B` / `asbuilt_2` and asserted equal | **now agree** (finding 1 of #1 fixed) |
| Front slider orientation | it must turn on its pin to follow a 104° curve in a 4.2 slot (fixed to the carriage it would sit 49° off the tangent and jam) | perpendicular to the radius (stated as its own assumption) | agree |
| Slot play | ±0.05 per pin (4.1 in 4.2), `assumed` | same | agree |
| String at brace / drawn | Preload Line10 x −38.983, z 25.5; Load z 25.389 | same, both reported | agree |

## Findings
None that change the verdict.

## Earlier findings (STOW-01.1)
| # | Then | Now | Reproduce |
|---|---|---|---|
| 1 | Play study pushed the rear pin through its end cap; stowed-height margin, crank 0.996 and midarm 2.49 came from unreachable poses | **Fixed.** Caps are modelled as stops (`stops.py`), and §5–§9, the headline and the requests are corrected. My own route (CAD component transform, pose from the stop, no branch code) gives the same nine stopped poses to 1e-4: tops 22.8846 / 23.0558 / 22.8074 / 22.9790 / 22.8936 / 23.0627 / 23.2278 on the rear-cap cases, as in the doc's §6.2 table. On the 11 × 11 grid: **22.7696 .. 23.2278, 17 of 121 over 23.0**, the worst case at dz +0.05 / dr +0.05 (rear cap, φ 102.184°). That is the doc's 22.770 .. 23.228, 17 / 121. Crank ≥ 1.0397 / 1.0897 matches my #1 values (1.040 / 1.090). Midarm 2.103 / 2.268 matches (2.10 / 2.27). The exceedance is reported with alternatives and nothing is re-sized. SUP logged it for Gabriel's list (tick 14:44 part 4) and closed CAD-1796138811 / CORE-1796138806 / VIS-1796138816 (tick 16:30 part 2). | `C:\PX2work\run\AUD-W.scratch\stop_study.py` (9 cases), `trimD.py` (11 × 11 + trim D) |
| 2 | No test could see a check fail (A1–A4, A7 survived) | **Fixed.** In a scratch copy of HEAD, my own runner (not the builder's `mutate_sim.py`) runs the stow package (28 tests) + `test_golden.py::test_end_to_end_golden_presets`: see table below. Every check's FAIL branch is now reached by an input that must fail (cad_baseline; string r 6.0; plate +0.50; crank 0.99; lever top +0.01). | `python C:\PX2work\run\AUD-W.scratch\my_mutations2.py` → `my_mutations2.json` |

My mutations of `sim.py`, each applied alone in `C:\PX2work\run\AUD-W.scratch\s2` (`git archive` of HEAD), run on the stow package plus `tests/test_golden.py::test_end_to_end_golden_presets` (~4 min each under load):

| Mutation | Result | Tests that fail |
|---|---|---|
| A1 `stow_return_clearance` status always PASS | caught | test_return_clearance_penetration_fails |
| A2 penetration reported positive | caught | test_return_clearance_penetration_fails |
| A3 `stow_top_height` status always PASS | caught | test_cad_baseline_fails_…, test_top_height_switches_at_zmax |
| A4 `stow_crank_margin` status always PASS | caught | test_cad_baseline_fails_…, test_crank_margin_switches_at_limit |
| A5 stowed top only within brace + 20 | caught | 4 tests (both stowed-top tests, cad_baseline, switch) |
| A6 tilt window 2 → 3° | caught | 8 tests |
| A7 `stow_lever_floor` status always PASS | caught | test_lever_floor_switches_at_lever_top |
| B1 (new) penetration sign only when overlap > 1 mm² | caught | test_return_clearance_penetration_fails |
| B2 (new) crank margin taken at the second-last sample | caught | test_crank_margin_closed_form ×2 |
| **B3 (new) return-clearance FAIL threshold 0.0 → −0.1** | **survives** (29 passed) | none → observation O5 |
| B4 (new) top check against zmax + 0.3, zone term dropped | caught | test_top_height_switches_at_zmax |

## Checked and fine
- **C, reproduce.** `python -m docs.stow.stow_check` in a clean `git archive` copy (`s3`, 149 s): `stow_check.json` **byte-identical** to the committed file (`cmp`).
- **Bit-identity.** `hash_presets.py` on all seven presets in the copy: fbb5a445… (asbuilt ×3), 44555fd2… (cad_baseline), afc3867f… (frozen ×3), the same as the report's table. `sim.py`, `schema.py`, `test_sim.py`, presets, snapshots and core are untouched (`git diff --name-status` shows only `A` entries).
- **Tests.** Stow package + `tests/test_golden.py` green on the clean copy (135 s). The new tests are real: each changes one input in memory and checks the FAIL/PASS switch and the value against the independent route. No tolerance is looser than the rounding of the check value (0.006 on values rounded to 0.01).
- **SUP 14:15 line.** `stow_return_clearance` is not redefined and its 2° window stays. The report-only row (0.864 Preload / 0.754 Load z, at the catch, hook lower tip; sim plate 0.882 / 0.771) is in `stow.md` §1 and `stow_check.json`, next to the check. The window-edge statement is in plain words with a seven-preset table and pinned by `test_windowed_minimum_is_window_edge_value` on 3 presets. The row is not a `CheckResult` because `CheckStatus` has no report-only value; that decision is logged (`ops/decisions/VIS.md`, 16:26) with its reason and is reversible. I accept it: a limitless row would read as PASS on the scorecard, and acceptance 7 keeps the outputs bit-identical.
- **Report-only value.** My box-based lip scan (`lips.py`) gives 0.45–0.60 at the catch. Those points are within 1.55 mm of the CAD-09 seat axis (−2.656, 18.669)–(−3.025, 20.727), the 3.0-wide seat slot the string sits in, so they are the intended contact. The builder excludes them by that stated definition. Outside the seat, 0.864 is the minimum, consistent with #1.
- **Trim D (the builder's pick), own route.** The region above z 23.0 / 22.9 at any stopped pose of the 11 × 11 box is 0.172 / 0.297 mm², bounds C x −4.253..−3.578 / −3.412, z 22.907 / 22.778..23.819 / 23.876, as in the JSON. With it removed, the box's worst top is exactly 23.000 / 22.900. The crank margin is unchanged (the poses do not move).
- **Alternatives A–C.** Their logic is consistent with the stop model: the rear cap protects the toggle and the front cap protects the height. A's crank figures (0.979 / 1.029 at the 0.0705 shift) follow from 11.4°/mm and the 1.0397 base. A / B / C were not recomputed independently.
- **Convergence (D).** The sim is unchanged since #1, where I halved the step twice (both directions; no check moves by its margin). The stop study is closed form. My bisection and scan routes for the cap contacts agree with `stops.py` to 1e-3°.
- **F, gaming.** No test, threshold, check, tolerance band or preset changed. The diff is new files only. The doc states that the windowed check's minimum is the window-edge value, so the check is not presented as more than it is.
- **H, provenance.** Play, slider orientation, the midarm zone shape and the seat/non-seat split are labelled `assumed` or as the builder's own definitions. Checks are `simulated`. There is no "validated" in the diff (grep). Commits are all px2-winder@users.noreply.github.com.
- **Acceptance 5 (return).** §7 says nothing simulates the return and that `catch.unstow` is `assumed`. It lists what could make the return differ (play, with the stopped-pose numbers; string tension at the catch; gravity; the catch has no detent).

## Not checked, and why
- Full suite (467 tests, ~32 min under load; 30 python processes on Winder during this audit) not rerun. The diff adds files only; the stow package and `test_golden` were rerun on a clean copy.
- The builder's M1, M4 and M8–M13 runs on the new file were not rerun; I ran my own 11 mutations instead.
- Alternatives A, B and C were not recomputed independently, only D, the pick.
- No force model: which wall each pin bears on at the stop is still `assumed`/qualitative (builder and me). So the exceedance's likelihood in service (upright with the midarm push gives 22.894, inside) is not quantified.
- y direction: carriage roll between the plates, and differences between the four body plates' caps beyond `asbuilt_2`'s statement that they are identical.
- SolidWorks not opened (VIS task, no lock); everything is from committed snapshots and the CAD-09 raw exports.

## Observations (do not change the verdict)
- **O1. Trim D thins the hook's upper jaw more than "0.328 mm deep" suggests.** Measured vertically in C on the as-built face, the jaw above z 21.5 goes, for the top ≤ 22.9 version, from **0.948 → 0.395 mm at x −4.1**, **1.344 → 0.874 at x −3.9** and 1.598 → 1.405 at x −3.6 (top ≤ 23.0: 0.948 → 0.565, 1.344 → 1.043). That lip is already under the 2.0 mm 7075 investigation trigger (Audit standard E). The builder says plainly that jaw strength after D is not checked, and the CAD-15 line carries it. Gabriel and CAD should see these section numbers before picking D over a detent or a force model. (`trimD_dbg.py`, last block.)
- **O2. The sim's `stow_top_height` stays a nominal-pose check.** On the scorecard it reads PASS 22.80 (margin 0.20). With the design's own slider clearance the stopped carriage reaches 23.228 (17 / 121 grid points over the rule). The task forbids changing the check, and the gap is documented (§1 "does not model", §6) and escalated (SUP 14:44). When the aggregation gate opens, VIS-08's badge or the scorecard note should say that this PASS has no play and no stops, until the next stow sim version takes `stops.py` as an input.
- O3. Carried from #1: `_curvature_min_radius` returns None at ≥ 1440 steps (output only), listed by the builder. The `stow_zone_clear` term of `stow_top_height` has no test, also listed. With `overshoot_zone_mm` 400 it differs from `stowed_top <= zmax` only for a vertex exactly on 23.0.
- **O5. `stow_return_clearance` has no switch-at-limit test.** The other three checks do (±0.01 around the limit). The only FAIL test for this check penetrates by more than 0.5 mm (string r 6.0). A threshold relaxed from `> 0.0` to `> -0.1` survives every stow test (B3 above). With the sim's −√(overlap area) measure, that would let a real overlap up to about 0.027 mm deep pass. Today's value is 3.6 mm and any edit to the literal shows in the diff review (F), so the verdict does not change. The next stow task should add a ±small-penetration pair (e.g. string radius tuned for −0.02 / +0.02).
- O4. Carried from #1, for CAD: the `midplate_slot_loops` spline through the merged front slot.
