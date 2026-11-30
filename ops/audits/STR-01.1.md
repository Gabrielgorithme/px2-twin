# Audit STR-01 #1 — PASS
Branch `task/STR-01`, commit `7109652` (base `5499081`), 2026-12-01, auditor AUD-W on WINDER.
One commit, author and committer `px2-winder@users.noreply.github.com`. No personal address, path or credential in the diff.

All numbers below are `simulated` (E 35 GPa `assumed`) unless marked. "indep" means recomputed by my own script, `C:\PX2work\run\AUD-W.scratch\indep.py`, which shares no code with the twin for the limb integration or the cam/string geometry.

## What it has to do (A.1, my words)

Fix the reference point of the strings/limbs lane before anything is optimised: solve the whole limb–cam–string mechanism of today's target build (four 20 × 5 limbs, E 35 GPa, Load strings with the primary +20 mm per half, cams frozen) from brace to the nut, and show that the twin gives the handoff's 517 N, 19.8 J, 1.00 %, 145.6 mm. Then define, once, the quantities every later STR task will be ranked on: how fat the curve is (mean over peak hook force), energy stored, limb strain, what the cam axle puts into the limbs and in which direction, cam rotation, and the tensions of both strings at brace (slack) and at full draw (sizing). The energy stored in the limbs must equal the work done at the hook, or the kinematics and the statics disagree.

No part is designed or changed here, so section E (part sanity) has no object.

## Assumptions: mine vs the builder's

Derived from HANDOFF §3.1, the frozen snapshot `2026-11-29_baseline.json` and the newer export `2026-11-30_CAD-00_positions.json`, before reading the report.

| Item | Mine (source) | Builder | Difference |
|---|---|---|---|
| Limb | elastica, 2 per cam, clamp B(−286.43, 72.74) at 15°, free length 182, axle rigid at (40.0, 7.76) from the tip (handoff 3.1) | same | none |
| Section | handoff: forces × 0.8 for 20 mm, i.e. I = 0.8 × 239.0 = 191.2 mm⁴; a real ripped strip is 197.6 (one edge) or 208.3 (rectangular) | `scaled_25mm` 191.2, labelled `assumed`, the two real sections given with +3.4 % / +9.0 % force | none; builder raised it himself |
| E | 35 GPa, 30–40, assumed | same, shown across the range | none |
| Strings | Load set only: primary half 166.50 + 20, secondary 165.02; post centre B(−188.187, 27.677) | same; Load and Preload not mixed | none |
| Full draw | hook pin x −182.143, string x −183.643 (handoff 3.1, §4 "string −183.6") | same | none |
| Hook force | 2·Tp·(−u_px), y components cancel | same | none |
| Axle load | Tp·u_p + Ts·u_s on one cam, shared by its 2 limbs | same, +Y cam | table does not say which side (O3) |
| Limb strain | bending + membrane (the limb is compressed by ~615 N) | bending only, (t/2)·κ, as in the handoff | 0.009 % strain absolute (O1) |
| Symmetry | CAD-00: the −y knob and −y limb holder sit 0.1 mm further out than the +y ones | one side solved, doubled | +0.04 % peak force if both sides were the −y side (O2) |
| Work = energy | W = ∫F dx from brace, including the brace point | W integrated from the first solved point (2.1 mm), gap bounded at 0.7 mJ | explained and bounded; indep with the brace point: +0.23 mJ |
| Frames/units | B, mm, N, J, deg | same | none |

## Findings

None that changes the verdict.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | none | | |

## Observations (do not change the verdict; for the lane and the supervisor)

