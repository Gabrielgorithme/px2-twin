# Audit STR-13 #2 — PASS
Branch `task/STR-13`, commit `33e0213c` (base `273d20f5`; first audit at `d197a34b`), 2026-12-02, auditor AUD-W2 on WINDER.
Round 2: I checked that findings F1–F5 of `ops/audits/STR-13.1.md` are fixed and that the rework introduced no regressions. 20 commits, author and committer `px2-winder` only. `git diff --diff-filter=MDR --name-status 273d20f51613 HEAD` is empty. Nothing outside `px2_twin/sims/string_opt/`, `docs/strings/` and `ops/reports/` is touched. The test file only gains `test_brace_floor` and `test_root_moment_uses_the_distance_and_the_full_moment`; no assertion is weakened. No threshold, check or tolerance is changed.

Scripts and outputs are in `C:\PX2work\run\AUD-W2.scratch\STR-13\` (`scan2.py`, `scan3.py`, `scan2.json`, `scan3.json`, `repro.py`, `head_flag.py`). Run them from the clone root with `PYTHONPATH=C:/PX2work/wt/AUD-W2` (add `;C:/PX2work/run/AUD-W2.scratch/STR-13` for scan3). All numbers are `simulated`: draw_force on the mesh track, E 35 `assumed`, 30 mm full-width strip, `scaled_25mm` section `assumed`.

## What it has to do (A.1, my words)
Unchanged from audit #1. Within CAD-10 r4's post regions (knob slot, new ear, OutPlateV2 bracket, between-limbs bracket), find for each carrier the anchor, string lengths and limb width that store the most energy. Each build must catch, keep brace tension that survives the string-length tolerance, keep the primary on the real R6 groove (to 132.079°), and keep the post clear of the cam and the primary string. Two rules apply. P1 is acceptance line 3: 517 N, ≤ 1.0 %. P2 is Gabriel's 2026-12-01 build rule: ≤ 0.77 %, ≤ 600 N, full-width 25 or 30 mm strip. Report against 11 J at the bolt and 41 J stored.

## Assumptions: mine vs the builder's
Same as audit #1, plus the following.

| Item | Primary source | Builder | Note |
|---|---|---|---|
| Brace tension margin | needed so a build survives the cable-length tolerance (audit #1 F2) | 5 N floor at E 35, own width (`assumed`, a pick rule); window solved at −0.5…+1.0 mm cable and ±0.25 mm primary | ok, stated as a pick rule, not a twin rule |
| Primary string footprint for the "head under the primary" flag | CAD-10 `docs/cad/anchor_envelope.md` l.107: primary string **Ø3.0**, z 23.89–26.89 | post centre to string **centreline** < flange R 7.5 | see finding 1 |
| Riser front edge (between-limbs root) | envelope `riser_outline`: (−235.64, 0.20)–(−235.64, 6.07), then a chamfer | same | ok |

## Prior findings
| # | Status | Evidence |
|---|---|---|
| F1 global search | **Fixed.** `buildable_global.py` runs a coarse pass (15 mm grid, 5 cable lengths, both strain lines, 760 roots), then 2 seeded searches per carrier and family, refined until the best moves < 0.1 J. My own scan used a grid **offset 7.5 mm** from theirs, with cable lengths in between theirs (ref −1/+5/+11/+17), on both caps: 672 roots over body and between. **No point beats any pick.** P2 30 mm: between 15.74 J at B(−112.5, 82.5), 8.8 N (pick 15.89); body 15.21 J (pick 15.41). P2 25 mm: 13.12 / 12.67 J (picks 13.18 / 12.80). P1 30 mm: 23.90 / 23.90 J (picks 24.82 body, 24.65 between). P1 25 mm: 20.12 / 18.94 J (picks 22.22 / 21.77). The auditor-1 point B(−120, 75) is reproduced as the seed of the between P2 search. | `scan2.py scan2.json`, then `scan3.py` for the 112 roots cut off by the time limit; summary one-liner in this audit's session (best per family and carrier from scan2.json + scan3.json) |
| F2 string-length tolerance | **Fixed.** I reproduced the between P2 pick B(−120, ±78.125), dLp 36.347, Ls 83.934 exactly: 15.8883 J, 531.53 N, 0.7696 %, 5.10 N at brace, wrap 153.3°. At cable −0.25 mm: 16.08 J, 0.7735 %, 5.55 N. At +0.25 mm: 15.70 J, 0.7658 %, 4.65 N. At +1.0 mm: 15.13 J, 0.7541 %, 3.30 N. It stays tensioned over the whole window and goes over 0.77 % only on the short side. The report says so ("cut the cable long"). The body P2 tol_rows show the same pattern. | `python repro.py` (≈ 1 min) |
| F3 root moment | **Fixed.** Arm = distance to the farthest root point. Mz = rx·Fy − ry·Fx over every pose and root point, plus the bound \|F\|max·\|r\|max. Between P2: bound 54.78 N·m = 393 N × 139.4 mm. A test checks the arm and the full moment. | `pytest px2_twin/sims/string_opt/test_buildable.py -k root_moment` |
| F4 BAL-08 | **Fixed.** buildable.md header and the report's Assumptions say 0.65 stands in for 154/250/~400 gr because BAL-08 is parked. | `grep -n BAL-08 docs/strings/buildable.md` |
| F5 label `cad` | **Fixed.** No `` `cad` `` label is left. | `grep -n '\`cad\`' docs/strings/buildable*.md ops/reports/STR-13.md` (empty) |

## Findings (new in this round)
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The "post head under the primary" flag (SUP 17:25) ignores the string's own width.** `buildable_report.py:125-135` flags a row only if the post centre is less than R 7.5 from the primary string **centreline**. CAD-10 gives the primary as Ø3.0 (z 23.89–26.89). By the builder's own upper-bound head radius of 7.5, the head is under the string whenever the centre is less than 9.0 mm from the centreline. The P1 30 mm body pick B(−126.6, ±29.7) (24.82 J, the P1 headline) is 7.68 mm from the centreline, so the string passes 1.32 mm over the head footprint, 0.21 mm above a head like today's (0.71 mm above the flange top). Report §2 and acceptance line 15 say "0.2 mm more than the flange radius … none flagged", which is false. No other row is affected; the nearest is B(−115, 45) P2 at 9.87 mm. **This does not change the verdict.** No P2 row, nothing in the CAD handover (B(−120, ±78.1), B(−143.8, ±45.0)) and no 0.77 % number is touched. Under Gabriel's 0.77 % rule the P1 rows are reference figures, not builds. **Required before STR-03 takes any P1 anchor:** the flag threshold becomes flange R + 1.5 mm (string radius from CAD-10), and the P1 30 mm row either carries the flag or is replaced by the best unflagged row (24.71 J at B(−119.4, 39.4) or 24.65 J at B(−115, 45), 16.4 mm). | 7.68 mm vs 9.0 mm | `python C:\PX2work\run\AUD-W2.scratch\STR-13\head_flag.py C:\PX2work\wt\AUD-W2` |

## Checked and fine
- **Process.** `python -m pytest -q px2_twin/sims/string_opt/test_buildable.py tests/test_drift.py tests/test_line_endings.py`: 139 passed. No sim, core, preset or STR-02 map file is changed, so preset results are bit-identical by construction.
- **Arithmetic of the headline numbers.** 11/0.65 = 16.92 J. 41 − 24.82 = 16.18 J and 41 − 15.89 = 25.11 J. 531.5 × 40/35 = 607.5 N at E 40. These match the report.
- **607 N at E 40** on the between P2 pick is stated plainly, with the body-plate alternative (515 N at E 40) and the 600 N width at E 40 (29.63 mm, 15.69 J). Rear-stop 667 N is flagged to the hook lane.
- **Convergence of the searches.** The global_results.json refine levels moved 0.000–0.056 J at the 0.3125 mm step (all < 0.1 J). The P1 body pick came from the second seed, which moved 18.6 mm, so the two-seed rule earned its place.
- **Top views.** I opened `buildable_between.png` and `buildable_body.png`. Regions, roots, picks, flange circles, cables, limbs and the axle path are drawn as stated. Between the limbs, the pick sits over the limb in plan. That is correct: the post is in the z gap 16.8–30 and the limbs bend in-plane.

## Outside the task's scope (do not change the verdict)
- The body region's upper strip (y ≈ 95–130, x −265…−105) and the forward block (x −50…+10) carry no green roots. The coarse pass skips anchors where `ref_cable_length` has no wrap solution, so the upper strip has no grid points at all. The between-limbs points at similar y are all slack or invalid, so a basin there is unlikely, but nothing was solved there.
- The P1 between and body picks need 134–136 N at the grip, over Gabriel's 120 N cap. This is reported.
- The bracket moment is in-plane only. A body bracket seated at z 9–14 adds an out-of-plane arm of 7–12 mm to the groove at z 21.18. Whoever sizes the bracket (STR-03) should include it.
- The solver-step convergence (`buildable_convergence.json`) was run on the first audit's picks, not on the new ones. Same solver and settings; the first audit found 0.0007 J. The builder says so.

## Not checked, and why
- **Full test suite.** Not run, per the auditor protocol: it runs once in `merge-audited` on MSI.
- **The between-limbs bracket route** under the primary (z 16.8–30) and its interference with the lever swing: no bracket is drawn. This is open in the report for STR-03 and CAD.
- **CAD-10's cable-path tool chain** against static parts for the new picks: not run. The z band argument from audit #1 still holds.
- **Rear-stop forces:** not rederived. I took STR-09's merged method as given.
- **Slot and ear top views** not opened. Those carriers have no valid P2 build, and that conclusion is unchanged from audit #1.
- **Coverage of my independent scan:** a 15 mm grid offset by 7.5 mm. Together with the builder's grid this gives an effective 7.5 mm diagonal coverage, still no finer than that. Brace tension uses each root's min Tp scaled to its width, as the builder's evaluate does.
