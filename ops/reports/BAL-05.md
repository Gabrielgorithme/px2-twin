# BAL-05 Bolt behaviour on the rail
Branch `task/BAL-05`, rework after audit BAL-05.1. It carries BAL-08's branch (merge `07b6ce58`; BAL-08 is **parked**, see "For the next lane"). 2026-12-01/02, WINDER, lane BAL, second session.

## Result

- **Changed files:**
  - `rail.pitch_run` takes the string-tang coupling in z as a massless transverse spring at the nock: 2T/U up, 2T/u down onto the wall tops, capped at μ_nock F, with stick/slip and slip memory. The force acts at the contact point.
  - The first submission's rigid-string model stays available as the upper bound (no `k_up`). The audit's variant is kept as `arm_at_rest`.
  - `pitch_run` records the face force, the slip ratio and the tang root moment F e + f_z l_t.
  - `rail_study` adds §3a (coupling × μ_nock 0–0.3) and §4b (EA 150 / 300 / 600 kN), and reruns §2, §3, §3b, §3c and the preload tables on the compliant model.
  - 3 new tests (9 in `test_rail.py`).
  - Doc rewritten. The audited doc and output are in `docs/ballistics/_archive/`.
- Everything is `simulated` on `assumed` inputs.

| | B154 7075 | B250 Ti | B400 steel |
|---|---|---|---|
| speed, frictionless (BAL-03, 19.567 J) | 58.40 m/s | 47.44 | 38.06 |
| string-on-wall friction, walls as drawn, μ 0.1 / 0.2 / 0.3 | 0.074 / 0.148 / 0.222 J | 0.064 / 0.129 / 0.193 J | 0.054 / 0.108 / 0.162 J |
| speed cost, walls as drawn | −0.11 / −0.22 / −0.33 m/s | −0.08 / −0.15 / −0.23 | −0.05 / −0.11 / −0.16 |
| walls cut: speed cost (floor friction only) | −0.012 / −0.023 / −0.035 | −0.011 / −0.023 / −0.034 | −0.012 / −0.024 / −0.036 |
| **walls cut, no spring**: front / rear lift, θ exit (compliant, μ_nock 0.02–0.3) | 0.267 / 0.017 mm, +0.50° | 0.239 / 0.009, +0.44° | 0.305 / 0.006, +0.55° |
| **walls drawn, no spring**: front / rear lift, θ exit | 1.04–1.26 / 1.30–1.32, −0.36 to −0.46° | 1.11–1.21 / 1.21–1.32, −0.36 to −0.46° | 1.24–1.43 / 1.33–1.43, −0.41 to −0.51° |
| same, rigid-string upper bound, μ_nock 0.2, cut / drawn front | 2.02 / 1.87 | 1.66 / 1.72 | 2.04 / 2.26 |
| buckling λ pitch at EA 150 / 300 / 600 kN | 5.06 / 3.67 / 2.52 | 6.24 / 4.10 / 2.83 | 10.2 / 6.81 / 4.74 |
| tang ×2 (whole) at EA 150 / 300 / 600 kN, vs yield | 110 / 161 / 266 of 503 | 130 / 212 / 339 of 880 | 166 / 258 / **388 of 350** |
| tang root with the face load, compliant (static, max over μ_nock) | 85 MPa | 86 | 92 |

**Findings**

1. **Walls cut: the bolt stays on the trough without the spring.**
   - The rear stays down (≤ 0.017 mm). The nose lifts 0.24–0.31 mm at the guide front and leaves at +0.44 to +0.55°.
   - The string sticks on the face 0.57 mm below the axis, where it touched at the latch. It cannot pull the tail up: the vertical face force is ≤ 2.8 N.
   - The result is the same for μ_nock 0.02–0.3. At μ_nock 0 the lift is 0.05–0.07 mm.
2. **Walls as drawn: the bolt is lifted bodily 1.3–1.4 mm**, nose-down at −0.36 to −0.51°. It stays between the walls, which stand 1.84 mm high.
   - Late in the stroke 2T/U is 6–15 N/mm, and the walls hold the string 1.4 mm up. The stuck string carries the tail with 10–19 N.
   - With a frictionless face the tail still lifts 0.87–0.99 mm.
