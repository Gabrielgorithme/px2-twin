# Audit BAL-02 #2 — REWORK

Branch `task/BAL-02`, commit `3ce7c66`, base `07c9441`, audited 2026-12-01 on WINDER by AUD-W2. Commands run from the repository root of the clone (`C:\PX2work\wt\AUD-W2`) with the task's interpreter (`python` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`) and `PYTHONPATH` = the clone for scratch scripts. Scratch scripts: `C:\PX2work\run\AUD-W2.scratch\probe1.py`, `probe2.py`, `probe3.py` (all reproduce from the repository alone; the one-liners below need nothing else).

The four findings of audit BAL-02.1 are fixed: the κ rule is gone, no bolt sits on the rigid bound, the closure follows a direct solution of the same elastic system and stays below it, a heavier string now always costs energy, the floor check can fail and is labelled `assumed`, the latched x comes from `latch_contact` of the preset in hand, and the limb E and string density sensitivities are shown. Everything regenerates identically.

The rework is for one acceptance line that is met by a bypass, not by the model: **zero bolt mass does not give the dry-fire speed.** The closure that produces every result goes to 0 m/s as the bolt mass goes to zero, after creating more than twice the shot's energy in losses, which a clamp hides; at exactly zero the code skips the closure and returns the rigid-string speed, 283 m/s. The elastic system's own dry fire (the builder's reference solution) gives 147 m/s. The plugin publishes the 283 m/s as `dry_fire_nock_mps` with no label.

## What it has to do (A.1, my words)

At sear release the string sits on the nut at the latched position (x −183.126 on the frozen preset, CORE-04; 0.52 mm short of full draw). The limbs hold U(latched) − U(brace) above brace: 19.497 J on draw_force's string kink (y 5.352), E 35 GPa assumed; 18.766 J on today's nut face per STR-09 §8 (now merged). The string drives the nock and bolt about 145 mm in about 8 ms. Per side a 63 g tip assembly and the cam ride on the string; referred to the nock this is 160 g at the latch falling to 0.5 g (string only) at brace, so the tips must be stopped through the string in the last 20 mm. A rigid string hands all of it back (upper bound m_b/(m_b+m_0)); a real string stretches, rings and keeps part of it. The model must give bolt speed and efficiency against bolt mass, show where the rest goes, reduce to 100 % for a massless bow and to the dry-fire nock speed at zero bolt mass, start from the latched x as an input, and give J at the bolt per gram removed from the tip. Everything `simulated` on `assumed` masses, E, EA, damping.

## Assumptions: mine vs the builder's

From draw_force (live run), `docs/ballistics/masses.md` (BAL-01 as merged), `docs/core/cycle_contract.md` §7, `docs/strings/baseline.md` §8 on main (29127ac), the task lines, before reading the report.

| Item | Mine, from the primary sources | Builder | Difference |
|---|---|---|---|
| Frame, units | B; mm, N, J, g, m/s; d(draw)/d(string x) = −1 | same | none |
| Start | latched x from latch_contact of the preset | same in the plugin (−183.135 frozen, −182.073 nut z16 on Winder); CORE-04 constant −183.126 in the study | none |
| Energy | 19.497 J (kink 5.352), 18.956 J (x −182.058), 18.766 J (STR-09 §8 nut as built) | same three cases; 19.497 still the headline | none for this round (SUP 06:55 line binds the next rework only; see Out of scope 1) |
| Bow inertia | BAL-01 `virtual_mass`, 160.6 g → 0.485 g | same | none |
| String | each half a spring EA/(Lp+(Ts/Tp)²Ls), EA 150–600 kN assumed | same, 300 kN nominal, ratio frozen at brace (482 vs 493 mm, 2 %) | none |
| String damping | not given by any source; must be assumed | ζ 0.05 (0–0.2) assumed, shown to move results ≤ 1 pt from 0.02 to 0.2 | none |
| Limit, massless bow | efficiency → 1 continuously as bow mass → 0 | early return in `bow_response`; I checked continuity (below) | none |
| **Limit, zero bolt** | the model's v(m_b) → the elastic system's dry-fire nock speed at brace, continuously | bypass at m_b = 0 to the rigid path (283 m/s); closure → 0 m/s | **finding 1** |
| Tip cases, J/g | as SUP 02:25 | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The zero-bolt limit (acceptance line 2) is not met by the model that gives the results; it is met by a bypass, the closure creates energy for light bolts and a clamp hides it, and the plugin publishes the rigid dry-fire speed unlabelled** (B: the rule is checked on a convenient subset). (a) `energy.launch` runs the elastic closure only `if ea_n is not None and mb > 0`; at m_b = 0 it returns the rigid path, √(2E/m_0). The test `test_limit_zero_bolt_gives_dry_fire_speed` calls `launch(path, 0.0, s_l)` with the default elastic string and passes only through that bypass; its continuity assert is on the rigid path (`ea_n=None`). (b) The closure itself, as m_b → 0: `bow_response` returns kept energy (bow KE + stretch + damping) of 43 J from 19.5 J available at 1e-6 g, still above E at 1 g. `launch` then rescales the three terms to E (`if kept > E: ... x * E / kept`, energy.py) and returns v = 0 with no warning. The model's speed jumps from 0 at 1e-6 g to 283 m/s at 0 g. (c) Against the builder's own reference solution of the same elastic system the closure degrades fast below the grid, which the doc does not state (it bounds its error only in EA and ζ). (d) The elastic system's dry fire (reference) crosses brace at 147.4 m/s, about half the 283 m/s the plugin carries as `dry_fire_nock_mps` (schema field with no label, in an output whose provenance says "closed by the bow's response on an elastic string"). The dry fire is in the North Star's ballistics scope and BAL-03/04 will read this output; the report itself points them at `reference_2dof(..., 0.0, ...)` for dry fire, so the two disagree inside one package. In the published grid (154–400 gr, EA 75–1200 kN, ζ 0–0.2) the clamp is never active (largest raw kept/E 0.68, at 75 kN, ζ 0, 154 gr), so the tables of the doc are not affected. | EA 300 kN, ζ 0.05, E 19.497 J. Closure v (m/s) / efficiency at m_b = 0, 1e-6, 1e-3, 0.1, 0.5, 1.0, 2.0, 5.0 g: 283.43 / –, 0.00, 0.00, 0.00, 0.00, 0.00, 61.70 / 0.195, 69.61 / 0.621. Raw `bow_response` at 1e-6 g: KE_bow 39.33 J, stretch 2.63 J, damping 1.03 J (sum 43.0 J = 2.2 E). Closure / reference efficiency: 3 g 0.391 / 0.586; 5 g 0.621 / 0.720; 7 g 0.746 / 0.800; 10 g (154 gr) 0.846 / 0.871. Reference at 0.5 g: 124.2 m/s; 2.0 g: 96.8 m/s; dry fire: nock 147.37 m/s at brace (t 7.38 ms), string KE 4.96 J, bow KE 11.17 J, T peak 3238 N, drift 37 mJ. Plugin on the frozen preset with real latch_contact: `dry_fire_nock_mps` 283.5. | `python C:\PX2work\run\AUD-W2.scratch\probe1.py` (10 s), or inline: `python -c "from px2_twin.sims.shot_energy.study import _setup; from px2_twin.sims.shot_energy.energy import launch, LATCHED_X_CORE04 as X; from px2_twin.sims.shot_energy.elastic import ElasticFields, bow_response, reference_2dof; *_,p=_setup('frozen_2026_11_29'); s=p.s_at_x(X); f=ElasticFields(p); [print(b, round(launch(p,b,s,fields=f)['v_mps'],2)) for b in (0.0,1e-6,1.0,2.0,5.0)]; print(bow_response(f,1e-6,s,300e3,0.05)); print(reference_2dof(f,0.0,s,300e3,0.05,dt_us=2.0)['v_bolt_mps'])"`. Plugin value: `python C:\PX2work\run\AUD-W2.scratch\probe3.py` (2 min 16 s on Winder, runs latch_contact). Clamp scan over the published grid: `probe2.py` (39 s). |

What would close it, as I read it (the lane's call): the zero-bolt limit answered on the elastic model, with the number (147 m/s on the reference, or a closure that tends to it); the closure's domain in bolt mass stated, and outside it an error or an explicit flag instead of a silent rescale; `dry_fire_nock_mps` either the elastic system's value or renamed and labelled as the rigid bound; the limit test written so that it fails if the closure is broken near m_b = 0.

## Checked and fine

- **Earlier findings (BAL-02.1).** 1: no nominal row on the bound (1.7 to 10.8 pt below); closure against reference reproduced at 154 / 250 gr (0.846 / 0.871, 0.928 / 0.935 here); string mass now costs energy (test). 2: one check, `assumed`, value 12.68 J PASS on the frozen preset with real latch_contact, WARN path tested; balance check removed. 3: plugin with real `latch_contact` on Winder: frozen −183.135 → 19.501 J, 16.49 J at 154 gr; `frozen_cad_nut_z16` −182.073 → 18.964 J, 16.09 J; source label true. 4: E 30/35/40 and 4.0/5.0/6.9 g/m tables present and regenerated.
- **Reproduction (C).** `python -m px2_twin.sims.shot_energy.study frozen_2026_11_29 <scratch csv> --convergence`: 2 min 4 s on Winder; printed output identical to the committed `shot_energy_study_frozen_2026_11_29.txt` except the output-path line; CSV identical (line endings ignored).
- **Convergence (D).** In the regenerated study: draw step 0.5/0.25/0.125 mm with closure dt 2/1/0.5 µs: v 57.479 / 57.483 / 57.484 m/s; reference dt 2/1/0.5 µs: 58.316 ×3. Holds in value. The light-bolt breakdown of finding 1 is not a step effect.
- **Massless-bow limit.** Continuous, not only by the early return: bow terms scaled by 1, 0.1, 0.01, 1e-3, 1e-4, 0 (string kept) at 154 gr: 0.8455, 0.9535, 0.9561, 0.9562, 0.9562, 0.9562 = m_b/(m_b+m_str). Stiff string → rigid bound (test, and doc 0.9535 vs 0.9536).
- **Clamp in the published tables.** Never active: largest raw kept/E 0.682 (EA 75 kN, ζ 0, 154 gr) over EA {75…1200} × ζ {0…0.2} × the six bolts.
- **Energy partition against the reference** (EA 300, ζ 0.05). 154 gr: closure bolt 16.48 / string KE 0.80 / bow KE 0.08 / stretch 1.96 / damping 0.17 J; reference 16.97 / 0.78 / 0.04 / 1.57 above brace / 0.15. 250 gr: 18.10 / 0.54 / 0.00 / 0.75 / 0.11 against 18.23 / 0.51 / 0.00 / 0.65 / 0.11. Same split, the closure a little pessimistic, as the doc says.
- **Reference solution as a yardstick.** Same E_shot (19.4966 J) as draw_force; drift 5 mJ at nominal; one separation on the grid; reaches the rigid bound with a stiff string. It was written after the builder had audit BAL-02.1's numbers, so its agreement with them is weaker evidence than it looks; its conservation and its stiff limit are what I rely on.
- **Gaming (F).** Diff from base: 14 files, all in `px2_twin/sims/shot_energy/`, `docs/ballistics/` (lane BAL owns both) and `ops/reports/BAL-02.md`. No other task's test, threshold, check, preset, snapshot or frozen file is touched. The test changes are to this task's own unmerged tests, listed in the report and in `ops/decisions/BAL.md` (06:59 entries). The floor check uses the North Star's 11 J and 65 %; its WARN level is 11/0.65, not a new threshold. No nominal tuned against a limit.
- **Provenance (H).** `simulated` on `assumed` throughout; rigid figure shown only as a bound; "validated" only in "Nothing here is validated"; no BAL-06 efficiency bound and no whole-crossbow mass used; NORTH_STAR not in the diff. `masses.md` §5 gets a pointer line only, old text kept.
- **Commit identity.** All seven branch commits: author and committer `px2-winder@users.noreply.github.com`.
- **Tests.** `python -m pytest -q px2_twin/sims/shot_energy/test_sim.py`: 14 passed (19 s). Full suite `python -m pytest -q`: 276 tests, all dots, no F or E, exit 0, one deprecation warning (starlette testclient), **26 min 48 s on Winder** (see Out of scope 6).

## Not checked, and why

- **An independent 2-DOF of my own.** Not written; AUD-M2's (MSI scratch) is not reachable from Winder. I relied on the builder's reference for its conservation and stiff limit only.
- **The 18.766 J case with a real nut-face bend.** draw_force still cannot place a bend at the latch alone; the doc moves the start point along the curve instead. Approximation stated; not chased.
- **Loaded vs unstretched string lengths.** STR's convention; request STR-1796104764 filed by the lane.
- **The third direction, limb modes, hysteresis, friction.** Not in the model, stated as such; BAL-03.
- **The viewer.** Not opened; no web change in the diff; whether the sim is badged unaudited was not checked.
- **Presets other than `frozen_2026_11_29` and `frozen_cad_nut_z16`** through the plugin with real latch_contact (2 min per pair on Winder).
- **The 300 gr recommendation** beyond its numbers (it is advice, not an acceptance line).
- **SolidWorks.** Nothing in this task needs it.

## Out of scope (no effect on the verdict)

1. **Next rework: the SUP 06:55 line now applies.** STR-09 is merged (`docs/strings/baseline.md` §8, main 29127ac): the latched state on the as-built nut is 490.5 N and 18.766 J; 19.497 J is the 2026-11-29 CAD kink, "kept for comparison only" there. The doc and report still headline 19.497 J and say STR-09 is "in rework". The next round must cite §8 as merged, show the 18.7 to 19.6 J range at E 35 with the string as an input, and call no single figure as-built.
2. **Recommendation 300 gr, "154 gr is ruled out".** The North Star's benchmark (Cobra R9) shoots 155 gr. The case made (after-shot energy, string peak) is reasonable and provisional until BAL-03, but ruling out the benchmark bolt is Gabriel's call to see, not a model output.
3. **Doc §2, "Efficiency barely moves with E (±0.3 pt)"** refers to the energy cases; with limb E it moves ±1.5 pt (0.861 / 0.846 / 0.830). Wording only.
4. **Builder's latched x differs between PCs** (Winder −183.135, MSI −183.124 in audit BAL-02.1, same preset). 0.011 mm, 6 mJ. Probably main moved between the runs; for whoever owns latch_contact, not BAL.
5. **pytest prints no `N passed` line** with `-q` in this repo (both my runs); counts are read from the dots.
6. **Winder was slow**: the full suite took 26 min 48 s (builder about 9 min, MSI 7 min 35 s in audit BAL-02.1), run once, alone from this session; the study took 2 min 4 s against the doc's "about 90 s". Logged with the helper as an event.
