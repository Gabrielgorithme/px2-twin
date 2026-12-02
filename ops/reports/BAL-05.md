# BAL-05 Bolt behaviour on the rail
Branch `task/BAL-05`, rework 2, after audit BAL-05.2. The branch carries BAL-08's branch, now at its rework 3 (`9d961449`), merged here with no change to any number. 2026-12-02, WINDER, lane BAL, third session.

## Result

**Changed in this rework:**
- `rail.TautString` is the string-tang coupling in z. It applies f = 2T · max(dz/u, (dz − D)/U):
  - Held below its rest on the wall tops, the string wraps the wall top: 2T/u.
  - Pushed above the wall tops, it leaves them, and the whole leg pulls it toward the free z.
  - With nothing carrying it (walls cut), it is 2T/U both ways.
- `pitch_run(law=...)` uses this law for the force and for the slip-memory inverse.
- Submission 2's swapped linear law is kept only as the `swapped#2` row in study §3a.
- 2 new tests, which fail on the swap. `test_rail.py` now has 11 tests.
- New study §3d: walls as drawn × μ_nock × spring none / k 5 / k 50, with the travel at which the tail lift peaks.
- Study rerun (31 min). Doc §0–§1, §3–§6 rewritten. The audit-2 doc and output are archived in `docs/ballistics/_archive/`.
- Everything is `simulated` on `assumed` inputs.

| | B154 7075 | B250 Ti | B400 steel |
|---|---|---|---|
| speed, frictionless (BAL-03, 19.567 J) | 58.40 m/s | 47.44 | 38.06 |
| string-on-wall friction, walls as drawn, μ 0.1 / 0.2 / 0.3 | 0.074 / 0.148 / 0.222 J | 0.064 / 0.129 / 0.193 J | 0.054 / 0.108 / 0.162 J |
| wall term in speed | −0.11 / −0.22 / −0.33 m/s | −0.08 / −0.15 / −0.23 | −0.05 / −0.11 / −0.16 |
| walls drawn, total with the landing friction of the thrown bolt (not converged) | −0.14 / −0.43 / −0.76 | −0.19 / −0.27 / −0.31 | −0.15 / −0.12 / −0.18 |
| walls cut: speed cost (floor only) | −0.012 / −0.023 / −0.035 | −0.011 / −0.023 / −0.034 | −0.012 / −0.024 / −0.036 |
| **walls cut, no spring**: front / rear lift, θ exit (μ_nock 0.02–0.3) | 0.267 / 0.017 mm, +0.50° | 0.239 / 0.009, +0.44° | 0.305 / 0.006, +0.55° |
| **walls drawn, no spring**: tail (rear) lift at μ_nock 0.02 / 0.1 / 0.2 / 0.3 | 0.34 / 2.23 / 4.78 / 7.46 mm | 0.55 / 3.31 / 6.93 / 8.94 | 0.49 / 3.01 / 6.11 / 8.24 |
| walls drawn: tang root static at μ_nock 0.1 / 0.2 / 0.3 (×2 vs yield) | 118 / 165 / 202 MPa (405 vs 503) | 90 / 132 / 154 (309 vs 880) | 105 / 153 / 186 (**373 vs 350**) |
| buckling λ pitch at EA 150 / 300 / 600 kN | 5.06 / 3.67 / 2.52 | 6.24 / 4.10 / 2.83 | 10.2 / 6.81 / 4.74 |
| tang ×2 (whole) at EA 150 / 300 / 600 kN, vs yield | 110 / 161 / 266 of 503 | 130 / 212 / 339 of 880 | 166 / 258 / **388 of 350** |

**Findings**

1. **Walls cut: the bolt stays on the trough without the spring.**
   - The rear stays down (≤ 0.017 mm). The nose lifts 0.24–0.31 mm at the guide front, and the bolt leaves at +0.44 to +0.55°.
   - This is the same for μ_nock 0.02–0.3 and, per audit #2, across EA 150–600 kN. These figures are unchanged by this rework.
2. **Walls as drawn: the bolt is not controlled unless the string slides almost freely on the tang face.**
   - The wall tops hold the string up to 1.4 mm above its plane. The face holds it lower. Under the wall tops the string is stiff (2T/u), so the face slips at μ_nock F, and the string pulls the tail up with 24 N at μ_nock 0.1 and 44–50 N at 0.2.
   - At μ_nock ≥ 0.1 the tail is thrown 2.2–8.9 mm, above the 1.84 mm walls. Peak lift comes at 35–74 mm of travel. In some runs the string leaves the tang's rear-face flat (margin down to −2.6 mm).
   - Only at μ_nock 0.02 does the tail stay low (0.34–0.55 mm).
   - The lift is converged in dt and contact stiffness. The trajectory after the throw is sensitive to small changes in F(t): B400 at μ 0.3 gives 0.37 mm in §3 against 8.24 mm in §3a. The robust statement is that the string throws the tail out of the trough from μ_nock ≈ 0.05.
