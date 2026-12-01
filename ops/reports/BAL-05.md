# BAL-05 Bolt behaviour on the rail
Branch `task/BAL-05`. BAL-08's branch is merged in (its plugin and string geometry; BAL-08 is in audit; decision logged), plus 4 BAL-05 commits. 2026-12-01, WINDER, lane BAL, first session.

## Result

New: `px2_twin/sims/bolt/rail.py` (string on the wall tops, bolt beam flex/buckling, rigid pitch on the trough), `rail_study.py`, `test_rail.py` (6 tests), `docs/ballistics/bolt_rail.md`, and the study output `docs/ballistics/bolt_rail_frozen_2026_11_29.txt`. `shot_dynamics.model.simulate` takes an optional `drag(s, contact)`. Its default `None` leaves BAL-03 unchanged, which a test checks.

Everything below is `simulated` on `assumed` inputs (μ, spring stiffness and contact stiffness are assumed).

| | B154 7075 | B250 Ti | B400 steel |
|---|---|---|---|
| speed, frictionless (BAL-03, 19.567 J) | 58.40 m/s | 47.44 | 38.06 |
| string-on-wall friction, walls as drawn, μ 0.1 / 0.2 / 0.3 | 0.074 / 0.148 / 0.222 J | 0.064 / 0.129 / 0.193 J | 0.054 / 0.108 / 0.162 J |
| speed cost of that friction | −0.11 / −0.22 / −0.33 m/s | −0.08 / −0.16 / −0.23 | −0.05 / −0.11 / −0.16 |
| walls cut: friction / speed cost | 0 J / < 0.01 m/s | 0 / < 0.01 (μ 0.1 outlier −0.14) | 0 / ≤ 0.02 |
| lift, μ_nock 0, walls cut (front) | 0.07 mm, +0.17° at exit | 0.05 mm, +0.12° | 0.06 mm, +0.14° |
| lift, μ_nock 0, walls as drawn (tail) | 0.99 mm, −0.77° | 0.90 mm, −0.67° | 0.87 mm, −0.70° |
| lift, μ_nock = μ 0.2, cut / drawn (front) | 2.02 / 1.87 mm | 1.66 / 1.72 | 2.04 / 2.24 |
| buckling factor pitch / yaw at peak F (at 600 N) | 3.67 / 3.43 (1.82 / 1.71) | 4.10 / 3.86 (2.74 / 2.58) | 6.81 / 6.28 (5.95 / 5.49) |
| tang stress, walls drawn, static / × 2 step factor; yield | 81 / 162 MPa; 503 | 106 / 212; 880 | 129 / 258; 350 |

**Findings**

1. **The bolt does not stay on the trough unless the string slides on the tang face.** Friction between the string and the tang's rear face (μ_nock) at 300–520 N is a 30–150 N vertical grip on a 0.1–0.25 N bolt, so the tail follows the string. A bolt pushed from behind is unstable in pitch.
   - With any μ_nock from 0.1 to 0.3, the nose lifts 0.66–3.5 mm and the bolt leaves at up to +3.5°. Beyond 1.84 mm the nose is out of the trough.
   - With μ_nock 0 and the walls cut, the bolt stays down (≤ 0.07 mm).
   - With μ_nock 0 and the walls as drawn, the 0.83 mm offset above the axis tips the bolt nose-down and lifts the tail 0.87–0.99 mm.
2. **A preload on the BoltSpring does not fix it.** Lowered onto the tang at 0.5–10 N (k 5 N/mm, assumed), the front lift stays 0.35–2.2 mm. The hump is over the bolt only for the first 7.5 mm. **No preload is proposed.** What would work: a low-friction nock face in z, and/or a hold-down acting over the whole stroke. Neither is sized here.
3. **Walls cut below the string** (proposal for Gabriel, with numbers):
   - Removes 0.05–0.22 J of friction and the 0.9–1.0 mm tail lift, and opens the spring-to-string window from 0.35 to 1.31 mm.
   - The latched string clears a cut at 23.4 by only 0.028 mm, so cut at 23.3 or lower.
   - A flat cut at 23.4 holds the shaft 0.37 deep at the rear and not at all at the front (the floor rises 0.47 mm over the trough), so the cut must follow the floor slope.
