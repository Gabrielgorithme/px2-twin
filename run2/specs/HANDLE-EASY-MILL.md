# HANDLE-EASY-MILL: the folding handle's key and bow piece made easy to mill

## Why
Gabriel, 12-27, on the picture of the drawn parts: "Key and bow piece look like hell to machine, but I'll do it if it's needed". What the two parts do is needed; their shapes came from the strength solves and the fold, nobody looked for the easiest way to make them. Both have strength left (bow piece u 0.49, key 0.58) and neither is made. He has a 3-axis mill and makes one of each.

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
5. How to make each one: stock, how it is held, order of set-ups, cutters, what is tight and how he checks it. Old against new: set-ups, cutters, ball-mill passes, pieces, u.
6. One picture: old and new of both parts, no codes.

## Done when
A table old against new per part, the new shapes solved and folded, a making plan of half a page each, and solids plus dimensions ready for HANDLE-EASY-CAD to draw.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium (solves on Winder). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
A better shape would need another place for a pin, or changes how the closed or folded handle looks from outside at arm's length: say so in the handoff, take the best one that doesn't.