3. **Moment sign.**
   - Walls cut: nose-up over the whole stroke.
   - Walls drawn: nose-up for the first 8–20 mm, mostly nose-down to about 110 mm, then alternating as the thrown bolt rocks.
4. **The BoltSpring cannot help.** Its hump is over the bolt only for the first 7.5 mm of travel. The tail peaks at 35–74 mm.
   - Spring as drawn: 0 N in every run, at k 5 and at k 50.
   - A preload at the hump does not reduce the walls-drawn tail lift (4.7–7.3 mm at P0 0.5–10 N). With the walls cut it makes the nose lift worse (B154 0.27 → 0.31 / 0.51 / 1.72 mm at P0 0.5 / 2 / 10 N).
   - Keeping the walls would need a hold-down over the stroke (24–50 N at the tail). That is not sized.
5. **Tang with the face load, walls as drawn:** B400 186 MPa static at μ_nock 0.3, which is 373 ×2 against 350, even at EA 300 kN. B250 stays at ≤ 154 static (0.35 of yield ×2).
6. **Withdrawn from submission 2:**
   - "walls drawn: lifted bodily 1.30–1.43 mm, nose-down, stays between the walls";
   - "barely changes with μ_nock" (true for the walls cut only);
   - the walls-drawn preload rows;
   - "≤ 92 MPa static with the face load".
   - Request SUP-1796165791's walls-drawn line is amended by SUP-1796177030.
7. **B400 tang exceeds yield at the top of the EA band**: 388 MPa ×2 against 350 (unchanged).
8. **Rail friction from the real normal force.** Walls cut: floor peak 2.3–3.7 N; 18 / 20 / 25 mJ at μ 0.2, which is 3.4–6.4× μ m g, and ≤ 0.2 % of the bolt energy. Walls drawn: landing friction 0.01–0.55 J, not converged.
9. **Bolt recommendation unchanged: B250 (Ti-6Al-4V, Ø5, 201.9 mm)**, doc §5. It has the largest tang margin in both wall cases. Gabriel picks.
10. **Proposal for Gabriel: cut the walls below the string.** It is stronger than in submission 2, because it is now the only case in which the bolt is controlled.
    - It recovers 0.05–0.22 J, keeps the bolt down without the spring, and keeps the tang at ≤ 92 MPa static. The spring window opens from 0.35 to 1.31 mm.
    - Cut at 23.3 or lower: the latched string clears 23.4 by only 0.028 mm.
    - The cut should follow the floor slope. A flat cut leaves −0.11 mm of depth at the front.
11. **If the walls stay:** a 20° × 4.2 mm lead-in ramp on each wall top's rear end fixes the square step, but not the lift.

## Audit BAL-05.2, answered

| # | answer | where |
|---|---|---|
| F1 | **Fixed. I agree with the audit.** The walls can push the string up but not pull it down, so the wall wrap (2T/u) belongs below the wall-top level, and the leg toward the free z above it.<br>• `rail.TautString` implements f = 2T max(dz/u, (dz − D)/U) and its exact inverse for slip memory.<br>• My runs reproduce the audit's piecewise law to the printed digit: B154 μ_nock 0.2, 2.473 / 4.780 / +0.378°, 165 MPa; B250 3.453 / 6.933; B400 3.176 / 6.107 / +0.319°, 153 MPa; μ_nock 0.3 B400 4.436 / 8.243, 186 MPa.<br>• Two tests fail on the swap: `test_taut_string_law_takes_the_wall_wrap_below_and_the_leg_above` and `test_pitch_run_wall_wrap_direction` (1 mm below gives 10 N, not 0.33; 1 mm above gives 0.67 N, not 10).<br>• Reran §3, §3a, §3b, §3c and the preload tables. Rewrote doc §0.1–§0.4, §0.6, §0.7, §0.9, §1, §3, §5 and §6, and report findings 2–6.<br>• SUP-1796165791 is amended by SUP-1796177030.<br>• BoltSpring with the thrown tail: new §3d. The hump is over the bolt only for the first 7.5 mm, the tail peaks at 35–74 mm, and the spring carries 0 N at k 5 and 50.<br>• The massless-string caveat is stated (doc §3): the 2–9 mm overshoot is a quasi-static bound; the onset from μ_nock ≈ 0.05 is not affected. | `rail.py` `TautString`, `pitch_run(law=)`; `rail_study.py` `Chain.coupling`; study §3, §3a (`swapped#2` row for the trace), §3b, §3d; doc §0, §1, §3 |
| O1 | For SUP. BAL-08 is back in audit (rework 3), and this branch now carries that rework 3. CORE-37 (the `bolt` entry in CAD_INPUTS) is audited but not merged on `origin/main` yet. | below |
| O2 | Done. The §0.9 comparison line is redone ("tail thrown 2.2–8.9 mm at μ_nock 0.1–0.3, above the walls"). | doc §0.9 |

