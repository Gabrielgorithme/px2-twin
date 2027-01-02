# STOP-LIP-CAD: a small lip so that the rubber stop block can't slide out

STOP-98A-CAP (`docs/handoffs/STOP-98A-CAP.md`) found that mostly friction keeps `StopBlock98A` in its place: the steel bar is tilted 35 degrees to the lug's face. At friction 0.25 it holds about x1.22 of the 600 N shot, at 0.20 about x0.26 as it slides out (auditor's solves); the real limit is x1.25 (row 15). A lip of 0.68 x 1.2 mm over the flat's inner end brings x1.25 back even at 0.15.

## Part 1: show him (do this, then stop with needs_human)
1. Read the block, the bar, the spring spacer A, the sear and the Tensioner as saved in the CAD (read-only; the exports of 2027-01-01 if unchanged). Draw the lip on a STEP copy: part sketch corners (6.20, 2.99), (6.755, 3.383), (6.061, 4.362), (5.506, 3.968), full length. Check it prints (0.4 nozzle, wall, direction), that the block still goes in by hand over the bar, and that it clears the sear through the whole cycle and the Tensioner (both the saved bar and `docs/tens_topo/result/Tensioner_final.step` of branch run2/TENS-TOPO if it is there).
2. Solve block with lip at friction 0.3, 0.25, 0.20 and 0.15, 600 N and 408 N, at the 65 MPa line: the table of STOP-98A-CAP jumped from 0.3 to 0.15 and did not show the cliff. With and without the lip.
3. One picture for him: the block in its place on the bow (near parts cut away or see-through), old beside new, the lip marked. Simple words: "rubber block", "small lip", "can't slide out".
4. needs_human, at most 40 words, options "Yes, put it in (Recommended)" and "No, leave it".

## Part 2: only after his yes
Backup, then the lip in `StopBlock98A` by a worker through SolidWorks, his 0.2 mm rounds kept, rebuild clean, read back, clearance measured in the assembly. The twin is brought up to date by CAD-RESYNC-BAR, not here.

## Also, whatever he answers
- Bench sheet section 5, item 7 or 9: a quick friction check of the printed 98A on the HSS flat and on the lug's 7075 face, clean and dry (the tilt at which a loaded coupon slides). No block without the lip under friction 0.3 (about 17 degrees).
- Row 16 and the two `sear_stop_block_strain` rows: values unchanged. Say beside the 0.40 cap that no source was found for a printed 98A, that makers allow 5 to 25 % for similar rubbers, and that bench items 7 and 7b settle it.

## Don't
Change any limit. Touch NutV2. Any other edit in his CAD.
