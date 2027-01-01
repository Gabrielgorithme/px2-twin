# KNURL-REAL: the wood's knurling drawn as the ball end mill cuts it

## Why
Gabriel, 1 January 2027: "About the handle still, the knurling on the wood is not the way it would be for real (parallel passes with a ball end mill), it's a very low priority thing but would be better if CAD showed how it will actually look". That is his yes to this change of looks in his CAD. Very low priority: never ahead of other handle work, never a reason to hold SolidWorks.

## What is there
`HandleWoodLeft` and `HandleWoodRight`, folder "Knurl" (`docs/cad/HANDLE-CAD-PARTS/knurl.py`, `CHANGE_LOG.md` "The knurl"): one pass along the metal, then two families of parallel passes, Pitch 4.4, Depth 0.8, 45 degrees each way, planned for the 2 mm ball. Drawn as **flat-bottomed grooves 1.5 wide with straight walls**; SolidWorks refused a round at their foot on the crossed net. So the look is wrong, not the plan.

## Steps
1. Scratch copies first. Draw the grooves round: R1.0 floor, 0.8 deep below the grip's skin, 1.96 wide at the skin, the middle lines and the named Pitch and Depth kept. Ways worth trying, in this order: a swept cut with a solid ball or round profile along each middle line laid on the offset skin; the round groove as a surface, patterned and cut; one family as one cut, then the other.
2. Passes as a mill makes them: parallel in the set-up plane, the ball following the curved skin at one depth, with the round run-out where a pass really ends. Say where the ball cannot keep the depth (steep skin near the edges) and draw what it leaves there.
3. Still driven by Pitch, Depth and one ball size; no imported body. Rebuild time and triangle count old against new: if the wood rebuilds in more than about 10 s, or the twin's mesh grows a lot, make a light configuration for work and keep the real one for looks.
4. The new wood shapes from HANDLE-REAR-LOOK come first: work on the wood as it is after that change.
5. Backup, save, read back, 0 errors. One picture close up, old beside new.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 2 agent-hours; stop at 3 and report what SolidWorks refuses. Test budget: 10 min. Memory class: light. needs_sw: edit.

## Depends on
HANDLE-REAR-LOOK (its CAD follow-up, when there is one, goes before this too).
