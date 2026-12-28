# LIMBCLAMP-ONE: the limb clamp in one piece, slot closed in the metal

## Why
Gabriel, 12-27: "What matters to me is very clever part that do their jobs excellently and are as easy to machine as they could be, even though the mechanism is intricate." Idea from the milling review (`C:/PX2work/scratch/mill_all/cams_limbs/DESIGN.md` part 1, `limb_clamp_old_new.png`, `work/clamp_new.step` as a rough shape): the slot's open end, today closed by a plastic spacer with two M4, nuts and washers, is closed by metal. About 7 g less per clamp at the limb's tip, no creep, 28 loose pieces gone.

## Inputs to use, not re-derive
- That folder (read only); earlier clamp studies: `git grep -n "LimbClamp" -- docs/established docs/handoffs`; loads rule 28 and `px2_twin/effort/rows.json`; the limb blank's real section (5 mm thick, full-round edges)

## Lock lines
u target 0.85; 12-23 decisions on the clamp's accepted marks in a dry fire; `run2/lock/6_solidworks.md` "What the milling work is for".

## Files
- New: `docs/limbclamp_one/`, `docs/handoffs/LIMBCLAMP-ONE.md`
- Must not change: the CAD (BOW-EDITS-CAD draws it if it passes; Gabriel 12-27: "Don't wait for me for CAD"), limits, checks

## Steps
1. What the spacer and its two screws really do: do they squeeze the limb, or only hold the slot's width? If they squeeze it, what does the squeeze do for the limb (rocking, wear, sound, the pin's load), and does the closed pocket with 0.05 to 0.10 mm of play lose it? How would play be taken up (thin shim, tape, a fitted pocket)? Judge honestly: this can sink the idea.
2. The best closed shape: end wall, round ends for a 4 mm cutter, inside rounds, the axle seat unchanged. As light as strength allows.
3. Strength in shot, 25 000 cycles and dry fire, on the clamp and on the limb where the pocket's ends touch it. Old against new. Two densities from u 0.6.
4. The shot with the lighter tips, both sides: bolt speed and energy, cable and string peaks, cam timing, dry fire loads. If the loads rise, which parts notice.
5. Fit: limb goes in, axle, cam, string and cable clearances through the whole draw.
6. One picture old against new, no codes.

## Done when
A yes or no with numbers old against new, and the solid ready to draw if yes.

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`). One heavy calculation on this PC at a time, the rest on Winder.

## Out of scope; stop and park if
Nothing goes into the CAD here: the coordinator shows him the result.

## Work done ahead
A subagent works ahead on this task since 12-27 18:45: `C:/PX2work/scratch/ahead/LIMBCLAMP-ONE/` (`AHEAD.md`, read only for you). If the page is there, start from it: check its shape against the live CAD and its loads and solves against their sources, then apply; don't solve again what holds. If it isn't there yet, begin with the CAD read-back and look again. Its numbers count only once you have checked them.
