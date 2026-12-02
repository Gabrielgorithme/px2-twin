# Audit BAL-05 #1 — REWORK

Branch `task/BAL-05`, commit `4b4f2b1e513753eae67326a8278c0b8935bbb333` (base `4dcdb34e55d9`; BAL-05's own diff is `07b6ce58..HEAD`, 8 files, after the merge of `task/BAL-08` at `b8d3d637`). 2026-12-01, auditor AUD-W on WINDER.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `repro\` = `C:\PX2work\run\AUD-W.scratch\repro`, a `git archive` of 4b4f2b1e. My scripts and logs are in `C:\PX2work\run\AUD-W.scratch\aud05\`. Run them from `repro\` with `PYTHONPATH=".;../aud05"`. `myrail.py` and `myrail2.py` are generated copies of the branch's `rail.py` with one change each: `PY ../aud05/make_myrail.py px2_twin/sims/bolt/rail.py ../aud05/myrail.py`, and likewise `make_myrail2.py` → `myrail2.py`.

**Verdict in one paragraph.** The friction-in-J work, the flex grid, the ramp and the walls-cut geometry reproduce and hold up. They reproduce byte for byte except the run-time line. The headline does not hold: "the bolt does not stay on the trough unless the string slides on the tang face", "the nose leaves the trough", "walls cut does not cure the lift", "no preload helps". It comes from a model where the string drives the tang vertically with up to μ_nock·F, which is 30 to 157 N. BAL-03's tension gives the string a vertical stiffness at the nock of only 0.2 to 2.4 N/mm early in the stroke, so it can push the tail by about 1.4 to 2.2 N. With that limit, the walls-cut bolt stays down at μ_nock 0.2 (front lift 0.015 to 0.029 mm, against 1.66 to 2.04 mm). The walls-drawn bolt is lifted bodily, tail first and nose-down, not nose-up out of the trough. The proposals sent to Gabriel (SUP-1796157576 items 2 and 3) rest on that headline.

## What it has to do (A.1, my words)

The bolt lies in the BoltGuide trough (6061, R 3.57, x −172.15 to −16.0, floor rising 0.17° forward). Its flat tang (2.5 × 4 × 18) sits against the string at the nut. At release the nut drops. The string rises from its latch z (24.93) to its free plane (25.39) and snaps onto the tang at 298 / 400 / 524 N (B154 / B250 / B400). It then pushes the bolt about 145 mm to brace. Over that stroke:

- The walls as drawn stand 0.8 to 1.9 mm above the string's underside, so the string climbs their square rear step and rides on their tops. That costs friction and lifts the string 0.8 to 1.4 mm.
- The string pushes the tang off the bolt axis, so the bolt sees a pitching moment. The questions are whether the bolt stays in the trough without the BoltSpring, and if not, what holds it down.
- The bolt is an axially loaded column, loaded by its own inertia. It must not buckle or overstress the tang at the peak force and at 600 N, for 154 / 250 / ~400 gr candidates.
- Rail friction must take its normal force from the real contact, not m·g.
- Walls cut below the string is to be given as a proposal with numbers. No CAD change.

The coupling that decides the pitch answer is how the string and the tang exchange vertical force. Friction on the face is capped at μ_nock·F. The string can only supply what its tension and geometry give it: two legs of length U (about 123 mm to the cam tangent point) under tension T give a vertical stiffness of 2T/U. Where the walls carry it, the stiffness is much higher downward. Whichever cap is lower governs.

## Assumptions: mine vs the builder's

| Item | Mine (source) | Builder | Agree? |
|---|---|---|---|
| Trough, wall tops, step, BoltSpring hump | Export 2026-11-30_v1 mesh via BAL-08's `read_guide` / `GuideClearance`. Audited three times in BAL-08.1–.3: hump 28.20 at x −174.13, gap 0.68, string under the hump 0.35 / 1.31. `Handoff_2026-11-29/HANDOFF.md` l. 326 / 425 lists the BoltGuide only as "narrow to about 6.5" | same | yes |
| String z at the nock | BAL-08 plugin `string_at_nock`: latch 24.928, plane 25.389, walls lift it to 26.25–26.76; first wall contact at 0.99 mm | same | yes |
| Force on the bolt | BAL-03 m·dv/dt (merged, audited BAL-03.3): peaks 298 / 400 / 524 N at 0.13 / 0.18 / 0.23 mm, EA 300 kN | same | yes |
| String tension per half, T(travel) | BAL-03 `Tp_N` (the study's own `tension_of`): at 1 / 10 / 50 / 140 mm, B154 15 / 74 / 48 / 956 N; B250 73 / 136 / 76 / 644; B400 148 / 0 / 41 / 411 | used for the wall load only | partly → **F1** |
| String–tang vertical coupling | min(μ_nock·F, string transverse stiffness 2T/U × offset); 2T/U = 0.24–2.39 N/mm at 1 mm, up to 15 N/mm at brace | μ_nock·F only: the string's z is prescribed and infinitely stiff | **no → F1** |
| Loads on the tang | axial, eccentric moment, **and the vertical face load the pitch model itself applies** | axial and eccentric only | **no → F3** |
| String EA | `assumed`, band 150–600 kN (BAL-02 §1 item 4; BAL-08.3 F6): bolt force 193–434 / 263–580 / 349–754 N | 300 kN only, plus a flat 600 N case | **no → F4** |
| μ (wall, tang, floor) | `assumed` 0.1–0.3, handbook class | same, source stated | yes |
| Frames, units | B, mm, N, MPa, deg | same | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The pitch result is an artefact of an infinitely stiff string.** (A.4: load path; G: the third direction.)<br>• `rail.pitch_run` prescribes the string's z at the nock and lets it drag the tang with friction up to μ_nock·F.<br>• The largest vertical face force occurs at the snap, at 0.13–0.23 mm of travel, while the string rises 0.46 mm off the nut. It is 59.6 / 80.1 / 104.9 N at μ_nock 0.2, saturated (= μF).<br>• The string cannot supply that. Its vertical stiffness at the nock is 2T/U, with T from the same BAL-03 run: 0.24 / 1.18 / 2.39 N/mm at 1 mm. Over a 0.46 mm rise that is about 2 N.<br>• Doc §0.3 justifies the model as "a 60–100 N vertical grip on a 0.1–0.25 N bolt". That counts the grip and leaves out what holds the string.<br>• Doc §6 and the report call the μ_nock > 0 numbers an upper bound. But the headline, report Findings 1–3, doc §0.3, §0.4, §0.9 bullet 3, the alternatives table and request SUP-1796157576 items 2–3 present them as the behaviour: "the nose leaves the trough", "walls cut does not cure the lift", "no preload helps", "a hold-down over the whole stroke is needed".<br>• **With the string's own stiffness (my variant, massless string 2T/U, capped at μF), the answer changes:**<br>  – Walls cut, μ_nock 0.2: the bolt stays down.<br>  – Walls drawn: the bolt is lifted bodily about 1.35 mm at the tail and leaves nose-down. It does not leave nose-up out of the trough.<br>• Doc §0.6 also quotes floor peaks of 16–90 N. Those come from the lifting runs. The run its 26–30 mJ comes from peaks at 2.3–3.8 N. | No spring, floor μ 0.2, μ_nock 0.2, front lift / rear lift / θ at exit.<br>**Walls cut:**<br>• Builder: B154 2.019 / 0.412 / +2.29°; B250 1.655 / 0.284 / +1.89°; B400 2.038 / 0.410 / +2.35°.<br>• Compliant: **0.029 / 0.013 / +0.09°; 0.016 / 0.007 / +0.06°; 0.015 / 0.004 / +0.05°**. Largest vertical face force 1.4 / 1.7 / 2.2 N.<br>**Walls drawn:**<br>• Builder: front 1.87 / 1.72 / 2.26, θ +1.41 / +0.92 / +1.03°.<br>• Compliant (2T/4 mm when pressed onto the wall tops): front 1.15 / 0.90 / 0.68, rear 1.36 / 1.37 / 1.35, θ **−0.68 / −0.55 / −0.51°**.<br>**Convergence:** dt 1 / 0.5 / 0.25 µs and contact k ×½ / ×2 move my figures by ≤ 0.005 mm and ≤ 0.03°.<br>**Caveats on my variant:** it is a bound too. In the walls-drawn case it saturates μF (ratio 2.5–17), and my clip has no slip memory there. The walls-cut case never saturates (ratio ≤ 1.41 at one instant, B154). What it shows is that the outcome turns on a quantity BAL-03 already computes, not on μ_nock. | `PY ../aud05/compliance.py` (90 s, `compliance.txt`).<br>`PY ../aud05/fn_tang.py` (`fn_tang.txt`: face force, travel, F).<br>`PY ../aud05/conv_floor.py` (`conv_floor.txt`). |
| F2 | **The proposed cure (a), "a nock face that lets the string slide in z (polished, lubricated, PTFE-faced)", fails in the builder's own model at any realistic μ.** Only μ_nock = 0 exactly keeps the walls-cut bolt down. The doc offers no figure between 0 and 0.1. | Builder's model, walls cut, no spring, floor 0.2.<br>• μ_nock 0.02: front lift **0.25 / 0.20 / 0.26 mm**, θ exit +0.51 / +0.41 / +0.51°.<br>• μ_nock 0.05: **0.55 / 0.48 / 0.57 mm**, +1.03 / +0.91 / +1.05°.<br>• μ_nock 0: 0.07 / 0.05 / 0.06 mm (doc).<br>Walls drawn at 0.05: front 0.24 / 0.19 / 0.27, rear 0.10 / 0.19 / 0.33. | `compliance.py`, lines "builder model mu_nock 0.02 / 0.05". |
| F3 | **The tang stress leaves out the vertical face load that the pitch model applies.** (A.4 loads; B, rule checked on a subset of the load.)<br>• `flex()` takes F/A + F·e·c/I.<br>• `pitch_run` puts μ_nock·F vertically on the rear face at the snap. Over the 18 mm tang that bends the root in the same x-z plane.<br>• Either that load is real, and B400 steel yields statically at μ_nock 0.3, or it is not (F1), and the lift results go. The study cannot keep both.<br>• With F1 fixed, the face load is about 2–11 N, which adds 5–30 MPa. Say so. | Face load F_z × 18 mm, tang 2.5 × 4 (I 13.33, c 2), at the snap (bending + axial, MPa):<br>• μ_nock 0.2: B154 161 + 30; B250 216 + 40; **B400 283 + 52 = 335 vs 350 yield**.<br>• μ_nock 0.3: B154 241 + 30; B250 324 + 40; **B400 425 + 52 = 477 > 350**.<br>Reported tang stress: 81 / 106 / 129 MPa. | `PY ../aud05/fn_tang.py` (`fn_tang.txt`). |
| F4 | **Flex, buckling and tang stress are given at EA 300 kN plus a flat 600 N only.** At the top of the assumed EA band (600 kN, BAL-02; BAL-08.3 F6), B400 sees 754 N, above the 600 N design case. With the study's own step factor 2, its tang exceeds yield.<br>• Standard, "Optimisation or study": sensitivity to the assumed inputs is shown.<br>• The recommendation survives: B250 at 580 N is 339 MPa (×2) against 880, λ 2.83.<br>• Doc §5's "B400 at 74 % of yield" becomes **111 %**. | `rail.flex`, e 0.828, at the BAL-03 peaks for EA 150 / 300 / 600 kN:<br>• B154: 193 / 298 / 434 N → λ pitch 5.66 / 3.67 / 2.52; tang ×2: 97 / 161 / 266 MPa (yield 503).<br>• B250: 263 / 400 / 580 N → λ 6.25 / 4.11 / 2.83; tang ×2: 130 / 211 / 339 MPa (yield 880).<br>• B400: 349 / 524 / 754 N → λ 10.2 / 6.81 / 4.74; tang ×2: 166 / 257 / **388 MPa (yield 350)**. | `PY ../aud05/ea_flex.py` (`ea_flex.txt`). Forces: BAL-08.3 F6, `C:\PX2work\run\AUD-W.scratch\bal08r3\ea_moment.log`. |

**What would close it.**
- **F1.**
  - Give the string a vertical stiffness at the nock from BAL-03's T(travel) and the leg length. Add the wall support where the walls carry it.
  - Keep the μ_nock·F cap.
  - Rerun §3, §3c and the preload tables, and rewrite §0.2–§0.4, §0.6 (the floor peak), §0.9 and report Findings 1–3. Re-file or amend SUP-1796157576.
  - If the builder disagrees with the 2T/U argument, it must say why with numbers, and show both bounds side by side as the governing sensitivity.
- **F2.** Show μ_nock 0.02–0.1 in whatever model stands, and state the μ the cure needs.
- **F3.** Put the vertical face load the model applies into the tang check.
- **F4.** Give the flex row at EA 150 / 300 / 600 kN and correct the B400 sentence.

## Checked and fine

- **C. Reproduction.** `PYTHONPATH=. PY -m px2_twin.sims.bolt.rail_study frozen_2026_11_29 ../bal05_study.txt` in `repro\` (6 min 37 s, alone with one other run) is identical to `docs/ballistics/bolt_rail_frozen_2026_11_29.txt` except the run-time line (`bal05_study.diff`: line 262 only).
- **Wall load geometry.** 2 sin θ = 2 × (z_nock − 25.389) / leg. At brace: 2 × 1.375 / 123.2 = 0.0223, as reported. The leg is the full nock-to-cam tangent length (123–127 mm, my `string_leg_U`), not the 30 mm sample. The test `test_wall_support_is_the_tangent_from_the_cam` checks exactly this. Friction work as μ·N × nock travel is a fair first-order slip; the along-leg flow at |y| 3.4–4.8 is small.
- **Friction in J and m/s** (acceptance line 3). The numbers reproduce. Energy residual ≤ 1.5e-4 J. B154 drawn μ 0.2: W_wall 0.148 J, ΔKE −0.127 J (part of it comes out of the bow, which is consistent).
- **Drag hook in BAL-03.** `model.py` diff: with `drag=None`, `fr` is unchanged. `p_loss` lost its `if contact` guard, but `fr` was only non-zero in contact before. So the merged model is unchanged, and the test checks `drag=0` against `None`.
- **Floor friction headline** (acceptance line 5). Walls cut, μ_nock 0, μ 0.2: 27.66 / 27.70 / 29.97 mJ. Identical at dt 1 / 0.5 / 0.25 µs, within 0.03 mJ at k ×½ / ×2. The 4–10× over μ·m·g holds.
- **D. Convergence of the builder's pitch model.** The builder's §3b (dt halved twice, k ×½ / ×2) reproduces. The numbers are converged; F1 is about physics, not numerics.
- **Flex model.** B154 tang 29.8 + 298 × 0.828 × 2 / 13.33 × 1.375 = 80.7 MPa (reported 81). λ against 18.6 EI/L² for a rod (test). Pinning at the shaft's front end is conservative: at peak force the real front support is the guide end at x −16, which shortens the span.
- **Walls-cut geometry.** Floor 23.554 + 0.003043x gives 23.030 at the rear and 23.506 at the front. A flat cut at 23.4 is therefore 0.37 deep at the rear and −0.11 at the front, as the builder says. That corrects SUP's "about 0.4 deep". It is a good catch.
- **Ramp arithmetic.** 1.518 / tan 20° = 4.17 mm. The height is taken from the latched string's underside. The string reaches the step at 0.99 mm, already at its plane (underside 23.889), so the needed height is about 1.06 and the proposed ramp is conservative.
- **F. Gaming.** BAL-05's diff adds a new test file and an optional argument. No threshold, tolerance or existing test changed. No nominal sits on a limit.
- **H. Provenance.** Everything is `simulated` on `assumed` inputs. μ, spring k and contact k are labelled `assumed`. The spine convention is labelled. Nothing is called measured or validated.
- **Tests.** `PY -m pytest -q -p no:cacheprovider px2_twin/sims/bolt/test_rail.py`: 6 passed.
- **Commit identity.** All 23 commits on the branch are `px2-winder@users.noreply.github.com`. No personal data in the diff.

## Not checked, and why

- **Full suite.** Not rerun: Winder is shared, and the verdict is rework regardless. The builder's log is cited at `C:/PX2work/run/BAL.scratch/BAL-05/full_suite.txt`; I did not open it.
- **BoltGuide mesh, read independently.** Not done. I relied on BAL-08's `read_guide` / `GuideClearance`, audited in BAL-08.1–.3, and on its trough and wall figures matching SUP's request text.
- **My compliant-string variant** is a massless-spring bound, not a string model. It has no string mass, no slip memory when saturated (walls drawn) and no sag. It shows that the outcome turns on the string's vertical stiffness. It is not the answer.
- **The square step as a contact.** The string bears on the step's corner at x −171.96 to −171.85 for 1–5 mm of travel, and the model lifts it over without a step load. With T only 15–148 N there, the energy is small. I did not quantify the cord on a square 6061 edge.
- **Yaw dynamics, the NutV2 under the tang, flight after the guide.** Out of the builder's stated scope; not checked.
- **BAL-03's post-snap separation** (tension 0 N at 10 mm for B400): BAL-03's physics, audited there; used as is.
- **Ti machinability** of the recommended bolt: noted by the builder; not checked.
- **SolidWorks:** not opened (BAL lane, exports only). **No renders:** geometry was checked numerically.

## Out of scope (does not change the verdict)

- **O1, for SUP.** This branch carries `task/BAL-08` (merge `07b6ce58`). BAL-08 was **parked at 21:08** after three failed audits, with BAL-08.3 F6 still open: doc §5 "the bolt never sees 600 N". The decision line `BAL.md` 21:11:20 still says BAL-08 is "in audit". A pass on BAL-05 would merge BAL-08's unaccepted doc with it. Merge BAL-05 only after BAL-08 is resolved, or rebase BAL-05 so that it carries only what it needs.
- **O2.** "Walls as drawn" friction and pitch assume the string climbs the square rear step freely, by geometric clearance. Label the as-drawn rows that way, beside the ramp proposal.
- **O3.** The doc table in §0.1 attributes the whole Δv to the walls, but it includes the floor term (≤ 0.017 J, μ 1.0 row). This is negligible; the wording could say "walls and floor".
