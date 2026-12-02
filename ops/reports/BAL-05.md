# BAL-05 Bolt behaviour on the rail
Branch `task/BAL-05`, rework 3, after audit BAL-05.3 (SUP 04:05: narrow fix of F1 only). 2026-12-02, WINDER, lane BAL, fourth session. 4 commits in this rework (`da4b18e`, `c35b4d6`, the wip note, `f4463e7`) plus this report.

## Result

**Changed in this rework (audit BAL-05.3 F1):**
- `pitch_run(slack=, slack_T_N=1 N)` makes BAL-03's slack windows explicit. Where the tension per half is ≤ 1 N the taut-string law is off (f = 0), and the cord's z is one of two stated bounds:
  - **hold**: the cord stays where it last touched the face; at re-tension the law takes it from there;
  - **rest**: the cord follows its rest z, so it re-tensions on its taut shape.
  - `slack="none"` reproduces submission 3 (study §3a row `sub3`, identical to the old numbers).
- `PitchResult.slack_runs` and `retension_dz_mm` record the windows and the dz at each re-tension.
- The study runs every compliant case under both bounds. New §3e gives the slack windows and the timing argument.
- The second pass now takes the tension from the same BAL-03 run as its force. The old mismatch was submission 3's B400 μ 0.3 anomaly (0.37 against 8.24 mm).
- 1 new test (`test_rail.py` now 12).
- Doc §0–§1, §3–§6 rewritten. The audit-3 doc and output are archived in `docs/ballistics/_archive/*_audit3.*`. Walls-cut proposal and B250 pick stand.
- Everything is `simulated` on `assumed` inputs.

| | B154 7075 | B250 Ti | B400 steel |
|---|---|---|---|
| speed, frictionless (BAL-03, 19.567 J) | 58.40 m/s | 47.44 | 38.06 |
| string-on-wall friction, walls as drawn, μ 0.1 / 0.2 / 0.3 | 0.074 / 0.148 / 0.222 J | 0.064 / 0.129 / 0.193 J | 0.054 / 0.108 / 0.162 J |
| wall term in speed | −0.11 / −0.22 / −0.33 m/s | −0.08 / −0.15 / −0.23 | −0.05 / −0.11 / −0.16 |
| walls drawn, total speed cost, bound rest | −0.12 / −0.23 / −0.35 | −0.08 / −0.16 / −0.24 | −0.05 / −0.11 / −0.16 |
| walls drawn, total, bound hold (landing friction not converged) | −0.14 / −0.43 / −0.76 | −0.19 / −0.27 / −0.31 | −0.15 / −0.12 / −0.18 |
| walls cut: speed cost (floor only), hold / rest | −0.012…−0.035 / −0.040…−0.123 | −0.011…−0.034 / −0.030…−0.090 | −0.012…−0.036 / −0.023…−0.068 |
| **walls cut, no spring**: front / rear lift, θ exit (μ_nock 0.02–0.3), hold / rest | 0.267 / 0.017, +0.50° / 0.144 / 0.000, +0.25° | 0.239 / 0.009, +0.44° / 0.130 / 0.000, +0.22° | 0.305 / 0.006, +0.55° / 0.174 / 0.000, +0.28° |
| **walls drawn, no spring**: tail (rear) lift at μ_nock 0.02 / 0.1 / 0.2 / 0.3, hold | 0.34 / 2.23 / 4.78 / 7.46 mm | 0.55 / 3.31 / 6.93 / 8.94 | 0.49 / 3.01 / 6.11 / 8.24 |
| same, rest | 0.09 / 0.15 / 0.15 / 0.15 | 0.14 / 0.27 / 0.27 / 0.27 | 0.19 / 0.40 / 0.40 / 0.40 |
| walls drawn: tang root static at μ_nock 0.1 / 0.2 / 0.3, hold (×2 vs yield); rest | 118 / 165 / 202 MPa (405 vs 503); 47 | 90 / 132 / 154 (309 vs 880); 70 | 105 / 153 / 186 (**373 vs 350**); 92 |
| buckling λ pitch at EA 150 / 300 / 600 kN | 5.06 / 3.67 / 2.52 | 6.24 / 4.10 / 2.83 | 10.2 / 6.81 / 4.74 |
| tang ×2 (whole) at EA 150 / 300 / 600 kN, vs yield | 110 / 161 / 266 of 503 | 130 / 212 / 339 of 880 | 166 / 258 / **388 of 350** |

