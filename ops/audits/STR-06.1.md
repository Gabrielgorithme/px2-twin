# Audit STR-06 #1 — PASS
Branch `task/STR-06`, commit 63f8eb9e658b (base 2e7d1927d431), 2026-12-01, AUD-W2 on WINDER.
Commit identity: all 3 commits author and committer px2-winder@users.noreply.github.com.

## What it has to do (A.1, my words)
Each limb is a fibreglass strip bent through its 5 mm thickness. The twin has to use the second moment I (and the area A, for the membrane strain) of the section Gabriel will actually cut. That section is a 25 × 5 pultruded stadium strip with one edge sawn off at 20 mm. It needs:
- I for that section, proven two independent ways;
- the frozen build (force at the nut, stored energy, strain) at E 30/35/40 for the three candidate sections, with every case over 517 N or 600 N listed and no limit moved;
- the three old modes left bit-identical;
- the brace-tension checks relabelled `simulated`.

Forces scale with E·I. Positions and bending strain do not.

## Assumptions: mine vs the builder's
| Item | Mine (source) | Builder | Agree |
|---|---|---|---|
| Stock section | 25 × 5 stadium, 20 flat + R2.5 ends, A 119.6, I 239.0 (HANDOFF.md §1 l.103) | same | yes |
| Rip | "rip to 20 mm" (HANDOFF §3, l.168); which edge(s) is not stated | brackets it: one edge / both edges / scaled_25mm | yes, labelled `assumed` |
| I one-edge 20 × 5 | 197.6315 mm⁴, A 97.317 mm² (my own column integration across the width) | 197.6315 / 97.32 | yes |
| I 20 × 6 | 337.8086 (R3 ends assumed) | 337.8086; §6.1 corrected from 346.81 | yes |
| 30 mm strip, w 21…30 | 208.05 / 223.67 / 249.71 / 275.76 / 280.86 / 288.73 / 290.62 / 291.10 | §9.4: same to ±0.01 (rounding) | yes |
| Bending axis | mid-thickness. The section is symmetric about it, so it is a principal axis and the extreme fibre sits at t/2 | same | yes |
| +Y cam | LeftCam side (HANDOFF l.52). Load-pose axle at y +47.3; −158.9° points rearward and inward | O3 text | yes |
| Limits | 517 / 600 N, 1.0 % (North Star §4) | unchanged | yes |
| E | 30–40 GPa, `assumed` | same | yes |

## Findings
None that change the verdict.

