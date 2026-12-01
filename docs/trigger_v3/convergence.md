# Trigger v3: solver convergence (TRIG-01, rule R14, review B4)

2026-12-01, TRIG lane, PC Winder. Every number here is `simulated` (2D latch twin, rigid parts, Coulomb friction,
quasi-static). Frame B, mm, N, deg. Load 517 N at the nut. Preset `trigger_v3_candidate`; the as-built instances are
the reviewer's (`<onedrive_px2>/DigitalTwin/audit_out/review_runs/{r14,mc,corners}.jsonl`, copied to
`audit_out/review_runs/`). No check, threshold, window or tolerance band was changed.

**Read section 8 first.** Sections 1 to 7 are TRIG-01: the sear–trigger contact exact, the nut–sear contact still
faceted. Section 8 is TRIG-11: both contacts exact, the facet study over nominal and the worst 20, the stated
convergence tolerances and the current values of every rule. Where a number in sections 2–7 differs from section 8,
section 8 is the current one (the differences are at most 0.005° on the break and 0.001 mm on R3/R4).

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

**TRIG-11 update (facet section).** The nut–sear contact is now exact as well (section 8.1). The facet study was
rerun on nominal and the 7 worst-20 instances, μ 0.05 / 0.15 / 0.30, k = 1 / 2 / 4 / 8 (96 runs, section 8.2):
break, hold angle, pull, N_ns and N_st are **identical at all four k in all 24 (case, μ)**, and no pose of any run
fell back to a polygon contact. The table above (break within 0.005°, N_st ±3 %) is the TRIG-01 state and is kept
as history. What still moves with k is the corner measure of R1 / R3 / R4 (next paragraph, section 8.4).

**R3 / R4 measure to facet vertices.** The checks take the distance from the contact point to the nearest convex
corner vertex of the faceted outline (windowed turning, 30° in 0.25 mm). The contact point is now exact; the corner
is still wherever the export put a vertex on the R0.1 break (first vertex at the tangent point at k = 1, which is
why R3 reads the 0.881 mm flat land). This is a check definition and was not touched. With both contacts exact it
is the only facet-dependent quantity left: up to 0.017 mm over k = 1–8 (mc777_102), enough to move R4 across its
limit in one case (section 8.4). Parked for a decision, with numbers; not changed.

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


## 8. TRIG-11: exact nut–sear contact; geometry that does not depend on faceting

2026-12-01, TRIG lane, PC Winder, branch `task/TRIG-11`. All numbers `simulated` (2D latch twin, rigid parts,
Coulomb friction, quasi-static, 517 N at the nut). No check, threshold, window, corner measure or tolerance band was
changed. Outputs of every run here: `audit_out/trig11/` (git-ignored).

**Rework after audit #1 (8.7, 8.8):** the corner measure of R1 / R3 / R4 is now read on a converged export of the
generator (`sim.CORNER_EXPORT_K = 16`, chord tolerance / 256). Sections 8.2 to 8.6 are the first submission and keep
its numbers, read on the k = 1 export. Where they disagree with 8.7 / 8.8, those sections govern. The values the twin
reports now are in 8.7 (R1 / R3 / R4) and 8.8 (R14 and the rule list).

### 8.1 What changed

