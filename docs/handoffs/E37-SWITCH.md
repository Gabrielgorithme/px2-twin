# E37-SWITCH: limb-stiffness design case E40 -> E37, as-built tip mass, fatigue at 25 000 cycles

## Plain summary

- **How many places.** I found 54 checks that used E40 as the design case or were judged on a cycle count. All of them
  are re-judged in one table (`docs/e37_switch/verdicts.md`, made by `docs/e37_switch/verdicts.py`).
  - 25 static, cocking and latched rows;
  - 7 rows at a 154 gr shot;
  - 5 dry-fire rows;
  - 10 fatigue rows at 25 000 cycles;
  - 7 cycle-count verdicts quoted unchanged from audited tasks (they are judged at 517 / 600 N, not at an E).

  One live margin table in the twin used E40. It now uses E37:
  - TWIN-12's hand rows (`docs/twin/hand_rows.json`, `px2_twin/effort/rows_hand.json`): the scaled cases `*_E40x`
    (×40/35) became `*_E37x` (×37/35).

  The twin's default build p2_sized now uses the as-built tip assembly, **73.08 g per side** (was 61.43 g).

  Everything else that says E40 is one of these. None of them sets the design case, so they stay as they are:
  - a solved FE state that the timeline scales to each sample's own load;
  - a source's named solved state;
  - Run 1 or Run 2 study history;
  - a CAD material card;
  - a frozen file.
- **What changed (simulated, twin p2_sized).**
  - Every static, cocking and latched force goes down by exactly **37/40 = 0.925**.
  - A 154 gr shot's peak loads scale by 0.937 for E alone. The heavier as-built tip then **raises them by 8.1 %**, so a
    shot at E37 with the real tip loads the cable 1.3 % more than the old E40 basis. Shot rows got slightly worse, not
    better.
  - A dry fire at EA 270 kN goes down by 0.977.
- **Verdicts.** Five checks change class. All five move toward passing, and nothing newly fails:
  - hand force with the CableKnob at (b): TIGHT -> PASS;
  - crank pin, if it were generic steel: TIGHT -> PASS;
  - carriage M2.5 screw oiled: TIGHT -> PASS;
  - carriage M2.5 screw dry: **FAIL -> TIGHT** (0.96 -> 1.04);
  - PlateSliderV3_M window corner: TIGHT -> PASS.
- **Fatigue at 25 000 cycles.** Fatigue now counts 5 000 shots × 5 = 25 000 cycles (it was 10^5).
  - **The cam's H1 root still fails at a 154 gr shot: 0.90.** It was 0.96 at E35 with 10^5 cycles. The longer life
    helps, but the heavier tip takes more away. This was already open (BUILD_READINESS item 8). At 250 gr it passes, 1.24.
  - **The Tensioner at knob (c) still fails: wing 0.81, root 0.88.** At knob (b) it passes, 1.12.
  - The LimbClamp corner passes (1.87), the moving outer plate passes (1.29), and the MidPlateV2 bridges pass (2.5 and 2.8).
  - The sear stays steel (SEAR-7075B, quoted).
- **Energy (the 11 J floor, judged at nominal E35).** 154 gr with the as-built tip:
  - the twin's shot model gives 11.70 J (was 12.01 J), 48.42 m/s (was 49.05);
  - SHOT-FLEX's loss model, re-run with the as-built tip: 11.30 J (was 11.59 J on today's code), still above the floor
    by 0.30 J.

  250 gr gives 13.17 J (was 13.38). No limit was changed.
- **Not done here (protected files).** DESIGN_LOCK, QUEUE.json and docs/established are the coordinator's. Each line
  to change is listed under "For the coordinator". No pending task's acceptance text names E40, so none needs a change.
- No CAD change, no resize, no limit or tolerance loosened.

## 1. Load ratios (re-run, `simulated`)