## Checked and fine
| Check | Result | Reproduce (scratch = C:\PX2work\run\AUD-W2.scratch, `git archive` exports of HEAD in `new/` and of the base in `old/`) |
|---|---|---|
| Tests (draw_force + tests/test_sections.py) | 34 passed, exit 0 | `cd new; python -m pytest -rA px2_twin/sims/draw_force tests/test_sections.py` |
| Tests (string_opt, imports `_compute_I`) | 19 passed, exit 0 | `python -m pytest -rA px2_twin/sims/string_opt` |
| Section I/A independent of the builder's integration | matches to 1e-9 (my integration runs across the width; theirs runs over the thickness) | `python -I aud/sec94.py` |
| §9 regenerated | `sections_metrics.json` **byte-identical** to the committed file; 4345 leaves, 0 differ | `cd new; python -m px2_twin.sims.string_opt.sections_baseline --workers 3 --out ../rerun_sections`, then `cmp` |
| "Solved, not scaled" consistent with physics | every hook force / scaled_25mm ÷ I-ratio − 1 within 1e-12; latched −183.135, rear stop −185.44 and hx −186.32 identical in all modes | `python -I aud/cmp.py new/docs/strings/sections_metrics.json rerun_sections/sections_metrics.json` |
| Over-limit list | 144 force rows, 86 over (24/27/35); 86 rows in §9.3; limits in JSON {517, 600, 1.0} | the count snippet over `limit_table` |
| Bit-identity, old modes | old vs new code: 36 cases, 72 differing leaves, exactly 2 per case, both `validation_level 'assumed' -> 'simulated'` on checks[1] and checks[2] | `bit_identity dump` run in `old/` and in `new/`, then `compare` → `bi_cmp.txt` |
| O8 | `baseline_metrics.json` and `baseline_curve_E35.csv` byte-identical on rerun | `python -m px2_twin.sims.string_opt.baseline --handoff <OneDrive>/Handoff_2026-11-29 --out ../rerun_baseline`, then `cmp` |
| D, convergence (ripped_one_edge, E 35 and 40; draw step ÷1/2/4, RK4 ×1/2/4, polyline step ÷1/2/4) | peak 534.3742 → 534.3741 → 534.3741 N; U 20.42605 → 20.42607 J; strain 1.00039 % fixed; E 40 610.7133 → 610.7132 N | `cd new; PYTHONPATH=. python aud/conv.py` |
| Label test pins the change (SUP 07:15) | restoring `validation_level=ls.E_provenance` on the two brace checks (sim.py l.756, l.769) fails `test_brace_tension_checks_are_simulated_whatever_E_provenance` with `'assumed' == 'simulated'` | the `mut/` copy, `python -m pytest px2_twin/sims/draw_force/test_sections_ripped.py -k simulated` |
| F, gaming | no existing test, threshold, limit or check definition changed; one new test file only | `git diff 2e7d1927d431 HEAD --stat` |
| O1, O3–O6 | arithmetic reproduces: 614.9/191.4 mm²/35 GPa = 0.0092 %; 1.0269 × 1.0206 ≈ the 4.9 % cable gap; O3 side confirmed from HANDOFF | by hand from baseline.md §2/§6 |
| SUP 03:00 | `_compute_I` = `core.sections.limb_second_moment`; core module (c089a9d) is an ancestor of HEAD; request CORE-1796104925 filed and taken up by SUP (BOARD l.592, l.1786) | `grep -n 1796104925 ops/BOARD.json` (main) |
| SUP 06:55 | request CORE-1796104919 (check→item map) is in `requests/done`; parked note STR-06-label exists | `ls ops/requests/done ops/parked` (main) |
| Provenance | every value `simulated`; E, section and hook y `assumed`; nothing called validated | §9 header, JSON header |

## Observations (do not change the verdict)
1. **The report does not show the mutation that SUP 07:15 asked for.** The report was committed at 07:50, after that line, and still calls the CORE-03 conflict "parked". The substance holds: I ran the mutation above and the test fails as required. The next report touching this should cite the mutation.
2. **Out of scope, BAL lane, predates STR-06:** `px2_twin/sims/shot_energy/masses.py:_limb_area_mm2` has no `ripped_one_edge` branch. That mode falls through to the scaled_25mm rule: 95.71 mm² instead of 97.32 (−1.6 % limb mass). The builder's hand-off line sends per-section shot energies to BAL, so BAL should add the branch or call a shared area function. Suggest a request to BAL. Reproduce: `grep -n section_mode px2_twin/sims/shot_energy/masses.py`.
3. **3D (G):** the one-edge section's centroid sits 0.26 mm off the 20 mm overall centre, toward the sawn edge (9.74 mm from it). The bending axis is still principal and I is unaffected. A load-line offset this small gives negligible torsion. Recorded for the 3D twin. Hand calculation: (87.5·8.75 + 9.817·18.561)/97.317.
4. Assumptions the builder already lists:
   - edge radius = t/2, also for 6 mm stock;
   - no edge break or fibre damage modelled on the sawn edge;
   - §8 and `positions_metrics.json` not regenerated for the 0.009 mm latched-x shift from TRIG-01.
5. `test_ripped_I_and_A_against_integration` emits a scipy IntegrationWarning on the first-moment quad. The integrand is odd and the result is ~0. The test asserts |q| < 1e-10, so this is harmless.

## Not checked, and why
- **Full suite** (`python -m pytest -q` at the repo root): not run. The builder reports 290 passed in 36 min. Winder is shared (SUP 01:50, one pytest at a time). No test outside draw_force references the two relabelled checks (grep), and the packages that import the changed code pass.
- **CORE-03's `tests/test_calibration.py`** against this branch: it is on an unmerged branch and is CORE's to reconcile (SUP 07:15).
- **CAD:** no SolidWorks on Winder. The section comes from the HANDOFF, not from a fresh export of `25mm Limb.SLDPRT`. The 30 mm strip's edge radius is not in any CAD file I read.
- **Stress or strain on the sawn edge**, and the cutting tolerance of the rip (±0.1 mm width gives ±0.6 % I): not in the task's scope.