| # | Observation | Numbers | Reproduce |
|---|---|---|---|
| O1 | The peak-strain metric is bending only. The limb also carries the axle load as a column, which adds membrane strain on the compression face. The definition in `baseline.md` §2 says "(t/2)·\|M\|max/(EI)" so it is stated, and it is the handoff's definition, but nothing says what it leaves out. Worth one line before STR-03 compares strains with the 1.0 % default and STR-05's fatigue limit. | 614.9 N along the limb at the clamp, 191.4 mm² (2 limbs), +0.0092 % → 1.0096 % on the compression face against 1.0004 % reported | `python C:\PX2work\run\AUD-W.scratch\indep.py` (line `[axial]`) |
| O2 | The frozen build's strain is 1.0004 %, i.e. on the 1.0 % default, not under it. Inherited from the handoff decision, reported truthfully by the builder; no margin exists there. The −y side of the CAD (knob and limb holder 0.1 mm further out, CAD-00 export) moves it to 1.0012 % and the peak to 517.21 N. | strain 1.00039 → 1.00121 %, peak 517.012 → 517.210 N, brace Tp 18.675 → 18.855 N (+1.0 %) | `python C:\PX2work\run\AUD-W.scratch\indep.py --asym` |
| O3 | Axle direction −158.9° is for the +Y (LeftCam) side; the −Y side is +158.9°. The table should say so. | — | `baseline.md` §3 |
| O4 | "ΔU differs from the handoff curve by 4 mJ, cause not traced": traced. It is the handoff file's energy quadrature, not the twin. A DOP853 integration at rtol 1e-12 gives U_full 20.047806 J and U_brace 0.285387 J; the twin has 20.047812 and 0.285410; the handoff file has 20.04546 and 0.28746. ΔU indep = 19.76242 J, twin 19.76240 J (19.76242 at quarter steps), handoff 19.75800 J. | twin − indep: +0.006 mJ full, +0.023 mJ brace | `python C:\PX2work\run\AUD-W.scratch\indep.py` (lines `[elastica …]`) |
| O5 | `baseline.md` §6.2 says the ×0.49 scaling under-sizes the cable by 5 % "because the lever ratio differs". The lever ratio accounts for 2.7 % (1.3632 / 1.3275); the other 2.2 % is that Tp scales by 264.17/527.48 = 0.5008, not 0.4907, since the string angle at the hook differs. The conclusion (360 N solved, size on 412 N at E 40) is right. | 0.49 × 700.2 = 343 N vs 360.1 N | `docs/strings/baseline_metrics.json`, keys `full_Tp_N`, `full_Ts_N`, `lever_ratio_full` |
| O6 | "Through the fill factor alone … the bow cannot reach 41 J" is an inference (0.545 needed > 0.50 linear), not a simulated result; with frozen cams it is very likely true, and STR-02 is where it gets shown. It should read as the question it is. | 41 / (0.517 × 145.6) = 0.545 | — |
| O7 | The inputs table uses "CAD", "derived" and "decision" in its provenance column. They are truthful and more precise than the three labels, but the rule names three. The CAD-00 export calls the same kind of number "measured from CAD, not a physical measurement". | — | `baseline.md` §1 |
| O8 | `baseline.md` says the runner takes ~40 s; it took 116 s here, alone on the PC. `baseline_metrics.json` commits `runtime_s`, which makes the file differ on every regeneration (every other value regenerates bit-identical). | 1 min 56 s | command in "Checked and fine", C |
| O9 | The lower end of the secondary polyline has a 0.007 mm jump where the R8 and R28 arcs meet (angles given to 0.1°). It is a constant in Ls and cancels, because Ls is defined relative to the same polyline at the CAD Load pose. | Ls analytic 165.0130, twin 165.0199, at both the CAD pose and full draw | `indep.py`, lines `[geom …]` |

## Checked and fine

**B. Rule as written.** Each acceptance line against its text:
- "reproduces 517 N, 19.8 J, 1.00 % strain, 145.6 mm stroke from the twin": 517.012 N, 19.762 J, 1.00039 %, 145.596 mm, from `draw_force` on preset `frozen_2026_11_29`, not from a copied number.
- "metrics defined: fill factor (mean / peak hook force), stored energy, peak strain, axle load and direction, cam rotation, brace tension, string and cable tension": all seven are in `baseline.md` §2 and in `CurveMetrics`. Fill factor is ΔU/(F_peak·stroke) = mean/peak as the text says. Brace tension covers both strings. Peak, Tp, Ts, strain and axle load are monotonic over the 289 rows of the CSV, so "at full draw" and "max over the stroke" are the same thing here.
- "work on the hook equals limb energy gain within a stated tolerance": tolerance stated, 0.01 J; W − ΔU = −0.45 mJ; pointwise dU/dx against hook force 0.020 N max.

**C. Reproduction.** `python -m px2_twin.sims.string_opt.baseline --handoff "<OneDrive PX2>\Handoff_2026-11-29" --out C:\PX2work\run\AUD-W.scratch\rerun`: the CSV is byte-identical to the committed one; every value in the JSON is identical except `runtime_s`. `python -m pytest -q`: 36 passed. Working tree clean afterwards.

