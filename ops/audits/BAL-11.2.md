# Audit BAL-11 #2 — REWORK

Branch `task/BAL-11`, commit d5f3fd37 (base 99943c29), audited 2026-12-01 on WINDER by AUD-W2. Commit identity: all commits in `99943c29..d5f3fd37` are px2-winder@users.noreply.github.com, as both author and committer.

Scratch: `C:\PX2work\run\AUD-W2.scratch\bal11r2\` (`study.txt` is the regenerated study; `tools\` holds the scripts below). `tools\losses_instr.py` is a copy of the branch's `losses.py`. The only additions are a trace of (t, s, ṡ, β, β̇, T, contact) every 100 µs and a capture of the strain history. The dynamics are untouched: speeds, peaks and counts equal the study's to the last digit (154 gr 57.7375 m/s, 0.0962 %, 69; 250 gr 0.0714 %, 13; 400 gr 0.0536 %, 25; dry fire 0.3065 %, 26).

## What it has to do (A.1, my words)

At sear release the two limb pairs unload through the cams into the primary string, which pushes a 154, 250 or 400 gr bolt down the rail. BAL-02 and BAL-03 share one bow model, with one coordinate β moving the limbs through draw_force's static shapes, and both give η ≈ 0.87 at 154 gr. BAL-06's evidence puts the mid at 0.54.

The task adds the physics both models lack and says how much of the gap each term closes:
- limb distributed mass and its bending modes;
- distributed string mass;
- bore friction of the cam on its Ø6 pin;
- limb hysteresis.

It must also hand BAL-04 / STR-07 the limb strain history after departure, **per shot**: the peak reversed surface strain and the number of reversals above half of it, with a bolt and in dry fire. After a bolt leaves, the string and the limbs ring against each other. The string is the only thing that stops the nock forward of brace, so the per-shot figures depend on the string geometry forward of brace being right.

## Assumptions: mine vs the builder's

Checked against `docs/ballistics/masses.md` (BAL-01), `efficiency_evidence.md` (BAL-06) and BAL-03's `shot_dynamics.md`. The builder's inputs did not change from submission 1, and audit #1 checked them line by line. I re-checked the ones the results lean on.

| item | primary source | builder | agree? |
|---|---|---|---|
| Limb EI, L, mass | draw_force EI 13.38 N·m², L 182 mm; BAL-01 limb free mass 66.17 g/side | same | yes (212 mm CAD free length is upstream, audit #1 obs. 3) |
| String 5.0 g/m (4.0–6.9) | masses.md line 51, `assumed` | same | yes |
| Pin r 3.0 mm, 6X25, no bearing | masses.md line 27 (tip_rest) | same, μ 0.15 (0.05–0.30) `assumed` | yes |
| Hysteresis | BAL-06 §4: (π/2)η loop, 1.2 % nominal | (π/4)η = 0.50 %, departure now stated; BAL-06's 1.2 % also run (η 0.8446) | yes, documented |
| **String geometry forward of brace** | draw_force `_primary_wrap` (exact wrap), which BAL-03's table samples | `build_wrap_table(s_min=-400)`: assumed exact to 400 mm forward | **no, see F1** |
| Frame, units | frame B, mm / N / J / g | same | yes |

## Earlier findings (audit #1)

| # | status | evidence |
|---|---|---|
| F1 strain per window | **Not fixed.** The ring-down works, but the extended table it runs on is still an extrapolation wherever the runs go (new F1 below). | – |
| F2 EA in the chronograph section | Fixed | Doc §6 now carries the EA 75–1200 kN rows (study §6 regenerated identical). It states the overlap band 47.7–49.2 m/s and requires a static string pull test and a draw-force curve. 47.7 = 48.54 × √(0.8214/0.8501) = 47.71 m/s, checked by hand. |
| F3 segments push | Fixed | The "small" claim is withdrawn. The compressive forces are tabulated (−58 / −628 / −387 / −15 N). The `seg_no_push` variant counts the clip's work, with residual ≤ 5.46 mJ (study §7). The effect on η is ≤ 0.0015. |
| F4 "BAL-03's peaks stand" | Fixed | Doc §8 and the report now say "neither confirmed nor bounded" and leave the question to BAL-04 / #14. |
| obs 1, 2, 4 | Addressed | Obs 1 is documented and run. Obs 2 is stated. Obs 4: the 400 gr modal peaks are refined over modes and dt (study §8: Tp 460.1, pin 810–813 N). They come from runs that end at BAL-03's end, so F1 does not touch them. |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The per-shot strain (acceptance line 4, the F1 fix) runs on a stretch table that is still a linear extrapolation in the region the nock visits. The guard does not see it, and a test asserts the bad run is fine.**<br><br>`build_wrap_table` computes the exact wrap only inside `band=(40, 15)`, that is s_pose(β) − 40 ≤ s ≤ s_pose(β) + 15, for every bow state with s_pose > 12 mm (β > about 0.55 mm). Every other cell is filled by linear extrapolation along s (`skipped 41819` of the grid with `s_min=-400`). So "extended to 400 mm forward" is exact only for β ≤ 0.55 mm.<br><br>After departure the string re-draws the bow (β 4–12 mm), and the table then reports a slack or barely stretched string where the true string is stretched by tens to hundreds of mm. With k ≈ 1 kN/mm per half, that is kilonewtons of tension the run never sees. The nock then coasts forward: the 250 gr nock travels from s −36 to −316 mm between 22 and 38 ms at about 18 m/s with T 1–2 N. The guard tests only s < s_min and β < β_min, so the run is reported "inside the tables".<br><br>**Consequence:**<br>- The 400 gr per-shot peak handed to BAL-04 (0.054 %) occurs after the run enters the bad region. Before it, the peak is 0.028 %.<br>- On a table computed without the band (19 s to build), the per-shot figures move:<br>  - 250 gr: 0.071 % / 13 becomes **0.086 % / ≥ 26** (not rung down; the residual guard trips at 88 ms).<br>  - 400 gr: 0.054 % / 25 becomes **0.033 % / 39**.<br>  - 154 gr holds: 0.0967 % / ≥ 67 against 0.096 % / 69.<br>  - Dry fire: the peak holds at 0.3065 %, and the count is 71 (stopped by the residual guard at 88 ms) against "≥ 26".<br><br>**Statements that are artefacts of the bad table:**<br>- the nock swings "58 mm (154 gr), 316 mm (250 gr), 220–400 mm (dry fire)" forward. With the exact table: −9.6 / −38 / −38 / −96 mm.<br>- "the dry fire cannot ring down… leaves the 400 mm table at 24 ms";<br>- "the audit's 400 gr 31 at 60 ms came from the meaningless extension; inside the table it is 25".<br><br>`test_ringdown_on_the_extended_table` asserts that the 250 gr run rings down "inside the tables", so it passes on the bad region.<br><br>**Required:**<br>- Build the ring-down table without the band forward of brace, or make the guard stop and flag on any state in a skipped or filled cell.<br>- Rerun study §5 and its convergence, and restate doc §7 / §8 and the BAL-04 handoff.<br>- Fix the test so that it fails on extrapolated geometry.<br>- Say how the per-shot count is closed now that the 154 / 250 gr and dry-fire runs reach the 19.6 mJ residual guard before ringing down. The residual does not shrink with dt, so it comes from the tables. | True δ (draw_force `_primary_wrap`) against the table δ, mm, at β 6.1:<br>- s −36: −0.55 vs −5.99<br>- s −58: +7.37 vs −5.76<br>- s −300: +189.9 vs −3.2<br><br>At β 0 the two agree (195.0 = 195.0 at s −300): my call matches the table's.<br><br>Along the branch's own runs, first state where the table misses a taut string by > 0.1 mm (t, s, β):<br>- 154 gr: 50.4 ms, −27.9, 3.4<br>- 250 gr: 17.6 ms, −35.2, 5.09; worst miss 207 mm<br>- 400 gr: 15.6 ms, −40.2, 6.36<br>- dry fire: 18.6 ms<br><br>Up to the first bad state: 154 gr 0.0962 %, 63 reversals; 250 gr 0.0714 %, 12; 400 gr 0.0276 %, 1 above half of the full-run peak.<br><br>Band-free table (s_min −150, all nominal), peak reversed / count / end:<br>- 154 gr: 0.0967 % / 67 / residual guard at 82 ms<br>- 250 gr: 0.0863 % / 26 / residual guard at 88 ms<br>- 400 gr: 0.0332 % / 39 / rung down at 104 ms<br>- dry fire: 0.3065 % / 71 / residual guard at 88 ms<br><br>Speeds at departure are unchanged to 1e-4 m/s. | Table vs truth: `python tools\truth.py`<br><br>Traces: `python tools\trace.py 250`, `python tools\trace.py 154 400 0`, then `python tools\along.py 154 250 400 0`<br><br>Count up to the first bad state: `python tools\cut.py`<br><br>Band-free reruns: `python tools\fullband.py -150 400 250 154` and `python tools\fullband.py -150 0`<br><br>All from `C:\PX2work\run\AUD-W2.scratch\bal11r2\`, with `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. |

