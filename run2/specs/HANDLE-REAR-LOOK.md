# HANDLE-REAR-LOOK: the rear of the folding handle reshaped as one piece of design, shapes for Gabriel to choose from

## Why
Gabriel, 1 January 2027, after the middle plate was trimmed, with a picture of his CAD (`C:/PX2work/scratch/handle_rear/gabriel_2027-01-01.png`):
"It still doesn't look right, I think it left an empty space and HandleBone should thicken to fill it. Also Bowpiece looks really out of place coming awkwardly out at a spot where the extra material doesn't seem to add strenght, this part of the crossbow definitely needs an aesthetic makover to make things look need and harmonious instead of mangled".
So: looks are the goal, the whole area at once, no further patch. He sees shapes in 3D and chooses before anything goes into his CAD.

## His marks on four pictures (1 January, about 11:00; they come first)
"Here in red the parts that look wrong and orange parts that don't look machinable. Final design needs to be slick, continuous, etc. You see what I mean". Pictures in `C:/PX2work/scratch/handle_rear/`, the reading beside them is the coordinator's: find each spot in the CAD read and name the part yourself.
- `mark1_bowpiece_end_red.png`: the lower outer end of the bow piece, a faceted block standing in front of the handle side and the middle, with the hollow between it, the middle and the grip half.
- `mark2_not_machinable_orange.png`, **on the bow piece (Gabriel, asked)**, most likely the square nose under it (`scratch/mark2_bow.png`; not confirmed): a plate's square, sharp corner beside a rounded pocket end, over a narrow slot. He doubts his 3-axis mill can cut it. Say which part it is and whether the cutters reach it; redraw it so they do, whatever the answer.
- `mark3_jagged_seam_red.png`: where the handle side's lower curve, the grip half's top and the wood meet: a saw-tooth of wood and metal, no common line. One clean line there, wood included.
- `mark4_from_behind_red.png`: from behind and above: the gap and step between the riser, the handle side's wood and the bow piece's front edge; and the faceted lower corner of the bow piece.

"Slick, continuous" is the test for every shape shown to him: neighbouring parts share one surface or one line, no leftover steps, hollows or facets. The wood's edge at these seams may change for it, the grip in the hand may not.

## His ideas for the redesign (1 January, about 11:30)
"As part of the handle redesign I'm thinking maybe a thin TPU layer where the red circle is to make it a smooth, sealed transition and give it that "hmph" when it locks in if you know what I mean, and where the blue circle is, a wooden piece so it doesn't look empty. Also this sharp edge in the second pic will absolutely need to be broken or it's going to be a finger killer".
Pictures in `C:/PX2work/scratch/handle_rear/`; the reading beside them is the coordinator's, name the parts from the CAD.
- **Thin TPU layer** (`idea5_tpu_red_wood_blue.png`, red): along the curved seam where the folding grip (wood and metal) closes against the fixed handle sides. A soft closing like a good car door. Printed part, replaceable, held by its shape (a groove or a lip) and not by glue alone. Show it in at least one shape, as an option that can be left out.
  The metal stays the stop: TPU takes no load, and its squeeze must still let the key lock fully. Give the squeeze in mm, the extra closing force at the hand (TPU stiffness assumed, say the value) beside what the key's lock can pull, and what happens if it takes a set. The lock's fit was hard won (HANDLE-KEY-SEAT, HANDLE-LIP-CAD): if the layer moves the closed position, the idea changes, not the lock.
- **A wooden piece on the empty flat** (same picture, blue): the bare metal field ahead of the grip's wood, above the knurled lever and beside the big pivot. An inlay or a cheek in the same wood, its edges on the lines around it; grain and thickness like the other wood parts. Say how it is held and that it clears lever, pivot, fingers and the fold.
- **The sharp edge, a must in every shape** (`mark6_sharp_edge_blue.png`): the long outer edge beside the knurled lever, running down to the grip's front, where a finger goes. At least his 1.0 soft edge or a round of R1 to R2, all the way with no gap. Look for every other edge a hand touches while holding, folding or locking, and break those too.

## What is there (coordinator, mesh set `px2_2027-01-01`, simulated geometry; read again)
- **The empty space:** `HandleBoneLeft`/`Right` reach z 0 only as an inner lip, |y| under about 8. Outside it their top is at z -9.4 to -12.3 for x -318 to -294. The old middle plate (|y| 7.5 to 10.5) hid that step; trimmed, it is open up to the lower curve of `HandleLeft`/`Right` (z -3 at x -294, 0.6 at -302, 3.8 at -310; |y| 10.5 to 23.5).
- **The bow piece:** its plate is 40.6 wide and runs from z 26.6 down to -7.2, square to a face tilted about 23 degrees. Its two outer ends (|y| 10 to 20) come out below and behind `HandleLeft`/`Right` (their rear face ends at x -313.8, z 4) as blocks with no line shared with any neighbour: not the handle sides' curve, not the riser clamp, not the links.
- A coloured look at it from four sides: `C:/PX2work/scratch/handle_rear/rear_look.png` (red bow piece, blue bones, purple links, orange handle sides, green middle, pink key). `rear_gap.py` beside it lists the heights.
- The trimmed plate: `docs/cad/PLATE-TRIM-CAD/SliderBody_MidPlate2.step` on branch `run2/PLATE-TRIM-CAD` (`git show`), if not merged yet.

