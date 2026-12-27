# HANDLE-MILL-PLAN: one machining plan for the whole folding handle

## Why
Gabriel, 12-27: "Making those parts in a clever way that requires less setups will save me hours and hours in front of the machine later, so give it all the effort needed. I'm okay if it takes days", and before it: "just approach it from a machinist who only has a 3 axis. I'm okay with making challenging parts but not before trying to find clever shortcuts first. Not ready to compromise on the final product quality".

## Inputs to use, not re-derive
- Handoffs and folders of HANDLE-MILL-BONES-1, HANDLE-MILL-BONES-2, HANDLE-MILL-REST, HANDLE-EASY-MILL; HANDLE-CAD-ASM's handoff (what the assembly showed)
- `docs/handles/fold/grip_a/DESIGN.md`

## Lock lines
`run2/lock/6_solidworks.md`: "His mill's facts", "Shapes for his mill", "Fewer set-ups"; how deep a cutter may go comes from MILL-REACH (`docs/handles/fold/mill/reach/`; read its branch `run2/MILL-REACH` while it isn't merged), never from a guess; internal corners R1.1 or more; "no custom steel parts"; u target 0.85; the look he chose (grip A with the wood on top, its outside shape and knurl).

## Files
- New: `docs/handles/fold/mill/PLAN.md` and scripts, `docs/handoffs/HANDLE-MILL-PLAN.md`
- Must not change: the CAD, limits, checks

## Steps
1. Attack the plans first, as a machinist who has to stand there: for each set-up, what goes wrong (it slips, it sings, the zero is lost, the cutter doesn't reach, the part moves when the last web goes)? Fix or drop.
2. The two plans for the grip halves: take the better one, or the best of both. Say why in three lines.
3. Everything together: a blank size per part (no plate nesting, Gabriel 12-27), fixtures shared, order of work, parts that can be fitted to each other as he goes, a cheap test cut before the risky ones.
4. A cutting simulation of every set-up of the final plan on the solid (height map or voxels, 0.2 mm or finer, cutter with its real reach and holder): what is left standing, what is gouged. Nothing gouged; what is left standing is named.
5. Old against new for the whole handle: set-ups, clampings, cutters, hours (`assumed` or `simulated`), strength.
6. The final list of shape changes, part by part, ready for HANDLE-EASY-CAD to draw, with their solids and the solves that cover them. The fold run once with all of them.
7. For Gabriel: PLAN.md readable on a phone, one short section per part with a sketch per set-up, no codes; at the top the three things that save him the most time.

## Done when
One plan for the whole handle, cut in simulation without a gouge, fewer set-ups and hours than today with the numbers, and the list of changes for the CAD.

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`, "Swarm until 1 January 2027"). Good uses here: several agents each finding a different way to hold and cut the same part without seeing each other's; one who only attacks the plan as the machinist standing there; one who checks each set-up on the solid. You compare, check the numbers and decide. At most one heavy calculation on this PC at a time, the rest on Winder.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: medium (solves on Winder). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
The look he chose would have to change to save a lot of time: park with one picture and the hours it saves.
