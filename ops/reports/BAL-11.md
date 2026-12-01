# BAL-11 The losses the shot models lack: limb modes, string mass and axle friction, against BAL-06's efficiency gap at 154 gr
Branch `task/BAL-11`, 5 commits ahead of origin/main, 2026-12-01, WINDER, lane BAL. One session.

## Result
New option module `px2_twin/sims/shot_dynamics/losses.py` on BAL-03's model, with `model.py` untouched. It adds Craig-Bampton limb modes (Euler-Bernoulli FE, fixed interface, inertial and axial-load coupling to β), a segmented string with free particles (transverse and axial waves), axle friction on the CAD's Ø6 pin, and hysteresis from BAL-06's loss factor. Also new: `losses_study.py`, `test_losses.py` (4 tests), `docs/ballistics/losses.md` and `losses_study_frozen_2026_11_29.txt`. All `simulated`, inputs `assumed`, an estimate, not validated.

| bolt | BAL-03 v / η | BAL-11 nominal v / η | high-loss η | BAL-06 low / mid / ceiling | unexplained to mid |
|---|---|---|---|---|---|
| 154 gr | 58.39 / 0.869 | **57.74 / 0.850** | 0.821 | 0.35 / 0.54 / 0.86 | **6.07 J (0.31 of E)** |
| 250 gr | 47.45 / 0.932 | 47.18 / 0.921 | 0.887 | 0.55 / 0.70 / 0.86 | 4.33 J |
| 400 gr | 38.08 / 0.961 | 37.74 / 0.943 | 0.907 | – | – |

At 154 gr, each term's cost in bolt energy is: modes −0.03 J, string mass −0.14 J, axle friction μ 0.15 −0.15 J, hysteresis −0.08 J. The terms explain 5.8 % of the gap to BAL-06's mid (14.5 % at high loss). The twin stays at BAL-06's ceiling. The leading candidate for the rest is that the evidence does not apply to a cam whose ratio runs to zero at brace (doc §5). A single chronograph shot with the 154 gr bolt decides it: the twin predicts 57.7 m/s (53.5–61.7 over E 30–40 GPa), BAL-06's mid predicts 46.0 (42.6–49.2), and the bands do not overlap. A 250 gr shot cannot decide it (doc §6).

Found and noted in passing:
- BAL-01's lumped string mass at the nock overstates the string KE at departure for heavy bolts: 0.48 → 0.38 J at 250 gr, η +0.003.
- In dry fire the distributed string holds about 1.8 J more than BAL-03's lump does.
- **The 4 limb modes raise BAL-03's 400 gr run maxima by about 5.7 %** (pin 768 → 812 N, Tp 436 → 460 N). This matters for #14 and BAL-08's heavy-bolt pick.

## Acceptance
| line | verdict | number | command |
|---|---|---|---|
| 1. Add what neither model has; say how much of the gap each term explains | PASS | Table above; doc §5 term by term | `python -m px2_twin.sims.shot_dynamics.losses_study out.txt --workers 4` |
| 2. Limb as a beam with distributed mass (≥ 2 modes, section and E from draw_force, mass BAL-01); string as lumped segments; axle friction (pin from CAD, μ sourced); hysteresis from BAL-06; off reproduces BAL-03 | PASS | Modes 652 / 1798 / 3525 / 5827 Hz (theory within 0.2 %); EI 13.38 N·m² and L 182 mm from draw_force; ρA BAL-01 66.17 g per side; string 4/8/16 segments; pin r 3.0 (6X25 pin, bore Ø6.05); η(f) Jamaludin via BAL-06. Off: speed and peaks identical to the last digit at 154/250/400/dry | study §1; `test_off_reproduces_bal03`, `test_beam_modes_match_clamped_clamped_theory` |
| 3. η and v at 154/250/~400 gr and dry fire, every loss in J at departure, against BAL-06; gap term by term or unexplained part stated | PASS | doc §4–5; unexplained 6.07 J at 154 gr, 4.33 J at 250 gr; called an estimate | study §2–3 |
| 4. Limb strain after departure, bolt and dry fire: peak reversed strain, reversals above half (BAL-04) | PASS, dry fire an indication | Peak reversed 0.096 / 0.071 / 0.041 % (154/250/400 gr), 31 / 13 / 15 reversals in 20 ms; dry fire 0.31 % (0.30–0.35), 41 (33–46), root −0.215 %; all at the tip clamp node | study §5; doc §7 |
| 5. Convergence: modes, elements, segments and dt each refined twice; energy closed to a stated tolerance; peaks' drift stated | PASS on speed, energy and closure; **load peaks with the segmented string do not converge (stated, not used)** | 154 gr v: modes 57.739/57.738/57.736, elements 57.737/.738/.738, segments 57.687/57.738/57.763, dt 57.7375/.7376/.7376. Residual ≤ 4.4 mJ (0.022 % of E; tolerance 0.1 %). Clamp run maximum 4096/7002/8863 N over segments: not a load (doc §8) | study §4; `test_energy_closes_with_every_loss_on` |
| 6. Which single chronograph reading separates the hypotheses, with predicted speeds | PASS | 154 gr: twin 57.7 m/s (189 fps), ceiling 58.1, mid 46.0 (151), low 37.0 (122), with E bands | doc §6 |
| 7. No threshold, check or test edited; BAL-03 default unchanged; full suite green | see Tests | `git diff origin/main --stat` shows new files only, plus this report and the doc | – |

