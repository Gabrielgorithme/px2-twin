# TENS-TOPO: the Tensioner shaped by Fusion, then made machinable, shown to Gabriel

## Why
Gabriel, 1 January 2027: "As an experiment : agents should to a topological optimization for the tensioner in Fusion, then adapt it into a version that's machinable, and show it to me".

## Inputs to use, not re-derive
- `docs/tens_topo/` from TENS-TOPO-SETUP: keep bodies, no-go bodies, loads, fixings, recipe, today's figures.
- Fusion on this PC through `mcp__fusion-bridge__*` (education licence). What works and what does not: the coordinator's notes below.
- His machine and cutters: `run2/lock/6_solidworks.md` (4 mm or smaller, no 6 mm tool, ball end mills, floor fillets without an upper limit, garage 3-axis). His edges: same file, lines of 12-28.

## Steps
1. **Optimise in Fusion** on the setup's bodies and loads, in a new document in his Fusion project `AGENT-PRACTICE`, never in another project or document of his. At least two outcomes: free shape, and 3-axis milling. Save the outcomes' files and their settings.
   Nothing that costs money or tokens, no purchase, trial, extension or terms to accept: if Fusion asks for one, stop and park with its exact words.
2. **The machinable version:** a clean solid redrawn after the optimised shape, not its raw mesh: 15 mm stock, his cutters, at most the two set-ups he has today, each pocket reachable, thinnest web 2 mm, no pocket that only saves grams and costs an hour.
   His look: soft chamfers and rounds on what one sees, in the proportions of his own parts. Knob seats and mount as today.
3. **Check it with our own solver** as the bar today was checked: dry fire, ringing, shot fatigue, two densities where u is 0.6 or more; room round it over the cycle. Lengthen a web where it misses 0.85 and solve again.
4. **Compare honestly:** mass, worst u, stiffness at the knob, milling time and set-ups, today / optimised / machinable. Say plainly if the gain is small or if today's bar is as good.
5. **One picture for him:** the three shapes side by side from the same two angles, in the bow's colours, with mass and worst "% of its limit" under each. No codes. And the machinable one in place on the bow.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 4 agent-hours. Test budget: 5 min. Memory class: heavy. needs_sw: none. Audit tier hint: full.

## Depends on
- TENS-TOPO-SETUP: the problem's bodies and loads.

## Out of scope; stop and park if
His SolidWorks CAD and the twin (he decides after the picture); a new mount; money, tokens or terms in Fusion.

## Coordinator's notes on Fusion (1 January)
- Version 2707.1.38. `adsk.sim` has `GenerativeStudy`, milling limits and load cases, but `Simulations.get(doc)` answered None, also in a saved document and with the Simulation workspace open. Let Fusion load fully before the first call (a workspace opened too early breaks the session).
- `generate()` sends the bodies to Autodesk's cloud; the document must be saved first.