Audit BAL-05.1 (F1–F4, O1–O3) was closed in the previous rework. Audit #2 confirmed it: F1 for the walls cut, and F2–F4. Nothing here reopens those findings. The walls-cut rows and §4 / §4b are unchanged to the last digit (`git diff` of the study output touches only pitch rows that involve the walls as drawn, plus the run time).

## Acceptance

| # | line | verdict | number | command |
|---|---|---|---|---|
| 1 | flex and stability under launch acceleration, candidate masses and spines | PASS | 18-candidate grid (§4). The three BAL-08 bolts across EA 150–600 kN (§4b): λ ≥ 2.36 at peak (yaw, B154 at EA 600 kN), ≥ 1.71 at 600 N. Tang ×2 ≤ 0.53 of yield for B154 / B250. **B400 1.11 at EA 600 kN**, and 1.07 with the walls drawn at μ_nock 0.3 (stated, not hidden). Pitch stability: §3, §3a, §3d. | `python -m px2_twin.sims.bolt.rail_study frozen_2026_11_29 out.txt` §4, §4b, §3a |
| 2 | bolt recommendation with reasoning | PASS | B250 Ti Ø5, doc §5 | doc |
| 3 | string on the wall tops as drawn: normal force from tension and deflection, friction J and speed at μ 0.1/0.2/0.3 (assumed, source), 154/250/~400 gr; walls cut as a proposal | PASS | Table above; 2 sin θ 0.0004–0.022 × T. Walls-cut figures given with the 0.028 clearance and the slope caveat. μ source: doc §2. The landing-friction part of the walls-drawn total is labelled not converged. | study §1, §2, §6 |
| 4 | (15:40, BoltSpring) stays on the trough without the spring; if not, the preload | PASS | Walls cut: yes (rear ≤ 0.017, nose ≤ 0.31 mm). Walls drawn: no (tail 2.2–8.9 mm at μ_nock 0.1–0.3). No spring preload can help: the hump is over the bolt for the first 7.5 mm only. None is proposed. | study §3a, §3d, per-bolt preload lines |
| 5 | rail friction from the nock and string geometry, not m g | PASS | Floor N from the pitch model. Walls cut: peak 2.3–3.7 N; 18–25 mJ against 2.8–7.3 mJ for μ m g (μ 0.2). Applied to the bolt in the BAL-03 rerun (two passes; they agree for the walls cut, not for the walls drawn, as stated). | study §2, §3 |
| 6 | (17:25) BAL-08 corrected figures used | PASS | lift-off 0.99, axis crossed at 1.49, +0.82 / 0.83; hump 28.20 at x −174.13, 0.68; string 0.35 / 1.31 under the hump | study header, §1, §6 |
| 7 | (17:25) both cases side by side: friction J, moment sign, stays on the trough without the spring, spring-to-string window; ramp if the walls stay; walls-cut proposal | PASS | Study §2, §3 (sign runs), §3a, §3c, §3d, §5 ramp, §6 window; doc §0. No CAD change. | study |
| – | energy closed within a stated tolerance; step halved twice | PASS | BAL-03 with drag: residual ≤ 8.8e-4 J (§2). Pitch dt 1 / 0.5 / 0.25 µs: walls cut, lift unchanged to 1e-4 mm; walls drawn, within 0.003 mm and θ within 0.004°. Contact k ×½ / ×2: walls cut within 2e-4 mm; walls drawn, lift within 0.04 mm, θ within 0.12°. BAL-03 dt 0.5 / 0.25 / 0.125: v unchanged to 0.1 mm/s. | study §3b |

## Assumptions