The second contact of the pull statics, the sear nose cross dowel on the nut's catch blade insert, is now exact, by
the route TRIG-01 used for the sear–trigger contact (the supervisor's direction for this task):
- `trigger_v3.contact_features` returns a `nut_sear` entry built from the same expressions `_nut` uses for the
  outline: the dowel (centre `P_n` + `tol_nose_dowel_B`, r = `dowel_d_mm`/2) and the blade as a chain of true
  features from the flat outward, the way the dowel leaves at release: `catch_face` (line), `catch_edge_break` (arc,
  `edge_break_mm`), `insert_outer_end` (line), with `tol_ns_face_mm` included.
- `sim._resolve_ns_exact` keeps them only where they lie on the spec's own nut outline and the dowel on the sear
  outline the nut meets (`sear_vs_nut`), within 0.005 mm, feature by feature (shared helper `_exact_from_features`;
  the sear–trigger resolver now uses the same helper, unchanged in effect).
- `_LatchSim._nut_on_sear` solves the nut's touching angle on the exact gap (bisected to machine precision) and
  uses it unless the faceted outlines overlap by more than `ST_GUARD_MM` (0.003 mm) at that pose (another feature
  touches first) or the dowel is at the end of the kept chain; then that pose uses the polygon contact and is counted
  (`ns_fallback_poses`). Output fields `ns_contact_model` / `ns_exact_poses` / `ns_fallback_poses`.
- `_finger_torque` (hold test) and `_eval_trigger_forces` (reported N, pull, contact points) read the nut–sear
  point and normal from the exact contact; the 0.01° / 0.05° probe overlaps are no longer used for it.
- Specs without generator features (`cad_baseline`, the frozen presets) keep the polygon contact.

**In every run of this section both contacts are exact and the fallback count is 0.**

Side effect: a latch-contact run of the candidate takes about 11 s instead of about 100 s (the polygon touching
search of the nut was the expensive part; wall clock on Winder, under load from other lanes).

Look at the part: `python -m tools.latch_audit --preset trigger_v3_candidate --tool-r 1.0 --out audit_out/trig11/audit`.
The render shows the nose dowel on the flat of the catch insert, about 1.35 mm from the catch edge break, at latch and
at pre-break; the tail dowel at the start of the release edge break at pre-break. Geometry is unchanged (no spec or
outline was regenerated for the preset).

### 8.2 Facet resolution (the acceptance): nominal and the worst 20, k = 1 / 2 / 4 / 8

`python docs/trigger_v3/facet_study.py audit_out/trig11/facet_worst.json 4 worst 1,2,4,8`: the outlines regenerated
with QS × k arc segments and SIMPLIFY_MM / k chord tolerance (k = 8: 192 segments per quarter, 0.000375 mm), the
whole latch cycle rerun, nothing else changed. 8 geometries (nominal + the 7 as-built instances of the reviewer's
worst-20 list) × 3 μ = the worst 20 (case, μ) and 4 more; 96 runs. Table:
`python docs/trigger_v3/convergence_tables.py facet=audit_out/trig11/facet_worst.json`.

| case | mu | break deg (each k) | spread deg | R3 mm (each k) | spread | R4 mm (each k) | spread | R1 mm spread | hold deg spread | pull N spread | N_ns N spread |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mc777_102 | 0.05 | 3.334473 / 3.334473 / 3.334473 / 3.334473 | 0.000000 | 0.8660 / 0.8756 / 0.8739 / 0.8590 | 0.0166 | 0.365 / 0.375 / 0.373 / 0.358 | 0.017 | 0.0055 | 0.00 | 0.00 | 0.0 |
| mc777_102 | 0.15 | 3.745850 / 3.745850 / 3.745850 / 3.745850 | 0.000000 | 0.8660 / 0.8756 / 0.8739 / 0.8590 | 0.0166 | 0.303 / 0.313 / 0.311 / 0.296 | 0.017 | 0.0055 | 0.00 | 0.00 | 0.0 |
| mc777_102 | 0.3 | 4.342041 / 4.342041 / 4.342041 / 4.342041 | 0.000000 | 0.8660 / 0.8756 / 0.8739 / 0.8590 | 0.0166 | 0.214 / 0.224 / 0.222 / 0.207 | 0.017 | 0.0055 | 0.00 | 0.00 | 0.0 |
| mc777_131 | 0.05 | 3.318359 / 3.318359 / 3.318359 / 3.318359 | 0.000000 | 0.8574 / 0.8606 / 0.8606 / 0.8617 | 0.0043 | 0.361 / 0.364 / 0.364 / 0.365 | 0.004 | 0.0026 | 0.00 | 0.00 | 0.0 |
| mc777_131 | 0.15 | 3.709717 / 3.709717 / 3.709717 / 3.709717 | 0.000000 | 0.8574 / 0.8606 / 0.8606 / 0.8617 | 0.0043 | 0.302 / 0.305 / 0.305 / 0.306 | 0.004 | 0.0026 | 0.00 | 0.00 | 0.0 |
| mc777_131 | 0.3 | 4.276123 / 4.276123 / 4.276123 / 4.276123 | 0.000000 | 0.8574 / 0.8606 / 0.8606 / 0.8617 | 0.0043 | 0.218 / 0.221 / 0.221 / 0.222 | 0.004 | 0.0026 | 0.00 | 0.00 | 0.0 |
| mc777_163 | 0.05 | 3.418457 / 3.418457 / 3.418457 / 3.418457 | 0.000000 | 0.8915 / 0.8947 / 0.8932 / 0.8931 | 0.0032 | 0.378 / 0.381 / 0.38 / 0.38 | 0.003 | 0.0085 | 0.00 | 0.00 | 0.0 |
| mc777_163 | 0.15 | 3.828857 / 3.828857 / 3.828857 / 3.828857 | 0.000000 | 0.8915 / 0.8947 / 0.8932 / 0.8931 | 0.0032 | 0.317 / 0.32 / 0.318 / 0.318 | 0.003 | 0.0085 | 0.00 | 0.00 | 0.0 |
| mc777_163 | 0.3 | 4.424072 / 4.424072 / 4.424072 / 4.424072 | 0.000000 | 0.8915 / 0.8947 / 0.8932 / 0.8931 | 0.0032 | 0.228 / 0.232 / 0.23 / 0.23 | 0.004 | 0.0085 | 0.00 | 0.00 | 0.0 |
| mc777_193 | 0.05 | 3.421631 / 3.421631 / 3.421631 / 3.421631 | 0.000000 | 0.8943 / 0.8943 / 0.8954 / 0.8954 | 0.0010 | 0.382 / 0.382 / 0.383 / 0.383 | 0.001 | 0.0021 | 0.00 | 0.00 | 0.0 |
| mc777_193 | 0.15 | 3.810547 / 3.810547 / 3.810547 / 3.810547 | 0.000000 | 0.8943 / 0.8943 / 0.8954 / 0.8954 | 0.0010 | 0.324 / 0.324 / 0.325 / 0.325 | 0.001 | 0.0021 | 0.00 | 0.00 | 0.0 |
| mc777_193 | 0.3 | 4.374023 / 4.374023 / 4.374023 / 4.374023 | 0.000000 | 0.8943 / 0.8943 / 0.8954 / 0.8954 | 0.0010 | 0.239 / 0.239 / 0.24 / 0.24 | 0.001 | 0.0021 | 0.00 | 0.00 | 0.0 |
| mc777_55 | 0.05 | 3.289795 / 3.289795 / 3.289795 / 3.289795 | 0.000000 | 0.8526 / 0.8559 / 0.8543 / 0.8543 | 0.0032 | 0.359 / 0.362 / 0.361 / 0.361 | 0.003 | 0.0031 | 0.00 | 0.00 | 0.0 |
| mc777_55 | 0.15 | 3.700684 / 3.700684 / 3.700684 / 3.700684 | 0.000000 | 0.8526 / 0.8559 / 0.8543 / 0.8543 | 0.0032 | 0.297 / 0.301 / 0.299 / 0.299 | 0.004 | 0.0031 | 0.00 | 0.00 | 0.0 |
| mc777_55 | 0.3 | 4.296387 / 4.296387 / 4.296387 / 4.296387 | 0.000000 | 0.8526 / 0.8559 / 0.8543 / 0.8543 | 0.0032 | 0.208 / 0.212 / 0.21 / 0.21 | 0.004 | 0.0031 | 0.00 | 0.00 | 0.0 |
| mc777_95 | 0.05 | 3.497559 / 3.497559 / 3.497559 / 3.497559 | 0.000000 | 0.9148 / 0.9178 / 0.9164 / 0.9164 | 0.0030 | 0.39 / 0.393 / 0.392 / 0.392 | 0.003 | 0.0051 | 0.00 | 0.00 | 0.0 |
| mc777_95 | 0.15 | 3.904541 / 3.904541 / 3.904541 / 3.904541 | 0.000000 | 0.9148 / 0.9178 / 0.9164 / 0.9164 | 0.0030 | 0.329 / 0.332 / 0.331 / 0.331 | 0.003 | 0.0051 | 0.00 | 0.00 | 0.0 |
| mc777_95 | 0.3 | 4.494873 / 4.494873 / 4.494873 / 4.494873 | 0.000000 | 0.9148 / 0.9178 / 0.9164 / 0.9164 | 0.0030 | 0.242 / 0.245 / 0.243 / 0.243 | 0.003 | 0.0051 | 0.00 | 0.00 | 0.0 |
| nominal | 0.05 | 3.377686 / 3.377686 / 3.377686 / 3.377686 | 0.000000 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | 0.0016 | 0.377 / 0.377 / 0.378 / 0.379 | 0.002 | 0.0045 | 0.00 | 0.00 | 0.0 |
| nominal | 0.15 | 3.759033 / 3.759033 / 3.759033 / 3.759033 | 0.000000 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | 0.0016 | 0.32 / 0.32 / 0.321 / 0.322 | 0.002 | 0.0045 | 0.00 | 0.00 | 0.0 |
| nominal | 0.3 | 4.310547 / 4.310547 / 4.310547 / 4.310547 | 0.000000 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | 0.0016 | 0.237 / 0.237 / 0.238 / 0.239 | 0.002 | 0.0045 | 0.00 | 0.00 | 0.0 |
| pivot_nut[z]-0.048 | 0.05 | 3.378418 / 3.378418 / 3.378418 / 3.378418 | 0.000000 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | 0.0016 | 0.377 / 0.377 / 0.378 / 0.379 | 0.002 | 0.0045 | 0.00 | 0.00 | 0.0 |
| pivot_nut[z]-0.048 | 0.15 | 3.760498 / 3.760498 / 3.760498 / 3.760498 | 0.000000 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | 0.0016 | 0.32 / 0.32 / 0.321 / 0.322 | 0.002 | 0.0045 | 0.00 | 0.00 | 0.0 |
| pivot_nut[z]-0.048 | 0.3 | 4.313232 / 4.313232 / 4.313232 / 4.313232 | 0.000000 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | 0.0016 | 0.237 / 0.237 / 0.238 / 0.238 | 0.001 | 0.0045 | 0.00 | 0.00 | 0.0 |

Largest spread over 24 (case, mu): break_deg 0, R3_mm 0.0165993, R4_mm 0.017, R1_mm 0.00847728, hold_deg 0, pull_N 0, N_ns 0
Sear-trigger contact model: exact; poses that fell back to polygons: 0.
Nut-sear contact model: exact; poses that fell back to polygons: 0.

**Result.** Break angle, hold angle, peak pull and N_ns are **identical to the last printed digit at k = 1, 2, 4 and
8 in all 24 (case, μ)** (break to 1e-6°: the same lattice point). With TRIG-01's faceted nut–sear contact the nominal
break still moved by 0.005° with k and N_st by 3 %; with both contacts faceted it moved by 0.29°. The only columns
that still move are the R1 / R3 / R4 corner distances: up to 0.017 mm (8.4).

### 8.3 Convergence tolerances, stated against the margins of the rules they feed

A tolerance is the largest change under refinement (facets k = 1→8, solver step ×1→¼, every internal increment
×1→¼) that still counts as converged. Each is set from the smallest margin that the quantity has to resolve on these
24 (case, μ), not from the results.

| quantity | rule it feeds | smallest margin in the 24 (case, μ) | tolerance | ratio | observed (facets / internal) |
|---|---|---|---|---|---|
| break angle | R7 2–4° (also sets the D10 window edge) | 0.095° (mc777_95, μ 0.15: 3.905°, limit 4.0) | **0.001°** (4 break-lattice steps) | 1/95 | 0 / 0.00018° |
| hold angle at latch and in the window | R6 −5…−2°, never > 0 | 0.50° (−4.50° against −5.0) | **0.01°** (output resolution) | 1/50 | 0 / 0 |
| R3 (contact to release edge break at latch) | R3 0.8–1.0 mm | 0.046 mm (true 0.846, mc777_55) | **0.001 mm** | 1/46 | true-feature measure 0; check's vertex measure 0.017 on the k = 1 export; **0.0012 on the delivered corner export (8.7)** |
| R4 (same, minimum in the D10 window) | R4 ≥ 0.3 mm | 0.0025 mm (mc777_102, μ 0.15: 0.2975 true) | **0.001 mm** | 1/2.5 | true-feature measure 0; check's vertex measure 0.017 on the k = 1 export; **0.0012 on the delivered corner export (8.7)** |
| R1 (nut–sear contact to catch edge) | R1 ≥ 1.0 mm | 0.225 mm (true 1.225, mc777_102) | **0.001 mm** | 1/225 | true-feature measure 0; check's vertex measure 0.008 on the k = 1 export; **0.0016 on the delivered corner export (8.7)** |
| peak pull | R8 30 N (μ 0.15) / 45 N (μ 0.30) | 2.9 N (reported 27.14 N, nominal μ 0.15) | **0.05 N** | 1/58 | 0 / 0 |

Why these and not larger: the R4 tolerance must be below the 0.0025 mm margin of mc777_102 at μ 0.15, or a
converged-looking value could sit on either side of the limit; 0.001 mm is also one third of the export's own chord
tolerance (0.003 mm), the finest geometry the outlines carry. The break tolerance is set well above the
break-lattice step (0.000244°), which a converged solver can always meet, and far below the R7 margin. Nothing here
relaxes a rule: a tolerance only says when a number has stopped moving.

**Against these tolerances:** break, hold, pull and N pass in every study (facets, internal increments; step:
8.5). R1 / R3 / R4 meet the 0.001 mm tolerance when measured on the true features (identical at k = 1 and 4, 8.4) and
**do not meet it on the check's own vertex measure**, which moves by up to 0.017 mm with k. (Converged is not
passed: the converged R4 values are in 8.6.)

