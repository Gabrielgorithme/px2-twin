# BAL-02 Energy-balance launch model
Branch `task/BAL-02`, second rework (after audit BAL-02.2), 2026-12-01. First submission 3 commits at `9a9a16e`; first rework up to `3ce7c66`; this rework 3 commits on top (`dc5bea9`, `4bb4d29`, and the report commit).

## Result

Plugin `shot_energy` 2.1.0 (`px2_twin/sims/shot_energy/energy.py`, `elastic.py`, `sim.py`, `schema.py`, `study.py`, `test_sim.py`; requires `draw_force` and `latch_contact`), doc `docs/ballistics/shot_energy.md`, study output and sweep CSV beside it. The earlier submissions' doc and outputs are in `docs/ballistics/_archive/` (`*.audit1.*`, `*.audit2.*`).

The balance is closed by what the bow still holds when the nock reaches brace on an elastic string (`elastic.bow_response`, first order). **New in this rework:** the closure has a stated domain, (bow KE + stretch + damping) ≤ 0.15 E and ζ ≥ 0.02. Inside it the closure is between 3.7 points below and 0.2 points above the direct solution of the same elastic system (`reference_2dof`). Outside it, and at zero bolt mass, the row is the reference solution and its `method` field says so. Nothing is rescaled. At nominal every bolt of the study is inside the domain, so no nominal result moved.

Bolt speed, energy and efficiency over the energy range (SUP 06:55; EA 300 kN, ζ 0.05; simulated on assumed masses, EA, ζ, limb E). **No single row is as-built:**

| E above brace (source) | 154 gr: m/s, J, eff | 250 gr | 400 gr |
|---|---|---|---|
| 18.708 J, frozen nut, handoff string (STR-09 §8, merged) | 56.4, 15.90, 0.850 | 46.4, 17.40, 0.930 | 37.3, 18.06, 0.965 |
| 18.766 J, today's nut, handoff string (STR-09 §8, merged) | 56.5, 15.94, 0.849 | 46.4, 17.45, 0.930 | 37.4, 18.11, 0.965 |
| 19.562 J, today's nut, today's CAD string (audit STR-09.2 O1, not audited) | 57.6, 16.53, 0.845 | 47.3, 18.16, 0.928 | 38.2, 18.87, 0.965 |
| 19.497 J, draw_force path (CAD Load kink; comparison only) | 57.5, 16.48, 0.846 | 47.3, 18.10, 0.928 | 38.1, 18.81, 0.965 |

- **Dry fire (zero bolt mass), elastic system: the nock crosses brace at 147.36 m/s** (EA 300 kN, ζ 0.05, frozen build at 19.497 J), 7.38 ms after release; string peak 3237 N per half. Reached continuously: 1e-6 / 1e-4 / 0.01 / 0.1 / 0.5 / 2 / 5 g → 147.36 / 147.36 / 146.66 / 140.98 / 124.20 / 96.79 / 74.94 m/s. The rigid-string value 283.4 m/s is carried as `dry_fire_rigid_bound_mps`, labelled a bound.
- Efficiency band at EA 150–600 kN: 154 gr 0.808–0.903 (150 kN cell from the reference), 250 gr 0.877–0.952, 400 gr 0.944–0.974. The 2-DOF reference at nominal: 0.870 / 0.935 / 0.967.
- Where the energy goes at 154 gr, 19.497 J: bolt 16.48 J, string stretched at brace 1.96, string moving 0.80, damping 0.17, bow kinetic 0.08. Left in the bow and strings: 2.84 / 1.29 / 0.60 J at 154 / 250 / 400 gr; all 19.5 J in a dry fire.
- Bolts side by side (Gabriel 2026-12-01). My reading is 250 to 300 gr, provisional until BAL-03, because it leaves less in the bow and gives a lower string peak (704 / 574 N per half against 1147 N at 154 gr). 154 gr is the benchmark's weight. It costs about 1.6 J and raises the string peak by about 60 % against 250 gr; it is not "ruled out". The choice is Gabriel's.
- Tip mass, J at the bolt per gram removed per side (EA 300 kN): 0.03 to 0.045 at 154 gr, 0.016 to 0.02 at 250 gr, 0.006 at 400 gr. Titanium-density hardware (−8.39 g per side) gives +0.27 to +0.36 J at 154 gr. At 150 kN and 154 gr both sides of the difference now come from the reference: 0.038 to 0.043 J/g (was 0.067 to 0.073 from the closure, outside what is now its domain).
- Limb E 30 / 35 / 40 GPa: bolt energy at 154 gr 14.39 / 16.48 / 18.50 J, efficiency 0.861 / 0.846 / 0.830. This is the largest uncertainty on bolt energy.

