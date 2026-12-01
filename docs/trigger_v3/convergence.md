# Trigger v3: solver convergence (TRIG-01, rule R14, review B4)

2026-12-01, TRIG lane, PC Winder. Every number here is `simulated` (2D latch twin, rigid parts, Coulomb friction,
quasi-static). Frame B, mm, N, deg. Load 517 N at the nut. Preset `trigger_v3_candidate`; the as-built instances are
the reviewer's (`<onedrive_px2>/DigitalTwin/audit_out/review_runs/{r14,mc,corners}.jsonl`, copied to
`audit_out/review_runs/`). No check, threshold, window or tolerance band was changed.

## 1. What changed in the solver

**Pull statics (first sessions).** The old trigger pull moved the trigger in steps and let `relax()` push the sear out
whenever the sear–trigger overlap exceeded 0.004 mm, with no friction at that contact. The sear advanced in jerks and
broke wherever the jitter let it slip (review B4: nominal μ 0.15 3.375° → 2.656° as the step shrank). Now
(`px2_twin/sims/latch_contact/sim.py`, `_LatchSim._static_pull` and helpers):
- Each trigger angle gets its own pose: sear rotated until it touches the trigger, nut until it touches the sear,
  string until it touches the nut. No overlap, no path dependence.
- Hold test (`_finger_torque`): the release is a 1-DOF motion (trigger forward; sear and nut follow the contact
  constraints). The moment balances, with Coulomb friction opposing the actual slip at both contacts, give N_ns, N_st
  and the finger torque. Finger torque below zero = the trigger runs away = break. Loss of contact = break.
- The hold is tested on a fixed lattice of 2^-6° (0.0156°) nested in the output grid; the break is bisected on a
  fixed 2^-12° lattice (0.00024°). Step, half and quarter step test the same angles. (The lattice was 2^-8° for
  one session, to catch the facet spikes below; with the exact contact 2^-6, 2^-8 and 2^-10 agree, section 3, and
  2^-6 keeps the frozen-baseline tests, which have no exact features, at a workable run time.)
- The latched pose comes from the same contact solve. The peak pull (R8) is sampled on the hold lattice.
- The last held pose (the pre-break pose) is kept as the last `trigger_pull` frame; the output grid alone stopped up
  to one step before the break. The pull curve is unchanged.

**Exact sear–trigger contact (this session, supervisor direction of 2026-12-01 00:30).** The exported outlines turn
arcs into facets (24 segments per quarter, then simplified to 0.003 mm). The tail dowel is then a polygon with a
vertex every 3.75–7.5°, the blade's R0.1 release-edge break has four facets, and the contact normal read from them
jumped by 5–7° from facet to facet, with one-point spikes at vertex-on-vertex transitions (nominal, μ 0.30:
finger force 15.17 / −13.82 / +26.11 / 14.52 N at 3.51074 … 3.51367°). The hold test read the spike as a run-away, so
the break depended on whether the lattice hit it (3.51° at 2^-8, 4.12° at 2^-6).

For that one contact the solver now uses the true features, taken from the generator
(`trigger_v3.contact_features(parameters)`, the same expressions the outlines are built from):
- sear tail dowel: a circle (centre and radius, as-built seat deviation included);
- trigger blade: ground face (line), release-edge break (arc, `edge_break_mm`), spine (line), with the as-built
  face deviation.

`sim._ExactST` gives the gap, the contact point and the normal in closed form. The touching pose is solved on that gap
to machine precision; the hold test and the force evaluator read point and normal from it. Safeguards:
- Features are used only if they lie on the spec's own outlines within 0.005 mm (`_resolve_st_exact`), feature by
  feature. With the trigger body milled oversize the 7075 stands up to 0.02 mm proud of the spine; the spine is then
  dropped and the chain ends at the end of the edge break.
- At every pose, if the faceted outlines (which are inscribed in the true features) overlap by more than 0.003 mm at
  the exact touching pose, another feature touches first: that pose uses the polygon contact and is counted
  (`st_fallback_poses`; output field `st_contact_model` = exact / mixed / polygon). Same if the dowel leaves the
  modelled chain. **In every run of this document the count is 0.**