**Findings**

1. **Walls cut: the bolt stays on the trough without the spring, under both slack bounds.** Rear ≤ 0.017 mm; nose 0.13–0.17 mm (rest) to 0.24–0.31 mm (hold) at the guide front; exit +0.22 to +0.55°. Same for μ_nock 0.02–0.3. Tang ≤ 92 MPa static.
2. **Walls as drawn: undetermined by this model.** BAL-03's string is slack for 1.2–1.4 ms right after the snap (B154 1.08–8.27 mm, B250 1.34–9.29, B400 1.63–10.17), while the wall tops raise the string's rest z by 0.71–0.90 mm. Where the cord is when tension returns decides everything:
   - **rest** (it re-tensions on the wall tops): tail ≤ 0.40 mm, nose ≤ 0.28 mm, exit −0.14 to −0.51°, tang ≤ 92 MPa. The bolt stays down.
   - **hold** (it stays where it touched the face): it re-tensions 1.13–1.34 mm under its wall-top rest, the face slips at μ_nock F (22–68 N), and the tail is thrown 2.2–8.9 mm at μ_nock 0.1–0.3, above the walls; the string can leave the tang face.
   - Neither bound can be argued from the numbers available: re-tension takes 76–140 µs and the wall-top span settles in 29–41 µs, so the massless law is fair once tension is back, but the cord's z at that instant depends on 1.2–1.4 ms of slack-cord motion that no model here carries (doc §0.3, study §3e). Both bounds are converged (dt, contact k).
3. **Moment sign.** Walls cut: nose-up over the whole stroke (both bounds). Walls drawn: rest, nose-up to the slack onset (1.1–1.6 mm), then nose-down from re-tension (8.3–10.2 mm) to exit; hold, nose-up to 10.7–12.8 mm, then mostly nose-down to 110–142 mm, then alternating as the thrown bolt rocks.
4. **The BoltSpring.** It is over the bolt for the first 7.5 mm of travel only, and as drawn carries 0 N in every run (both bounds, k 5 and 50). Under hold the tail peaks at 35–74 mm, where no spring at its present place can act; under rest the tail needs no spring. Preloads do not help in any case (walls cut: they lever the nose up). No preload is proposed. A hold-down over the stroke (22–68 N at the tail) would be needed only if the walls stay and hold is the truth; not sized.
5. **Tang with the face load:** bound hold, walls drawn, B400 186 MPa static at μ_nock 0.3 = 373 ×2 against 350, at EA 300 kN. Under bound rest, and with the walls cut, ≤ 92 MPa static for every bolt.
6. **Withdrawn from submission 3** (they stated the hold bound as the result): "walls as drawn: the bolt is not controlled", "at any realistic μ_nock the string carries the tail out of the trough", "the BoltSpring cannot hold down a tail thrown 2–9 mm" as a statement of fact, "keeping the walls would need a hold-down of 24–50 N", "walls cut is the only case in which the bolt is controlled", and the explanation of the B400 §3/§3a discrepancy as "sensitivity to F(t)". Request SUP-1796177030's walls-drawn line is amended by SUP-1796184521.
7. **B400 tang exceeds yield at the top of the EA band**: 388 MPa ×2 against 350 (unchanged; does not depend on the slack bound).
8. **Rail friction from the real normal force.** Walls cut: floor peak 2.3–3.7 N; 18–25 mJ (hold) or 47–57 mJ (rest) at μ 0.2, 3–13× μ m g, ≤ 0.5 % of the bolt energy. Walls drawn: 1–13 mJ (rest) or 0.02–0.84 J landing friction, not converged (hold).
9. **Bolt recommendation unchanged: B250 (Ti-6Al-4V, Ø5, 201.9 mm)**, doc §5. Largest tang margin under every case and bound. Gabriel picks.
10. **Proposal for Gabriel: cut the walls below the string.** With the walls cut the bolt is controlled under both slack bounds; with the walls drawn it depends on a slack-string state the model cannot determine, between "stays down" and "tail thrown 2–9 mm". The cut removes that question and 0.05–0.22 J of wall friction (0.05–0.33 m/s), and opens the spring window from 0.35 to 1.31 mm.
    - Cut at 23.3 or lower: the latched string clears 23.4 by only 0.028 mm.
    - The cut should follow the floor slope. A flat cut leaves −0.11 mm of depth at the front. Nose lift 0.13–0.31 mm against a 0.37 mm slope-following depth: margin 0.06–0.24 mm.
