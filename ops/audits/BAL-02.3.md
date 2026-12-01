# Audit BAL-02 #3 — REWORK

Branch `task/BAL-02`, commit `cb0a705`, base `e86e7e2`, audited 2026-12-01 on MSI by AUD-M. Commands run from the root of the clone (`C:\PX2work\wt\AUD-M`) with the task's interpreter (`python` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`) and `PYTHONPATH` = the clone. Scratch: `C:\PX2work\run\AUD-M.scratch\` (`scan.py`, `scan1.json`, `plug.py`, `plug.txt`). The inline commands below need only the repository.

The finding of audit BAL-02.2 is fixed. The bypass and the clamp are gone. Zero bolt mass gives the elastic system's dry fire, 147.36 m/s, and the model reaches it continuously. `dry_fire_nock_mps` is that value, and the rigid 283.46 m/s has its own name. Outside its domain the closure raises or hands the row to the reference, and each row says which method gave it. The SUP 06:55 range (18.708 to 19.562 J) is applied. Everything regenerates identically and every test passes.

This is a rework because the new closure domain does not hold to its stated accuracy. The domain was the fix for BAL-02.2, and the code docstring, the doc (§1 item 5) and the report all state its accuracy the same way: "with ζ ≥ 0.02 and kept ≤ 0.15 E, between 3.7 points below and 0.2 above the reference". That band was set from a scan at ζ 0, 0.02, 0.03, 0.05 and 0.2 on three to six bolts. On a denser grid inside the same domain, and inside the assumed EA band, the closure is 4.88 points below and 0.71 points above the reference. The reference is step-converged at those points, so the error is the closure's. The band holds from ζ 0.05 up. There is also one smaller finding: some differences in the doc's bolt-mass steps mix the two methods.

This is the third rework, so it parks the task. Both findings need only a small fix (section "What would close it"). Nothing for Gabriel to decide is involved.

## What it has to do (A.1, my words)

At sear release the string rests on the nut at the latched x. On the frozen preset that is x −183.135 from today's `latch_contact` run on MSI, against −183.126 in CORE-04, and 0.5 mm short of full draw. The limbs then hold U(latched) − U(brace) above brace. STR-09 §8 (merged) gives 18.708 J on the frozen nut and 18.766 J on today's nut, both with the handoff string. SUP 06:55 adds 19.562 J for today's string, from an auditor's run that has not been audited. draw_force's own path (CAD Load kink y 5.352) gives 19.497 J, and no part of the build bends the string there. All of these are at E 35, assumed.

The string drives nock and bolt about 145 mm in about 8 ms. Referred to the nock, the bow's mass falls from 160.6 g at the latch to 0.485 g at brace (BAL-01). So the string has to stop the tips and cams in the last 20 mm, and an elastic string does that only by stretching and ringing. A rigid string gives the upper bound m_b/(m_b+m_0).

The model must:
- give bolt speed and efficiency against bolt mass;
- show where the rest of the energy goes;
- reduce to 100 % for a massless bow and to the dry-fire speed at zero bolt mass;
- start from the latched x, with x, nut bend and string as inputs of the energy;
- show 154, 250 and about 400 gr side by side;
- give J at the bolt per gram removed from the tip.

Every number is `simulated` on `assumed` masses, E, EA and damping. The model has two solutions of the same idealised system: the energy-balance closure (the BAL-02 number) and a direct 2-DOF reference. Where one is used in place of the other, the stated error between them is part of what the model claims.

## Assumptions: mine vs the builder's

Taken from STR-09 §8 (`docs/strings/baseline.md`, as merged), CORE-04 §7, BAL-01 `masses.md`, live draw_force and latch_contact runs, and the task lines, before reading the report.