- Specs without generator features (e.g. `cad_baseline`) keep the polygon contact.

Not changed: every check and threshold, the generator's outlines and the spec file, the nut–sear contact (still
faceted, task TRIG-11), the latching and firing phases (`relax()`), and the structure of the legacy force evaluator
`_eval_trigger_forces` that produces the reported pull and N values (it now reads the sear–trigger point and normal
from the exact contact).

Effect on the geometry read by the checks (nominal): the exact touching pose differs from the faceted one by up to
0.019° of sear angle (0.002 mm, the chord sag of the simplified dowel); the contact point at latch moves 0.058 mm
(the faceted contact sat on a dowel vertex 3.3° off the true tangent point), so R3 reads 0.881 mm instead of 0.940
and the hold angle −4.50° instead of −4.68°. On the edge break the exact normal differs from the faceted one by up
to ±3.5°.

Tests (`px2_twin/sims/latch_contact/test_trig01.py`): closed-form answers of `_ExactST` (line, arc, tangent point,
rotated frame); features on the outlines and exact pose within the chord sag of the faceted pose; no force step above
0.2 N across 3.50–3.52° at μ 0.30 (the old spike); break equal at hold lattice 2^-6 and 2^-8; oversize trigger body;
spec without features; and from the first sessions: step independence, μ = 0 virtual work, energy balance with
friction, break monotone in μ, the B4 pose held.

## 2. R14: solver step (the acceptance)

`python docs/trigger_v3/convergence_study.py audit_out/trig01/s5/conv_step.json 5 step`. Cases: nominal plus the 7
as-built instances of the reviewer's worst 20 (`r14.jsonl`), each at μ 0.05, 0.15, 0.30: the worst 20 (case, μ) and 4
more. Steps: 0.05 mm / 0.125° (preset), 0.025 / 0.0625, 0.0125 / 0.03125. This run used the 2^-8° hold lattice.
At the committed 2^-6° lattice the same study on nominal, mc777_95 and mc777_193 gives the same numbers, 0 of 9
(case, μ) different (`... audit_out/trig01/s5/conv_step_2m6.json 2 step nominal,mc777_95,mc777_193`); with the hold
lattice nested in every output grid, the three step levels test the same angles by construction.

| case | mu | break deg (three levels) | spread deg | R3 mm | spread | R4 mm | spread | hold deg spread | pull N spread |
|---|---|---|---|---|---|---|---|---|---|
| nominal | 0.05 | 3.376221 / 3.376221 / 3.376221 | 0.000000 | 0.881 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| nominal | 0.15 | 3.757080 / 3.757080 / 3.757080 | 0.000000 | 0.881 | 0.0e+00 | 0.32 | 0.000 | 0.000 | 0.00 |
| nominal | 0.3 | 4.306641 / 4.306641 / 4.306641 | 0.000000 | 0.881 | 0.0e+00 | 0.238 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.05 | 3.376465 / 3.376465 / 3.376465 | 0.000000 | 0.881 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.15 | 3.757568 / 3.757568 / 3.757568 | 0.000000 | 0.881 | 0.0e+00 | 0.32 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.3 | 4.308105 / 4.308105 / 4.308105 | 0.000000 | 0.881 | 0.0e+00 | 0.238 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.05 | 3.286865 / 3.286865 / 3.286865 | 0.000000 | 0.853 | 0.0e+00 | 0.36 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.15 | 3.705078 / 3.705078 / 3.705078 | 0.000000 | 0.853 | 0.0e+00 | 0.297 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.3 | 4.301270 / 4.301270 / 4.301270 | 0.000000 | 0.853 | 0.0e+00 | 0.208 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.05 | 3.331055 / 3.331055 / 3.331055 | 0.000000 | 0.866 | 0.0e+00 | 0.366 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.15 | 3.750000 / 3.750000 / 3.750000 | 0.000000 | 0.866 | 0.0e+00 | 0.303 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.3 | 4.346680 / 4.346680 / 4.346680 | 0.000000 | 0.866 | 0.0e+00 | 0.215 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.05 | 3.421875 / 3.421875 / 3.421875 | 0.000000 | 0.891 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.15 | 3.833008 / 3.833008 / 3.833008 | 0.000000 | 0.891 | 0.0e+00 | 0.316 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.3 | 4.428467 / 4.428467 / 4.428467 | 0.000000 | 0.891 | 0.0e+00 | 0.228 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.05 | 3.316162 / 3.316162 / 3.316162 | 0.000000 | 0.857 | 0.0e+00 | 0.361 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.15 | 3.706787 / 3.706787 / 3.706787 | 0.000000 | 0.857 | 0.0e+00 | 0.303 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.3 | 4.281982 / 4.281982 / 4.281982 | 0.000000 | 0.857 | 0.0e+00 | 0.217 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.05 | 3.494385 / 3.494385 / 3.494385 | 0.000000 | 0.915 | 0.0e+00 | 0.39 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.15 | 3.900635 / 3.900635 / 3.900635 | 0.000000 | 0.915 | 0.0e+00 | 0.33 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.3 | 4.500000 / 4.500000 / 4.500000 | 0.000000 | 0.915 | 0.0e+00 | 0.241 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.05 | 3.418457 / 3.418457 / 3.418457 | 0.000000 | 0.894 | 0.0e+00 | 0.382 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.15 | 3.814453 / 3.814453 / 3.814453 | 0.000000 | 0.894 | 0.0e+00 | 0.323 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.3 | 4.378418 / 4.378418 / 4.378418 | 0.000000 | 0.894 | 0.0e+00 | 0.239 | 0.000 | 0.000 | 0.00 |

