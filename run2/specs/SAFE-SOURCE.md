# SAFE-SOURCE: a safety bolt made from hardware you can buy (Gabriel 12-14)

His words: "safety bolt, found no source : that's to be fixed in design and CAD by replacing with something that can be
sourced. I'm not ordering a dowel as a custom made part."

Today (SAFE-NEW, established 12-04): a cross-bolt manual safety at B(-209.5, 4.5) with a neck and two detent grooves
(Safe / Fire), turned from Ø4 silver steel and hardened. A Ø0.8 music-wire leg (P05) clicks into the grooves. Safe stops
the trigger at 1.03 deg, with a margin of at least 0.89 deg to the break at 2.80 deg. At a 150 N yank in Safe: 735 N,
neck root 773 MPa against Rm 2000, TriggerLeft bearing 80 MPa against 250.

## Goal
The same function (manual safety, Safe / Fire, positive detent, the same blocking of the trigger), built only from stock
hardware he can buy on his source list, plus simple machining he does himself on his own parts (aluminium milling,
drilling, cutting or filing a stock part). No part made to order, no turning and hardening steel.

## Work
1. Propose at least three designs. For example:
   - a stock shoulder screw (ISO 7379) or a hardened dowel as the bolt, with the detent moved into a part he mills, such
     as a ball plunger or spring plunger (a stock item) clicking into holes or grooves in his aluminium;
   - a rotating lever on a stock dowel, with a stock ball-detent plunger;
   - a sliding block in a milled slot, on a stock dowel.
   For each one: parts (stock, priced from his sources), what he machines, how it blocks the trigger, what it changes in
   the CAD.
2. Check the chosen design with the same checks SAFE-NEW passed: Safe position margin to the break (≥ 0.89 deg, or say
   why the new one is different), the 150 N yank in Safe (stress against each part's real material), the bearing in the
   plates, the cocking lever sweep clearance (≥ 5 mm, as before, or at least the DESIGN_LOCK minimum), and that the
   detent holds against vibration and a light push. Label every number.
3. Pick the simplest design that passes. Choose it under DESIGN_LOCK section 0; Gabriel asked for the change, so no
   card is needed unless no design passes.
4. Apply it to his CAD (he asked for "design and CAD"):
   - before the first edit, zip every file you'll save to C:/PX2work/_archive/cad_backup_2026-12-14_safe.zip and check
     the zip;
   - edit the parts, keep the assembly mates sound, run interference detection on the area, and save;
   - run the twin's CAD re-read for the changed parts (the CAD-SYNC path), so the twin matches.
5. Update the shopping list (docs/procurement) and its Excel file for the new stock parts. Remove P25 (silver steel).

SolidWorks crashed on 12-14 at 04:49. If it isn't answering, wait (Gabriel restarts it). Don't kill anything you
didn't start. Check memory with mem_guard before saves (at least 1.5 GB free commit).
Hand in docs/handoffs/SAFE-SOURCE.md: a plain summary first, then ## Decisions.

## Added 12-14 11:00 from the trigger hardware review (Gabriel: "Feel free to queue anything else from the fable review")
The review (docs/reviews/TRIGGER_HW_REVIEW_2026-12-14.md) is model output: check each point before using it, and say what you found.
- **One more candidate (idea 9):** an M3 x 35 partly threaded 12.9 screw carrying two Ø4 sleeves with a gap (the gap
  is the neck), keeping the Ø0.8 wire detent. The review prefers keeping the wire detent over a ball plunger (no hole in
  a plate edge).

## Added 12-14 13:00
The Tensioner mount stays as is (Gabriel 12-14), so the M4x30 front cross screw through the handles stays. SAFE-NEW
said that screw had to move for its plunger: design around it where it is.
