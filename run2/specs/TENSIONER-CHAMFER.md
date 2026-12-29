# TENSIONER-CHAMFER: give the tensioner Gabriel's chamfers back, without losing the dry fire

## Why
Gabriel 12-28, on the pictures of the whole bow: **"I see in those cad pics the tensioner doesn't have any chamfers anymore, it looks really bad, have a look taken at how I designed it and add the chamfers back in"**.
DRYFIRE-PARTS-CAD (12-25) took his `Chamfer1`, `Fillet_RearCornerEdge` and `Fillet25` out while making the arms thicker, because the end of the 1 x 45 edge at the arm's root made a small step whose stress kept climbing (`docs/dryfire/parts/README.md` line 151: 422 MPa and rising, against 270 without). Only an edge on the underside stayed. The strength problem was the place where the chamfer ENDS, not the chamfer.

## Look at his design first
- Comparison: `C:/PX2work/scratch/tensioner_look/tens_cmp.png` (columns: his part of 30 November, 7 December, today; the third is seen mirrored). Shapes: `data/cad_exports/2026-11-30_v1/meshes/Tensioner__Default.stl`, `2026-12-07_p2/meshes/`, `2026-12-05_CAD-SYNC_raw/Tensioner_*.step`; his own file with its feature tree is in the oldest backups in `C:/Users/gabri/OneDrive/PX2/_backups` (extract to scratch, open a copy read-only).
- What he had: one clear, wide edge running round both arms on BOTH faces, following the outline without a break; rounded edges on the clamp block; arms that flow into the middle. Write down his real sizes from his features, do not guess them from the mesh.

## Shape
- The chamfer back on both faces, all round the arms, as wide as his in proportion to the thicker arm (a 0.3 edge break is not an answer). Where it reaches the root it does not stop: it runs on round the outline or fades out over a length, so there is no step. The block's rounded edges and the middle's edges get the same care, so the part reads as one design. Both knob holes chamfered above and below (the right one's top edge has none today).
- Same outside sizes as approved: 14.0 mm tall (15 mm stock), knob seat, 2.5 mm to the safety button. No sharp inside corner; his cutters and chamfer mill; no added set-up, or say why it is worth one.
- Do the shape in Python/STEP first, two or three variants of the edge, and solve on Winder before any CAD.

- **Gabriel 12-28, his words:** "Keep as much of the chamfer as possible especially out wide where it stretches out from the body because it's most visible, where it can't be kept find a way to keep it pretty". So the outer ends of both arms carry the full, wide chamfer, top face first. Only near the root, where the stress is, may it get narrower or give way, and there the end is designed: a long smooth fade, or the edge flowing into a round. Never a stop, a step or a bare square edge.

## Strength
Dry fire 5050 N at the knob's place in his CAD, cable's real pull (9 N up) and at the slot's front end; 5350 N once; shot for fatigue. Every spot u 0.85 or less: the pocket corner is at 0.82 and the slot edge 0.79 today, so chamfers there cost margin. If a spot goes over, buy it back with geometry (rounder pocket corner, chamfer narrower only at that spot with a smooth change, a little metal inside the 15 mm stock), not by dropping the chamfer. Two mesh densities on the governing spots, `drawn_sub.py`'s way.

## Also, a list only, no edits
The same look over every other part the run has reshaped since 1 December (his oldest export against today): name each visible chamfer or round of his that went away, with a small picture. He should not have to find them one by one.

## Done when
One shape as STEP that passes, one strength table old against new, a picture (his 7 December part, today, new; same light and angle), the list, and the edit script for TENSIONER-CHAMFER-CAD, tried once on Winder's SolidWorks on a copy if it is free.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full
