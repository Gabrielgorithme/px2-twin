# HANDLE-LOOK: the folding handle's bow piece gets soft edges like Gabriel's own parts

## Why
Gabriel, 12-28 at bedtime, with a picture (`C:/PX2work/scratch/handle_look/gabriel_2026-12-28.jpg`, two red circles on the block's square ends beside the riser's arms): "the top block on the folding handle, the part with 3 big bolts where the old secondary handle used to be, has square sharp edges. Thats not pretty and looks off, against my design philosophy. I'm going to sleep, take care of things". It is `HandleBowPiece` (block screwed to the bow with three M6, the fold's links turn on it). The picture may show it before HANDLE-EASY-CAD's redraw: look at the saved shape first.

Then: **"Also the sharp inner corner there looks off too."** and, at 23:33: **"Sharp inner corner I mean the part in the middle near the middle bolt. Just add fillets and chamfers so it looks good basically, without adding any milling setups".** So the middle, not the ends (the coordinator first read it as the notch at the ends). In his picture (`zoom_middle.png` beside it) that is where the sloping middle arm grows out of the block, right at the middle bolt: a sharp straight inside corner across the arm's root, and the bolt's long opening cut through the slope with a bare rim. In `bow_piece.py` the slope now starts at the plate's top edge (`Sketch_Ears`, point s), so the corner may already look different: read the saved shape, then give the arm's root a round that runs into the R3 at the arm's feet, and the bolt opening's rim a small chamfer or round. The small notch at both ends of the top edge gets a round or goes too.

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-EASY-CAD.md`, `docs/cad/HANDLE-EASY-CAD/bow_piece.py` (the feature tree), its STEP exports; `docs/handoffs/HANDLE-EASY-MILL.md` and `docs/handles/fold/mill/PLAN.md` (three set-ups, no tilt; the cutters)
- His language of edges, measured, not guessed: chamfer widths and angles and round radii on the Tensioner (as he drew it, `docs/handoffs/TENSIONER-CHAMFER.md`), RearLimbHolder, front limb holder, riser, HandleMiddle right above the block. The neighbours in his picture have broad bevels that run into each other and corners that taper.
- `run2/lock/6_solidworks.md`: his edges are design; new parts get them too; added metal follows the part

## Steps
1. List every visible outside edge of the bow piece, with the bow assembled, handle down and folded. For each: what it touches or guides (bow face, pin bores, fold seat, links' room, M6 head seats).
2. **Just fillets and chamfers, not a new shape** (his words above). Same block, same outline; his kind of chamfer on the long edges and the ends, rounds in the inside corners, sizes that match his parts next to it. One good version, no variants.
3. Cutting: **no added set-up, his condition**: still three, no tilt, cutters he has or that are already on the tools list. A chamfer pass in an existing set-up is fine.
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
- Size: 2 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: light

## Out of scope; stop and park if
Any change of the mechanism, or a look that needs a fourth set-up (then give the best one that doesn't).