## Assumptions
- **Masses** (`assumed`, BAL-01): limb free mass 66.17 g per side (2 strips, 95.68 mm² × 1.9 g/cm³); string 5.0 g/m; tip, cam and cable as BAL-03.
- **Limb** (`assumed` E 35 GPa through draw_force): EI 13.38 N·m² for the two strips of one cam, L 182 mm, t 5 mm. Uniform, straight beam for the modes: the curvature of the drawn shape is ignored in the mode shapes. Clamped at both ends (root clamp, tip clamp).
- **Axle**: r 3.0 mm from the CAD's 6X25 pin; μ 0.15 nominal, 0.05–0.30 band (`assumed`, no PX2 test).
- **Hysteresis** (`assumed`): Jamaludin η(f) via BAL-06; launch loss (π/4)η(30 Hz) = 0.50 % of E; band 0.38–3.24 %; modal η capped at its 320 Hz value (0.0206) except in high loss. Decision logged.
- **String**: EA 300 kN, ζ 0.05 on mean and segment stretch (`assumed`). The differential segment spring is not clamped at zero (a string cannot push; the differential is small).
- Everything else is BAL-03's: instant release, plan view, cam slaved to the static family, rail μ 0.2.

## Alternatives considered
- **Limb modes, how to couple them.** (a) Free-interface modes of a cantilever with the tip mass, replacing β: this rebuilds BAL-03's bow and loses the exact draw_force static family. (b) Fixed-interface (Craig-Bampton) modes on top of the static family. **Chose (b).** It keeps BAL-03 exact when off, converges in mode count (vibration 0.0550/0.0553/0.0551 J), and leaves the tip loads' equations intact. Its cost: the tip's own lag behind the static family is still absent.
- **String.** (a) Transverse sine modes about the chord: needs a configuration-dependent mass matrix, since the chord rotates about 60° in the stroke. (b) Cartesian particles with the stretch from BAL-03's exact geometry plus the chain excess, and axial waves by a segment spring. **Chose (b).** It is energy-consistent (residual ≤ 4.4 mJ), but the axial waves it carries are what makes the slaved tip report non-physical peaks.
- No alternatives branch was needed: no check fails. The non-converging peaks are reported as not loads, not tuned.

## What I did not do or check
- **Load peaks with the distributed string**: not converged, not reported as loads. BAL-03's peaks stand. Fixing this needs the tip and cam free of the static family (a 3-DOF tip per side). Not done.
- The 400 gr peak rise with modes was not refined over mode count or dt.
- Strain was not refined over elements or dt. The tip-clamp node takes the reversal, and a fully clamped joint is an upper estimate there. Dry-fire strain past brace rests on BAL-03's extrapolated poses (indication). Strain is taken from the curvature of the rounded `limb_xy`, polynomial-smoothed: 0.953 % at full draw against draw_force's 1.015 %.
- No EA or E sweep with the losses. The E band in §6 scales speed at constant η.
- The cam DOF, nut dynamics, y/z motions and limb twist are not modelled (doc §5 lists them with their likely size).
- Not run through the engine plugin. The option is study-only, and the plugin's outputs are BAL-03's.

## For the next lane
- **BAL-04**: doc §7. Peak reversed strain 0.096 % at 154 gr, 31 reversals above half in 20 ms. Dry fire 0.31 %, 41 reversals, the root reversing to −0.215 % (indication). All at the tip clamp (x 182 mm from the root clamp). Per-run JSON: `audit_out/bal11_losses.json` (regenerate with `--json`).
- **BAL-08 / #14**: with limb modes, the 400 gr run maxima rise about 5.7 % (pin 812 N against 768).
- **Interface**: `simulate_losses(fields, setup, LossOptions(n_modes, n_elem, string_segments, axle_mu, limb_loss, t_after_ms, ...), bolt_g, E, x_latched)` returns `LossResult` (`exit_partition_J`, `peaks`, `strain`).
- **Gabriel**: the 154 gr chronograph reading (doc §6) is the cheapest way to decide between the twin and BAL-06's evidence.

## Tests
Package: `python -m pytest -q -p no:cacheprovider px2_twin/sims/shot_dynamics/test_losses.py`: 4 passed. Full suite: `python -m pytest -q -p no:cacheprovider` on WINDER, 2026-12-01, at commit 69da43a (code final; later commits are doc/report only): **525 tests, 525 passed**, exit 0, no F or E in the progress marks; warnings only (starlette deprecation, scipy quad roundoff). About 80 min under load (event logged). No existing test, threshold or check changed; `model.py` untouched (`git diff origin/main --stat`: new files only).
