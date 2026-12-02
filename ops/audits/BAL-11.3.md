# Audit BAL-11 #3 — PASS

Branch `task/BAL-11`, commit d6f61bd4 (task base 58d40831; the rework audited here is d5f3fd37..d6f61bd4 after the merge of main at 3c2efeac), audited 2026-12-02 on WINDER by AUD-W. Commit identity: all 17 commits in `58d40831..d6f61bd4` are px2-winder@users.noreply.github.com, as both author and committer.

This is a round-3 audit. Following the protocol, I verified the fix of audit #2's finding and checked the rework diff for regressions. I did not re-audit sections that audits #1 and #2 already passed.

Scratch: `C:\PX2work\run\AUD-W.scratch\bal11r3\`.
- `study.txt` / `study.json`: the regenerated study.
- `losses_instr.py`: a copy of the branch's `losses.py` with one added line, a trace of (t, s, ṡ, β, β̇, T, contact) every 100 µs, inserted by `patch.py`. The dynamics are untouched: speeds, peaks and counts equal the study's to the last digit.
- `trace.py`: runs the study's nominal ring-downs with the trace and compares the table's δ with draw_force's exact `_primary_wrap` at every traced state.
- `dtcount.py`: ring-down count at finer time steps.

Interpreter: `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.

## What it has to do (A.1, my words)

At sear release the two limb pairs unload through the cams into the primary string, which pushes a 154, 250 or 400 gr bolt down the rail. BAL-02 and BAL-03 share one β-coordinate bow model and give η ≈ 0.87 at 154 gr. BAL-06's evidence puts the mid at 0.54.

This task adds four terms and says how much of the gap each one closes:
- limb modes;
- distributed string mass;
- pin friction;
- hysteresis.

It must also hand BAL-04 / STR-07 the per-shot limb strain after departure: the peak reversed strain and the number of reversals above half of it.

Audit #2 found that the per-shot ring-down ran on a stretch table that was linearly extrapolated wherever the post-departure string re-drew the bow. So the round-3 question is narrow:
- Does the ring-down now run on exact geometry?
- Does the guard catch extrapolated geometry?
- Are the per-shot figures and the way the count is closed sound?
- Did the rework change anything it should not have?

## Assumptions: mine vs the builder's

The inputs are unchanged since submission 1. Audit #1 checked them line by line against BAL-01, BAL-06 and draw_force, and audit #2 re-checked them. The one assumption the rework touched is the string geometry forward of brace.

| item | primary source | builder (submission 3) | agree? |
|---|---|---|---|
| String geometry forward of brace | draw_force `_primary_wrap`, exact | `build_wrap_table(s_min=-150, band=None, keep_mask=True)`: wrap computed at every grid point. 2116 no-tangent cells are filled and masked, 0 are skipped. | **yes.** Along every traced state after 6 ms, the table's taut length matches `_primary_wrap` within **2.3 µm** at 154 / 250 / 400 gr and in dry fire. That is 843–986 states per bolt run; no state lacks a tangent. |
| Bow pose past brace (β < 0) | BAL-03's linear extrapolation of axle and φ | same | pre-existing. Bolt runs go to β −0.5 to −1.5 mm, dry fire to −3.8 mm. This is stated in doc §7 and was noted in audit #1. |
| Everything else (masses, EI, L 182 mm, pin r 3 / μ 0.15, hysteresis, EA, frame B) | as audits #1 and #2 | unchanged | yes |

## Earlier findings

| audit / # | status | evidence |
|---|---|---|
| #2 F1: the ring-down ran on extrapolated geometry | **Fixed** | See the three rows below. |
| – table | **Fixed** | The table is now computed everywhere forward of brace. Truth check along the runs: worst taut-length error −2.1 / −2.1 / −2.3 / 0.0 µm at 154 / 250 / 400 gr / dry fire. Command: `python trace.py -150 154 250 400 0` in my scratch. |
| – guard | **Fixed** | The guard checks all four corners of the state's (β, s) cell against the mask every 10 µs. At 60 m/s the nock moves 0.6 mm in 10 µs, against a 1 mm grid near brace. Past BAL-03's end the run stops on an uncomputed cell. No bolt run trips it. The dry fire trips it at 14.36 ms, at (s −51.1 mm, β 68.9 mm), as reported. |
| – test | **Fixed** | `test_ringdown_on_the_extended_table` now asserts `extrapolated_t_ms is None` on the masked table. Its speed reference changed to the same Hermite string grid, which compares like with like and weakens nothing. The new `test_ringdown_stops_on_extrapolated_geometry` fails if the guard is removed, because it asserts the flag on the old banded table. |
| – "say how the count closes" | **Fixed** | All bolt runs ring down by the stated criterion, with residual ≤ 0.9 mJ. `last_above_half_ms` and `tail10ms_reversed_pct` are reported: the tail is 0.016 / 0.016 / 0.000 %, under 1/5 of the peak. |
| – the residual creep (obs. 2) | **Fixed** | The cause is correctly identified: the derivative of the string grid was not the derivative of its interpolant. I checked the cubic Hermite value and derivative (`_Grid.at`) by hand, h00…h11 and their x-derivatives, and they are correct. The run to BAL-03's end is untouched (`seg_hermite` defaults off). |
| #2 obs. 1: re-draw in dry fire | Addressed | Doc §7 states β 69 mm, the nock 51 mm forward, and leaves the CAD obstruction open. |
| #2 obs. 3: no-tangent fill cells | Addressed | They are masked, and only the dry fire reaches them. |
| #1 F2–F4, observations | Still fixed | Study §1–4 and §6–8 are byte-identical to the second submission's study (`_archive/losses_study_frozen_2026_11_29.audit2.txt`), apart from the timing line. |

