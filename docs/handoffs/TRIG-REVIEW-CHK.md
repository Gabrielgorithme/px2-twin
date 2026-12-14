# TRIG-REVIEW-CHK: the 12-14 trigger hardware review, checked (2026-12-14)

**Plain summary.** Five of the review's six findings hold in substance. Its numbers checked out against the documents
and the latch twin. Two of its fixes were wrong and are not applied:
- Setting the rest stop "on the heavy side" breaks the hold rule.
- Making the loaded 24 h cure optional breaks the tilt basis.

The changes made:
- **Pivot pins become stock needle rollers.** The nut, sear and trigger pivots are Ø3 x 23.8 and the sear nose is
  Ø3 x 9.8. The m6 dowels could bind the sear and trigger on their own pivots.
- **Bond with removable Loctite 641, after the dry tests.**
- **Accept both springs on a kitchen scale.** The new bands put the cocking balance back at the 1.5 rule (it was 1.07).
  The trigger spring's top is 2.00 kg (not 2.09): above it the held trigger self-opens at the bow's real load (below).
- **At the bow's real 331 N latched load and μ 0.30, the held trigger self-opens at the nominal rest** (twin +0.14°
  with the old springs, rule R6). With the accepted springs it is −0.05° to −0.27°, inside the twin's ±0.15°
  resolution. A new bench test 2b at 331 N and an in-bow check (test 9) test it, with a set fallback (rest −0.2°).
- **The SEAR-BEARING record is corrected.** The plain bush is still out, on creep, not on a 30 N window.
- **The bush OD 6.0 holds, with one catch for TRIG-STOCK:** the rim notches.

Nothing in the CAD, the twin or any test was changed.

## Verdict table

