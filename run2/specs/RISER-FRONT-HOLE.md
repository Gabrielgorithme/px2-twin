# RISER-FRONT-HOLE: the riser's front-most screw hole is too shallow

## Why
Found while planning the milling (12-27, `C:/PX2work/scratch/mill_all/frame/PLAN.md`, `chk.py`, `tip.py`), recomputed by the coordinator on the 25 December export: the front-most M4 hole on each riser's limb edge is 2.5 mm deep, its neighbour 6.0. The M4 x 8 through the front limb holder needs about 5.5, so it bottoms out before it clamps. An M4 x 6 needs about 3.5 and would bottom out too. Past about 4.5 mm the hole runs between two limb pockets with about 0.85 mm of metal on each side.

## Inputs to use, not re-derive
- `C:/PX2work/scratch/mill_all/frame/` (read only); the holder tasks' method: `docs/handoffs/HOLDER-THREAD.md`, `HOLDER-PINHOLE.md`; loads `px2_twin/effort/rows.json` and the front holder's rows

## Lock lines
`run2/lock/6_solidworks.md`: correct the feature that makes the hole, named round dimensions, copies first, backup. Strength by geometry first, done without asking; the riser's outside look stays.

## Files
- Change: `RiserLeft`, `RiserRight` in his CAD (hole depth, or its place if that is better); `docs/procurement/shopping_list.csv`, `screws_from_kits.csv` if a screw changes; a change record in `data/cad_snapshots/` with its line in `classification.json`
- Check, change only if missing: the 0.5 mm chamfer of the cable mount's knob holes (`Tensioner`): said to be on one side only
- Must not change: every other file of his (hashes before and after); the riser's outside shape

## Steps
1. CAD read-back: real depth, thread, holder thickness, screw, both sides. If the report is wrong, say so and close.
2. What the front limb holder's two screws carry (shot and dry fire), and what one alone gives.
3. The fix that holds best and is simple to drill: depth with a proper drill point, screw length, thread engagement, the thin walls beside it. Solve on Winder if u could pass 0.6. Drill point and tap run-out must stay out of the limb pockets.
4. Apply to the CAD, both sides; fit check of the screw in the assembly.

## Done when
Both screws of each front holder clamp with 0.5 mm or more of free depth, u 0.85 or less, 0 rebuild errors.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
The outside look would have to change.

## With the other changes (12-27, `C:/PX2work/scratch/ahead/TOGETHER/AHEAD.md`)
- One arm of the cable mount has the chamfer at both ends of its knob hole, the other only below: make the unsolved arm equal to the one KNOB-EDGE solved, not the reverse.

## From RISER-FLAT (12-27, `docs/handoffs/RISER-FLAT.md`; check it)
- Needed: with the front-most screw not clamping, its neighbour carries up to 2940 N at the hardest cushion, over the 2690 N of low-end tightening (hand calculation on simulated loads). Drilled M4, not nut pockets.
- Depth: 6.0 like its neighbour if RETAINER-FLAT's flat edge on the limb post is in (1.3 mm of metal under it); without it 4.5 of thread and the 3.3 core on to 6.0 (0.85 mm skins beside the core).
- If FEWER-SCREWS says yes to one screw in the middle, that replaces this hole: do only one of the two.
- He drills these on his drill press: its guide block and stop notes go to his bench sheet.