### Answers to audit BAL-02.2

| # | Finding | Answer |
|---|---|---|
| 1 | The zero-bolt limit is met by a bypass to the rigid path (283 m/s). The closure goes to 0 m/s for light bolts after creating more than E in losses, which a clamp hides. `dry_fire_nock_mps` is unlabelled and is the rigid value. | **Fixed, on the model.** (a) The bypass and the clamp are removed from `energy.launch`. (b) The closure's domain is stated in the code and the doc (§1 item 5) and was found by a scan against the reference: EA 75–1200 kN, ζ 0 / 0.02 / 0.03 / 0.05 / 0.2, 77–400 gr, table in doc §3 "The domain along the bolt mass". Outside the domain the row is the reference, with `method = "reference_2dof"` and the closure's own `closure_kept_fraction`. `use="closure"` raises `ClosureDomainError`. At nominal the edge is 8.5 g (131 gr). (c) The zero-bolt limit is the elastic system's dry fire, 147.36 m/s, reached continuously (numbers above). The rows' terms add up to E within the reference's drift (−7 to −32 mJ). (d) `dry_fire_nock_mps` is now that value (147.37 on the frozen preset with the real latch_contact, x −183.135). The rigid one is `dry_fire_rigid_bound_mps` (283.46), with schema comments for both, and the provenance string names both methods. (e) The test `test_limit_zero_bolt_gives_dry_fire_speed` is rewritten. It runs on the elastic default and pins 147.36 ± 0.3. It asks for continuity at 1e-6 and 1e-4 g and for a monotonic fall to 10 g. It fails if the closure is used near zero (it would give 0) or if the rigid value is returned (`v0 < 0.6 × rigid`). New test `test_closure_domain_is_explicit` covers the in-domain error band, the switch at 150 kN and ζ 0, and `use` values. |
| Out of scope 1 | The SUP 06:55 line now applies | Done. STR-09 §8 is cited as merged. The 18.708 / 18.766 / 19.562 J cases are shown, with the string as an input of the energy. No figure is called as-built. The plugin's `E_shot_J` stays draw_force's value at the latched x, and `E_shot_basis` says it is not the as-built nut. On the frozen build it also outputs `E_shot_range_J` [18.708, 19.562] and `energy_cases` (154 / 250 / 400 gr each). For other presets it says the range is not applied. |
| Out of scope 2 | "154 gr is ruled out" | Withdrawn. Bolts are side by side, and the reading above is advice. |
| Out of scope 3 | "Efficiency barely moves with E" | Reworded: ±1.5 points with limb E (0.861 / 0.846 / 0.830); less than 0.5 point across the energy cases at one E. |