**Independent physics (not a rerun of the builder's code).**
- Limb: adaptive DOP853 elastica, M0 found by root search for the given axle force. Axle position agrees with the twin to 1 × 10⁻⁶ mm at full draw and 1 × 10⁻⁹ mm at brace; strain 1.000386 % and 0.135359 % both ways; one root only in ±400 N·m.
- Cam and strings: closed-form tangents to the R33/flat/R6 and R8/R28 arcs. Lp 186.49588 both ways; lever arms −32.8907 / 24.1268 against −32.8907 / 24.1268; Ts from my levers 360.1237 against 360.1235 N; axle force (−577.016, −222.447) against (−577.015, −222.447) N; hook 517.0122 both ways. CAD Load pose lengths 166.496 and 165.013, handoff 166.50 and 165.02.
- Work with the brace point (0, 0) added: W − ΔU = +0.23 mJ (0.001 %).

**D. Convergence, both directions, all three steps together.**

| Steps (draw mm / RK4 / cam mm) | Peak N | ΔU J | Strain % | Stroke mm | Fill | Cam rot ° | Brace Tp N | Full Ts N |
|---|---|---|---|---|---|---|---|---|
| ×4 coarse (2.0 / 20 / 0.1) | 517.0141 | 19.76228 | 1.000386 | 145.59548 | 0.262535 | 85.52288 | 18.67536 | 360.1218 |
| ×2 coarse (1.0 / 30 / 0.05) | 517.0125 | 19.76236 | 1.000386 | 145.59565 | 0.262536 | 85.52285 | 18.67535 | 360.1231 |
| nominal (0.5 / 60 / 0.025) | 517.0122 | 19.76240 | 1.000386 | 145.59572 | 0.262537 | 85.52284 | 18.67534 | 360.1235 |
| /2 | 517.0121 | 19.76242 | 1.000386 | 145.59573 | 0.262537 | 85.52283 | 18.67534 | 360.1236 |
| /4 | 517.0121 | 19.76242 | 1.000386 | 145.59573 | 0.262537 | 85.52283 | 18.67533 | 360.1236 |

Values hold to 5–6 significant figures across a factor 16 in every step. Command: `python C:\PX2work\run\AUD-W.scratch\indep.py --conv`.

**F. Gaming.** `git diff 549908106a12 HEAD --stat`: nine files, eight new. The one edit, `px2_twin/sims/draw_force/sim.py`, adds a check (`draw_brace_cable_tension`, Ts > 0 at brace) and changes no existing check, limit or test. It has its entry in `ops/decisions/STR.md` (2026-11-30 21:24) and the reason stands: the slack rule in the handoff applies to either string and only the primary was tested. It passes with margin on both presets (25.0 N and 80.4 N), not at the limit. No existing test touched. `draw_force/` is in the STR lane's `owns`. Nothing in the task was tuned to a limit: 1.0004 % and 517 N are the inherited target the task was told to reproduce.

**G. Reality.**
- CAD-00 export against the twin's snapshot: LeftCam axle (−69.2591, 47.31742) against (−69.259, 47.317); CableKnob-1 (−188.18678, 27.67687) against (−188.187, 27.677). The −y side is 0.1 mm off mirror (O2).
- The `cad_baseline` case (Load strings, 25 mm, E 40) lands at axle (−68.77, 45.25), φ 79.29°, against the CAD Load pose (−69.259, 47.317), 79.92°: 2.1 mm and 0.63°, the handoff's "within 2 mm / 0.6°". It gives 1053.5 N, 44.41 J, 1.190 %, 147.36 mm, 95.72°, brace Tp 62.1 N, as the handoff.
- Third direction: primary track z 25.51, cable track z 21.29, limb pair mid-plane z 23.40. The resultant of the two tensions at full draw sits at z 23.08, 0.32 mm off the mid-plane, so the two limbs of a cam share the load 50.8 / 49.2 %. Not in the model, and small. (`assumed` hand calculation from the snapshot z values.)

**H. Provenance.** Results `simulated`, E `assumed`, section `assumed`, 120° cam limit `assumed` (it is in the lane brief, `ops/run/prompts/lanes/STR.md` line 24). "Validated" is not used for anything. See O7 for the inputs table.

**Arithmetic in the write-up.** I(25 stadium) 239.0, ×0.8 = 191.2; one edge ripped 197.6 (+3.4 %); rectangular 208.3 (+9.0 %); E 40: 590.9, 610.7, 643.8 N; Euler π²EI/(2L)² = 997 N, ratio 0.57; 600/517 = 1.16. All correct. Transverse axle component −242.6 N is toward −y on the +Y cam, i.e. inward, as written.

**Request.** CORE-1796070253 is referenced on the board (it became STR-06 / CORE-08).

## Not checked, and why

- **Uniqueness of the equilibrium branch.** The sweep runs by continuation from the CAD Load pose and the brace is solved separately; the two meet (U at 2.10 mm is 0.68 mJ above brace, equal to ½·0.648 N·2.10 mm). I did not search for other solutions of the five-equation system. The limb is near buckling, so a second branch is conceivable; my root search covered M0 only, for the twin's own axle force.
- **The geometry inside the snapshot against the parts.** Clamp point and angle, free length 182, axle offset (40.0, 7.76), cam pitch curves and the 5.352 / R1.5 hook pin come from the handoff's extraction. The CAD-00 export gives component origins only, so I could confirm the axle and the knob but not these. SolidWorks is not on this PC.
- **Physics the model does not contain**, so no audit of numbers can cover it: string and cable stretch, limb shear and the clamp's real compliance, the pin-to-string contact over the first 2 mm, friction at the axle, limb twist. The builder lists the 3D items as not done.
- **Whether 517 N / 1.00 % survive the real section and real E.** Out of this task; STR-06 and the hang test (#33).
- **Tests failing when the feature is broken.** I read the seven tests and they assert the right quantities with tolerances well inside the acceptance values; I did not mutate the code to watch them fail.
- **Section E** (part sanity): no physical part in this task.