4. **If the walls stay: a 20° × 4.2 mm lead-in ramp** on the rear end of each wall top, rising 1.52 mm (30° × 2.6 mm also works). Climbing drag is 1.7–2.7 N at μ 0.2. The square step is where the string binds, at x −171.96 to −171.85 over 1–5 mm of travel.
5. **Rail friction from the real normal force:**
   - Floor normal peaks at 16–90 N against a weight of 0.10–0.25 N.
   - Floor friction work, walls cut, μ_nock 0, μ 0.2: 26–30 mJ, against 2.8–7.3 mJ from BAL-03's μ m g, which is 4–10× low.
   - Rail friction stays under 0.2 % of the bolt energy. The walls are the friction that matters.
6. **Bolt recommendation: B250 (Ti-6Al-4V, Ø5, 201.9 mm), with the reasoning in doc §5.**
   - Efficiency 0.93 against 0.85–0.87 for B154.
   - Buckling factor 2.7 at 600 N against 1.8 for B154.
   - Tang at 24 % of yield with the step factor; B400 steel is at 74 %.
   - Ruled out: 250 gr in 7075 Ø5 (λ 1.09), and 400 gr in 7075 (λ 0.34) or Ti Ø5 (λ 1.29).
   - Gabriel picks.
7. **Noticed:** the BoltGuide is 6061-T6 in the CAD. A bare 7075 bolt on it, dry, is μ of order 1 (assumed). It is shown as a sensitivity row; the effect is under 0.01 J, because the bolt is mostly lifted.

## Acceptance

| # | line | verdict | number | command |
|---|---|---|---|---|
| 1 | flex and stability under launch acceleration, candidate masses and spines | PASS | Study §4: 18 candidates (154/250/400 gr × 7075/Ti/steel × Ø5/Ø6). For each: EI, spine (8.63 N on a 150 mm span), f1, buckling factor in pitch and yaw at the BAL-03 peak and at 600 N, and tang and shaft stress. The three BAL-08 bolts are stable (λ ≥ 3.4 at peak, ≥ 1.7 at 600 N). The force rises in 66–124 µs, 0.04–0.10 of the bending period, so a step factor of up to 2 is stated. Pitch stability is in study §3. | `python -m px2_twin.sims.bolt.rail_study frozen_2026_11_29 out.txt` §4 |
| 2 | bolt recommendation with reasoning | PASS | B250 Ti Ø5, doc §5 | doc |
| 3 | string on the wall tops, as drawn: normal force from tension and deflection, friction J and speed at μ 0.1/0.2/0.3 (assumed, source), 154/250/~400 gr; walls cut below z 23.4 as a proposal | PASS | Table above; 2 sin θ 0.0004–0.022 × T. Walls-cut figures with the 0.028 clearance and the slope caveat. μ source in doc §2: handbook class, not looked up for this cord; stated as such. | study §1, §2, §6 |
| 4 | (15:40, BoltSpring) stays on the trough from release to departure without the spring; if not, the spring preload | PASS, answer "no" | Lift as above. A preload at the existing hump does not prevent it (study per-bolt preload tables), so no preload is proposed, and that is said plainly. Figures replaced by the 17:25 line (string above the axis from 1.49 mm, hump 0.68). | study §3, §3c, per-bolt lines |
| 5 | rail friction takes the normal force from the nock and string geometry, not m g | PASS | Floor N from the pitch model; 26–30 mJ against 2.8–7.3 mJ for m g μ. It is applied to the bolt in the BAL-03 rerun (two passes, agreeing to 1 mJ). | study §2 W_floor, §3 N_floor peak |
| 6 | (17:25) BAL-08 corrected figures used | PASS | Offsets from the plugin's `string_at_nock` (lift-off 0.99, axis crossed at 1.49, +0.82/0.83); hump 28.20 at x −174.13, 0.68; string 0.35 / 1.31 under the hump. | study header, §1, §6 |
| 7 | (17:25) both cases side by side: friction J, moment sign through the stroke, stays on the trough without the spring, spring-to-string window; ramp if the walls stay; walls-cut proposal | PASS | Study §2 and §3 (sign runs per case), §3c, §5 ramp, §6 window; doc §0. No CAD change. | study |
| – | energy closed within a stated tolerance; step halved twice | PASS | BAL-03 runs with the drag: residual ≤ 1.5e-4 J (study §2). Pitch dt 1 / 0.5 / 0.25 µs: lift and θ change by ≤ 0.8 % (study §3b). BAL-03 dt 0.5 / 0.25 / 0.125: v unchanged to 0.1 mm/s. Contact stiffness ×½ / ×2: ≤ 6 %. | study §3b |

