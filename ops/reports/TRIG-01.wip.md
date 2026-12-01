# TRIG-01 work in progress (session of 2026-12-01, after the supervisor's 00:30 direction). NOT submitted yet.

## State
- Done and committed: exact sear-trigger contact in the pull statics (supervisor's candidate c, that one contact only).
  `trigger_v3.contact_features(params)` gives the tail dowel as a circle and the blade as face line + release-edge-break
  arc + spine line; `sim._ExactST` gives gap, point and normal; `_sear_on_trigger` solves the touching pose on the exact
  gap; `_finger_torque` and `_eval_trigger_forces` read point and normal from it. Polygon fallback per pose when another
  feature overlaps by more than 0.003 mm at the exact pose (counted: `st_fallback_poses`, output field
  `st_contact_model`). No check, threshold or window touched.
- The one-point spike is gone: nominal mu 0.30, 3.50-3.52 deg at 2^-10 deg spacing, largest step in F < 0.2 N (test).
- Nominal with the exact contact (`simulated`): break 3.3762 / 3.7571 / 4.3066 deg at mu 0.05 / 0.15 / 0.30; R3 0.881 mm;
  R4 0.377 / 0.320 / 0.238 mm; hold -4.50 deg; pull (legacy evaluator) 18.36 / 27.51 / 37.28 N. Same at step, 1/2, 1/4 and
  at hold lattice 2^-6, 2^-8, 2^-10 (partial run audit_out/trig01/s4).
- Runs going at the time of writing: `audit_out/trig01/s5/conv_step.*` and `conv_lattice.*` (72 runs each, about 25 min
  at 5 procs each), full pytest (`s5/pytest.log`).

## Next
1. When s5 finishes: `python docs/trigger_v3/convergence_tables.py step=audit_out/trig01/s5/conv_step.json
   lattice=audit_out/trig01/s5/conv_lattice.json fails=audit_out/trig01/s5/conv_step.json`, paste into
   docs/trigger_v3/convergence.md (placeholders STEP_TABLE etc. still in the draft), remove the DRAFT banner.
2. Rerun `facet_study.py` (nominal, k 1,2,4) to show the break no longer moves with the export's facets, and
   `convergence_study.py ... internal` for audit section D.
3. Write ops/reports/TRIG-01.md, pytest green, submit.

## Known and not fixed here (TRIG-11 by the supervisor's direction)
- Nut-sear contact is still faceted: the contact point jumps from dowel vertex to vertex (N_ns 793 -> 778 N at
  4.75 deg nominal, a +0.8 N step in the finger force). If such a step falls within one lattice step of the break, the
  break can depend on the lattice by up to about 0.035 deg. Not seen in the cases run so far.
- R3/R4 still measure to facet vertices (check definition, untouched).
- Scratch scripts: C:\PX2work\run\TRIG.scratch\{trace.py, cmp_pose.py, fit.py, rows.py}.
