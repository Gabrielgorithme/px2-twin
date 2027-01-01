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

## Gabriel's choice (1 January 2027, 10:04; it replaces the free hand of step 2)
He looked at Fusion's five shapes, the worker's first bar and today's bar in 3D. Kept: A (`outcome_01`) and B (`outcome_02`, 3-axis). Tossed: the other three, the worker's 65 g bar, today's.
- On A: "I like the thin bridge, helps the futuristic look and wouldn't be that hard to mill, also doesn't really require more stock material".
- On B: "Pretty good except the sharp recess at the arms root".

So the machinable version is `outcome_02` redrawn clean: slim curved arms, the thin bridge kept (2 mm at least each way; its strength, buckling and milling checked), and the recess where the arm's rear edge meets the mount block, near (-222, +-11), blended in one smooth curve, as large as the side handle's room allows.
**"Weight is not an issue, aesthetics are"** (Gabriel, 10:10): between shapes that hold, the better looking one wins; metal goes where it looks good, and nothing is cut just to save grams. Target u 0.85 as before; arms grow in height before width. Stiffness at the knob against today's bar in the same hold, with what it does to cable tension and draw. The 65 g bar stays as the fallback, one line.
The picture shows today / `outcome_02` / the machinable one.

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
