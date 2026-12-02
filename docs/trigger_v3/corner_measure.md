# R1 / R3 / R4 measured on the true features (TRIG-20)

2026-12-02, TRIG lane, PC Winder, branch `task/TRIG-20`. All numbers `simulated` (2D latch twin, rigid parts, Coulomb
friction, quasi-static, 517 N at the nut). Nothing here is validated.

## 0. What changed, and on whose decision

Gabriel, 2026-12-01 10:29 (request SUP-1796117341, on `ops/parked/TRIG-11-corner-measure.md`): **option A** of his
reading = the true-feature distance (the restated note's option B, `docs/trigger_v3/true_corner_distance.py`). The
change is his, not the lane's. **The limits are not edited**: R1 ≥ 1.0 mm, R4 ≥ 0.3 mm (`sim.CORNER_CONTACT_MIN_MM`),
R3 0.8–1.0 mm, the D10 window (`R4_HELD_FRACTION` 0.5) and its window-edge interpolation are as they were. Only how the
distance is measured changes:

| | before (TRIG-11 merged) | now (TRIG-20) |
|---|---|---|
| measure | contact point to the nearest outline **vertex** on a convex corner (turn ≥ 30° within 0.25 mm), on the generator's export at `CORNER_EXPORT_K` 16 | distance **along the flat** (the blade's ground face, chain feature 0) from the exact contact point to the nearer tangent point where an edge break starts (`_ExactST.flat_distance`); 0 if the contact is on the break |
| R1 | nut–sear, latched `pull_away` frame (polygon pose) and the D10 window | nut catch face to the start of the catch edge break, at the trigger-pull frame at 0° (the statics pose) and over the window |
| R3 | sear–trigger, latched frame, trigger body vertices | blade face to the start of the release edge break, trigger-pull frame at 0° |
| R4 | minimum over the latched frame and held frames ≤ 0.5 × break, edge interpolated | same frames (held trigger-pull frames on the exact contact, \|gap\| ≤ 0.003 mm), same window, same interpolation; the sim samples the window edge exactly |
| where used | every spec | specs that carry the generator's contact features (`trigger_v3.contact_features`, kept by `_resolve_ns_exact` / `_resolve_st_exact`); specs without them (`cad_baseline`, `frozen_*`) keep the vertex measure |

Each run says which measure it used (`corner_measure_R1`, `corner_measure_R3_R4`: `true_feature` or `vertex`), and the
check's note says it in words. The vertex measure is still computed and reported beside it (`corner_vertex_R1_latch_mm`,
`corner_vertex_R3_latch_mm`, `corner_vertex_R4_mm`, `corner_vertex_R1_window_mm`, and which body's vertex governed).
Per frame: `corner_true_ns_mm` / `corner_true_st_mm` and where they were read (`<feature>:<end>`).

Both ends of the flat are measured, because the generator breaks both ends of each insert face; p1 (the release /
catch edge break) governs in every run here. The dowel side of each contact is a true circle (no edge); its body's
nearest vertex is 2.19 mm (sear tail side) and 6.48 mm (sear nose side) from the contacts on nominal, and the vertex
measure's governing body is the nut (R1) and the trigger (R4) in every run where it was computed.

