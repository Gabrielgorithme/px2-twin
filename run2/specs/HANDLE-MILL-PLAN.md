# HANDLE-MILL-PLAN: the final design of the handle's parts, thought through to the cutter

## Why
Gabriel, 12-27: "Making those parts in a clever way that requires less setups will save me hours and hours in front of the machine later, so give it all the effort needed. I'm okay if it takes days", and before it: "just approach it from a machinist who only has a 3 axis. I'm okay with making challenging parts but not before trying to find clever shortcuts first. Not ready to compromise on the final product quality".

## The goal, in his words (12-27, wins over anything below)
"What matters to me is very clever part that do their jobs excellently and are as easy to machine as they could be, even though the mechanism is intricate. They can still be challenging as long as it's justified. Thinking about milling will help design the parts, don't worry about nesting or stuff like that which doesn't affect design"
So the result is the **design of the part**: first does it do its job excellently (strength, stiffness, play, wear, feel, fit, look), then is it as easy to machine as it could be. Think through the milling only to find what the shape should be. For every feature: what job it does, could one feature do two jobs, could it go, and if it is hard to cut, why it is worth it (one line). Leave out what doesn't change the design: nesting, order of work, blanks' purchase, feeds, detailed hours. A rough count of set-ups, tilts and awkward cuts, old against new, is enough.

## Inputs to use, not re-derive
- Handoffs and folders of HANDLE-MILL-BONES-1, HANDLE-MILL-BONES-2, HANDLE-MILL-REST, HANDLE-EASY-MILL; HANDLE-CAD-ASM's handoff (what the assembly showed)
- `docs/handles/fold/grip_a/DESIGN.md`
- The bow piece's slot from the rear (30 mm deep): with every unknown on its bad side about 80 min, and 0.06 to 0.08 mm of waves on the wall. Keep that direction only with the 30 mm test cut as its first step and the other direction (from below, one set-up more) drawn up as the way out.
- New tools: he is open to buying some on AliExpress if needed (`run2/lock/6_solidworks.md`). One short list for the whole handle, each with size, what it saves, price and link, "needed" apart from "nice to have"; `TOOLS.md` of MILL-REACH if it exists.
- The cut checker `C:/PX2work/scratch/mill_all/sim/` (README.md; 13 known-answer tests pass): `hard_spots` shows where a shape is hard to cut and why, `Job` replays a set-up plan and reports what stays uncut, gouges and holder hits. Run both on every final milled part. A face counts as cut with up to 0.2 mm left; no T-cutters; its depth limits follow the provisional REACH.md, so update `RATES`, `OUTS` and the 20/30 mm limits to MILL-REACH's final table first.
- The Fable reviews `C:/PX2work/scratch/handle_review/*/REVIEW.md`. Faults of the drawn parts that the final designs must have solved, each named in the handoff with how: the grip's three M5x20 bottom out (6.6 mm into a 7.0 tap hole); a 0.44 to 0.84 mm web in the lock area of both grip halves; the links' set-screw holes were in no strength solve; nothing locates the three body parts and the bow piece to each other; pin fits (8 m6 dowels) not stated; the middle wood glued to both halves would lock the key and springs in; the bow piece's face square to its pins instead of tilted 0.24 degrees (handle 0.225 degrees off, key into the tongue handle down); pin A0's set screw can't be reached at any fold angle; at the folded end link and key stop together (one must keep 0.2 to 0.3 mm); the four hinge pins can slide out sideways, held by set screw and glue alone.

