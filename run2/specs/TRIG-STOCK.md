# TRIG-STOCK: the trigger stop bolt becomes a plain Ø4 stock pin (HW-SIMPLIFY T1, ideas I1 + I6)

Why it's queued without waiting for Gabriel's pick: the SafetyStopBolt is a turned, hardened Ø4 pin with a Ø2.6 neck that
nobody sells, and Gabriel's 12-14 rule says a part with no source must be replaced by an obtainable one (DESIGN_LOCK,
hobby hardware). I6 (plunger from the spare Ø3 dowel stock) rides along because it edits the same parts and is low risk.

Do exactly HW-SIMPLIFY's T1 (docs/handoffs/HW-SIMPLIFY.md, docs/hw_simplify/ideas.csv rows I1 and I6):
- TriggerRight gets TriggerLeft's 4.4 mm slot; the stop bolt is a plain Ø4 pin (ISO 8734 4 x 24 or similar stock, or a
  Ø4 drill shank cut roughly: garage work only, per DESIGN_LOCK); held by 648 in one eccentric bush; DetentWire (P04) out.
- Plunger from Ø3 dowel stock, plunger channel 2.9 → 3.1 together with S1's channel edit.
- Re-read the rest, overtravel and safety angles and TRIG-CHK1's stop rows (unchanged within 0.05° or listed with why);
  interference clean over trigger travel, lever sweep, SAFE-SOURCE's new safety and SEAR-BUSH's roller.
- Apply to his CAD (his 12-14 direction covers it): backup zip of every file you'll save, checked before the first save;
  mem_guard before saves; twin re-read for the changed parts.
- Shopping list: P04 and P24 out, the Ø4 pin in, Excel regenerated.
Stop and card if any trigger row moves beyond 0.05° and can't be brought back. Hand in docs/handoffs/TRIG-STOCK.md,
plain summary first, then ## Decisions.

## Added 12-14 11:00 from the trigger hardware review (Gabriel: "Feel free to queue anything else from the fable review")
The review (docs/reviews/TRIGGER_HW_REVIEW_2026-12-14.md) is model output: check each point before using it, and say what you found.
- **Eccentric bush OD 6.5 → 6.0 (idea 5),** bore and 0.2 offset unchanged: drops the 25.64 € Ø6.5 reamer (T02); plate
  walls 2.26 → 2.51, the bush's thin side 1.05 → 0.80 mm in compression only (hand). Use TRIG-REVIEW-CHK's verdict on
  it; apply it if it holds.
- **Locking the bushes in place** after setting the rest stop (review §5): say how, with what he has.