Look at the part: `python -m tools.latch_audit --preset trigger_v3_candidate --tool-r 1.0 --out audit_out/trig20/audit`.
Geometry unchanged. At latch the nose dowel sits on the nut catch flat 1.345 mm from the catch edge break, the tail
dowel on the blade flat 0.880 mm from the release edge break; at pre-break (3.75°) the tail dowel is on the release
edge break (`corner_true_st_at` = `release_edge_break:off_flat`, distance 0), beyond the D10 window, as intended.
`latch_audit` now also reports `corner_measure` and per key frame `corner_true` (its windowed vertex figures keep
their meaning; its docstring no longer calls them the twin's rule).

## 1. Step independence (acceptance 2): k = 1 / 2 / 4 / 8, nominal and the worst 20

`python docs/trigger_v3/facet_study.py audit_out/trig20/facet_true_worst.json 4 worst 1,2,4,8 true`, tables
`python docs/trigger_v3/corner_measure_tables.py audit_out/trig20/facet_true_worst.json`. Mode `true`: the mechanics
export at QS × k, SIMPLIFY_MM / k (the TRIG-01 / TRIG-11 levels); the corner export stays at the delivered k = 16, so
the same run carries the vertex figure for section 2. 8 geometries × 3 μ = 24 (case, μ), 96 runs.

**Result: R1, R3, R4 on the true features are bit-identical at k = 1, 2, 4 and 8 in all 24 (spread 0), the break is
identical, no pose fell back to polygons.** (The vertex measure moved by up to 0.017 mm on the same levels, TRIG-11
section 8.2.)

| case | mu | break deg (each k) | R1 mm (each k) | R3 mm (each k) | R4 mm (each k) | spread R1 / R3 / R4 mm | measure |
|---|---|---|---|---|---|---|---|
| nominal | 0.05 | 3.377686 / 3.377686 / 3.377686 / 3.377686 | 1.345298 / 1.345298 / 1.345298 / 1.345298 | 0.879999 / 0.879999 / 0.879999 / 0.879999 | 0.374967 / 0.374967 / 0.374967 / 0.374967 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| nominal | 0.15 | 3.759033 / 3.759033 / 3.759033 / 3.759033 | 1.345298 / 1.345298 / 1.345298 / 1.345298 | 0.879999 / 0.879999 / 0.879999 / 0.879999 | 0.318148 / 0.318148 / 0.318148 / 0.318148 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| nominal | 0.3 | 4.310547 / 4.310547 / 4.310547 / 4.310547 | 1.345298 / 1.345298 / 1.345298 / 1.345298 | 0.879999 / 0.879999 / 0.879999 / 0.879999 | 0.235956 / 0.235956 / 0.235956 / 0.235956 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_102 | 0.05 | 3.334473 / 3.334473 / 3.334473 / 3.334473 | 1.225277 / 1.225277 / 1.225277 / 1.225277 | 0.859292 / 0.859292 / 0.859292 / 0.859292 | 0.358951 / 0.358951 / 0.358951 / 0.358951 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_102 | 0.15 | 3.745850 / 3.745850 / 3.745850 / 3.745850 | 1.225277 / 1.225277 / 1.225277 / 1.225277 | 0.859292 / 0.859292 / 0.859292 / 0.859292 | 0.297510 / 0.297510 / 0.297510 / 0.297510 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_102 | 0.3 | 4.342041 / 4.342041 / 4.342041 / 4.342041 | 1.225277 / 1.225277 / 1.225277 / 1.225277 | 0.859292 / 0.859292 / 0.859292 / 0.859292 | 0.208429 / 0.208429 / 0.208429 / 0.208429 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_131 | 0.05 | 3.318359 / 3.318359 / 3.318359 / 3.318359 | 1.332333 / 1.332333 / 1.332333 / 1.332333 | 0.859644 / 0.859644 / 0.859644 / 0.859644 | 0.363034 / 0.363034 / 0.363034 / 0.363034 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_131 | 0.15 | 3.709717 / 3.709717 / 3.709717 / 3.709717 | 1.332333 / 1.332333 / 1.332333 / 1.332333 | 0.859644 / 0.859644 / 0.859644 / 0.859644 | 0.304728 / 0.304728 / 0.304728 / 0.304728 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_131 | 0.3 | 4.276123 / 4.276123 / 4.276123 / 4.276123 | 1.332333 / 1.332333 / 1.332333 / 1.332333 | 0.859644 / 0.859644 / 0.859644 / 0.859644 | 0.220315 / 0.220315 / 0.220315 / 0.220315 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_163 | 0.05 | 3.418457 / 3.418457 / 3.418457 / 3.418457 | 1.254017 / 1.254017 / 1.254017 / 1.254017 | 0.884955 / 0.884955 / 0.884955 / 0.884955 | 0.372043 / 0.372043 / 0.372043 / 0.372043 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_163 | 0.15 | 3.828857 / 3.828857 / 3.828857 / 3.828857 | 1.254017 / 1.254017 / 1.254017 / 1.254017 | 0.884955 / 0.884955 / 0.884955 / 0.884955 | 0.310629 / 0.310629 / 0.310629 / 0.310629 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_163 | 0.3 | 4.424072 / 4.424072 / 4.424072 / 4.424072 | 1.254017 / 1.254017 / 1.254017 / 1.254017 | 0.884955 / 0.884955 / 0.884955 / 0.884955 | 0.221835 / 0.221835 / 0.221835 / 0.221835 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_193 | 0.05 | 3.421631 / 3.421631 / 3.421631 / 3.421631 | 1.305140 / 1.305140 / 1.305140 / 1.305140 | 0.892863 / 0.892863 / 0.892863 / 0.892863 | 0.379549 / 0.379549 / 0.379549 / 0.379549 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_193 | 0.15 | 3.810547 / 3.810547 / 3.810547 / 3.810547 | 1.305140 / 1.305140 / 1.305140 / 1.305140 | 0.892863 / 0.892863 / 0.892863 / 0.892863 | 0.321323 / 0.321323 / 0.321323 / 0.321323 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_193 | 0.3 | 4.374023 / 4.374023 / 4.374023 / 4.374023 | 1.305140 / 1.305140 / 1.305140 / 1.305140 | 0.892863 / 0.892863 / 0.892863 / 0.892863 | 0.237223 / 0.237223 / 0.237223 / 0.237223 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_55 | 0.05 | 3.289795 / 3.289795 / 3.289795 / 3.289795 | 1.262827 / 1.262827 / 1.262827 / 1.262827 | 0.845966 / 0.845966 / 0.845966 / 0.845966 | 0.352752 / 0.352752 / 0.352752 / 0.352752 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_55 | 0.15 | 3.700684 / 3.700684 / 3.700684 / 3.700684 | 1.262827 / 1.262827 / 1.262827 / 1.262827 | 0.845966 / 0.845966 / 0.845966 / 0.845966 | 0.291259 / 0.291259 / 0.291259 / 0.291259 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_55 | 0.3 | 4.296387 / 4.296387 / 4.296387 / 4.296387 | 1.262827 / 1.262827 / 1.262827 / 1.262827 | 0.845966 / 0.845966 / 0.845966 / 0.845966 | 0.202369 / 0.202369 / 0.202369 / 0.202369 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_95 | 0.05 | 3.497559 / 3.497559 / 3.497559 / 3.497559 | 1.240396 / 1.240396 / 1.240396 / 1.240396 | 0.908824 / 0.908824 / 0.908824 / 0.908824 | 0.384535 / 0.384535 / 0.384535 / 0.384535 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_95 | 0.15 | 3.904541 / 3.904541 / 3.904541 / 3.904541 | 1.240396 / 1.240396 / 1.240396 / 1.240396 | 0.908824 / 0.908824 / 0.908824 / 0.908824 | 0.323665 / 0.323665 / 0.323665 / 0.323665 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| mc777_95 | 0.3 | 4.494873 / 4.494873 / 4.494873 / 4.494873 | 1.240396 / 1.240396 / 1.240396 / 1.240396 | 0.908824 / 0.908824 / 0.908824 / 0.908824 | 0.235531 / 0.235531 / 0.235531 / 0.235531 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| pivot_nut[z]-0.048 | 0.05 | 3.378418 / 3.378418 / 3.378418 / 3.378418 | 1.351404 / 1.351404 / 1.351404 / 1.351404 | 0.879999 / 0.879999 / 0.879999 / 0.879999 | 0.374796 / 0.374796 / 0.374796 / 0.374796 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| pivot_nut[z]-0.048 | 0.15 | 3.760498 / 3.760498 / 3.760498 / 3.760498 | 1.351404 / 1.351404 / 1.351404 / 1.351404 | 0.879999 / 0.879999 / 0.879999 / 0.879999 | 0.317855 / 0.317855 / 0.317855 / 0.317855 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |
| pivot_nut[z]-0.048 | 0.3 | 4.313232 / 4.313232 / 4.313232 / 4.313232 | 1.351404 / 1.351404 / 1.351404 / 1.351404 | 0.879999 / 0.879999 / 0.879999 / 0.879999 | 0.235638 / 0.235638 / 0.235638 / 0.235638 | 0.0e+00 / 0.0e+00 / 0.0e+00 | true_feature/true_feature |

Largest spread over 24 (case, mu): R1 0.00e+00, R3 0.00e+00, R4 0.00e+00 mm, break 0.00e+00 deg; polygon fallback poses (both contacts) 0.

## 2. Before / after (acceptance 3), k = 1: vertex measure (TRIG-11, corner export k = 16) vs true features

| case | mu | R1 vertex / true mm | R3 vertex / true mm | R4 vertex / true mm (true - vertex) | R1 | R3 | R4 | change |
|---|---|---|---|---|---|---|---|---|
| nominal | 0.05 | 1.3448 / 1.3453 | 0.8793 / 0.8800 | 0.3750 / 0.3750 (+0.0000) | PASS | PASS | PASS | - |
| nominal | 0.15 | 1.3448 / 1.3453 | 0.8793 / 0.8800 | 0.3180 / 0.3181 (+0.0001) | PASS | PASS | PASS | - |
| nominal | 0.3 | 1.3448 / 1.3453 | 0.8793 / 0.8800 | 0.2351 / 0.2360 (+0.0009) | PASS | PASS | FAIL | - |
| mc777_102 | 0.05 | 1.2257 / 1.2253 | 0.8590 / 0.8593 | 0.3582 / 0.3590 (+0.0008) | PASS | PASS | PASS | - |
| mc777_102 | 0.15 | 1.2257 / 1.2253 | 0.8590 / 0.8593 | 0.2963 / 0.2975 (+0.0012) | PASS | PASS | FAIL | - |
| mc777_102 | 0.3 | 1.2257 / 1.2253 | 0.8590 / 0.8593 | 0.2073 / 0.2084 (+0.0012) | PASS | PASS | FAIL | - |
| mc777_131 | 0.05 | 1.3319 / 1.3323 | 0.8590 / 0.8596 | 0.3623 / 0.3630 (+0.0007) | PASS | PASS | PASS | - |
| mc777_131 | 0.15 | 1.3319 / 1.3323 | 0.8590 / 0.8596 | 0.3038 / 0.3047 (+0.0010) | PASS | PASS | PASS | - |
| mc777_131 | 0.3 | 1.3319 / 1.3323 | 0.8590 / 0.8596 | 0.2197 / 0.2203 (+0.0007) | PASS | PASS | FAIL | - |
| mc777_163 | 0.05 | 1.2536 / 1.2540 | 0.8846 / 0.8850 | 0.3711 / 0.3720 (+0.0009) | PASS | PASS | PASS | - |
| mc777_163 | 0.15 | 1.2536 / 1.2540 | 0.8846 / 0.8850 | 0.3097 / 0.3106 (+0.0009) | PASS | PASS | PASS | - |
| mc777_163 | 0.3 | 1.2536 / 1.2540 | 0.8846 / 0.8850 | 0.2215 / 0.2218 (+0.0003) | PASS | PASS | FAIL | - |
| mc777_193 | 0.05 | 1.3055 / 1.3051 | 0.8918 / 0.8929 | 0.3790 / 0.3795 (+0.0006) | PASS | PASS | PASS | - |
| mc777_193 | 0.15 | 1.3055 / 1.3051 | 0.8918 / 0.8929 | 0.3210 / 0.3213 (+0.0004) | PASS | PASS | PASS | - |
| mc777_193 | 0.3 | 1.3055 / 1.3051 | 0.8918 / 0.8929 | 0.2368 / 0.2372 (+0.0005) | PASS | PASS | FAIL | - |
| mc777_55 | 0.05 | 1.2625 / 1.2628 | 0.8457 / 0.8460 | 0.3521 / 0.3528 (+0.0006) | PASS | PASS | PASS | - |
| mc777_55 | 0.15 | 1.2625 / 1.2628 | 0.8457 / 0.8460 | 0.2904 / 0.2913 (+0.0008) | PASS | PASS | FAIL | - |
| mc777_55 | 0.3 | 1.2625 / 1.2628 | 0.8457 / 0.8460 | 0.2015 / 0.2024 (+0.0008) | PASS | PASS | FAIL | - |
| mc777_95 | 0.05 | 1.2407 / 1.2404 | 0.9083 / 0.9088 | 0.3835 / 0.3845 (+0.0010) | PASS | PASS | PASS | - |
| mc777_95 | 0.15 | 1.2407 / 1.2404 | 0.9083 / 0.9088 | 0.3227 / 0.3237 (+0.0009) | PASS | PASS | PASS | - |
| mc777_95 | 0.3 | 1.2407 / 1.2404 | 0.9083 / 0.9088 | 0.2354 / 0.2355 (+0.0002) | PASS | PASS | FAIL | - |
| pivot_nut[z]-0.048 | 0.05 | 1.3516 / 1.3514 | 0.8793 / 0.8800 | 0.3749 / 0.3748 (-0.0001) | PASS | PASS | PASS | - |
| pivot_nut[z]-0.048 | 0.15 | 1.3516 / 1.3514 | 0.8793 / 0.8800 | 0.3178 / 0.3179 (+0.0000) | PASS | PASS | PASS | - |
| pivot_nut[z]-0.048 | 0.3 | 1.3516 / 1.3514 | 0.8793 / 0.8800 | 0.2347 / 0.2356 (+0.0010) | PASS | PASS | FAIL | - |

Rows that change status: 0. True minus vertex, R4: -0.0001 .. +0.0012 mm.
- mu 0.05: R4 PASS 8/8 vertex, 8/8 true
- mu 0.15: R4 PASS 6/8 vertex, 6/8 true
- mu 0.3: R4 PASS 0/8 vertex, 0/8 true

**Result: 0 of 24 rows change status on any of R1, R3, R4.** The true-feature figure is the vertex figure's limit: true
minus vertex is −0.0001 to +0.0012 mm for R4 (the vertex measure reads lower in 23 of 24 rows, higher by 0.0001 mm in
pivot_nut[z]−0.048 μ 0.05; in the band smoke run mc777_1 μ 0.15 it read 0.0012 mm *higher*, 0.3483 against 0.3471, so
TRIG-11's "conservative by 0.0000–0.0012 mm" did not hold everywhere). The figures the task expected from TRIG-11
reproduce to the digit: mc777_102 μ 0.15 R4 0.2975 FAIL, mc777_55 μ 0.15 0.2913 (0.29126) FAIL, nominal R4
0.3750 / 0.3181 / 0.2360 at μ 0.05 / 0.15 / 0.30.

Rows that FAIL on the new measure (reported, not fixed here): R4 at μ 0.30 in 8 of 8 geometries (0.2024–0.2372 mm),
R4 at μ 0.15 on mc777_55 (0.2913) and mc777_102 (0.2975). R1 and R3 pass in all 24 (R1 ≥ 1.2253, R3 0.8460–0.9088).

## 3. Tolerance band and the oil decision (acceptance 5)

`python docs/trigger_v3/band_corner.py run audit_out/trig20/band_true.jsonl 4 0.05,0.15,0.30 "" 0`: the reviewer's 300
as-built instances (`mc.jsonl`, seed 777, D12 bands, as drawn by `gate3_tolerance.sample`), each built and run by
`gate3_tolerance.run_case` unchanged, at μ 0.05 / 0.15 / 0.30 = 900 runs on the merged twin plus this change. R1 / R3 /
R4 read from the sim's unrounded outputs (`corner_R1_latch_mm`, `corner_R3_latch_mm`, `corner_R4_mm`,
`corner_R1_window_mm`), not from `gate3_tolerance`'s `at_latch`. The driver keeps the engine cache between runs
(upstream sims are the same bow in every instance; the cache is keyed on content) and, in this pass, skips the vertex
diagnostic. The 14 instances whose true R1 / R3 / R4 lie within 0.002 mm of a limit
(`band_corner.py near ...`: mc777_11, 16, 39, 56, 76, 85, 101, 127, 136, 164, 175, 203, 224, 239) were rerun at all
three μ with the vertex measure on (`band_vertex.jsonl`, 42 runs); for the other 858 runs the vertex status equals the
true one, since they sit more than 0.002 mm from every limit and the two measures differ by at most **0.0018 mm**
(mc777_56 μ 0.05: R4 true 0.3605, vertex 0.3623, the vertex reading higher). Summary:
`python docs/trigger_v3/band_corner.py summary audit_out/trig20/band_true.jsonl audit_out/trig20/band_summary.md audit_out/trig20/band_vertex.jsonl`.
Rules other than R1 / R3 / R4 are `gate3_summary.rules` as the reviewer wrote them (R8 there is pull ≤ 45 N at every μ).

| rule | μ 0.05 vertex / true | μ 0.15 vertex / true | μ 0.30 (dry) vertex / true |
|---|---|---|---|
| R1 ≥ 1.0 | 300 / 300 | 300 / 300 | 300 / 300 |
| R3 0.8–1.0 | 299 / 299 | 299 / 299 | 299 / 299 |
| **R4 ≥ 0.3 (D10)** | 300 / 300 | **258 / 259** | **0 / 0** |
| R6 (D11) | 300 / 300 | 300 / 300 | 300 / 300 |
| R7 ≤ 4° | 300 / 300 | 297 / 297 | 0 / 0 |
| R8 ≤ 45 N (gate3) | 300 / 300 | 300 / 300 | 0 / 0 |
| R12 interference = 0 | 223 / 223 | 223 / 223 | 223 / 223 |
| capture, release, R7 ≥ 1.5, R12 push | 300 / 300 | 300 / 300 | 300 / 300 |
| **all rules** | **222 / 222** | **189 / 190** | **0 / 0** |

True-feature ranges over the band: R1 1.178–1.445 mm, R3 0.787–0.963 mm (the one R3 FAIL is mc777_250, 0.7868, at every
μ), R4 0.324–0.419 (μ 0.05), 0.263–0.364 (μ 0.15), 0.174–0.285 mm (μ 0.30). Measure used: `true_feature` for R1 and
R3/R4 in all 900; no pose fell back to polygons.

**One status change in 900: mc777_101 at μ 0.15, R4 FAIL → PASS, true 0.30010 mm against vertex 0.29953.** It passes
by 0.0001 mm: it sits on the limit, not inside it, and should be read that way.

**What this does to the oil decision (SUP's, delegated): nothing.** Dry (μ 0.30) fails R4 in 300 of 300 on either
measure (and R7 and R8 in 300 of 300), so the release relies on oil whatever the measure. Oiled at μ 0.15, 41 of 300
instances still fail R4 on the new measure (42 on the old), so oil alone does not make v3 pass over the band; at μ 0.05
R4 passes in 300 of 300. Separate from this task and not changed by it: R8 at its μ 0.15 limit of 30 N (brief) is
exceeded in 300 of 300 (max 37.1 N; gate3's rule uses 45 N), and the string squeezed between nut and slider
(0.031–0.038 mm, already in `docs/trigger_v2/03_tolerances.md`) fails R12's "= 0" in 77 of 300 at every μ.

## 4. Tests

- New `px2_twin/sims/latch_contact/test_trig20.py`: limits and window unchanged; `flat_distance` on a known chain
  (both ends, off the flat, rigid motion); the D10 window and edge interpolation on the true measure; nominal μ 0.15
  R4 0.31815 PASS and mc777_102 μ 0.15 0.29751 FAIL read by the check with measure `true_feature`, vertex beside it
  within 0.002 mm; the frozen preset keeps the vertex measure and its FAIL.
- `test_trig11.py::test_corner_measure_converged_on_the_delivered_export`: the one test that pinned figures from the
  corner measure. Its assertions are unchanged; the fields it reads (`corner_R*`) now carry the true-feature figure of
  the same rules and limits (Gabriel's decision A is the reason). It passes: the true figure does not move with
  `CORNER_EXPORT_K` 16 / 32 / 64, mc777_55 μ 0.15 R4 0.2913 < 0.3 still FAILs. One comment line added saying so.
- No other test, check, limit, window or tolerance band touched. `test_twin_fixes::test_baseline_corner_contact_fails`
  and `tests/test_golden.py` run on the frozen preset, which keeps the vertex measure; both pass unchanged.
