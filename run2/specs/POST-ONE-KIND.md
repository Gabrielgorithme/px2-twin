# POST-ONE-KIND: can left and right limb posts be the same part?

## Why
Gabriel, 12-28 19:05, on POST-WAY-ROUND's result: "Does it have to not be interchangeable?" Today's design needs a left and a right post only because one pin hole is snug (loaded) and the other looser (so that a hand-reamed pair still goes on). The one number against equal holes, u 0.86 to 0.90 with the loaded pin in the loose hole, was solved on an earlier hole shape (4.3 deep, sharp floor), not the final one. One kind fewer to make and no wrong way to fit it is worth a solve.

## Inputs to use, not re-derive
- `docs/handoffs/POST-WAY-ROUND.md`, `docs/handoffs/RETAINER-FLAT.md`, `docs/retainer_flat/run_post.py`, `way_cases.py`, `docs/cad/POST-WAY-ROUND/fit.py`

## Lock lines
`run2/lock/2_build.md`, 12-28 17:24: posts in 6061; the hidden mark under 0.1 mm at the pin's end is accepted, that size, that spot only.

## Files
- Change: `docs/retainer_flat/`, `docs/cad/POST-ONE-KIND/`, `docs/handoffs/`
- Must not change: any CAD file, NutV2

## Steps
1. Symmetric post, both holes the same at s +-7.5, n +2.00, final shape (4.6 deep, R0.5 floor, pin 13.5 centred): worst dry fire 1540 N and the shot, loaded pin in holes of 5.03, 5.05 and 5.07. Where does it cross u 0.85, and does the mark at the pin's end grow beyond what he accepted? Two meshes where u is 0.6 or more. Dry fire is judged on yield, the shot on fatigue: don't judge one dry fire at 25 000 cycles.
2. The largest equal hole that passes against what he can hold: hole spacing in post and riser from his mill or a drill press, one set-up per pair, H7 reamer. Say the spacing error it allows, and whether a cheap way makes it safe: post and riser reamed through one simple jig, both holes 5H7 with a slightly smaller pin, a mark of 0.01 instead of 0.02 to 0.05.
3. Verdict: one kind of upper post and one of lower post, fitting either side, or the left and right pair of POST-WAY-ROUND. Interchangeable wins if it stays at 0.85 or less, the mark stays the accepted size, and the fit needs nothing he can't do. Could upper and lower be the same part too? One line why or why not.

## Done when
Yes or no with numbers, one table of final sizes for POSTS-SCREWS-CAD, one picture, plain words.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: light

## Out of scope; stop and park if
Outline, crown, M5; a new purchase over a few euros.
