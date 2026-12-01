# Audit BAL-03 #3 — PASS

Branch `task/BAL-03`, commit `63c71c90875199ef2f4795097ab392acdd9527b5` (base `cdbfd11d9284`; rework diff `89e54842..HEAD`), audited 2026-12-01 on WINDER by AUD-W. This is a re-audit after BAL-03.1 and BAL-03.2. Commit identities: all 24 commits ahead of origin/main are px2-winder@users.noreply.github.com (`git log origin/main..HEAD --format='%ae %ce'`). The branch merges cleanly onto origin/main as fetched at the time of the audit (`git merge-tree --write-tree origin/main HEAD`).

Every number here is `simulated` (on the twin, with E, masses, EA, ζ and friction `assumed`) unless marked otherwise. Figures marked "auditor" come from my scratch runs on the builder's model. They are not audited. Scratch: `C:\PX2work\run\AUD-W.scratch\bal03r3\`. Scripts: `window.py`, `ea75dry.py`, `snapdt.py`, `engine3.py <preset>`, each with a `.log` beside it. Run them from the clone root with `PYTHONPATH=<clone>` and the task's python.

## What it has to do (A.1, my words)

This is unchanged from audits #1 and #2. The model integrates the shot in time from sear release to bolt departure. The limbs and cams are slaved to β on draw_force's static family, which is solved with the string bent at the nock. At release the string moves from the nut onto the nock and pushes the bolt along the rail.

- **Outputs:** bolt speed, time to exit, primary tension per half, cable tension per cable, and axle/pin and clamp loads, against bolt mass (154 / 250 / ~400 gr) and EA (75–1200 kN). Each peak comes with where in the stroke it occurs, plus the energy left in the bow at exit for BAL-04.
- **Start:** the nut-held latched state on the STR-11 build string (19.567 J rigid at E 35; 19.512 / 19.458 / 19.351 / 19.140 J unstretched at EA 600 / 300 / 150 / 75 kN). In the engine it starts from the nut-held state of the preset's own string.
- **Nock width:** an input with its provenance.
- **Energy and convergence:** energy closes within a stated tolerance. Every solver step is halved twice.
- **BAL-02:** agreement with BAL-02 as merged within 5 %, or the difference explained term by term.
- **Other inputs:** crossbow mass 1880.79 g, and the calibration namespace.
- **What rework 3 had to fix:**
  - Audit #2 F1: report the release snap with its place in the stroke.
  - Audit #2 F2: stop publishing the near-brace jolt of the held bow mass as a load, or remove it.
  - Audit #2 F3: name BAL-11 for limb modes, string mass and axle friction.

## Assumptions: mine vs the builder's

The tables in audits #1 and #2 stand. The one row that changed in rework 3:

| Item | Primary source | Builder (rework 3) | Agrees? |
|---|---|---|---|
| Bow mass referred to β near brace | Physically finite at brace: the cam and tip move a finite amount per mm of β (audit #1 estimate ≈ 64 g, both sides, from axle 0.575 mm and cam 0.0133 rad per mm of β) | Σ m\|dx/dβ\|² over BAL-01's bodies with β-derivatives of the family's poses (`referred_bow_mass_beta`, local quadratic ±1 mm of β): 62.094 g at brace, 159.99 g at full draw. It is within 1 % of BAL-01's m_bow/(dβ/ds)² from 5 mm of draw on (test) | yes. Same bodies and terms as BAL-01's `virtual_mass` (limb_free distributed, limb_tip_rigid, tip_rest, cam with I_com = I_axle − m c², string_secondary span + wrap). Past brace μ is held at μ(0), continuous |

## Earlier findings

| Audit | # | Status | Evidence |
|---|---|---|---|
| BAL-03.2 | F1 release snap dropped by the stop window | **fixed** | `stroke_peaks` / `stop_peaks` with `_t_ms`, `_draw_mm` and `peak_phase` in ShotResult, ShotRow and the CSV; doc §4 has the snap table. Auditor, 1200 kN 400 gr: snap Ts / pin / clamp 689.4 / 1173.0 / 1113.9 N at 1.097 ms, nock 145.2 mm, against stop 624.3 / 936.8 / 681.7 (= doc). The snap holds with dt 1 / 0.5 / 0.25 / 0.125 µs (pin 1172.1 / 1173.0 / 1173.1 / 1172.9 N), with the wrap grid at 0.25/0.5 (1173.0), with the fit window 0.5 / 1 / 2 mm (300 kN 400 gr clamp 590.9 ×3), and with the draw step (590.9 / 591.1 / 591.1, convergence file). Over all 51 sweep rows and 5 loads, every run maximum equals max(stroke, stop), so `peak_phase` is consistent (`window.py` checks 9 cases; the CSV scan below covers the rest). The "every bolt run peaks at the stop" and "not loads" sentences are gone. |
| BAL-03.2 | F2 run maxima carried the jolt | **fixed for every quoted design load; one residual, observation 1** | Dry-fire clamp run maximum 2036.3 / 2036.0 / 2036.0 N at draw step 0.5 / 0.25 / 0.125 (it was 3989 / 8325 / 9375). The cable minimum over the sweep is +3.3 N (CSV `Ts_min_N`). Ts_min is 3.2–3.5 N at the 400 gr / stiff-string cells under every variation I ran. Stop peaks at 154 gr converge to 0.1 % (Tp 1114.2 / 1114.7 / 1114.7 N). The convergence regeneration is identical except the timing lines (see "Checked and fine"). |
| BAL-03.2 | F3 BAL-04 named for limb modes | **fixed** | `grep -n BAL-04 docs/ballistics/{shot_dynamics,efficiency_evidence,shot_energy}.md`: every remaining hit is a legitimate BAL-04 reference (after-shot loads, §5). BAL-11 appears 8 / 1 / 1 times. `ops/decisions/BAL.md` 17:52:00 supersedes 16:02:29 without editing it. `NOT_MODELLED` in `sim.py` names BAL-11. |
| BAL-03.1 | F1–F4 | still fixed | Engine frozen: E_shot 18.712 J nut-held, 57.191 / 46.496 / 37.347 m/s, dry 145.863. Both checks PASS: 0.16 mJ against 18.71 mJ, and −1.98 %. Cam inertia in Ts / pin / clamp is unchanged in form. Draw step and wrap grid are still halved twice (convergence file). The "upper estimate" wording and the BAL-06 band are still in place. |

## Findings

None that change the verdict. Observation 1 below is a real defect, but it is confined to one cell of the sweep and one sentence on a quantity no part check uses. Audit #2 classed the comparable doc-wording error about a pre-brace maximum (its observation 3) as an observation, and I treat this one the same way.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| – | – | – | – |

## Checked and fine

- **Reproduction (C).** `python -m px2_twin.sims.shot_dynamics.study a.txt b.csv` took 6 min 53 s. The study text is identical to the committed one except the timing line (`# 460 s` against `# 411 s`), and the sweep CSV is byte-identical (`cmp`). `--convergence` is regenerated in scratch; see the line at the end of this section.
- **Engine.** Frozen preset: 57.191 / 46.496 / 37.347 m/s, dry fire 145.863. `shot_dynamics_energy_conserved` PASS at 0.16 mJ; `shot_dynamics_vs_energy_balance` PASS at −1.98 %. As-built preset: 18.770 J, 57.293 / 46.514 / 37.307 m/s, dry fire 147.48, 0.07 mJ, −2.08 %. Its 400 gr clamp is the snap, 581.2 N at nock 144.9 against 534.0 at the stop. All of this matches the report (`engine3.py frozen_2026_11_29`, `engine3.py asbuilt_2026_12_01`, 68 s and 63 s).
- **The kinematic μ (A, D).**
  - Fit half-window 0.5 / 1.0 / 2.0 mm of β (a numerical parameter the convergence study does not vary): μ at brace 62.238 / 62.094 / 62.271 g (±0.3 %).
  - Quoted run maxima: 154 gr Tp 1115.2 / 1114.2 / 1114.9 N, pin 1953.4 / 1950.6 / 1953.2. Dry fire 300 kN clamp 2037.2 / 2036.3 / 2036.9. 400 gr snap clamp 590.9 ×3. Speeds within 0.02 m/s. Every quoted load holds within 0.2 % (`window.py`, 50 s).
  - Energy residual ≤ 0.83 mJ at 1200 kN dry fire against a tolerance of 19.6 mJ; ≤ 0.02 mJ with a bolt.
- **Time step at a stiff string.** The doc halves dt at 300 kN. I did it at 1200 kN, where the snap is quoted as 2.0× #14. At 400 / 154 gr, v and every quoted peak hold to 0.1 N over dt 1 → 0.125 µs. In the 1200 kN dry fire the stop values hold (Tp 3561.1 / 3560.6 / 3560.6 / 3560.6 N) (`snapdt.py`, 81 s).
- **Package tests.** `python -m pytest -q -p no:cacheprovider px2_twin/sims/shot_dynamics/test_sim.py`: 11 passed (2 min 42 s).
- **Gaming (F).**
  - The rework diff adds two tests and removes no test line. No threshold, check limit or tolerance changed (`git diff 89e54842 HEAD -- px2_twin/sims/shot_dynamics/test_sim.py | grep '^-'` is empty; no change under `tests/`, `px2_twin/core` or `ops/run` in the rework commits).
  - The conservation tolerance is still 0.1 % of E. Residuals are 1–2 orders of magnitude under it, so it is not tuned to the limit.
  - The `mu_source="held"` path is kept for comparison only. The plugin and the study use "kinematic".
- **Peak bookkeeping.** In all 51 sweep rows × 5 loads the run maximum is max(stroke, stop). Only one stroke peak that is not the snap ever beats its stop value: 75 kN dry fire, limb end (observation 1).
- **BAL-02 term by term**, the crossbow mass, the nut-held start, both length conventions, bolt masses side by side, calibration and tip mass: unchanged since audit #2, and the study reproduces them.
- **Provenance (H).** Masses are `assumed` (BAL-01), the kinematics and every output are `simulated`, and efficiency is called an upper estimate. Nothing is called validated.
- **Line endings.** model.py went from CRLF to LF in the rework. `.gitattributes` is `* -text`, so no file is converted. CORE-03 moved files to LF for the same reason. This is cosmetic, but it inflates the raw diff (1877 lines; 161 ignoring whitespace).
- **Convergence regeneration.** `python -m px2_twin.sims.shot_dynamics.study --convergence c.txt` took 4 min 52 s. The output is identical to `docs/ballistics/shot_dynamics_convergence_frozen_2026_11_29.txt` except the per-block timing brackets and the total time. Draw step 0.5 / 0.25 / 0.125 with the wrap grid: μ at brace 62.094 / 62.143 / 62.142 g, 154 gr Tp 1114.2 / 1114.7 / 1114.7 N, dry-fire clamp 2036.3 / 2036.0 / 2036.0 N. The dry fire at brace with the finest wrap grid gives Tp 1611.6–1633.5 N, inside the stated 1600–1650 N band.

## Out of scope / observations (do not change the verdict)

1. **One residual near-brace artefact is still published, and one doc sentence calls it a load.**
   - **The defect.** The stroke peaks within about 0.01 mm of β before brace ride on the one-sided pose and μ fits there. They move with the draw step and the fit window. Doc §7 says so, but it also says they "are never the run maximum", and the report repeats that. In the 75 kN dry fire the limb-end run maximum is such a peak: 869.1 N at β 0.005 mm, 17 mm of nock before brace, against 823.4 N at brace.
   - **Auditor measurements of that cell:**
     - Draw step 0.25 / 0.125 mm: stroke 348.6 / 290.5 N, so the run maximum becomes the brace value, 822.9 N.
     - Fit window 0.5 mm at the nominal step: 1558.9 N, and the clamp stroke rises to 1181.8 against 888.0 at brace.
     - Fit window 2 mm: 275.3 N.
   - **What is wrong as a result:** the CSV `limb_end_run_N` = 869.1 in that row is 5.6 % high, and doc §4 ("In the 75 kN dry fire the limb-end stroke peak (869 N at 7.28 ms, 17 mm before brace) passes the stop value at brace") is a numerical artefact stated as physics.
   - **Same artefact in the published fields.** The `stroke_peaks` fields of every dry-fire row (engine included: pin 1088.5 N on the frozen preset) are of the same kind: 1239 / 1100 / 1071 N with the draw step; 1239 / 1146 / 1059 N with the fit window 1 / 0.5 / 2 at 300 kN.
   - **Why it does not change the verdict:** no table in §4 or §6, no #14 / clamp comparison and no engine row's run maximum uses these values. Each is below its stop value by a factor of 1.5–2.6, except that one cell, whose quantity is not part of any part check.
   - **Fix, for the lane when it next touches the plugin** (or BAL-11): delete the §4 sentence and the "never" claim, and either flag `stroke_peaks` as unconverged within ~1 mm of β of brace or exclude that window from the stroke split.
   - Reproduce: `PYTHONPATH=<clone> python C:\PX2work\run\AUD-W.scratch\bal03r3\ea75dry.py` (111 s) and `window.py`.
2. **The fit window is not part of the convergence study.** `POSE_FIT_BETA_MM` (±1 mm of β) sets μ(β) and the pose derivatives. The quoted loads hold within 0.2 % over 0.5–2 mm (above), so nothing quoted depends on it. Observation 1 is where it does. Adding the window to `--convergence` would have shown observation 1.
3. **Ts minimum 3.3–3.5 N** in the 400 gr and stiff-string cells. It is positive in every variation I ran, so the "cable stays taut" claim holds as written. The margin is small, though, and it rests on instant release and a lumped string. If BAL-11's string mass or TRIG's finite release changes the slack phase, the cable-slaved kinematics are the first thing to recheck.
4. **BAL-08's nock (equivalent kink 0.585)** is still unmerged. The snap rows must be rerun when it lands, as the report says.

## Not checked, and why

- **Full suite.** Not run. Three other `pytest -q` runs were active on Winder (plus two TRIG studies and the convergence regeneration), and the run notes ask for one pytest at a time. The suite takes about 60 min there. The builder's "494 passed" at c66564e is unverified by me. The package tests (11) pass, the rework touches only `px2_twin/sims/shot_dynamics/`, BAL docs and the report, and the merge with origin/main is clean.
- **Viewer and timeline playback.** No adapter yet (CORE-31). Not rendered.
- **Whether the snap's height is realistic.** It comes from instant release and a massless (lumped) string, as the doc says. BAL-11 and TRIG own that.
- **Limb modes, hysteresis, bore friction in the dynamics, y/z motion, and dry fire past brace** belong to BAL-11 and BAL-04, as in audits #1 and #2.
- **An independent dynamics code.** I checked the kinematic μ against BAL-01's quotient (test and study §2), by varying the fit window, and against audit #1's hand estimate. The motion itself rests on audit #1's limit cases and on the builder's reproduction of BAL-02's reference.
- **cad_baseline preset.** Not run through the plugin.