Changes to tests and checks (all this task's own; logged in `ops/decisions/BAL.md`):
- `test_limit_zero_bolt_gives_dry_fire_speed` is rewritten as above. Its old asserts that the default launch at 0 g equals the rigid value are replaced, because that was the bypass.
- `test_balance_closes...` now also asserts `method == "closure"` for the six nominal bolts.
- The plugin test asserts the two dry-fire fields, the range and the "not applied" notes.
- One test is new: `test_closure_domain_is_explicit`.
- No threshold of any rule is touched. The scorecard check is unchanged except that its note gives the range.

### Answers to audit BAL-02.1 (first rework; kept)

| # | Finding | Answer |
|---|---|---|
| 1 | Nominal = rigid bound from 250 gr; rule does not track a solution; heavier string gives more energy | Fixed: κ rule replaced by the elastic closure. Nominal 1.7 to 10.8 points under the bound. Closure against reference in doc §3. Bolt energy falls with string mass (test). |
| 2 | Two checks that cannot fail | Balance check removed. Floor check is 0.65 × E_shot against 11 J, labelled `assumed`, WARN below 16.9 J (test). |
| 3 | Latched position a constant in the engine | `requires = ["draw_force", "latch_contact"]`; x is the preset's first `trigger_pull` frame; fallbacks named. |
| 4 | No sensitivity to limb E or string density | Doc §2 and §3. |

## Acceptance

| line | status | number | command |
|---|---|---|---|
| bolt speed and efficiency vs bolt mass | PASS | tables above; EA, ζ, string-mass and E tables in doc §2–3; every row says its method | `python -m px2_twin.sims.shot_energy.study frozen_2026_11_29 out.csv --convergence` (2 min on Winder) |
| limiting cases: massless bow 100 %, zero bolt = dry-fire speed | PASS | Massless bow, elastic string: 1.000000 at 154 and 400 gr. Zero bolt, elastic model: 147.36 m/s, continuous (1e-6 g 147.36, 1e-4 g 147.36, monotonic to 10 g). Rigid bound 283.43 m/s, labelled. Stiff string 0.9535 against the bound 0.9536. | `python -m pytest -q px2_twin/sims/shot_energy/test_sim.py -k "limit or domain"` |
| SUP 00:45: start from the latched position; energy = latched − brace | PASS | 19.782 − 0.2854 = 19.497 J on draw_force's path; full draw 19.762 J shown for comparison | `-k energy_for_the_shot`; doc §2 |
| SUP 02:25: tip-mass cases, J per gram per side, rigid 95 % not quoted as a result | PASS | doc §4; the rigid figure appears only as "bound, not a result" | study; `-k tip_cases` |
| SUP 03:50 and 06:55: energy takes latched x, nut bend and string as inputs; range 18.7–19.6 J; no as-built figure | PASS, with one limit | The latched x comes from latch_contact in the plugin. Nut bend and string enter as energies: 18.708 / 18.766 (STR-09 §8) and 19.562 J (AUD, not audited). The limit: draw_force cannot carry the nut bend or today's string along the whole path. | doc §2; `-k "latched_position or given_energy"` |
| Gabriel 2026-12-01: 154, 250, ~400 gr side by side; 65 % stays an assumed placeholder | PASS | doc §2 and §3 tables; NORTH_STAR not edited; the 65 % is used only in the floor check, labelled `assumed` | doc §2, §7 |
| conservation (lane brief) | PASS | The reference solution's energy drift is 0.2–11 mJ of 19.5 J over the EA table (5 mJ at nominal) and up to 32 mJ for bolts under 1 g. It is shown as `balance_residual_J` on every reference row. The closure's balance is an identity and is not used as a check. | study §"Closure against…", §"Limiting cases" |
| convergence: step halved twice (lane brief) | PASS | Draw step 0.5 / 0.25 / 0.125 mm with closure dt 2 / 1 / 0.5 µs: v 57.479 / 57.483 / 57.484 m/s. Reference dt 2 / 1 / 0.5 µs: v 58.316 three times. | `... study ... --convergence` |
| tests | PASS | Own package: 41 passed on the final commit (1 min 10 s). Full suite: 351 tests, all dots, no F or E, exit 0, 37 min 51 s on Winder. It started before the last three edits, all inside `shot_energy` (floor-check note, docstring, two study rows), and nothing outside the package imports it. | `python -m pytest -q px2_twin/sims/shot_energy`; `python -m pytest -q` |

## Assumptions

| input | value | label | source |
|---|---|---|---|
| masses (tip, cam, limbs, strings) | BAL-01 as merged | assumed | CAD-01 volume × database density; handoff |
| bow mass referred to the nock | 0.485 g at 2.1 mm … 160.6 g at full draw | simulated | BAL-01 `virtual_mass` |
| limb E | 35 GPa (30–40 shown) | assumed | preset |
| energy range | 18.708 / 18.766 J | simulated, E assumed | STR-09 §8, merged |
| energy, today's CAD string | 19.562 J | simulated, E assumed, not audited | auditor's run, audit STR-09.2 O1, via SUP 06:55 |
| latched string x | −183.126 in the study; latch_contact's value in the plugin (−183.135 frozen on Winder) | simulated | CORE-04 §7; latch_contact |
| string + cable EA | 300 kN (150–600; 75 and 1200 shown) | assumed | 5.13 mm² of fibre × ~110 GPa × 30–100 % cord efficiency; material not chosen |
| string spring length | 481.9 mm per half (held at the brace value) | simulated | draw_force |
| string damping ratio ζ | 0.05 (0–0.2) | assumed | order of a cord's loss per cycle; not measured |
| closure domain | kept ≤ 0.15 E, ζ ≥ 0.02 | model limit (mine) | scan against the reference, doc §1 item 5 and §3 |
| string linear density | 5 g/m (4.0–6.9 shown) | assumed | BAL-01 |
| draw_force string lengths are loaded lengths | n/a | assumed | not stated by STR; request STR-1796104764 filed |
| release | instant, from rest | assumed | nut dynamics are TRIG's |
| steel / Al / Ti densities | 7.7 / 2.70 / 4.43 g/cm³ | assumed | CAD database; Ti-6Al-4V |
| 65 % in the floor check | 0.65 | assumed | North Star §3 (placeholder, Gabriel 2026-12-01) |

## Alternatives considered

How to answer the zero-bolt limit:

| option | zero-bolt v | what it does to the results | pick |
|---|---|---|---|
| keep the bypass to the rigid path (second submission) | 283.4 m/s | none, but the limit is not the model's | no: audit finding 1 |
| closure everywhere, with no clamp | 0 m/s, and more than E "kept" below about 2 g | wrong for light bolts | no |
| **closure inside a stated domain, reference outside it and at 0 g (chosen)** | 147.36 m/s, continuous | Nominal rows unchanged. The EA 75/150 kN light-bolt cells and the ζ 0 row come from the reference. There is one step at the domain edge (2.4 points at 8.0 → 8.5 g, nominal). | yes: the zero-bolt limit and every published row come from the elastic system, and BAL-02 still has its own energy-balance number where it is valid |
| reference solution everywhere, the closure only as a cross-check | 147.36 m/s | No step; 154 gr nominal 0.870 instead of 0.846. | no: BAL-02 would become a time-domain model. BAL-03 needs an independent energy-balance number to check against (lane brief), and inside its domain the closure is within 2.2 % on speed. |
| a stricter domain, kept ≤ 0.10 E | 147.36 m/s | 154 gr nominal (kept 0.113) moves to the reference, 0.870 instead of 0.846: a higher efficiency, so 0.15 does not flatter the headline | no: 0.15 is where the closure's error reaches about 4 points (2.2 % on speed); past that it grows fast |
| make the closure itself tend to the dry fire (second order in compliance, nock corrected for the loss) | not reached | already tried in the first rework: the corrected nock stalls (unstable) | no |

## What I did not do or check

- No limb modes, hysteresis, friction, string vibration or air: every efficiency is an upper estimate. BAL-03 decides.
- The domain constants (0.15, 0.02) come from a scan on the frozen build only. On another build the kept fraction still decides, but the error at the edge was not rescanned.
- Efficiency against bolt mass has one step at the domain edge (nominal: 0.829 at 8.0 g, reference; 0.805 at 8.5 g, closure). It is below every bolt of the study.
- The undamped (ζ 0) reference is itself uneven in bolt mass (release ringing); not chased.
- The reference solution's energy drift (up to 32 mJ for bolts under 1 g, 5 mJ at nominal) does not fall with the time step. Its cause (G and σ tabulated separately) is a guess, not shown.
- The range energies are applied as start points moved along draw_force's path: no draw_force run with the nut bend or today's string along the whole shot.
- After-shot loads on limbs, cam clamps and stops are not computed; string tensions are pointers only.
- 200, 300 and 350 gr were not run through the reference at the off-nominal EA values.
- The full suite was not rerun after the last three edits inside `shot_energy` (the package tests were). Winder was slow: 37 min 51 s for the full suite, logged with the helper.
- The viewer was not opened; whether it badges this sim as not audited was not checked.

## For the next lane

- `launch(path, m_b_g, s_l, ea_n=300e3, zeta=0.05, e_shot_j=None, fields=None, dt_us=2.0, use="auto")`. New row fields: `method` (`closure`, `reference_2dof`, `rigid`) and `closure_kept_fraction`. In reference rows, `E_string_stretch_J` is all the potential above brace (stretch and limbs) at separation, `E_string_damping_J` includes any nock–bolt re-contact loss, and `time_to_brace_ms` is the time to separation.
- `dry_fire_speed(path, s_l, ..., ea_n=300e3)` is now the elastic dry fire (147.4 m/s); `dry_fire_rigid_bound(path, s_l)` is √(2E/m_0). Nothing outside `shot_energy` called the old function (checked on `main`, `task/BAL-06`, `task/BAL-07`).
- Plugin output, new fields: `dry_fire_rigid_bound_mps`, `E_shot_basis`, `E_shot_range_J`, `energy_cases`. `dry_fire_nock_mps` changed meaning: it is now the elastic value.
- BAL-03: compare bolt speed with `launch` (57.48 m/s at 154 gr) and `reference_2dof` (58.32 m/s). Dry fire: 147.4 m/s, string peak 3237 N per half (EA 300 kN). A BAL-03 speed more than 5 % below should show up as limb modes, hysteresis or friction.
- STR-11 / TRIG-14: when they merge, give the latched energy and `launch(..., e_shot_j=...)` takes it. Replace `sim.ENERGY_RANGE_E35` by the merged value.