3. **The moment is nose-up over the whole stroke** once the string sticks, in both cases (≤ 261 / 354 / 450 N·mm). BAL-08's nose-down from 1.49 mm holds only for a frictionless face.
4. **A BoltSpring preload makes the lift worse.** The hump bears behind the centre of mass. Walls cut, B154: 0.27 → 0.31 / 0.51 / 1.72 mm at P0 0.5 / 2 / 10 N. No preload is proposed. No hold-down is needed with the walls cut.
5. **Withdrawn from the first submission:**
   - "the nose leaves the trough";
   - "walls cut does not cure the lift";
   - "a low-friction nock face or a hold-down over the whole stroke is needed".
   - These came from the rigid string, which asks the string for 60–157 N of vertical force it can give at 1–3 N. That model would also yield the B400 tang (354–500 MPa static at μ_nock 0.2–0.3).
6. **B400 tang exceeds yield at the top of the EA band**: 388 MPa ×2 against 350, which is 111 %. The first submission said 74 %; that was at EA 300 kN only.
7. **Rail friction from the real normal force.**
   - Floor peak normal force 2.3–3.7 N against a weight of 0.10–0.25 N.
   - Floor friction work, walls cut, μ 0.2: 18 / 20 / 25 mJ, which is 3.4–6.4× μ m g.
   - That is ≤ 0.2 % of the bolt energy. The walls are the friction that matters.
8. **Bolt recommendation unchanged: B250 (Ti-6Al-4V, Ø5, 201.9 mm)**, doc §5. Gabriel picks.
9. **Walls cut, proposal for Gabriel.** Recover 0.05–0.22 J. The bolt stays down. The spring window opens from 0.35 to 1.31 mm.
   - Cut at 23.3 or lower: the latched string clears 23.4 by only 0.028 mm.
   - Make the cut follow the floor slope. A flat cut leaves −0.11 mm of depth at the front.
   - The nose lift (0.24–0.31 mm) is close to a 0.37 mm slope-following depth.
10. **If the walls stay:** a 20° × 4.2 mm lead-in ramp on the rear end of each wall top.
11. **Noticed and fixed here:** the first version's floor-friction outlier (B250 walls cut, μ 0.1, 0.12 J) is gone in the compliant model (0.010 J). It came from the rigid-string chatter.

## Audit BAL-05.1, answered

| # | answer | where |
|---|---|---|
| F1 | **Fixed.** The string's vertical stiffness 2T/U (and 2T/u onto the wall tops) is in `pitch_run`, capped at μ_nock F, with slip memory. The rigid model is kept as the upper bound beside it. My implementation reproduces the auditor's variant to the third decimal (walls cut 0.029 / 0.016 / 0.015 mm front, sat 1.41 / 0.74 / 1.10). I differ on one point, with numbers: the string's force acts where it bears on the face. While stuck, that point stays 0.57 below the axis instead of following the string's rest z, so the walls-cut nose lift is 0.24–0.31 mm, not 0.015–0.029. Both are shown (§3a). Both say the bolt stays in the trough with the walls cut and is lifted bodily, nose-down, with the walls drawn. Doc §0.2–§0.4, §0.6, §0.9 and report findings 1–5 are rewritten. SUP-1796157576 is amended by a new request (below). | study §3, §3a, §3c; doc §0.3, §1, §3 |
| F2 | **Fixed.** μ_nock 0 / 0.02 / 0.05 / 0.1 / 0.2 / 0.3 in both models. Compliant: flat from 0.02 to 0.3 (the face sticks at the snap; slip only late in the stroke). Only μ_nock = 0 differs (0.05–0.07 mm). The "low-friction nock face" cure is withdrawn: it is not needed with the walls cut, and it would need μ_nock < 0.02 to matter. | study §3a; doc §0.3 table |
| F3 | **Fixed.** The tang root moment is F e + f_z l_t at every step. Compliant: 51–92 MPa static, ≤ 184 ×2. Rigid: B400 354 MPa at μ_nock 0.2 and 500 at 0.3, which is above yield, as the audit said. That is said in doc §0.7. | study §3a column "tang root"; test `test_tang_root_includes_the_face_load` |
| F4 | **Fixed.** Flex row at EA 150 / 300 / 600 kN. B400 ×2 = 388 MPa = 111 % of yield at 600 kN; the sentence is corrected. The recommendation survives (B250 at 0.38 of yield, λ 2.83). | study §4b; doc §0.7, §5 |
| O1 | BAL-08 is parked (BAL-08.3 F6 open). BAL-05 uses BAL-08's plugin (`string_at_nock`, `GuideClearance`, `bolts_v1.json`), so it cannot be rebased off it. For SUP: merge BAL-05 only with or after BAL-08's resolution. | below |
| O2 | Labelled. The as-drawn rows say the string climbs the square step freely, by geometric clearance. | study §3 header; doc §0.1, §0.8 |
| O3 | Wording: "walls and floor". | doc §0.1 |