Largest spread over 24 (case, mu): break_deg 0, R3_mm 0, R4_mm 0, hold_deg 0, pull_N 0
Sear-trigger contact model in these runs: exact; poses that fell back to polygons: 0.

## 3. Hold-test lattice 2^-6, 2^-8, 2^-10°

`python docs/trigger_v3/convergence_study.py audit_out/trig01/s5/conv_lattice.json 5 lattice`. Preset steps. A
run-away that exists at one lattice and not at another would be a spike or a window narrower than the lattice.

| case | mu | break deg (three levels) | spread deg | R3 mm | spread | R4 mm | spread | hold deg spread | pull N spread |
|---|---|---|---|---|---|---|---|---|---|
| nominal | 0.05 | 3.376221 / 3.376221 / 3.376221 | 0.000000 | 0.881 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| nominal | 0.15 | 3.757080 / 3.757080 / 3.757080 | 0.000000 | 0.881 | 0.0e+00 | 0.32 | 0.000 | 0.000 | 0.00 |
| nominal | 0.3 | 4.306641 / 4.306641 / 4.306641 | 0.000000 | 0.881 | 0.0e+00 | 0.238 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.05 | 3.376465 / 3.376465 / 3.376465 | 0.000000 | 0.881 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.15 | 3.757568 / 3.757568 / 3.757568 | 0.000000 | 0.881 | 0.0e+00 | 0.32 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.3 | 4.308105 / 4.308105 / 4.308105 | 0.000000 | 0.881 | 0.0e+00 | 0.238 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.05 | 3.286865 / 3.286865 / 3.286865 | 0.000000 | 0.853 | 0.0e+00 | 0.36 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.15 | 3.705078 / 3.705078 / 3.705078 | 0.000000 | 0.853 | 0.0e+00 | 0.297 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.3 | 4.301270 / 4.301270 / 4.301270 | 0.000000 | 0.853 | 0.0e+00 | 0.208 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.05 | 3.331055 / 3.331055 / 3.331055 | 0.000000 | 0.866 | 0.0e+00 | 0.366 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.15 | 3.750000 / 3.750000 / 3.750000 | 0.000000 | 0.866 | 0.0e+00 | 0.303 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.3 | 4.346680 / 4.346680 / 4.346680 | 0.000000 | 0.866 | 0.0e+00 | 0.215 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.05 | 3.421875 / 3.421875 / 3.421875 | 0.000000 | 0.891 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.15 | 3.833008 / 3.833008 / 3.833008 | 0.000000 | 0.891 | 0.0e+00 | 0.316 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.3 | 4.428467 / 4.428467 / 4.428467 | 0.000000 | 0.891 | 0.0e+00 | 0.228 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.05 | 3.316162 / 3.316162 / 3.316162 | 0.000000 | 0.857 | 0.0e+00 | 0.361 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.15 | 3.706787 / 3.706787 / 3.706787 | 0.000000 | 0.857 | 0.0e+00 | 0.303 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.3 | 4.281982 / 4.281982 / 4.281982 | 0.000000 | 0.857 | 0.0e+00 | 0.217 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.05 | 3.494385 / 3.494385 / 3.494385 | 0.000000 | 0.915 | 0.0e+00 | 0.39 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.15 | 3.900635 / 3.900635 / 3.900635 | 0.000000 | 0.915 | 0.0e+00 | 0.33 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.3 | 4.500000 / 4.500000 / 4.500000 | 0.000000 | 0.915 | 0.0e+00 | 0.241 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.05 | 3.418457 / 3.418457 / 3.418457 | 0.000000 | 0.894 | 0.0e+00 | 0.382 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.15 | 3.814453 / 3.814453 / 3.814453 | 0.000000 | 0.894 | 0.0e+00 | 0.323 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.3 | 4.378418 / 4.378418 / 4.378418 | 0.000000 | 0.894 | 0.0e+00 | 0.239 | 0.000 | 0.000 | 0.00 |

