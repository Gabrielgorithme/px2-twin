# Trigger v3: solver convergence (TRIG-01, rule R14, review B4)

> **DRAFT (2026-12-01).** Not final: the hold test still reads one-point force spikes at facet transitions as a break (see `ops/reports/TRIG-01.wip.md`). Sections 2, 3 and 5 will change.

2026-11-30, TRIG lane, PC Winder. Every number here is `simulated` (2D latch twin, rigid parts, Coulomb friction,
quasi-static). Frame B, mm, N, deg. Loads 517 N at the nut. Preset `trigger_v3_candidate`; the as-built instances are
the reviewer's (`<onedrive_px2>/DigitalTwin/audit_out/review_runs/{r14,mc,corners}.jsonl`, copied to
`audit_out/review_runs/`).

## 1. What changed in the solver

The old trigger pull moved the trigger in steps and let `relax()` push the sear out whenever the sear–trigger overlap
exceeded 0.004 mm, with no friction at that contact. The sear advanced in jerks and broke wherever the jitter let it
slip, even with the contact still on the flat (review B4: nominal μ 0.15 3.375° → 2.656° as the step shrank).

Now (`px2_twin/sims/latch_contact/sim.py`, `_LatchSim._static_pull` and helpers):
- Each trigger angle gets its own pose: sear rotated until it touches the trigger, nut until it touches the sear,
  string until it touches the nut. No overlap, no path dependence.
- Hold test (`_finger_torque`): the release is a 1-DOF motion (trigger forward; sear and nut follow the contact
  constraints, derivatives by finite difference). The moment balances, with Coulomb friction opposing the actual
  slip at both contacts, give N_ns, N_st and the finger torque. A finger torque below zero = the trigger runs away =
  break. Loss of contact = break.
- The hold is tested on a fixed lattice of 2^-8° (0.0039°), nested in the output grid. The break is bisected on a
  fixed 2^-12° lattice. Step, half and quarter step therefore test the same angles.
- The latched pose comes from the same contact solve (the old `relax()` left up to 0.004 mm of step-dependent
  overlap).
- The peak pull (R8) is sampled on the hold lattice, not only on the output grid.
- Unchanged: every check, threshold and window, the generator and the spec, and the legacy pull-force evaluator
  `_eval_trigger_forces`, which still produces the reported pull and N values.

Tests (`px2_twin/sims/latch_contact/test_trig01.py`): step independence at μ 0.05 / 0.30 (preset vs quarter step);
μ = 0 finger torque equals the virtual work of string + springs (within 3 % / 2 N·mm); energy balance with friction
at μ 0.15 / 0.30 (finger work = load work + μ·N·|slip| at both contacts, within 0.5 %; normal approach rate < 0.01);
break monotone in μ; the B4 pose (2.656° at μ 0.15) is held.

## 2. R14: solver step (the acceptance)

`python docs/trigger_v3/convergence_study.py audit_out/trig01/s3/conv_step.json 6 step`. Cases: nominal plus the 7
as-built instances of the reviewer's worst 20 (`r14.jsonl`), each at μ 0.05, 0.15, 0.30, so the worst 20 (case, μ)
are covered and 4 more. Steps: 0.05 mm / 0.125° (preset), 0.025 / 0.0625, 0.0125 / 0.03125.

STEP_TABLE

## 3. Audit section D: every internal increment halved twice

`python docs/trigger_v3/convergence_study.py audit_out/trig01/s3/conv_internal.json 6 internal`. Preset steps;
HOLD_SCAN, PULL_SCAN, PULL_DIFF, PULL_PROBE, PULL_ANGLE_TOL and BREAK_LATTICE divided together by 1, 2, 4.

INTERNAL_TABLE

History: with the first hold lattice (2^-6°) this study found mc777_193 at μ 0.30 breaking at 4.546° at ×1 and at
4.159° at ×1/2 and ×1/4 (R4 0.229 → 0.290). The 2^-6 scan stepped over a run-away window narrower than 0.0156°;
the first angle that is not held is the physical break, so the lattice is now 2^-8°. The same run showed the peak
pull of mc777_102 rising by 2.0–3.6 N at quarter step (sampled on the output grid only); fixed as above. Both
results are in `audit_out/trig01/s2/` (git-ignored).

## 4. Geometry discretisation: NOT converged (open, filed as SUP-1796078470)

