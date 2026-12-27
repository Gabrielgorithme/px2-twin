# MILL-REACH: how deep his 4 mm cutters can really go

## Why
Gabriel, 12-27: "Of course a 4mm end mill can mill an 8mm slot. As far as depth go, use science to figure out what's reasonable, my end mills can go pretty deep. Don't do it yourself, have expert agents do it". The handle's machining plans need sourced depth limits instead of a guess.

## Inputs to use, not re-derive
- `run2/lock/6_solidworks.md`, "His mill's facts" (Genmitsu 3030-PROVer Ultra, 24 000 rpm, 4 mm cutters, his usual 0.2 mm side engagement at 2000 mm/min in aluminium)
- `docs/handles/fold/easy_mill/easy.py` (bow piece: slot 8.4 wide, about 28 mm deep, between two arms: measure it)

## Files
- New: `docs/handles/fold/mill/reach/` (`REACH.md`, `reach.json`, script), `docs/handoffs/MILL-REACH.md`
- Must not change: the CAD, limits, checks

## Steps
1. Sources first: cutting force coefficients for 7075 and 6061, carbide stiffness, core diameter of 2 and 3 flute 4 mm cutters, long-reach cutters really sold (flute length, neck, total length), published depth advice, and measured stiffness of small gantry mills like his. Each with its link; what is not found is `assumed` with a range.
2. Physics: cutting force from engagement and feed; bending of cutter (flutes and shank as a stepped beam), holder and machine in series; bending stress in the carbide; wall error and slope; chatter (stability limit for a slender cutter, with the range of damping); the thin arms of the part bending too.
3. Result, for side milling, slotting and finishing, in 7075 and 6061: stick-out from 10 to 45 mm against the engagement and feed that keep the wall within 0.02 and 0.05 mm, the cutter far from breaking, and metal removed per minute. Where it is comfortable, slow but fine, and unreasonable. Same table for 3 and 2 mm cutters and for a 4 mm ball mill's finishing pass.
4. Deep techniques that change the answer: flutes only at the tip with a relieved neck, stepping down with a light side cut, extending the cutter in stages, finishing the wall at full height or in bands, pre-drilling, chips and lubrication in a deep slot.
5. The bow piece's slot: can a 4 mm cutter do it as drawn, how, in how many minutes, with what wall error; and the same from another direction if that is better.
6. A cheap test cut he can do in scrap to confirm the limits (depths, what to measure).
7. `reach.json` first, within the first hour, committed early (other tasks read it), refined after.

## Done when
A table of reasonable depths with sources and uncertainty, an answer for the slot, and a test cut that would confirm it.

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`, "Swarm until 1 January 2027"). Good uses here: several agents each finding a different way to hold and cut the same part without seeing each other's; one who only attacks the plan as the machinist standing there; one who checks each set-up on the solid. You compare, check the numbers and decide. At most one heavy calculation on this PC at a time, the rest on Winder.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
Which exact cutters he owns: give the result per flute length and total length, list as one short question in the handoff what would sharpen it.

## Added 12-27 18:30, for the rework
Gabriel on his own 4 mm cutters: flutes 10 mm, 12 mm, "maybe 15", **no slimmer neck** (plain 4 mm shank; total length unknown, he is away); he buys what is needed if it is affordable on AliExpress; he has a dial indicator.
- Make the main table for **these** cutters: 10 to 12 mm flutes, plain shank, and one row or column for 15 mm flutes. The shank rubbing on walls deeper than the flutes: what it does, and how to avoid it (steps, 0.1 to 0.2 left for the last pass). The slim-neck cutter is the comparison.
- How far out each can stand safely with a usual 50 mm long cutter (how much must stay in the collet), against a 75 mm one.
- `TOOLS.md`: dial gauge off the list. Is the long 4 mm still the only one to buy? Try again for a real AliExpress link with flute, neck and total length readable (a subagent with the built-in browser may look; no login, no order).

## Work done ahead
A subagent works ahead on this task since 12-27 18:45: `C:/PX2work/scratch/ahead/MY-CUTTERS/` and `C:/PX2work/scratch/ahead/CUTTER-SHOP/` (`AHEAD.md`, read only for you). If the page is there, start from it: check its shape against the live CAD and its loads and solves against their sources, then apply; don't solve again what holds. If it isn't there yet, begin with the CAD read-back and look again. Its numbers count only once you have checked them.