Largest spread over 24 (case, mu): break_deg 0, R3_mm 0, R4_mm 0, hold_deg 0, pull_N 0
Sear-trigger contact model in these runs: exact; poses that fell back to polygons: 0.

## 4. Audit section D: every internal increment halved twice

`python docs/trigger_v3/convergence_study.py audit_out/trig01/s5/conv_internal.json 4 internal` (the last four
instances in a second pool: same command with `conv_internal_b.json 6 internal mc777_193,mc777_95,mc777_131,mc777_163`).
Preset steps; HOLD_SCAN, PULL_SCAN, PULL_DIFF, PULL_PROBE, PULL_ANGLE_TOL and BREAK_LATTICE divided together by 1, 2,
4. The break lattice itself is refined here (2^-12, 2^-13, 2^-14°), so the break may move by up to one coarse lattice
step, 0.000244°; anything more would be a real dependence.

| case | mu | break deg (three levels) | spread deg | R3 mm | spread | R4 mm | spread | hold deg spread | pull N spread |
|---|---|---|---|---|---|---|---|---|---|
| nominal | 0.05 | 3.376221 / 3.376221 / 3.376160 | 0.000061 | 0.881 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| nominal | 0.15 | 3.757080 / 3.757080 / 3.757019 | 0.000061 | 0.881 | 0.0e+00 | 0.32 | 0.000 | 0.000 | 0.00 |
| nominal | 0.3 | 4.306641 / 4.306519 / 4.306519 | 0.000122 | 0.881 | 0.0e+00 | 0.238 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.05 | 3.376465 / 3.376343 / 3.376282 | 0.000183 | 0.881 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.15 | 3.757568 / 3.757446 / 3.757446 | 0.000122 | 0.881 | 0.0e+00 | 0.32 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.3 | 4.308105 / 4.307983 / 4.307922 | 0.000183 | 0.881 | 0.0e+00 | 0.238 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.05 | 3.286865 / 3.286743 / 3.286682 | 0.000183 | 0.853 | 0.0e+00 | 0.36 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.15 | 3.705078 / 3.704956 / 3.696533 | 0.008545 | 0.853 | 0.0e+00 | 0.297 | 0.001 | 0.000 | 0.00 |
| mc777_55 | 0.3 | 4.301270 / 4.301270 / 4.301208 | 0.000061 | 0.853 | 0.0e+00 | 0.208 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.05 | 3.331055 / 3.331055 / 3.330994 | 0.000061 | 0.866 | 0.0e+00 | 0.366 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.15 | 3.750000 / 3.749878 / 3.749817 | 0.000183 | 0.866 | 0.0e+00 | 0.303 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.3 | 4.346680 / 4.346680 / 4.346680 | 0.000000 | 0.866 | 0.0e+00 | 0.215 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.05 | 3.421875 / 3.421875 / 3.421875 | 0.000000 | 0.891 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.15 | 3.833008 / 3.832764 / 3.832764 | 0.000244 | 0.891 | 0.0e+00 | 0.316 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.3 | 4.428467 / 4.428345 / 4.428284 | 0.000183 | 0.891 | 0.0e+00 | 0.228 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.05 | 3.316162 / 3.316040 / 3.315918 | 0.000244 | 0.857 | 0.0e+00 | 0.361 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.15 | 3.706787 / 3.706543 / 3.706543 | 0.000244 | 0.857 | 0.0e+00 | 0.303 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.3 | 4.281982 / 4.281860 / 4.281799 | 0.000183 | 0.857 | 0.0e+00 | 0.217 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.05 | 3.494385 / 3.494385 / 3.494385 | 0.000000 | 0.915 | 0.0e+00 | 0.39 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.15 | 3.900635 / 3.900635 / 3.900574 | 0.000061 | 0.915 | 0.0e+00 | 0.33 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.3 | 4.500000 / 4.499878 / 4.499817 | 0.000183 | 0.915 | 0.0e+00 | 0.241 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.05 | 3.418457 / 3.418457 / 3.418396 | 0.000061 | 0.894 | 0.0e+00 | 0.382 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.15 | 3.814453 / 3.814453 / 3.814392 | 0.000061 | 0.894 | 0.0e+00 | 0.323 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.3 | 4.378418 / 4.378418 / 4.378357 | 0.000061 | 0.894 | 0.0e+00 | 0.239 | 0.000 | 0.000 | 0.00 |

