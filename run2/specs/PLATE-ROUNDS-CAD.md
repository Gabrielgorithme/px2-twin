# PLATE-ROUNDS-CAD: the right carriage plate gets its two rounds, so its weakest corner drops from 98 % to 85 % of its fatigue limit

## Why
Gabriel's standing rule (12-19, said again 12-21: "we should do geometric improvement to part strength whenever it's possible, not much harder to machine and buys some margin"). PLATE-CORNER-FILLET found the shape: lane-to-head corner u 0.951 -> 0.845, screw counterbore floor u 0.984 -> 0.802.

## Inputs to use, not re-derive
- `docs/handoffs/PLATE-CORNER-FILLET.md` ("For the CAD worker", "Next steps"), `docs/fe/plate_corner_fillet/room2d.json` (liner outline `trim.r1.2`), `solve.py` (cached), and its audit's notes.

## Lock lines
`run2/lock/4_carriage.md`; `run2/lock/6_solidworks.md`; DESIGN_LOCK "Design target and limits".

## Files
- Read: above
- Change: `PlateSliderV3_M.SLDPRT` (two rounds) and the inner right liner's pocket edge, always released together (the round overlaps the uncut liner by 0.28 mm folded), `docs/mfg/` machining notes, the M2.5 screw's part or library choice only if step 2 needs it, `docs/cad/PLATE-ROUNDS-CAD/`, `docs/cards/PLATE-ROUNDS-CAD_done.png`, `docs/handoffs/PLATE-ROUNDS-CAD.md`
- Must not change: the left plate, MidPlateV2, any other file; `cad_sync` accepts

## Numeric rules
- Ledger #23, design target: u <= 0.85; #24, real limit: fatigue 338 MPa, yield 460 MPa
- Ledger #19, guideline: 0.2 mm between moving outlines

## Steps
1. On copies: R1.2 on the three lane-to-head edges, 0.35 mm round on the counterbore floor, the liner's edge cut back. Fully defined, no rebuild error.
2. Screw seat: the study's way asks Gabriel to file 0.2 mm off the screw head and leaves 270 MPa under it against 250 (an allowable taken from TRIG-FIX; yield is 460). First look for a way with no filing: a slightly wider recess where the wall to the window allows it, a relief groove, or a stock screw with a smaller head. Compare a round of about 0.30 mm too (keeps a 4.2 mm flat). Judge the 250 by its source (ledger #9, a guideline). Lowering the screw torque is no way out: the joint closes with 1.03 margin.
   Tool: 0.75 mm is the smallest corner radius on his flat end mills (Gabriel 12-21), too big for this 4.8 mm recess. Name the tool that cuts the floor round (a small ball end mill he has or a cheap stock one) and write it in MACHINING_NOTES. Output: the choice, its numbers, the tool.
3. Stow sweep and cocking travel in SolidWorks with the liner in. Output: smallest gaps.
4. Solve the final pair together on the real export (never done: the study's recess rows used 1.25 at the lane, and the lane has 0.7 % mesh scatter at u 0.845). Output: u at both corners on the final shape.
5. Apply to his CAD: note the backup path and hashes, edit, save, reopen, read back.
6. One picture for him, old against new, in the builder prompt's quick style.

## Done when
Both corners at u 0.85 or under on the saved shape, nothing touches folded or cocking, only the intended files changed.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 10 min.
- Memory class: heavy
- needs_sw: edit (saves his CAD; this PC only, the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- PLATE-CORNER-FILLET: the audited shape.

## Out of scope; stop and park if
An interference, or no shape at u 0.85 without weakening something else: restore the backup and park with the numbers.
