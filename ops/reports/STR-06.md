# STR-06 Real limb section: ripped strip in draw_force, baseline per section
Branch `task/STR-06`, 3 commits (px2-winder), 2026-12-01, WINDER.

## Result
`draw_force` (1.1.1) takes the limb second moment from `px2_twin.core.sections.limb_second_moment` for every mode and now runs `section_mode = "ripped_one_edge"` (25 mm stadium strip, one edge sawn to w). The frozen build per section, all `simulated`, E `assumed`, 20 × 5 mm limbs (`docs/strings/baseline.md` §9, `docs/strings/sections_metrics.json`):

| E 35 (E 30 / 40 in §9.2) | `scaled_25mm` (preset) | `ripped_one_edge` | `rectangular` |
|---|---|---|---|
| I one limb (mm⁴) | 191.21 | 197.63 (+3.4 %) | 208.33 (+9.0 %) |
| Peak hook, full draw, CAD Load kink (STR-01's "at the nut") | 517.0 N (443.2 / 590.9) | 534.4 N (458.0 / 610.7) | 563.3 N (482.8 / 643.8) |
| Stored energy above brace, full draw | 19.762 J | 20.426 J | 21.532 J |
| Latched, on the nut as built: force / shot energy | 490.6 N / 18.770 J | 507.1 N / 19.400 J | 534.6 N / 20.451 J |
| Rear stop, hooks outer face (latch seat) | 600.8 N | 621.0 N | 654.6 N |
| E where the rear stop (outer) reaches 600 N | 34.95 | 33.82 | 32.08 |
| Peak strain bending / + membrane, full draw | 1.0004 / 1.0096 % | 1.0004 / 1.0097 % | 1.0004 / 1.0100 % |

86 of 144 force rows are over 517 N or 600 N (24 / 27 / 35 per mode); all listed in §9.3. No limit was changed.

Found and acted on:
1. **Limbs wider than 22.5 mm cannot be run as a one-edge rip.** The schema has no stock-width field, so `ripped_one_edge` uses the 25 mm stock and raises above 22.5 mm. STR-02's best points (21 to 29.5 mm) need the 30 mm strip. §9.4 tabulates I from the 30 mm strip: same closed form up to 27.5 mm, strip integration for 27.5 to 30. Request CORE-1796104925 asks for `stock_width_mm`. `scaled_25mm` is 3.4 to 4.9 % under the real one-edge rip at every width, so STR-02's forces are low by that much if the limbs are ripped.
2. **The latched string x has moved** from −183.126 to −183.135 since STR-09 (TRIG-01 merged after it). The nut force goes up 0.09 N and the shot energy up 0.004 J at E 35. §8 and `positions_metrics.json` are not regenerated; §9 says so.
3. **The brace-tension checks now carry the label `simulated`** whatever E's provenance is. One test on the unmerged `task/CORE-03` branch pins the old label: `tests/test_calibration.py::test_measured_E_flips_provenance_on_affected_checks`. I did not edit it. It is parked as `STR-06-label` and request CORE-1796104919 says the same.

## Acceptance
| Line | Status | Number | Command |
|---|---|---|---|
| `_compute_I` for `ripped_one_edge` tested against the closed form and a numerical integration of the section | PASS | closed form to 1e-14. Strip integration (quad over the thickness, own width function) to 1e-9 for I and A, 6 (w, t) pairs. 197.6315 mm⁴ at 20×5, 337.8086 at 20×6. Out-of-range widths raise | `python -m pytest -q px2_twin/sims/draw_force/test_sections_ripped.py` |
| Peak force at the nut, stored energy, peak strain at E 30/35/40 for scaled_25mm, ripped_one_edge, rectangular, 20 mm, labelled simulated with E assumed | PASS | table above and §9.2: each (mode, E) solved, not scaled. "At the nut" is given on the CAD Load kink (STR-01's definition) and on the as-built nut (latched), plus the hooks (rear stop) | `python -m px2_twin.sims.string_opt.sections_baseline --workers 3` then `--tables` |
| Every case above 517 N or 600 N listed; no limit changed | PASS | 86 rows, §9.3. The 288-row limit table, strain rows included, is in the JSON. No check, limit or threshold edited (`git diff origin/main --stat`) | same |
| Existing modes bit-identical to STR-01 | PASS | 36 cases (6 presets × 3 old modes × preset width and 20 mm), 27 150 to 27 600 leaves each, compared by repr. Only the 2 labels differ in every case; nothing else does. `points` is bit-identical to STR-01, as already tested by STR-09 against `baseline_curve_E35.csv`, which this rerun regenerates byte for byte | `python -m px2_twin.sims.string_opt.bit_identity dump a.json` (old code) / `dump b.json` (new) / `compare a.json b.json`; log `docs/strings/bit_identity_STR-06.txt` |
| STR-01.1 O1, O3, O4, O5, O6, O8 in baseline.md | PASS | O1 §2 strain row (+0.0092 %, 1.0096 %). O3 §3 direction row (−158.9° +Y cam, +158.9° −Y). O4 §5 (19.76242 indep, 19.75800 handoff quadrature). O5 §6.2 (2.7 % + 2.2 %). O6 §3 reading (open question, STR-02's 0.351 cited as not audited). O8 header. `runtime_s` is out of the JSON and a rerun is byte-identical (`cmp` on both files) | `python -m px2_twin.sims.string_opt.baseline --handoff "<OneDrive PX2>/Handoff_2026-11-29" --out <tmp>` then `cmp` |
| SUP 03:00: I from core for every mode; docs/core/sections.md cited as merged; §6.1 form corrected; 30 mm strip sectioning stated; request to CORE if a field is needed | PASS | `_compute_I` = `limb_second_moment`. §6.1 now gives (w − t/2) and states that the earlier form gives 346.81 instead of 337.81 at 20×6. §9.4 covers the 30 mm strip. Request CORE-1796104925 | `python -m pytest -q tests/test_sections.py px2_twin/sims/draw_force` |
| SUP 06:55: brace checks labelled simulated whatever E; only the labels differ; the test that pins the label is not edited; CORE told which checks read which item | PASS on this branch. The CORE-03 test is parked | `validation_level="simulated"` on both checks; values, limits and status unchanged (bit-identity log). New test `test_brace_tension_checks_are_simulated_whatever_E_provenance`. Pinning test on `task/CORE-03` parked as `STR-06-label`. Map in request CORE-1796104919: only E is read; draw_strain reads none; the two brace checks and draw_work_energy read E | `python -m pytest -q px2_twin/sims/draw_force -k simulated` |

Tests: lane packages plus `tests/test_sections.py`, 53 passed (81 s). Full suite `python -m pytest -q`: 290 passed, 36 min 10 s on Winder (slow; other lanes running, see event).

## Assumptions
- E 35 GPa, range 30–40: `assumed` (fix #33).
- The section Gabriel will cut: `assumed`. §9 brackets it with three modes.
- Hook bearing y 8.1 to 10.0, judged on the outer face: `assumed` (STR-09, CAD-11 open).
- Latched and rear-stop string x: `simulated` (live latch_contact, as merged today).
- Stock strips 25 and 30 mm wide, 5 mm thick, stadium edges R 2.5: North Star §4 (Gabriel's stock). The edge radius = t/2 is `assumed`, not measured.

## Alternatives considered
None needed: no acceptance line fails. The section choice itself is the comparison in §9.2.

## What I did not do or check
- I did not regenerate §8 or `positions_metrics.json` for the latched x shift (TRIG-01); I only flagged it.
- I did not add a stock-width field (CORE's schema). Limbs wider than 22.5 mm with a one-edge rip are not run.
- I ran no separate step-halving per mode. Forces scale with I to 1e-6 (tested), so the STR-01/STR-09 convergence carries over. A section change does not touch any solver step.
- No measured edge radius of the strip, and no taper or edge break on the sawn edge.
- I did not check the CORE-03 calibration test against the merged code. It is not on main.

## For the next lane
- STR-03 / STR-02: run `section_mode="ripped_one_edge"` for limbs up to 22.5 mm. Above that, bracket with `rectangular` / `scaled_25mm` until CORE adds `stock_width_mm`. The worst row at E 40 for the frozen build is 761.2 N (rectangular, hooks outer, hx seat).
- BAL: shot energy on the nut at E 35 is 18.770 / 19.400 / 20.451 J by section, at latched x −183.135.
- CORE: CORE-1796104919 (check→item map; CORE-03 test conflict), CORE-1796104925 (stock width).
- Tools: `px2_twin.sims.string_opt.bit_identity` (dump/compare of the whole draw_force output across a code change) and `sections_baseline`.
