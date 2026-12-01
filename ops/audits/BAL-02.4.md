# Audit BAL-02 #4 — PASS

Branch `task/BAL-02`, commit `b0ef4d9`, base `8cf7c4c` (rework diff `c1c482e..b0ef4d9`), audited 2026-12-01 on MSI by AUD-M2. Commands from the root of the clone (`C:\PX2work\wt\AUD-M2`) with the task's interpreter (`python` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`) and `PYTHONPATH` = the clone. Scratch: `C:\PX2work\run\AUD-M2.scratch\` (`offgrid.py`, `offgrid_frozen.json`, `dscan_frozen.*`, `dscan_cad.*`, `study.*`, `full_suite.log`).

SUP 11:10 asked for two fixes only. Both are done and both hold on my reruns. Finding 1: `CLOSURE_ZETA_MIN` is 0.05. The builder's dense scan (2280 points, frozen build) reproduces to the digit: −3.50 / −0.10 pt inside the domain, never above the reference. On my own grid, placed off the builder's grid, the worst in-box point is **−3.56 pt**. That is 0.06 pt past the stated −3.50, step-converged, and on the conservative side. I log it as an observation, not a finding (see O1). Finding 2: the bolt-mass steps now come from one method on each side, with the reference beside them, and they match audit BAL-02.3's figures. The study regenerates identically. The package tests pass, and so does the full suite on MSI (result below). Nothing outside the package, its docs and its report is touched.

## What it has to do (A.1, my words)

Unchanged from audit BAL-02.3, and I agree with it. At sear release the string rests on the nut at the latched x (−183.126 in CORE-04; latch_contact gives −183.135 on the frozen preset). The limbs hold U(latched) − U(brace) above brace: 18.708 to 19.562 J at E 35 (STR-09 §8, SUP 06:55). draw_force's own path gives 19.497 J, which is kept for comparison only. The string drives nock and bolt about 145 mm in about 8 ms. The bow's mass referred to the nock falls from 160.6 g to 0.485 g, so an elastic string must stop the tips by stretching and ringing. The model has to give:
- bolt speed, energy and efficiency against bolt mass, with 154, 250 and about 400 gr side by side;
- where the rest of the energy goes;
- 100 % for a massless bow, and the elastic dry-fire speed at zero bolt mass;
- J at the bolt per gram removed from the tip.

Everything is `simulated` on `assumed` masses, E, EA and ζ. Where the first-order closure is used in place of the 2-DOF reference, the stated error between them is part of the claim. That claim is what this round has to make true.

## Assumptions: mine vs the builder's

| Item | Mine | Builder | Difference |
|---|---|---|---|
| Frame, units | B; mm, N, J, g, m/s | same | none |
| Latched x, energy range | as above | same | none |
| Closure domain | stated band must hold on a dense grid over EA 100–1200 kN, ζ up to 0.2, bolts 2–30 g (SUP 11:10), checked off the builder's grid | ζ ≥ 0.05, kept ≤ 0.15; −3.50 / −0.10 pt from the builder's grid | 0.06 pt off-grid (O1) |
| Bolt-mass steps | one method per step | one method per step; reference beside | none |
| Masses, EA, ζ, E | BAL-01 as merged; assumed | same | none |

## Findings

None.

## Observations (no effect on the verdict)

