# HW-SIMPLIFY: which parts could become simpler, cheaper stock hardware (2026-12-14)

Study only. No CAD, twin, test or shopping-list change. Source of every row: `docs/hw_simplify/make_hw_simplify.py`,
which writes `ideas.csv`, `follow_up_tasks.csv`, `parts_considered.csv` and the Excel copy
`C:/Users/gabri/OneDrive/PX2/HW_SIMPLIFY_2026-12-14.xlsx` (ideas sheet with an empty "Gabriel's pick" column).

## Plain summary

I went through every part in the 12-07 BOM and the 12-14 shopping list. I skipped the sear roller, the safety bolt and the
frozen nut. That gives 10 ideas. The parts that got no idea are listed in 27 lines (some lines cover several parts), each with the reason why.

1. **The trigger stop bolt can't be made under your 12-14 rule.** It's a turned Ø4 pin with a Ø2.6 neck, hardened, and
   nobody sells it. The neck was only there for the old Safe position, which was removed on 12-04. If the right trigger
   half gets the same 4.4 mm slot as the left half, a plain Ø4 pin works: a Ø4 dowel, or the shank of a Ø4 drill cut
   roughly. The Ø0.5 detent wire then goes as well (21.99 €). The pin's strength factor rises from 2.9 to 4.3.
2. **The dowels from Germany (77 €)** might be cheaper from AliExpress, cut to length already, which would also remove
   about 18 cuts of hardened pins. I did **not** read any AliExpress prices. A short sourcing task has to confirm them.
3. **The release-block Ø1 dowel carries no load.** A piece of the Ø1.0 music wire you're already buying does the same
   job (−7.40 €).
4. Smaller ideas:
   - the BoltHold pivot on an M2 screw instead of a filed groove and an e-clip kit (−12 to −20 €);
   - kit-grade 10.9 screws on the tensioner (−15.79 €; the margin falls from 2.16 to 1.85, so it's your call);
   - dowels used at their bought length, with no grinding;
   - screws in common kit lengths;
   - a looser drawing note for the eccentric bushes;
   - the plunger cut from spare Ø3 dowel;
   - the sear plates milled at home from pre-hardened 4140 (risky, after SEAR-BUSH).

Savings, low ends added: about 108 € plus at least 15 removed hand steps. The parts list shrinks by P04, P19, P20, P24 and
F03. None of the ideas touches the 600 N latch, the 0.77 % limb strain or the 120 N hand force. Every margin stays at
or above its limit.

## Ranked table

Score = value / effort × risk factor. Value = € saved (low end) + 5 per hand step removed (at most 3) + 15 if it removes
a part with no stock source. Effort: none 1, small 2, medium 3. Risk: low 1.0, medium 0.6, high 0.4. The score is a
ranking aid, not a measurement. Every margin below is **assumed** (hand checks on established or simulated loads).

| # | Id | Idea | € saved | Margin effect (labelled) | CAD | Risk | Task |
|---|---|---|---|---|---|---|---|
| 1 | I1 | Stop bolt → plain Ø4 stock pin (ISO 8734 4x24 or Ø4 drill shank). TriggerRight slot = TriggerLeft's 4.4 slot. Pin held by 648 in one eccentric bush. Detent wire P04 dropped | ≥ 21.99, and a part with no source fixed | At the 150 N yank (667 N): full Ø4 section 301 MPa / Rm 1300 = 4.3, today 690 / 2000 = 2.9. Rest and overtravel angles, ring wall 1.5 and plunger contact unchanged (assumed, hand on TRIG-HW's simulated load) | medium | low | T1 |
| 2 | I4 | Order C dowels from AliExpress (GB/T 119.2, hardened m6) in exact lengths | 30-55 (assumed, **not read**) | None if 58-62 HRC and m6 are stated (assumed) | none (sourcing) | medium | T4 |
| 3 | I2 | Release-block dowel = Ø1.0 music wire (P06) | 7.40 | Dowel load 0 N, hole bearing 51.8 MPa unchanged; wire Rm ≈ 2000+ > 1300 (assumed, TRIG-NOBLOCK) | none | low | T2 |
| 4 | I7 | K14 M4x12 countersunk: 10.9 or better instead of 12.9 | 15.79 (if the kit has it) | Shear margin 2.16 → 1.85 (8.8: 1.26) at the worst unstopped dry fire (assumed, HANDLES) | none | medium | T2 |
| 5 | I3 | BoltHold pivot on an M2x10 screw in a tapped ear. Rod with filed groove (P19) and e-clip kit (F03) out | 11.77-19.77 | Load < 4 N; spring clearance unchanged (Ø2 shank) (assumed). M3 rejected: ligament 1.2 → 0.6 mm | small | low | T3 |
| 6 | I5 | 2x25 and 6x26 used as bought: no 1 mm grind | 0 (6 grinds) | Same diameter; limb-axle bearing length same or +1 (DRY-PAST 1.88 same or up) (assumed) | small | low | T5 |
| 7 | I9 | Odd screw lengths (M3x4, x6, x25, M4x14, x18) → common kit lengths | 0 (≈5 screw cuts) | Engagement ≥ 1.5 d per hole, to be listed (assumed) | small | low | T6 |
| 8 | I8 | Eccentric bushes made to fit on assembly. Offset ±0.03 instead of a ±0.005 OD band | 0 (no micrometer work) | Adjustment ±1.585° → ±1.35-1.82°. The "39° down" bench rule is read as "rest ≥ −1.0°" (assumed) | none | low | T2 |
| 9 | I6 | Plunger from the spare Ø3 dowel stock. Plunger channel 2.9 → 3.1, in S1's channel edit | 6.29 | Tower wall 1.20 → 1.10 mm (S1 accepts 1.0); ±0.3 cut = ±0.9 N in the 18-31 N band (assumed) | small | low | T1 |
| 10 | I10 | Sear plates milled at home from 4140 pre-hardened bar (Sy 655 is the pre-hardened state) | ≈15 (assumed) | None if 4140 QT Sy ≥ 655 (assumed) | none (making) | high | T7 |