## Assumptions

- μ string–wall and string–tang 0.1 / 0.2 / 0.3. Basis: UHMWPE on metal dry, handbook class. Not measured; not looked up for this session's cord.
- μ bolt–trough 0.1–0.3, plus 1.0 (Al on Al dry) as a sensitivity. All `assumed`.
- BoltSpring k 5 N/mm (`assumed`; the sheet thickness is not read).
- Floor contact 10⁴ N/mm, ζ 0.3 (numerical; varied ×½ and ×2).
- The string's z at the nock is prescribed from BAL-08's static geometry; the rise at release is varied (0.1 mm, 2 mm, none).
- String slip over the wall tops is taken as the nock's travel.
- The string force on the bolt is m dv/dt from BAL-03 (simulated, merged, at BAL-08's nock), plus the bolt's own drag.
- Bolts: BAL-08 `bolts_v1.json` (`assumed`). Trough: CAD mesh.
- Step factor 2 on bending: rigid-step bound, `assumed`.

## Alternatives considered

| question | options (numbers) | pick |
|---|---|---|
| keep the bolt down | BoltSpring preload at the hump, 0.5–10 N: front lift still 0.35–2.2 mm · walls cut: removes the tail lift and the wall friction, not the μ_nock lift · low-friction nock face in z: μ_nock 0, walls cut, lift ≤ 0.07 mm · hold-down over the stroke: not sized | walls cut + low-friction nock face, as proposals; hold-down to size next |
| walls kept | square step (binds) · 30° × 2.6 mm ramp (2.4–3.8 N) · 20° × 4.2 mm (1.7–2.7 N) · 15° × 5.7 mm (1.4–2.2 N) | 20° × 4.2 mm |
| bolt | B154 / B250 / B400 and the 18-candidate grid | B250 Ti Ø5 |

## What I did not do or check

- **No yaw dynamics** (plan view). Yaw buckling is in the flex table only.
- **The string is not a dynamic body in z.** With μ_nock > 0 the tail follows the prescribed string z exactly, so the lift figures are an upper estimate for that case. The μ_nock = 0 figures are the lower bound. Which is true needs a test (high-speed video without the BoltSpring, or ink witness marks on the trough and wall tops).
- **The NutV2 under the tang after release** is not a contact.
- **The hold-down that would work** is not sized.
- **Ti machinability** is noted, not planned.
- **Floor-friction outliers** (B250 cut μ 0.1, 0.12 J; some preload rows): the penalty contact chattering on the guide's front edge. Not used for a conclusion; not chased.
- **Rail results are not in the bolt plugin's engine run** (each needs BAL-03 shots, about 9 min in all). They live in the study and its committed output.
- **Not rerun** on presets other than `frozen_2026_11_29`, or at E 30/40.
- If BAL-08's audit changes its plugin or offsets, `rail_study` must be rerun.

## For the next lane

- **SUP / Gabriel.** Three items, filed as request SUP-1796157576:
  - (1) walls cut, with the numbers above and the slope caveat;
  - (2) the bolt lifts unless the nock slides on the string; the existing spring cannot prevent it; a hold-down over the stroke or a low-friction nock face is needed;
  - (3) the measurement that settles μ_nock.
- **BAL-04 / BAL-11.** Wall friction is 0.05–0.22 J of the loss budget (walls as drawn). Use `simulate(..., drag=...)`.
- **BAL-03.** `rail_mu × m g` underestimates floor friction 4–10× but stays negligible.
- **API.**
  - `rail.wall_support(gc, x_r, a, tgt, r_c, z_plane)`
  - `rail.bolt_body(Bolt)`
  - `rail.flex(body, F, e)`
  - `rail.pitch_run(body, ShotHistory, zs, x_r0, Trough, Spring|None, mu_floor, mu_nock, ...)`
  - `rail.history_from_bal03(result, m)`

## Tests

- Own package: `python -m pytest -q px2_twin/sims/bolt/test_rail.py`: 6 passed.
- Full suite: `python -m pytest -q -p no:cacheprovider` on 1297176b (alone, WINDER): exit 0, no F or E; warnings only (starlette/httpx deprecation, scipy quad roundoff). Log: C:/PX2work/run/BAL.scratch/BAL-05/full_suite.txt.