- μ string–wall and string–tang (μ_nock): 0.1 / 0.2 / 0.3, plus μ_nock 0, 0.02 and 0.05. Basis: UHMWPE on metal, dry, handbook class. `assumed`; not looked up for this cord. **The walls-drawn answer turns on μ_nock.**
- μ bolt–trough: 0.1–0.3, plus 1.0 (Al on Al, dry) as a sensitivity. `assumed`.
- String at the nock: a massless taut cord, `TautString`, from BAL-03's T and the plan and mesh geometry (`simulated`). Mass and sag are not modelled. The impulse bound uses 4–6.9 g/m (`assumed`, the shot_energy band).
- String EA: 150 / 300 / 600 kN. `assumed`, band from BAL-02.
- BoltSpring k 5 N/mm, 50 as a sensitivity (`assumed`), linear with no travel stop. Floor contact 10⁴ N/mm, ζ 0.3 (numerical; varied ×½ and ×2).
- String slip over the wall tops: the nock's travel.
- Step factor 2 on the tang: rigid-step bound, `assumed`.
- Bolts: BAL-08 `bolts_v1.json` (`assumed`). Trough: CAD mesh.

## Alternatives considered

| question | options (numbers) | pick |
|---|---|---|
| string-tang coupling in z, walls as drawn | taut string, wall wrap below and leg above (audit #2's law): tail 2.2–8.9 mm at μ_nock 0.1–0.3 · submission 2's swapped law: 1.30–1.34 mm (wrong: the walls cannot pull down) · rigid string: 0.9–1.9 mm at 0.2 | taut string |
| string-tang coupling in z, walls cut | taut string, arm at the contact point: 0.24–0.31 · arm at the rest z (audit #1): 0.015–0.029 · rigid: 1.66–2.04 | taut string, arm at the contact point (accepted in audit #2) |
| keep the bolt down | walls cut: rear ≤ 0.017, nose ≤ 0.31, no spring needed · spring preload at the hump: no effect on the walls-drawn throw, worse with the walls cut · low-friction nock face: needs μ_nock ≤ 0.02 with the walls drawn · hold-down over the stroke (24–50 N): not sized | walls cut (proposal) |
| walls kept | square step (binds) · 30° × 2.6 mm ramp (2.4–3.8 N) · 20° × 4.2 mm (1.7–2.7 N) · 15° × 5.7 mm (1.4–2.2 N) | 20° × 4.2 mm, which fixes the step only |
| bolt | B154 / B250 / B400 and the 18-candidate grid | B250 Ti Ø5 |

## What I did not do or check

- **No string transverse dynamics.** The walls-drawn overshoot (2–9 mm) is a quasi-static bound. A high-speed video or witness marks would settle it, and so would a Dyneema-on-tang friction test for μ_nock (doc §3).
- **The thrown bolt meets nothing in the model** except the floor and the hump. It has no side walls above 1.84 mm and no cover. What lies above the guide in the assembly is not checked.
- **The string off the tang face** (negative margin, walls drawn) is flagged, not followed.
- **The walls-drawn landing friction is not converged** between the two passes (up to 0.38 J apart). Only the wall term is given as reliable.
- **No yaw dynamics. The NutV2 under the tang after release and the square step are not contacts.**
- **Pitch runs at EA 300 kN only.** The auditor ran the walls-cut case across the band. The walls-drawn case was not run across it.
- **Not rerun** on other presets, or at limb E 30/40 GPa.
- **Full suite not run.** Per the 2026-12-01 CPU rule it is left to `merge-audited`. Run here: `python -m pytest -q px2_twin/sims/bolt tests/test_drift.py tests/test_line_endings.py`, see Tests.

## For the next lane

- **SUP.**
  - SUP-1796177030 amends SUP-1796165791 (walls-drawn line).
  - Merge BAL-05 only with or after BAL-08 (now in audit, rework 3, merged into this branch) and after CORE-37 (the `bolt` entry in CAD_INPUTS; audited, not yet on `origin/main`). Without CORE-37, `tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name` fails on this branch.
- **CAD / Gabriel.** If the walls stay, the bolt needs a hold-down over the stroke. The BoltSpring at its present place cannot be it.
- **BAL-04 / BAL-11.** With the walls as drawn, wall friction is 0.05–0.22 J of the loss budget. Use `simulate(..., drag=...)`.
- **API.**
  - `rail.pitch_run(body, ShotHistory, zs, x_r0, Trough, Spring|None, mu_floor, mu_nock, ..., law=TautString(two_T, U, u=None, D=None))`
  - `Chain.coupling(trT, T, case)` returns `{"law": TautString}`. `swapped=True` gives submission 2's law, for tracing only.
  - `k_up` / `k_down` remain for the linear law.

## Tests

- `python -m pytest -q -p no:cacheprovider px2_twin/sims/bolt tests/test_drift.py tests/test_line_endings.py`: **153 passed**, 0 failed, on WINDER while shared (about 15 min). `test_rail.py` alone: 11 passed.
- Full suite not run here (CPU rule of 2026-12-01). The one known failure on this branch is `tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name`, which waits on CORE-37.
