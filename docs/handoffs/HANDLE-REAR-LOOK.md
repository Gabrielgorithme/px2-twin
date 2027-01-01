# HANDLE-REAR-LOOK: today's handle kept, bow piece flows into it, hollow closed; waiting for Gabriel's answer

## Result (session 3, 2027-01-01)
Status: continue. No CAD file, no twin file touched.
- **Shown to Gabriel (through the coordinator):** three shapes A, B, C (dropped), a hybrid (dropped: "too much material at the rear"), then **`keep`**: today's handle with two changes only. **No answer to `keep` yet.** Picture: `docs/cards/HANDLE-REAR-LOOK_new.png`. STEPs: `C:/PX2work/scratch/handle_rear/shapes/new/`.
- **Bow piece in `keep`:** its outer ends take the handle side's own end outline, 23.45 half-width (today 20.3); the underside goes on at the handle's slope (0.2 per mm). The slab end 4.7 below the handle is gone. Top corner set in up to about 1.2, because the riser is there. The slot's low bevel, filed until now, is square.
- **Grip halves in `keep`:** flat side (half-width 9.2) carried up to today's edge, seam 0.4 to 0.5. 665 mm3 per side, nothing outside today's side plane or behind today's outline. Edge at the lever broken 1.0.
- **Handle sides, all wood, seam line, grip curve: today's files.** Wood piece and soft strip left out.
- **Strength of `keep` is NOT solved.** A's bow piece passed (u 0.63 at most, one density), but its low edge reached lower, so that does not carry over.
- **Open, not explained:** A's grip halves gave 2973 MPa at one spot in the key's contact (-303.5, 6.0, -25.5), 180 or less elsewhere; today's halves gave u 0.71 there. Looks like a contact or mesh artefact, not proven. Check that spot first when `keep` is solved.
- **Mark 2** is on the bow piece (Gabriel); which corner is not confirmed. In `keep` the cutter check leaves nothing standing on that part.
- Audit first: `same_keep.json` (nothing else moved) and `fold_keep.json`.

## Numbers
| Quantity | Value | Limit / target | u | Label | Source file |
|---|---|---|---|---|---|
| Metal added per grip half, `keep` (hybrid) | 665 (1274) mm3 | as little as closes it | - | simulated, geometry | `docs/handles/rear/same_keep.json`, `same_hybrid.json` |
| Grip half outwards / rearwards past today | 0 / 0 mm | 0 | - | same | same |
| Fold, 47 positions: new overlap | none | none | - | simulated, exact meshes | `fold_keep.json`, `fold_now.json` |
| Filler to the plate above it, least | 0.34 mm | free | - | same | same |
| Halves to key, least (today) | 0.03 (0.05) mm | as today | - | same | same |
| Bow piece to riser, least (today) | 0.33 (0.60) mm | free | - | simulated, geometry | session output only |
| Bow piece, left by cutter r 1.0 and 2.0 | 0 mm3 | 0 | - | simulated, 0.2 voxels | `reach_keep.json` |
| Grip halves, left by cutter r 1.5 | 1.6 mm3 each | 0 | - | same | `reach_keep_HandleBone*.json` |
| Bow piece's outer ends, low, today's part | 56 MPa at most | 460 | 0.12 | simulated, one density, cocking not in | `docs/fe/handle_rear/work_map.json` |
| Shape A's bow piece, worst (folded, turned) | 289 MPa | 460 | 0.63 | simulated, one density, 400 N assumed | `docs/fe/handle_rear/fe.json` |
| Shape A's halves, knock, handle down | 2973 MPa at one spot | 460 | 6.46 | simulated, one density, not trusted | `docs/fe/handle_rear/halves_flow.json` |

## Decisions
- 01-01 Decided: geometry is today's STEP export placed with the 12-28 `places.json`, middle plate as trimmed in `run2/PLATE-TRIM-CAD`.
- 01-01 Gabriel: none of A, B, C; a hybrid; then not the hybrid either: today's version, bow piece flowing into the upper handle, gap at the lower junction filled, less material at the rear.
- 01-01 Decided: filler flat in the half's own side plane, rear edge parallel to the bow's face. Alternative, a rear edge curved forward (515 mm3), left a new step in front of the link.
- 01-01 Decided: the narrow pocket at the filler's foot is closed, no cutter of r 1.5 enters it.
- 01-01 Decided: bow piece's top corner keeps clear of the riser instead of flush with the handle, which touches the riser there.
- 01-01 Decided: wood piece and soft strip left out of `keep`, as the coordinator asked if they don't read as today's handle. Strip, hand estimate, stiffness assumed: a soft lip squeezed 0.25 costs about 1 N at the hand at 25 MPa, 6 to 10 N at 120 MPa.
- 01-01 Open: the wood's small jag at the junction is today's, kept; asked whether to smooth it (about 2 mm of wood edge).

## Next steps
1. Read Gabriel's answer to `keep` (spec section "His answers to the shapes", or the coordinator).
2. If yes, solve `keep`: `docs/fe/handle_rear/solve.py` and `halves.py` with `REAR_SHAPE=keep` (they read `scratch/rear/keep/*.step`). First run `bow_folded_turn`, `bow_folded_back`, `bow_seat`, then the rest, and `halves.py downK_left_5 foldedK_left_5 --spot`. Two densities where u is 0.6 or more (`--fine`). Add cocking (by hand 0.40 x the knock stress against 338 MPa). `foldedK_left_5` failed to mesh for A: a flat element near (-252.1, 9.2, -31.8), at the lever's broken edge.
3. Known warnings of A's bow solves: reactions off the load by 4.3 % and 8.9 % in the two folded cases (limit 2 %). Compare with HANDLE-LOOK's own solves before using them.
4. Pinch check of the hand at the closed hollow; other edges a hand touches; pictures handle down and folded.
5. `docs/handles/rear/CAD.md` (sizes per feature, corrections of existing sketches), manifest entry `data/fe_fields/manifest.d/HANDLE-REAR-LOOK.json`, then `ready`.

Build: `PYTHONPATH=scratch/ocp python -W ignore docs/handles/rear/shapes.py keep halves|bow`, then without it `bash scratch/rear/mpar.sh keep HandleBoneLeft HandleBoneRight HandleBowPiece`, `python docs/handles/rear/fold.py keep`, `reach.py keep 1.0 2.0` (`PART=HandleBoneLeft` for another part), `same.py keep`, `card_keep.py`. New worktree: copy `scratch/rear` and `scratch/ocp` from this one (`C:/PX2work/wt2/w1/scratch`), or the older set in `C:/PX2work/scratch/handle_rear/session2`.

## Open for Gabriel
Is this it? And should the small jag in the wood at the junction be smoothed, or left? Picture: `docs/cards/HANDLE-REAR-LOOK_new.png`.
