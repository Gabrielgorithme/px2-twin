# SEAR-MARGIN: geometry margin for the two sear-stop numbers that pass only on a bench check (Gabriel 12-19 ~23:00)

Added 2026-12-19 by the coordinator. Tier 2, `needs_sw: true` (copies only), after SEAR-ASM and CAD-RESYNC-1219 (the resync of the
approved geometry runs first; this study ends on a card).

## Gabriel's approval
"Find geometry margin (Recommended)" to: "Two numbers of the approved sear stop only pass on a bench check: the cocking
margin is 1.48 at the worst tolerance corner (target 1.5; 1.63 nominal), and the 1.31 stop margin needs the printed 98A
to measure at least 40.3 MPa (estimates 42-111). Are you okay for a follow-up to look for a small geometry change that
puts both above target without relying on a bench check?" (`run2/lock/7_order_and_later.md`, 12-19 ~23:00; his rule
"Geometry over acceptance windows", 12-19: fix short margins with geometry within machining and room limits, not
narrower material windows or bench tests.)

## Goal
Find the smallest geometry change, within the room the crossbow has and his machining limits (his end mills r 0.2 /
0.5 / 0.75, 3-axis; multi-setup allowed for the sear route only, section 7; stock springs only, no custom spring, no
Amazon.de), that makes:
- the cocking margin >= 1.5 at the worst tolerance corner (today 1.48; SEAR-CAD Part C "Spring cocking balance");
- the stop energy ratio >= 1.25 down to the lowest 98A stiffness he could print, below 40.3 MPa (e.g. 35 MPa; state
  the floor you reach);
- while keeping the lug and backer bar u <= 0.85 (stiff 98A end, converged FE as SEAR-CAD did), the latch 300 / 300
  draws with 0 no-latch, and every clearance and wall already checked.

## How
- Start from SEAR-CAD's handoff (sessions 18-21) and SEAR-ASM's assembly read-back (DESIGN_LOCK "CAD read-back first").
- Solve in the whole-mechanism context and keep what is solved (Gabriel 12-18): spring, lug, block, backer, pin D,
  latch feel, the trigger halves and the nut (frozen) together, not one number in isolation.
- Work on COPIES only. Save none of his CAD: inventory of his CAD folder identical before and after.
- Re-check every row the change touches with its own method (FE through `tools/fe`, latch twin, stop law).

## End
ONE card in his template ("Are you okay for changing part X and dowel Y, for purpose Z?"), with before/after pictures,
the exact CAD edits and both margins old -> new; `needs_human`. If no change inside the limits reaches both targets,
say how far the best one gets and what would be needed. Never lower a limit or redefine a check.
Handoff `docs/handoffs/SEAR-MARGIN.md`, plain summary first and `## Decisions`.