## Checked and fine

- **Reproduction (C).** `python -m px2_twin.sims.shot_dynamics.losses_study <scratch>\study.txt --workers 4` regenerates `docs/ballistics/losses_study_frozen_2026_11_29.txt` **byte for byte**. Only the timing line differs (639 s against 537 s).
- **Off reproduces BAL-03.** Study §1: dv 0 and Δpeaks 0 at 154 / 250 / 400 gr and in dry fire.
- **`model.py` change (F).** It is one keyword, `s_min=-25.0`, in `build_wrap_table`, and the default grid is identical. No existing test, threshold or check is edited. The residual guard uses BAL-03's own 0.1 % of E.
- **Efficiency results (acceptance lines 1–3).** They are unchanged from submission 1, which audit #1 verified term by term: η 0.869 → 0.850 at 154 gr, 6.07 J unexplained. They come from runs that end at BAL-03's end, before any run reaches the bad table region (first bad state ≥ 15.6 ms; t_stop ≈ 11–12 ms). F1 does not touch them.
- **Strain peaks at 154 gr and in dry fire.** They come in the first milliseconds, well inside the valid region, and hold on the band-free table (0.0967 % and 0.3065 %).
- **Chronograph section (line 6).** The overlap band and the static measurements it requires were re-derived by hand from study §6. "Mid ≈ 20 % less" checks: √(0.54 / 0.85) = 0.797.
- **No-push string (F3).** The clip's work is integrated and the residual stays ≤ 5.46 mJ. A −140 mJ clip at 250 gr is counted, not lost.
- **Package tests.** `python -m pytest -q -p no:cacheprovider px2_twin/sims/shot_dynamics/` on WINDER: exit 0, no failures.
- **Provenance (H).** Labels are `simulated` / `assumed` throughout, and "validated" appears only in negation.