## Acceptance

| # | line | verdict | number | command |
|---|---|---|---|---|
| 1 | flex and stability under launch acceleration, candidate masses and spines | PASS | 18-candidate grid (§4). The three BAL-08 bolts across EA 150–600 kN (§4b): λ ≥ 2.36 at peak (yaw, B154 at EA 600 kN), ≥ 1.71 at 600 N. Tang ×2 ≤ 0.53 of yield for B154 / B250; **B400 1.11 at EA 600 kN** (stated, not hidden). Pitch stability §3, §3a. | `python -m px2_twin.sims.bolt.rail_study frozen_2026_11_29 out.txt` §4, §4b |
| 2 | bolt recommendation with reasoning | PASS | B250 Ti Ø5, doc §5 | doc |
| 3 | string on the wall tops as drawn: normal force from tension and deflection, friction J and speed at μ 0.1/0.2/0.3 (assumed, source), 154/250/~400 gr; walls cut as a proposal | PASS | Table above; 2 sin θ 0.0004–0.022 × T. Walls-cut figures with the 0.028 clearance and the slope caveat. μ source doc §2. | study §1, §2, §6 |
| 4 | (15:40, BoltSpring) stays on the trough without the spring; if not, the preload | PASS | Walls cut: yes (rear ≤ 0.017, nose ≤ 0.31 mm). Walls drawn: no (body lift 1.3–1.4 mm, nose-down); a preload at the existing hump makes it worse (per-bolt tables), so none is proposed. | study §3, §3a, per-bolt lines |
| 5 | rail friction from the nock and string geometry, not m g | PASS | Floor N from the pitch model (compliant): peak 2.3–3.7 N; 18–25 mJ against 2.8–7.3 mJ for μ m g (walls cut, μ 0.2). Applied to the bolt in the BAL-03 rerun (two passes). | study §2, §3 |
| 6 | (17:25) BAL-08 corrected figures used | PASS | lift-off 0.99, axis crossed at 1.49, +0.82/0.83; hump 28.20 at x −174.13, 0.68; string 0.35 / 1.31 under the hump | study header, §1, §6 |
| 7 | (17:25) both cases side by side: friction J, moment sign, stays on the trough without the spring, spring-to-string window; ramp if the walls stay; walls-cut proposal | PASS | Study §2, §3 (sign runs), §3a, §3c, §5 ramp, §6 window; doc §0. No CAD change. | study |
| – | energy closed within a stated tolerance; step halved twice | PASS | BAL-03 with drag: residual ≤ 1.8e-4 J (§2). Pitch dt 1 / 0.5 / 0.25 µs, both cases: lift within 1e-4 mm, θ within 1e-4°. Contact k ×½ / ×2: lift within 2e-4 mm. BAL-03 dt 0.5 / 0.25 / 0.125: v unchanged to 0.1 mm/s. | study §3b |

## Assumptions

- μ string–wall and string–tang (μ_nock): 0.1 / 0.2 / 0.3, plus μ_nock 0, 0.02 and 0.05. Basis: UHMWPE on metal dry, handbook class. `assumed`; not looked up for this cord.
- μ bolt–trough: 0.1–0.3, plus 1.0 (Al on Al dry) as a sensitivity. `assumed`.
- String at the nock: a massless transverse spring, 2T/U and 2T/u, from BAL-03's T and the plan geometry (`simulated`). Mass and sag are not modelled. The impulse bound uses 4–6.9 g/m (`assumed`, the shot_energy band).
- String EA: 150 / 300 / 600 kN. `assumed`, band from BAL-02.
- BoltSpring k 5 N/mm (`assumed`). Floor contact 10⁴ N/mm, ζ 0.3 (numerical; varied ×½ and ×2).
- String slip over the wall tops: the nock's travel.
- Step factor 2 on the tang: rigid-step bound, `assumed`. Headline on the whole stress; the bending-only figure is also printed.
- Bolts: BAL-08 `bolts_v1.json` (`assumed`). Trough: CAD mesh.