## Lock lines
`run2/lock/6_solidworks.md`: "His mill's facts", "Shapes for his mill", "Fewer set-ups"; how deep a cutter may go comes from MILL-REACH (`docs/handles/fold/mill/reach/`; read its branch `run2/MILL-REACH` while it isn't merged), never from a guess; internal corners R1.1 or more; "no custom steel parts"; u target 0.85; the look he chose (grip A with the wood on top, its outside shape and knurl).

## Files
- New: `docs/handles/fold/mill/PLAN.md` and scripts, `docs/handoffs/HANDLE-MILL-PLAN.md`
- Must not change: the CAD, limits, checks

## Steps
1. Attack the proposed parts first, twice: as the user of the handle (play, wear, dirt, a knock, thousands of folds) and as the machinist standing there (it slips, it sings, the cutter doesn't reach). Fix or drop.
2. The two designs for the grip halves: the better one, or the best of both. Say why in three lines.
3. The handle as one mechanism: features that do two jobs, pieces that can go or merge, faces that no longer need to be precise because another one takes the job, one direction of cutting per part where possible.
4. Check every final part on the solid: every face reached by a cutter with its real reach, set-up by set-up; nothing gouged; what is left standing is named. The tool in `C:/PX2work/scratch/mill_all/sim/` may help.
5. Strength of every changed part (u 0.85, two densities from 0.6), the fold run once with all of them, play old against new.
6. The final list, part by part, ready for HANDLE-EASY-CAD to draw: the solid, each changed feature with its reason, the hard features that stay and why.
7. For Gabriel: PLAN.md readable on a phone, one short section per part: a picture old against new, what it does better, what got easier to cut, what stays hard and why. No codes.

## Done when
One set of final part designs that fold, hold and can be cut, each no worse in its job than today and easier to machine or with the reason why not, and the list of changes for the CAD.

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`, "Swarm until 1 January 2027"). Good uses here: several agents each finding a different way to hold and cut the same part without seeing each other's; one who only attacks the plan as the machinist standing there; one who checks each set-up on the solid. You compare, check the numbers and decide. At most one heavy calculation on this PC at a time, the rest on Winder.

## Second pair of eyes
Gabriel, 12-27: "For every agent on the handle mechanism, have a Fable 5.2 agent check their work and suggest improvements if possible". Before you finish, start one subagent on model `fable` (Fable 5.2) with this spec, your result and your files, read only. It checks the work and suggests improvements. Take what is right, answer the rest in one line each under "## Fable review" in your handoff. You still check every number yourself. The coordinator also has one looking at the work in progress: answer its points there too.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: medium (solves on Winder). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
The look he chose would have to change to save a lot of time: park with one picture and the hours it saves.

## With the other changes (12-27, `C:/PX2work/scratch/ahead/TOGETHER/AHEAD.md`)
- **Pin fits, one rule for the whole handle:** an H7 bore grips an m6 dowel. Bores that hold a pin H7 (or tighter), bores that turn on it 8.02 to 8.03; the plans contradict each other today.
- BONES-1's slot corner clears "the key as drawn" by 0.05 mm and the key has changed: check with the final key. BONES-1 and -2 give different numbers for the same four features: one set.
- The folded stop is fitted in one place only: the short link's flat (easy to stone, easy to replace); the bow piece's seat is cut to size with the pin holes.
- The body's threads and groove also carry the riser halves' twist in a dry fire: keep RISER-FLAT's result in view.

## It must come apart again (12-27, `C:/PX2work/scratch/ahead/ASSEMBLY-WALK/AHEAD.md`)
The final designs together pass its walk: built, opened, a spring changed, closed again, on the real solids, with standard keys. The left grip half comes off sideways without unstringing the bow; every pin is held by shape, not by glue; both locks keep 1 mm or more of key travel in reserve. PLAN.md for Gabriel says in a few lines how he opens it.

## From the audit of the grip halves (12-27)
Repeat the grip halves' reach check with plain 4 mm shanks (0.1 step-off per flute length), not the 3.8 neck the second checker used, and mark the 19 mm collet nut as something Gabriel measures before cutting.
- Second plan: its order of work was never replayed move by move and the right half never went through the cut checker (`scratch/mill_all/sim/millsim.py`; it didn't finish). Replay both clampings for both halves of the shape you pick, with the left half's steel screw heads under the skin while the skin is milled. HANDLE-EASY-CAD repeats it on the saved parts.

## His real cutters (12-27, `run2/lock/6_solidworks.md` "His cutters")
Plan with what he owns: 4 mm flat, R0.2 or R0.5 with 12 mm flutes and three teeth, smaller flats, a 3 mm ball. Where a plan says 4 mm ball, his 3 mm ball does it (Gabriel 12-27: "can be replaced systematically with a 3mm"): check its reach there. He has no 4 mm with R1.0: his 3 mm ball or a round for his R0.5 does it, or a line "buy this" with what it saves. ER11: nut 19 mm across, check with 16 where it is tight.

## From HANDLE-MILL-REST's audit (12-27)
The links' set-screw holes: the long link reads u 0.78 on a smooth 3.0 hole (400 N knock, assumed) and no solve has the M3 thread's notch. Keep the first turns of thread out of the peak at the pin bore (a plain 3.2 start there, thread further out), or add metal beside the hole; give the number with the thread's notch counted before the links are redrawn.

Cutter choice is free (Gabriel 12-27: "If needed I'll buy a 4mm ball end mill or use a large corner radius 4mm end mill it's whatever"): take the one that gives the best part with the fewest set-ups, his own first when it does the job as well. Don't bend a shape or add a set-up to avoid a cheap cutter; list any to buy in one line each, with what it saves.

## Depths for his own cutters (12-27, second version, simulated)
`C:/PX2work/scratch/ahead/MY-CUTTERS/AHEAD.md`: 4 mm with 12 mm flutes takes 12 deep per layer to 15 out, 4 deep to 30, 0.3 to 38, nothing beyond; deeper than the flutes, stay 0.1 further off the wall per flute length. MILL-REACH's audited tables win where they differ. The bow piece's slot needs about 32 out: 0.3 per layer, or stay at 31. Update the rates in `C:/PX2work/scratch/mill_all/sim/millsim.py` before timing or checking anything with it.

## Keep it to set-ups (Gabriel 12-27, wins over everything above on cutting)
"let's not hyper optimize for specific cuts, just minimizing setups is enough". Decide each part's shape by its number of set-ups, whether one of his cutters reaches every face (a yes/no from REACH.md), its strength and its look. No minutes, feeds, layer plans or test cuts. Whoever draws doesn't wait for them.
