# POST-WAY-ROUND: a limb post that only goes on the right way round

## Why
RETAINER-FLAT's left and right posts differ only by two pin holes 0.02 to 0.05 mm apart in size. Swapped, nothing shows it, and the loaded pin sits in the loose hole: u 0.86 to 0.90, one tension reading 0.95 on 264 (simulated on an earlier hole shape). Found by the work ahead for POSTS-SCREWS-CAD. A mark on the part can be missed; a post that won't go on can't. The coordinator's choice: move the looser hole and its pin from s -7.5 to -7.0 in posts and riser, if one solve shows it costs nothing.

## Inputs to use, not re-derive
- `C:/PX2work/scratch/ahead/POSTS-SCREWS-CAD/AHEAD.md`, "To decide" 1, `scripts/` (`LOOSE_S`), `solids/draw.py`
- `docs/handoffs/RETAINER-FLAT.md`, `docs/retainer_flat/run_post.py`, `post.py`, `walls.py` (the model and its loads)

## Lock lines
`run2/lock/2_build.md`, 12-28 17:24: posts in 6061, the hidden mark at the pin's end is accepted at that spot only.

## Files
- Change: `docs/retainer_flat/`, `docs/cad/POST-WAY-ROUND/`, `docs/handoffs/`
- Must not change: any CAD file, NutV2

## Steps
1. Post and riser with the loose hole at s -7.0: the worst dry fire (1540 N per limb) and the push the other way (about 520 N on that pin, by hand from RETAINER-FLAT's own files). The loaded hole must read the same as before; at the moved hole and the riser web beside it, two meshes only where u is 0.6 or more.
2. Fit: the right post still goes on with the tolerances of a hand-reamed pair (hole spacing within about 0.023), a wrong post does not, neither turned over nor on the other side nor on the other limb. Say every wrong way there is.
3. The pin's real free play: a R0.3 pin end meets the floor's R0.5 at 4.4 to 4.5 deep, so about 0.2 mm in total and none at the worst tolerances. Set hole depth and pin length so that some always stays, without eating the flank (0.79 today), and give one plain check for the bench: the post must lie flat by hand before its M5 goes in.
4. If -7.0 costs strength (u over 0.85 anywhere, or the loaded pin worse by more than 0.02), try -7.2 or a different second pin place; if nothing works, the posts keep their marks and the handoff says so.

## Done when
The handoff gives one table of final sizes for POSTS-SCREWS-CAD (holes, pins, riser), with numbers and one picture, no codes.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: light

## Out of scope; stop and park if
The posts' outline, crown and M5; any extra machining operation.
