# Audit STR-13 #1 — REWORK
Branch `task/STR-13`, commit `d197a34b` (base `8678ca4b`), 2026-12-01, auditor AUD-W on WINDER.
12 commits, author and committer `px2-winder@users.noreply.github.com` only. Every file is added; nothing existing is modified or deleted (`git diff --diff-filter=MDR --name-status 8678ca4b2e2b HEAD` is empty). No test, threshold or check definition is touched.

Scripts and outputs: `C:\PX2work\run\AUD-W.scratch\STR-13\` (`sens.py`, `scan.py`, `scan_report.py`, `verify.py`, `scan077.json`). Each one runs from the clone root with `PYTHONPATH=<clone>` and `PY=C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. All numbers are `simulated` (draw_force, mesh primary track, E 35 `assumed`, 30 mm full-width strip, scaled_25mm section `assumed`) unless marked.

## What it has to do (A.1, my words)
Each cam's secondary cable ends on a post. The post position, the primary and cable lengths and the limb width set the draw curve. Within the places a post can physically stand (CAD-10 r4: today's knob slot, a new Tensioner ear, a bracket on the OutPlateV2 face, a bracket between the limbs), the task is to find the build that stores the most energy. That build must catch (brace behind x −38.01), have tension at brace, keep the primary on the R6 groove the part really has (to 132.079°), and keep the post outside the cam's reach. Two rule sets apply. P1 is the acceptance rule: 517 N at the nut, ≤ 1.0 %, width ≤ 25 or ≤ 30 mm. P2 is Gabriel's 2026-12-01 build rule: ≤ 0.77 %, ≤ 600 N, full-width 25/30 mm strip. The result goes to Gabriel as "the best numbers" if 11 J at the bolt is not reached, and to STR-03 and CAD as the anchors to build.

