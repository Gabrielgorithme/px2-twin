# TRIG-CHK1 handoff: final latch check on TRIG-03's layout

**Verdict: FAIL. The trigger does not go to CAD as it stands.** R8 (pull), R9a (contact stress) and the dry-μ group (release, R4, R7, R12 interference) fail on the nominal part. The insert-tip fatigue figure (TRIG-03's FE) fails by 1.4 % once the true run-maximum force is used. Gabriel decides (decision card in the result block, summary in section 6).

Design checked: `docs/trigger_v3/trigger_v3_trig03_final_spec.json` (route (b) v3b16, nut bore B(-185.9867, 16.0), 1.25/0.45/0.80 insert, s_in 3.90 mm), preset `trigger_v3_candidate` solver (travel 0.05 mm, trigger 0.125°).
Script: `docs/trigger_chk1/chk1.py` (modes `nominal`, `split`, `lever`, `corners`, `mc`, `tables`). Tables: `docs/trigger_chk1/chk1_tables.json`. Raw rows are in `audit_out/chk1/` (ignored by git).

**Provenance:**
- Loads, angles and distances are `simulated`: 2D latch twin, true runs with 517 N or 600 N handed to `latch_contact`, never scaled.
- The Hertz tilt model, contact lengths (nut 6.4 mm, tail 5.4 mm), finger band and steel grades are `assumed`.
- Nothing is measured.

**What changed in code:**
- `LatchSpec.mu_st` (optional sear–trigger friction; `None` = μ at both contacts, as before). It lets the lock's case run: nut–sear dry, sear–trigger oiled.
- The field is omitted from the dump when unset, so presets and hashes are unchanged.
- No rule, window, threshold, preset or test expectation was edited.

## 1. Rule table (nominal part, true runs)

μ is the same at both contacts unless marked `ns/st`. "Split" = nut–sear 0.30 (dry), sear–trigger 0.05 / 0.15 (oiled, DESIGN_LOCK §3).

| Rule | Limit | 517 N: μ 0.05 / 0.15 / 0.30 | 600 N: μ 0.05 / 0.15 / 0.30 | Split ns 0.30 / st 0.05, 0.15 (517 · 600) | Verdict |
|---|---|---|---|---|---|
| Capture | yes | yes / yes / yes | yes / yes / yes | yes | PASS |
| Release | yes | yes / yes / **no** | yes / yes / **no** | **no** (all four) | **FAIL at nut–sear μ 0.30** |
| R1 nut–sear contact to edge-break tangent | ≥ 1.0 mm | 1.345 (edge break 0.20: 1.245) | 1.345 / 1.245 | 1.345 | PASS (margin 0.245) |
| R3 engagement | 0.8–1.0 mm | 0.880 | 0.880 | 0.880 | PASS (margin 0.08) |
| R4 sear–trigger to edge (D10 window) | ≥ 0.3 mm | 0.376 / 0.319 / **0.238** | 0.379 / 0.322 / **0.241** | 0.370 / 0.315 · 0.374 / 0.319 | **FAIL at μ 0.30** (eb 0.20: 0.220); μ 0.15 margin 0.019–0.022 |
| R6 hold angle | −5…−2°, never > 0 while held | −4.50 | −4.50 | −4.50 | PASS |
| R7 creep (break) | 2–4° (≥ 1.5 always) | 3.371 / 3.751 / **4.299** | 3.353 / 3.732 / **4.275** | 3.408 / 3.778 · 3.385 / 3.754 | **FAIL at μ 0.30** (eb 0.20: 4.417) |
| R8 pull at r 38 (reference) | — | 20.82 / 36.33 / 63.22 N | 23.55 / 41.55 / 72.78 N | 23.69 / 39.32 · 26.88 / 45.02 N | — |
| R8 D5 on the R 26 finger band (upper at arm 19.22, lower at 45.68) | μ .05 ≥ 10; μ .15 15–30; μ .30 ≤ 45 | low 15.72 ✓ / **up 71.81** / **up 124.98** | low 17.73 ✓ / **up 82.14** / **up 143.88** | up 46.84 / 77.72 · 53.13 / 89.00 | **FAIL** at μ 0.15 and 0.30 |
| R8 acceptance reading | 15–30 N every μ, never > 45 | up 41.16 / 71.81 / 124.98 | up 46.55 / 82.14 / 143.88 | as above | **FAIL** everywhere |
| R9a nose Ø3 on nut insert, flat, no tilt | ≤ 3000 MPa | 1766 / 1796 / 1845 | 1902 / 1935 / 1987 | 1845 · 1987 | PASS |
| R9a nose, flat, 2.0 mrad tilt | ≤ 3000 | 3000 / **3029** / **3074** | **3127 / 3157 / 3205** | — | **FAIL** |
| R9a nose, flat, 5.6 mrad tilt | ≤ 3000 | **3881 / 3918 / 3977** | **4045 / 4084 / 4145** | — | **FAIL** |
| R9a tail Ø2 on trigger blade, flat, 0 / 5.6 mrad | ≤ 3000 | 1377–1502 / **3585–3761** | 1484–1619 / **3737–3921** | — | **FAIL** with tilt |
| R9a tail on the release-edge spine (R = edge break), no tilt | ≤ 3000 | eb 0.10: **4561 / 4774 / 5206**; eb 0.05: **6306–7216**; eb 0.20: **3368–3887** | eb 0.10: **4916 / 5140 / 5598**; eb 0.05: up to **7772**; eb 0.20: up to **4184** | eb 0.10: **4924–5373** | **FAIL** |
| R9a spine, 5.6 mrad | ≤ 3000 | 9260–19630 | 9662–20501 | — | **FAIL** |
| R12 closer push | ≥ 12° and > atan μ | 32.93 (D12 corners min 28.94) | 32.93 | 32.93 | PASS |
| R12 interference | 0 | 0 / 0 / **0.038** | 0 / 0 / **0.038** | **0.031–0.039** | **FAIL at nut–sear μ 0.30** |
| Self-hold (twin) | μ_min < μ | 0.0 | 0.0 | 0.0 | PASS |
| R14 convergence (twin, half step) | identical | FAIL as written: min push 32.93 vs 35.83° | same | same | Known unconverged latching-phase push (nut_pivot.md §8.1). Break, forces, R1/R4, hold and pull all agree; no verdict depends on it |

Where the spine load acts: the dowel rolls onto the stoned R 0.1 release edge in the last frames before the break, at N_st 278–423 N (`simulated`). The flat maxima come from the latch taking the load (`pull_away`). R9a is judged along every frame that carries N_ns or N_st, from the latch taking the load to the sear break. The Hertz model is steel on steel, E* 115 385 MPa. Tilt uses the review's linear load-approach model (`docs/trigger_v2/viz/review/handcalc_review.py`).

**Release at μ 0.30.** The sear does break. Afterwards the string stalls at nut 23.25°, squeezed 0.031–0.039 mm between nut and slider. The twin applies its single μ there too: string on the nut groove, and the closer push uses atan μ. An oiled sear–trigger contact (split runs) does not change it. TRIG-03 called the 0.038 mm a facet artefact; its audit (TRIG-03.5) did not reproduce that. It stays FAIL as written here.

## 2. R9b–R9d and the insert FE on the true run-maximum force

The true runs carry more than TRIG-03's envelope loads: N_ns 889.5 N at 517 N and 1032.3 N at 600 N, against 871.6 / 1011.5 N (+2.1 %). This is the latch taking the load, μ 0.30. N_st reaches 370.3 / 429.0 N.

TRIG-03's figures are linear in force, so they are restated on those bases (`restated_R9bcd` in the tables):

| Rule | Item | Value | Limit | Verdict |
|---|---|---|---|---|
| R9c | Nut insert bond alone, 600 N μ 0.30, w 6.4, worst chamfer 4.8686 mm | 9.94 MPa | 10 | PASS (0.6 %) |
| R9b | 7075 shoulder flat 0.21 mm, worst stack, drag method (audited A7n) | 230.4 MPa | 250 | PASS |
| R9b | Same flat, FE shoulder reaction 349.2 N/kN (bond intact, TRIG-03 FE; audit TRIG-03.5 note) | **268.2 MPa** at 600 N; 231.1 at 517 N; nominal stack 208.6 | 250 | **FAIL at 600 N, worst stack** |
| Insert tip FE | tip_away_intact, min tip 0.79, W 6.4, 517 N fatigue | **773.8 MPa** (768.1 with the audit's face-mesh factor); 750.4 at W 6.6 | 763.5 | **FAIL at W 6.4 by 0.6–1.4 %** |
| Insert tip FE | Same, 600 N static | 898.1 | 1000 | PASS |
| Insert root FE | root_lost, W 6.4, 517 / 600 N | 706.0 / 819.4 | 763.5 / 1000 | PASS |
| R9d | Sear cheeks / centre-plate tail / trigger hook / nut catch root, 600 N | 172.3 / 113.8 / 69.5 / 94.0 MPa | 251.5 | PASS |
| R9b | Cheek holes / under trigger blade / tail seat, 600 N | 98.5 / 58.5 / 23.7 | 250 | PASS |
| R9c | Trigger blade bond, 600 N | 7.11 | 10 | PASS |

Geometric rules carried unchanged from TRIG-03 (no load dependence):
- R5 backing 2.814 mm ≥ 1.0.
- R11: nut pocket wall 1.573 ≥ 1.5. The nut-body relief 1.127 mm is below the former 1.5 mm, a relaxation the lock allows TRIG-03. TRIG-CHK2 owns the ligament FE.
- R2: n/a (cylinder on flat; the 3D tilt is in R9a).
- R10: per TRIG-03 (milled R1.0 corners).
- R13 envelope: open CAD item (IF-1/IF-2), owned by TRIG-CHK2 and the CAD task.

## 3. Sensitivity (D12 band ends, one at a time, 30 cases × 3 μ × 2 loads)

Largest change from nominal over all D12 band ends:
- **Pivot positions (±0.048 mm per axis: part + plate + H7/h6)** dominate:
  - R1: −0.071 mm (sear x);
  - R3: +0.044 mm (trigger z);
  - R4: −0.023 mm (sear / trigger z);
  - break: ±0.148° (trigger z);
  - hold: −0.14°;
  - closing push: −4.0° (nut x).
- **Insert faces ±0.08** move R1 by ±0.040, break by ±0.035°, pull by ±0.9 N.
- **Dowel seats ±0.02** move break by ±0.061°, R3 by ±0.018.
- **Outline offsets ±0.02**: negligible, checked (≤ 0.003° on the break).
- **Pull** moves at most ±1.14 N (≤ 3 % of the 36–73 N nominal). That is negligible against the R8 gap.
- The rules within 10 % of a limit are R4 at μ 0.15 (0.319 vs 0.3) and R9c (9.94 vs 10). The Monte Carlo below is spent on them.

## 4. Yield at the tolerance bands (Monte Carlo, converged step, uniform in every band)

Cells read pass / runs, with the value range in brackets. Columns: `mu0.30 st0.05` = nut–sear 0.30, sear–trigger 0.05.

How to read the columns:
- **R8**: upper-limit pull on the finger band (N). At μ 0.05 it is judged on the lower limit (≥ 10 N: min 15.2 N, all pass).
- **R8_cap45**: the 45 N cap applied at every μ.
- **R9a**: worst p0 at 5.6 mrad, spine included (MPa).
- **R12_interf**: the string-squeeze stall of the dry release.

Samples: D12 bands n = 20 (517 N) and n = 10 (600 N) instances, wide bands the same. Each instance runs at 5 friction cases. 300 runs, 0 errors. The wide bands are outline ±0.05, holes ±0.04, seats ±0.03, plus D12's faces ±0.08, edge breaks 0.05–0.20 and H7/h6.

**Per-rule yield:**
- Capture, R1, R6 and R12 push yield 100 % at both bands.
- R3 yields 100 % at D12. At the wide bands it yields 19/20 at 517 N and 8/10 at 600 N (0.769–1.00 mm), by pivot position.
- R4 at μ 0.15 yields 19/20 and 9/10 at D12, but only 14/20 and 5/10 at the wide bands (min 0.270 mm).
- R7 at μ 0.15 yields 19/20 at D12 and 16/20 at wide 517 N (max 4.17°).
- R4, R7 and release yield 0 % at nut–sear μ 0.30.
- R8 fails at every μ ≥ 0.15, and R9a fails in every instance.
- One wide-band instance traps the string 2.38 mm at μ 0.30: nut outline +0.042 and nut pivot x −0.047. That is the same dry-release stall, larger.

**D12 bands, 517 N** (100 runs, errors 0)

| Rule | mu0.05 | mu0.15 | mu0.30 | mu0.30 st0.05 | mu0.30 st0.15 |
|---|---|---|---|---|---|
| capture | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| release | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 |
| R1 | 20/20 (1.17–1.43) | 20/20 (1.17–1.43) | 20/20 (1.17–1.43) | 20/20 (1.17–1.43) | 20/20 (1.17–1.43) |
| R3 | 20/20 (0.818–0.941) | 20/20 (0.818–0.941) | 20/20 (0.818–0.941) | 20/20 (0.818–0.941) | 20/20 (0.818–0.941) |
| R4 | 20/20 (0.345–0.402) | 19/20 (0.287–0.341) | 0/20 (0.204–0.258) | 20/20 (0.339–0.397) | 19/20 (0.284–0.338) |
| R6 | 20/20 (-4.7–-4.32) | 20/20 (-4.7–-4.32) | 20/20 (-4.7–-4.32) | 20/20 (-4.7–-4.32) | 20/20 (-4.7–-4.32) |
| R7 | 20/20 (3.18–3.61) | 19/20 (3.57–4.02) | 0/20 (4.13–4.61) | 20/20 (3.21–3.65) | 19/20 (3.59–4.04) |
| R8 | 20/20 (40–43.6) | 0/20 (69.8–75.9) | 0/20 (122–132) | 0/20 (45.8–49.1) | 0/20 (75.9–81.7) |
| R8_cap45 | 20/20 (40–43.6) | 0/20 (69.8–75.9) | 0/20 (122–132) | 0/20 (45.8–49.1) | 0/20 (75.9–81.7) |
| R9a | 0/20 (9.51e+03–1.73e+04) | 0/20 (9.77e+03–1.78e+04) | 0/20 (1.03e+04–1.89e+04) | 0/20 (9.94e+03–1.82e+04) | 0/20 (1e+04–1.83e+04) |
| R12_push | 20/20 (34.1–36.3) | 20/20 (34.1–36.3) | 20/20 (34.1–36.3) | 20/20 (34.1–36.3) | 20/20 (34.1–36.3) |
| R12_interf | 20/20 (0–0) | 20/20 (0–0) | 3/20 (0–0.0383) | 0/20 (0.0307–0.0399) | 2/20 (0–0.0386) |

**D12 bands, 600 N** (50 runs, errors 0)

| Rule | mu0.05 | mu0.15 | mu0.30 | mu0.30 st0.05 | mu0.30 st0.15 |
|---|---|---|---|---|---|
| capture | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 |
| release | 10/10 | 10/10 | 0/10 | 0/10 | 0/10 |
| R1 | 10/10 (1.2–1.41) | 10/10 (1.2–1.41) | 10/10 (1.2–1.41) | 10/10 (1.2–1.41) | 10/10 (1.2–1.41) |
| R3 | 10/10 (0.838–0.917) | 10/10 (0.838–0.917) | 10/10 (0.838–0.917) | 10/10 (0.838–0.917) | 10/10 (0.838–0.917) |
| R4 | 10/10 (0.356–0.397) | 9/10 (0.298–0.341) | 0/10 (0.213–0.262) | 10/10 (0.351–0.392) | 8/10 (0.295–0.338) |
| R6 | 10/10 (-4.62–-4.37) | 10/10 (-4.62–-4.37) | 10/10 (-4.62–-4.37) | 10/10 (-4.62–-4.37) | 10/10 (-4.62–-4.37) |
| R7 | 10/10 (3.22–3.48) | 10/10 (3.61–3.87) | 0/10 (4.17–4.45) | 10/10 (3.25–3.51) | 10/10 (3.63–3.89) |
| R8 | 10/10 (44.8–49.2) | 0/10 (79–86.4) | 0/10 (139–151) | 0/10 (51.3–55.7) | 0/10 (85.8–93.2) |
| R8_cap45 | 1/10 (44.8–49.2) | 0/10 (79–86.4) | 0/10 (139–151) | 0/10 (51.3–55.7) | 0/10 (85.8–93.2) |
| R9a | 0/10 (9.78e+03–1.55e+04) | 0/10 (1e+04–1.59e+04) | 0/10 (1.06e+04–1.68e+04) | 0/10 (1.02e+04–1.62e+04) | 0/10 (1.03e+04–1.63e+04) |
| R12_push | 10/10 (29.2–36.3) | 10/10 (29.2–36.3) | 10/10 (29.2–36.3) | 10/10 (29.2–36.3) | 10/10 (29.2–36.3) |
| R12_interf | 10/10 (0–0) | 10/10 (0–0) | 0/10 (0.031–0.0387) | 0/10 (0.0306–0.0391) | 0/10 (0.0315–0.0388) |

**WIDE bands, 517 N** (100 runs, errors 0)

| Rule | mu0.05 | mu0.15 | mu0.30 | mu0.30 st0.05 | mu0.30 st0.15 |
|---|---|---|---|---|---|
| capture | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| release | 20/20 | 20/20 | 0/20 | 0/20 | 0/20 |
| R1 | 20/20 (1.22–1.48) | 20/20 (1.22–1.48) | 20/20 (1.22–1.48) | 20/20 (1.22–1.48) | 20/20 (1.22–1.48) |
| R3 | 19/20 (0.812–1) | 19/20 (0.812–1) | 19/20 (0.812–1) | 19/20 (0.812–1) | 19/20 (0.812–1) |
| R4 | 20/20 (0.337–0.437) | 14/20 (0.276–0.38) | 0/20 (0.187–0.299) | 20/20 (0.332–0.431) | 14/20 (0.272–0.376) |
| R6 | 20/20 (-4.89–-4.3) | 20/20 (-4.89–-4.3) | 20/20 (-4.89–-4.3) | 20/20 (-4.89–-4.3) | 20/20 (-4.89–-4.3) |
| R7 | 20/20 (3.15–3.79) | 16/20 (3.53–4.17) | 0/20 (4.08–4.74) | 20/20 (3.18–3.83) | 16/20 (3.55–4.19) |
| R8 | 20/20 (40.5–44.4) | 0/20 (70.4–76.5) | 0/20 (123–133) | 0/20 (46.2–50.2) | 0/20 (76.5–82.2) |
| R8_cap45 | 20/20 (40.5–44.4) | 0/20 (70.4–76.5) | 0/20 (123–133) | 0/20 (46.2–50.2) | 0/20 (76.5–82.2) |
| R9a | 0/20 (9.4e+03–1.54e+04) | 0/20 (9.61e+03–1.58e+04) | 0/20 (1.01e+04–1.67e+04) | 0/20 (9.8e+03–1.61e+04) | 0/20 (9.85e+03–1.62e+04) |
| R12_push | 20/20 (28–36.4) | 20/20 (28–36.4) | 20/20 (28–36.4) | 20/20 (28–36.4) | 20/20 (28–36.4) |
| R12_interf | 20/20 (0–0) | 20/20 (0–0) | 3/20 (0–0.0386) | 2/20 (0–0.0387) | 3/20 (0–0.0397) |

**WIDE bands, 600 N** (50 runs, errors 0)

| Rule | mu0.05 | mu0.15 | mu0.30 | mu0.30 st0.05 | mu0.30 st0.15 |
|---|---|---|---|---|---|
| capture | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 |
| release | 10/10 | 10/10 | 0/10 | 0/10 | 0/10 |
| R1 | 10/10 (1.3–1.49) | 10/10 (1.3–1.49) | 10/10 (1.3–1.49) | 10/10 (1.3–1.49) | 10/10 (1.3–1.49) |
| R3 | 8/10 (0.769–0.921) | 8/10 (0.769–0.921) | 8/10 (0.769–0.921) | 8/10 (0.769–0.921) | 8/10 (0.769–0.921) |
| R4 | 10/10 (0.325–0.4) | 5/10 (0.27–0.343) | 0/10 (0.188–0.264) | 10/10 (0.32–0.395) | 4/10 (0.266–0.34) |
| R6 | 10/10 (-4.64–-4.13) | 10/10 (-4.64–-4.13) | 10/10 (-4.64–-4.13) | 10/10 (-4.64–-4.13) | 10/10 (-4.64–-4.13) |
| R7 | 10/10 (2.96–3.5) | 10/10 (3.33–3.89) | 1/10 (3.87–4.45) | 10/10 (3–3.54) | 10/10 (3.35–3.91) |
| R8 | 10/10 (44–48.1) | 0/10 (78.7–84.5) | 0/10 (139–148) | 0/10 (50.4–54.7) | 0/10 (85.7–91.3) |
| R8_cap45 | 2/10 (44–48.1) | 0/10 (78.7–84.5) | 0/10 (139–148) | 0/10 (50.4–54.7) | 0/10 (85.7–91.3) |
| R9a | 0/10 (1.01e+04–1.85e+04) | 0/10 (1.04e+04–1.9e+04) | 0/10 (1.1e+04–2.02e+04) | 0/10 (1.06e+04–1.94e+04) | 0/10 (1.07e+04–1.95e+04) |
| R12_push | 10/10 (28.7–36.5) | 10/10 (28.7–36.5) | 10/10 (28.7–36.5) | 10/10 (28.7–36.5) | 10/10 (28.7–36.5) |
| R12_interf | 10/10 (0–0) | 10/10 (0–0) | 1/10 (0–2.38) | 1/10 (0–2.38) | 1/10 (0–2.38) |

## 5. What closes it (numbers for the card)

- **R8 needs both a located finger and a friction-free tail.**
  - Spread across the band: r38 pull goes from 20.82 N (517 N, μ 0.05) to 72.78 N (600 N, μ 0.30), a factor 3.5. No finger arm can hold 15–30 N over that.
  - With sear–trigger friction removed (μ_st 0.005, a rolling tail contact; `lever` runs, `simulated`), r38 pull is 14.88 / 16.74 N at 517 N (μ_ns 0.05 / 0.30) and 16.65 / 18.81 N at 600 N. Torque spread is 565–715 N·mm.
  - A finger groove at arm 30 mm holding the pad within ±4.5 mm (arms about 25.2–34.5 mm, pull_model.md §7 geometry) gives 16.4–28.4 N: **inside 15–30 N at every μ and load (estimate)**.
  - Oil on the sear–trigger alone (allowed by the lock) is not enough: upper 46.8–89.0 N on today's band.
  - The rolling tail also cures R4 (0.395–0.404 mm) and R7 (3.19–3.24°) at dry nut–sear.
- **R9a flats need smaller tilt or larger dowels.**
  - At 600 N with 5.6 mrad tilt: nose Ø ≥ 5.5 mm, tail Ø ≥ 3.4 mm.
  - At ≤ 2.0 mrad (line-reamed plate pairs plus tighter pin fit): nose Ø ≥ 3.4, tail Ø ≥ 2.1.
  - At ≤ 1.0 mrad: today's Ø3 / Ø2 pass (nose needs ≥ 2.46).
  - H7/h6 play alone gives 2.4 mrad over the 6.6 mm nut bore, so the 2 mrad route needs a tighter pin fit (H6/h5) or longer bores.
- **R9a spine cannot pass as a stoned edge.**
  - Without tilt it needs an effective radius ≥ 0.324 mm: release edge R 0.48 on the Ø2 tail, R 0.41 on a Ø3.
  - At 2 mrad it needs R ≥ 3.85 with a Ø3 tail, which means a rolled release surface, not an edge break.
  - Either change the release geometry or accept local burnishing of the hardened spine as a Prototype-2 wear item, checked on the bench.
  - Crowning the dowels was checked and does not help (point contact 3700–5000 MPa).
- **Dry release (R12 interference at μ 0.30)** is a string-on-nut / closer stall in the twin, not the sear. Fix by measuring: a bench dry-release test, plus the string–groove friction. The twin releases at μ ≤ 0.15 at that contact.
- **Insert tip / R9b at the run maximum:**
  - Specify the insert ≥ 6.5 mm wide with the FE width at 6.5: tip 761.9 MPa, PASS by 0.2 %.
  - Or tighten the shoulder band b to 0.02–0.05 mm (flat ≥ 0.24): FE reaction 234.7 MPa, PASS.

## 6. Decision for Gabriel

The verdict is a set of failures that only a redesign removes:
- R8 everywhere;
- R9a everywhere with tilt, and on the spine;
- release, R4, R7 and R12 at dry μ 0.30;
- tip fatigue by 1.4 %.

The card in the result block gives the options. This task changes no geometry.
