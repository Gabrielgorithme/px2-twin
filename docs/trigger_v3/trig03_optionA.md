> **Superseded in rework 2 (audit TRIG-03.2):** the chosen variant is now A4 (rebate 2.2 long, shoulder inboard of the contact path, s_in 3.4, step clipped to R8, fitted seat). Its numbers and build spec are in `trig03_rework2.md`. This note keeps the state of A and A2 as audited; its build spec (rebate 0.38 +- 0.01, breaks <= 0.07) no longer applies.

# TRIG-03 option A: nut catch insert 1.0 thick, closed at both ends (review B3)

2026-12-01, TRIG lane, Winder. Gabriel's decision (request SUP-1796120682, 11:24): option A, hardened ground insert
≥ 1.0 thick in place of the 0.65 knife blade, tip step h 0.35 (tip 0.65), blade lengthened. Loads are `simulated`
(2D latch twin, TRIG-01 solver). Every stress is an `assumed` hand calc. Nothing is validated.

Numbers: `python docs/trigger_v3/trig03_optA.py` (tables in `trig03_optA_tables.json`), runs
`python docs/trigger_v3/r9c_runs.py audit_out/r9c_optA2.json 4 docs/trigger_v3/trig03_optA2_params.json`, then
`python docs/trigger_v3/r9c_bond.py audit_out/r9c_optA2.json audit_out/r9c_optA2_bond.json docs/trigger_v3/trig03_optA2_params.json`.
Specs and render: `python docs/trigger_v3/trig03_optA_spec_and_render.py`. Tests: `test_trig03_optA.py`.

## Geometry (generator parameters, frame B, nominal)

`trig03_optA2_params.json` (chosen): `ns_blade_t_mm 1.0`, `ns_blade_end_step {len 1.0, h 0.35}`,
`ns_blade_len_in_mm 3.2`, `ns_land_relief true`. `trig03_optA_params.json` is the same with s_in 2.88 (decided figure).

| Feature | Value |
|---|---|
| Insert | hardened ground flat stock 1.0 × 6.6 × 4.645 (A2); face = catch face, same plane and position as released |
| Tip | rebate on the back of the outboard end, 1.0 long; tip 0.65 thick (as released) |
| Pocket | 0.85 deep below the land (1.0 below the face) over 3.645; step 0.35 high × 1.0 under the tip, top at the released floor |
| Outboard wall | step face, 0.35 high; flat 0.25 with 0.05 breaks |
| Inboard wall | pocket end wall, 0.85 high below the land |
| Land relief | land (0.15 below the face) filed flat to 0.05 past the blade's inboard end, square shoulder up to the notch fillet. ENGRAVE + FILE |
| Unchanged | catch face, catch edge, nut outline outside the pocket and relief, sear, trigger, pivots, contact features (tested) |

Why filed and not a Ø2 pass: a Ø2 cutter running along the land must clear the blade face up to s_in. At s_in 2.88
its arc either leaves a 0.05 7075 lip over the blade's inboard top corner (the bound used in the park note) or, if it
clears the face, leaves the pivot bore wall at 1.38–1.43 (< R11 1.5). The filed relief keeps the bore wall at 1.703 (as
released) up to s_in 3.2; from s_in 3.4 the shoulder approaches the bore (1.559). Without any relief, 7075 lies on the
blade face over > 0.05 mm² (a closed slot; tested).

## Build spec that the numbers rely on (`assumed`, goes to TRIG-10 handoff)

- Step height 0.35 ± 0.02 (milled). Rebate depth 0.38 ± 0.01, always deeper than the step: the blade seats on the deep
  floor only (3.645 long), and the tip sits on the step through a bond line of 0.03–0.14. The face cannot rock (audit F4).
- Edge breaks on the two corners that meet at the shoulder (step top edge, blade shoulder edge): ≤ 0.07 each (stoned),
  pocket root and rebate inside corner ≤ 0.04 (filed / ground). At step h 0.33 each break must be ≤ 0.078 for 250 MPa.
- Bonding: walls and floors buttered, blade seated on the deep floor and pushed outboard against the step face while
  the bond cures; squeeze-out visible at both ends (no voids at the walls).
- Insert material: hardened ground flat stock (O1 / 1095 class, ~Rc 58), 1.0 thick. The rebate can be ground after
  hardening, or milled before hardening at the school mill and stoned after.

## Results (600 N and 517 N, μ 0.05 / 0.15 / 0.30)

N_ns, break and slides are identical to the released geometry (true runs on the A and A2 specs): N_max 753.9 / 780.4 /
823.8 (517 N), 874.9 / 905.6 / 956.0 (600 N); creep inward 0.0146–0.0148, outward 0.0020–0.0181; release slide
outward 1.475–1.491.

| Check | A2 (s_in 3.2) | A (s_in 2.88) | Limit |
|---|---|---|---|
| R9c bond alone, 600 N μ 0.30 (drag 286.8 N) | **9.35** | 10.05 | 10 |
| R9c bond alone, 517 N μ 0.30 | 8.06 | 8.66 | 10 |
| R9c outward, with the step, gaps 0–0.05 | 3.31–8.65 | 3.39–9.24 | 10 |
| R9c inward, with the end wall, gaps 0–0.05 | 2.87–7.95 | 2.93–8.44 | 10 |
| Wall stiffness needed for ≤ 10 | none | ≥ 7.2e3 N/mm (softest credible: 3.7e4) | |
| R9b shoulder flat, all the drag, h 0.35 / 0.33, 0.05 breaks | 173.8 / 188.9 | same | 250 |
| R9b under the tip at the end of the release slide | 181.3 (156.2 at 517 N) | same, as released | 250 |
| R9b under the deep section at the latched contact | 69.0 (released 0.65: 103.6) | same | 250 |
| R11 nut bore wall | 1.703 | 1.703 | ≥ 1.5 |
| R5 7075 behind the deep section | ≥ 1.53 | ≥ 1.53 | ≥ 1.0 |
| 7075 on the blade face (lip) | 0 | 0 | 0 |

Shear-lag (not part of the rule as written, reported): with the bond alone, the peak bond shear under the load is
1.2–1.9 × the average, i.e. 11.2–17.7 MPa at 600 N μ 0.30 for A2 (E_a 2–3 GPa, bond 0.02–0.08). R9c compares the
average with lap shear / 3, and the lap-shear value comes from a coupon (D1002 class, 12.7 overlap, 1.6 adherends)
whose own peak/average is about 3–4. On that basis, the average is the consistent measure, and this joint is less
peaked than the coupon that defines the strength. The figures here are not a margin claim.

Tip bending if the tip were carried by its bond line alone (no metal contact, beam on an elastic foundation): 472 MPa
nominal at a 0.05 line, 611 MPa at 0.14, before the rebate corner Kt. The step carries the tip through the bond line
as the released floor did.
