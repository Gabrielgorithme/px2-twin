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

## Amendment 2026-12-20 (coordinator): the backer bar is part of this study
FE-PLATES-1219 (parked 06:12, card picture `run2_state/cards/FE-PLATES-1219_backer.png`, handoff
`docs/handoffs/FE-PLATES-1219.md`) found the new 2.5 mm BackerBar7075 behind the 98A stop block overstressed in 3D
contact FE: 688.5 MPa vs the 460 MPa limit at the 600 N shot with the 200 MPa secant block, **u 1.50** (CalculiX,
converged; the hand check's u 0.84 missed the ~11 mm span and the off-centre block); 408 N shot ~u 1.41; Gent-111
block u ~1.05-1.12 (estimates). A 3.0 mm 7075 bar alone drops the soft-end stop energy ratio to 1.17 < 1.25, so the
backer and the stop margin must be solved together. A narrower 98A window is out (Gabriel 12-19 "Geometry over
acceptance windows"); so is a bench test.

Added targets:
- **Backer u <= 0.85** (the project's design target for the stop parts, SEAR-CAD's lug/tooth line and the 0.85 line
  of FE-PLATES-1219) at the 600 N shot with BOTH the 200 MPa secant block and the Gent-111 block (and the 408 N shot
  reported), checked with the SAME 3D contact model: `docs/fe/plates1219/backer.py` + `backer_geom.py` + `geom/`
  from FE-PLATES-1219 (commit 55704412 or later). That task is not merged (it waits on TWIN-MESH-1220): fetch them from its branch,
  `git show run2/FE-PLATES-1219:docs/fe/plates1219/<file>` (or `git checkout run2/FE-PLATES-1219 -- docs/fe/plates1219/`
  into your worktree), adapt a copy for your candidates, and say in the handoff which commit you took. Two-density
  convergence on the winner, as FE-PLATES did. Also report the MidPlateV2 slot-edge bearing for the winner.
- Candidates to weigh, at least: a stock steel key / flat bar in the same slots (no plate change), a stronger section
  (deeper or wider bar, slot change accepted only if machinable with his end mills and the plates keep their walls),
  a mid support bearing on the plate faces (FE-PLATES option c), and combinations. Each judged TOGETHER with the stop
  energy ratio >= 1.25 at the soft 98A end (a stiffer backer changes it), the cocking margin >= 1.5 at the worst
  corner, room, machining limits, mass and what is already solved.
- Still copies only, his CAD never saved. The end stays ONE card: one combined question in his template, "Are you
  okay for changing part X and Y, for purpose Z?", naming every part the winner changes (backer, plates, lug...), with
  one picture showing the backer change and both stop margins old -> new.

## How
- Start from SEAR-CAD's handoff (sessions 18-21) and SEAR-ASM's assembly read-back (DESIGN_LOCK "CAD read-back first").
- Solve in the whole-mechanism context and keep what is solved (Gabriel 12-18): spring, lug, block, backer, pin D,
  latch feel, the trigger halves and the nut (frozen) together, not one number in isolation.
- Work on COPIES only. Save none of his CAD: inventory of his CAD folder identical before and after.
- Re-check every row the change touches with its own method (FE through `tools/fe`, latch twin, stop law).

## End
ONE card in his template ("Are you okay for changing part X and dowel Y, for purpose Z?"), with before/after pictures,
the exact CAD edits, both margins old -> new and the backer u old -> new; `needs_human`. If no change inside the limits reaches both targets,
say how far the best one gets and what would be needed. Never lower a limit or redefine a check.
Handoff `docs/handoffs/SEAR-MARGIN.md`, plain summary first and `## Decisions`.
