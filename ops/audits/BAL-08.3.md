# Audit BAL-08 #3 — REWORK

Branch `task/BAL-08`, commit `b8d3d6379f02685fee7e4111c832e16fac8a6b73` (base `07cb8a206e37`; rework diff `668114dc..HEAD`), 2026-12-01, auditor AUD-W on WINDER.
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. My scripts and logs are in `C:\PX2work\run\AUD-W.scratch\bal08r3\`. `main\` there is a `git archive origin/main` (55b4ffa, which contains BAL-03 at 63c71c9, merged 19:49). Run the BAL-03-based scripts from it: `cd C:\PX2work\run\AUD-W.scratch\bal08r3\main`, then `PYTHONPATH=. PY ..\<script> ..\bolt_string_offset_frozen_2026_11_29.csv`. The CSV is the branch's, copied.

Audit #2's F5 is fixed and reproduces. The builder's `bolt_bal03_moment.py` is byte-identical when rerun on merged BAL-03. Its forces are converged in both solver steps, which the builder had not shown: dt 0.5 / 0.25 / 0.125 µs and draw step 0.5 / 0.25 / 0.125 mm give the same 199 / 208 / 291 N·mm within 1 N. Study and moment outputs regenerate byte for byte, on the branch and with the branch's package on current main. The bolt tests pass. No threshold, test or check outside the new package changed.

**One finding (F6), present since the first submission.** Doc §5 says, in bold, "**The bolt never sees 600 N**". That holds only at the nominal string EA, 300 kN. The doc's own assumed band is 150–600 kN (§0 l. 22, BAL-02 §1 item 4). At 600 kN, BAL-03's model at this nock puts **754 N** on the B400 bolt, 1.26 × the 600 N design load, and 580 N on B250. The §3 moments and hold-downs handed to BAL-05 are also at 300 kN only. At 600 kN they rise by 1.2 to 1.6 ×, to 430 N·mm and 4.7 N. The Ø5 pick survives at 150, 300 and 600 kN. The strength still holds, but the 600 N design case no longer covers the load the doc derives.

## What it has to do (A.1, my words)

A solid bolt lies in the BoltGuide trough (R 3.57, x −172.15 to −15.99). Its rear end is a flat tang that sits in the NutV2's 3.0 mm slot, between the two claws, against the front of the string at the latch. At release the nut turns top-forward and the string takes up its slack onto the nock. The string then snaps taut and pushes the bolt about 145 mm to brace. Over most of that stroke the BoltGuide walls as drawn lift the string 0.82 mm above the Ø5 axis.

The bolt has to:
- fit the groove and clear the turning nut;
- keep the string on the tang over the whole stroke;
- carry the force at the nock in the tang and the shaft. That force peaks at the snap and comes back while the string rides the walls, and it scales with how stiff the string is;
- say what holds it down against the pitching moment in each phase;
- be made with Gabriel's tools.

For 154, 250 and ~400 gr it gives speed, energy at the bolt and efficiency on one table, labelled, with the 65 % kept as an assumed placeholder. The nock width and y are `assumed` designs; the CAD has no bolt (CAD_CHANGES §10, CAD-11).

## Assumptions: mine vs the builder's

The primary-source tables of audits #1 and #2 stand. Nothing they rest on has changed since audit #2: `git diff 668114dc HEAD -- data/ px2_twin/presets px2_twin/sims/{bolt/design.py,bolt/sim.py,latch_contact,draw_force,shot_energy}` is empty. Current main only adds export folders and snapshots. `latest_cad_export()` still resolves to `2026-11-30_v1` on main, and `load_snapshot()` still defaults to `2026-11-29_baseline`. The rows this rework touches:

| Item | Mine | Builder | Agree? |
|---|---|---|---|
| Force on the bolt while the string rides the walls | BAL-03 (63c71c9, now merged and audited, BAL-03.3 pass), m·dv/dt in contact, at this nock: 241 / 254 / 354 N at 113.95 / 10.45 / 11.68 mm, EA 300 kN | same | yes |
| Snap force | 298 / 400 / 524 N at 0.13 / 0.18 / 0.23 mm, EA 300 kN | same | yes |
| String EA | `assumed`. Nominal 300 kN, **band 150–600 kN** (BAL-02 `shot_energy.md` §1 item 4: 5.13 mm² of Dyneema fibre at ~110 GPa, a cord keeps 30–100 %). BAL-03 sweeps 75–1200 kN | the band is used for efficiency (§0 l. 22); **forces, moments and hold-downs are at 300 kN only**, while §5 states "the bolt never sees 600 N" | **no → F6** |
| Design load on the bolt | 600 N, the nut overload (North Star §4), as a design case that should cover the derived peaks | same, and "never sees 600 N" | **no → F6** |
| Frames, units | B, mm, N, N·mm | same | yes |

## Earlier findings

| # | Fixed? | Evidence |
|---|---|---|
| BAL-08.1 F1–F4 | Yes (confirmed in #2), unchanged since | `design.py` and `sim.py` are untouched since 668114d. `test_sim.py` passes (10 tests). |
| BAL-08.2 F5, over-guide moment from the stroke mean | **Yes** | `bolt_bal03_moment.py` rerun on merged BAL-03 is **byte-identical** to `bolt_bal03_moment.txt`. Doc table arithmetic checks: snap envelope 298 / 400 / 524 × 0.11–0.57 = 33–170 / 44–228 / 58–299; Ø6 / Ø7 rows likewise; hold-down M / (L/2) = 1.73 / 2.26 / 3.25 and 2.03 / 2.06 / 3.17 N. `bolts_v1.json` shaft.source, doc §3, §3 tang root, §5, §6.3 and the report are corrected. The superseding decision line (BAL.md 18:56:57) is on main, written through the helper. The new test `test_offset_csv_is_the_plugins` ties the CSV to the plugin. **Convergence (standard D), not shown by the builder,** who varied only the recording interval: dt 0.5 / 0.25 / 0.125 µs gives 199 / 199 / 199, 208 / 208 / 208 and 291 / 291 / 291 N·mm. Draw step 0.5 / 0.25 / 0.125 mm (family re-solved) gives the same, with the guide-phase peak within 1 N and 0.1 mm of travel. |
| BAL-08.2 O6 | Addressed | §0 now says "sits at it (… 0.19 J over, inside that scaling's error)". |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F6 | **The force on the bolt, and the moments and hold-downs built on it, are given at the nominal string EA only. At the top of the doc's own assumed EA band, the B400 bolt sees more than the 600 N design load that §5 says it never sees** (standard A.4 loads; B, a claim checked on a subset of its range; "Optimisation or study": sensitivity to the assumed inputs).<br>• Doc §5 l. 222: "**The bolt never sees 600 N.** BAL-03's model … puts the peak force on the bolt at 298 / 400 / 524 N". §5 l. 221 and the table measure margins against 600 N as the envelope. §5 l. 223: "Margins against those peaks … 2.3 / 2.5 / 4.3 ×".<br>• §3 tang root (l. 198): "under the 135 MPa design case".<br>• §3 moment table, hold-down list and the report's "For the next lane" (BAL-05): 170–299 N·mm, 1.7–3.3 N. EA is not stated beside them; the script header says 300 kN.<br>• The EA band is the doc's own: §0 l. 22 reports efficiency at EA 150 / 600 kN. BAL-02 sets 150–600 kN as the assumed band. 600 kN is about 100 % of the Dyneema fibre modulus (BAL-02 §1 item 4).<br>• l. 224 notes that the peak "moves with string EA and damping", as an open item. That contradicts the bold claim two lines above, and nothing is quantified.<br>• **What survives:** the Ø5 pick holds at 150 / 300 / 600 kN for every mass. The closest case is B154 at 150 kN: Ø5 178 against Ø6 207 N·mm. The strength still holds: steel tang 1.25 × under yield at Kt 2 (doc: 1.3 ×), B154 Euler 1.57 ×. | BAL-03 at this nock (kink 0.585, build string, E 19.567 J, frozen preset), peak m·dv/dt in contact. EA 150 / 300 / 600 kN:<br>• **B154: 193 / 298 / 434 N**<br>• **B250: 263 / 400 / 580 N**<br>• **B400: 349 / 524 / 754 N**, which is 1.26 × the 600 N design load<br>• Converged: 753.6 / 753.7 / 753.7 N at dt 0.5 / 0.25 / 0.125 µs.<br>At 600 kN:<br>• Guide-phase re-strike: 259 / 370 / 512 N.<br>• Largest Ø5 moment: **247 / 330 / 430 N·mm** (stated 199 / 228 / 299).<br>• Hold-down at mid-length: **2.5 / 3.3 / 4.7 N** (stated 2.0–2.3 / 2.3 / 3.3).<br>• Tang, B400 at the snap: 754 N × 0.57 gives 75.4 + 64.5 = **140 MPa** nominal, against the "135 MPa design case". At Kt 2 that is 280 against 350 for the steel.<br>• Constant-load Euler margins: **1.57 / 1.76 / 2.99 ×** (stated 2.3 / 2.5 / 4.3).<br>Outside the doc's band, at BAL-03's 1200 kN: 620 / 825 / 1067 N. B154 is then at 1.10 × its constant-load Euler load. | EA sweep with moments per OD: `PY ..\ea_moment.py ..\bolt_string_offset_frozen_2026_11_29.csv` (54 s, log `ea_moment.log`).<br>Convergence at 600 kN, plus 1200 kN: `PY ..\ea600_dt.py` (log `ea600_dt.log`).<br>Tang: `PY -c "F=753.7;print(F/10+F*0.57/(2.5*4**2/6))"`.<br>Euler: `PY -c "print([round(a/b,2) for a,b in ((681,434.3),(1019,579.7),(2258,753.7))])"`.<br>Band: `grep -n "band 150" C:\PX2work\main\docs\ballistics\shot_energy.md`. Claim: `grep -n "never sees" docs\ballistics\bolt.md` (in `C:\PX2work\wt\AUD-W`). |

**What would close F6.**
- Give the snap and guide-phase forces, the Ø5 moments and the hold-downs at EA 150 / 300 / 600 kN, per mass, in §3, §5 and the report's BAL-05 section, with EA stated beside every figure.
- Replace "the bolt never sees 600 N" with the true statement: under 600 N at the nominal 300 kN; B400 reaches 754 N at 600 kN.
- Either restate the tang and Euler margins against the largest in-band force, or keep 600 N as the design case and say plainly that it does not envelope B400 at the stiff end of the band.
- Ø5 can stay. Its lead is smallest at B154, 150 kN: 178 against 207 N·mm.

## Checked and fine

- **C. Reproduction.**
  - `PY -m px2_twin.sims.bolt.study frozen_2026_11_29 <out>` on b8d3d63 is byte-identical to `docs/ballistics/bolt_study_frozen_2026_11_29.txt` (1 min 13 s).
  - With the branch's `px2_twin/sims/bolt` overlaid on `origin/main` 55b4ffa (`ovl\`), it is byte-identical again, so merging moves nothing.
  - `bolt_bal03_moment.py` on merged BAL-03 is byte-identical to `bolt_bal03_moment.txt` (`moment_rerun.txt`).
  - The study's updated BAL-03 constants (58.39 / 47.45 / 38.08 m/s) match.
- **D. Convergence of the guide-phase force.** See the F5 row: dt and draw step each halved twice, results held in value. Logs: `conv_dt.log`, `conv_step.log`.
- **Physics of the guide-phase force.** In the model the contact flag stays set from the snap to brace, with no re-contacts after lift-off (`conv_*.log`). So the 241–354 N peaks are force swings within continuous contact, not a re-impact after a gap. I did not trace their mechanism further. They are converged. Whether the real string does this is BAL-11's (string mass, limb modes). The doc gives the energy-balance fallback.
- **F. Gaming.** `git diff --name-status 07cb8a206e37 HEAD`: all `A`, new files only. The rework touched `bolts_v1.json` (a text field), `study.py` (comparison constants), `test_sim.py` (one test added, none weakened), docs and the report. No threshold, check definition or tolerance changed. No nominal sits on a limit.
- **H. Provenance.** Moments and forces are "simulated on assumed inputs". 0.77 % energies are `assumed`. Nothing is `measured` or "validated". See O7 for the BAL-03 status label.
- **Commit identity.** All 17 commits in `07cb8a206e37..HEAD` are `px2-winder@users.noreply.github.com`, author and committer. No personal data in the diff.
- **Mergeability.** `git merge-tree --write-tree origin/main HEAD` is clean.
- **Own package tests.** `PY -m pytest -q -p no:cacheprovider px2_twin/sims/bolt`: 10 passed (1 min 20 s).
- **Full suite.** `PY -m pytest -q -p no:cacheprovider` on b8d3d63, WINDER, 20:34 to 21:08: dots only, no F or E, exit 0. Warnings only: the scipy quad roundoff in `test_sections_ripped`, as before. Log: `C:\PX2work\run\AUD-W.scratch\bal08r3\full_suite.txt`.

## Not checked, and why

- **BAL-03's contact model itself.** It was audited in BAL-03.1–3 (pass). Whether the real string, with mass and limb modes, re-loads the nock over the guide as the massless-string model does is BAL-11's question. I checked only convergence and EA sensitivity.
- **ζ sensitivity** of the snap force. Not run. ζ is `assumed` (0.05 nominal) and l. 224 names it beside EA. Its effect on the bolt force is not known to me. Worth including in the F6 fix.
- **Part sanity (E).** Not redone. The bolt geometry, tang and materials are unchanged since audit #1, which covered them. Only the tang stress was recomputed, for F6.
- **`bolt_checks.py`.** Not rerun: its code and inputs are unchanged since audit #2, which found it byte-identical.
- **Hold-down lever.** The doc's M / (L/2) convention was taken as stated, not derived from the bolt's support points in the trough.
- **Bolt dynamics** (pitch, lift, string climbing the wall step). BAL-05's, as before.
- **SolidWorks.** Not opened. This is not a CAD lane, and the bolt does not exist in the CAD.
- **No images rendered.** The changes in this round are loads and text, not geometry.

## Out of scope (do not change the verdict)

- **O7.** BAL-03 merged at 19:49, seven minutes after this submission (19:42), and passed audit BAL-03.3. On merge, the doc, study header, report and `bolt_bal03_*.py` docstrings would still say "not merged, not audited". The 65 % sentence says "until BAL-03 is merged", and acceptance line 3 asks for BAL-03 "when merged". The labels were true when written. Since the task goes back anyway, the fix should relabel them and say whether BAL-03's figures now join the three-mass table as a second model, as acceptance line 3 asks.
- **O8.** Doc §3 table, Ø6 guide phase: it gives only the nose-down value (+79 / +81 / +114). For B250 and B400, `bolt_bal03_moment.txt` also has a nose-up 76 / 158 N·mm at 0.99 mm, the lift-off boundary. That does not change "largest", which comes from the snap.
- **O9.** BAL-03.3 observation 1, "near-brace artefacts in dry-fire stroke peaks", does not reach the B154 guide-phase peak at 114 mm: it is converged in the draw step (241 / 241 / 241 N).