11. **If the walls stay:** a 20° × 4.2 mm lead-in ramp on each wall top's rear end fixes the square step, not the slack-string question.
12. **Noticed (for BAL-03's owner, audit O2):** BAL-03's power string is slack for 7–9 mm after the snap and again later (study §3e). A viewer that draws the string at the nock should show the slack. Its first samples also report Tp = 0 at the latch instant (travel 0), which `pitch_run` treats as taut (it only flags travel > 0).

## Audit BAL-05.3, answered

| # | answer | where |
|---|---|---|
| F1 | **Fixed. I agree with the audit.** The slack phase is explicit: `pitch_run(slack="hold"|"rest", slack_T_N=1 N)`; f = 0 while slack; hold freezes the contact point (also when F is exactly 0), rest puts the cord at its rest z. `slack="none"` reproduces submission 3 (§3a `sub3` rows equal the old ones to the digit).<br>• Bound rest reproduces the audit's `slack0` variant: walls drawn B154 / B250 / B400 μ_nock 0.2 rear 0.148 / 0.271 / 0.401, tang 47 / 70 / 92 MPa; walls cut front 0.144 / 0.130 / 0.174 (audit: 0.15 / 0.27 / 0.40; 0.142 / 0.129 / 0.173).<br>• Both bounds side by side in every section (§2, §3, §3a, §3b, §3c, §3d, preload lines). I do not argue for one: §3e gives the numbers (slack 1.2–1.4 ms, rest z +0.71–0.90 mm, re-tension 76–140 µs, wave transit 29–41 µs over u, 600–820 µs over U) and doc §0.3 says why they do not settle it.<br>• The B400 §3 anomaly: the second pass took T from the frictionless run and F from the rerun, so F = 0 where T > 0 at the window's edge reset the point. Fixed (T from the same run); B400 μ 0.3 hold is now 8.37 mm in §3, as in §3a.<br>• Test `test_slack_window_is_explicit_and_both_bounds_are_stated`: T = 0 window, F 0.25 N and F = 0, rest z +1 mm inside it; asserts dz 0 / < 0.5 N for rest, dz +1 / 10 N for hold, the window and re-tension travel.<br>• Rewritten: doc §0.1–§0.4, §0.6, §0.7, §0.9, §1, §3–§6; report Result, Findings 1–6, 8, 10; SUP-1796177030 amended by SUP-1796184521. Walls-cut rows rerun: nose 0.13–0.17 (rest) to 0.24–0.31 (hold); the proposal quotes the range. | `rail.py` `pitch_run`, `TautString.tension`; `rail_study.py` `SLACK_BOUNDS`, §3e; doc §0.3, §1 |
| O2 | Noted for BAL-03's owner (Finding 12). | — |

Audits BAL-05.1 and BAL-05.2: closed; this rework leaves §1, §4, §4b, §5, §6 of the study unchanged (diff: run time only).

## Acceptance

| # | line | verdict | number | command |
|---|---|---|---|---|
| 1 | flex and stability under launch acceleration, candidate masses and spines | PASS | 18-candidate grid (§4). The three BAL-08 bolts across EA 150–600 kN (§4b): λ ≥ 2.36 at peak (yaw, B154 at EA 600 kN), ≥ 1.71 at 600 N. Tang ×2 ≤ 0.53 of yield for B154 / B250. **B400 1.11 at EA 600 kN**, and 1.07 with the walls drawn at μ_nock 0.3 (stated, not hidden). Pitch stability: §3, §3a, §3d. | `python -m px2_twin.sims.bolt.rail_study frozen_2026_11_29 out.txt` §4, §4b, §3a |
| 2 | bolt recommendation with reasoning | PASS | B250 Ti Ø5, doc §5 | doc |
| 3 | string on the wall tops as drawn: normal force from tension and deflection, friction J and speed at μ 0.1/0.2/0.3 (assumed, source), 154/250/~400 gr; walls cut as a proposal | PASS | Table above; 2 sin θ 0.0004–0.022 × T. Walls-cut figures given with the 0.028 clearance and the slope caveat. μ source: doc §2. The landing-friction part of the walls-drawn total is labelled not converged. | study §1, §2, §6 |
| 4 | (15:40, BoltSpring) stays on the trough without the spring; if not, the preload | PASS (answer for the walls drawn is a stated range) | Walls cut: yes under both slack bounds (rear ≤ 0.017, nose 0.13–0.31 mm). Walls drawn: yes under bound rest (tail ≤ 0.40 mm), no under bound hold (2.2–8.9 mm at μ_nock 0.1–0.3); the model cannot pick (doc §0.3, study §3e). No spring preload helps in any case: the hump is over the bolt for the first 7.5 mm only. None is proposed. | study §3a, §3d, §3e, per-bolt preload lines |
| 5 | rail friction from the nock and string geometry, not m g | PASS | Floor N from the pitch model. Walls cut: peak 2.3–3.7 N; 18–25 mJ against 2.8–7.3 mJ for μ m g (μ 0.2). Applied to the bolt in the BAL-03 rerun (two passes; they agree for the walls cut, not for the walls drawn, as stated). | study §2, §3 |
| 6 | (17:25) BAL-08 corrected figures used | PASS | lift-off 0.99, axis crossed at 1.49, +0.82 / 0.83; hump 28.20 at x −174.13, 0.68; string 0.35 / 1.31 under the hump | study header, §1, §6 |
| 7 | (17:25) both cases side by side: friction J, moment sign, stays on the trough without the spring, spring-to-string window; ramp if the walls stay; walls-cut proposal | PASS | Study §2, §3 (sign runs), §3a, §3c, §3d, §3e, §5 ramp, §6 window; doc §0; each under both slack bounds. No CAD change. | study |
| – | energy closed within a stated tolerance; step halved twice | PASS | BAL-03 with drag: residual ≤ 8.8e-4 J (§2). Pitch dt 1 / 0.5 / 0.25 µs, both slack bounds: walls cut, lift unchanged to 1e-4 mm; walls drawn, within 0.001 mm and θ within 0.003°. Contact k ×½ / ×2: walls cut within 2e-4 mm; walls drawn, lift within 0.04 mm, θ within 0.12°. BAL-03 dt 0.5 / 0.25 / 0.125: v unchanged to 0.1 mm/s. | study §3b |

## Assumptions

- μ string–wall and string–tang (μ_nock): 0.1 / 0.2 / 0.3, plus μ_nock 0, 0.02 and 0.05. Basis: UHMWPE on metal, dry, handbook class. `assumed`; not looked up for this cord. **The walls-drawn answer turns on μ_nock.**
- μ bolt–trough: 0.1–0.3, plus 1.0 (Al on Al, dry) as a sensitivity. `assumed`.
- String at the nock: a massless taut cord, `TautString`, from BAL-03's T and the plan and mesh geometry (`simulated`). Mass and sag are not modelled.
- Slack string: tension per half ≤ 1 N counts as slack (`assumed`; BAL-03 gives exactly 0). Its z there is not modelled; bounded by hold and rest. Cord linear density for the wave-transit estimate 4.8 g/m (`assumed`: Ø3 section × 970 kg/m³ × fill 0.7). The impulse bound uses 4–6.9 g/m (`assumed`, the shot_energy band).
- String EA: 150 / 300 / 600 kN. `assumed`, band from BAL-02.
- BoltSpring k 5 N/mm, 50 as a sensitivity (`assumed`), linear with no travel stop. Floor contact 10⁴ N/mm, ζ 0.3 (numerical; varied ×½ and ×2).
- String slip over the wall tops: the nock's travel.
- Step factor 2 on the tang: rigid-step bound, `assumed`.
- Bolts: BAL-08 `bolts_v1.json` (`assumed`). Trough: CAD mesh.

## Alternatives considered

| question | options (numbers) | pick |
|---|---|---|
| string-tang coupling in z, walls as drawn | taut string, wall wrap below and leg above (audit #2's law): tail 2.2–8.9 mm (hold) or ≤ 0.40 mm (rest) at μ_nock 0.1–0.3 · submission 2's swapped law: 1.30–1.34 mm (wrong: the walls cannot pull down) · rigid string: 0.9–1.9 mm at 0.2 | taut string |
| string-tang coupling in z, walls cut | taut string, arm at the contact point: 0.24–0.31 · arm at the rest z (audit #1): 0.015–0.029 · rigid: 1.66–2.04 | taut string, arm at the contact point (accepted in audit #2) |
| slack string's z (walls drawn) | hold: tail 2.2–8.9 mm at μ_nock 0.1–0.3 · rest: ≤ 0.40 mm · sub3 (submission 3, implicit hold kept alive by a residual F): = hold except where F is exactly 0 | neither: both given as the range |
| keep the bolt down | walls cut: rear ≤ 0.017, nose 0.13–0.31 under both bounds, no spring needed · spring preload at the hump: no effect on the walls-drawn throw, worse with the walls cut · low-friction nock face: needs μ_nock ≤ 0.02 with the walls drawn under hold · hold-down over the stroke (22–68 N, only if hold is real): not sized | walls cut (proposal) |
| walls kept | square step (binds) · 30° × 2.6 mm ramp (2.4–3.8 N) · 20° × 4.2 mm (1.7–2.7 N) · 15° × 5.7 mm (1.4–2.2 N) | 20° × 4.2 mm, which fixes the step only |
| bolt | B154 / B250 / B400 and the 18-candidate grid | B250 Ti Ø5 |

## What I did not do or check

- **No string transverse dynamics, and no model of the slack cord.** Which slack bound is real for the walls as drawn is open; it needs a string model with mass and slack shape, or a video. Under hold, the overshoot (2–9 mm) is a quasi-static bound. A high-speed video or witness marks would settle it, and so would a Dyneema-on-tang friction test for μ_nock (doc §3).
- **The thrown bolt meets nothing in the model** except the floor and the hump. It has no side walls above 1.84 mm and no cover. What lies above the guide in the assembly is not checked.
- **The string off the tang face** (negative margin, walls drawn) is flagged, not followed.
- **The walls-drawn landing friction is not converged** between the two passes (up to 0.38 J apart). Only the wall term is given as reliable.
- **No yaw dynamics. The NutV2 under the tang after release and the square step are not contacts.**
- **Pitch runs at EA 300 kN only.** The auditor ran the walls-cut case (hold) across the band. The rest bound and the walls-drawn case were not run across it.
- **Not rerun** on other presets, or at limb E 30/40 GPa.
- **Full suite not run.** Per the 2026-12-01 CPU rule it is left to `merge-audited`. Run here: `python -m pytest -q px2_twin/sims/bolt tests/test_drift.py tests/test_line_endings.py`, see Tests.

## For the next lane

- **SUP.**
  - SUP-1796177030 amends SUP-1796165791 (walls-drawn line); its walls-drawn line is amended again by SUP-1796184521 (this rework: the walls-drawn answer is the hold-rest range).
  - Merge BAL-05 only with or after BAL-08 (now in audit, rework 3, merged into this branch) and after CORE-37 (the `bolt` entry in CAD_INPUTS; audited, not yet on `origin/main`). Without CORE-37, `tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name` fails on this branch.
- **CAD / Gabriel.** If the walls stay, the bolt needs a hold-down over the stroke. The BoltSpring at its present place cannot be it.
- **BAL-04 / BAL-11.** With the walls as drawn, wall friction is 0.05–0.22 J of the loss budget. Use `simulate(..., drag=...)`.
- **API.**
  - `rail.pitch_run(body, ShotHistory, zs, x_r0, Trough, Spring|None, mu_floor, mu_nock, ..., law=TautString(two_T, U, u=None, D=None), slack="rest"|"hold"|"none", slack_T_N=1.0)`. Default `rest`; always pass it explicitly and report both bounds for the walls as drawn.
  - `Chain.coupling(trT, T, case)` returns `{"law": TautString, "slack_T_N": 1.0}`. `swapped=True` gives submission 2's law, for tracing only.
  - **BAL-03 / CORE (viewer):** the power string is slack 1.1–10.2 mm after the snap and again at 11–35 mm (study §3e). A string-with-mass model at the nock would settle the slack bound.
  - `k_up` / `k_down` remain for the linear law.

## Tests

- `python -m pytest -q -p no:cacheprovider px2_twin/sims/bolt tests/test_drift.py tests/test_line_endings.py`: **154 passed**, 0 failed (exit 0), on WINDER while shared, on commit `c35b4d6` (the code has not changed since). `test_rail.py` alone: 12 passed.
- Full suite not run here (CPU rule of 2026-12-01). The one known failure on this branch is `tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name`, which waits on CORE-37.