Rework (8.7): on the delivered corner export (k = 16, chord tolerance / k²), refined to k = 32 and 64, 18 of 24
(case, μ) meet 0.001 mm for R1, R3 and R4. Six miss it by up to 0.0006 mm: mc777_55 R3 / R4 0.0012, mc777_102 R1
0.0016. These are residuals that reverse with k, not drifts. The tolerance is not changed. The smallest R4 margin on
that export is 0.0037 mm.

### 8.4 The corner measure is the one facet-dependent quantity left (parked, not changed)

*Corrected in the rework (8.7). Two statements below were wrong or unsupported:*
- *"the one facet-dependent quantity left" holds for the k = 1 export.*
- *The first report said a finer export "would not stop the vertex measure moving". With the chord tolerance refined
  as 1/k that is true, now with numbers: 0.0086 mm between k = 8, 16 and 32. With it refined as 1/k² the measure
  converges to within 0.0012 mm (R3 / R4) and 0.0016 mm (R1), and the twin now reads it there.*
- *The check-minus-true differences below (−0.003 to +0.006 mm) are mostly export error, not a definitional offset.
  On the converged export the check reads 0.0000–0.0012 mm below the true-feature R4.*

The corner check (R1 ≥ 1.0, R3 0.8–1.0, R4 ≥ 0.3) measures from the exact contact point to the nearest convex-corner
**vertex** of the exported outline (windowed turning ≥ 30° within 0.25 mm). The vertices on an edge break move when
the export is refined, and with them the value. On an as-built instance whose 7075 trigger body is milled 0.019 mm
oversize (mc777_102: the body stands proud of the blade spine) the measure jumps between vertices of the insert and
of the body: R4 at μ 0.15 reads **0.303 / 0.313 / 0.311 / 0.296 mm at k = 1 / 2 / 4 / 8**, PASS at three
resolutions and FAIL at the fourth.

`python docs/trigger_v3/true_corner_distance.py <out> <cases> <k>` reports beside it the quantity the vertex
measure approximates: the distance along the true flat from the exact contact point to the tangent point where the
edge break starts (blade release edge for R3 / R4, nut catch edge for R1), with the poses from the pull statics.
It is bit-identical at k = 1 and 4 in the 8 (case, μ) checked (nominal and pivot_nut[z]−0.048 at every μ, mc777_55 at μ 0.05 and 0.15).

`python docs/trigger_v3/true_corner_distance.py audit_out/trig11/true_corner_*.json <cases> 1` (merged:
`audit_out/trig11/true_corner_all.json`). True values at k = 1; the check's values at k = 1 / 2 / 4 / 8 from 8.2.
**Bold** = below the R4 limit on the true features.

| case | mu | R3 true mm | R3 check, k = 1 / 2 / 4 / 8 | R4 true mm (at trigger deg) | R4 check, k = 1 / 2 / 4 / 8 | R1 true mm | R1 check, k = 1 / 2 / 4 / 8 |
|---|---|---|---|---|---|---|---|
| nominal | 0.05 | 0.8800 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | 0.3750 (1.689) | 0.377 / 0.377 / 0.378 / 0.379 | 1.3453 | 1.3480 / 1.3493 / 1.3449 / 1.3449 |
| nominal | 0.15 | 0.8800 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | 0.3181 (1.880) | 0.32 / 0.32 / 0.321 / 0.322 | 1.3453 | 1.3480 / 1.3493 / 1.3449 / 1.3449 |
| nominal | 0.3 | 0.8800 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | **0.2360** (2.155) | 0.237 / 0.237 / 0.238 / 0.239 | 1.3453 | 1.3480 / 1.3493 / 1.3449 / 1.3449 |
| pivot_nut[z]-0.048 | 0.05 | 0.8800 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | 0.3749 (1.689) | 0.377 / 0.377 / 0.378 / 0.379 | 1.3514 | 1.3548 / 1.3561 / 1.3516 / 1.3516 |
| pivot_nut[z]-0.048 | 0.15 | 0.8800 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | 0.3179 (1.880) | 0.32 / 0.32 / 0.321 / 0.322 | 1.3514 | 1.3548 / 1.3561 / 1.3516 / 1.3516 |
| pivot_nut[z]-0.048 | 0.3 | 0.8800 | 0.8813 / 0.8813 / 0.8821 / 0.8829 | **0.2356** (2.157) | 0.237 / 0.237 / 0.238 / 0.238 | 1.3514 | 1.3548 / 1.3561 / 1.3516 / 1.3516 |
| mc777_55 | 0.05 | 0.8460 | 0.8526 / 0.8559 / 0.8543 / 0.8543 | 0.3528 (1.645) | 0.359 / 0.362 / 0.361 / 0.361 | 1.2628 | 1.2656 / 1.2647 / 1.2625 / 1.2625 |
| mc777_55 | 0.15 | 0.8460 | 0.8526 / 0.8559 / 0.8543 / 0.8543 | **0.2914** (1.850) | 0.297 / 0.301 / 0.299 / 0.299 | 1.2628 | 1.2656 / 1.2647 / 1.2625 / 1.2625 |
| mc777_55 | 0.3 | 0.8460 | 0.8526 / 0.8559 / 0.8543 / 0.8543 | **0.2024** (2.148) | 0.208 / 0.212 / 0.21 / 0.21 | 1.2628 | 1.2656 / 1.2647 / 1.2625 / 1.2625 |
| mc777_102 | 0.05 | 0.8593 | 0.8660 / 0.8756 / 0.8739 / 0.8590 | 0.3590 (1.667) | 0.365 / 0.375 / 0.373 / 0.358 | 1.2253 | 1.2225 / 1.2280 / 1.2257 / 1.2257 |
| mc777_102 | 0.15 | 0.8593 | 0.8660 / 0.8756 / 0.8739 / 0.8590 | **0.2975** (1.873) | 0.303 / 0.313 / 0.311 / 0.296 | 1.2253 | 1.2225 / 1.2280 / 1.2257 / 1.2257 |
| mc777_102 | 0.3 | 0.8593 | 0.8660 / 0.8756 / 0.8739 / 0.8590 | **0.2084** (2.171) | 0.214 / 0.224 / 0.222 / 0.207 | 1.2253 | 1.2225 / 1.2280 / 1.2257 / 1.2257 |
| mc777_163 | 0.05 | 0.8850 | 0.8915 / 0.8947 / 0.8932 / 0.8931 | 0.3721 (1.709) | 0.378 / 0.381 / 0.38 / 0.38 | 1.2540 | 1.2567 / 1.2621 / 1.2537 / 1.2537 |
| mc777_163 | 0.15 | 0.8850 | 0.8915 / 0.8947 / 0.8932 / 0.8931 | 0.3108 (1.914) | 0.317 / 0.32 / 0.318 / 0.318 | 1.2540 | 1.2567 / 1.2621 / 1.2537 / 1.2537 |
| mc777_163 | 0.3 | 0.8850 | 0.8915 / 0.8947 / 0.8932 / 0.8931 | **0.2218** (2.212) | 0.228 / 0.232 / 0.23 / 0.23 | 1.2540 | 1.2567 / 1.2621 / 1.2537 / 1.2537 |
| mc777_131 | 0.05 | 0.8596 | 0.8574 / 0.8606 / 0.8606 / 0.8617 | 0.3631 (1.659) | 0.361 / 0.364 / 0.364 / 0.365 | 1.3323 | 1.3297 / 1.3324 / 1.3319 / 1.3319 |
| mc777_131 | 0.15 | 0.8596 | 0.8574 / 0.8606 / 0.8606 / 0.8617 | 0.3047 (1.855) | 0.302 / 0.305 / 0.305 / 0.306 | 1.3323 | 1.3297 / 1.3324 / 1.3319 / 1.3319 |
| mc777_131 | 0.3 | 0.8596 | 0.8574 / 0.8606 / 0.8606 / 0.8617 | **0.2203** (2.138) | 0.218 / 0.221 / 0.221 / 0.222 | 1.3323 | 1.3297 / 1.3324 / 1.3319 / 1.3319 |
| mc777_95 | 0.05 | 0.9088 | 0.9148 / 0.9178 / 0.9164 / 0.9164 | 0.3845 (1.749) | 0.39 / 0.393 / 0.392 / 0.392 | 1.2404 | 1.2377 / 1.2428 / 1.2407 / 1.2407 |
| mc777_95 | 0.15 | 0.9088 | 0.9148 / 0.9178 / 0.9164 / 0.9164 | 0.3237 (1.952) | 0.329 / 0.332 / 0.331 / 0.331 | 1.2404 | 1.2377 / 1.2428 / 1.2407 / 1.2407 |
| mc777_95 | 0.3 | 0.9088 | 0.9148 / 0.9178 / 0.9164 / 0.9164 | **0.2356** (2.247) | 0.242 / 0.245 / 0.243 / 0.243 | 1.2404 | 1.2377 / 1.2428 / 1.2407 / 1.2407 |
| mc777_193 | 0.05 | 0.8929 | 0.8943 / 0.8943 / 0.8954 / 0.8954 | 0.3795 (1.711) | 0.382 / 0.382 / 0.383 / 0.383 | 1.3051 | 1.3035 / 1.3045 / 1.3056 / 1.3056 |
| mc777_193 | 0.15 | 0.8929 | 0.8943 / 0.8943 / 0.8954 / 0.8954 | 0.3214 (1.905) | 0.324 / 0.324 / 0.325 / 0.325 | 1.3051 | 1.3035 / 1.3045 / 1.3056 / 1.3056 |
| mc777_193 | 0.3 | 0.8929 | 0.8943 / 0.8943 / 0.8954 / 0.8954 | **0.2372** (2.187) | 0.239 / 0.239 / 0.24 / 0.24 | 1.3051 | 1.3035 / 1.3045 / 1.3056 / 1.3056 |

