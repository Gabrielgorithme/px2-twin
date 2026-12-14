# TRIG-HOLD: trigger rest stop set for the most hold, R6 one-sided (2026-12-14)

**Plain summary.**
- **R6 is now one-sided.** It used to be a −5…−2° window. It is now hold ≤ −2° plus the old "never self-opening while
  held" part. This is in the twin's check (`px2_twin/sims/latch_contact/sim.py`, latch_contact 2.6.0) and in TRIG-FIX's
  rule set (`docs/trigger_chk1/chk1.py`).
- **New rest-stop setting: both bush marks turned 12° down from the rear (rest −0.33°).** Before, they pointed
  straight to the rear (rest 0°). `docs/trigger_hw/bench_sheet.md` is updated: §2 step 6, §3, and tests 1, 2b, 5 and 9.
- **The trigger is held 0.76° harder:** hold −5.26° against −4.50° (−5.08 to −5.55° across the tolerance Monte Carlo).
- **At the bow's real load (331 N, μ 0.30) the held trigger now returns with a margin.** A trigger eased part-way
  through its creep is pushed back at −0.42° (−0.41° worst across the Monte Carlo). Before it was −0.05°, on the edge of
  self-opening and inside the twin's ±0.15° scatter. That edge was the safety point TRIG-REVIEW-CHK left to the bench.
- **The cost:**
  - Pull at 517/600 N: 15.0-28.4 N → 16.9-32.1 N (16.6-33.3 N with tolerances). Cap 45 N, floor 15 N.
  - Creep at 517/600 N: 2.72-3.26° → 3.05-3.59° (3.08-3.76° across the Monte Carlo). Window 2-4°.
- **The governing limit is creep at 517 N, μ 0.30.**
  - On perfect parts it reaches 4.0° at rest −0.74°. The part tolerances add up to about 0.3° on top, so the set point
    stops at −0.33°.
  - At 18° down (−0.5°) the tolerance samples already reach 3.93° before the face and dowel terms.
  - The pull cap never governs: 39.8 N at −1.0°.
- **One thing the spec asked cannot be met at any setting, including today's.**
  - Pull ≥ 15 N at the real 331 N load (μ 0.05) needs a rest heavier than −1.0° (14.67 N there).
  - Creep ≤ 4° at 331 N, μ 0.30 needs a rest no heavier than today's (3.95° at 0°).
  - So both bands stay judged at the design loads 517/600 N, as R7/R8 define them and TRIG-REVIEW-CHK's audited line
    says. The real-load values are in the tables as information (Decision 1).