## Assumptions: mine vs the builder's
| Item | From the primary source | Builder | Note |
|---|---|---|---|
| Post regions | `2026-12-01_anchor_envelope.json` r4, `post_centre_region_with_pose_margin`, +Y ∩ mirrored −Y | same | ok |
| Flange R 7.5, keep-out R 8.0, pose margin 3.0, groove z 21.18 (new) / 20.00 (slot), R6 end 132.079° | envelope, `cam_grooves_hooks.json` | read from the files, tested | ok |
| STR-02 keep-out 42.565 mm per solve | `sweep.keep_out_mm()` | applied per solve | ok |
| Strain: larger of bending and bending + membrane | task | bend + membrane upper bound | ok |
| Moved z centres for w > 25 | task line 4 | planar solve has no z input (checked: no z in `draw_force/sim.py`) | ok |
| Brace tension | a build must stay tensioned at brace over its string-length tolerance | "> 0 is the only rule" | see F2 |
| Bolt energy floor | "11 J at the bolt at 0.77 % (bolt masses of BAL-08)" | 0.65 × stored; BAL-08 not mentioned | see F4. BAL-08 is parked |
| Hand-force limit | task: 100 N target; Gabriel 2026-12-01: up to 120 N | 100 N only | observation |
| Root of a between-limbs bracket | riser front edge x −235.64, y 0.2–7.0 (riser outline in the envelope) | arm = x distance only | see F3 |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The P2 search is local and missed a better pick. §2, Table 4 and Table 5 say false things.** The between/P2 compass search ran 1.0 min and moved once from its seed. It sits on the ridge where the 0.77 % line meets the slack edge, where coordinate moves only find slack. My coarse scan (15 mm grid over both regions, 4 cable lengths each, 304 roots) finds **B(−120, ±75), dLp 29.542, Ls 90.934: 15.663 J, 503 N at E 35, 0.7692 %, brace tension 6.9 N, wrap at brace 163.8°.** It is in the between region (18.1 mm from its edge), post-to-axle 55.9 mm, catch margin 1.66 mm, hand 95.9 N as-built. Its energy equals the headline 15.661 J at B(−140, ±60), which has 0.5 N at brace. This contradicts: "on every anchor the 0.77 % line runs into the slack edge … optima sit 0.5 to 1.4 N above slack" (§2); "With 17 N of brace tension the best is 14.68 J" (§1); Table 4 (between: 5 N → 14.68 J, actual ≥ 15.66 J; 10 N → 14.68 J, actual ≥ 15.08 J at B(−120, 60); 15 N → actual ≥ 14.79 J at B(−120, 45); body: 10 N → "none", actual ≥ 14.96 J at B(−135, 30)); the probe claim "between the limbs above y 75 … slack at every probed length"; and Table 5's "lowest strain without slack 0.743 %" (B(−120, 75) holds 5.2 N at 0.754 %). The pick handed to CAD (§ For the next lane: "a bracket for B(−140, ±60)") is the slack-edge one. The 11 J conclusion is not changed (best stays ≈ 15.66 J). The anchor to build and every brace-floor figure are. Needed: a coarse global pass per carrier and family before the local refinement (P1 too, see "Not checked"), and the tables regenerated. | 15.663 J / 6.9 N vs 15.661 J / 0.5 N | `PY scratch\STR-13\scan.py scratch\STR-13\scan077.json 0.77` (≈ 14 min, 4 workers), then `python scratch\STR-13\scan_report.py scratch\STR-13\scan077.json`; full detail of the point: `PY scratch\STR-13\verify.py scratch\STR-13\scan077.json` |
| F2 | **The headline P2 builds have no string-length tolerance.** They are tuned to two limits that act in opposite directions. At B(−140, ±60): a cable 0.1 mm shorter gives 0.7700 %; 0.25 mm shorter gives 0.7724 % (over the cap); 0.25 mm longer is slack (−0.02 N); 0.5 mm longer is −0.35 N. At B(−148.1, ±48.1): 0.25 mm shorter gives 0.7730 %; 0.5 mm longer is slack. A build that is over the cap one way and slack the other at ±0.25 mm cannot be made (audit standard F: tuned to the limit, ask for margin). The builder says in §1 that it is "not a build to make" but still bolds it as the best build. §9 ("what each carrier buys") and the CAD handover use it. By contrast, B(−120, ±75) keeps 5.2–7.4 N over −0.25…+1.0 mm of cable. Needed: each P2 pick carries a stated brace-tension floor or cable-length tolerance window (state which and why), and Tables 1, 4 and §9 use picks that meet it. | see left | `PY scratch\STR-13\sens.py scratch\STR-13\sens.json` (≈ 30 s) |
| F3 | **The between-limbs root moment is labelled "upper bound" but is not one.** `buildable_report.root_moment` uses the x distance to the riser front edge as the arm. The edge is at y 0.2–7.0 (envelope `riser_outline`) and the posts are at y 45–60. `M_bend_inplane` also drops the r_y·F_x term. between/P2: 34.77 N·m reported; |F|·|r| to the edge is 39.75–41.01 N·m. between/P1_w25: 44.52 vs 48.53–49.59. between/P1_w30: 44.41 vs 46.55–47.37. B(−102.47, 60.18)/P2: 33.26 vs 35.81–36.48. This is up to 14 % low, in a number a bracket designer will use. Fix: arm = distance from the post to the root (or the farthest point of the named root), and the full in-plane moment. | see left | the inline script in this audit: distance from each row's (x, y) to (−235.64, 0.2) and (−235.64, 7.04), times `cable_on_post.peak_Ts_N` from `docs/strings/buildable_summary.json` |
| F4 | **The 11 J floor is checked against 0.65 only. The task says "bolt masses of BAL-08".** BAL-08 is parked (3 audits), so there are no merged bolt-mass figures. The report and buildable.md never mention BAL-08 or say that 0.65 stands in for all three masses (154/250/400 gr). One sentence fixes it. | — | `grep -n "BAL-08\|bolt mass" docs/strings/buildable.md ops/reports/STR-13.md` (empty) |
| F5 | **Provenance label `cad` is not one of the three.** Region figures are labelled "`cad`" (tables header, report Assumptions). CAD-10's own provenance calls the post size and pose margin `assumed` and the poses `simulated`. Use the three labels. | — | `grep -n "\`cad\`" docs/strings/buildable_tables.md ops/reports/STR-13.md` |