At pre-break the sear's Ø2 tail dowel rolls over the trigger blade spine's R0.1 edge break (contact render
`python -m tools.latch_audit --preset trigger_v3_candidate --tool-r 1.0`, frame `pre_break`; same zone as review B2).
The generator exports arcs as facets (QS = 24 quad segments, then simplify to 0.003 mm), so the contact normal turns
in jumps of 5–7° (nominal trace: 18.4° → 22.8° at 3.0°, 29.7° at 3.44°, 35.7° at 3.94°, 41.3° at 4.125°), and the
break lands on a jump at every μ. Refining the export (QS × k, simplify / k, everything else unchanged):
`python docs/trigger_v3/facet_study.py audit_out/trig01/s2/facet_nominal.json 4 nominal 1,2,4,8` (and `16`).

FACET_TABLE

Reading: the released spec (k = 1) is off by about +0.2° (μ 0.15) and −0.17° (μ 0.30) in break, +0.05 mm in R3 and
up to +0.05 mm in R4 against k = 8–16, which agree within 0.04° and 0.006 mm. R4 at μ 0.30 is below 0.3 at every
k. Since R3/R4 use a windowed-turning corner measure on the vertices (CORNER_TURN_DEG 30° over 0.25 mm), their value
depends on where facet vertices fall. This is a property of the geometry export and of a check definition, not of
the solver step, and it is now the largest numerical uncertainty in the trigger numbers: about ±0.2° on the break and
±0.05 mm on R3/R4. Fix options for the follow-up task:
(a) export the spec at k ≥ 8 (new spec file; the released spec stays frozen), simplest, about +60 % run time;
(b) analytic contact for the round features (dowels and edge breaks as true circles), exact, more code;
(c) a corner measure from the generator's feature list instead of vertex turning: changes a check definition, so it
needs a park and Gabriel's or the supervisor's decision.

## 5. What the converged solver says about the rules (nominal, preset spec, k = 1)

| μ | break (R7: 2–4°, ≥ 1.5) | R3 (0.8–1.0) | R4 (≥ 0.3) | hold (R6) | pull, legacy (R8) |
|---|---|---|---|---|---|
| 0.05 | 3.406 | 0.940 | 0.405 | −4.68 | 18.6 |
| 0.15 | 3.923 | 0.940 | 0.322 | −4.68 | 27.7 |
| 0.30 | **4.124 FAIL** | 0.940 | **0.292 FAIL** | −4.68 | 37.4 |

Against the old solver at the preset step (review: 2.375 / 3.375 / 3.875°) the break is 0.25–1.0° later: friction at
the sear–trigger contact now resists the run-away. Dry (μ 0.30), R7 and R4 fail at nominal; worst instance
mc777_193 breaks at 4.159° at μ 0.30. At μ ≤ 0.15 R7 and R4 pass at nominal and in all 7 instances except
mc777_95 at μ 0.15 (4.078°, R7 FAIL) and mc777_163 at μ 0.15 (4.019°, R7 FAIL). These are design results for TRIG-06
and TRIG-07, not convergence results.

## 6. Pull models disagree (for TRIG-04, filed as SUP-1796079103)

`python docs/trigger_v3/pull_models.py 0,1,2,3`: finger force at r 38 mm, nominal, 517 N.

| μ | 0° statics / legacy | 1° | 2° | 3° |
|---|---|---|---|---|
| 0.05 | 19.83 / 18.63 | 17.75 / 16.72 | 15.66 / 14.79 | 4.43 / 4.50 |
| 0.15 | 34.07 / 27.71 | 31.80 / 25.97 | 29.52 / 24.21 | 14.56 / 14.63 |
| 0.30 | 58.72 / 37.36 | 56.06 / 35.91 | 53.39 / 34.40 | 25.75 / 25.80 |

Up to 2.9° the sear is driven deeper into the nut (dsear/dtrig +0.14 … +0.05) and the string is lifted
(dnut/dtrig −0.083 … −0.031): the self-closing hold at work. The legacy evaluator fixes the friction directions as if
the sear were already releasing, so friction helps the finger. From 3° on, the sear opens and the two models agree
within 0.07 N. If the statics are right (they pass the virtual-work and energy tests), R8 fails at 517 N:
58.7 N > 45 N dry, 34.1 N > 30 N at μ 0.15. TRIG-01 did not switch the reported pull to the new model.