Labels:
- Every twin number is `simulated`: 2D latch twin, TRIG-NUT steel spec, TRIG-FIX rules, stops 2.03/51.6°.
- The springs (TRIG-REVIEW-CHK's accepted bands), stops and d12 tolerance bands are `assumed` design values.
- The face/dowel tolerance allowance is `assumed`: TRIG-FIX corner deltas, combined by hand.
- Nothing is measured. No CAD changed.

## 1. R6 one-sided; references

| Where | Old | New |
|---|---|---|
| `px2_twin/sims/latch_contact/sim.py` `latch_hold_angle` | `R6_BAND_DEG = (-5.0, -2.0)`: PASS in band, WARN out of band, FAIL if self-opening while held or not captured | `R6_HOLD_MAX_DEG = -2.0`: PASS at ≤ −2°, WARN above, FAIL unchanged. Limit text `<= -2.0 at latch; max held <= 0`. Version 2.5.0 → 2.6.0, so cached check rows are recomputed; outputs unchanged |
| `docs/trigger_chk1/chk1.py` `rules_of` R6 (used by TRIG-FIX, TRIG-HW, TRIG-REVIEW-CHK, this task) | `-5.0 <= h <= -2.0 and twin status != FAIL` | `h <= -2.0 and twin status != FAIL` |

**Pinned tests:** none pins the −5° end, so no test was edited. `tests/test_golden.py` expects `latch_hold_angle` to
FAIL on the frozen baseline. That FAIL is the +1.82° self-opening part, which is unchanged.
`px2_twin/sims/latch_contact/test_trigfix.py` asserts R6 passes on TRIG-FIX's 12 nominal rows: hold −4.50°, passes
under both rules. `test_trig03_final.py` pins the value −4.50°, not the rule.

**Recorded tables whose R6 verdict flips** (a hold < −5° with no self-opening). Old → new is FAIL → PASS. No twin
value changes. The rows were re-judged with the new `rules_of` line on the values each table already holds. The files
are those tasks' audited records and are left as written:

| File | Case | hold ° | Fails listed there | Under one-sided R6 |
|---|---|---|---|---|
| docs/trigger_hw/hw_twin.json | rest-1.0_517_mu005 | −6.81 | R6, R9a_2.0mrad | R9a_2.0mrad (as every row) |
| docs/trigger_hw/hw_twin.json | rest-1.0_600_mu030 | −6.81 | R6, R7, R9a_2.0mrad | R7, R9a_2.0mrad |
| docs/trig_review_chk/review_twin.json | bench517_mu005_rest-0.5 | −5.65 | R6, R9a_2.0mrad | R9a_2.0mrad |
| docs/trig_review_chk/review_twin.json | proof600_mu030_rest-0.5 | −5.65 | R6, R9a_2.0mrad | R9a_2.0mrad |
| docs/trig_review_chk/review_twin.json | real331_mu005_rest-0.5 | −5.65 | R6, R8 | R8 (real-load floor) |
| docs/trig_review_chk/review_twin.json | real331_mu005_rest-1.0 | −6.81 | R6, R7 | R7 |
| docs/trig_review_chk/review_twin.json | real331_mu030_rest-0.5 | −5.65 | R6 (band only), R7 | R7 |

Three rows keep R6 FAIL: real331_mu030 and real331_mu030_t151_sear36.5/44.7. They are self-opening while held
(+0.14 / +0.01°), and that part of the rule is unchanged. The count is 7 of 44 rows. The largest change is a verdict
(R6 FAIL → PASS at −6.81°), and it comes only from dropping the −5° end. Every row of this task is judged with the new
rule at run time (`docs/trig_hold/hold_twin.json`).

## 2. Rest sweep on nominal parts

Commands:
- `python docs/trig_hold/hold_twin.py run sens 4` (rests 0 to −1.0) and `run rest:-0.41 4`, `run rest:-0.33 4`.
- Then `... table` → `docs/trig_hold/hold_twin.json`. Raw rows are in `audit_out/trig_hold/rows.jsonl`.
- The job is `docs/trigger_hw/hw_twin.py`'s, unchanged. Each case writes its own rotated spec file, so no two
  workers share one.

Springs (TRIG-REVIEW-CHK's accepted bands):
- Floor cases (μ 0.05): S1 soft end 134.4 N·mm at rest, with S2 44.7.
- Cap and creep cases (μ 0.30): S1 stiff end 143.7 N·mm at 3°, with S2 36.5.

The rest-0 rows reproduce TRIG-REVIEW-CHK: 15.04 N, 2.84°, −4.50°, and held −0.05° at 331 N μ 0.30.

Table notes:
- "held" = the least self-closing held position within 50 % of break (+ = self-opening, R6 FAIL).
- Pull = groove lower (statics) – upper (twin).
- d = design load (517/600 N), r = real latched load (331/408 N).
- Pull is judged 15-45 N on the d rows (517 μ 0.05 lower for the floor, 600 μ 0.30 upper for the cap).
- R7 is listed wherever the break passes 4°, including the r rows (information, Decision 1).

| rest ° | load | hold ° (R6 ≤ −2) | held ° (≤ 0) | break ° (R7 2-4) | pull N (15-45) | R3 mm (0.8-1.0) | fails (TRIG-FIX rules; R9a 2.0 mrad fails on every row, as before) |
|---|---|---|---|---|---|---|---|
| +0.00 | d517_mu005 | -4.50 | -1.29 | 2.84 | 15.04-21.19 | 0.879 | — |
| +0.00 | d517_mu030 | -4.50 | -0.81 | 3.26 | 17.89-25.22 | 0.879 | — |
| +0.00 | d600_mu005 | -4.50 | -1.42 | 2.72 | 16.86-23.77 | 0.879 | — |
| +0.00 | d600_mu030 | -4.50 | -1.11 | 3.10 | 20.12-28.38 | 0.879 | — |
| +0.00 | r331_mu005 | -4.50 | -0.75 | 3.32 | 10.98-15.40 | 0.879 | — |
| +0.00 | r331_mu030 | -4.50 | -0.05 | 3.95 | 12.91-18.13 | 0.879 | — |
| +0.00 | r408_mu030 | -4.50 | -0.46 | 3.58 | 14.97-21.07 | 0.879 | — |
| -0.25 | d517_mu005 | -5.07 | -1.57 | 3.09 | 16.48-23.23 | 0.924 | — |
| -0.25 | d517_mu030 | -5.07 | -1.11 | 3.51 | 19.58-27.63 | 0.924 | — |
| -0.25 | d600_mu005 | -5.07 | -1.95 | 2.97 | 18.52-26.14 | 0.924 | — |
| -0.25 | d600_mu030 | -5.07 | -1.27 | 3.35 | 22.08-31.18 | 0.924 | — |
| -0.25 | r331_mu005 | -5.07 | -1.03 | 3.57 | 11.89-16.70 | 0.924 | — |
| -0.25 | r331_mu030 | -5.07 | -0.55 | 4.20 | 13.98-19.66 | 0.924 | R7 |
| -0.25 | r408_mu030 | -5.07 | -0.83 | 3.83 | 16.30-22.96 | 0.924 | — |
| -0.33 | d517_mu005 | -5.26 | -1.85 | 3.17 | 16.94-23.89 | 0.939 | — |
| -0.33 | d517_mu030 | -5.26 | -1.29 | 3.59 | 20.13-28.40 | 0.939 | — |
| -0.33 | d600_mu005 | -5.26 | -1.85 | 3.05 | 19.06-26.91 | 0.939 | — |
| -0.33 | d600_mu030 | -5.26 | -1.57 | 3.43 | 22.71-32.08 | 0.939 | — |
| -0.33 | r331_mu005 | -5.26 | -1.29 | 3.65 | 12.18-17.12 | 0.939 | — |
| -0.33 | r331_mu030 | -5.26 | -0.42 | 4.28 | 14.33-20.16 | 0.939 | R7 |
| -0.33 | r408_mu030 | -5.26 | -1.01 | 3.92 | 16.73-23.57 | 0.939 | — |
| -0.41 | d517_mu005 | -5.44 | -1.75 | 3.25 | 17.40-24.55 | 0.925 | — |
| -0.41 | d517_mu030 | -5.44 | -1.27 | 3.67 | 20.67-29.18 | 0.925 | — |
| -0.41 | d600_mu005 | -5.44 | -1.88 | 3.13 | 19.60-27.67 | 0.925 | — |
| -0.41 | d600_mu030 | -5.44 | -1.47 | 3.51 | 23.35-32.99 | 0.925 | — |
| -0.41 | r331_mu005 | -5.44 | -1.21 | 3.73 | 12.47-17.54 | 0.925 | — |
| -0.41 | r331_mu030 | -5.44 | -0.63 | 4.36 | 14.68-20.65 | 0.925 | R7 |
| -0.41 | r408_mu030 | -5.44 | -0.91 | 4.00 | 17.16-24.18 | 0.925 | — |
| -0.50 | d517_mu005 | -5.65 | -1.95 | 3.34 | 17.92-25.29 | 0.909 | — |
| -0.50 | d517_mu030 | -5.65 | -1.39 | 3.76 | 21.29-30.06 | 0.909 | — |
| -0.50 | d600_mu005 | -5.65 | -2.23 | 3.22 | 20.21-28.54 | 0.909 | — |
| -0.50 | d600_mu030 | -5.65 | -1.55 | 3.60 | 24.06-34.01 | 0.909 | — |
| -0.50 | r331_mu005 | -5.65 | -1.39 | 3.82 | 12.80-18.01 | 0.909 | — |
| -0.50 | r331_mu030 | -5.65 | -0.83 | 4.45 | 15.07-21.21 | 0.909 | R7 |
| -0.50 | r408_mu030 | -5.65 | -1.11 | 4.08 | 17.64-24.88 | 0.909 | R7 |
| -0.75 | d517_mu005 | -6.23 | -2.23 | 3.59 | 19.39-27.38 | 0.863 | — |
| -0.75 | d517_mu030 | -6.23 | -1.67 | 4.01 | 23.02-32.53 | 0.863 | R7 |
| -0.75 | d600_mu005 | -6.23 | -2.51 | 3.47 | 21.91-30.97 | 0.863 | — |
| -0.75 | d600_mu030 | -6.23 | -1.83 | 3.85 | 26.07-36.88 | 0.863 | — |
| -0.75 | r331_mu005 | -6.23 | -1.67 | 4.07 | 13.73-19.33 | 0.863 | R7 |
| -0.75 | r331_mu030 | -6.23 | -0.89 | 4.70 | 16.17-22.78 | 0.863 | R7 |
| -0.75 | r408_mu030 | -6.23 | -1.39 | 4.33 | 19.00-26.82 | 0.863 | R7 |
| -1.00 | d517_mu005 | -6.81 | -2.51 | 3.84 | 20.86-29.48 | 0.818 | — |
| -1.00 | d517_mu030 | -6.81 | -1.93 | 4.26 | 24.76-35.02 | 0.818 | R7 |
| -1.00 | d600_mu005 | -6.81 | -2.79 | 3.72 | 23.62-33.42 | 0.818 | — |
| -1.00 | d600_mu030 | -6.81 | -2.23 | 4.10 | 28.10-39.78 | 0.818 | R7 |
| -1.00 | r331_mu005 | -6.81 | -1.87 | 4.32 | 14.67-20.67 | 0.818 | R7 |
| -1.00 | r331_mu030 | -6.81 | -1.39 | 4.95 | 17.28-24.37 | 0.818 | R7 |
| -1.00 | r408_mu030 | -6.81 | -1.57 | 4.58 | 20.38-28.78 | 0.818 | R7 |

Per degree of rest toward engagement (nominal parts):
- hold −2.31°/°
- break +1.00°/°
- pull +5.8 N/° (lower, 517 μ 0.05) and +11.4 N/° (upper, 600 μ 0.30)
- held at 331 N μ 0.30 −1.3°/° on average (flattens past −0.5°)
- R1 −0.008 mm/° (1.379 → 1.371, limit ≥ 1.0)
- R3 (engagement, band 0.8-1.0 mm): 0.879 at 0°, 0.924 at −0.25°, 0.909 at −0.5°, 0.863 at −0.75°, 0.818 at −1.0°.
  It is the second limit to come close, 0.018 mm from its floor at −1.0°.
- R4 rises (limit ≥ 0.3 mm)

Apart from creep, only R3 comes near a limit before −1.0°. The pull floor at 331 N μ 0.05 is under 15 N at every rest.

## 3. Tolerance Monte Carlo

**Method.**
- Samples: TRIG-CHK1's d12 Monte Carlo (`chk1.sample`, uniform in every band, seed 1214), the bands TRIG-FIX's and
  TRIG-CHK1's Monte Carlo use. The bench sheet itself names none.
- Only the **pivot-position part** of each sample (`_piv`: part and plate hole position, clearance, on the nut, sear
  and trigger) can run on the steel-nut spec.
  - A sample that also moves faces, dowels or offsets makes `trigfix._spec_for` regenerate **TRIG-FIX's own**
    geometry from its parameters. That drops the TRIG-NUT spec and the rest rotation.
  - The 4 rows run that way were invalid: R3 2.84 mm, and the break was 2.47° at both μ 0.05 and μ 0.30. They are left
    out of the table and the json (`_job` docstring).
- The face, dowel and offset terms are added from TRIG-FIX's one-at-a-time d12 corners at 517 N μ 0.30
  (`docs/trigger_fix/trigfix_tables.json`):
  - on the break: st face +0.121°, ns face +0.107°, tail dowel x/z +0.057/+0.063°, nose dowel ≤ 0.015°, offsets ≤ 0.001°
  - sum 0.376°, RSS 0.184°, uniform-band 3σ ≈ 0.32°
  - on the hold: ≤ 0.23° (st face), no self-opening term
- Cross-check: TRIG-CHK1's full d12 Monte Carlo (n 20, all terms, its older spec) put the worst break 0.24-0.31° above
  its nominal (`docs/trigger_chk1/chk1_tables.json`, 517 N, μ 0.05-0.30).

| rest ° | load | n | hold ° | held ° worst | break ° | pull N (lower min – upper max) | R1 mm min | R3 mm | fails |
|---|---|---|---|---|---|---|---|---|---|
| -0.33 | d517_mu005 | 8 | -5.55 to -5.08 | -1.58 | 3.08-3.31 | 16.63-24.75 | 1.309 | 0.917-0.936 | — |
| -0.33 | d517_mu030 | 8 | -5.55 to -5.08 | -1.12 | 3.49-3.76 | 19.74-29.45 | 1.309 | 0.917-0.936 | — |
| -0.33 | d600_mu030 | 8 | -5.55 to -5.08 | -1.30 | 3.33-3.59 | 22.26-33.29 | 1.309 | 0.917-0.936 | — |
| -0.33 | r331_mu030 | 8 | -5.55 to -5.08 | -0.41 | 4.16-4.46 | 14.08-20.82 | 1.309 | 0.917-0.936 | R7 |
| -0.41 | d517_mu030 | 6 | -5.73 to -5.27 | -1.21 | 3.57-3.84 | 20.31-30.02 | 1.309 | 0.902-0.939 | — |
| -0.41 | d600_mu030 | 6 | -5.73 to -5.27 | -1.46 | 3.42-3.67 | 22.92-33.96 | 1.309 | 0.902-0.939 | — |
| -0.41 | r331_mu030 | 6 | -5.73 to -5.27 | -0.47 | 4.24-4.54 | 14.45-21.19 | 1.309 | 0.902-0.939 | R7 |
| -0.50 | d517_mu030 | 2 | -5.94 to -5.84 | -1.47 | 3.83-3.93 | 21.82-30.91 | 1.308 | 0.886-0.894 | — |
| -0.50 | r331_mu030 | 2 | -5.94 to -5.84 | -0.68 | 4.50-4.63 | 15.41-21.75 | 1.308 | 0.886-0.894 | R7 |

**Worst creep at 517 N μ 0.30 (the governing case):**

| rest | nominal break | pivot MC max | + face/dowel, RSS with pivot | + face/dowel, TRIG-CHK1 full-MC basis (+0.31) | worst-case linear stack |
|---|---|---|---|---|---|
| −0.33° (12° of bush) | 3.59° | 3.76° | **3.95°** | **3.90°** | 4.14° |
| −0.41° (15°) | 3.67° | 3.84° | 4.03° | 3.98° | 4.22° |
| −0.50° (18°) | 3.76° | 3.93° (n 2) | 4.12° | 4.07° | 4.31° |

Other limits across the Monte Carlo at −0.33°:
- Pull ≥ 16.63 N (floor 15) and ≤ 33.29 N (cap 45); with the face terms ±1 N (corners), still inside.
- Hold −5.08 to −5.55° (≤ −2; +0.23° face term at most).
- Held at 331 N μ 0.30 ≤ −0.41°.
- R1 ≥ 1.309 mm (≥ 1.0) and R3 0.917-0.936 mm (0.8-1.0).

The MC `fails` column shows R7 only on the real-load rows (information).

## 4. Chosen setting against today's nominal

hold / held / break / pull per case.

| Load case | today: rest 0° (marks to the rear) hold / held / break / pull | set point: rest -0.33° hold / held / break / pull | pivot MC at the set point (n) break / pull / held |
|---|---|---|---|
| d517_mu005 | -4.50 / -1.29 / 2.84 / 15.04-21.19 | -5.26 / -1.85 / 3.17 / 16.94-23.89 | (8) 3.08-3.31° / 16.63-24.75 N / worst -1.58° |
| d517_mu030 | -4.50 / -0.81 / 3.26 / 17.89-25.22 | -5.26 / -1.29 / 3.59 / 20.13-28.40 | (8) 3.49-3.76° / 19.74-29.45 N / worst -1.12° |
| d600_mu005 | -4.50 / -1.42 / 2.72 / 16.86-23.77 | -5.26 / -1.85 / 3.05 / 19.06-26.91 | — |
| d600_mu030 | -4.50 / -1.11 / 3.10 / 20.12-28.38 | -5.26 / -1.57 / 3.43 / 22.71-32.08 | (8) 3.33-3.59° / 22.26-33.29 N / worst -1.30° |
| r331_mu005 | -4.50 / -0.75 / 3.32 / 10.98-15.40 | -5.26 / -1.29 / 3.65 / 12.18-17.12 | — |
| r331_mu030 | -4.50 / -0.05 / 3.95 / 12.91-18.13 | -5.26 / -0.42 / 4.28 / 14.33-20.16 | (8) 4.16-4.46° / 14.08-20.82 N / worst -0.41° |
| r408_mu030 | -4.50 / -0.46 / 3.58 / 14.97-21.07 | -5.26 / -1.01 / 3.92 / 16.73-23.57 | — |

## Decisions

1. **The pull floor and the creep window stay judged at the design loads 517/600 N. R6 (hold ≤ −2° and no
   self-opening while held) is judged at every load, the real 331-408 N included.**
   - The spec also asks for pull ≥ 15 N at 331 N μ 0.05 and creep ≤ 4° at 331-408 N. That set is empty at every rest:
     - The floor at 331 N needs a rest heavier than −1.0°: 10.98 N at 0°, 14.67 N at −1.0°. Beyond −1.2° the sear
       lands on another trigger surface (TRIG-HW §6).
     - Creep at 331 N μ 0.30 is already 3.95° at today's rest, and every heavier rest exceeds 4°.
     - Today's setting fails the real-load floor too.
   - Alternatives:
     - (a) Judge creep at the real load and leave the rest at 0°. No hold gain, which is against Gabriel's 12-14 ask.
       The trigger also stays on the edge of self-opening at 331 N (−0.05°).
     - (b) Ask Gabriel. Not needed: no band is loosened against its own definition. R7/R8 are defined at 517/600 N,
       and TRIG-REVIEW-CHK's audited line keeps the floor/creep bands there and judges only self-opening at the real
       load.
   - Why: Gabriel ranks safety first within a reasonable pull. Creep over 4° at the real load is a feel limit, not a
     safety one (TRIG-REVIEW-CHK). The longer creep there (4.28° at the set point, 4.46° with tolerances) is more finger
     travel before the break, not less hold.
   - The real-load numbers are on the bench sheet, so Gabriel sees what he will feel in the bow.
2. **12° of bush down (rest −0.33°), not 15° or 18°.**
   - At 15° the governing creep with the face and dowel terms is 3.98-4.03°, so whether it passes depends on how the
     terms combine. At 12° it passes on both bases (3.90-3.95°). Only a worst-case linear stack of every tolerance at
     its end at once (4.14°) passes 4°.
   - Bench test 5 measures the break and backs off 7° above 4°, so that stack is caught on the real parts.
   - "The most hold" is therefore read as the most hold that passes the Monte Carlo with its estimate uncertainty, not
     the nominal-parts edge (−0.74°).
3. **Pivot-only Monte Carlo on the real spec, face/dowel terms added from TRIG-FIX's corners.**
   - The full d12 sample can't run on the steel-nut spec through this machinery (§3).
   - Alternatives: write a steel-spec regenerator for face/dowel deviations. That is a new geometry path, out of scope
     and out of the session budget.
   - The pivot terms are the largest (±0.15° each on the break in the corners) and run on the real geometry. The
     others are one-at-a-time deltas from the nearest geometry (TRIG-FIX).
4. **Test 2b fallback changed.** If 2b fails at 12° down, he goes to 19° down (rest −0.52°), but only if test 5's break
   at 517 N stays ≤ 4°. Never past 25°. If it still fails, stop and report.
   - The old fallback (7° down from 0) is now inside the set point.
5. **The recorded hw_twin.json / review_twin.json rows are not re-run** (§1).
   - Their twin values don't change; only the R6 verdict flips on 7 rows, shown above.
   - Re-running 44 cases on a contended PC would only rewrite those verdicts.
   - Every row of this task is judged with the new rule.
6. **No CAD change.** The bush, the bolt and the slot allow ±1.585°. The set point is −0.33°, inside the ±1.0° the
   bench sheet already allows.
7. **Merge with main after TRIG-STOPS: bench sheet keeps both sides, no re-run.**
   - Kept from TRIG-STOPS: soft stops (designs F and S), tests 0b/0c, no loaded release (tests 1, 2b, 3, 5, 8, 9 and
     the 100/300 N steps) until both soft stops are fitted and under the 0.25 J rig rule, the design-S sear spring
     (0.71-0.80 kg on the 198.6° jig), sleeve checks in tests 8-9.
   - Kept from TRIG-HOLD: the 12° down set point (§2 step 6, §3), the set-point twin numbers in tests 1, 2b, 5, 9.
   - No re-run: design S's sear spring (48.7-54.9 N·mm installed, latch closing 38.3-43.1 N·mm, TRIG-STOPS) sits
     inside the 45-55 N·mm / 36.5-44.7 closing band this task's twin used, and design S changes only the lobe's stop
     corner, not the sear-trigger engagement faces. So hold, pull and creep above stand (`simulated`).