## Alternatives considered

| question | options (numbers) | pick |
|---|---|---|
| string-tang coupling in z | rigid string (first submission): front lift 1.66–2.04 mm walls cut at μ_nock 0.2, but it asks the string for 60–157 N and yields the B400 tang · compliant, arm at the contact point: 0.24–0.31 · compliant, arm at the rest z (audit): 0.015–0.029 | compliant, arm at the contact point; the other two shown as bounds (§3a) |
| keep the bolt down | walls cut: rear ≤ 0.017, nose ≤ 0.31, no spring needed · spring preload at the hump: worse (0.31–1.72 mm) · low-friction nock face: no effect unless μ_nock < 0.02 · hold-down ahead of the CoM: not needed with the walls cut, not sized | walls cut (proposal) |
| walls kept | square step (binds) · 30° × 2.6 mm ramp (2.4–3.8 N) · 20° × 4.2 mm (1.7–2.7 N) · 15° × 5.7 mm (1.4–2.2 N) | 20° × 4.2 mm |
| bolt | B154 / B250 / B400 and the 18-candidate grid | B250 Ti Ø5 |

## What I did not do or check

- **No string transverse dynamics.** I estimated the impulse from string inertia at the snap: ≤ 0.9 mN s against 3–5 in the rigid model. It is not simulated. The true lift lies between the compliant figure and the rigid bound, near the compliant one. A high-speed video or witness marks would settle it (doc §3).
- **No yaw dynamics.** With the walls drawn the bolt rides 1.3–1.4 mm up between the walls, and its lateral guidance there is not checked.
- **The NutV2 under the tang after release** is not a contact in the model.
- **The square step as a contact** is not modelled. The string climbs it by geometric clearance (O2).
- **The pitch runs are at EA 300 kN only.** EA is varied for the flex.
- **Not rerun** on other presets, or at limb E 30/40 GPa.
- **Rail results are not in the bolt plugin's engine run.** They live in the study and its committed output (about 12 min).
- **Ti machinability** is noted, not planned.

## For the next lane

- **SUP.**
  - Request SUP-1796157576 items 2 and 3 are superseded by request SUP-1796165791. It replaces "the bolt lifts unless the nock slides; a hold-down over the stroke is needed" with "walls cut: it stays down without the spring; walls drawn: it is lifted bodily 1.3–1.4 mm; a spring preload makes it worse".
  - O1: BAL-08 is parked and this branch contains it. BAL-05 depends on BAL-08's plugin, so merge BAL-05 only with or after BAL-08's resolution.
- **BAL-04 / BAL-11.** Wall friction is 0.05–0.22 J of the loss budget with the walls as drawn. Use `simulate(..., drag=...)`.
- **BAL-03.** `rail_mu × m g` underestimates floor friction 3–6× but stays negligible.
- **API.**
  - `rail.pitch_run(body, ShotHistory, zs, x_r0, Trough, Spring|None, mu_floor, mu_nock, ..., k_up=None, k_down=None, arm_at_rest=False)`
  - `Chain.coupling(trT, T, case)` gives `k_up` / `k_down`.
  - `PitchResult` has `fz_face_max_N`, `sat_ratio_max` and `tang_root_stress_MPa`.
- If BAL-08's audit changes its plugin or offsets, `rail_study` must be rerun.

## Tests

- Own package: `python -m pytest -q px2_twin/sims/bolt/test_rail.py`: 9 passed.
- Full suite, run once on commit `8b76aa95` before submit (`python -m pytest -q -p no:cacheprovider`, alone, WINDER; log `C:/PX2work/run/BAL.scratch/BAL-05/full_suite_r2.txt`). **2 failed**, both from checks merged from main that the bolt plugin, carried from BAL-08, did not meet:
  - `tests/test_line_endings.py::test_no_cr_outside_legacy_list`: CRLF in 5 bolt files from BAL-08 (design, schema, sim, study, test_sim). **Fixed** here by converting them to LF; no content change. `tests/test_line_endings.py` and `px2_twin/sims/bolt` now pass (23 passed).
  - `tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name`: `px2_twin/core/validation.py` CAD_INPUTS has no `bolt` entry. That file is CORE's. **Not fixed by BAL**: request CORE-1796168982 gives the exact entry. The test was not touched. This blocks the merge until CORE adds the entry, and the merge already waits on BAL-08 (O1).