- The true-feature distances are bit-identical at k = 1 and k = 4 in the 8 (case, μ) run at both. R3_true is the as-machined flat land: 0.880 mm nominal
  (`st_engagement_mm` 0.88), 0.846–0.909 mm on the instances.
- The R4 minimum sits at the window edge (0.5 × break) in all 24, on the flat (`face`), as D10 intends.
- Check minus true, R4 at k = 1: −0.003 to +0.006 mm. Mostly optimistic; it can hide a FAIL (mc777_102 μ 0.15:
  check 0.303, true 0.2975) and can show one that is not there by a hair (none here).
- R1 and R3 pass on either measure in all 24.

**Parked** (`ops/parked/TRIG-11-corner-measure.md`, not a task state; restated in the rework with three options and
the converged numbers, 8.7 point 5): keep the vertex measure on the converged export (delivered), adopt the
true-feature distance (its exact limit), or keep the vertex measure on the k = 1 export (before the rework).

### 8.5 R14 on the new geometry: solver step, half, quarter

`python docs/trigger_v3/convergence_study.py audit_out/trig11/conv_step.json 4 step`: nominal + the 7 instances × 3 μ
= the worst 20 and 4 more, at the preset step (0.05 mm / 0.125°), half and quarter.

| case | mu | break deg (three levels) | spread deg | R3 mm | spread | R4 mm | spread | hold deg spread | pull N spread |
|---|---|---|---|---|---|---|---|---|---|
| nominal | 0.05 | 3.377686 / 3.377686 / 3.377686 | 0.000000 | 0.881 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| nominal | 0.15 | 3.759033 / 3.759033 / 3.759033 | 0.000000 | 0.881 | 0.0e+00 | 0.32 | 0.000 | 0.000 | 0.00 |
| nominal | 0.3 | 4.310547 / 4.310547 / 4.310547 | 0.000000 | 0.881 | 0.0e+00 | 0.237 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.05 | 3.378418 / 3.378418 / 3.378418 | 0.000000 | 0.881 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.15 | 3.760498 / 3.760498 / 3.760498 | 0.000000 | 0.881 | 0.0e+00 | 0.32 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.3 | 4.313232 / 4.313232 / 4.313232 | 0.000000 | 0.881 | 0.0e+00 | 0.237 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.05 | 3.289795 / 3.289795 / 3.289795 | 0.000000 | 0.853 | 0.0e+00 | 0.359 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.15 | 3.700684 / 3.700684 / 3.700684 | 0.000000 | 0.853 | 0.0e+00 | 0.297 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.3 | 4.296387 / 4.296387 / 4.296387 | 0.000000 | 0.853 | 0.0e+00 | 0.208 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.05 | 3.334473 / 3.334473 / 3.334473 | 0.000000 | 0.866 | 0.0e+00 | 0.365 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.15 | 3.745850 / 3.745850 / 3.745850 | 0.000000 | 0.866 | 0.0e+00 | 0.303 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.3 | 4.342041 / 4.342041 / 4.342041 | 0.000000 | 0.866 | 0.0e+00 | 0.214 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.05 | 3.418457 / 3.418457 / 3.418457 | 0.000000 | 0.891 | 0.0e+00 | 0.378 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.15 | 3.828857 / 3.828857 / 3.828857 | 0.000000 | 0.891 | 0.0e+00 | 0.317 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.3 | 4.424072 / 4.424072 / 4.424072 | 0.000000 | 0.891 | 0.0e+00 | 0.228 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.05 | 3.318359 / 3.318359 / 3.318359 | 0.000000 | 0.857 | 0.0e+00 | 0.361 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.15 | 3.709717 / 3.709717 / 3.709717 | 0.000000 | 0.857 | 0.0e+00 | 0.302 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.3 | 4.276123 / 4.276123 / 4.276123 | 0.000000 | 0.857 | 0.0e+00 | 0.218 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.05 | 3.497559 / 3.497559 / 3.497559 | 0.000000 | 0.915 | 0.0e+00 | 0.39 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.15 | 3.904541 / 3.904541 / 3.904541 | 0.000000 | 0.915 | 0.0e+00 | 0.329 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.3 | 4.494873 / 4.494873 / 4.494873 | 0.000000 | 0.915 | 0.0e+00 | 0.242 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.05 | 3.421631 / 3.421631 / 3.421631 | 0.000000 | 0.894 | 0.0e+00 | 0.382 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.15 | 3.810547 / 3.810547 / 3.810547 | 0.000000 | 0.894 | 0.0e+00 | 0.324 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.3 | 4.374023 / 4.374023 / 4.374023 | 0.000000 | 0.894 | 0.0e+00 | 0.239 | 0.000 | 0.000 | 0.00 |

Largest spread over 24 (case, mu): break_deg 0, R3_mm 0, R4_mm 0, hold_deg 0, pull_N 0
Sear-trigger contact model in these runs: exact; poses that fell back to polygons: 0.
Nut-sear contact model in these runs: exact; poses that fell back to polygons: 0.

**0 of 24 (case, μ) differ**: break, R3, R4, hold and pull identical at the three steps (the TRIG-01 result holds).

Every internal increment ×1, ½, ¼ (`python docs/trigger_v3/convergence_study.py audit_out/trig11/conv_internal.json 4 internal`;
the break lattice itself is refined, so one coarse step, 0.000244°, is the resolution):