Largest spread over 24 (case, mu): break_deg 0.00854492, R3_mm 0, R4_mm 0.001, hold_deg 0, pull_N 0
Sear-trigger contact model in these runs: exact; poses that fell back to polygons: 0.

These runs started from the 2^-8° hold lattice (so 2^-8, 2^-9, 2^-10°); mc777_55 and mc777_102 were completed in a
third pool (`conv_internal_c.json 6 internal mc777_55,mc777_102`); the table merges the three logs.

**23 of 24 (case, μ):** the break moves by at most one coarse lattice step (0.000244°) and always toward the
earlier side: it is the first lattice point not held, so a finer lattice rounds the same zero crossing up by less.
R3, R4, hold and pull do not move.

**1 of 24, mc777_55 at μ 0.15: NOT converged, break 3.7051 → 3.6965° (−0.0085°), R4 0.297 → 0.298 mm at ×1/4.**
Cause, traced (finger force at 2^-9° spacing, 3.6875–3.7070°): the nose dowel changes its bearing vertex on the nut's
catch face there (N_ns 760.3 → 747.6 N, N_st 205.8 → 195.5 N, +0.19 N on the finger). With the 0.01° probe that
reads the nut–sear contact the change happens at 3.688°, with the 0.0025° probe at 3.702°. On the first vertex the
force crosses zero at 3.6965°; on the second at 3.7051°. So the break is whichever crossing the probe size selects.
Quartering PULL_DIFF alone changes nothing. This is the faceted nut–sear contact, the residual described in
section 5 and left to TRIG-11 by the supervisor's direction; the sear–trigger contact is exact in all these runs.
Until TRIG-11, the break carries an uncertainty of about ±0.01° from this source (bound: one vertex step, about
0.2–0.8 N on the finger at 19–30 N/°, i.e. up to 0.035°).

## 5. What is still discretised

**Facet resolution of the export** (`python docs/trigger_v3/facet_study.py audit_out/trig01/s5/facet_nominal.json 2
nominal 1,2,4`: arcs regenerated with QS × k segments and simplify / k, everything else unchanged):

