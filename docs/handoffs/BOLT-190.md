# BOLT-190: the lightest bolt is 190 gr, not 154 gr (Gabriel 12-17)

## Plain summary

- **Cam H1 root at 190 gr: fatigue factor 1.017 (passes, TIGHT).** The fillet sees 352.8 MPa against 358.9 MPa allowed
  at 25 000 cycles. It was 0.898 at 154 gr. Computed exactly as E37-SWITCH F1; no limit changed. `simulated` loads,
  `assumed` S-N.
- **The exact bolt mass that gives 1.0 is 185.0 gr.** With LIMB-PATH's +1.5 % cable force carried onto the shot
  (an estimate: LIMB-PATH measured it on the static full-draw pose, not on a shot), 190 gr gives 1.002 and 1.0 is at
  189.4 gr. So 190 gr holds in both readings, with almost nothing to spare in the second.
- **The shot at 190 gr** (twin shot_dynamics, p2_sized today, E37, as-built tip 73.08 g per side, EA 222.5 kN,
  `simulated`): **45.95 m/s, 13.00 J at the bolt, efficiency 81.1 %**. At 154 gr: 49.55 m/s, 12.25 J, 76.5 %.
  The bolt is 7 % slower, carries 0.75 J more and loads the cable 11.7 % less (Ts 1404 against 1591 N).
- **Today's 154 gr shot equals E37-SWITCH's to the last digit** (Ts 1590.785 N). Nothing in the twin's shot has
  moved since then. The coordinator's 180 gr chart row is reproduced too: 46.87 m/s, 12.81 J, 80.0 %.
- **What switched.** These now use 190 gr. 250 and about 400 gr are unchanged.
  - p2_sized, the twin's design build, runs 190 / 250 / 400 gr. It keeps 154 gr as a regression row.
  - The 11 J floor row uses 190 / 250 / 400. Since main's TWIN-REVIEW-FIX its value is 0.74 x the energy for the shot
    (11.21 J on p2_sized at E35), which the bolt switch does not move; 0.74 was audited at 154 gr, so at 190 gr it is
    a lower bound.
  - The viewer has a 190 reference button, and the 154 button stays.
  - E37-SWITCH's verdict table points to the 190 gr re-judgement.
  - Two shopping-list rows: the cam bearing and the knob screw.
- **Verdicts at 190 gr.** Every shot row gets better by about 12 %. Two rows change class:
  - cam H1 fatigue: FAIL -> TIGHT;
  - Koyo cam bearing static safety: 0.96 -> 1.08.

  The Tensioner at knob (c) still fails fatigue (wing 0.92, root 0.994). It is not a build setting (Gabriel 12-17:
  knob (c) not used). At (b) it passes, 1.27.
- **Bench sheet:** there is no 154 gr row in it. The only bench sheet is the trigger's, and it has no bolt-mass row.
  **Shopping list:** bolts are not bought, they are made, so no bolt row changes. Only the two load-based rows above
  changed.

## Rows, 154 gr -> 190 gr

Shot loads, twin p2_sized, E 37, tip 73.08 g, EA 222.5 kN (`docs/bolt/bolt_190/twin_runs.json`, `simulated`):

| bolt gr | v m/s | KE J | η | Ts peak N | Tp peak N | axle peak N | clamp peak N | cam H1 F1 factor | with +1.5 % (est.) |
|---|---|---|---|---|---|---|---|---|---|
| 154 (regression) | 49.55 | 12.250 | 0.765 | 1590.8 | 724.0 | 2038.7 | 1721.8 | 0.898 | 0.885 |
| 180 | 46.87 | 12.812 | 0.800 | 1453.1 | 661.3 | 1862.1 | 1573.2 | 0.983 | 0.969 |
| 185 | 46.40 | 12.906 | 0.806 | 1428.4 | 650.0 | 1830.4 | 1546.5 | 1.000 | 0.985 |
| **190 (design)** | **45.95** | **12.996** | **0.811** | **1404.3** | **639.0** | **1799.6** | **1520.5** | **1.017** | **1.002** |
| 200 | 45.07 | 13.165 | 0.822 | 1357.8 | 617.8 | 1740.0 | 1470.4 | 1.052 | 1.036 |
| 250 (unchanged) | 41.32 | 13.829 | 0.863 | 1155.3 | 525.3 | 1480.3 | 1252.0 | 1.236 | 1.218 |
| 400 (unchanged) | 33.84 | 14.842 | 0.926 | 752.8 | 340.8 | 964.1 | 818.2 | 1.897 | 1.869 |