| case | mu | break deg (three levels) | spread deg | R3 mm | spread | R4 mm | spread | hold deg spread | pull N spread |
|---|---|---|---|---|---|---|---|---|---|
| nominal | 0.05 | 3.377686 / 3.377563 / 3.377502 | 0.000183 | 0.881 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| nominal | 0.15 | 3.759033 / 3.758911 / 3.758911 | 0.000122 | 0.881 | 0.0e+00 | 0.32 | 0.000 | 0.000 | 0.00 |
| nominal | 0.3 | 4.310547 / 4.310425 / 4.310364 | 0.000183 | 0.881 | 0.0e+00 | 0.237 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.05 | 3.378418 / 3.378418 / 3.378357 | 0.000061 | 0.881 | 0.0e+00 | 0.377 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.15 | 3.760498 / 3.760376 / 3.760315 | 0.000183 | 0.881 | 0.0e+00 | 0.32 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.3 | 4.313232 / 4.313110 / 4.313049 | 0.000183 | 0.881 | 0.0e+00 | 0.237 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.05 | 3.289795 / 3.289795 / 3.289734 | 0.000061 | 0.853 | 0.0e+00 | 0.359 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.15 | 3.700684 / 3.700684 / 3.700623 | 0.000061 | 0.853 | 0.0e+00 | 0.297 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.3 | 4.296387 / 4.296265 / 4.296265 | 0.000122 | 0.853 | 0.0e+00 | 0.208 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.05 | 3.334473 / 3.334351 / 3.334290 | 0.000183 | 0.866 | 0.0e+00 | 0.365 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.15 | 3.745850 / 3.745728 / 3.745667 | 0.000183 | 0.866 | 0.0e+00 | 0.303 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.3 | 4.342041 / 4.342041 / 4.342041 | 0.000000 | 0.866 | 0.0e+00 | 0.214 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.05 | 3.418457 / 3.418457 / 3.418396 | 0.000061 | 0.891 | 0.0e+00 | 0.378 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.15 | 3.828857 / 3.828857 / 3.828857 | 0.000000 | 0.891 | 0.0e+00 | 0.317 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.3 | 4.424072 / 4.423950 / 4.423950 | 0.000122 | 0.891 | 0.0e+00 | 0.228 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.05 | 3.318359 / 3.318237 / 3.318237 | 0.000122 | 0.857 | 0.0e+00 | 0.361 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.15 | 3.709717 / 3.709595 / 3.709595 | 0.000122 | 0.857 | 0.0e+00 | 0.302 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.3 | 4.276123 / 4.276123 / 4.276062 | 0.000061 | 0.857 | 0.0e+00 | 0.218 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.05 | 3.497559 / 3.497437 / 3.497375 | 0.000183 | 0.915 | 0.0e+00 | 0.39 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.15 | 3.904541 / 3.904541 / 3.904541 | 0.000000 | 0.915 | 0.0e+00 | 0.329 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.3 | 4.494873 / 4.494873 / 4.494812 | 0.000061 | 0.915 | 0.0e+00 | 0.242 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.05 | 3.421631 / 3.421509 / 3.421509 | 0.000122 | 0.894 | 0.0e+00 | 0.382 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.15 | 3.810547 / 3.810547 / 3.810486 | 0.000061 | 0.894 | 0.0e+00 | 0.324 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.3 | 4.374023 / 4.373901 / 4.373901 | 0.000122 | 0.894 | 0.0e+00 | 0.239 | 0.000 | 0.000 | 0.00 |

Largest spread over 24 (case, mu): break_deg 0.000183105, R3_mm 0, R4_mm 0, hold_deg 0, pull_N 0
Sear-trigger contact model in these runs: exact; poses that fell back to polygons: 0.
Nut-sear contact model in these runs: exact; poses that fell back to polygons: 0.

**24 of 24 within one coarse break-lattice step** (largest 0.000183°). mc777_55 at μ 0.15, the one TRIG-01 miss
(3.7051 → 3.6965°), now reads 3.700684 / 3.700684 / 3.700623°. Test: `test_trig11.py::test_mc777_55_break_independent_of_internal_increments`.

### 8.6 Rules on the converged geometry (values, not fixed here: TRIG-02 / TRIG-04 / TRIG-07)

Twin checks at the preset step, from the internal-increment study at ×1
(`python docs/trigger_v3/convergence_tables.py fails=audit_out/trig11/conv_internal.json`, 517 N):

| case | mu | break deg | R3 mm | R4 mm | pull N | failing checks (value) |
|---|---|---|---|---|---|---|
| nominal | 0.05 | 3.378 | 0.881 | 0.377 | 18.15 | none |
| nominal | 0.15 | 3.759 | 0.881 | 0.32 | 27.14 | none |
| nominal | 0.3 | 4.311 | 0.881 | 0.237 | 36.67 | latch_corner_contact (0.237); R7 break outside 2-4 deg (4.311) |
| pivot_nut[z]-0.048 | 0.05 | 3.378 | 0.881 | 0.377 | 18.06 | none |
| pivot_nut[z]-0.048 | 0.15 | 3.760 | 0.881 | 0.32 | 26.93 | none |
| pivot_nut[z]-0.048 | 0.3 | 4.313 | 0.881 | 0.237 | 36.18 | latch_corner_contact (0.237); R7 break outside 2-4 deg (4.313) |
| mc777_55 | 0.05 | 3.290 | 0.853 | 0.359 | 17.64 | none |
| mc777_55 | 0.15 | 3.701 | 0.853 | 0.297 | 26.37 | latch_corner_contact (0.297) |
| mc777_55 | 0.3 | 4.296 | 0.853 | 0.208 | 35.37 | latch_corner_contact (0.208); R7 break outside 2-4 deg (4.296) |
| mc777_102 | 0.05 | 3.334 | 0.866 | 0.365 | 17.53 | none |
| mc777_102 | 0.15 | 3.746 | 0.866 | 0.303 | 26.08 | none |
| mc777_102 | 0.3 | 4.342 | 0.866 | 0.214 | 34.81 | latch_corner_contact (0.214); R7 break outside 2-4 deg (4.342) |
| mc777_163 | 0.05 | 3.418 | 0.891 | 0.378 | 17.78 | none |
| mc777_163 | 0.15 | 3.829 | 0.891 | 0.317 | 26.4 | none |
| mc777_163 | 0.3 | 4.424 | 0.891 | 0.228 | 35.19 | latch_corner_contact (0.228); R7 break outside 2-4 deg (4.424) |
| mc777_131 | 0.05 | 3.318 | 0.857 | 0.361 | 17.96 | none |
| mc777_131 | 0.15 | 3.710 | 0.857 | 0.302 | 26.9 | none |
| mc777_131 | 0.3 | 4.276 | 0.857 | 0.218 | 36.31 | latch_corner_contact (0.218); R7 break outside 2-4 deg (4.276) |
| mc777_95 | 0.05 | 3.498 | 0.915 | 0.39 | 17.91 | none |
| mc777_95 | 0.15 | 3.905 | 0.915 | 0.329 | 26.49 | none |
| mc777_95 | 0.3 | 4.495 | 0.915 | 0.242 | 35.22 | latch_corner_contact (0.242); R7 break outside 2-4 deg (4.495) |
| mc777_193 | 0.05 | 3.422 | 0.894 | 0.382 | 17.77 | none |
| mc777_193 | 0.15 | 3.811 | 0.894 | 0.324 | 26.36 | none |
| mc777_193 | 0.3 | 4.374 | 0.894 | 0.239 | 35.14 | latch_corner_contact (0.239); R7 break outside 2-4 deg (4.374) |

Summary of what fails, every value `simulated`:

| rule | where | value (check's measure) | value on the true features (8.4) |
|---|---|---|---|
| R7 break 2–4° | μ 0.30, nominal and all 7 instances | 4.276–4.495° (nominal 4.311°) | same (the break does not use the corner measure) |
| R4 ≥ 0.3 mm (`latch_corner_contact`) | μ 0.30, nominal and all 7 instances | 0.208–0.242 mm (nominal 0.237) | 0.202–0.237 mm (nominal 0.236) |
| R4 ≥ 0.3 mm | μ 0.15, mc777_55 | 0.297 mm | 0.291 mm |
| R4 ≥ 0.3 mm | μ 0.15, mc777_102 | 0.303 mm (PASS at k = 1, FAIL at k = 8: 0.296) | **0.2975 mm: FAIL** |
| R8 pull, contact statics (not the reported legacy value; TRIG-01 section 7) | nominal, trigger at 0° | reported (legacy) 27.14 N at μ 0.15, 36.67 N at μ 0.30: PASS | statics 33.45 N at μ 0.15 (limit 30), 57.95 N at μ 0.30 (limit 45): FAIL |

R8 statics: `python docs/trigger_v3/pull_models.py 0,1,2,3,3.5` (`audit_out/trig11/pull_models.log`): finger force
at 0 / 1 / 2 / 3 / 3.5°, statics vs legacy: μ 0.05 19.32 / 17.37 / 15.40 / 11.84 / −3.59 against 18.15 / 16.36 /
14.54 / 11.26 / 0.00 N; μ 0.15 33.45 / 31.31 / 29.16 / 25.24 / 6.93 against 27.14 / 25.53 / 23.88 / 20.81 / 6.93 N;
μ 0.30 57.95 / 55.44 / 52.89 / 48.26 / 18.62 against 36.67 / 35.35 / 33.95 / 31.20 / 18.62 N. The disagreement
TRIG-01 reported stands (SUP-1796079103, for TRIG-04); the reported pull is still the legacy one.

Not computed here: the 600 N runs (B5), the B1 midarm eye, R9 Hertz on the edge break (B2). Those belong to their own
tasks; nothing in this task changes their geometry.

At μ 0.05 everything passes in these 8 geometries. At μ 0.15 two of the 7 instances fail R4 on the true
features (mc777_55 0.291, mc777_102 0.2975); nominal passes (0.318). The dry contact (μ 0.30) fails R4 and R7
everywhere: the release relies on oil (first lines of the TRIG-10 handoff).

Compared with TRIG-01 (section 6, faceted nut–sear contact), the exact contact moves the break by +0.0015 to
+0.004° (nominal 3.376 / 3.757 / 4.307 → 3.378 / 3.759 / 4.311°; mc777_55 at μ 0.15 3.705 → 3.701°), the reported
pull by −0.2 to −0.6 N (nominal 18.36 / 27.51 / 37.28 → 18.15 / 27.14 / 36.67 N), latched N_ns by −0.6 %
(727.6 / 753.1 / 794.9 → 723.5 / 748.6 / 789.8 N) and N_st by −1.5 % (237.1 / 218.2 / 186.4 → 233.7 / 214.8 /
183.0 N): the faceted contact point sat on a dowel vertex up to 0.05 mm off the true tangent point. R3 and
R4 as the check measures them do not move by more than 0.001 mm.

### 8.7 TRIG-11 rework (audit #1): the corner measure on a converged export

Audit #1 (`ops/audits/TRIG-11.1.md`, finding 1) asked for R1 / R3 / R4 converged without changing any measure, for
example by a converged export, and showed k = 8 / 16 / 32 stable on nominal and mc777_102. This section runs that on
all 24 (case, μ), finds why the vertex measure moves, and delivers an export on which it has stopped moving.
No check definition, corner window (30° in 0.25 mm), threshold or D10 window was changed. Outputs:
`audit_out/trig11r/` (git-ignored).

**1. The TRIG-01 refinement (QS × k, SIMPLIFY_MM / k) does not converge the vertex measure on all 24.**
`python docs/trigger_v3/facet_study.py audit_out/trig11r/facet_8_16_32.json 4 worst 1,8,16,32 mech` (96 runs;
table `python docs/trigger_v3/convergence_tables.py facet=audit_out/trig11r/facet_8_16_32.json`). Break, hold, pull
and N_ns: **spread 0 at k = 1 / 8 / 16 / 32 in 24 of 24**, both contacts exact, 0 fallback poses. R3 / R4 (the
check's value before rounding) at k = 8 / 16 / 32:

| case (all three μ move together) | R3 mm, k = 1 / 8 / 16 / 32 | R4 at μ 0.15, k = 1 / 8 / 16 / 32 |
|---|---|---|
| nominal | 0.8813 / 0.8829 / 0.8829 / 0.8827 | 0.3201 / 0.3217 / 0.3217 / 0.3215 |
| mc777_102 | 0.8660 / 0.8590 / 0.8590 / 0.8590 | 0.3033 / 0.2963 / 0.2963 / 0.2963 |
| mc777_55 | 0.8526 / 0.8543 / **0.8457 / 0.8457** | 0.2974 / 0.2990 / **0.2904 / 0.2904** |
| mc777_163 | 0.8915 / 0.8931 / 0.8924 / **0.8846** | 0.3166 / 0.3183 / 0.3175 / **0.3097** |
| mc777_95 | 0.9148 / 0.9164 / 0.9156 / **0.9083** | 0.3292 / 0.3308 / 0.3300 / **0.3227** |

The audit's two cases are stable from k = 8, as it found. Three other instances jump by 0.0073–0.0086 mm after
k = 8 (largest spread over k = 8 / 16 / 32: 0.0086 mm, against the 0.001 mm tolerance). The earlier report's claim that a finer export "would not stop the vertex measure
moving" was right for this refinement but was stated without these numbers. The audit's other premise, that the
move is a definitional offset, is wrong: see point 2.

**2. Why it moves.** The measure is the distance to the nearest outline vertex where the outline turns ≥ 30° within
0.25 mm. On an edge break of radius r ≤ 0.5 × 0.25 / radians(30°) = 0.239 mm (all of them here: 0.1 nominal, up to
0.19 as built) the vertex at the tangent point already has ≥ 30° of arc inside its half window, so the limit of the
measure is the distance to the tangent point: the true-feature distance of section 8.4. The export's
Douglas–Peucker simplification (chord tolerance SIMPLIFY_MM / k) removes vertices whose deviation from the chord is
below the tolerance. Near a tangent point that deviation is about r·θ² for a segment angle θ, which is below the
tolerance at every k of that refinement, so the first vertex kept on the arc lands at a different place on the arc at
each k. Holding the poses fixed (mc777_55 μ 0.15, `C:\PX2work\run\TRIG.scratch\measure_res.py`): QS × 8 with chord
tolerance / 8 gives R4 0.29901, and the same QS × 8 with tolerance / 64, / 512 or 1e-7 mm gives 0.29042.

**3. The export the twin now reads the corner measure on.** `sim.CORNER_EXPORT_K = 16`: the generator's own export of
the spec's parameters with QS × 16 segments and chord tolerance SIMPLIFY_MM / 16² (1.2e-5 mm), same pivots
(`sim._corner_geometry`; about 3000 vertices per part instead of 200–270). The mechanics stay on the spec file
(`sim.EXPORT_FACET_K = 1`): point 1 shows them identical at every k. The spec's outlines are used only if they are the
generator's k = 1 export of those parameters (checked to 1e-6 mm); a spec that cannot be refined (CAD polygons,
frozen presets) keeps the measure on its own outlines (`corner_export_source` says which). New output fields, all
unrounded: `corner_R1_latch_mm`, `corner_R3_latch_mm`, `corner_R4_mm`, `corner_R1_window_mm`, with
`corner_export_facet_k` / `corner_export_source`. `convex_corner_points` now locates each vertex's window with
`searchsorted` and sums the same turns in the same order. The result is bit-identical to the all-pairs version (test
on 18 outlines × 3 placements). This was needed for 3000-vertex outlines.

`python docs/trigger_v3/facet_study.py audit_out/trig11r/corner_8_16_32_64.json 4 worst 8,16,32,64 corner` (96 runs;
table `python docs/trigger_v3/convergence_tables.py facet=audit_out/trig11r/corner_8_16_32_64.json`). Break, hold, pull,
N_ns spread 0. The delivered k = 16, and its deviation when the corner export is refined twice more (k = 32, 64);
"R4 true" from section 8.4; "R4 check k = 1" is what the twin reported before this rework:

| case | mu | R3 mm k = 16 (Δ at 32 / 64) | R4 mm k = 16 (Δ at 32 / 64) | R1 mm k = 16 (Δ at 32 / 64) | R4 true | R4 check k = 1 | R4 k = 1 / k = 16 |
|---|---|---|---|---|---|---|---|
| nominal | 0.05 | 0.8793 (+0.0000 / +0.0007) | 0.3750 (+0.0000 / +0.0007) | 1.3448 (-0.0000 / +0.0001) | 0.3750 | 0.3770 | PASS / PASS |
| nominal | 0.15 | 0.8793 (+0.0000 / +0.0007) | 0.3180 (+0.0000 / +0.0007) | 1.3448 (-0.0000 / +0.0001) | 0.3181 | 0.3201 | PASS / PASS |
| nominal | 0.3 | 0.8793 (+0.0000 / +0.0007) | 0.2351 (+0.0000 / +0.0007) | 1.3448 (-0.0000 / +0.0001) | 0.2360 | 0.2371 | FAIL / FAIL |
| pivot_nut[z]-0.048 | 0.05 | 0.8793 (+0.0000 / +0.0007) | 0.3749 (+0.0000 / +0.0007) | 1.3516 (-0.0000 / +0.0001) | 0.3749 | 0.3769 | PASS / PASS |
| pivot_nut[z]-0.048 | 0.15 | 0.8793 (+0.0000 / +0.0007) | 0.3178 (+0.0000 / +0.0007) | 1.3516 (-0.0000 / +0.0001) | 0.3179 | 0.3199 | PASS / PASS |
| pivot_nut[z]-0.048 | 0.3 | 0.8793 (+0.0000 / +0.0007) | 0.2347 (+0.0000 / +0.0007) | 1.3516 (-0.0000 / +0.0001) | 0.2356 | 0.2367 | FAIL / FAIL |
| mc777_55 | 0.05 | 0.8457 (**+0.0012 / +0.0006**) | 0.3521 (**+0.0012 / +0.0006**) | 1.2625 (+0.0004 / +0.0002) | 0.3528 | 0.3591 | PASS / PASS |
| mc777_55 | 0.15 | 0.8457 (**+0.0012 / +0.0006**) | 0.2904 (**+0.0012 / +0.0006**) | 1.2625 (+0.0004 / +0.0002) | 0.2914 | 0.2974 | FAIL / FAIL |
| mc777_55 | 0.3 | 0.8457 (**+0.0012 / +0.0006**) | 0.2015 (**+0.0012 / +0.0006**) | 1.2625 (+0.0004 / +0.0002) | 0.2024 | 0.2085 | FAIL / FAIL |
| mc777_102 | 0.05 | 0.8590 (+0.0000 / +0.0010) | 0.3582 (+0.0000 / +0.0010) | 1.2257 (**+0.0016 / +0.0008**) | 0.3590 | 0.3652 | PASS / PASS |
| mc777_102 | 0.15 | 0.8590 (+0.0000 / +0.0010) | 0.2963 (+0.0000 / +0.0010) | 1.2257 (**+0.0016 / +0.0008**) | 0.2975 | 0.3033 | PASS / FAIL |
| mc777_102 | 0.3 | 0.8590 (+0.0000 / +0.0010) | 0.2073 (+0.0000 / +0.0010) | 1.2257 (**+0.0016 / +0.0008**) | 0.2084 | 0.2143 | FAIL / FAIL |
| mc777_163 | 0.05 | 0.8846 (+0.0000 / +0.0000) | 0.3711 (+0.0000 / +0.0000) | 1.2536 (+0.0004 / +0.0002) | 0.3721 | 0.3780 | PASS / PASS |
| mc777_163 | 0.15 | 0.8846 (+0.0000 / +0.0000) | 0.3097 (+0.0000 / +0.0000) | 1.2536 (+0.0004 / +0.0002) | 0.3108 | 0.3166 | PASS / PASS |
| mc777_163 | 0.3 | 0.8846 (+0.0000 / +0.0000) | 0.2215 (+0.0000 / +0.0000) | 1.2536 (+0.0004 / +0.0002) | 0.2218 | 0.2284 | FAIL / FAIL |
| mc777_131 | 0.05 | 0.8590 (+0.0000 / +0.0000) | 0.3623 (+0.0000 / +0.0000) | 1.3319 (+0.0000 / +0.0001) | 0.3631 | 0.3607 | PASS / PASS |
| mc777_131 | 0.15 | 0.8590 (+0.0000 / +0.0000) | 0.3038 (+0.0000 / +0.0000) | 1.3319 (+0.0000 / +0.0001) | 0.3047 | 0.3022 | PASS / PASS |
| mc777_131 | 0.3 | 0.8590 (+0.0000 / +0.0000) | 0.2197 (+0.0000 / +0.0000) | 1.3319 (+0.0000 / +0.0001) | 0.2203 | 0.2181 | FAIL / FAIL |
| mc777_95 | 0.05 | 0.9083 (+0.0000 / +0.0009) | 0.3835 (+0.0000 / +0.0009) | 1.2407 (+0.0004 / +0.0007) | 0.3845 | 0.3900 | PASS / PASS |
| mc777_95 | 0.15 | 0.9083 (+0.0000 / +0.0009) | 0.3227 (+0.0000 / +0.0009) | 1.2407 (+0.0004 / +0.0007) | 0.3237 | 0.3292 | PASS / PASS |
| mc777_95 | 0.3 | 0.9083 (+0.0000 / +0.0009) | 0.2354 (+0.0000 / +0.0009) | 1.2407 (+0.0004 / +0.0007) | 0.2356 | 0.2419 | FAIL / FAIL |
| mc777_193 | 0.05 | 0.8918 (+0.0000 / +0.0000) | 0.3790 (+0.0000 / +0.0000) | 1.3055 (+0.0008 / +0.0001) | 0.3795 | 0.3815 | PASS / PASS |
| mc777_193 | 0.15 | 0.8918 (+0.0000 / +0.0000) | 0.3210 (+0.0000 / +0.0000) | 1.3055 (+0.0008 / +0.0001) | 0.3214 | 0.3235 | PASS / PASS |
| mc777_193 | 0.3 | 0.8918 (+0.0000 / +0.0000) | 0.2368 (+0.0000 / +0.0000) | 1.3055 (+0.0008 / +0.0001) | 0.2372 | 0.2393 | FAIL / FAIL |

Bold: a change larger than the 0.001 mm tolerance.

**Against the stated 0.001 mm tolerance (8.3):**
- 18 of 24 (case, μ) meet it for R1, R3 and R4 at k = 16 against both k = 32 and k = 64.
- **6 of 24 do not, by up to 0.0006 mm.** mc777_55 (all μ): R3 / R4 +0.0012 at k = 32, +0.0006 at k = 64.
  mc777_102 (all μ): R1 +0.0016 / +0.0008; R3 / R4 meet it (+0.0010 at k = 64).
- These six moves are not a drift, because they reverse between k = 32 and 64.
- They are not the simplification either. With no simplification at all (chord tolerance 1e-9 mm, poses held
  fixed), mc777_102 μ 0.15 reads R4 0.29789 at QS × 4, × 8 and × 16, and 0.29671 at × 32. mc777_55 reads 0.29042
  at × 4 / 8 / 16 and 0.29080 at × 32.
- The vertex measure keeps a residual of about 1–2 µm from where the generator's buffer operations place arc
  vertices. No finer export removed it in these tests.
- The tolerance stays 0.001 mm (it was set from the margins before these runs and is not changed now). These six
  are reported as misses.

What the residual does not change:
- PASS / FAIL of R1, R3 and R4 is the same at k = 16, 32 and 64 in all 24.
- The smallest R4 margin on the delivered export is 0.0037 mm (mc777_102 μ 0.15: 0.2963), and the largest residual
  is 0.0016 mm.
- The k = 16 value sits 0.0000–0.0012 mm **below** the true-feature R4 in all 24, so the error is on the
  conservative side.
- R1's largest residual is 0.0016 mm, against a margin of 0.226 mm.

**4. What changes for the rules:**
- mc777_102 at μ 0.15 now FAILs R4 in the twin's own check: 0.2963 (the check reports 0.296). It used to report a
  PASS at 0.303.
- R4 at μ 0.30 (0.2015–0.2368 mm, nominal 0.2351) and mc777_55 at μ 0.15 (0.2904) still fail.
- From k = 1 to the delivered export, R3 / R4 move by −0.0070 to +0.0016 mm and R1 by −0.0032 to +0.0032 mm.
- R3 is 0.8457–0.9083 mm (rule 0.8–1.0), and nominal reads 0.8793.
- R1 is 1.2257–1.3516 mm (rule ≥ 1.0).
- No rule changes from PASS to FAIL or back except mc777_102 μ 0.15 R4.

**5. Alternatives, compared on the same 24 (case, μ):**

| export / measure | R4 / R3 converged? | mc777_102 μ 0.15 R4 | cost per run (Winder, loaded) | changes a measure? |
|---|---|---|---|---|
| a. spec export k = 1 (before this rework) | no: 0.017 mm over k = 1–8 | 0.303 PASS (wrong) | mean 25.5 s | no |
| b. QS × 8, SIMPLIFY / 8 (audit's suggestion) | no: 0.0086 mm over k = 8–32 on mc777_55 / 163 / 95 | 0.296 FAIL | mean 42.3 s | no |
| **c. corner export QS × 16, SIMPLIFY / 256 (delivered)** | to 0.0012 (R3 / R4), 0.0016 (R1); 18 of 24 within 0.001 | **0.2963 FAIL** | mean 34.2 s | **no** |
| d. true-feature distance (parked, `true_corner_distance.py`) | exact: identical at every k | 0.2975 FAIL | not timed in the twin (a separate script) | yes: needs Gabriel |

Pick: c. It is the only option that converges the check's own measure without changing it. Its residual is below
every margin and on the conservative side. Option d is the measure's limit computed exactly; whether to adopt it
stays with Gabriel (`ops/parked/TRIG-11-corner-measure.md`, restated with these three options).

Tests: `test_trig11.py::test_corner_measure_converged_on_the_delivered_export` (mc777_55 μ 0.15, k = 16 against 64:
R1, R3 and R4 within 0.001 mm, break within 0.001°). `::test_corner_points_identical_to_all_pairs` checks the fast
corner search. `::test_exact_contact_does_not_depend_on_the_facets` now uses the stated 0.001° (was 0.005°).
`::test_spec_whose_outlines_are_not_the_generators_is_not_refined` checks that a spec whose outlines are not the
generator's is not refined.

### 8.8 Rework: R14 and the rule list on the delivered export

`python docs/trigger_v3/convergence_study.py audit_out/trig11r/conv_step.json 4 step` (72 runs, mechanics on the spec
file, corner measure on `CORNER_EXPORT_K = 16`; R1 / R3 / R4 from the sim's unrounded corner outputs). Step, half and
quarter step:

### Solver step: preset (0.05 mm / 0.125 deg), half, quarter

| case | mu | break deg (three levels) | spread deg | R3 mm | spread | R4 mm | spread | hold deg spread | pull N spread |
|---|---|---|---|---|---|---|---|---|---|
| nominal | 0.05 | 3.377686 / 3.377686 / 3.377686 | 0.000000 | 0.879 | 0.0e+00 | 0.375 | 0.000 | 0.000 | 0.00 |
| nominal | 0.15 | 3.759033 / 3.759033 / 3.759033 | 0.000000 | 0.879 | 0.0e+00 | 0.318 | 0.000 | 0.000 | 0.00 |
| nominal | 0.3 | 4.310547 / 4.310547 / 4.310547 | 0.000000 | 0.879 | 0.0e+00 | 0.235 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.05 | 3.378418 / 3.378418 / 3.378418 | 0.000000 | 0.879 | 0.0e+00 | 0.375 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.15 | 3.760498 / 3.760498 / 3.760498 | 0.000000 | 0.879 | 0.0e+00 | 0.318 | 0.000 | 0.000 | 0.00 |
| pivot_nut[z]-0.048 | 0.3 | 4.313232 / 4.313232 / 4.313232 | 0.000000 | 0.879 | 0.0e+00 | 0.235 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.05 | 3.289795 / 3.289795 / 3.289795 | 0.000000 | 0.846 | 0.0e+00 | 0.352 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.15 | 3.700684 / 3.700684 / 3.700684 | 0.000000 | 0.846 | 0.0e+00 | 0.29 | 0.000 | 0.000 | 0.00 |
| mc777_55 | 0.3 | 4.296387 / 4.296387 / 4.296387 | 0.000000 | 0.846 | 0.0e+00 | 0.202 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.05 | 3.334473 / 3.334473 / 3.334473 | 0.000000 | 0.859 | 0.0e+00 | 0.358 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.15 | 3.745850 / 3.745850 / 3.745850 | 0.000000 | 0.859 | 0.0e+00 | 0.296 | 0.000 | 0.000 | 0.00 |
| mc777_102 | 0.3 | 4.342041 / 4.342041 / 4.342041 | 0.000000 | 0.859 | 0.0e+00 | 0.207 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.05 | 3.418457 / 3.418457 / 3.418457 | 0.000000 | 0.885 | 0.0e+00 | 0.371 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.15 | 3.828857 / 3.828857 / 3.828857 | 0.000000 | 0.885 | 0.0e+00 | 0.31 | 0.000 | 0.000 | 0.00 |
| mc777_163 | 0.3 | 4.424072 / 4.424072 / 4.424072 | 0.000000 | 0.885 | 0.0e+00 | 0.222 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.05 | 3.318359 / 3.318359 / 3.318359 | 0.000000 | 0.859 | 0.0e+00 | 0.362 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.15 | 3.709717 / 3.709717 / 3.709717 | 0.000000 | 0.859 | 0.0e+00 | 0.304 | 0.000 | 0.000 | 0.00 |
| mc777_131 | 0.3 | 4.276123 / 4.276123 / 4.276123 | 0.000000 | 0.859 | 0.0e+00 | 0.22 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.05 | 3.497559 / 3.497559 / 3.497559 | 0.000000 | 0.908 | 0.0e+00 | 0.384 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.15 | 3.904541 / 3.904541 / 3.904541 | 0.000000 | 0.908 | 0.0e+00 | 0.323 | 0.000 | 0.000 | 0.00 |
| mc777_95 | 0.3 | 4.494873 / 4.494873 / 4.494873 | 0.000000 | 0.908 | 0.0e+00 | 0.235 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.05 | 3.421631 / 3.421631 / 3.421631 | 0.000000 | 0.892 | 0.0e+00 | 0.379 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.15 | 3.810547 / 3.810547 / 3.810547 | 0.000000 | 0.892 | 0.0e+00 | 0.321 | 0.000 | 0.000 | 0.00 |
| mc777_193 | 0.3 | 4.374023 / 4.374023 / 4.374023 | 0.000000 | 0.892 | 0.0e+00 | 0.237 | 0.000 | 0.000 | 0.00 |

Largest spread over 24 (case, mu): break_deg 0, R3_mm 0, R4_mm 0, hold_deg 0, pull_N 0
Sear-trigger contact model in these runs: exact; poses that fell back to polygons: 0.
Nut-sear contact model in these runs: exact; poses that fell back to polygons: 0.

**0 of 24 (case, μ) differ** in break, R3, R1, hold, pull, N_ns and N_st. The largest R4 change is 0.000011 mm
(unrounded), and R1 in the window moves by up to 0.00011 mm. Both contacts are exact, with 0 fallback poses. R14 holds
on the delivered geometry.

Rules on the delivered export, at the preset step (`python docs/trigger_v3/convergence_tables.py
fails=audit_out/trig11r/conv_step.json`, 517 N):

| case | mu | break deg | R3 mm | R4 mm | pull N | failing checks (value) |
|---|---|---|---|---|---|---|
| nominal | 0.05 | 3.378 | 0.879 | 0.375 | 18.15 | none |
| nominal | 0.15 | 3.759 | 0.879 | 0.318 | 27.14 | none |
| nominal | 0.3 | 4.311 | 0.879 | 0.235 | 36.67 | latch_corner_contact (0.235); R7 break outside 2-4 deg (4.311) |
| pivot_nut[z]-0.048 | 0.05 | 3.378 | 0.879 | 0.375 | 18.06 | none |
| pivot_nut[z]-0.048 | 0.15 | 3.760 | 0.879 | 0.318 | 26.93 | none |
| pivot_nut[z]-0.048 | 0.3 | 4.313 | 0.879 | 0.235 | 36.18 | latch_corner_contact (0.235); R7 break outside 2-4 deg (4.313) |
| mc777_55 | 0.05 | 3.290 | 0.846 | 0.352 | 17.64 | none |
| mc777_55 | 0.15 | 3.701 | 0.846 | 0.29 | 26.37 | latch_corner_contact (0.29) |
| mc777_55 | 0.3 | 4.296 | 0.846 | 0.202 | 35.37 | latch_corner_contact (0.202); R7 break outside 2-4 deg (4.296) |
| mc777_102 | 0.05 | 3.334 | 0.859 | 0.358 | 17.53 | none |
| mc777_102 | 0.15 | 3.746 | 0.859 | 0.296 | 26.08 | latch_corner_contact (0.296) |
| mc777_102 | 0.3 | 4.342 | 0.859 | 0.207 | 34.81 | latch_corner_contact (0.207); R7 break outside 2-4 deg (4.342) |
| mc777_163 | 0.05 | 3.418 | 0.885 | 0.371 | 17.78 | none |
| mc777_163 | 0.15 | 3.829 | 0.885 | 0.31 | 26.4 | none |
| mc777_163 | 0.3 | 4.424 | 0.885 | 0.222 | 35.19 | latch_corner_contact (0.222); R7 break outside 2-4 deg (4.424) |
| mc777_131 | 0.05 | 3.318 | 0.859 | 0.362 | 17.96 | none |
| mc777_131 | 0.15 | 3.710 | 0.859 | 0.304 | 26.9 | none |
| mc777_131 | 0.3 | 4.276 | 0.859 | 0.22 | 36.31 | latch_corner_contact (0.22); R7 break outside 2-4 deg (4.276) |
| mc777_95 | 0.05 | 3.498 | 0.908 | 0.384 | 17.91 | none |
| mc777_95 | 0.15 | 3.905 | 0.908 | 0.323 | 26.49 | none |
| mc777_95 | 0.3 | 4.495 | 0.908 | 0.235 | 35.22 | latch_corner_contact (0.235); R7 break outside 2-4 deg (4.495) |
| mc777_193 | 0.05 | 3.422 | 0.892 | 0.379 | 17.77 | none |
| mc777_193 | 0.15 | 3.811 | 0.892 | 0.321 | 26.36 | none |
| mc777_193 | 0.3 | 4.374 | 0.892 | 0.237 | 35.14 | latch_corner_contact (0.237); R7 break outside 2-4 deg (4.374) |

Changes from 8.6:
- mc777_102 at μ 0.15 now FAILs R4 in the twin's own check (0.296). Before, the check passed it at 0.303 on the k = 1
  export.
- Every other PASS / FAIL is unchanged.
- R7 (break 4.276–4.495°) and R4 (0.202–0.237 mm) fail at μ 0.30 in all 8 geometries.
- R4 fails at μ 0.15 on mc777_55 (0.290) and mc777_102 (0.296).
- At μ 0.05 everything passes.
- The R8 contact-statics disagreement (8.6, SUP-1796079103) is unchanged.

The dry contact (μ 0.30) fails R4 and R7 everywhere, so the release relies on oil.

Look at the part: `python -m tools.latch_audit --preset trigger_v3_candidate --tool-r 1.0 --out audit_out/trig11r/audit`.
The render is unchanged from 8.1: the nose dowel is on the catch insert flat about 1.35 mm from the catch edge break,
and the tail dowel is at the start of the release edge break at pre-break. No geometry was changed in this task.