| mu | k | break deg | R3 mm | R4 mm | hold deg | pull N | N_st N | R4 check |
|---|---|---|---|---|---|---|---|---|
| 0.05 | 1 | 3.3762 | 0.881 | 0.377 | -4.5 | 18.36 | 237.1 | PASS |
| 0.05 | 2 | 3.3794 | 0.881 | 0.377 | -4.5 | 18.03 | 231.7 | PASS |
| 0.05 | 4 | 3.3777 | 0.882 | 0.378 | -4.5 | 18.19 | 234.4 | PASS |
| 0.15 | 1 | 3.7571 | 0.881 | 0.32 | -4.5 | 27.51 | 218.2 | PASS |
| 0.15 | 2 | 3.7607 | 0.881 | 0.32 | -4.5 | 26.93 | 212.8 | PASS |
| 0.15 | 4 | 3.7590 | 0.882 | 0.321 | -4.5 | 27.22 | 215.5 | PASS |
| 0.3 | 1 | 4.3066 | 0.881 | 0.238 | -4.5 | 37.28 | 186.4 | FAIL |
| 0.3 | 2 | 4.3118 | 0.881 | 0.237 | -4.5 | 36.31 | 180.9 | FAIL |
| 0.3 | 4 | 4.3093 | 0.882 | 0.238 | -4.5 | 36.79 | 183.7 | FAIL |

With the faceted sear–trigger contact the same study moved the break by up to 0.29° (μ 0.30: 4.124 / 4.413 / 4.368 /
4.321° at k = 1, 2, 4, 8), R3 by 0.065 mm and R4 by 0.08 mm. Now: break within 0.005°, R3 and R4 within 0.001 mm,
hold angle unchanged. What is left comes from the nut–sear contact, which is still polygon on polygon: the nose
dowel bears on the catch face through whichever of its vertices is deepest, so the contact point sits up to
±0.05 mm (r 1.5 mm × 3.75°/2) from the true tangent point, N_st at latch changes by 3 % with k (237 / 232 / 234 N)
and the pull by 0.3–1.0 N. When the deepest vertex changes during the pull the finger force steps (nominal μ 0.30:
N_ns 793 → 778 N at 4.75°, +0.8 N on the finger). If such a step fell within one hold-lattice step of the break,
the break could depend on the lattice by up to about 0.035° (0.8 N at 23 N/°). It did not happen in any of the 24
(case, μ) in the step and lattice studies; it does show once when the probe overlap is quartered (section 4,
mc777_55 at μ 0.15, 0.0085°). Making that contact exact is TRIG-11 (supervisor's direction: this task is limited to the
sear–trigger contact). Request SUP-1796078470 covers it.

**R3 / R4 measure to facet vertices.** The checks take the distance from the contact point to the nearest convex
corner vertex of the faceted outline (windowed turning, 30° in 0.25 mm). The contact point is now exact; the corner
is still wherever the export put a vertex on the R0.1 break (first vertex at the tangent point at k = 1, which is
why R3 reads the 0.881 mm flat land). This is a check definition and was not touched.

**Two breaks on round numbers.** mc777_95 at μ 0.30 breaks at 4.500000° and mc777_102 at μ 0.15 at 3.750000°. Both
were traced: the finger force crosses zero smoothly just before (−0.003 N at 4.5°, slope −19.5 N/°; −0.004 N at
3.75°, slope −23 N/°), so the first lattice point not held is the round one. Coincidence, not a grid effect
(scratch script `trace_case.py` in the lane scratch folder, not in git).

## 6. What the converged solver says about the rules

Values, not fixes: these are design results for TRIG-04, TRIG-06 and TRIG-07.