## Observations (do not change the verdict)

1. **Re-draw after departure.** With exact geometry the overshooting string re-draws the bow: β reaches 7.8 / 11.9 / 21.7 mm at 400 / 250 / 154 gr and 69 mm in dry fire. This is the model's own physics in plan view, but it is a large excursion. A dry fire that re-draws the bow to near full draw deserves a sentence in the doc once F1 is redone.
2. **Residual guard as the stopping rule.** On the band-free table, three of four runs end at the 19.6 mJ guard rather than by ringing down, and the branch's nominal 154 gr run ends at 18.46 mJ. The per-shot counts are then lower bounds set by the tolerance, which is a weak way to close a fatigue count.
3. My band-free table still has 2116 cells filled by the wrap routine's own no-tangent fallback (`filled 2116`). I did not check whether my reruns visit them, so my corrected numbers are indicative, not a replacement.

## Not checked, and why

- **Full suite.** Not rerun, given the Winder load note (one pytest at a time; 55 min). The builder reports 528 passed at cb436bca. The only later commits touch `ops/reports/` (verified with `git diff --stat cb436bca HEAD`). I ran the package tests only.
- **CAD.** Not opened (not a CAD task). The pin and masses come from BAL-01 as cited.
- **The 250 / 400 gr low- and high-loss rows, the EA sweep and the no-push rows** were reproduced only through the study rerun, not independently.
- **Segment, mode, element and dt refinement of my band-free reruns.** Not done: that is the rework's job.
- **Whether a real string forward of brace hits structure** (rail front, cams) before the plan-view geometry stops it. Not checked against the CAD.
- **No measurement exists**, so nothing here can be called validated.
