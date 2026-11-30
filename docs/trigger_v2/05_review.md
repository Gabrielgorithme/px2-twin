# PX2 Trigger & Latch v3 — independent review (Gates 3–4)

2026-11-30, reviewer agent. Everything below was re-run on Gabriel's PC (runner, venv) into `audit_out/review_runs/` and `audit_out/review_checks/`, or locally on the same code and data where stated. I did not reuse the designer's numbers. Commands are run from `DigitalTwin\`, with `PY=C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Reviewer scripts are in `docs\trigger_v2\viz\review\` (`R\` below).

**Verdict: do not release to CAD yet.** The geometry reproduces exactly: the spec regenerates bit-identical, and my 66 corner runs match the designer's to 1e-15 mm. Five items fail the frozen rules or the brief as written. None of them needs a new concept.

## Blocking items

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| B1 | **IF-1: the CAD midarm eye stops the nut from closing.** The export has the eye (R 3.97 toward the nut, growing to R 4.3–5.4 at 130–150°, y −2…3) in the nut's band. It overlaps the nut by 1.56 mm² at the rear stop. The twin models a R 3.0 rear bushing there instead. | Eye circle added, closer kept: R ≤ 3.3 no change; R 3.4 push 3.0° (R12 ≥ 12); R 3.5 interference 0.30 mm; **R 3.97 no capture at μ 0.05 and 0.15** (nut stops at +9.5°). With the eye only (no closer in the band), nothing closes the nut. | `%PY% R\if1_eye.py audit_out\review_checks\if1_eye_radius_sweep.json sweep` |
| B2 | **R9a is checked only on the flat land.** The rule says "on the real edge break / land". At μ 0.30 (and μ 0.15 at the preset step) the tail dowel rolls over the stoned R0.1 blade spine for 7–9 trigger steps under the full latched N_st. | Ø2 on R0.1, 5.4 mm: **3725 MPa at 517 N, 4013 at 600 N**. Edge break 0.05 (in band): **5545 MPa**. R0.2: 2964. Allowable 3000 (D6). Converged at the fine step (172 N on the spine at μ 0.30). | `%PY% R\handcalc_review.py audit_out\review_runs\fine audit_out\review_checks\handcalc_review.json` |
| B3 | **R9c, nut blade: the pocket is open at its outboard end.** The generator ends the insert 0.05 inside R8, so there is no 7075 wall beyond it. During the creep the dowel slides inward (−0.01 mm, onto the inboard wall: fine). At release it leaves outward over the catch edge, so friction drags the insert toward the open end with the bond alone holding it. | 0.30 × 922.7 N / 20.1 mm² = **13.8 MPa > 10**. "✓ with end wall" holds in one direction only. | same as B2 (`R9c_nut_blade_release`) |
| B4 | **R14 is not met, and the two-level check can't show it.** The break angle at μ ≤ 0.15 jumps with the step, non-monotonically. | Nominal μ 0.15: 3.375° (0.125° and 0.0625°) → **2.656°** (0.031° and 0.016°). mc777_16 μ 0.05: 2.25 → **1.875°** (< 2°). mc777_190 μ 0.15: 2.25 / 2.81 / 2.28 / 2.25. My worst 20: **17/20 FAIL**, both directions: mc777_131 goes 2.50 → 3.69° and R4 0.52 → 0.34. μ 0.30 converges smoothly. | `%PY% R\step_study.py audit_out\review_checks\step_nominal.json nominal` |
| B5 | **R8 at 600 N (D5 says "all at 517 and 600 N").** | True 600 N run, nominal μ 0.15: **31.5 N > 30**. μ 0.30: 42.7 N, and 4/300 MC instances scale above 45 N. | `%PY% R\not_modelled.py audit_out\review_checks\not_modelled.json` |

## Per rule (worst case over corners + 300 instances × μ 0.05 / 0.15 / 0.30, preset step)

| Rule | Limit | Designer | Reviewer | |
|---|---|---|---|---|
| R1 | ≥ 1.0 | min 1.14 | min 1.137, 900/900 | agree |
| R2 | ≤ 0.5° | n/a (cylinder on flat) | n/a in 2D; the 3D version (tilt along the dowel) is in R9a below | agree |
| R3 | 0.8–1.0 | 7/300 out (0.747–1.039) | 4/300 out (0.803–1.018), same instances at every μ | agree: FAIL, ~1.3 % yield loss |
| R4 | ≥ 0.3 (D10) | μ.30: 10/300, min 0.282 | μ.30: **15/300**, min 0.260 (converged 0.284); μ.05/.15: 0 | agree FAIL at μ 0.30. D10 window: see below |
| R5 | ≥ 1.5 / backing ≥ 1.0 | ✓ | audit: nut 3.44, nose dowel 2.99, tail dowel 1.90, trigger 3.29; backing 1.2 (generator) | agree |
| R6 | −5…−2, never > 0 (D11) | ✓ | latch −4.92…−4.25, 900/900; never > 0 inside the 50 % window | agree within D11. Beyond it see below |
| R7 | 2–4, ≥ 1.5 | μ.30: 11/300 at 4.125 | μ.30: **13/300**, max 4.25; with B4, low-μ values are uncertain to ±0.9° (1.875° seen) | FAIL |
| R8 | D5 | ✓ at 517 N | 517 N ✓ (17.3–19.5 / 25.5–29.0 / 33.6–39.5); **600 N ✗** (B5) | disagree |
| R9a | ≤ 3000 | 1879 / 1363 uniform | flat land agrees; spine **4013** (B2); with axis tilt **3100–4000 / 2760–3440** for 2–5.6 mrad (plate holes ±0.02 + H7/h6, RSS 5.6 / 4.9 mrad), not computed by the designer | disagree |
| R9b | ≤ 250 | 103 / 38 / 23 / 88 | same script, same numbers | agree |
| R9c | ≤ 10 | ✓ with end wall | trigger 4.5 ✓; **nut 13.8 at release, open end** (B3) | disagree |
| R9d | SF ≥ 2 | cheek 149 (3.4), tail 65 (7.8), lock pin 188 MPa | same; lock pin 215 MPa from 3.27 N·m cheek torque (hardened pin, fine) | agree |
| R10 | ≥ R1.05 | ✓ | `--tool-r 1.0`: fill near contacts 0 / 0.12 (sear dowel junction) / 0 mm², no neighbour overlap | agree |
| R11 | ≥ 1.5 | 1.73 / 1.55 / 2.48 / 1.80 | 1.728 / 1.548 / 2.482 / 1.798 | agree |
| R12 | interf 0, push ≥ 12 | push ≥ 21.9 ✓, squeeze 26 % | push ≥ 21.9; string squeeze 0.031–0.039 mm in **77/300**; IF-1 (B1) | FAIL as written |
| R13 | ≥ 0.5 | open (CAD items) | MidPlateV2 overlaps (P2: 168 mm² trigger, 89 mm² cheeks, nose dowel 7.1 mm² → P3); TriggerSpringSupport **0.386**; midarm: nut 1.56 mm² (IF-1), finger blade 25 mm² (IF-2, plus 1.7 mm² at the new 5.2° cocking angle) | agree: open |
| R14 | identical | nominal ✓, 7/20 worst ✗, "conservative" | **17/20 ✗, both directions**; nominal not converged at μ 0.15 (B4) | disagree |

Full twin (`px2_twin.cli run`, μ 0.05 / 0.15 / 0.30): every latch check PASS, break 2.375 / 3.375 / 3.875°, pull 18.6 / 27.7 / 37.3 N. Hertz WARN is the legacy formula. `latch_audit --tool-r 1.0` (renders `audit_out/review_audit/`, looked at): at pre-break the Ø2 dowel sits on the blade spine (trigger corner 0.00 mm, B2). `--tol` (brief Gate 3, not reported in 03): capture and release 33/33. Within ±0.05, the opposed sear/trigger z pair gives **R3 1.034**. Trigger stop ±1° gives **R3 0.625 / 1.125** and **hold −5.27°** (R6). At ±0.15: break 4.375°, hold −5.58°. 7/33 not converged.

## Challenge answers

- **R4 / R6 window (D10/D11).** From the saved trajectories (`R\window_analysis.py`). All 33 corner cases at μ 0.30 pass at 50 % (min 0.305) and **fail at 60 %** (min 0.187). At 75 %, R4 fails 14/33 at μ 0.05 and 33/33 at μ 0.30. In the MC, R4 at 60 % fails **50 / 171 / 292 of 300** at μ 0.05 / 0.15 / 0.30, and at 75 % 214 / 269 / 294. R6 stays ≤ −2.0° up to 75 % except 12/300 at μ 0.30. In the last 10–25 % the hold reaches **+2.6…+10.1°**, so the sear is held by friction alone (at 90 %: 88 / 241 / 277 of 300). A window is defensible because every sear must roll off. **50 % is not:** it is the largest fraction the design passes, and nominal μ 0.30 sits on it (0.331). A physical definition would be "while the contact is on the flat", with the spine Hertz-checked (B2) and the friction-only hold stated as accepted behaviour.
- **Window-edge interpolation (D10).** Against finer steps at μ 0.05 / 0.30 it reads 0.566 / 0.331 vs 0.569 / 0.342 converged: within 0.011 mm and on the safe side. It is fine. The non-converged break that sets the window edge is the real error (B4).
- **Tolerance bands (D12).** Optimistic for a Genmitsu 3030 with a Ø2 end mill in 7075: ±0.02 on outline and hole position is the machine's repeatability, not its accuracy, before cutter deflection. I reran 300 × 3 μ with outline ±0.05, pivot holes ±0.04 (part and plate) and dowel seats ±0.03 (`R\gate3_wide.py`, seed 778, `audit_out\review_runs\wide.jsonl`). Capture and release stay 300/300 at every μ, R1 ≥ 1.013, push ≥ 21.8°. But **R3 fails 43/300** (0.687–1.086), R6 3/300, R7 38/300 at μ 0.30 (1.625° min at μ 0.05), and R4 43/300 at μ 0.30. Instances failing any geometric rule: **45 / 43 / 94 of 300** (μ 0.05 / 0.15 / 0.30), against 4 / 4 / 29 with D12. R3 is the yield driver: verify the real hole-position accuracy on a test plate before trusting D12. Two 2.4 mm "interferences" (mc778_36 / 61, μ 0.30) are the same `reset()` artifact as mc11_93 (checked mc778_61 with `R\post_shot.py`). Insert faces ±0.08 and edge break 0.05–0.20 are reasonable for engrave + file.
- **Not modelled.** Trigger spring ±20 % changes the pull by ±0.8 N; sear spring ±20 % has no effect on capture or break. A true 600 N run scales N_ns / N_st linearly (922.7 / 214.6 N) and breaks R8 (B5). Insert thickness (blade ±0.02) and dowel m6 (≤ 0.004 radius) are small next to the ±0.08 face band. Plate parallelism / y-play is not in the 2D twin; its effect is the tilted line contact in R9a.
- **IF-1.** Yes, conclusions change: see B1. Capture depends on what is in the nut's band at the rear pin. The eye must be relieved to ≤ R 3.3 there, or the nut needs a relief.
- **mc11_93 start-up.** I agree it is an artifact. `reset()` opens the nut quasi-statically and wedges at μ 0.30 (nut 5.85°, trigger 6°). The end state of a real shot with the trigger let go (the end of `auto_test`, not framed) is the normal open state at every μ: nut 36.1°, sear −31.2°, trigger 0.5°. Reproduce with `R\post_shot.py`.
- **R14 failures "conservative".** I disagree; see B4. Only the 0.33° minPush mismatches are harmless (limit 12° / 16.7°).
- **Hand calcs.** Hertz lengths 6.4 / 5.4 mm are right. The 600 N scaling is linear (checked with a true 600 N run). Lock pin: agree. Bond: wrong at release (B3). D18 web: no new envelope overlap; drawn with lines, fine.
- **Buildability.** Drawable with lines and arcs except two features. (1) The trigger's "today's outline minus the swept sear + 0.3" is a boolean, not a sketch: give it as arcs. (2) The 0.06 closer set-back is generated as a graded blend over 8 masks, not an offset face. Make it a plain 0.06 offset and re-run. Also: the trigger blade pocket spans the TriggerLeft/Right split, so engrave and file it with both halves pinned together. Drill the three sear plates for the Ø1.5 lock pin as one stack. 1.75 mm cheeks need facing from 2 mm stock.

## Also found
- `gate3_tolerance.py` uses `multiprocessing` "fork", which does not exist on Windows. Wrapper: `R\gate3_win.py`, same CLI.
- The PC venv had no `matplotlib`, so `latch_audit` (renders) could not run on the PC as the brief asks. Installed it, plus `imageio-ffmpeg` and `pillow`.
- `pytest -q`: 29 pass. The spec regenerates with Hausdorff 0 (`R\regen_spec.py`).

## Visuals (`docs/trigger_v2/viz/`, rebuild from the run files; schema in `viz/README.md`)
All drawn from saved twin runs: Frame B, to scale, 10 mm / 5 mm scale bars. Geometry comes from the generator, the CAD snapshot and the envelope export; nothing is invented. Rebuild from `DigitalTwin\` with `%PY% docs\trigger_v2\viz\<script>`. The dense runs come from `%PY% R\fine_runs.py audit_out\review_runs\fine`.
- `hero_1080x1350.mp4`, `hero_1080x1080.mp4`, `hero.gif`: one nominal cycle at μ 0.15 (12 s loop): cocking, closer, latch, slow pull, release, with live N_ns / N_st / pull and steel inserts. The only tweens are the latched hold and the loop seam. `hero.py audit_out\review_runs\fine\v3_fine_mu0.15.json.gz audit_out\viz\hero`
- `ghosts_mu0.15_1080x1350.mp4` (+ `_latched` PNG): all 300 MC instances at μ 0.15 as ghosts on one shared trigger angle, nominal on top, ×8 inset of the sear–trigger contact. `ghosts.py audit_out\review_runs\mc777 0.15 audit_out\review_runs\fine\v3_nominal_mu0.15.json.gz audit_out\viz\ghosts`
- `dashboard_1080x1350.png`, `dashboard_build_1080x1350.mp4`: R3 / R4 / R7 / pull for 900 runs against their limits (517 N; see B5 for 600 N). `dashboard.py audit_out\review_runs\mc.jsonl audit_out\viz\dashboard`
- `before_after_1080x1350.mp4` (+ `_latched` PNG): today's NutV2 / Sear / Trigger (`frozen_cad_nut_z16`) against v3, synced on each design's creep, with corner distances and closer interference. `before_after.py audit_out\review_runs\fine\z16_nominal_mu0.15.json.gz audit_out\review_runs\fine\v3_nominal_mu0.15.json.gz audit_out\viz\before_after`
- `scrubber.html`: self-contained frame-by-frame scrubber of the hero run. `scrubber.py audit_out\review_runs\fine\v3_fine_mu0.15.json.gz audit_out\viz\scrubber.html`
- Data layer: `README.md` (run-file schema), `load.py` (`load.py index audit_out\review_runs audit_out\review_runs\index.csv`), `scene.py`, `style.py`. The 1080×1080 versions of every clip (and all intermediates) are in `audit_out/viz/`.