| case | mu | break deg | R3 mm | R4 mm | pull N | failing checks (value) |
|---|---|---|---|---|---|---|
| nominal | 0.05 | 3.376 | 0.881 | 0.377 | 18.36 | none |
| nominal | 0.15 | 3.757 | 0.881 | 0.32 | 27.51 | none |
| nominal | 0.3 | 4.307 | 0.881 | 0.238 | 37.28 | latch_corner_contact (0.238); R7 break outside 2-4 deg (4.307) |
| pivot_nut[z]-0.048 | 0.05 | 3.376 | 0.881 | 0.377 | 18.34 | none |
| pivot_nut[z]-0.048 | 0.15 | 3.758 | 0.881 | 0.32 | 27.44 | none |
| pivot_nut[z]-0.048 | 0.3 | 4.308 | 0.881 | 0.238 | 37.02 | latch_corner_contact (0.238); R7 break outside 2-4 deg (4.308) |
| mc777_55 | 0.05 | 3.287 | 0.853 | 0.36 | 17.35 | none |
| mc777_55 | 0.15 | 3.705 | 0.853 | 0.297 | 25.84 | latch_corner_contact (0.297) |
| mc777_55 | 0.3 | 4.301 | 0.853 | 0.208 | 34.46 | latch_corner_contact (0.208); R7 break outside 2-4 deg (4.301) |
| mc777_102 | 0.05 | 3.331 | 0.866 | 0.366 | 17.25 | none |
| mc777_102 | 0.15 | 3.750 | 0.866 | 0.303 | 25.59 | none |
| mc777_102 | 0.3 | 4.347 | 0.866 | 0.215 | 33.98 | latch_corner_contact (0.215); R7 break outside 2-4 deg (4.347) |
| mc777_163 | 0.05 | 3.422 | 0.891 | 0.377 | 17.52 | none |
| mc777_163 | 0.15 | 3.833 | 0.891 | 0.316 | 25.93 | none |
| mc777_163 | 0.3 | 4.428 | 0.891 | 0.228 | 34.39 | latch_corner_contact (0.228); R7 break outside 2-4 deg (4.428) |
| mc777_131 | 0.05 | 3.316 | 0.857 | 0.361 | 18.25 | none |
| mc777_131 | 0.15 | 3.707 | 0.857 | 0.303 | 27.42 | none |
| mc777_131 | 0.3 | 4.282 | 0.857 | 0.217 | 37.18 | latch_corner_contact (0.217); R7 break outside 2-4 deg (4.282) |
| mc777_95 | 0.05 | 3.494 | 0.915 | 0.39 | 17.62 | none |
| mc777_95 | 0.15 | 3.901 | 0.915 | 0.33 | 25.96 | none |
| mc777_95 | 0.3 | 4.500 | 0.915 | 0.241 | 34.32 | latch_corner_contact (0.241); R7 break outside 2-4 deg (4.500) |
| mc777_193 | 0.05 | 3.418 | 0.894 | 0.382 | 17.5 | none |
| mc777_193 | 0.15 | 3.814 | 0.894 | 0.323 | 25.87 | none |
| mc777_193 | 0.3 | 4.378 | 0.894 | 0.239 | 34.32 | latch_corner_contact (0.239); R7 break outside 2-4 deg (4.378) |

Against the faceted contact (nominal 3.406 / 3.923 / 4.124° at the 2^-6 lattice) the break is now 3.376 / 3.757 /
4.307°: the facets were worth −0.03 / −0.17 / +0.18°. Against the old stepping solver at the preset step (review:
2.375 / 3.375 / 3.875°) it is 0.4–1.0° later, because friction at the sear–trigger contact resists the run-away.

## 7. Pull models disagree (for TRIG-04, filed as SUP-1796079103)

`python docs/trigger_v3/pull_models.py 0,1,2,3,3.5`: finger force at r 38 mm, nominal, 517 N.

| μ | 0° statics / legacy | 1° statics / legacy | 2° statics / legacy | 3° statics / legacy | 3.5° statics / legacy |
|---|---|---|---|---|---|
| 0.05 | 19.53 / 18.36 | 17.53 / 16.51 | 15.51 / 14.65 | 11.92 / 11.33 | -3.67 / 0.00 |
| 0.15 | 33.83 / 27.51 | 31.61 / 25.82 | 29.39 / 24.10 | 25.42 / 20.98 | 6.97 / 6.96 |
| 0.3 | 58.58 / 37.28 | 55.95 / 35.84 | 53.31 / 34.35 | 48.59 / 31.52 | 18.82 / 18.81 |

Up to about 3.05° the sear is driven deeper into the nut (dsear/dtrig +0.14 … 0) and the string is lifted: the
self-closing hold at work. The legacy evaluator fixes the friction directions as if the sear were already releasing,
so friction helps the finger. Once the sear opens the two models agree (3.5°; at μ 0.05 the sear has already broken there, 3.376°). If the statics are right (they pass the
virtual-work and energy tests), R8 fails at 517 N at μ 0.15 and 0.30. TRIG-01 did not switch the reported pull to
the new model.