The twin's p2_sized went through draw_force (on both seats and on STR-03's holders), carriage_statics, shot_energy and
shot_dynamics, using `px2_twin.twin.build`'s own calls. Only E and `tip_assembly_total` were changed:
`docs/e37_switch/twin_runs.py`, `twin_dry.py`, and the summary `twin_runs.json`. Old tip = 61.43 g (the CAD-01 export's
rest 43.89 g plus the TWIN-MESH cam 17.54 g). New tip = 73.08 g (BOW-CAD: 72.89 g in the CAD with the HK0608, plus
0.19 g for the POM spacers).

| quantity (p2_sized) | E35 | E37 | E40 | E37/E40 |
|---|---|---|---|---|
| string force latched on the nut seat, N | 363.4 | 384.1 | 415.3 | 0.9250 |
| rear stop on STR-03's holders (600 N hard limit), N | 436.9 | 461.9 | 499.4 | 0.9250 |
| worst hand force (carriage_statics), N | 85.4 | 90.3 | 97.6 | 0.9250 |
| stored energy, J | 15.34 | 16.22 | 17.53 | 0.9250 |
| limb bending strain at full draw, % | 0.7492 | 0.7492 | 0.7492 | 1 (set by the geometry) |

| shot, tip old -> as built | E35 | E37 | E40 |
|---|---|---|---|
| 154 gr Ts peak, N | 1404.6 -> 1521.6 | 1471.6 -> 1590.8 | 1570.4 -> 1692.1 |
| 154 gr axle peak, N | 1801.9 -> 1950.1 | 1888.0 -> 2038.7 | 2014.7 -> 2168.7 |
| 250 gr Ts peak, N | 985.4 -> 1093.5 | 1042.4 -> 1155.3 | 1123.6 -> 1244.0 |
| dry fire EA 270, Ts peak, N | | 1668.7 -> 1679.8 | 1718.9 (old tip) |
| dry fire EA 300, Ts peak, N | | 1780.2 -> 1792.4 | 1834.7 (old tip) |

Scaling factors the table uses:
- static ×0.9250;
- 154 gr shot from the old E40 basis: Ts ×1.0130, axle ×1.0119;
- from the old E35 basis: Ts ×1.1326;
- dry fire EA 270: ×0.9773;
- dry fire EA 300: ×0.9769.

Rule 2 (sensitivity), checked:
- The static rows depend on E only, and exactly linearly.
- At a shot, the tip mass moves the result 8 % and E (37 against 40) moves it 6 %. Both inputs are kept.
- For a dry fire, E moves it 2.3 % and the tip 0.7 %.

## 2. Verdict table (every row; the 5 that change class are bold)

Classes (my choice, see Decisions): FAIL < 1.00 <= TIGHT < 1.10 <= PASS, where margin = limit / value. The full
table, including the basis of every row, is `docs/e37_switch/verdicts.md`. Rows that changed, or that matter for the
fatigue question:

| id | check | old | new | margin old -> new | class |
|---|---|---|---|---|---|
| S1 | nut force at the rear stop, STR-03 pick, ≤ 600 N | 443.5 N (E40) | 410.2 N (E37) | 1.35 -> 1.46 | PASS |
| S2 | same, p2_sized re-run | 499.4 N | 461.9 N | 1.20 -> 1.30 | PASS |
| **S4** | hand force, knob (b), ≤ 120 N | 115.0 N | 106.4 N | 1.04 -> 1.13 | **TIGHT -> PASS** |
| S5 | hand force, knob (c), ≤ 120 N | 120.0 N | 111.0 N | 1.00 -> 1.08 | TIGHT |
| **S6** | crank pin, generic steel 620 MPa (the build uses the hardened dowel: S7, 2.24 -> 2.42) | 581.1 MPa | 537.5 MPa | 1.07 -> 1.15 | **TIGHT -> PASS** |
| **S11** | carriage M2.5 screw, no-gap margin, oiled | 1.08 | 1.17 | | **TIGHT -> PASS** |
| **S12** | same, dry | 0.96 | 1.04 | | **FAIL -> TIGHT** |
| **S16** | PlateSliderV3_M window corner r0.75 vs 358.9 at 25 000 cycles (PLATE-FIX) | 347.6 MPa | 321.6 MPa | 1.03 -> 1.12 | **TIGHT -> PASS** |
| S17 | OutPlateV2 in 6061 (FE-MOVE3) | 300.6 MPa | 278.0 MPa | 0.92 -> 0.99 | FAIL (7075 since PLATE-FIX: S18 1.19 -> 1.29 PASS) |
| H2 | Tensioner wing at (c), 154 gr | 445 MPa | 450.8 MPa | 1.13 -> 1.12 | PASS |
| H4 | CableKnob lip (7075), 8 kN preload, 154 gr | 358 MPa | 359.2 MPa | 1.41 -> 1.40 | PASS |
| H6 | cam H1 root trial 13 vs Sy, 154 gr | 394.6 (E40) | 399.7 MPa | 1.27 -> 1.26 | PASS |
| D1 | Tensioner T6 wing, dry fire C EA 270 | 494 MPa | 482.8 MPa | 1.02 -> 1.04 | TIGHT |
| D5 | dry fire with no yield (cam post), largest EA | 270 kN (E40) | 280 kN | capability | (the build's strings are EA 222.5) |
| F1 | **cam H1 root, 154 gr, fatigue** | 352.9 at 10^5, E35 old tip | 399.7 at 25 000, E37 + tip | 0.96 -> **0.90** | FAIL |
| F2 | cam H1 root, 250 gr, fatigue | 247.6 | 290.3 | 1.37 -> 1.24 | PASS |
| F3 | Tensioner wing (c), fatigue | 390.4 | 442.1 | 0.87 -> **0.81** | FAIL |
| F4 | Tensioner root (c), fatigue | 361.0 | 408.9 | 0.94 -> **0.88** | FAIL |
| F5 | Tensioner wing (b), fatigue | 282.4 | 319.9 | 1.20 -> 1.12 | PASS |
| F6 | LimbClamp R0.5 corner, fatigue | 189.4 | 191.7 | 1.90 -> 1.87 | PASS |
| F7 / F8 | MidPlateV2 front / stow bridge, SWT | 1.93 / 2.16 | | -> 2.54 / 2.84 | PASS |
| F9 | PlateSliderV3 notch R1.5, SWT | 239.0 | 221.1 | 1.27 -> 1.67 | PASS |
| F10 | cam primary post root, fatigue | 172.2 | 195.0 | 1.96 -> 1.84 | PASS |

Fatigue rows (F1-F5, F10) are each judged on their original S-N source:
- AS-SIZE: S 240 MPa at 10^5 reversed, Su 572, Goodman on a 0 -> max cycle, `assumed`. It gives one point only, so I
  extended it to 25 000 cycles with the project's Basquin slope b -0.143.
- The verdict also checks the project's 7075 model at 25 000 cycles (358.9 MPa Goodman), and uses the lower of the two
  margins.

Fatigue margins in the table are load margins (allowed smax / smax), the form PLATE-FIX and BOW-CAD use. On AS-SIZE's
own amplitude form (S / equivalent reversed stress) the same rows read as the sources quote them:
- F1 0.94 -> 0.95;
- F3 0.81 -> 0.81;
- F4 0.91 -> 0.92;
- F5 1.28 -> 1.32;
- F10 2.37 -> 2.49.

F1, F3 and F4 fail on both models:
- F1: 0.97 / 0.90;
- F3: 0.88 / 0.81;
- F4: 0.95 / 0.88.

Quoted, not E-dependent (judged at 517 / 600 N or at an infinite life):
- **SEAR-7075B:** the 7075 sear fails at the 5 000-shot life. S9' is 486 MPa and S12 is 473.5 MPa against Rp0.2 460
  (static, 600 N). The F5 lug is 409 MPa against 369.8 at 25 000 cycles. F3 passes (u 0.84). So "the sear stays
  steel" holds. The 14.8 N pull floor and S9' are not fatigue rows; TRIG-HOLD may raise the floor.
- TRIG-STOPS2 dowel: 796 MPa against 992 at 25 000 cycles.
- Release block: 906 MPa against the 1162 MPa shakedown limit. Shakedown is a no-ratchet limit, so the cycle count does
  not apply.
- Nut riser fillet: 763.5 MPa infinite-life Goodman at 517 N (u 0.876).
- R9a / cheek rows: judged at 600 N.
- Limb rule: 0.77 % at 10^5 × 10, unchanged by the lock.
- Strings: consumables.

Items the spec named:
- **Cam fatigue at 154 gr (BUILD_READINESS item 8):** F1, still failing (0.90).
- **Tensioner 10^5-shot life at knob C (item 9):** F3 and F4, still failing at (c); (b) passes (F5). The T6 wing
  (+2.5 mm, BOW-CAD) was not re-solved at a shot: it lowers the wing peak, not the root.
- **LimbClamp corner (item 4):** F6, quoting BOW-CAD with its load moved by ×1.0119.
- **Release block:** Q3.
- **Moving outer plate:** S18, quoting PLATE-FIX.
- **Carriage screw:** S11 and S12.

## 3. Pinned references regenerated (DESIGN_LOCK 5: "Yes, if shown")

`docs/twin/hand_rows.json` and `px2_twin/effort/rows_hand.json` were regenerated by their own recording path,
`python docs/twin/hand_rows.py --recorded`. The new `--recorded` option recomputes the cases from the E35 loads, rows and
geometry already recorded in the file. It runs no build, so nothing but the scaled design case moves.

Why not a full re-run: a fresh p2_pick build moved the E35 cases by 0.15 % (the latched force by 1.7 %). Those changes
come from merges since TWIN-12, not from E37.

- **Count:** 18 rows × 2 cases renamed `rear_stop_E40x` / `hand_peak_hooks_E40x` -> `*_E37x`, with values ×37/40.
- **18 `worst_case` names** follow the rename. The worst case itself is unchanged in every row.
- **15 `valid_for` texts** (the rows loaded by the midarm force) and the table note now name E37.
- **Largest change:** crank pin bending 581.115 -> 537.531 MPa, u 0.9367 -> 0.8664 (generic steel) and
  0.4470 -> 0.4135 (dowel).
- **Why:** DESIGN_LOCK 2's design case went from E40 to E37 (Gabriel 12-14).

The other rows (old -> new, rear stop):

| row | E40x | E37x |
|---|---|---|
| midarm_shank | 53.64 | 49.62 |
| lever_arm_bending (hand peak) | 91.81 | 84.92 |
| lever_pivot_pin_bending | 326.14 | 301.68 |
| body_plate_pivot_bore_bearing | 66.71 | 61.71 |

No test pins an `E40x` value: `px2_twin/effort/test_rows_hand.py` re-derives the structure and passes. No limit,
tolerance or check was changed.

## 4. Energy and bolt speed with the as-built tip (`simulated`, twin p2_sized shot_dynamics, EA 222.5 kN)

| bolt | E | KE J, old -> new tip | v m/s | η | Ts peak N | Tp peak N | axle peak N |
|---|---|---|---|---|---|---|---|
| 154 gr | 35 | 12.006 -> 11.700 | 49.05 -> 48.42 | 0.792 -> 0.772 | 1404.6 -> 1521.6 | 655.1 -> 693.0 | 1801.9 -> 1950.1 |
| 154 gr | 37 | 12.576 -> 12.250 | 50.20 -> 49.55 | 0.785 -> 0.765 | 1471.6 -> 1590.8 | 685.9 -> 724.0 | 1888.0 -> 2038.7 |
| 250 gr | 35 | 13.376 -> 13.171 | 40.64 -> 40.32 | 0.883 -> 0.869 | 985.4 -> 1093.5 | 458.7 -> 497.4 | 1263.7 -> 1401.0 |
| 250 gr | 37 | 14.059 -> 13.829 | 41.66 -> 41.32 | 0.878 -> 0.863 | 1042.4 -> 1155.3 | 485.0 -> 525.3 | 1336.8 -> 1480.3 |
| 400 gr | 35 | 14.185 -> 14.077 | 33.08 -> 32.96 | 0.936 -> 0.929 | 632.1 -> 714.1 | 292.3 -> 323.3 | 810.2 -> 914.5 |

BOW-CAD estimated about -0.3 % speed from its own +3.1 g. The twin moves from 61.43 to 73.08 g (+11.65 g; the CAD-01
export was lighter still), so speed drops 1.3 % and the peak loads rise 8-13 %.

**SHOT-FLEX's loss model, re-run** (`docs/e37_switch/shot_flex_tip.py` -> `shot_flex_tip.json`, `simulated`). These
are BAL-11's four losses at their nominal options: 154 / 250 gr, EA 222.5 kN, E35. The same code ran with each tip.
Today's twin gives E_shot 15.154 J; SHOT-FLEX's 11.28 J was computed on 14.394 J, before later twin merges.

| bolt | BAL-03, old -> as-built tip | all four losses, old -> as-built tip | v m/s (all four) |
|---|---|---|---|
| 154 gr | 12.006 -> 11.700 J | **11.586 -> 11.297 J** (η 0.7645 -> 0.7454) | 48.19 -> 47.58 |
| 250 gr | 13.376 -> 13.171 J | 12.864 -> 12.682 J | 39.85 -> 39.57 |

**The 11 J floor at 154 gr still holds on the loss model, by 0.30 J** (η 0.7454; it needs 0.7259 on today's E_shot).
SHOT-FLEX's best estimate takes off another 0.045 η for unmodelled terms. That gives η 0.700, about 10.61 J, under
the floor as before (it was 10.64 J): only a chronograph settles it (BUILD_READINESS item 10). No limit was changed.

## 5. What says E40 and stays (decided, see Decisions)

- **Solved FE fields** keep their solved load-case names:
  - manifest.d FE-RISER, FE-RISER2, FE-COCK, FE-HANDLE, FE-LIMB, FE-MOVE3;
  - manifest.json `*_E40_c*`;
  - `limb_load.js` FE_LIMB / LIMB_ROOT keys.

  These are the states that were solved. The twin scales each one to the sample's own load (E35 nominal). The design
  case is judged in the table above, by the same linear scaling.
- **Source-named cases** in `px2_twin/effort/rows.json`:
  - limb_root_crown_pressure `full_draw_E40`, `rear_stop_E40`, `*_cushion100`;
  - slider_spacer `mean_pressure_E40_MPa`;
  - the STR-16 notch `cases_scaled_from_E40`.

  These are keys into the source files, and `test_effort.py` re-derives them.
- **Study scripts and results** of finished tasks (string_opt, carriage_statics studies, docs/fe/*, docs/tens_opt,
  docs/dryfire, ...): history, as solved.
- **`px2_twin/core/drift.py`:** the 40 GPa of the SolidWorks material card (a card, not the design case).
- **`data/presets/cad_baseline.json` E 40:** a frozen file.
- **`data/validation.json`:** no E40 (the only matches are hash strings).

## Decisions

1. **Scale rather than re-solve the FE rows.**
   - Each E40 stress is multiplied by the ratio of the load that drives it, read from the twin re-run (static ×0.925;
     shot Ts ×1.0130 or axle ×1.0119; dry fire ×0.977).
   - Alternative: re-solve every FE study at E37. That is about 15 studies and hours on Winder.
   - Why: every source is linear elastic and already scaled itself between E30 and E40 the same way, and section 0 says
     disturb the least.
   - I did not use the static 37/40 on shot rows: the twin shows shots are sub-linear in E, and the tip mass dominates.
2. **The tip mass enters the shot rows together with E37.**
   - The coordinator asked for both, and they act on the same loads. Without the tip, shot rows would read 6 % too
     low (unconservative).
3. **The twin's p2_sized takes the as-built tip.** A new `tip_assembly_mass` entry (73.08 g, `assumed`: CAD volume ×
   database density, bearing as a solid tube) is read by `cam_mass_overrides`.
   - p2_pick and p2_pick_strbal stay as the comparison rows.
   - The extra 11.65 g sits at the export's tip-rest CoM and radius of gyration (assumed).
   - Alternative: report only. Rejected, because the coordinator said "switch".
4. **The FE fields solved at E40 stay named and shown as solved** (section 5).
   - Relabelling them E37 would be dishonest. Rescaling them into new fields adds data without adding information,
     because the timeline already scales them per sample.
5. **Margin classes FAIL < 1.00 <= TIGHT < 1.10 <= PASS.**
   - No class scheme existed. 1.10 matches the "within 10 % of a limit" line of the builder rules.
6. **Fatigue on both S-N models, lower margin used.**
   - AS-SIZE's source has no slope, so I extended it with the project's Basquin b -0.143.
   - The two models differ by about 8 %, and taking the lower margin is the conservative choice.
   - No verdict depends on which model is used.
7. **Hand rows regenerated with `--recorded`** (section 3), so that only the E-case moves.
8. **M6 CableKnob screw (H7) not re-derived.**
   - Its margin is preload-dominated and AS-SIZE-FE does not split it, so the cable share (+1.3 %) moves it well under
     1 %.
   - The class (FAIL at arm 3.5 mm and 8 kN) is unchanged. The torque item (BUILD_READINESS 3) is where it is decided.
9. **Merge fix (round 2): the ring-down carries BAL-03's end time as given.**
   - The merge suite failed `test_toy_shot_pack.py::test_every_peak_and_its_time_exactly_as_stored`:
     `end_bal03` 8.18349999999786 ms against the row's `t_end_ms` 8.183499999997858 ms. `ringdown.py` turned the
     row's ms into s and back (`t_aud * 1e3`), which is not exact; with the new tip mass it lost the last bit.
   - Fix in `px2_twin/sims/shot_dynamics/ringdown.py`: `audited_end_ms` and `window_ms` use the row's ms value
     directly. The test is unchanged; no number moves beyond 1e-15 ms.
   - Alternative: compare with a tolerance in the test. Rejected: rule 6, and the test is right to ask for the stored
     value.

## For the coordinator (protected files: apply or reject)

DESIGN_LOCK.md (line numbers as of main 219a56c9):
- **L104:** "...the worst hook force is 443.5 N at the E40 rear stop" -> add "; 410.2 N at the design case E37
  (×37/40, E37-SWITCH)".
- **L131:** "so the slot end is about 345 / 503, margin about 1.46" -> add "(E37 with the as-built tip: 337 / 503,
  1.49, E37-SWITCH)".
- **L193:** "the 3x27 crank pin reaches 581 MPa at the rear stop at E40, which is 0.94 of generic alloy steel (620 MPa)
  and 0.45 of a hardened dowel" -> "537.5 MPa at the E37 rear stop, 0.87 of generic alloy steel and 0.41 of a hardened
  dowel (581 / 0.94 / 0.45 at E40)".
- **L195:** "The no-gap margin at the E40 rear stop is 1.08 oiled and 0.96 dry" -> "at the E37 rear stop 1.17 oiled
  and 1.04 dry (1.08 / 0.96 at E40; E37-SWITCH)". The oiled rule stays.
- **L102:** append "Done: docs/handoffs/E37-SWITCH.md (table docs/e37_switch/verdicts.md); the twin's p2_sized shot
  uses the as-built tip 73.08 g per side."
- **Section 2, design life:** append "E37-SWITCH: at 25 000 cycles with the as-built tip, the cam H1 root fails at
  154 gr (0.90; 1.24 at 250 gr) and the Tensioner at knob (c) fails (wing 0.81, root 0.88; (b) 1.12). Both were
  already open (BUILD_READINESS 8, 9)."

docs/established (append the E37 value after the E40 one; the established files are yours):
- **STR-03.md L3:** 410.2 N at E37; hand 97.7 N at E37.
- **STR-03.md L5:** 592 N at E37.
- **TENS-OPT.md L3:** 106.4 / 111.0 N at E37.
- **TWIN-12.md L3:** 537.5 MPa, u 0.866 at E37.
- **TWIN-12.md L4:** 84.9 MPa, u 0.308.
- **TWIN-12.md L5:** 301.7 MPa, u 0.486.
- **STR-SEAT.md L3:** 409.6 N at E37.
- **CAD-C.md L3:** 224.8 MPa at E37.
- **CAR-W.md L4:** 1012 N at E37.
- **MID-BR.md L3:** SF ≥ 1.67 at E37; SWT 2.54 at 25 000 cycles.
- **CAD-STOW.md L3:** SF 3.90; SWT 2.84 at 25 000 cycles.
- **FE-CCX.md L3:** 71.0-72.2 MPa at E37.
- **FE-HANDLE.md L5:** u 0.009 at E37.
- **STR-08.md L5:** 147 MPa at E37.
- **DRY-FIX.md L3:** 482.8 MPa, margin 1.04 at E37 + as-built tip.
- **HANDLES.md L3:** 2.21 / 1.29.
- **AS-SIZE.md L3:** E37 + as-built tip: about EA 280.
- **AS-SIZE-FE.md L3:** 359.2 MPa at E37 + tip (1.40 in 7075).
- **FE-BOW.md L3:** 441.7 MPa, 1.14 at E37 + tip.
- **TENS-ROOT2.md L3:** 450.8 MPa, 1.12 at E37 + tip.
- **BOW-CAD.md L3:** 191.7 MPa, margin 1.87 at E37 + tip.
- **BOW-CAD.md L4:** add "the twin's p2_sized uses 73.08 g since E37-SWITCH".
- **SHOT-FLEX.md L3:** with the as-built tip 73.08 g, 154 gr all four losses gives 11.30 J (η 0.745) on today's E_shot
  15.154 J (11.59 J with the old tip). The floor still holds by 0.30 J; the best estimate is about 10.61 J.

QUEUE.json: no change. No pending task's title, acceptance or spec names E40 or the old life (checked: TWIN-REVIEW-FIX,
SAFE-SOURCE, SEAR-BUSH, TRIG-STOCK, PINS-SIMPLE, TRIG-HOLD, CUT-READY, the TOY-* tasks, PERF-FLAKE, LIMB-RESHAPE-CHK,
SEAR-CHK). SEAR-CHK already says 25,000 cycles.

## Tests

Each run below used `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest`, one at a time:
- `tests/test_line_endings.py`: 4 passed.
- `tests/test_twin_consistency.py`: 17 passed (40 min on a busy PC: uncached p2_pick_strbal build).
- `px2_twin/effort`: 342 passed.
- `px2_twin/twin/test_build.py`: 12 passed, 4 skipped (35 min: uncached builds). It includes the new `test_sized_uses_the_as_built_tip_assembly`.

- Round 2 (after the ring-down fix): `px2_twin/twin/test_toy_shot_pack.py` + `px2_twin/sims/shot_dynamics/test_ringdown.py`
  `-m "not slow"`: 7 passed; `tests/test_line_endings.py`: 4 passed; `tests/test_twin_consistency.py`: passed (exit 0).

In round 1, the twin's other packages that read p2_sized's shot were not run here: the service, the TOY shot pack and the browser
tests. They compute from the build at run time, so the merge suite's fresh cache folder re-runs them on the new tip.