## Checked and fine
- **Reproduction.** between/P2 rerun: 15.6608 J at 30 mm, 496.58 N, 0.7685 %, min Tp 0.478 N at 30 mm (summary: 15.6608 / 496.58 / 0.7685 / 0.478). body/P2: 15.5474 J, 466.7 N, 0.7692 %. Both match to the digits given.
- **Feasible set.** Taken from the merged r4 file, with pose margin, as a symmetric pair. The latch-zone pocket is removed. The withdrawn points B(−171.5 / −174 / −176.5, ±21) are tested as outside every region. B(−170.5, ±31) is solved and flagged "latch zone". CAD-10's points for B(−95, 60 / 67.5 / 75) are solved, both readings for 67.5.
- **Slot / ear at 0.77 %.** No valid build, and this holds. In the builder's cached solves (`wt\STR\audit_out\str13\solves.csv`), the slack edge sits at 0.837–0.843 % for every cable length from 156 to 160 mm.
- **B(−180, −40).** 60.7 mm from the +Y body region (my shapely check). It is a crossed anchor whose cable crosses the body plates: out.
- **Solver steps (D).** `buildable_convergence.json`: RK4 ×4 moves stored energy by 0.0007 J. Draw-step changes alter `work_energy_diff_J`, so that parameter is live. Cam polyline changes move only the 6th digit.
- **Width families.** Stack z centres, parts list and stock/section line agree with Gabriel's list and the CORE-15 line. `ripped_one_edge` is not run above 22.5 mm, as required.
- **Process.** `python -m pytest -q px2_twin/sims/string_opt/test_buildable.py`: 6 passed. No sim, core, preset or STR-02 map file is changed. The author identity is correct.
- **Top views.** I opened `buildable_between.png` and `buildable_body.png`: regions, picks, cables and limbs are drawn as stated.

## Outside the task's scope (do not change the verdict)
- Every P1 row above today's energy needs 133.6–135.0 N at the grip. That is over Gabriel's new 120 N cap as well as the 100 N target the task quotes. P2 rows are under 100 N.
- Rear-stop hook force exceeds 600 N on several rows (P1 between w25: 611 N; B(−120, 75): 616 N at E 35, about 704 N at E 40). Gabriel allows the carriage to be re-sized. Flag it to whoever sizes the hooks.
- A between-limbs bracket rooted on the riser front edge has to run about 110 mm through z 16.8–30 under the primary string (bottom z 23.89) and beside the cable band (19.68–22.68). No route has been drawn. STR-03 or CAD should check that one exists before taking a between-limbs pick.
- The same anchor B(−115, 45) appears as carrier "between" (riser root) in one row and "no carrier drawn" (OutPlateV2 root) in another. CAD-10 r4 puts it inside the envelope.

## Not checked, and why
- **P1 global search.** I scanned P2 only (the build rule). The P1 picks are bound by the R6 end and may also have missed better points. F1's fix covers both.
- **Full test suite.** Three other full suites were running on Winder. I ran only the task's own tests. The builder reports 527 passed.
- **Cable path of the new picks against static parts.** I did not run CAD-10's tool chain (`data/cad_exports/tools/cad10/anchors.py`). Reasoned only: at groove z 21.18 the cable band 19.68–22.68 clears the lower limb (16.8), clamps (18.68) and primary (23.89) in z.
- **Rear-stop forces.** Not rederived independently. I took STR-09's merged method as given.
- **Bit-identity tool.** Not run. No preset-affecting file is changed.
- **Two of the four top views** (slot, ear) not opened.
