# TRIG-03 work in progress (rework 3, after audit TRIG-03.3), 2026-12-01, Winder

Not submitted. This session built variant **A5**. The next session finishes the documents, runs the full suite and submits.

## Done (committed on task/TRIG-03)

- **Generator** (`px2_twin/sims/latch_contact/trigger_v3.py`). Two new opt-in keys under `ns_blade_end_step`. Released and A4 geometry are unchanged; a test checks this.
  - `groove_r_mm`: a semicircular groove in the tip back, centre on the tip-back plane, R outboard of the shoulder line. It is tangent to the shoulder face, so the hardened insert has no sharp inside corner.
  - `floor_relief` {depth_mm, step_side_len_mm, wall_side_len_mm}: filed strips below the milled deep floor where the Ø2 pass cannot reach (audit F3c).
  - Feature texts for these keys give the new fit sequence.
- **Parameters** `docs/trigger_v3/trig03_optA5_params.json`:
  - Gabriel's 1.0 / 0.35 / 0.65 insert, s_in 3.4;
  - **rebate 2.4** (was 2.2), shoulder at s −0.955;
  - groove R 0.10;
  - reliefs 0.04 deep, 0.8 long at the step face and 1.05 at the inboard wall;
  - corners drawn 0.03 (deburr only).
- **Analysis** `docs/trigger_v3/trig03_rework3.py` writes `trig03_rework3_tables.json`. It covers:
  - the shoulder flat with the heel line b, analytic and measured on the polygons;
  - the beam with the true section and gaps from the polygons;
  - a 1D shear-lag model for the axial share through the groove;
  - the groove section with the axial term, eccentricity N R/2 and Kt 3.07, against as-machined fatigue 585.4 / static 1000;
  - the thinnest tip, 0.61, with the axial term;
  - R9c at 956.0 and at 985.3 N;
  - a sweep over rebate length and groove R.

  Runtime 6–8 min on a loaded Winder.
- **Tests** `px2_twin/sims/latch_contact/test_trig03_rework3.py`. The geometry tests pass. Four tests read the tables JSON, which has not been generated with the final code yet.

## Numbers so far (`assumed` stresses, `simulated` N_ns)

These come from runs before the last bug fix. Recheck them against the final tables.

**Shoulder flat** = true step − b − both corners, with b 0.08, deburr 0.03 per corner and the step reading 0.35 (true 0.34):
- flat 0.20: 220.6 MPa at w 6.5 (286.8 N), 227.4 MPa at 295.6 N;
- with 0.05 corners (what a loupe can confirm): 275.8, FAIL.

So the corners must be "sharp, deburr only, no visible facet at 10×". The other route is a microscope. Either way it is a question for Gabriel.

**Polygons**, drawn step 0.35, corners 0.03 round, b 0.08: flat 0.2177.

**Groove section, bond lost**, tip 0.61, groove t 0.51: 437 (517) / 508 (600) / 523 (985.3) MPa. Allowables: 585.4 at 517 (as-machined) and 1000 at 600.
- Rebate 2.2 fails (627 at 517).
- R 0.15 is marginal (566).
- Rebate 3.0 fails: the reliefs then cover the whole heel.

**These sweep numbers came from runs with a `no_wedge` bug**: the probe was 0.3 long, so the case dropped all support under the tip. It is fixed in line 114, and the rerun is `rw3c.log` in scratch. Re-read the sweep. If rebate 2.4 no longer passes, pick from the new sweep.

**R9c bond alone**, bonded length from the gap sampling:
- Every surface within 0.25 of the back counts: milled floor, step top, reliefs at a +0.04 line, groove at a +0.10 line. That gives 4.749 mm: 9.44 (956, w 6.4) and 9.73 (985.3, w 6.4).
- Without the groove (4.549): 9.85 at 956 and **10.15 at 985.3, w 6.4 (FAIL)**, 9.84 at w 6.6.
- Seated surfaces only: 2.79 mm.
- The old segment rule in `trig03_bond_asbuilt.py` reads 4.328 for A5. It is not reliable here: it counts a whole segment when only its midpoint touches the 7075.
- Argument for counting the reliefs: A4's deep floor was 67 % filed (D12 ±0.05), so it was already bonded on lines of 0.02–0.13.

**Elastic shear-lag sensitivity** (not the rule's reading): local bond shear peak about 29 MPa at 985.3 N, average about 9.3. R9c has been read as an average in every round. Mention this for TRIG-09. It has not been compared with the released blade.

**A5 geometry**: R11 1.5586 (same as A4); outline outside the insert = A4 (max 0.0016); contacts identical to A4 (test).
- R5 behind the heel: the old row reads 0 because it probes only 0.01. Compute it from `sections()["sub"]` over the heel. Expect about 2.85.

## Next

1. Read `rw3c.log` and the tables. Run `python -m pytest -q px2_twin/sims/latch_contact/test_trig03_rework3.py`.
2. Add `optA5` to `VARIANTS` in `trig03_optA_spec_and_render.py`, generate `trigger_v31_nut_optA5_spec.json`, run the latch audit and the render, and look at the shoulder close-up.
3. Write `docs/trigger_v3/trig03_rework3.md`. Its build spec covers:
   - insert stock: O1 annealed ground flat stock 1.0;
   - the rebate milled 0.02 shallow of the measured step;
   - the R 0.10 groove with a Ø0.2 ball-nose engraving bit, plunged to its centre: radius guaranteed by the tool, inspected in profile at the side faces;
   - heat treatment: foil wrap, 800–815 °C, about 10 min, warm oil quench, temper at once at 180–200 °C twice for 1 h (about HRC 58–60), then a flatness check (surface plate / glass, 0.02 feeler) and a crack check (dye penetrant or oil-and-chalk under 10×);
   - lap the face, then lap the tip back to fit: insert does not rock, a 0.02 feeler does not enter under the tip, tip ≥ 0.61 by micrometer;
   - pocket: deep floor milled, reliefs filed 0.02–0.05 (feeler under the dry-fitted heel: 0.02 enters, 0.05 does not), step face filed square into the relief, step top left high then skimmed until the DTI (0.01) reads 0.35–0.37;
   - corners sharp, deburred only.

   The instruments, the heat-treatment route and the Ø0.2 bit go in the report as questions for Gabriel (assumed means).
4. Report `ops/reports/TRIG-03.md`: archive the current one to `ops/reports/_archive/TRIG-03.submission3.md` first. Answer audit #3 F1–F4 and every SUP 17:25 acceptance line. Give R9c at both N_ns. Record a decision line for A5.
5. Run the full suite once (about 25 min), then submit.
