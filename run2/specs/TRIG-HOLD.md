# TRIG-HOLD: set the trigger for the most hold safety within a reasonable pull (Gabriel 12-14)

Gabriel 12-14, on the hold rule R6 (−5…−2°): "I don't care if the trigger pull force is above some abritrary value, as
long as it's reasonable for a trigger pull force. If i can get more safety within that I want it." DESIGN_LOCK now keeps
only R6's safety end (hold ≤ −2°); the −5° end is gone. Limits that stay: pull ≤ 45 N (the cap) and ≥ 15 N (the floor),
creep R7 2-4°, and every other latch rule.

1. In the latch twin's rule set (TRIG-FIX rules, docs/trigger_hw/hw_twin.py and wherever R6 is judged), make R6 a
   one-sided limit (≤ −2°). Tests that pin the old window: update the rule, not the tolerance; regenerated references
   shown old vs new (DESIGN_LOCK §5).
2. Find the rest-stop setting (the eccentric bush angle) that gives the most hold margin while every case still passes:
   pull ≤ 45 N at the heaviest case (600 N μ 0.30) and ≥ 15 N at the lightest (the bow's real 331 N, μ 0.05), creep 2-4°
   at every load the bow sees (331-408 N real, 517 and 600 N design), across the tolerance Monte Carlo the bench sheet
   already uses. Use TRIG-REVIEW-CHK's accepted spring bands. Report the hold, pull and creep at that setting against
   today's nominal, in a table.
3. Update the bench sheet: the rest-stop setting, how to set it (test 5) and what to check in the bow (tests 2b and 9).
Don't change any CAD. Hand in docs/handoffs/TRIG-HOLD.md, plain summary first, then ## Decisions.
