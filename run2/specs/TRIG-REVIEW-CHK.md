# TRIG-REVIEW-CHK: check the 12-14 trigger hardware review's findings, and fix the list and bench sheet where they hold

The review (docs/reviews/TRIGGER_HW_REVIEW_2026-12-14.md, a Fable agent playing Gabriel at the bench) is model output:
check each claim against the documents and the latch twin before acting. Its labels ([docs], [hand], [guess], [web]) say
how far it got. The open-stop finding is TRIG-STOPS, not here.

Check, each with a verdict (holds / partly / wrong) and the evidence:
1. **Pivot pin fit:** the design assumes Ø3 h6 pins the sear and trigger turn on, but the list buys ISO 8734 m6 dowels
   (3.002-3.008), which in a reamed H7 bore would be between 0.008 tight and 0.008 loose. If it holds, compare its fix
   (stock Ø3 x 23.8 needle rollers as pivots, 3.000 +0/−0.010, at least 58 HRC, and a Ø3 x 9.8 needle as the sear nose
   dowel, whose 3000 MPa contact limit assumed at least 58 HRC) with opening the bores; price it from his sources.
2. **The spring pair:** the stock sear spring (S2) with S1 at the stiff end of its accepted band gives a sear-closing
   ratio of about 1.08 against the 1.5 rule (a bow that sometimes doesn't latch on cocking). Re-run it with the latch
   twin; if it holds, set the acceptance (for example S1 from 20 active coils up, or a force check on a kitchen scale,
   1.84-3.16 kg at 24.66 mm) and the bending rule for the sear spring leg.
3. **The pull at the real latched load:** about 12-22 N at 331-408 N against 15.6-29 N at the 517/600 N design loads.
   Re-run it; if it holds, say what the bench sheet's rest-stop setting should be.
4. **The bench sheet order:** every pin bonded in 648 before the first test with the trigger spring fitted, which locks
   the release block Gabriel kept separate "so I can swap it out". If it holds, reorder the sheet (dry tests first, bond
   after) and pick a removable compound (Loctite 641 or the blue threadlocker on the list), checking the bond's torque
   need and the pins' axial retention.
5. **The eccentric bush OD 6.5 → 6.0** (drops the 25.64 € Ø6.5 reamer): check the wall and bush numbers it gives; if it
   holds, write it up as a follow-up for TRIG-STOCK (don't edit the CAD here).
6. **The SEAR-BEARING plain-bush note** (window 15-45 N, not 30 N; the conclusion holds on creep instead): correct the
   record if it holds.
Where a finding holds and the fix is a list, bench sheet or docs change, make it (shopping list, CSVs, Excel via
make_xlsx.py, bench sheet). CAD changes are written as steps for a follow-up, not applied. Don't loosen any limit or
test. Hand in docs/handoffs/TRIG-REVIEW-CHK.md, a plain summary with the verdict table first, then ## Decisions.

## Added 12-14 11:00 from the trigger hardware review (Gabriel: "Feel free to queue anything else from the fable review")
The review (docs/reviews/TRIGGER_HW_REVIEW_2026-12-14.md) is model output: check each point before using it, and say what you found.
7. **Bench sheet points (review §3-4):** set the rest stop for a heavy pull (20 N or more at the bench load) and repeat
   the knock test in the bow; the 24 h loaded cure as a remedy for a failed marker test rather than a fixed step; a paint
   mark across each pin end to show any walking, checked after the first 20 shots; weigh the bolt-hold foot (150 g on a
   kitchen scale). Check each and put the ones that hold in the bench sheet.