| Item | Mine, from the primary sources | Builder | Difference |
|---|---|---|---|
| Frame, units | B; mm, N, J, g, m/s | same | none |
| Latched x | latch_contact of the preset: −183.135 frozen, −182.073 nut z16, −183.136 cad_baseline (MSI today) | same in the plugin; −183.126 in the study | none |
| Energy | 18.708 / 18.766 (§8) / 19.562 (SUP 06:55, not audited); 19.497 = CAD Load kink, comparison only | same, no as-built figure, labels true | none |
| Bow inertia | BAL-01 `virtual_mass` | same | none |
| String | spring EA/(Lp+(Ts/Tp)²Ls), EA 150–600 kN assumed, ζ 0–0.2 assumed | same | none |
| Zero-bolt limit | the elastic system's dry fire, reached continuously | 147.36 m/s, reference solution, continuous | none |
| Domain of the closure, and its error | what the builder states must hold everywhere inside the stated domain, at least across the assumed EA and ζ bands | ζ ≥ 0.02, kept ≤ 0.15 E; error −3.7 to +0.2 pt, from a coarse scan | **finding 1** |
| Bolt-mass differences | from one method on both sides (the builder's own rule for J/g) | J/g follows it; the "steps in bolt energy" row does not | **finding 2** |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The closure's stated accuracy does not hold inside its stated domain** (B: the claim was checked on a convenient subset of its domain; F: the constants were set from that subset). The statement "with ζ ≥ 0.02 and (bow KE + stretch + damping) ≤ 0.15 E the closure is between 3.7 points below and 0.2 above the reference, never flattering except +0.2" appears in `energy.py` (docstring §4), in `shot_energy.md` §1 item 5 and §3, and in the report, which also says "it never flatters the system". It was set from ζ 0 / 0.02 / 0.03 / 0.05 / 0.2 and three to six bolts. I scanned EA 100, 150, 200, 250, 300, 400, 600, 900 and 1200 kN, ζ 0.02, 0.025, 0.03, 0.04, 0.05, 0.1 and 0.2, and bolts of 9 to 26 g: 693 points, 599 of them inside the domain. Inside the domain the error runs from **−4.88 to +0.71 points**. The band is broken at ζ 0.02 to 0.04, and also inside the assumed EA band (150–600 kN), not only at its edges. From ζ 0.05 up it holds on my grid (−3.38 to −0.11). The reference is converged at these points (dt 2 / 1 / 0.5 µs identical to 4 decimals, drift ≈ 5 mJ), so the error is the closure's. Two consequences: (a) "the error tracks the kept fraction" is not true at low ζ: −3.86 pt at a kept fraction of 0.070 (EA 100, ζ 0.02, 401 gr); (b) the closure flatters: +0.71 pt at EA 150 kN, ζ 0.02, 278 gr, and the test `test_closure_follows_the_reference_solution` asserts "never flatters" only at EA 300, ζ 0.05. The same domain also leaves a non-monotonic step (bolt energy falls as the bolt gets heavier). On the frozen build the step sits below every bolt of the study (8.4 g → 8.5 g: 16.35 → 15.69 J), as disclosed. On `cad_baseline`, through the plugin, it sits inside the bolt grid: 230 gr 37.46 J (reference), 250 gr 36.74 J (closure, 3.18 pt below the reference's 38.14 J). The report says the domain was not rescanned on another build. | In-domain extremes, closure / reference efficiency, kept fraction: EA 200 kN, ζ 0.025, 11 g (170 gr): 0.8188 / 0.8676, −4.88 pt, kf 0.145 (bolt speed −2.9 %, against the stated −2.2 %). EA 100, ζ 0.03, 18 g: −4.75 pt. EA 150, ζ 0.04, 13 g: −4.09 pt. EA 200, ζ 0.02, 13 g: −3.96 pt. EA 150, ζ 0.02, 18 g (278 gr): 0.8993 / 0.8922, **+0.71 pt**. EA 200, ζ 0.02, 23 g: +0.35 pt. Minimum / maximum by ζ (all EA): 0.02 −3.96 / +0.71; 0.025 −4.88 / +0.11; 0.03 −4.75 / −0.08; 0.04 −4.09 / −0.11; 0.05 −3.38 / −0.11; 0.1 −3.40 / −0.11; 0.2 −3.31 / −0.11. Reference dt 2 / 1 / 0.5 µs at EA 200, ζ 0.025, 11 g: 0.8676 three times. cad_baseline E 43.878 J, nominal string: 200 / 230 / 250 / 300 gr give 36.21 / 37.46 / 36.74 / 38.56 J. | Grid: `python C:\PX2work\run\AUD-M.scratch\scan.py 100,150,200,250,300,400,600,900,1200 0.02,0.025,0.03,0.04,0.05,0.1,0.2 9,10,11,12,13,14,16,18,20,23,26 out.json` (1 min 46 s, 4 workers). Inline, the two extremes and their step check: `python -c "from px2_twin.sims.shot_energy.study import _setup; from px2_twin.sims.shot_energy.energy import launch, LATCHED_X_CORE04 as X; from px2_twin.sims.shot_energy.elastic import ElasticFields, reference_2dof; *_,p=_setup('frozen_2026_11_29'); f=ElasticFields(p); s=p.s_at_x(X); [print(ea,z,g,round(launch(p,g,s,ea,z,fields=f,use='closure')['efficiency'],4),[round(reference_2dof(f,g,s,ea,z,dt_us=dt)['efficiency'],4) for dt in (2.0,1.0,0.5)]) for ea,z,g in ((200e3,0.025,11.0),(150e3,0.02,18.0))]"`. cad_baseline: the same with `_setup('cad_baseline')`, `s=p.s_at_x(-183.136)`, `launch(p,gr*0.06479891,s,fields=f)` for gr 200, 230, 250, 300. |
| 2 | **The doc's bolt-mass steps mix methods, against the builder's own rule** ("a J/g difference must come from one method", `study.py` line 293). In `shot_energy.md` §3, "Steps in bolt energy (EA 150 / 300 / 600 kN): 154 → 250 gr +1.3 / +1.6 / +1.0 J". At EA 150 kN, 154 gr is a reference row and 250 gr a closure row. With one method on both sides the step is +1.67 J (reference). At nominal both sides are the closure, which overstates the gain against the reference (+1.61 against +1.26 J), because the closure's error grows toward the light bolt. The doc gives the reference figure for J/g at nominal but not for this step. This step feeds the bolt reading ("154 → 250 gr is worth +1.6 J, more than taking 30 % off the tip"). The conclusion probably survives, but the number does not. | Steps 154→250 / 250→300 / 300→400 gr, auto vs reference only: EA 150 kN +1.34 / 0.62 / 0.68 vs +1.67 / 0.48 / 0.58; EA 300 +1.61 / 0.35 / 0.36 vs +1.26 / 0.30 / 0.32; EA 600 +0.97 / 0.20 / 0.22 vs +0.84 / 0.19 / 0.20 J. | `python -c "from px2_twin.sims.shot_energy.study import _setup; from px2_twin.sims.shot_energy.energy import launch, LATCHED_X_CORE04 as X; from px2_twin.sims.shot_energy.elastic import ElasticFields; *_,p=_setup('frozen_2026_11_29'); f=ElasticFields(p); s=p.s_at_x(X); G=0.06479891; [print(ea,[x['method'] for x in a],[round(a[i+1]['KE_bolt_J']-a[i]['KE_bolt_J'],2) for i in range(3)],[round(r[i+1]['KE_bolt_J']-r[i]['KE_bolt_J'],2) for i in range(3)]) for ea in (150e3,300e3,600e3) for a,r in [([launch(p,g*G,s,ea,fields=f) for g in (154,250,300,400)],[launch(p,g*G,s,ea,fields=f,use='reference') for g in (154,250,300,400)])]]"` |

