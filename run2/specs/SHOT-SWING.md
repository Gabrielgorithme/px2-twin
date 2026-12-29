# SHOT-SWING: how high does the string's second swing go in normal shots, and is the cam's post fine for years of them

## Why
CAD-RESYNC-BOW found that after a normal shot the string swings back once more, and with a 158 gr bolt that swing reaches 1023 N at the cam's string post (873 before the tips got lighter). It is the highest of 13 bolt weights in a chaotic motion (579 to 1023 N between 150 and 158 gr; 648 at 190 gr). Fatigue is about every shot, not the worst one ever. At 1023 N the post's margin is about 1.35 against the cam's 1.3, his limit. The cams are cut after this.

## Inputs to use, not re-derive
- `docs/handoffs/STRING-SWING.md` and `docs/dryfire/swing/README.md`: the same way (30 sets of inputs, read as a crowd), its spread of inputs, its scripts
- `docs/handoffs/CAD-RESYNC-BOW.md`, `docs/cad/CAD-RESYNC-BOW/shot.json`: today's tips; `px2_twin/effort/rows.json` row `cam_post_neck_fatigue`; the lock's rule 28 and the limit for fatigue (25 000 cycles, 5 000 shots)
- Gabriel's bolts are not made yet: 190 gr with vanes is the design, 250 and about 400 beside it

## Steps
1. Crowds of about 30 at 190 gr (his bolt, first), then 154 to 158, 250 and 400 gr, each run long enough for every swing that matters (past 35 ms). Largest string load per swing, per side: median, nine in ten, highest.
2. The post's fatigue on the real mix: cycles counted from the crowd (Miner or simpler: nine-in-ten load for all shots), margin against 1.3; the highest single load against yield. Per bolt weight. What bolt weight, if any, would he have to stay above, and is it one he would ever make?
3. In the same runs with no bolt (dry fire), read limb end and axle on every swing, not only the first: the auditor saw up to 3963 N at the limb end against 3920 judged, one run of seven. Give the crowd's nine-in-ten and highest, and what it does to the parts judged at 3920 and 4750: their u at the new load by scaling, no new solve unless one passes 0.85.
4. If the post falls under 1.3 on the crowd's load: name the cheapest shape cure (his cams stay cut by his T-cutter), as a proposal with its number.

## Files
- `docs/dryfire/swing/shot/` (scripts, json, one page), handoff. Rows in `px2_twin/effort/` only where the load they name changes, with the tests' pins shown old against new. No CAD.

## Done when
The post is judged on a crowd's load for each bolt weight, limb end and axle have their loads over all swings, all labelled simulated.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
A limit of his would have to move.
