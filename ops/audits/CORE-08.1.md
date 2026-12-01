# Audit CORE-08 #1 — PASS
Branch `task/CORE-08`, commit fbad5bc (base 535388b), 2026-12-01, auditor AUD-W on WINDER.

## What it has to do (A.1, my words)
The limbs are pultruded strips that bend through their 5 mm thickness. The stock is a 25 × 5 stadium (20 mm flat + two R2.5 ends). If Gabriel rips it to 20 mm by sawing one edge only, what is left is a full-thickness flat with one sawn square edge and one original half-round edge. The twin needs the second moment of that section about the mid-thickness axis, because limb stiffness, hence force at the nut, scales with it (611 N against the 600 N overload at E 40 hangs on this number). This task only adds the name to the schema and supplies the formula in core; it must not change any existing result and must not touch draw_force.

## Assumptions: mine vs the builder's
| Item | Mine, from primary sources | Builder | Difference |
|---|---|---|---|
| Stock section | `HANDOFF.md` line 103: "stadium 25 × 5 (20 mm flat + R2.5 ends), A 119.6 mm², I 239.0 mm⁴"; snapshot `2026-11-29_baseline.json` limb 25.0 × 5.0 | same, labelled `assumed` (edge profile of the real strip not measured) | none |
| Bending axis | along the width, at mid-thickness; the section stays symmetric about it after a one-edge rip | same | none |
| Section after rip to w | rectangle (w − r) × t plus half disc radius r = t/2, diameter across the thickness | same | none |
| I | (w − t/2)t³/12 + πr⁴/8 = (w − t/2)t³/12 + πt⁴/128; 17.5·125/12 + π·625/128 = 182.292 + 15.340 = 197.631 mm⁴ at 20 × 5 (derived before opening the diff) | same | none |
| Valid range | r ≤ w ≤ 25 − r (beyond 22.5 the cut enters the far round end) | same; raises outside | none |
| Units | mm, mm⁴; no frame involved | same | none |
| STR's form | (w − 2.5)t³/12 + πt⁴/128: equal at t 5, describes a (w − 2.5 + t/2) wide section otherwise | same, stated in code, doc and report | none |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| | None. | | |

## Checked and fine
All numbers below are `simulated` (closed-form or numerical geometry); the stock profile is `assumed` from the CAD/handoff, not measured.

- **Formula, by a method the builder did not use.** I = ∫y²·chord(y)dy with the chord taken from a 25 mm stock stadium cut at 25/2 − w (scipy `quad`), 24 (w, t) pairs, t 4, 5, 6 and w from t/2 to 25 − t/2: worst relative difference to `ripped_one_edge_I` 1.7e-15. 20 × 5: 197.631475 mm⁴. `PYTHONPATH=. python C:\PX2work\run\AUD-W.scratch\indep.py`
- **Range guard is right and needed.** True I of the 25 mm stock cut at w 23 / 24 / 25: 228.78 / 236.65 / 239.01 mm⁴; the closed form extrapolated would give 228.88 / 239.30 / 249.72. The function raises above 22.5 (t 5) and below t/2. Same script.
- **Doc and report tables.** scaled 191.21 / 330.41, stadium 186.93 / 315.62, ripped 197.63 / 337.81, rectangular 208.33 / 360.00, STR form at t 6 346.81, ratio 197.63/191.21 = 1.0336. All reproduced (same script, and by hand).
- **Tests bite.** In a scratch copy, four mutations of `sections.py` (π/64 instead of π/128: 10 failed; w − 2.5 instead of w − t/2: 4 failed; w − t: 10 failed; upper range guard removed: 1 failed) and removing the mode from the schema Literal (1 failed). Unmutated: `python -m pytest tests/test_sections.py` 16 passed.
- **Bit-identical presets.** `git archive` of 535388b and of fbad5bc into scratch, builder's script run on each: all five presets hash-identical, output files byte-identical (`cmp`). frozen_2026_11_29 88186bfc…8f5f, cad_baseline 264dfe10…0f2a, frozen_cad_nut_z16 42b46c08…c4ee7, as the report says. The engine cache is in-memory per `TwinEngine()` instance, so the equality is not a cache artefact. `cd <copy>; PYTHONPATH=. python <head>/docs/core/check_presets_bit_identical.py out.json` (75 s per copy).
- **Scope.** `git diff --stat 535388b HEAD`: 6 files, all under `px2_twin/core/`, `docs/core/`, `tests/`, `ops/reports/` (CORE-owned). Nothing under `data/`, `px2_twin/sims/`. No existing test, threshold, check or tolerance touched (F): `git diff --stat 535388b HEAD -- data px2_twin/sims tests ':!tests/test_sections.py'` is empty. Default stays `scaled_25mm`.
- **Selecting the mode today fails loudly, not silently.** `TwinEngine().run` with `section_mode='ripped_one_edge'` raises `ValueError: Unknown limb section_mode` from draw_force; `POST /api/run` with that override returns 400 with the same text. No wrong number can come out before STR-06. The builder disclosed it.
- **Third direction (G).** The rip makes the section asymmetric across the width: centroid 9.74 mm from the sawn edge at 20 × 5, 0.26 mm off the width midline (my arithmetic). It stays symmetric about the bending axis (product of inertia 0, extreme fibre t/2), so the strain formula in draw_force keeps its form, as the builder says.
- **Full suite.** `python -m pytest -p no:cacheprovider` at fbad5bc: 146 passed in 5 min 25 s.
- **Commit identity.** Both commits author and committer px2-winder@users.noreply.github.com.
- **Provenance (H).** Values labelled `simulated`, stock profile `assumed`; "validated" not used.

## Not checked, and why
- **The real strip's edge profile.** Nobody has measured it. If the edge were square instead of R2.5, I at 20 × 5 would be 208.33 instead of 197.63 (+5.4 %), which is the rectangular mode; the truth lies between the two.
- **draw_force with the new mode** (force, energy, strain at the nut): not possible until STR-06; the mode raises there by design of the task.
- **D (convergence), E (part sanity):** no solver and no physical part in this task.
- **The web UI:** not opened. The API schema now lists the mode (checked through `/api/schema`); whether the browser front end builds its dropdown from that enum I did not look at.
- **The STR text on `task/STR-01`** (`docs/strings/baseline.md` §6.1): read in this clone's copy and in the request `CORE-1796070253`, not on that branch's tip.

## Out of scope (does not change the verdict)
1. **STR-06 must use t/2, not 2.5.** STR's request and baseline text carry (w − 2.5); STR-06's acceptance says only "tested against the closed form". At t 6 (stock that exists) the two differ by 2.7 % (346.81 against 337.81 mm⁴ at w 20). The builder says this in the report but filed no request; I filed one to STR.
2. **30 mm stock.** North Star lists 25 and 30 mm strips. `limb_second_moment` has no stock-width argument, so a 30 mm strip ripped on one edge to more than 22.5 mm raises with a message about 25 mm stock. The task's acceptance names the 25 mm strip only; the builder noted it. Needs a schema field if a 30 mm build is ever studied.
3. **Area.** `sections.py` gives I only. The one-edge-ripped area at 20 × 5 is 97.32 mm² against the 95.7 mm² ballistics uses (+1.7 %, inside the 94.6 to 100 band audit BAL-01.1 already lists). A matching area function would keep mass and stiffness on the same section once G-03 is answered.
4. `limb_second_moment(20, -5, 'ripped_one_edge')` returns −219.0 and NaN passes through; the three older modes and the schema are equally unguarded, so this is not new.