| # | Finding (review) | Verdict | Evidence | What was done |
|---|---|---|---|---|
| 1 | Pivot pins: list buys ISO 8734 m6 (3.002-3.008); the parts turn on them in reamed H7 (3.000-3.010) bores | **holds** | The sear pivot is Ø3.000 H7 (TRIG-MFG §sear). The trigger halves are reamed Ø3 H7 (bench sheet §2.2). m6 in H7 gives 0.008 tight to 0.008 loose. TRIG-HW §5 assumed h6 (0-0.016) and Rm ≈ 2000. The lock's dowel value is Rm 1300, and 0.6 × 1300 = 780 < 834 MPa on the sear pin at 600 N. The nose dowel is ISO 8734, 550-650 HV (≈ 52-58 HRC), under the 3000 MPa R9a allowable, which was derived for steel of at least 58 HRC | **List:** P10 = needle roller 3 x 23.8 (NRB-3X23.80, 0/−0.010, ≥ 58 HRC), P27 = needle roller 3 x 9.8 for the nose, both in order D. P12 goes from 5 to 4 pieces and the P14 cut plan from 13 to 9. **Bench sheet:** spin check, needle pivots. **CAD follow-up** below |
| 2 | Spring pair: stock sear spring S2 with a stiff S1 → cocking balance ≈ 1.08 against the 1.5 rule | **holds** | Rerun with TRIG-HW's own contact search (`docs/trig_review_chk/pair.json`, geometry simulated, rates assumed). S2 at 34.6 N·mm gives 1.074 at n 17.5, 1.228 at n 20, 1.375 at n 22.4 and 1.59 at n 25.9. Even the designed sear spring gives only 1.186 at n 17.5. HW-BUY judged 1.38 against "> 1", not against TRIG-HW's 1.5. Raising the bend alone can't do it: at n 17.5, 1.5 needs ≥ 80 N·mm | **S1 accepted by force:** 1.90-2.00 kg at L 24.66 (top cut from 2.09 by finding 3's R6 check) and ≤ 2.68 kg at L 22.76. **S2 bent for 45-55 N·mm** at latch (0.66-0.80 kg at 7.0 mm). The balance is then ≥ 1.50, the pull floor 15.04 N (twin), and the S2 wire ≤ 1066 MPa = 0.49 Rm. List S1/S2, CSV, Excel and bench sheet updated |
| 3 | Pull at the real latched load: about 12-22 N at 331-408 N | **holds** (numbers), **and worse than the review says**: at 331 N μ 0.30 the held trigger self-opens. **Its fix is wrong** | Twin (`docs/trig_review_chk/review_twin.json`, simulated). Groove pull is 11.51-16.13 N at 331 N μ 0.05, 13.38-18.78 at 331 N μ 0.30, 13.19-18.52 at 408 N μ 0.05 and 15.45-21.71 at 408 N μ 0.30. That is **11.5-21.7 N**, against 15.6-29.0 at 517/600 N. **R6 self-opening:** at 331 N μ 0.30, nominal rest, old springs (158.7 / 28.1), the least self-closing held position is **+0.14°**, self-opening, within 50 % of break (`latch_hold_angle` FAIL, raw `audit_out/trig_review_chk/twin.jsonl`). That is not a band miss. 408 N μ 0.30 gives −0.29° and 331 N μ 0.05 gives −0.59°. With this task's accepted pair it follows the trigger spring: +0.01° at 151 N·mm (old 20.5 N top), −0.05/−0.27° at 143.7 (19.6 N top), −0.15/−0.27° at 136.4 (soft end). The sear spring 36.5-44.7 moves it by ≤ 0.22° with no trend (twin noise). Rest −0.5° removes the self-opening (−0.55°) but misses the hold band at every load (−5.65° < −5) and gives a 4.63° break at 331 N. Rest −0.2° gives −0.16° held with the 151 top, hold −4.96°, every rule at 517 N, but a 4.26° break at 331 N μ 0.30 | **S1 top 2.09 → 2.00 kg** (list, CSV, Excel, bench §2 step 3). **Bench §3:** the self-opening margin is written down with a fallback: if test 2b fails, marks down 7° (rest −0.2°), no further. **New test 2b:** self-return at 331 N, spring out and in. **Test 9:** the same self-return at the real draw in the bow, then the knock test and the pull. The rest is not set heavier for pull (7a) |
| 4 | Bench sheet bonds every pin (648) before the first spring-in test, which locks the release block in | **holds** (the sheet said 638, the list buys 648; both need about 250 °C to release, which is bad for 7075-T6) | Sheet §2 steps 6-7 and tests 0/3 as written. The bond carries no load (DESIGN_LOCK §3). Its job is only to stop a pin turning or walking. Largest friction torque: 0.30 N·m (sear pin, 1311 N × 0.15 × 1.5 mm, 600 N). 641 derated (8.5 MPa typical × 0.7 scatter × 0.8 home × 0.5 on aluminium ≈ 2.4 MPa) over about 8 mm bonded length gives ≈ 0.27 N·m and 180 N axial per pin (hand, assumed). The pin's own friction in the plate holes resists the same torque, and a pin that turns anyway only wears its hole. The axial load is grams. C02 (blue threadlocker) has no published cylindrical strength: not used | **Bench sheet §2 reordered:** dry tests 0-2, then spring in, dry test 0 and a dry marker test at 300 N, then the 641 bond under the 50 N loaded cure, then the paint marks, then tests 3-9. A reopening step was added. **List:** C01 = Loctite 641 10 ml (order D), 648 out |
| 5 | Eccentric bush OD 6.5 → 6.0 drops the 25.64 € Ø6.5 reamer | **holds, with a catch** | Plate walls: to the lever dowel 2.258 → 2.508 mm, to the trigger pivot 2.278 → 2.528. The bush's thin side (bore Ø4 H7 offset 0.20) goes 1.05 → 0.80. Bearing at a 150 N yank is about 5.4 MPa on one 4 x 7 bush (hand), in compression. The adjustment (±1.585°) depends only on the 0.20 offset. T01 has a Ø6 H7 reamer. **Catch:** the TRIG-HW bush has "two rim notches 1.0 × 0.8 at 90° from the offset". The wall there is 1.24 at OD 6.5 but 0.99 at OD 6.0. A notch 0.8 deep radially would leave 0.19 mm | Follow-up for TRIG-STOCK, below. Tools list left as it is: T02 drops only when TRIG-STOCK applies OD 6.0 |
| 6 | SEAR-BEARING: plain bush rejected against a 30 N window; the window is 15-45 N, and it fails on creep instead | **holds** | DESIGN_LOCK §3 (12-03 evening): "Trigger pull window 15-45 N". feel_table.json shows μ_st 0.033 passes everything (35.05 N, R7 3.88°), and 0.050 fails R6 and R7 (4.32°). R7 crosses 4° at μ_st ≈ 0.038, which is μ_j ≈ 0.075 on the Ø3 journal (μ_st ≈ μ_j/2, assumed). Greased steel is 0.05-0.15 | `docs/handoffs/SEAR-BEARING.md`: plain summary, §3 and the decision line corrected in place, dated |
| 7a | Rest stop set for ≥ 20 N at the bench load | **wrong** | 20 N at 517 N μ 0.05 needs about rest −0.6°. R6 already fails at −0.5° (twin). The lock's rules are not loosened | Not applied. §3 says why |
| 7b | Repeat the knock test in the bow | **holds** | The bow's latched load is 331-408 N. The knock test (test 6) runs at 517 N, and no calculation covers drop safety | Test 9 |
| 7c | 24 h loaded cure only as a remedy for a failed marker test | **wrong** | TRIG-HW §5.1: bonded unloaded, the pins can sit anywhere in their play, giving 2.48 mrad and failing R9a. The loaded cure is what makes 0.69 mrad true. A dry marker test under load shows the pins pushed to the load side, which says nothing about where an unloaded bond would freeze them | The loaded cure stays a fixed step (§2 step 9), now with 641 |
| 7d | Paint mark across each pin end, checked after 20 shots | **holds** | Axial retention is the bond only. The pins end 0.5-0.6 below the plate faces | §2 step 10, test 9 |
| 7e | Weigh the bolt-hold foot (150 g) | **holds** | BOLT-G: foot 1.5 N = 153 g. S3 is hand-wound, and ±5° on its leg is ±31 N·mm on 66 | Test 10 (the foot reading and the heaviest bolt muzzle-down) |

