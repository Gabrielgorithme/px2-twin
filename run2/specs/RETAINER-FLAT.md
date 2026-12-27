# RETAINER-FLAT: limb retainers without the step under the flange

## Why
Gabriel, 12-27: "What matters to me is very clever part that do their jobs excellently and are as easy to machine as they could be, even though the mechanism is intricate." Idea from the milling review (`C:/PX2work/scratch/mill_all/cams_limbs/DESIGN.md` part 2, `retainer_old_new.png`): the 1.25 mm step under the flange repeats the centring the flange already does. Without it the whole retainer is cut from one side, and the riser's hole can be 6 mm instead of 10, leaving more metal in its most loaded web.

## Inputs to use, not re-derive
- That folder (read only); the riser and retainer studies (`git grep -n -i "retainer" -- docs/established`); loads rule 28 and `px2_twin/effort/rows.json`
- `C:/PX2work/scratch/mill_all/frame/` (the riser's designer uses the 10 mm hole to line up the riser's two sides: a 6 mm reamed hole must do it too)

## Files
- New: `docs/retainer_flat/`, `docs/handoffs/RETAINER-FLAT.md`
- Must not change: the CAD, limits, checks, the limb's contact surface

## Steps
1. What really centres and holds the retainer today, with real play; does anything else use the step or the 10 mm hole (screws, mates, assembly order)?
2. Strength old against new for retainer, riser web, M5 thread (about 16 mm left in the lower one): shot, 25 000 cycles, dry fire. Reuse the riser's model and cache.
3. Slip of the flange under the limb's push: screw clamp against the force, old against new.
4. A second option on the same joint (`C:/PX2work/scratch/mill_all/shop/DESIGN.md` idea 1, `1_limb_root.png`): one 3 mm steel pin instead of three M3 per side, the M5 in 12.9 at about 9 kN. Six screws and nuts less per bow, 18 holes become 6. The catch is slip: by hand 1.0 times the limb's sideways push with the hardest front cushion, 1.5 with a medium one. Say yes only if it holds with margin in the worst case, every shot.
5. One picture old against new, no codes.

## Done when
A yes or no with numbers old against new, and exact dimensions to draw if yes.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`). One heavy calculation on this PC at a time, the rest on Winder.

## Out of scope; stop and park if
Nothing goes into the CAD here.

## Work done ahead
A subagent works ahead on this task since 12-27 18:45: `C:/PX2work/scratch/ahead/RETAINER-FLAT/` (`AHEAD.md`, read only for you). If the page is there, start from it: check its shape against the live CAD and its loads and solves against their sources, then apply; don't solve again what holds. If it isn't there yet, begin with the CAD read-back and look again. Its numbers count only once you have checked them.

## With the other changes (12-27, `C:/PX2work/scratch/ahead/TOGETHER/AHEAD.md`)
- Its pocket shares about 6 mm of metal with the riser's front screws (RISER-FLAT, RISER-FRONT-HOLE): use the front seat as RISER-FLAT leaves it, or give the result for both.
- The one-pin option is short exactly in the shot with the hardest cushion. If LIMBCLAMP-ONE's lighter tips lower that push, judge it with both loads, and say which it needs.

## Bench walk of the bow half (12-27, `C:/PX2work/scratch/ahead/BENCH-FRONT/AHEAD.md`; check it)
- Four of the six M3 nuts under the limb posts can't be held by an ordinary tool (round R3.5 flute, lower limb 1.5 to 2.2 mm away). If the one-pin option is a no: some shape that keeps the nut from turning, or a bought part. Gabriel 12-27: "I can't machine square holes there so careful": no sharp inside corner, R2 or more for his 4 mm cutter, and reachable at that depth. The round R3.55 grooves at two of the holes aren't in the 5 December record; they are there now (the crown was widened on 12-12).
- Lighter limb tips don't lower the limb's push on its post: judge the pin on today's push.
- Gabriel 12-27, on the one pin: "Good about the steel pins I'm open to it too, this crossbow has so many screws". If the pin passes at today's push, it is the preferred option.
