# HANDLE-EASY-MILL: the folding handle's key and bow piece made easy to mill

## Why
Gabriel, 12-27, on the picture of the drawn parts: "Key and bow piece look like hell to machine, but I'll do it if it's needed". What the two parts do is needed; their shapes came from the strength solves and the fold, nobody looked for the easiest way to make them. Both have strength left (bow piece u 0.49, key 0.58) and neither is made. He has a 3-axis mill and makes one of each.

## The goal, in his words (12-27, wins over anything below)
"What matters to me is very clever part that do their jobs excellently and are as easy to machine as they could be, even though the mechanism is intricate. They can still be challenging as long as it's justified. Thinking about milling will help design the parts, don't worry about nesting or stuff like that which doesn't affect design"
So the result is the **design of the part**: first does it do its job excellently (strength, stiffness, play, wear, feel, fit, look), then is it as easy to machine as it could be. Think through the milling only to find what the shape should be. For every feature: what job it does, could one feature do two jobs, could it go, and if it is hard to cut, why it is worth it (one line). Leave out what doesn't change the design: nesting, order of work, blanks' purchase, feeds, detailed hours. A rough count of set-ups, tilts and awkward cuts, old against new, is enough.

## Inputs to use, not re-derive
- `docs/handles/fold/grip_a/DESIGN.md` (parts 2 to 5), `fe.py`, `fe.json`, `check.json`, `balance.json`, `swing.py`; `docs/handoffs/HANDLE-GRIP.md`
- The parts as drawn: `docs/cad/HANDLE-CAD-PARTS/key.py`, `bow_piece.py`, `CHANGE_LOG.md` (`flat_mill_check`: bow piece 12 fails, key 4), `docs/handoffs/HANDLE-CAD-PARTS.md`
- `docs/fe/CYL_PLANE.md` (the clamp trap in contact solves)

## Lock lines
`run2/lock/6_solidworks.md` and `run2/DESIGN_LOCK.md` "CAD and hardware": his shop, his cutters, internal corners R1.1 or more; "no custom steel parts" (12-23); stock hardware only; u target 0.85.

## Files
- New: `docs/handles/fold/easy_mill/` (DESIGN.md, scripts, results, one picture), `docs/handoffs/HANDLE-EASY-MILL.md`
- Must not change: the fold (pins A0 and B, links, angles), the bones, the bow body's joint and M6 places (HANDLE-CAD-BODY is drawing them now), the CAD, limits and checks

## Steps
1. For each of the two parts, a table of every feature: what it is for, which set-up and cutter it needs, what happens if it goes or gets simpler. Name what really makes it hard: number of set-ups, how it is held in each, ball-mill surfacing, small cutters at depth, tight features that sit in different set-ups.
2. **Think like a machinist who only has a 3-axis mill** (Gabriel, 12-27: "Don't make it 1000 easy to machine pieces that will hold together janky, just approach it from a machinist who only has a 3 axis. I'm okay with making challenging parts but not before trying to find clever shortcuts first. Not ready to compromise on the final product quality"). One solid piece is the default for both parts. Look for the clever shortcuts first: which way up it sits in the vice; which face is made first and becomes the reference for the rest; stock left on as a handle and cut off last; a simple soft jaw or a plate that uses the part's own pin or screw holes; pins and seat bored in the same set-up so they are true to each other; drafts, rounds and steps turned so that a normal end mill or its corner radius makes them; ball-mill passes only where they are seen or carry load; features that don't earn their place left out.
   Then at least two real alternatives per part. A second piece is allowed only where it makes a better part, not just an easier one, with a joint as stiff and tight as solid metal and invisible or clean to look at. No stack of plates.
3. Pick per part the one that a good machinist would be proud of: least trouble for the same finished quality. Never worse than today in strength (u 0.85 or less), play at the lock and at the grip's end, fit, or look. The fold gaps of DESIGN.md part 3 stay within 0.1 mm of today or at least 0.3 free. If a feature stays hard because the part needs it, keep it and say why in one line he can read: he makes challenging parts when they are worth it.
4. Solve the picked shapes in the cases that governed (knock down, folded back, sideways, folded lock), real contact at the joint faces, two densities where u is 0.6 or more; run the fold again on the solids.
5. **Plan the operations, then let the plan correct the shape** (Gabriel, 12-27, on the picture of the new bow piece: "Yes that looks better. I think going as far as to plan the operations will give good insight"). For each part, from sawn stock to finished, set-up by set-up:
   - how it lies in the vice or on a plate, what it rests on, what the jaws hold and how much, what the stop or probe touches (the zero), what stock is left for the next set-up to hold;
   - the operations in order: cutter (diameter, corner radius, how far it must stick out against its diameter), what it cuts, rough or finish, smallest inside corner, depth; drilling, reaming or boring of the pin holes and in which set-up, so that both pins and the seat are true to each other;
   - what each set-up makes true to what, where an error of 0.02 to 0.05 mm between two set-ups lands, and whether it matters for the lock, the pins or the fold;
   - the risky moments: thin walls, chatter, a last cut that frees the part, a cutter or spindle nose that hits the part or the vice (check it on the solid, with a normal cutter length and holder; say what was assumed);
   - how he measures that it is right before he unclamps.
   Then go back over the shape: whatever costs a set-up, a tilt, a long thin cutter or a fiddly grip and does nothing for strength, play, fold or look gets changed, and is solved and folded again if it touched a loaded spot. Say what the plan changed. Old against new: set-ups, tilts, cutters, ball-mill passes, pieces, u.
   Feeds, speeds and G-code are not part of it.
   **Plan for his real mill** (`run2/lock/6_solidworks.md`, "His mill's facts"): cutters of 4 mm or smaller, reach stated for each. The 8.4 mm wide slot is milled with a 4 mm cutter in several passes; its depth (about 28 mm) is judged with MILL-REACH's limits (`docs/handles/fold/mill/reach/`, on its branch or main), not with a guess. Change the shape only if those say it is slow or poor, or if it saves a set-up. Compare old and new by hours too: set-ups and clamping, and volume removed at his rates.
6. One picture: old and new of both parts, no codes.

## Done when
A table old against new per part, the new shapes solved and folded, the operation plan of each (one page at most, one small sketch per set-up), and solids plus dimensions ready for HANDLE-EASY-CAD to draw.

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`, "Swarm until 1 January 2027"). Good uses here: several agents each finding a different way to hold and cut the same part without seeing each other's; one who only attacks the plan as the machinist standing there; one who checks each set-up on the solid. You compare, check the numbers and decide. At most one heavy calculation on this PC at a time, the rest on Winder.

## Second pair of eyes
Gabriel, 12-27: "For every agent on the handle mechanism, have a Fable 5.2 agent check their work and suggest improvements if possible". Before you finish, start one subagent on model `fable` (Fable 5.2) with this spec, your result and your files, read only. It checks the work and suggests improvements. Take what is right, answer the rest in one line each under "## Fable review" in your handoff. You still check every number yourself. The coordinator also has one looking at the work in progress: answer its points there too.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: medium (solves on Winder). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
A better shape would need another place for a pin, or changes how the closed or folded handle looks from outside at arm's length: say so in the handoff, take the best one that doesn't.
