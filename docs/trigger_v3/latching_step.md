# Latching phase: the minimum push angle against the travel step (audit TRIG-01.1, O4)

TRIG-18, 2026-12-01, PC Winder. Report only: no check, tolerance or solver line is changed by this document.
Every number is `simulated` (2D latch twin, rigid parts, pin as a true circle on the nut's exported polygon,
`relax()` position solve). Frame B, mm, deg. Code: `main` after the merge of TRIG-01 (`7fdbe3a`); the latching
phase is not touched by TRIG-18.

`min_push_deg` is the smallest angle, over the latching travel, between the pin's push on the nut and the line to
the nut pivot (0 = pushing straight at the pivot, the nut wedges). The twin's check `latch_push_angle` wants it
above atan(mu) (8.53 deg at mu 0.15); rule R12 wants 12 deg. The check `latch_convergence` allows 0.2 deg between
the step and the half step.

## 1. Result

Travel step of the preset (0.05 mm), 1/2, 1/4, 1/8, on the ten geometries of the audit (nominal,
`pivot_nut[z]-0.048`, eight as-built instances of the reviewer's set), latching phase only:

| geometry | mu | min push deg at step, 1/2, 1/4, 1/8 (as reported) | at travel mm | step to 1/4 | step to 1/8 | steps counted (nut turned > 0.02 deg) | min over every step where the nut turned, deg | limit deg | captured |
|---|---|---|---|---|---|---|---|---|---|
| nominal | 0.15 | 26.153 / 26.146 / 25.979 / 25.896 | 3.3 / 3.3 / 3.287 / 3.281 | -0.173 | -0.257 | 112 / 224 / 447 / 893 | 26.153 / 26.146 / 25.979 / 25.896 | 8.53 | yes / yes / yes / yes |
| nominal | 0.05 | 26.153 / 26.146 / 25.979 / 25.896 | 3.3 / 3.3 / 3.287 / 3.281 | -0.173 | -0.257 | 112 / 224 / 447 / 893 | 26.153 / 26.146 / 25.979 / 25.896 | 2.86 | yes / yes / yes / yes |
| nominal | 0.3 | 26.153 / 26.146 / 25.979 / 25.896 | 3.3 / 3.3 / 3.287 / 3.281 | -0.173 | -0.257 | 112 / 224 / 447 / 893 | 26.153 / 26.146 / 25.979 / 25.896 | 16.70 | yes / yes / yes / yes |
| pivot_nut[z]-0.048 | 0.15 | 26.244 / 25.908 / 25.906 / 25.906 | 3.3 / 3.275 / 3.275 / 3.275 | -0.338 | -0.339 | 113 / 225 / 449 / 897 | 26.244 / 25.908 / 25.906 / 25.906 | 8.53 | yes / yes / yes / yes |
| mc777_55 | 0.15 | 26.619 / 26.290 / 26.125 / 26.042 | 3.35 / 3.325 / 3.312 / 3.306 | -0.495 | -0.577 | 113 / 225 / 449 / 898 | 26.619 / 26.290 / 26.125 / 26.042 | 8.53 | yes / yes / yes / yes |
| mc777_102 | 0.15 | 26.590 / 26.260 / 26.094 / 26.011 | 3.35 / 3.325 / 3.312 / 3.306 | -0.496 | -0.579 | 113 / 225 / 449 / 898 | 26.590 / 26.260 / 26.094 / 26.011 | 8.53 | yes / yes / yes / yes |
| mc777_163 | 0.15 | 26.392 / 26.058 / 26.057 / 25.974 | 3.35 / 3.325 / 3.325 / 3.319 | -0.335 | -0.418 | 113 / 225 / 450 / 900 | 26.392 / 26.058 / 26.057 / 25.974 | 8.53 | yes / yes / yes / yes |
| mc777_131 | 0.15 | 26.511 / 26.180 / 26.013 / 25.930 | 3.35 / 3.325 / 3.312 / 3.306 | -0.498 | -0.581 | 113 / 225 / 450 / 900 | 26.511 / 26.180 / 26.013 / 25.930 | 8.53 | yes / yes / yes / yes |
| mc777_131 | 0.05 | 26.511 / 26.180 / 26.013 / 25.930 | 3.35 / 3.325 / 3.312 / 3.306 | -0.498 | -0.581 | 113 / 225 / 450 / 900 | 26.511 / 26.180 / 26.013 / 25.930 | 2.86 | yes / yes / yes / yes |
| mc777_131 | 0.3 | 26.511 / 26.180 / 26.013 / 25.930 | 3.35 / 3.325 / 3.312 / 3.306 | -0.498 | -0.581 | 113 / 225 / 450 / 900 | 26.511 / 26.180 / 26.013 / 25.930 | 16.70 | yes / yes / yes / yes |
| mc777_95 | 0.15 | 26.337 / 26.003 / 26.001 / 22.361 | 3.3 / 3.275 / 3.275 / 3.269 | -0.336 | -3.977 | 112 / 224 / 447 / 894 | 26.337 / 26.003 / 26.001 / 22.361 | 8.53 | yes / yes / yes / yes |
| mc777_193 | 0.15 | 26.115 / 26.109 / 25.942 / 25.942 | 3.3 / 3.3 / 3.287 / 3.288 | -0.173 | -0.174 | 112 / 224 / 448 / 896 | 26.115 / 26.109 / 25.942 / 25.942 | 8.53 | yes / yes / yes / yes |
| mc777_16 | 0.15 | 26.300 / 25.965 / 25.963 / 25.963 | 3.3 / 3.275 / 3.275 / 3.275 | -0.337 | -0.338 | 112 / 224 / 448 / 895 | 26.300 / 25.965 / 25.963 / 25.963 | 8.53 | yes / yes / yes / yes |
| mc777_190 | 0.15 | 25.970 / 26.293 / 26.127 / 26.044 | 3.3 / 3.325 / 3.312 / 3.306 | +0.157 | +0.074 | 113 / 225 / 449 / 897 | 25.970 / 26.293 / 26.127 / 26.044 | 8.53 | yes / yes / yes / yes |

- It moves in all ten, by 0.16 to 0.50 deg between the step and the quarter step (the audit gives 0.17 to 0.50; reproduced:
  mc777_131 26.511 / 26.180 / 26.013), and it has not settled at 1/8: step to 1/8 is 0.07 to 0.58 deg in nine, and
  **3.98 deg in mc777_95** (26.337 → 22.361, one sample, see cause 3).
- Between the step and the half step, which is what `latch_convergence` compares, 8 of the 10 exceed its 0.2 deg
  (0.32 to 0.34 deg), as the audit found; nominal and mc777_193 are within (0.006 deg).
- Friction does not enter: nominal and mc777_131 give the same four numbers at mu 0.05, 0.15 and 0.30.
- The smallest value seen anywhere is 22.36 deg, 10.4 deg above R12's 12 deg and 13.8 above the check's limit at
  mu 0.15. Nothing here changes a pass or a fail of the push-angle rule. What fails is the convergence rule (R14)
  on this quantity, and the number itself is not known to better than about ±1.7 deg (cause 1).

Even finer, nominal only (the three friction values give identical rows):

| geometry | mu | min push deg at 1/16, 1/32, 1/64 step (as reported) | at travel mm | 1/16 to 1/64 | 1/16 to 1/64 | steps counted (nut turned > 0.02 deg) | min over every step where the nut turned, deg | limit deg | captured |
|---|---|---|---|---|---|---|---|---|---|
| nominal | 0.15 | 25.937 / 25.896 / 25.885 | 3.284 / 3.281 / 3.28 | -0.052 | -0.052 | 894 / 1069 / 1122 | 25.937 / 25.896 / 25.885 | 8.53 | yes / yes / yes |
| nominal | 0.05 | 25.937 / 25.896 / 25.885 | 3.284 / 3.281 / 3.28 | -0.052 | -0.052 | 894 / 1069 / 1122 | 25.937 / 25.896 / 25.885 | 2.86 | yes / yes / yes |
| nominal | 0.3 | 25.937 / 25.896 / 25.885 | 3.284 / 3.281 / 3.28 | -0.052 | -0.052 | 894 / 1069 / 1122 | 25.937 / 25.896 / 25.885 | 16.70 | yes / yes / yes |

25.896 / 25.937 / 25.896 / 25.885 deg at 1/8, 1/16, 1/32, 1/64: it does not converge monotonically either.

Commands (about 35 min of CPU in all; the driver replaces the engine call of `gate3_tolerance.run_case` by the
first half of `auto_test`, and wraps `relax()` to record one sample per travel step):

    python docs/trigger_v3/latching_step_study.py audit_out/trig18/latching.json 2
    python docs/trigger_v3/latching_step_study.py audit_out/trig18/latching_fine.json 2 nominal 16,32,64
    python docs/trigger_v3/latching_step_study.py table audit_out/trig18/latching.json

## 2. Cause

The latching phase still goes through `relax()`: the carriage is moved by one travel step, the pins are allowed to
overlap the nut, and the loop turns the nut back out of the overlap. The push angle is read during that loop. Four
separate things then make the minimum depend on the step. Numbers from the recorded samples (`approach` phase):

1. **The curve is a sawtooth, and it is sampled at multiples of the step.** The pin is a true circle but the nut
   is the exported polygon, so the contact normal is constant along a facet and jumps at each vertex. Around the
   minimum (travel 3.27 to 3.35 mm) the push angle falls at 13.3 deg per mm of travel in all ten geometries, then
   jumps up by 3.2 to 3.3 deg within one 1/8 step (nominal: 25.90 at 3.2750, 29.19 at 3.2687). The minimum is the
   bottom of a tooth, so a sampled minimum is too high by up to 13.3 deg/mm × step: 0.67 deg at 0.05 mm, 0.33 at
   the half step, 0.08 at 1/8. That is the size and the sign of what the table shows (always lower as the step
   shrinks, except where the tooth is hit at a different phase: mc777_190). The tooth itself, 3.3 deg high, is
   the facet angle of the export: the true arc gives a value somewhere inside it. So the number carries about
   ±1.7 deg from faceting, more than the step dependence.
2. **The angle is read from a pose that still overlaps.** `nut_vs_kin()` records the push angle before it turns
   the nut out of the pin, and the overlap at that moment is proportional to the travel step. At the same travel
   the step and the 1/8 step give push angles more than 0.2 deg apart at 29 of 112 positions (nominal; 31 of 113
   for mc777_131), typically 0.5 deg at travel 0.05 to 0.8 mm, and at 23 of those 29 the nut angle of the two runs
   agrees within 0.01 deg. Same pose, different reading.
3. **One-sample dips at a vertex.** mc777_95 at 1/8 step: 26.00 at 3.2750, **22.36 at 3.2687**, 29.39 at 3.2625.
   The value is outside the two facet values on either side: it is read while the pin overlaps the nut across a
   vertex. It is the latching-side twin of the one-point force spikes TRIG-01 removed from the pull. No other
   step level hits it; a finer step can hit one anywhere.
4. **The pose depends on the path.** `relax()` leaves up to its tolerance of overlap (0.004 mm) and stops on
   iteration limits. At the same travel the nut angle differs by 0.04 to 0.09 deg between the step and the 1/8
   step (second table), and the latched nut angle by up to 0.011 deg; where the difference straddles a vertex the
   push angle at the same travel differs by 6 to 7.5 deg.

| geometry | mu | nut angle at the same travel, largest difference between step and 1/8 step, deg (at mm, phase) | push angle at the same travel, largest difference, deg (at mm, phase) | latched nut angle at step, 1/2, 1/4, 1/8 |
|---|---|---|---|---|
| nominal | 0.15 | 0.0893 (3.1, approach) | 7.465 (3.1, approach) | 0.0568 / 0.0508 / 0.0579 / 0.0557 |
| nominal | 0.05 | 0.0893 (3.1, approach) | 7.465 (3.1, approach) | 0.0568 / 0.0508 / 0.0579 / 0.0557 |
| nominal | 0.3 | 0.0893 (3.1, approach) | 7.465 (3.1, approach) | 0.0568 / 0.0508 / 0.0579 / 0.0557 |
| pivot_nut[z]-0.048 | 0.15 | 0.0800 (0.05, approach) | 7.143 (2.95, approach) | 0.5015 / 0.4953 / 0.5053 / 0.4978 |
| mc777_55 | 0.15 | 0.0414 (0.85, approach) | 6.112 (5.05, approach) | 0.7980 / 0.7904 / 0.7993 / 0.7909 |
| mc777_102 | 0.15 | 0.0471 (0.85, approach) | 6.073 (5.05, approach) | 0.6219 / 0.6238 / 0.6138 / 0.6243 |
| mc777_163 | 0.15 | 0.0614 (0.15, approach) | 5.896 (5.05, approach) | 0.9389 / 0.9441 / 0.9341 / 0.9348 |
| mc777_131 | 0.15 | 0.0504 (3.15, approach) | 6.798 (2.8, approach) | 0.6473 / 0.6492 / 0.6535 / 0.6585 |
| mc777_131 | 0.05 | 0.0504 (3.15, approach) | 6.798 (2.8, approach) | 0.6473 / 0.6492 / 0.6535 / 0.6585 |
| mc777_131 | 0.3 | 0.0504 (3.15, approach) | 6.798 (2.8, approach) | 0.6473 / 0.6492 / 0.6535 / 0.6585 |
| mc777_95 | 0.15 | 0.0573 (0.05, approach) | 7.156 (2.95, approach) | 0.6112 / 0.6131 / 0.6097 / 0.6142 |
| mc777_193 | 0.15 | 0.0564 (3.25, approach) | 7.137 (2.95, approach) | 0.6441 / 0.6456 / 0.6430 / 0.6464 |
| mc777_16 | 0.15 | 0.0734 (0.05, approach) | 7.150 (2.95, approach) | 0.9632 / 0.9644 / 0.9688 / 0.9734 |
| mc777_190 | 0.15 | 0.0472 (3.15, approach) | 6.964 (2.8, approach) | -0.3428 / -0.3330 / -0.3318 / -0.3363 |

Also in the code: the twin counts a sample only when the nut turned more than 0.02 deg during that travel step
(`relax()`, the line that updates `minPush`). A threshold per step is a step-dependent definition. Down to 1/8
step it drops nothing (112 / 224 / 447 / 893 samples counted in nominal: the count doubles with the samples).
From 1/16 on it does: 894 / 1069 / 1122 counted at 1/16, 1/32, 1/64, out of about 1790 / 3580 / 7150, because the
nut then turns less than 0.02 deg in most steps and only its larger jumps are counted. In nominal the reported
minimum is still the minimum over every sample where the nut turned at all (last-but-two column), so the gate
is not a cause of the numbers above; it is a latent defect that would hide a minimum at a fine enough step.

## 3. Proposal: make it step-independent, as the break now is

Not done here. Items 1 to 4 change how a number is computed, not what the rule says. Item 5 replaces a threshold
written in the solver and item 6 touches what a check compares: those two are questions for the supervisor or
Gabriel, to be parked with these numbers before any edit.

1. **Pose from contact, not from the path.** At a travel position, the nut angle is the one at which the driving
   pin first touches the nut, found by the same search as the pull (`_first_contact`, bisected to machine
   precision), with the sear and trigger at their own touching or spring-rest positions. The pose then depends on
   the travel only. Removes cause 4.
2. **Read the push angle at the touching pose**, zero overlap, from the contact point and normal of that pose.
   Removes cause 2.
3. **Exact pin-on-nut contact.** The pin is already a circle; give the nut flanks the pins ride on as true lines
   and arcs from the generator (`trigger_v3.contact_features`, a `pin_nut` chain next to `sear_trigger`), with the
   same fit check and the same polygon guard and fallback counter as `_ExactST`. The push angle becomes a
   continuous function of travel. Removes causes 1 (the tooth) and 3. For the old presets, which have no
   generator features, the polygon stays and the output says so, as `st_contact_model` does for the pull.
4. **Minimum on a fixed lattice.** Evaluate on a travel lattice nested in every output grid (0.05 / 2^n mm), then
   refine the bracket around the smallest value on a 2^-12 mm lattice by integer bisection or golden section.
   The travel step then only sets where frames are written. Removes the sampling part of cause 1.
5. **Replace the 0.02 deg-per-step gate** by a condition with no step in it: the pin is in contact and is the
   body driving the nut (the nut's touching angle changes with travel, |d nut / d travel| above a stated value
   in deg per mm). Needs a decision: it is a definition inside a check's input.
6. **Acceptance for that task:** `min_push_deg` and its travel identical at step, 1/2, 1/4, 1/8 on these ten
   geometries and at lattice 2^-6, 2^-8, 2^-10; `latch_convergence` then passes on this row without its 0.2 deg
   being touched, and `frozen_cad_nut_z16` either passes or fails for a reason that is in the geometry.
   Tests: a circle on a straight flank and on an arc with known push angles; a mutation that puts the overlap
   reading back must fail.

Cost: the latching phase is about 2 × 160 travel steps at 20 `relax()` iterations each today (about 16 s of a
27 s run of the frozen preset on this PC). A touching-pose solve per lattice point costs about what one pull
pose costs after TRIG-18 (about 5 ms), so the latching phase would not get slower. Where it belongs: after
TRIG-11 (exact nut-sear contact), which builds the same feature chain on the nut.

Until then: `frozen_cad_nut_z16` keeps its `latch_convergence` FAIL on this row (26.15 against 25.81 in the full
run), and any quoted minimum push angle should be read as "about 26 deg, −4 / +3".

## 4. Not checked

- Only the `approach` phase produces push samples in these runs (the `pull_away` phase has none with a push
  angle); the stow and closer-bushing contacts of the old presets were not studied.
- The ten geometries are all the v3 candidate family. The old presets were not run at four step levels.
- The ±1.7 deg from faceting is half the tooth height, not a comparison with a true-arc solve, which does not
  exist yet.
- 600 N: the latching phase has no load in this model; not applicable.
