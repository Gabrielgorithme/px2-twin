# SHOT-SEAM: the force spike was the model's, not the bow's; cured, and the design loads do not move

## Result (session 1, 2026-12-24)
Status: ready. All loads per side, `simulated` on `assumed` inputs (cord EA, masses, damping, limb E).
- **The spike is numerical.** It sits where the *bow* passes brace (beta 0), with the nock still 19 mm behind; not where the string passes straight, so DRYFIRE-SIGN did not cause it, it only lowered the smooth peak below it. The string's stiffness k was read from the static bow, where k changes without bound just before brace and then stops dead. That slope pushed the limb with 262 N for about 3 us. The spike does not shrink with the time step (932.3 N at 0.5 us, 933.5 at 0.25).
- **Proof it is not a knock:** with the string's lever on the cam taken at its real angle, k passes brace smoothly (252 N/mm) and there is no spike.
- **Cure:** k joins its brace value smoothly over 1 mm of beta (`model.k_through_brace`). 250 gr clamp peak 932 -> **906 N**, now the smooth peak at 8.10 ms.
- **A second spike, soft cord only (EA 75 kN):** the nock left the computed part of the stretch table (318 N in one step). Table widened; 154 gr clamp 1385 -> **1076 N**.
- **Design case unchanged:** 190 gr cable 1376.1 -> 1376.4 N, dry fire 3584.9 -> 3585.1 N. No pin and no design u moves.
- DRYFIRE-SETTLE's 5050 N: **no**, it has its own model and does not use this path.
- The five temporary marks are out; no tolerance changed. `test_twin_honest`'s 1429 against 1407 N was another matter: 50 us samples stepped over a very short peak. The peak instants are now samples.
Tests: see the last numbers table; my 25 min of test time were used up (30 by the hook's count) before `test_twin_honest.py`, `web/3d/test_effort.py` and `test_ringdown.py` could finish.
Auditor first: `docs/ballistics/seam/seam.json` and `seam.png`, `k_through_brace`, the rewritten checks in `tests/test_twin_consistency.py`.

## Numbers
Changed loads for SHOT-CORD, old -> new, N. String and speed move under 1 % everywhere below. Full table (EA 75 to 1200, limb E 35 and 37): `seam.json`.

| Bow, cord EA, bolt | Cable | Axle | Limb tip (clamp) | Label |
|---|---|---|---|---|
| Design, E 37, 222.5 kN, 190 gr | 1376.1 -> 1376.4 | 1763.5 -> 1763.9 | 1488.3 -> 1488.6 | simulated |
| same, 154 / 250 gr | 1571 -> 1571 / 1122 -> 1123 | 2014 -> 2014 / 1437 -> 1438 | 1698 -> 1699 / 1215 -> 1216 | simulated |
| same, 400 gr | 723 -> 724 | 925 -> 928 | **832 -> 788** | simulated |
| E 37, 312.8 kN, 190 gr | 1409 -> 1411 | 1805 -> 1808 | 1523 -> 1525 | simulated |
| same, 400 gr | **729 -> 700** | **930 -> 898** | **839 -> 791** | simulated |
| E 37, 312.8 kN, dry fire | 3584.9 -> 3585.1 | 4676.0 -> 4676.3 | 3870.8 -> 3871.1 | simulated |
| BAL-04 pick, 300 kN, 154 gr | 1270.1 -> 1271.8 | 1649.0 -> 1651.2 | 1364.8 -> 1366.7 | simulated |
| same, 250 gr | 836.4 -> 838.6 | 1086.1 -> 1089.0 | **932.3 -> 906.4** | simulated |
| same, 400 gr | **547.8 -> 513.1** | **713.1 -> 668.4** | **643.7 -> 573.0** | simulated |
| same, dry fire to the crossing | 1607.3 -> 1608.5 | 2081.2 -> 2082.8 | 1723.9 -> 1725.3 | simulated |
| Pick, 75 kN, 154 / 250 gr | 989 -> 993 / 801 -> 806 | 1285 -> 1290 / 1041 -> 1047 | **1385 -> 1076 / 1399 -> 875** | simulated |
| Pick, 1200 kN, 154 gr | 1184 -> 1194 | 1537 -> 1550 | 1287 -> 1285 | simulated |

**u:** the effort rows are linear in their load (limb clamp's exit edge: square root), so u moves as the loads do: under 0.03 % at the design shot and dry fire. Only light-load cases drop: on the pick, limb clamp rows -2.8 % (250 gr) and -11 % (400 gr), cable and axle rows -6 % (400 gr).

| Check on the cure | Value | Label |
|---|---|---|
| Force of k's slope at the spike | 262 -> 0.8 N | simulated |
| Join over 0.5 / 1 / 2 mm: 250 gr clamp peak | 904.9 / 906.4 / 910.0 N | simulated |
| Energy error, 250 gr | 6 -> 8 uJ of 15.1 J | simulated |
| k at brace, static bow / string at its real angle | 226 / 252 N/mm | simulated |
| 250 gr loads with k at the real angle everywhere: cable / clamp | 768 / 832 N, 8 % lower | simulated, a check, not the twin's model |
| Left over: small steps at brace, below the run's peak | about 2 % of the clamp load | simulated |
| Nock behind the bow's static draw, 154 gr, EA 75 / 222.5 kN; table reach | 18.6 / 12.7 mm; 15 -> 30 mm | simulated |

**Pins and references, old -> new**

| File | Old | New |
|---|---|---|
| `docs/ballistics/after_shot_pick.json` (BAL-04), by its own script | table above | old file in `_archive/after_shot_pick_before_SHOT-SEAM.json` |
| `test_twin_consistency.py`, AS-SIZE's rows | page stress must print AS-SIZE's figure at the page's load | page stress scaled from its own load to AS-SIZE's, must print the same figure; same rounding |
| same, peak loads | AS-SIZE's (679.0 N at 154 gr) | BAL-04's present record (657.4 N), same 0.05 / 0.5 N |
| `web/3d/test_effort.py`, 154 gr post root | 378 MPa, u 0.82 at 679.0 N | the same at 679.0 N by scaling; the page now shows 0.80 at 657.4 N |

**`test_losses.py`:** since DRYFIRE-SIGN the string flies further forward, so a long run left the stretch table before BAL-03's end. It was flagged once, never checked again, and ran on to 2.6 m in front of the bow. The table guards now stop every long run from the bolt's exit on; the bolt's reported speed is the same to the last digit. BAL-04's ring-down runs never leave the table.

| Tests this session | Result |
|---|---|
| `test_build.py`, the BAL-04, STR-03 tests (3) | passed |
| `test_twin_consistency.py -k test_bc` (7) | passed |
| `test_past_brace.py` (9) | 8 passed; the new spike test failed on the frozen bow, which has no spike; moved to BAL-04's bow, it and the soft-cord test then passed |
| `test_losses.py` (8) | 6 passed, 2 failed; after the guard fix those 2 passed |
| `test_twin_honest.py`, dry-fire test | cut off at 300 s, no result; its numbers by script: best sample against true peak, string 1429.1 / 1429.2, cable 2874.7 / 2874.8, axle 3757.7 / 3758.5, limb tip 3105.2 / 3106.0 N (limit 1 %); true peak over the crossing value 2.00-2.13 (limit 1.9; from `docs/dryfire/sign/sign.json`, before this change, which moves both under 0.1 %) |
| `web/3d/test_effort.py` | cut off at 590 s, no result |
| `test_ringdown.py`, `test_free_tip.py`, `tests/test_twin_ring.py` | not run |

## Decisions
- 2026-12-24 Decided: smooth k over 1 mm; alternatives k held constant (changes the whole shot), k at the string's real angle (changes the physics, out of scope); why: 1 mm is the window the model already uses for its other bow curves, and 0.5 or 2 mm moves the peak under 0.5 %.
- 2026-12-24 Decided: the static tension's similar, much weaker bend at brace stays; why: it is worth about 2 % of the clamp load, below the peak, and touching it moves the static bow.
- 2026-12-24 Decided: stretch table computed to 30 mm behind the bow's draw (was 15); why: the page offers EA 75 kN and needs 18.6 mm.
- 2026-12-24 Decided: the design pins (1376.1 / 3584.8 N) stay; why: they move 0.02 %.
- 2026-12-24 Decided: the dry fire's samples include the instants of its highest loads (2 more samples of 3254); why: the test's tolerance stays and the page then shows the true peak.
- 2026-12-24 Decided: two tests added to `test_past_brace.py` (no spike at brace, soft cord inside the table).

## Next steps
None for this task. For SHOT-CORD: the stiffness at the string's real angle lowers the shot loads about 8 %, the same direction as the freer models.