## His answers to the shapes (1 January; the newest wins over the steps below)
- 11:40, to three shapes: "In the current version the lower handle flows into the upper handle, in A the bow piece flows into the upper handle but upper handle doesn't flow with the lower handle, need a hybrid".
- **11:55, to the hybrid: "It still doesn't look right, just take the current version and make the bow piece flow in with upper handle and fill the gap at the lower handle junction".** So: start from today's shape and change only these two places. The bow piece's outer ends carry on from today's handle side; the grip halves fill the gap by carrying on today's surfaces up to today's seam. No swell, no new line; wood, seam and grip curve stay as they are. Edge broken; soft strip hidden in the seam; the wood piece only if it follows today's lines.
- **And then: "They added too much material at the rear".** Fill only the gap itself; the rear of the lower handle keeps today's slim outline, nothing fuller than today behind it.
- Show: today and new only, same view as his marked pictures, and one from behind. No long solve before he likes it.

- **12:06, to today's handle with the two changes (`HANDLE-REAR-LOOK_new.png`): "Yes smooth it and add the tpu layer".** The shape is chosen. Left: the jag in the wood smoothed (about 2 mm), the TPU layer in the seam (held, replaceable, lock closes fully, the knock goes through metal), strength, reach, CAD sizes. The wood piece on the flat stays out.
- **12:22, to the picture with the strip: "TPU layer of the handle should go all around to fill the visible gap".** The strip runs round the whole seam, flush, no dark gap. Sides and rear done; in front one clean band, no steps (coordinator).

## Inputs to use, not re-derive
- Loads, holds and limits of the bow piece and the grip halves: `docs/fe/handle_look/solve.py` and `fe.json`, `docs/handoffs/HANDLE-LOOK.md`, `docs/handoffs/HANDLE-LIP-CAD.md` (halves u 0.71, key 0.75 in the knock: little spare there).
- Fold: `docs/handles/look/fold.py` (47 positions, exact meshes). Reach of the cutters and set-ups: `docs/handles/look/reach.py`. His edges: `docs/handles/look/his_edges.json`, `run2/lock/6_solidworks.md` (lines of 12-27 and 12-28). Saved shape: `docs/cad/HANDLE-LOOK-CAD/CHANGE_LOG.md`.

## Steps
1. **What does each bit of the bow piece carry?** From the saved solves: stress map per region, above all the outer ends below the M6 heads and the plate's low edge, in every case (knock down / folded / backwards, sideways, cocking). Say in two lines which metal works and which is idle. He suspects the outer ends are idle: confirm or show him wrong with the number. What must stay: pin places, seat of the short link, slot, bow face angle, three M6 with a full seat (one may move if the riser's existing holes allow it: they normally do not).
2. **The bones fill the space:** thicker outside the lip, up to the handle sides' own lower curve, with one even seam line (0.3 to 0.5) along it, and a surface that carries on from `HandleLeft`/`Right` instead of a step. Free in all 47 fold positions, room for key, lever and links kept, the knurl, the wood and the grip he chose untouched. The slots of the key get no deeper reach than his cutters have.
3. **The bow piece as part of the handle:** the outline of its outer ends follows the neighbours (the handle sides' rear face and lower curve, the clamp above, the links beside), idle metal gone, faces flush or with one even set-back, edges that run on from one part into the next. Look at the whole rear from his view, from straight behind, from the side and folded, and say which lines meet and which do not. If `HandleLeft`/`Right`, the links or the middle need a small change for the lines to meet, draw it too and name it.
4. **Two or three shapes that really differ in character,** not in millimetres. First quick solids only: send them to COORDINATOR (STEP per changed part, in frame B or with the transform, plus one picture from his view) as soon as you have looked at them yourself and would be proud of them. The coordinator shows him the 3D page. Do not start long solves before that message; carry on with the one you think best meanwhile.
5. **The best one checked:** u 0.85 or less in the cases above (two densities where u is 0.6 or more), fold free, set-ups not more than today (bow piece three, no tilt), every face reached, internal corners R1.1 or more, hand not pinched by a smaller gap. Weight is not an issue for him here, looks are.
6. One picture for him: today against the new one, from his view and from the side, handle down and folded, in the bow's own colours. No codes.
7. `docs/handles/rear/CAD.md`: sizes per feature for a later CAD task, as corrections of the existing sketches, not cuts on top.

## Files
- Change: `docs/handles/rear/`, `docs/fe/handle_rear/`, `docs/cards/`, `docs/handoffs/`, `data/fe_fields/manifest.d/`
- Must not change: any CAD file, NutV2, the twin

## Done when
The acceptance lines hold.

## Size and budget
- Size: 4 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: full.

## Depends on
Nothing merged; the trimmed plate is read from its branch.

## Out of scope; stop and park if
Any change of the fold's mechanism or pin places, the grip's shape in the hand, a new bought part; anything in his SolidWorks files (a CAD task follows his choice).
