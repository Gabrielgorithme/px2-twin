# MOUNT-TAKEUP: the cable mount holds a dry fire wherever its take-up is used

## Result (session 2, 2026-12-25)
Status: continue. **Nothing saved in his CAD.** The design has changed: the straight slot of session 1 fails, and a plain hole with sized knobs is proposed. Gabriel is being asked (by the coordinator).
- **Straight slot, knob right back and held: fails.** The arm's top face under the knob's foot reads 1031 MPa (elastic; yield 460), 1.5 mm3 over yield. Pocket, rear corner and slot edge are fine there (344, 340, 234).
- **It also slides in a normal shot** at the low end: grip 1040 N (5.2 kN, friction 0.10) against 1350 N.
- **Loose piece in the slot: dropped.** It stops the sliding, but the face under the foot still peaks at 620 MPa (coarse).
- **Proposal: a plain Ø10.1 hole at today's knob place; a larger knob takes up a longer cable.** Groove floor Ø15.0 to 17.4 = 0 to 2.8 mm of cable, 2.7 needed (computed). Drawn on a copy, 0 rebuild errors.
- **The cable's knob eye must be longer:** closed at 22, not 17, or it does not go over the largest knob.
- **The arm holds with the hole (coarse, arm's end alone, both knob sizes, clamp 6.5 to 13.8 kN):** at most 276 MPa, u 0.60. Pocket and rear corner with the hole are not solved yet.
- **Mesh still open on two edges.** Each reads over the target on the coarser mesh only, at single nodes: knob bore 488 then 257 (whole knob) with a finer knob; hole's top edge 276, but 414 where the arm was meshed coarser. `hole_small` on Winder settles both.

Check first: `docs/dryfire/parts/README.md` 9 and 10; `docs/strings/knob_size.json`; the string sheet is written for the hole and says it is a proposal.

## Numbers
5050 N of cable, 7075-T6, target 391 MPa (u 0.85), yield 460, elastic, unless said.
| Quantity | Value | Limit | u | Label | Source |
|---|---|---|---|---|---|
| Straight slot, rear end held, 9.2 kN / 0.35: face under the foot | 1031 MPa | 391 | 2.2 | simulated, one density | `takeup.json` rear_holds |
| Same: pocket / rear corner / slot edge | 344 / 340 / 234 MPa | 391 | 0.75 / 0.74 / 0.51 | simulated, one density | same |
| Loose piece, 5.2 kN / 0.10: face under the foot | 620 MPa (0.06 mm3 of elements over 391) | 391 | 1.35 | simulated, coarse, arm's end alone | same, `tips` |
| Grip of both faces, 5.2 kN: friction 0.10 / 0.15 / 0.35 | 1040 / 1560 / 3640 N | 2025 (1350 x 1.5) | - | by hand, friction assumed | README 9 |
| Slot's front end, 5.8 kN / 0.2: pocket (30 N down / real pull) | 391 / 370 MPa | 391 | 0.85 / 0.80 | simulated, two densities / scaled | session 1, `sub` |
| Same: slot edge / faces under the knob | 225 / 226 MPa | 391 | 0.49 | simulated, one density | `front` |
| Slot's front end, 10.9 kN / 0.35: face under the foot | 649 MPa | 391 | 1.41 | simulated, coarse, arm's end alone | `tips` tip_front_hi |
| Loose piece as high as the arm, 6.3 kN / 0.10: same face | 436 MPa | 391 | 0.95 | simulated, one density, arm's end alone | `tips` tip_flush_lo |
| **Plain hole, knob Ø17.4 floor**, 6.8 kN / 0.10: arm / knob bore / screw core | 240 / 358 / 504 MPa | 391 / 391 / 1080 | 0.52 / 0.78 / 0.47 | simulated, coarse, arm's end alone | `tips` tip_hole_big_lo_c |
| Same, 13.8 kN / 0.35 | 261 / 319 / 720 MPa | same | 0.57 / 0.69 / 0.67 | same | `tips` tip_hole_big_hi_c |
| **Plain hole, knob Ø15.0 floor (today's)**, 6.5 kN / 0.10: arm / knob bore / screw core | 276 / **488** / 504 MPa | 391 / 391 / 1080 | 0.60 / **1.06** / 0.47 | simulated, coarse, arm's end alone | `tips` tip_hole_lo_c |
| Same, 13.1 kN / 0.35 | 250 / 349 / 700 MPa | same | 0.54 / 0.76 / 0.65 | same | `tips` tip_hole_hi_c |
| Same as 6.5 kN / 0.10, knob finer, arm coarser: arm (hole's top edge) / knob, anywhere | 414 / 257 MPa | 391 | 0.90 / 0.56 | same | `tips` tip_hole_lo_fine_c |
| Take-up, floor Ø15.0 / 15.8 / 16.6 / 17.4 | 0 / 0.89 / 1.82 / 2.79 mm | 2.7 needed | - | computed, cord radii assumed | `docs/strings/knob_size.json` |
| Pull per leg of the eye, smallest / largest knob (old Ø12 knob) | 0.548 / 0.590 (0.591) | 0.591 | - | computed | same |
| Slack of the eye over the largest rim | 2.5 mm | > 0 | - | computed | same |
| Worst misfit of a size: 0.5 mm long | -8 N, -0.5 J, strain -0.01 % | strain 0.77 % | - | simulated slopes | same |
| Room round the largest knob and eye, whole cycle | 13.1 mm (today's size 13.9) | - | - | simulated, 1 sample in 6 | `docs/cad/MOUNT-TAKEUP/room_knob.json` |
| Hole version: mass; hole centre X, Z | 81.6 g; 57.0, 38.55 (moved 0.009) | - | - | measured on a copy | `hole_edit.py` |

## Decisions
- 2026-12-25 Decided: straight slot alone dropped; why: it needs friction in a normal shot and marks the arm in a dry fire.
- 2026-12-25 Decided: loose piece dropped; why: 0.05 low it leaves 620 MPa under the foot; at exactly the arm's height still 436, u 0.95.
- 2026-12-25 Decided (proposal): hole at today's knob place, not centred on the middle size; why: every size with its own cable gives the same path, and the shortest good cable suits the smallest knob.
- 2026-12-25 Decided (proposal): he measures the bedded cables, then mills one pair of knobs to them, steps of 0.4 on the diameter, rounded to the long side; a second pair when they grow.
- 2026-12-25 Decided (proposal): knob eye closed at 22, serving 76 long; why: the legs open no more than on the old Ø12 knob.

## Limits of this
- That a larger knob does not load the arm more is reasoned (the pull goes through the knob's axis), not solved: `hole_big`.
- `rear_holds` was solved on Winder; its results were read in with the solved deck's own mesh, and the deck written again from this case equals it byte for byte.
- `CHANGE_LOG.md`, `old_new.png` and `apply.py` describe the straight slot: not to be applied.

## Next steps
`PYTHONPATH=.` from the worktree; Python as in CLAUDE.md. **Open question (with Gabriel, through the coordinator): are you okay for changing the slot to a plain hole and swapping the knob for a larger one when the cable is long, so that the knob cannot slide and the mount survives a dry fire?** Picture `docs/cards/MOUNT-TAKEUP_knobs.png`.
1. If yes: `python -m docs.dryfire.parts.takeup solve hole_big hole_small` on Winder (keys ba174c968a0619a4, 18813fd2e50ce555; about 100 000 nodes, 25 to 30 min each once started), then `sub hole_big` for the second density of pocket and rear corner. Read the hole's top edge and the knob's bore in both; those two spots need two densities at friction 0.10 as well.
2. If all spots are at u 0.85 or less: send the coordinator the numbers and wait for its go (the go of 12-25 is withdrawn). Rework `apply.py` (its `HERE` names w3, its `ZIP` the older zip) to call `hole_edit.py`'s `edit_hole`, with CableKnob's `Knob_R` and `Foot_R` as the size (configurations Ø15.0 to 17.4). Copy with the hole: `scratch/mt/hole`; its STEP: `docs/cad/MOUNT-TAKEUP/Tensioner_hole.step`. Backup: `PX2_backup_2026-12-25_MOUNT-TAKEUP_run2.zip`.
3. Before the assemblies: places of PX2, Load then Preload, before and after, `places.json`, limit 0.001 mm for all but the knobs and screws (0.01). Then the change log with `sketch_quality`, `edit_test`, `patch_audit`, a snapshot, the saved STEP against the solved one, `docs/cad/CLOSER-IN-SIM/latch_places.py --stamp`, `px2_twin.cad_stale.merge_problems` empty, and the `cad_sync` accepts for the coordinator.
4. Take "Proposed" out of `BUILD_STRINGS.md`. `docs/procurement/SHOPPING_LIST.md` still lists the old M6 knob screw.
5. If no: the slot needs another stop; start from README 9.
6. Both PCs restart 12-26 at 08:30: nothing open or solving after 08:10.