What would close them, as I read it (the lane's call):
- **Finding 1.** Either raise `CLOSURE_ZETA_MIN` to a value where the stated band holds on a dense grid (0.05 holds on mine, −3.4 / −0.1; the ζ 0.02 sensitivity row would then come from the reference), or keep 0.02 and state the band that is true (−4.9 / +0.7, with the flattering cases named). Either way: scan densely across EA, ζ and bolt mass; test the band at more than one ζ and EA; state on the plugin or in the doc that the band and the step position were checked on the frozen build only; and say that on `cad_baseline` the step falls inside the bolt grid.
- **Finding 2.** Take the steps from one method, the same rule as J/g, and give the reference figure beside the closure's as §4 does.

## Checked and fine

- **BAL-02.2 finding 1, fixed.** (a) No bypass: `launch(path, 0, ...)` returns `method = reference_2dof`, 147.36 m/s. (b) No rescale: the clamp is gone; outside the domain, `use="closure"` raises `ClosureDomainError`. (c) Continuous: 1e-6 g gives 147.36 m/s, and speed falls monotonically to 10 g (test, and rerun). (d) Through the plugin with real latch_contact, `dry_fire_nock_mps` is 147.37 m/s and `dry_fire_rigid_bound_mps` is 283.46 m/s, both with schema comments. (e) The rewritten limit test fails if the closure or the rigid value is returned near zero. Nominal rows are unchanged from round 2 (0.8455 / 0.9283 / 0.9647).
- **BAL-02.2 out-of-scope 1 (SUP 06:55), done.** The energies are traced to STR-09 §8: 18.708 J (frozen nut 3.3736) and 18.766 J (as-built nut 3.5236), handoff string. 19.562 J is labelled as an auditor's run, not audited. No figure is called as-built. The plugin gives `E_shot_range_J` [18.708, 19.562] and `energy_cases` only on `frozen_2026_11_29` at ≈19.497 J; other presets say "not applied". Bolt figures at the range ends, 154 / 250 / 400 gr: 15.90 / 17.40 / 18.06 J (18.708) and 16.53 / 18.16 / 18.87 J (19.562), reproduced through the plugin.
- **Earlier BAL-02.1 findings** stay fixed. No nominal row is on the rigid bound. The floor check can fail and is labelled `assumed` (12.68 J, PASS; note gives 12.16–12.72 J over the range). The latched x is the preset's own (−183.135 / −182.073 / −183.136 here). The E and string-density sensitivities are present.
- **Reproduction (C).** `python -m px2_twin.sims.shot_energy.study frozen_2026_11_29 <scratch csv> --convergence` ran in 1 min 52 s on MSI. The printed output is identical to the committed `shot_energy_study_frozen_2026_11_29.txt` except the output-path line, and the CSV is identical (line endings ignored).
- **Plugin through the registry with real `stow_kinematics` → `latch_contact`** on `frozen_2026_11_29`, `frozen_cad_nut_z16`, `cad_baseline` and `asbuilt_2026_11_30`: 42–56 s each, no error, method per row as described, labels true.
- **Convergence (D).** The study's step table is reproduced (57.479 / 57.483 / 57.484 m/s). The reference at the outlier points of finding 1 and in the ζ 0 row (154 / 200 / 250 / 300 gr: 0.8433 / 0.9422 / 0.9332 / 0.9289) does not move with dt 2 / 1 / 0.5 µs. The ζ 0 row's unevenness is physical in the model (ringing), not a step effect, as the doc says.
- **Limits.** Massless bow 100 % (test). Stiff string → rigid bound (test). Zero bolt as above.
- **Gaming (F).** The diff from base touches only `px2_twin/sims/shot_energy/`, `docs/ballistics/` and `ops/reports/BAL-02.md`. No other task's test, check, threshold, preset, snapshot or frozen file is touched. The rewritten dry-fire test belongs to this task, is unmerged, and is logged in `ops/decisions/BAL.md` (main, 08:57:28) with its reason. NORTH_STAR is not in the diff, and the 65 % is used only in the floor check, labelled `assumed`. The 0.15 kept limit is not tuned to flatter: a stricter limit would raise the headline (0.846 → 0.870), as the report says.
- **Provenance (H).** `simulated` on `assumed` throughout. "Validated" appears only in "Nothing here is validated". No BAL-06 bounds and no whole-crossbow mass are used.
- **Commit identity.** All branch commits have author and committer `px2-winder@users.noreply.github.com`.
- **Tests.** Package `python -m pytest -q px2_twin/sims/shot_energy`: 41 passed (53 s). Full suite: see the line below.

- **Full suite** `python -m pytest -q` on MSI: 20 min 49 s, exit 1, with **one failure, not from this branch**: `px2_twin/sims/string_opt/test_track.py::test_track_file_reproduces_from_the_mesh`, `ModuleNotFoundError: No module named 'networkx'` (raised in trimesh). `networkx` is listed in `ops/run/requirements.extra.txt` on main (added after this branch's base) but is not installed in the MSI venv. The branch does not touch `string_opt`. As an auditor I install nothing; the gap is logged with the helper as an event. The progress lines give 330 passes and that 1 failure, with no E and no other F.

## Not checked, and why

- **An independent 2-DOF of my own.** Not written this round. AUD-M2's round-1 model agreed with the builder's reference to ≤ 0.004 at nominal (doc §3), so I used the builder's reference as the yardstick, relying on its convergence and stiff limit.
- **Finding 1 below 9 g and above 26 g, and EA 75 kN.** My grid starts at 9 g. The domain edge at nominal is 8.5 g, and the builder's table covers 2 to 8.5 g.
- **Domain scan on other presets.** Only the closure-vs-reference spot check on `cad_baseline` at 200–400 gr, nominal string.
- **BAL-01 masses and tip what-ifs.** Taken as merged and as checked in audit BAL-02.1. I did not recompute them part by part.
- **Loaded vs unstretched string lengths.** STR's convention; request STR-1796104764 is open.
- **The 19.562 J figure.** Taken from SUP 06:55 as labelled; not rerun (STR-11 owns the string).
- **Limb modes, hysteresis, friction, the third direction.** Not in either solution, as stated; BAL-03.
- **The viewer.** Not opened. No web change is in the diff, and I did not check whether the sim is badged as unaudited.
- **SolidWorks.** Nothing in this task needs it.

## Out of scope (no effect on the verdict)

1. **The `waiting_for` text is the same on every preset.** On `cad_baseline` (43.88 J) it still says "the shot is shown over 18.7 to 19.6 J at E 35". `E_shot_basis` on that preset is correct ("not applied").
2. **`asbuilt_2026_11_30` gets no range.** It gives 19.501 J on the CAD Load kink and "the as-built range of the frozen build is not applied", although it is the as-built preset. The basis says it is not the as-built nut. For whoever wires STR-11 and TRIG-14 into presets.
3. **The range gate is fragile.** `abs(e_shot - 19.497) < 0.01` in `sim.py`: a 0.02 mm move of latch_contact's x drops the range silently. Today −183.135 gives 19.501 J, inside the gate.
4. **latch_contact on MSI now gives −183.135** (same as Winder). The 0.011 mm difference noted in audit BAL-02.2 is gone; main moved.
5b. **MSI venv is missing `networkx`** (listed in main's `requirements.extra.txt`), so `string_opt/test_track.py` fails there. Full suite 20 min 49 s on MSI (7 min 35 s in audit BAL-02.1). Logged as an event.
5. **Dynamic string peaks** (1019–1147 N per half at 154 gr, 3237 N in a dry fire, EA 300 kN) are labelled pointers for BAL-03/04. Whoever sizes the string loops and the cam anchor should see them.
