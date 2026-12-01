# Audit BAL-11 #1 — REWORK

Branch `task/BAL-11`, commit 92c9ca2 (base 1e1450a), audited 2026-12-01 on MSI by AUD-M. Commit identity: all five commits px2-winder@users.noreply.github.com (author and committer).

Scratch: `C:\PX2work\run\AUD-M.scratch\bal11\` (`repro.py` uses the builder's own `losses.py`; `aud1.py`, `aud3.py`, `aud7.py` use `losses_instr.py` / `losses_res.py`, copies of `losses.py` that only add tracking. The dynamics are identical: speeds, strains and peaks equal the study's to the last digit).

## What it has to do (A.1, my words)

At sear release, PX2's two limb pairs (2 × 20 × 5 mm fibreglass strips per cam, 182 mm free in draw_force, E 35 GPa assumed) unload through the cams into the primary string, which pushes a 154 / 250 / 400 gr bolt down the rail. BAL-02 and BAL-03 share one bow model, a single coordinate β moving the limbs through draw_force's static shapes, and both give η ≈ 0.87 at 154 gr. BAL-06's evidence puts the mid at 0.54. This task adds the physics both models lack and says how much of the gap each term closes:
- The limb's own distributed mass vibrating against its ends (the tip assembly is 63 g a side against 66 g of free limb, so it is not negligible a priori).
- The string as a distributed mass with transverse and axial waves. BAL-03 lumps it at the nock, and BAL-03 §4 explicitly handed the softness of the release snap to this task.
- Bore friction of the cam on its Ø6 pin.
- Limb hysteresis.

It must also deliver the ringing strain the limbs see after departure, **per shot**, for BAL-04 and STR-07's fatigue life, and the one chronograph reading that separates the twin from BAL-06's evidence.

## Assumptions: mine vs the builder's

| item | primary source | builder | agree? |
|---|---|---|---|
| Limb section, E, free length | draw_force: EI 13.38 N·m² (two strips), L 182 mm | same | yes. Note: BAL-01 §2 says the CAD limb is free over 212 mm. draw_force's convention is upstream, and the acceptance says "from draw_force". Observation 3. |
| Limb mass | BAL-01: 95.68 mm² × 1.9 g/cm³ × 182 mm × 2 = 66.17 g a side | same | yes |
| Tip assembly, cam | BAL-01, as BAL-03 | same | yes |
| String linear density | BAL-01 masses.md: 5.0 g/m, band 4.0–6.9, assumed | same | yes |
| Axle | BAL-01: cam bore runs on the 6X25 pin, no bearing in the CAD | r 3.0 mm, μ 0.15 (0.05–0.30) | yes. A static cross-check, Σ μ r \|F\| \|dθ_rel\| on draw_force's family (relative cam rotation 60.7°), gives 0.29 J at μ 0.15 against the dynamic 0.21 J. Consistent. |
| Hysteresis | BAL-06 §4: loop (π/2)η of E for 0→max→0; launch share nominal 1.2 %, band 0.75–3.3 % | (π/4)η(30 Hz) = 0.50 % nominal, 0.38 % low, 3.24 % high | differs. The halving is defensible for an elastic E, but the nominal sits under BAL-06's band floor. Observation 1. |
| Energy, string, EA, ζ, rail μ, nock 1.25, latched x | BAL-03 build case | same | yes |
| Frame, units | frame B, mm/N/J/g | same | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **B, rule as written: the strain handed to BAL-04 is per 20 ms window, not per shot.** Request BAL-1796077288 (quoted in BAL-04's acceptance) asks for the peak reversed strain "per shot" and "the number of reversals above half that peak per shot". The doc §7 and report give counts "in the window" and say "ringing continues past it". The window truncates both quantities, and at 400 gr the peak as well. Within the model the longer runs close energy: after-stop residual ≤ 15.5 mJ to 60 ms, tolerance 19.6 mJ. The run also has no guard for longer windows: at 250 gr with a 150 ms window the nock leaves the tables (s = −2501 mm at 159 ms), the residual reaches 3.22 J, and a spurious 0.162 % "peak reversed" appears. The windowed run's reported residual excludes the window, because it is tracked only until `t_stop`. Required: integrate until the ringing at the reported node decays below half the peak (or state the count's convergence), report per-shot figures, and stop or flag a run whose residual leaves the tolerance after `t_stop`. | 154 gr: 31 reversals (20 ms), 68 (60 ms), 69 (150 ms); peak 0.0962 % unchanged. 400 gr: peak 0.0411 → **0.0531 %** (+29 %), count 15 → 31 (20 → 60 ms, same at 150 ms). 250 gr: 13 at 20 and 60 ms. Elements 20/40/80 at 20 ms: 154 gr 0.0949/0.0962/0.0965 %, fine. | `python C:\PX2work\run\AUD-M.scratch\bal11\repro.py strain`; long windows and residual: `aud3.py 154`/`250`/`400`, `aud6.py`, `aud7.py` in the same folder |
| 2 | **Chronograph section (acceptance line 6): the claim "the bands do not overlap, even with the limb modulus unknown" leaves out EA**, the input the builder's own §5 item 5 calls "the largest modelled lever" (EA is `assumed`; BAL-03 carries 75–1200 kN). With the twin at EA 75 kN and E 30 GPa the twin predicts 48.5 m/s, inside BAL-06's mid band (up to 49.2 m/s at 40 GPa) and below the doc's "under 50 m/s says the twin's efficiency is wrong" line. BAL-03 §9 had already said a 154 gr reading cannot separate a soft string from losses without a static pull test of the string. Required: carry the EA band in the §6 table, and state which static measurements (string pull test for EA, draw-force reading for E) must come with the shot for it to decide anything. | 154 gr, all losses nominal: EA 75 / 150 / 300 kN give η 0.701 / 0.786 / 0.850, v 52.44 / 55.53 / 57.74 m/s at E 35; at E 30 GPa (16.771 J) 48.54 / 51.41 / 53.45 m/s. BAL-06 mid at E 40 GPa: 49.20 m/s. | `python C:\PX2work\run\AUD-M.scratch\bal11\repro.py ea` |
| 3 | **The segmented string pushes, and carries tension while slack.** The report's assumption says "the differential segment spring is not clamped at zero (a string cannot push; the differential is small)". It is not small next to the string's own load at that moment. In the 0.9 ms slack phase after release (mean tension 0), the segments carry up to ±99 N, and the minimum segment tension is −58 N at the release snap (β 81.5 mm, nock 145 mm behind brace), the event BAL-03 handed to this task. A crude no-push variant (`losses_noPush.py`, segment tension clamped at 0, not energy-consistent, residual 93–258 mJ, so indicative only) moves 154 gr v by +0.3 m/s at 8 segments and keeps the clamp load divergence. Headline η is little affected, but the statement is false and the snap is exactly where the model is not a string. Required: either make the segments unilateral in an energy-consistent way, or state the compressive force and its bounded effect instead of "small". | 154 gr, all nominal: min segment tension −41.0 / −58.0 / −47.5 N at 4 / 8 / 16 segments; max \|segment T\| with mean T = 0: 71.7 / 98.6 / 114.6 N over 1.2–1.4 ms. Dry fire: −7 / −15 / −22 N. Static string at the latch 260 N per half. | `python C:\PX2work\run\AUD-M.scratch\bal11\aud1.py seg`; no-push: `aud4.py` |
| 4 | **Unsupported conclusion handed downstream: "BAL-03's load peaks stand"** (doc §8, report "What I did not do" and "For the next lane"). BAL-03 §4 left the release snap's height to BAL-11 ("a real string comes taut over a finite time and the snap is softer; nothing here says by how much"). BAL-11's distributed string gives pin and clamp maxima that grow without bound with the segment count. The builder attributes this to the slaved tip, which is plausible: it persists with the no-push variant, clamp 6608 / 8476 N at 8 / 16 segments. A model that does not converge confirms nothing about BAL-03's peaks in either direction. Required: say BAL-11 could not determine the snap or stop loads with a distributed string, so BAL-03's peaks are neither confirmed nor bounded, and leave the question open for BAL-04 / #14 (a free tip/cam DOF, as the builder suggests). | 154 gr clamp run max 4096 / 7002 / 8863 N (4 / 8 / 16 segments); dry-fire pin 3066 / 3254 / 5802 N; BAL-03 1411 / 2818 N. | study §4 `conv_seg` (regenerated identical); `aud4.py` |

## Checked and fine

- **Reproduction (C).** `python -m px2_twin.sims.shot_dynamics.losses_study … --workers 4` on MSI regenerates `docs/ballistics/losses_study_frozen_2026_11_29.txt` **byte for byte** except the timing line (218 s). Headline numbers re-derived by hand: gap explained (0.8693 − 0.8501) / (0.8693 − 0.54) = 5.8 %; unexplained (0.8501 − 0.54) × 19.567 = 6.07 J; §6 speeds 57.74 → 53.45 / 61.72 over E 30–40; mid 46.02 m/s.
- **Off reproduces BAL-03.** Speed and Tp / Ts / pin / clamp run maxima identical to the last digit at 154 / 250 / 400 gr and dry fire. `model.py` and every existing file untouched: diff is 7 new files. No test, threshold or check changed (F).
- **Mode equations.** I derived the Craig–Bampton coupling: mass matrix [[μ, 2cᵀ], [2c, 2I]] gives β̈(μ − 2c·c) = F_b − 2c·r and q̈ = r − c β̈, with the −c′β̇² term. The code matches. Clamped–clamped frequencies within 0.2 % (test). Mode count 2 / 4 / 8 and elements 20 / 40 / 80 converge in speed and vibration energy (study §4).
- **Energy closure** with every loss on: ≤ 4.4 mJ (0.022 % of E) to the end of BAL-03's run; partitions sum to E within 2.4 mJ.
- **dt 0.5 / 0.25 / 0.125 µs**: 154 gr v 57.7375 / 57.7376 / 57.7376.
- **String segments 4 / 8 / 16**: 154 gr v 57.687 / 57.738 / 57.763, increments halving; the dry-fire string KE drifts monotonically, as stated.
- **Axle friction magnitude**: the static cross-check above agrees in size.
- **Gap statement (acceptance line 3)**: done term by term with the unexplained 6.07 J stated, and "estimate, simulated, inputs assumed" throughout. The candidate list in §5 is honest about what no model can settle.
- **Tests**: four new tests, each fails if its feature breaks: the off-equality, the energy closure, each term taking speed, and the beam theory.
- **Full suite** on MSI at 92c9ca2: `python -m pytest -q -p no:cacheprovider`, exit 0, no failures (warnings only), about 45 min with my studies running beside it.
- **Provenance (H)**: every number labelled simulated / assumed; "validated" not used.

## Observations (out of scope or minor; do not change the verdict)

1. **Hysteresis convention.** (π/4)η is half of BAL-06's loop and right for an elastic E (the release runs on the unloading branch, half a loop below the mid-line). The nominal is still 0.50 % of E, under BAL-06's band floor of 0.75 % and well under its 1.2 % nominal. At BAL-06's 1.2 % the 154 gr bolt would lose about 0.14 J more. The doc should say it departs from BAL-06 and why. It does not change the 6 J unexplained.
2. **Static strain under-read.** The static strain from the smoothed curvature of `limb_xy` gives 0.953 % at full draw against draw_force's 1.015 % (−6 %). The "max + strain after departure" column inherits this. The family already carries `strain_pct` / `strain_total_pct`.
3. **Free length 182 mm (draw_force) vs 212 mm free in the CAD** (BAL-01 §2). At 212 mm the first mode would fall to about 480 Hz. This is upstream of BAL-11.
4. **400 gr peaks +5.7 % with modes** (pin 768 → 812 N) are recommended to #14 / BAL-08 without refinement over mode count or dt. That is stated as not done, but it should be refined before anyone sizes from it.
5. My own instrumented copy first mis-placed one line and dropped the segment-damping loss from the bookkeeping. It was caught by a 158 mJ residual and fixed. The residuals quoted above come from the corrected copy, and the dynamics were never affected.

## Not checked, and why

- **CAD of the cam bore and pin** was not opened in SolidWorks (not a CAD task, no lock taken). The Ø6 pin and the absence of a bearing are taken from BAL-01 masses.md and the asbuilt_2 LimbClamp bore as cited.
- **Dry-fire strain past brace** runs on BAL-03's extrapolated poses; I did not judge whether 0.31 % is physical beyond the builder's "indication" label. I did not refine the dry-fire count over the window: at 20 and 60 ms it stays 41.
- **Curved-beam effects on the modes** (the drawn limb is curved by about 42° over its length; the modes are straight-beam). Effect on energy is likely small given 0.03–0.06 J of vibration. Not quantified.
- **Mode/dt refinement of the 400 gr +5.7 % peak rise** was not rerun (observation 4).
- **The 250 / 400 gr high- and low-loss rows** were reproduced only through the study rerun, not independently.
- **No measurement exists**, so nothing here can be called validated.