## Findings

None that meet the rework bar.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| – | – | – | – |

## Checked and fine

- **Reproduction (C).** `python -m px2_twin.sims.shot_dynamics.losses_study <scratch>\study.txt --workers 4` regenerates `docs/ballistics/losses_study_frozen_2026_11_29.txt` byte for byte, except the timing line (918 s against 861 s).
- **Per-shot figures** (my traced reruns equal the study's):

  | case | peak reversed | count | run end |
  |---|---|---|---|
  | 154 gr | 0.0980 % | 49 | rung down 103.9 ms |
  | 250 gr | 0.0836 % | 34 | rung down 104.7 ms |
  | 400 gr | 0.0332 % | 36 | rung down 90.3 ms |
  | dry fire | 0.3080 % | 26 | stopped at 14.4 ms on an extrapolated cell |

  The audit-2 band-free reruns, made without the string-grid fix, gave peaks of 0.0967 / 0.0863 / 0.0332 %. The new peaks are within 3 % of them, which is an independent confirmation.
- **Departure speed is unaffected by the ring-down settings.** At 154 gr the Hermite grid moves v by −0.0028 m/s (57.7347 against 57.7375), as the report states. The headline runs keep the default grid.
- **dt refinement past the builder's, to check the count.** The peak holds and the count scatters inside the stated band; it does not diverge:

  | case | dt (µs) | peak reversed | count |
  |---|---|---|---|
  | 154 gr | 0.5 / 0.25 / 0.125 (builder) | 0.0980 / 0.0976 / 0.0976 % | 49 / 55 / 66 |
  | 154 gr | **0.0625** (mine) | **0.0976 %** | **61** (rung down 115.6 ms, residual 0.29 mJ) |
  | 250 gr (row not refined by the builder) | 0.5 / 0.25 / 0.125 (mine) | 0.0836 / 0.0827 / 0.0828 % | 34 / 30 / 30 |

  Commands: `python dtcount.py 154 0.0625` and `python dtcount.py 250 0.25 0.125`.
- **Rule as written (B), acceptance line 4.** The request asks for the peak and count "per shot". The bolt runs are now per shot, on exact geometry, rung down. The dry fire is honestly labelled an indication: the peak is usable and the count is a lower bound, for a stated physical reason, the re-draw into no-tangent geometry.
- **Gaming (F).** Relative to main, the branch touches only its own files and `model.py`. The two `model.py` keywords (`s_min` −25, `keep_mask` False) leave the default table identical. No threshold, tolerance or check is changed. The residual guard is still BAL-03's 0.1 % of E. The test changes add assertions and do not relax any.
- **Line endings.** `losses.py` and the two archived docs were converted CRLF → LF. `git diff --ignore-cr-at-eol 3c2efeac HEAD` shows 113 real lines across the four code files, all reviewed above.
- **Tests.** `python -m pytest -q -p no:cacheprovider px2_twin/sims/shot_dynamics/ tests/test_drift.py tests/test_line_endings.py`: exit 0, all passed (150 tests).
- **Provenance (H).** `simulated` / `assumed` throughout. "Validated" appears only in negation.

## Out of scope (observations; do not change the verdict)

1. **The 154 gr count is scattered, not bounded.** Across 10 runs it ranges 40–75 (modes, elements, segments, dt; my dt 0.0625 µs gives 61). "Use 75, the top of the band" is the maximum of that sample, not a proven bound. A nonsmooth ring-down near a fixed half-peak threshold behaves this way. For STR-07 it does not matter: the ringing amplitude is 0.11 % against STR-05's 0.78 % at R = −1 and 1e5 cycles, so even several times 75 cycles per shot leave the life set by the 0 → 1 % draw cycle. STR-07 should still read 75 as "about 75", not as a ceiling.
2. **The guard and the bicubic spline.** The guard checks the corners of the state's own cell. `RectBivariateSpline` takes support from the neighbouring cells, so a state in a computed cell that borders a filled cell still feels the fill slightly. Only the dry fire comes near the 2116 filled cells, and it stops there. No effect on the bolt runs.
3. **The 400 gr strain row and the 250 gr row** are still unrefined over modes and segments; I refined 250 gr over dt only (above). With the peak at 0.033–0.084 %, neither matters for fatigue.
4. **The dry-fire ringing** depends on what in the CAD stops the string forward of brace, and on BAL-03's extrapolated poses to β −3.8 mm. Both are stated as open in the doc and the report, and handed to CAD / BAL.
5. **Unchanged from audit #1:** the 6.07 J unexplained gap at 154 gr, the static strain under-read of −6 %, and the 182 vs 212 mm free length (upstream). All are stated in the doc.

## Not checked, and why

- **Full suite.** Not run: per the auditor protocol, the single full suite runs in `merge-audited` on MSI. I ran the package tests plus `test_drift.py` and `test_line_endings.py`. The builder did not run it either; the second submission's full run (528 passed at cb436bca) predates this rework and the merge of main.
- **Modes, elements and segment refinement of the 250 / 400 gr ring-downs.** Not done; only dt at 250 gr. See observation 3.
- **CAD obstruction forward of brace** (rail front, cams) for the dry-fire re-draw. Not opened: this is not a CAD task.
- **Untouched sections** (efficiency gap, chronograph, no-push string, 400 gr modal peaks). Not re-audited, per the round-2+ rule. I confirmed only that their study output is byte-identical.
- **Whether the bicubic spline's neighbour support near filled cells moves the dry-fire peak.** Not quantified (observation 2). The peak comes in the first 5 ms, far from those cells.
- **No measurement exists**, so nothing here can be called validated.
