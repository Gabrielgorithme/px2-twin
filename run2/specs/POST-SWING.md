# POST-SWING: how hard the limbs really push the limb posts in a dry fire, on every swing

## Why
SHOT-SWING (12-29) found the limb end's dry-fire load is higher on the second swing: 4080 N in nine runs of ten, 4353 highest, against 3920 judged before. It scaled the limb posts by the same 4 % (upper post u 0.77 -> 0.80, 0.86 in the highest run) but did not read the push on the posts itself. The posts' dry case, 1540 N, already comes from a second swing (`limb_root_solve.py`, 12.27 ms). If the push grew 10 % instead of 4, the upper post would sit at the 0.85 target. The posts are cut after this.

## Inputs to use, not re-derive
- `docs/dryfire/swing/shot/` (the 30 dry-fire sets, `load.json`, its scripts), `docs/handoffs/SHOT-SWING.md`
- `limb_root_solve.py` and `limb_root.json` of CAD-RESYNC-BOW: post push, cushion, rear holder, force along the limb, per swing
- Post solves and their two meshes: `docs/handoffs/CAD-RESYNC-BOW.md`

## Steps
1. For the 30 sets, the push on the posts, the cushion, the rear holder and along the limb at every swing's peak, at the hardest cushion. Median, nine in ten, highest.
2. The u of upper and lower post, front holder, rear holder and riser at the nine-in-ten and the highest load, scaled where the split between push and along-the-limb stays the same; solve again (Winder, two meshes) only if it does not, or if a u passes 0.85.
3. If a u at the nine-in-ten load passes 0.85: the cheapest shape cure with its number, as a proposal. Under 1.0 it is not a failure: the target is 0.85, the limit is yield.

## Files
- `docs/dryfire/swing/posts/` (script, json, half a page), handoff; rows in `px2_twin/effort/` only where their load changes, pins shown old against new. No CAD.

## Done when
Each part held by the limb root has its dry-fire u on a load read swing by swing, labelled simulated.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: quick

## Out of scope; stop and park if
A limit of Gabriel's would have to move.