Labels: twin rows are `simulated`. Spring rates, bond strengths, bush stresses and the μ_j conversion are `assumed`
(hand). Nothing is measured.

## Twin rows (latch twin through `docs/trigger_hw/hw_twin.py`'s job, TRIG-FIX rules, stops 2.03 / 51.6°)

| Case | F N | μ | trig spring N·mm | sear closing N·mm | rest ° | R7 break ° | R6 hold ° | R8 groove N | Fails (rules judged at 517/600 N) |
|---|---|---|---|---|---|---|---|---|---|
| real331_mu005 | 331 | 0.05 | 150.3 | 28.1 | 0 | 3.46 | −4.50 | 11.51-16.13 | R8 floor |
| real408_mu005 | 408 | 0.05 | 150.3 | 28.1 | 0 | 3.18 | −4.50 | 13.19-18.52 | R8 floor |
| real331_mu030 | 331 | 0.30 | 158.7 | 28.1 | 0 | **4.12** | −4.50, held **+0.14 self-opening** | 13.38-18.78 | R6 (self-opening), R7, R8 |
| real408_mu030 | 408 | 0.30 | 158.7 | 28.1 | 0 | 3.73 | −4.50 | 15.45-21.71 | none |
| real331_mu005_t130 | 331 | 0.05 | 130.0 | 28.1 | 0 | 3.26 | −4.50 | 10.92-15.32 | R8 floor |
| bench517_mu005_t130 | 517 | 0.05 | 130.0 | 28.1 | 0 | 2.81 | −4.50 | **14.98**-21.10 | R8 floor (HW-BUY's 130 N·mm end) |
| bench517_mu005_t132.2_sear44.7 | 517 | 0.05 | 132.2 | 44.7 | 0 | 2.83 | −4.50 | 14.98-21.10 | R8 floor |
| **bench517_mu005_t134.4_sear44.7** | 517 | 0.05 | 134.4 | 44.7 | 0 | 2.84 | −4.50 | **15.04**-21.19 | none (R9a 2.0 mrad as every row) |
| proof600_mu030_t236 | 600 | 0.30 | 236.0 | 28.1 | 0 | 3.74 | −4.50 | 22.85-32.11 | none |
| proof600_mu030_t151_sear44.7 | 600 | 0.30 | 151.0 | 44.7 | 0 | 3.16 | −4.50 | 20.29-28.63 | none |
| bench517_mu005_sear36.5 | 517 | 0.05 | 150.3 | 36.5 | 0 | 2.93 | −4.50 | 15.54-21.86 | none |
| proof600_mu030_sear36.5 | 600 | 0.30 | 158.7 | 36.5 | 0 | 3.20 | −4.50 | 20.55-28.98 | none |
| bench517_mu005_rest-0.5 | 517 | 0.05 | 150.3 | 28.1 | −0.5 | 3.43 | **−5.65** | 18.47-26.04 | R6 |
| proof600_mu030_rest-0.5 | 600 | 0.30 | 158.7 | 28.1 | −0.5 | 3.70 | −5.65 | 24.55-34.67 | R6 |
| real331_mu005_rest-0.5 | 331 | 0.05 | 150.3 | 28.1 | −0.5 | 3.96 | −5.65 | 13.35-18.76 | R6, R8 |
| real331_mu005_rest-1.0 | 331 | 0.05 | 150.3 | 28.1 | −1.0 | 4.46 | −6.81 | 15.23-21.44 | R6, R7 |
| real331_mu030_rest-0.5 | 331 | 0.30 | 158.7 | 28.1 | −0.5 | 4.63 | −5.65, held −0.55 | 15.55-21.87 | R6 (band only), R7 |
| real331_mu030_t136.4_sear36.5 | 331 | 0.30 | 136.4 | 36.5 | 0 | 3.85 | −4.50, held −0.27 | 12.70-17.84 | R8 floor |
| real331_mu030_t136.4_sear44.7 | 331 | 0.30 | 136.4 | 44.7 | 0 | 3.86 | −4.50, held −0.15 | 12.66-17.79 | R8 floor |
| **real331_mu030_t143.7_sear36.5** | 331 | 0.30 | 143.7 | 36.5 | 0 | 3.95 | −4.50, held **−0.05** | 12.91-18.13 | R8 floor |
| real331_mu030_t143.7_sear44.7 | 331 | 0.30 | 143.7 | 44.7 | 0 | 3.96 | −4.50, held −0.27 | 12.87-18.08 | R8 floor |
| real331_mu030_t151_sear36.5 | 331 | 0.30 | 151.0 | 36.5 | 0 | 4.04 | −4.50, held **+0.01** | 13.12-18.42 | R6 (self-opening), R7, R8 |
| real331_mu030_t151_sear44.7 | 331 | 0.30 | 151.0 | 44.7 | 0 | 4.06 | −4.50, held **+0.01** | 13.09-18.37 | R6 (self-opening), R7, R8 |
| real331_mu030_t151_sear44.7_rest-0.2 | 331 | 0.30 | 151.0 | 44.7 | −0.2 | 4.26 | −4.96, held −0.16 | 13.94-19.60 | R7, R8 |
| bench517_mu005_t134.4_sear44.7_rest-0.2 | 517 | 0.05 | 134.4 | 44.7 | −0.2 | 3.04 | −4.96, held −1.51 | 16.19-22.82 | none (R9a 2.0 mrad as every design-load row) |

Every row captures and releases. R1 is 1.379 mm (1.371-1.378 at the moved rests). "held" is the least self-closing
held position within 50 % of break (+ = self-opening, R6 fails whatever the band). The bands (pull floor, creep) are
defined at 517/600 N, and at the real load the floor sits under them as expected. **The self-opening part of R6 is a
safety property and is judged at the real load too**: that is what the S1 top, test 2b and test 9 now cover. The twin
steps the trigger in 0.125°, and held values scatter by about ±0.15° between neighbouring spring settings, so a
margin of −0.05° is a pass in the twin, not a proven margin: the bench decides.

Sensitivity:
- **Sear spring:** 28.1 → 44.7 N·mm closing moves the floor by −0.04 to −0.06 N and the break by ≤ 0.03°. Negligible,
  checked.
- **Trigger spring:** 0.0273 N of floor per N·mm (130 → 134.4), as HW-BUY's 0.0286.
- **Rest:** ≈ 6-7 N and 0.5° per 0.5° (TRIG-HW).

## Spring pair (cocking balance, `docs/trig_review_chk/pair.json`; TRIG-HW contact search, frictionless as TRIG-HW)

Worst point is always sear −30.5°, trigger 15.1°. Ratio = sear closing / trigger's opening push (rule ≥ 1.5).

| Sear spring (latch torque) | S1 n 25.9 | n 22.4 | n 20.0 | n 17.5 | σ max / Rm |
|---|---|---|---|---|---|
| designed Di 3.0 (34.6) | 1.755 | 1.518 | 1.355 | 1.186 | 0.48 |
| S2 stock Di 3.6 (34.6) | 1.590 | 1.375 | 1.228 | **1.074** | 0.42 |
| S2 (45) | 1.720 | 1.488 | 1.329 | 1.162 | 0.46 |
| S2 (50) | 1.783 | 1.542 | 1.377 | 1.205 | 0.47 |

With S2 at 45 N·mm the push must stay ≤ 66.46 N·mm. The push is 2.521 × F(15.1°) (from the n 22.4 row: 67.0 / 26.58 N),
so F at L 22.76 ≤ 26.3 N, which is 2.68 kg. The floor needs F(24.66) ≥ 18.6 N (134.4 N·mm, twin 15.04 N). Accepted
pieces have n ≈ 23.7-25.0. Wire τ at full overtravel is ≤ 945 MPa = 0.39 Rm, and solid is ≤ 18.9 < 21.87.

## Decisions

1. **Pivots and nose as needle rollers rather than opening the bores.**
   - Alternatives:
     - (a) keep m6 dowels and open the sear and trigger bores to about 3.02, like the nut. This needs a non-stock
       3.02 reamer and a drawing change on the bought sear, and it leaves the nose under 58 HRC.
     - (b) keep m6 and sort the dowels from the bag. This depends on luck and he has no metrology.
   - Why: the needle roller is the fit (h, 0/−0.010) and the hardness (≥ 58 HRC, Rm ≈ 2000) that TRIG-HW and R9a
     assumed. It is a stock item at the shop the roller needles already come from, and it needs no cutting.
   - Clearance in H7 is 0-0.020 against h6's 0-0.016. The loaded cure takes the pin skew out whatever the clearance
     (pins pushed to the load side).
   - The nut's play grows by at most 0.012 mm, against R1 1.379 and R3 0.879 mm: negligible.
   - The nose needle must not roll: it needs an R7 nose hole on the sear drawing (follow-up). Until then the nose
     stays an m6 dowel.
   - Price not read: 123roulement returns 403 to automated reads, and it is listed as not read. The Ø1 needles there
     were 1.09 € each.
2. **Springs accepted by force, with a stiffer-bent S2, rather than a narrow coil-count band.**
   - Alternatives:
     - (a) the review's "n ≥ 20". With S2 at 34.6 that gives 1.23, still under 1.5.
     - (b) wind the designed sear spring from P07. At n 17.5 it gives only 1.19.
     - (c) loosen the rule to "> 1". Not allowed.
   - Why: the opening push follows the spring force at 15.1°, and the pull floor follows the force at rest. Two scale
     readings check exactly those two, independent of wire and OD error.
   - The S2 bend is checked on the same scale: 0.66-0.80 kg at 7.0 mm.
3. **Rest stop stays at nominal; the trigger spring's top is cut from 2.09 to 2.00 kg so that the held trigger does
   not self-open at the real 331 N load; rest −0.2° is the set bench fallback** (redone after audit round 1).
   - The governing fact: at 331 N μ 0.30, nominal rest, the old springs self-open (+0.14°, R6 FAIL), and so does
     this task's first S1 top (151 N·mm: +0.01°). That is a safety rule, not a feel band, so it counts at the real
     load.
   - Alternatives:
     - (a) rest −0.5° (the review's direction). It removes the self-opening at 331 N (−0.55°) but misses the hold
       band at every load (−5.65°, band −5 to −2), and the break at 331 N μ 0.30 goes to 4.63°. Rejected: two rule
       failures to fix one.
     - (b) rest −0.2° with the old S1 top. Held −0.16° at 331 N, hold −4.96° (0.04° inside the band), every rule at
       517 N μ 0.05 (pull 16.19 N), but a 4.26° break at 331 N μ 0.30 and the band edge 0.04° away. Kept as the bench
       fallback, not the default: it takes the band margin to almost nothing on every part.
     - (c) cut the S1 top to 19.6 N (chosen). The held position passes at all four accepted corners (−0.05 to −0.27°)
       and the break at 331 N μ 0.30 stays ≤ 3.96°. The design-load results don't change (the soft end 134.4 sets the
       floor 15.04 N; the cocking balance only improves). The cost is a 1 N acceptance band (about 0.3 mm of spring
       length), so the spring is ground in 0.1-0.2 mm steps.
   - The −0.05° margin is within the twin's ±0.15° scatter, so it is not proven. Test 2b (331 N on the bench, spring
     out and in) and test 9 (the same in the bow) check it, and §3 says what to do if it fails: marks down 7°
     (rest −0.2°), never further. No rule is loosened, so this is not reserved for Gabriel.
   - The lighter in-bow pull (11.5-21.7 N) is written down. The rest is not set heavier for pull (7a).