Full text per idea (what changes, why, risk note) is in `docs/hw_simplify/ideas.csv` and the Excel sheet.

## Follow-up tasks (drafts, one at a time)

| Task | Ideas | Kind | Draft title | Draft acceptance |
|---|---|---|---|---|
| T1 TRIG-STOCK | I1, I6 | needs_sw | Trigger stop bolt becomes a plain Ø4 stock pin: TriggerRight slot = TriggerLeft's, detent wire removed. Plunger Ø3 from dowel stock, cut with S1's 4.3 spring channel | Parts edited under section 6. Rest, overtravel and safety angles and TRIG-CHK1's stop rows re-read (within 0.05° or listed). Interference clean over the trigger travel and the lever sweep. P04 and P24 out, Ø4 pin in; handoff with ## Decisions |
| T2 HW-LIST3 | I2, I7, I8 | list only | Shopping list and drawing notes: block dowel from P06 wire, K14 grade per Gabriel, eccentric-bush fit note | List, CSVs and Excel updated and totals re-checked by make_xlsx.py. The −1.0° rest rule is worded as an angle |
| T3 BOLTHOLD-PIVOT | I3 | needs_sw | BoltHold pivot on an M2 screw in a tapped ear | Ear tapped M2, arm hole Ø2.1. Spring clearance and swing unchanged. Head clear of bolt and BoltGuide (low-head if tight). P19 and F03 out |
| T4 HW-BUY3 | I4 | sourcing | AliExpress hardened m6 dowels in exact lengths vs order C | Every length priced from listings that state 58-62 HRC and m6. Kept only if the basket beats 77.25 €; otherwise the reason to keep order C |
| T5 DOWEL-LEN | I5 | needs_sw | Ø2 and Ø6 dowels at their bought length (only if T4 gives no exact lengths) | 2x25 and 6x26 interference-free over the lever sweep and stow, 6X25 bore depth set. No hardened pin ground |
| T6 SCREW-LEN | I9 | needs_sw | Odd screw lengths to common kit lengths | Each screw moved or kept with its reason. Engagement and hole depth per hole; screws_from_kits.csv updated |
| T7 SEAR-HOME | I10 | decision | Sear plates from 4140 pre-hardened bar, after SEAR-BUSH | Stock sourced (Sy ≥ 655 stated), machining plan for 30 HRC on his mill, TRIG-CHK2 faces unchanged. Gabriel's go before buying |

Suggested order: T2 (no CAD, quick), T1, T4, T3, then T5, T6 and T7 if wanted.

## Parts looked at and kept

27 lines, reasons in `docs/hw_simplify/parts_considered.csv` (sheet "Parts kept"). The main ones:
- P01, P02, P03 springs: S1 is already the cheapest route. The other two are a stock spring with re-bent legs and two
  hand-wound coils.
- P21 Ø1.5 sear lock pin: Ø2 would thin the cheek wall from 1.548 to 1.30 mm at 812 N.
- Ø3 pivots: stay hardened m6 because of the nut bore (3.02 ±0.01).
- K01 and K17: their grades are needed.
- iglidur sliders: custom oblong shapes. Their raw material is not on the shopping list (idea below).
- Custom aluminium spacers and the CableKnob: their outlines or stack heights are part of a checked function.

## Decisions

1. **SafetyStopBolt is treated as in scope.** It is the trigger's rest/overtravel stop, a different part from the
   SAFE-NEW safety bolt. Alternative: count it as part of "the safety bolt" and skip it. Why: SAFE-SOURCE's spec names
   only SAFE-NEW's bolt at B(−209.5, 4.5), and the stop bolt is the one part on the bow that plainly breaks the 12-14
   no-turning, no-hardening rule. If the coordinator prefers, T1 can go to SAFE-SOURCE.
2. **Stop-bolt retention by 648 in one eccentric bush.** Alternatives: a groove and wire (needs work on a hardened pin),
   an e-clip (same), or relying on the lever cover alone (0.3-1.0 mm of float). Why: the bolt carries only radial load,
   both bushes turn together and are threadlocked after setting anyway, and the lever cover stays as a backup.
3. **BoltHold pivot on M2, not M3.** Why: CAD-E's geometry leaves 0.6 mm of ligament to the arm's M2 hole with a Ø3.2
   hole, and only 0.25 mm of radial spring clearance.
4. **The AliExpress idea (I4) is kept with an unverified saving.** I made one web search, and it turned up no listing
   for the exact item. Its € figure is labelled assumed, and its task (T4) has to read real listings before anything
   changes. Order C stays the fallback.
5. **I7 lowers a margin (2.16 → 1.85, still above 1).** It is not a DESIGN_LOCK limit, so it stays in the table, but it
   is marked medium risk and left to Gabriel's pick.