| # | Observation | Numbers | Reproduce |
|---|---|---|---|
| O1 | **The stated band is the builder's grid extremes. Off that grid it is about 0.06 pt wider at the low end.** Inside the scanned box (EA 100–1200 kN, ζ 0.05–0.2, bolts ≤ 30 g), I placed 624 in-domain points off the builder's grid (EA 110/175/350/450/700 kN, ζ 0.05/0.055/0.065/0.085/0.125/0.175, bolts 2.5–29.5 g). They give **−3.56 to −0.104 pt**, against the stated −3.50 / −0.10. The closure is never above the reference. Worst point: EA 175 kN, ζ 0.065, 11.5 g, kept fraction 0.150, closure 0.8159 against reference 0.8515. Both are step-converged (dt 2 / 1 / 0.5 µs: 0.81591 ×3; 0.85151 / 0.8515 / 0.8515). This is 0.06 pt of efficiency, about 0.04 % of bolt speed, on the safe side. The test allows −3.6. The docstring and doc could say "about 3.6", or "−3.5 on the grid". Not worth a round. | Range-end energies (plugin's `energy_cases`): 19.562 J gives −3.52 (EA 100, ζ 0.075, 16 g); 18.708 J gives −3.34. Outside the scanned EA and ζ, where the code still applies the closure: EA 75 kN, ζ 0.065, 19.5 g gives −3.99. ζ 0.3 / 0.5 give −3.20 / −3.04. EA 1500–3000 kN gives −3.34 / −2.92. Never above anywhere (max −0.05, at 40 g). The study's one closure cell at 75 kN that sits inside the bolt grid at nominal ζ is 300 gr: −3.28 pt, inside the band. | `python C:\PX2work\run\AUD-M2.scratch\offgrid.py frozen_2026_11_29 -183.126 out.json 4` (233 s on MSI), then filter `E is None`, `100<=ea_kN<=1200`, `zeta<=0.2`, `g<=30` and take min/max of `d`. Step check: `python -c "from px2_twin.sims.shot_energy.study import _setup; from px2_twin.sims.shot_energy.energy import launch, LATCHED_X_CORE04 as X; from px2_twin.sims.shot_energy.elastic import ElasticFields, reference_2dof; *_,p=_setup('frozen_2026_11_29'); f=ElasticFields(p); s=p.s_at_x(X); print([round(launch(p,11.5,s,175e3,0.065,fields=f,use='closure',dt_us=dt)['efficiency'],5) for dt in (2.,1.,.5)],[round(reference_2dof(f,11.5,s,175e3,0.065,dt_us=dt)['efficiency'],5) for dt in (2.,1.,.5)])"` |
| O2 | **Nominal ζ equals the domain limit (0.05).** A ζ of 0.045 would hand every nominal row to the reference, and efficiency at 154 gr would rise by about 2.5 pt (0.846 → ~0.87). This does not flatter: the closure is the lower of the two, and the reference is printed beside it at nominal (0.870 / 0.935 / 0.967). The doc's damping table already shows the jump between the ζ 0.02 row (reference) and the 0.05 row (closure), and explains it. For a reader of the headline: "efficiency 0.846 at 154 gr" is the conservative method. The reference says 0.870. | study `## String damping` and `## Closure against …` | study regeneration below |
| O3 | Audit BAL-02.3's out-of-scope items 1–3 are unchanged, as SUP 11:10 asked: the `waiting_for` text is the same on every preset, `asbuilt_2026_11_30` gets no range, and the range gate is `abs(e − 19.497) < 0.01`. For whoever wires STR-11 and TRIG-14. | — | — |
| O4 | `networkx` is now installed in the MSI venv (3.7). The `string_opt` failure of audit BAL-02.3 is gone. | — | `python -c "import networkx"` |

## Checked and fine

- **BAL-02.3 finding 1, fixed.**
  - `CLOSURE_ZETA_MIN = 0.05` (`energy.py` line 64).
  - `domain_scan frozen_2026_11_29` on MSI took 279 s with 4 workers. Its output is identical to the committed `closure_domain_frozen_2026_11_29.txt` (ζ ≥ 0.05: 873 points, −3.50 / −0.10; ζ ≥ 0.02: −5.67 / +0.71).
  - `domain_scan cad_baseline --x -183.136` took 196 s. It is identical to the committed file (−3.81 / −0.11, switch at 16 g / 247 gr), apart from the header line.
  - The docstring §4, doc §1 item 5, the plugin's provenance string and the report all give the same band. They say it was scanned on the frozen build, give the `cad_baseline` figures, and say that the step falls inside the bolt grid there (with the advice to use `use="reference"`). They restrict "error tracks kept fraction" to ζ ≥ 0.05 and quote the audit's counter-example.
  - The new test checks nine points over EA 100–1200 kN and ζ 0.05–0.2. It also checks that the audit's three out-of-band points raise `ClosureDomainError` and fall to the reference under `auto`. Reverting the limit to 0.02 fails it: the test asserts the constant and the raise.
- **BAL-02.3 finding 2, fixed.** The study prints "Steps in bolt energy" with one method per step. EA 150 kN 154 → 250 gr is taken from the reference on both sides (+1.67), and nominal gives +1.61 [ref +1.26]. These match audit BAL-02.3's figures. §4 compares bolt against tip within one method (+1.26 against +0.60 J reference; +1.61 against +0.84 J closure). The hand-run reference tip figures in §4 reproduce: aluminium-density steel +0.373 / +0.184 J and titanium-density +0.246 / +0.123 J at 154 / 250 gr; tip −10 / −20 / −30 % +0.203 / +0.403 / +0.597 J at 154 gr.
- **Reproduction (C).** `python -m px2_twin.sims.shot_energy.study frozen_2026_11_29 <scratch csv> --convergence` took 1 min 26 s on MSI. The output is identical to the committed `.txt` except for the output-path line, and the CSV is identical. The ζ 0.02 rows changed to reference values (0.876* / 0.914* / 0.929* / 0.948* / 0.964* / 0.970*). The nominal rows are unchanged (0.8455 / 0.9283 / 0.9647).
- **Convergence (D).** The study's step table reproduces (57.479 / 57.483 / 57.484 m/s; closure dt 4–0.5 µs: 0.84552 → 0.84551). Both methods are step-converged at my worst off-grid points (O1).
- **Earlier rounds' findings** stay fixed: no bypass or clamp at zero bolt (147.36 m/s, reference), no row on the rigid bound, a floor check that can fail and is labelled `assumed`, and the latched x from latch_contact. The package tests cover these and pass.
- **Gaming (F).** `git diff 8cf7c4c HEAD` touches only `px2_twin/sims/shot_energy/`, `docs/ballistics/` and `ops/reports/BAL-02.md`. No other task's test, threshold, preset, snapshot or frozen file is in it. The domain constant was raised, which narrows the closure's use; it was not loosened. It is logged in `ops/decisions/BAL.md` (11:18:15) with its reason. The new test's tolerance (−3.6 / −0.05) is slightly wider than the stated band (O1). The 65 % in NORTH_STAR is not edited.
- **Provenance (H).** `simulated` on `assumed` masses, EA, ζ and E throughout. 19.562 J is labelled as an auditor's run, not audited. "Validated" appears only in "Nothing here is validated".
- **Commit identity.** Every branch commit has author and committer `px2-winder@users.noreply.github.com`.
- **Tests.** `python -m pytest -q px2_twin/sims/shot_energy`: 42 passed (44 s). Full suite `python -m pytest -q -p no:cacheprovider` on MSI: 16 min 46 s, **exit 0**. The progress lines show 397 results with no F and no E. The summary line is not in the log (warnings only), so the count is taken from the progress characters (`C:\PX2work\run\AUD-M2.scratch\full_suite.log`).

## Not checked, and why

- **An independent 2-DOF of my own this round.** My round-1 model agreed with the builder's reference to ≤ 0.004 at nominal. I used the builder's reference as the yardstick, relying on its step convergence (checked again at O1's points).
- **The off-grid check on `cad_baseline`.** I only reproduced the builder's scan there. The band on that build is the builder's grid figure (−3.81), and the same 0.05-pt-scale off-grid widening probably applies.
- **The plugin through the registry with real latch_contact.** Not rerun this round. The only change to `sim.py` is the provenance string, and the plugin test passes. Audit BAL-02.3 ran it on four presets.
- **BAL-01 masses, loaded vs unstretched string lengths, the 19.562 J figure.** Taken as merged and as labelled. They are owned by BAL-01 and STR-11, and request STR-1796104764 is open.
- **Limb modes, hysteresis, friction, the third direction.** These are in neither solution, as stated. They belong to BAL-03.
- **The viewer.** Not opened. No web change is in the diff.
- **SolidWorks.** Not needed for this task.