4. **Loctite 641 for the pins, the loaded cure kept.**
   - 641 comes apart cold with a pin punch.
   - The blue threadlocker C02 has no published strength on a cylindrical fit.
   - 648/638 would lock the release block in and need heat that 7075-T6 does not like.
   - The loaded cure is the tilt basis of R9a, so it is not optional.
5. **Order D prices not invented.**
   - P10, P27 and C01 sit in order D with `in_totals: no: price not read`. The 648 line left order B, which goes
     125.02 → 111.94 €.
   - The SHOPPING_LIST says that order D is now needed.

## Follow-up steps (CAD and drawings, not applied here)

- **Trigger pivot pins** (CAD-D4 assembly): the TriggerPivotPin model goes from 24 to 23.8 long. The holes don't
  change.
- **Sear drawing** (quote pack): nose dowel hole Ø3 H7 → **Ø3 R7** (2.980-2.990) for a pressed Ø3 x 9.8 needle roller.
  The nose dowel model goes from 10 to 9.8.
- **TRIG-STOCK (bush OD 6.0, idea 5): apply.**
  - Bush OD 6.50 → 6.00 (−0.01/−0.02) and the plate holes to Ø6 H7. Bore Ø4 H7 and the 0.20 offset stay.
  - Make the two rim notches **axial slots in the bush face** (1.0 wide, 0.8 deep along the axis), or no deeper than
    0.5 radially. At OD 6.0 the wall at 90° from the offset is 0.99 mm.
  - Then T02 (25.64 €) leaves the tools list.

## Files

- `docs/trig_review_chk/review_twin.py` → `review_twin.json`: 25 twin cases (8 added in audit round 1). Raw rows are in
  `audit_out/trig_review_chk/twin.jsonl`. Rerun one case with `review_twin.py run <name>`, then `table`.
- `docs/trig_review_chk/pair.py` → `pair.json`: the cocking balance.
- `docs/trig_review_chk/edit_list.py`: the one-off CSV edit (idempotent for P27).
- Edited:
  - `docs/procurement/shopping_list.csv`: P01, P02, P10, P12, P14, C01, and P27 new.
  - `SHOPPING_LIST.md`: what changed, totals, S1, S2, S10, the S1/S2 acceptance, order D.
  - The Excel via `make_xlsx.py` (to OneDrive\PX2, price check passed).
  - `docs/trigger_hw/bench_sheet.md`.
  - `docs/handoffs/SEAR-BEARING.md`.