E_shot 16.020 J. Dry fire is unchanged: Ts 1488.7 N, axle 1891.9 N. Ratios 190 / 154: Ts ×0.8828, axle ×0.8827.

Every row that was a design case at 154 gr. The full table, with its basis per row, is
`docs/bolt/bolt_190/rows.md`, made by `rows.py`:

| id | file | row | 154 gr | 190 gr | limit | margin 154 -> 190 | class |
|---|---|---|---|---|---|---|---|
| F1 | docs/e37_switch/verdicts.md | cam H1 boss root, fatigue 25 000 cycles, MPa | 399.7 | 352.8 | 358.9 | 0.898 -> **1.017** | **FAIL -> TIGHT** |
| H6 | same | cam H1 boss root vs Sy, MPa | 399.7 | 352.8 | 503 | 1.258 -> 1.426 | PASS |
| H1 | same | Tensioner #1 S-root vs Sy, MPa | 441.7 | 389.9 | 503 | 1.139 -> 1.290 | PASS |
| H2 | same | Tensioner wing at (c) vs Sy, MPa | 450.8 | 397.9 | 503 | 1.116 -> 1.264 | PASS |
| H3 | same | Tensioner N4 root at (c) vs Sy, MPa | 419.4 | 370.2 | 503 | 1.199 -> 1.359 | PASS |
| H4 | same | CableKnob lip at 8 kN preload, MPa | 359.2 | 348.1 | 503 | 1.400 -> 1.445 | PASS |
| H5 | same | LimbClamp blind-bore corner vs Sy, MPa | 191.7 | 169.2 | 503 | 2.624 -> 2.973 | PASS |
| H7 | same | CableKnob M6 screw at 8 kN, arm 3.5 (margin) | 0.92 | ≥ 0.92 | 1 | not re-derived (preload-dominated; it can only rise) | FAIL (the 8 kN case; the build's band is SL-F07) |
| F3 | same | Tensioner wing at (c), fatigue, MPa | 442.1 | 390.3 | 358.9 | 0.812 -> 0.920 | FAIL ((c) not used) |
| F4 | same | Tensioner N4 root at (c), fatigue, MPa | 408.9 | 361.0 | 358.9 | 0.878 -> 0.994 | FAIL ((c) not used) |
| F5 | same | Tensioner wing at (b), fatigue, MPa | 319.9 | 282.4 | 358.9 | 1.122 -> 1.271 | PASS |
| F6 | same | LimbClamp corner, fatigue, MPa | 191.7 | 169.2 | 358.9 | 1.873 -> 2.121 | PASS |
| F10 | same | cam primary post root, fatigue, MPa | 195.0 | 172.2 | 358.9 | 1.840 -> 2.085 | PASS |
| SL-P30 | docs/procurement/SHOPPING_LIST.md, shopping_list.csv | cam bearing HK0608 C0 / axle peak: Koyo / SKF / INA | 0.96 / 0.85 / 0.81 (on 2.04 kN) | 1.08 / 0.96 / 0.92 (on 1.80 kN) | 3 (Schaeffler) | kept under the inspection rule, as before | unchanged |
| SL-F07 | same | CableKnob M6 at the band top 5.83 kN, arm 3.5, torsion kept: 10.9 / 12.9 / 7075 lip | 1.03 / 1.21 / 1.30 | 1.12 / 1.31 / 1.38 | 1 | the torque band (5.0-5.6 N·m) is unchanged: its top is set by the lip and its bottom by the dry fire | PASS |
| floor | px2_twin/core/targets.py | bolt_energy_floor_target: least of Gabriel's bolts, p2_sized build at nominal E35. After the merge of main (TWIN-REVIEW-FIX) the row's value is 0.74 x E_shot (SHOT-FLEX best estimate, audited at 154 gr), so only its bolt (name, chronograph speed) moves | 11.21 J at "154 gr" (0.74 x 15.154 J) | 11.21 J at "190 gr" (same value; idealised shot_dynamics row named in the note 11.70 -> 12.40 J) | 11 J | +0.21 J, unchanged | PASS |
| build | data/twin/builds/p2_sized.json | bolts_gr | 154 / 250 / 400 | 154 (regression) / 190 / 250 / 400 | - | - | - |
| UI | px2_twin/web/3d/shot.js | reference bolt buttons | 154 / 250 / 400 | 154 (regression) / 190 / 250 / 400 | - | - | - |

The shopping list's old 1.9 kN bearing load was set before the as-built tip. With the tip, 154 gr gives 2.04 kN. The
"154 gr" column above uses the twin's 2.04 kN, so its bearing margins are lower than the 1.03 / 0.91 printed in the
list before. The list now prints the 190 gr figures and keeps the old ones in brackets.

Rule 2 (sensitivity), checked. F1 sits within 2 % of its limit, so every input that moves it is named:
- **Bolt mass:** about 0.35 % per gr near 190.
- **LIMB-PATH +1.5 %** (estimate): -0.015.
- **Tensioner take-up:** +0.9 mm costs about 0.05 (STR-REPOSE: 0.90 -> 0.85 at 154 gr). Today's take-up is the one
  Gabriel kept on 12-16, and nothing here changes it.
- **E and tip mass:** fixed by the lock (E37, as-built tip).

The S-N model is the larger uncertainty, about 8 % between the two models. F1 already uses the lower one, as E37-SWITCH
did.

## Not switched (stay at 154 gr, on purpose)

Each of these is a record or a Run 1 model, not the design case:
- **p2_pick and p2_pick_strbal:** BAL-04's comparison builds, which test_build reproduces at 154 gr.
- **shot_dynamics.sim.BOLTS_GR:** the default for the Run 1 presets. test_twinchk's engine hash pins it.
- **shot_energy:** BAL-02's upper-estimate model and masses. test_masses pins 154 gr.
- **The bolt plugin's B154 rod:** BAL-08 / BOLT-NOCK geometry. There is no B190 rod yet: see ideas.
- **Solved FE fields named `shot_154gr_*`:** they are solved states, which the twin scales per sample on Ts (linear).
  The FE-CAM field therefore shows the 190 gr shot at ×0.8828 of the 154 gr one.
- **Study scripts and reports of finished tasks:** history.

## Tests

**The p2_sized build at nominal E35** (run_build, cached in scratch/twin_cache, `simulated`). The rows read, bolt gr:
v m/s, KE J, Ts N:
- 154: 48.42, 11.70, 1521.6. This equals E37-SWITCH's E35 row.
- **190: 44.88, 12.40, 1337.2.**
- 250: 40.32, 13.17, 1093.5.
- 400: 32.96, 14.08, 714.1.

After merging main (TWIN-REVIEW-FIX), the floor row reads "Bolt energy at 190 gr, best-estimate efficiency",
11.21 J (0.74 x E_shot 15.154 J), PASS; its note names shot_dynamics' 190 gr row, 12.40 J.

**Results of the targeted tests**, one pytest at a time:
- `tests/test_line_endings.py`: 4 passed.
- `px2_twin/sims/shot_dynamics/test_sim.py`: 12 passed.
- `px2_twin/twin/test_build.py`: 14 passed, 4 skipped.
- `tests/test_twin_consistency.py`: 17 passed.
- `tests/test_twin_api.py`: all passed except `test_cache_memory_disk_and_timings`. That test failed twice (cache hit
  1.9 / 2.3 s against 1.0 s) while p2_sized's new definition was uncached: the test client's server warms the
  default build in the background, a 41 min build that loaded the CPU. Once p2_sized was built and cached, the test
  passed alone. The merge suite skips this timing on its fresh cache (PX2_TWIN_CACHE_DIR), and the orchestrator's
  post-merge pre-warm builds the new p2_sized.
- Also run: `px2_twin/twin/test_twinchk.py -k item1`: 1 passed. This is p2_pick's floor row on the old set.
- **After merging main (12-18), rerun one at a time:** test_line_endings 4 passed; shot_dynamics/test_sim 12 passed;
  tests/test_targets.py 14 passed; test_twinchk -k item1 1 passed; twin/test_build 14 passed, 4 skipped;
  test_twin_consistency 17 passed; test_twin_api 15 passed (the timing test passed too, p2_sized now cached).
  test_twinchk in full (engine hash on the Run 1 presets) did not finish within 15 min and was stopped; it is not in
  the targeted list.


- **Added, beside the 154 gr ones, which stay unchanged:**
  - `px2_twin/sims/shot_dynamics/test_sim.py`: `test_energy_conserved_190`, and in `test_limits_heavy_bolt_and_stiff_string`
    the 190 gr efficiency sits between 154 and 250.
  - `px2_twin/twin/test_build.py`: `test_sized_runs_the_190_gr_design_bolt_and_keeps_154_as_regression` and
    `test_bolt190_cam_h1_root_factor_recorded`. The second test checks that the recorded run equals E37-SWITCH at
    154 gr, and that F1 is at least 1.0 at 190 gr and still 0.898 at 154 gr.
- **No threshold or pinned number changed.**
- **Wanted, for the coordinator to decide** (not done):
  - `px2_twin/twin/test_toy_shot_pack.py`: its p2_sized bake uses the 154 gr row. A 190 gr bake beside it would test the
    design bolt. Not added, because each bake re-runs the shot and the ring-down, minutes per case.
  - `px2_twin/web/3d/checks/render_checks.py`: clicks the 154 and 400 buttons. Clicking 190 instead of 154 would test
    the design bolt's colours. Left alone because it is a browser self-check.

## Decisions

1. **154 gr is kept as a regression row in p2_sized, not removed.**
   - Alternative: the bolt list 190 / 250 / 400 only.
   - Rejected because test_toy_shot_pack reads p2_sized's own 154 gr row, and the acceptance keeps 154 gr tests as
     regression rows.
   - Cost: one extra shot per build, about 15 s.
2. **The 11 J floor row is judged on 190 / 250 / 400 whenever a build runs all three, else on 154 / 250 / 400.**
   - The comparison builds p2_pick and p2_pick_strbal run only the old set, and test_twinchk checks them on it.
   - Alternative: add 190 gr to the comparison builds. Rejected: it disturbs BAL-04's reproduction builds for no design
     gain.
   - Merge with main (TWIN-REVIEW-FIX, which moved this row onto SHOT-FLEX's 0.74 x E_shot): both kept. The row
     picks its bolt set as above and its value is 0.74 x E_shot. Alternative: an efficiency for 190 gr. Rejected: no
     audited 190 gr efficiency exists, and the 154 gr one is lower (shot_dynamics: 76.5 % at 154 gr, 81.1 % at 190 gr,
     E37), so applying it at 190 gr only understates the margin. No number or threshold changed.
3. **The viewer gets a 190 reference button, and 154 stays as "regression bolt".**
   - The spec keeps the twin's look. One more button of the same kind is the smallest change that shows the design
     bolt.
   - render_checks clicks the 154 button, so removing it would break a browser check.
4. **Rows scaled, not re-solved, as E37-SWITCH did** (its decision 1). Every source is linear elastic. The twin's FE
   field uses the same linear scaling on Ts.
5. **The F1 basis is unchanged:** FE-1212's 352.9 MPa at Ts 1404.6 N, the lower of the two S-N models, and
   358.9 MPa at 25 000 cycles. The 190 gr result is reported both as computed (1.017) and with LIMB-PATH's +1.5 %
   (1.002), because the lock's "about 190 gr" counted that estimate.
6. **E37-SWITCH's verdict files are not rewritten.** A header line in verdicts.md (from verdicts.py; verdicts.json is
   byte-identical) points to the 190 gr re-judgement. The 154 gr rows stay as the record.

## For the coordinator (protected files)

- **DESIGN_LOCK section 2, line "Lightest bolt 190 gr":** append "BOLT-190: at 190 gr (twin, E37, as-built tip)
  45.95 m/s, 13.00 J, η 81.1 %. Cam H1 root fatigue factor 1.017 (1.002 with LIMB-PATH's +1.5 %, estimate). 1.0 is
  at 185.0 gr (189.4 gr with the +1.5 %). docs/handoffs/BOLT-190.md."
- **DESIGN_LOCK section 2, design-life line (E37-SWITCH):** "the cam H1 root fails at 154 gr (0.90)" -> "passes at the
  190 gr design bolt (1.017, BOLT-190; 0.90 at 154 gr)".
