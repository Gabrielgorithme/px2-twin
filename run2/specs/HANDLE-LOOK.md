# HANDLE-LOOK: the folding handle's bow piece gets soft edges like Gabriel's own parts

## Why
Gabriel, 12-28 at bedtime, with a picture (`C:/PX2work/scratch/handle_look/gabriel_2026-12-28.jpg`, two red circles on the block's square ends beside the riser's arms): "the top block on the folding handle, the part with 3 big bolts where the old secondary handle used to be, has square sharp edges. Thats not pretty and looks off, against my design philosophy. I'm going to sleep, take care of things". It is `HandleBowPiece` (block screwed to the bow with three M6, the fold's links turn on it). The picture may show it before HANDLE-EASY-CAD's redraw: look at the saved shape first.

Then: **"Also the sharp inner corner there looks off too."** Read from his picture (zoom: `zoom.png` beside it): at both ends of the block's top edge, a small notch with a sharp inside corner where the block makes room for the riser's arm. In the new shape that notch goes: the end's bevel or taper gives the room by itself, as one clean line, or a round that follows the arm. No step, no sharp inside corner anywhere a person can see. If the redrawn part has no such notch, say so and look for the inner corner he can mean.

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-EASY-CAD.md`, `docs/cad/HANDLE-EASY-CAD/bow_piece.py` (the feature tree), its STEP exports; `docs/handoffs/HANDLE-EASY-MILL.md` and `docs/handles/fold/mill/PLAN.md` (three set-ups, no tilt; the cutters)
- His language of edges, measured, not guessed: chamfer widths and angles and round radii on the Tensioner (as he drew it, `docs/handoffs/TENSIONER-CHAMFER.md`), RearLimbHolder, front limb holder, riser, HandleMiddle right above the block. The neighbours in his picture have broad bevels that run into each other and corners that taper.
- `run2/lock/6_solidworks.md`: his edges are design; new parts get them too; added metal follows the part

## Steps
1. List every visible outside edge of the bow piece, with the bow assembled, handle down and folded. For each: what it touches or guides (bow face, pin bores, fold seat, links' room, M6 head seats).
2. Shape the block as one design: its ends taper and bevel so that the outline continues the body above and the riser's arms beside it, the upper and lower long edges get his kind of chamfer, the ears' ends stay round. Two or three variants, then pick the one that looks most like his own parts; say why in one line. No square end left.
3. Cutting: still three set-ups, no tilt, cutters he has or that are already on the tools list. A chamfer pass in an existing set-up is fine.
4. Hold: worst cases of the block again (knocked back folded, 35 degrees, cocking 25 000 times): u 0.85 or less. Full seat under the three screw heads, face on the bow at least as large as the screws need.
5. Room: 47 fold positions, riser, limbs, cables, strings, hand.
6. **The other parts of the folding handle** (halves, links, key, lever, cheeks, middle): same look at every visible edge. Give soft edges to those left square where it adds no set-up; list the ones that must stay sharp and why. Don't touch the grip shape he picked ("A with wood on top"), the knurl, or his own old parts.
7. Result for the CAD: sizes per feature, corrected in the existing sketches and features of the tree (named dimensions), STEP per changed part.
8. One picture for him, old against new, handle down and folded, seen from behind like his, no codes, each part named with what it is in brackets.

## Files
- Change: `docs/handles/look/`, `docs/fe/handle_look/`, `docs/handoffs/`
- Must not change: any CAD file, NutV2

## Done when
No visible square edge and no sharp inside corner is left on the bow piece, u 0.85 or less, three set-ups, fold free, picture made.

## Size and budget
- Size: 3 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: light

## Out of scope; stop and park if
Any change of the mechanism, or a look that needs a fourth set-up (then give the best one that doesn't).
