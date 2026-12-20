# SEAR-BACKER change log: hardened-steel backer bar and its re-cut slot (2026-12-20)

Approval: Gabriel 12-20 ~09:05, "Steel bar + new slot (Recommended)", and 12-20 ~10:40, "Shorten both, centred
(Recommended)" (`run2/lock/7_order_and_later.md`), with his 12-20 ~11:00 answer to this task's leg card, "Centre it,
0.175 each side (Recommended)".
Record: `data/cad_snapshots/2026-12-20_SEAR-BACKER.json` (measured in CAD, read back from disk after the save).
Frame B, mm. Plate sketch to B: x_B = sy - 235.8867, z_B = -sx (STOPS-CAD / SEAR-CAD transform for this plate).
Bar and block sketch frame: origin at the sear pivot B(-195.433, 9.590), rotated 130.0 deg (fitted on the 8 corners of
the old bar against SEAR-MARGIN's read, max error 0.0005 mm).

## Backup and inventory
- `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-BACKER_before_2026-12-20.zip`, sha256
  `bb057fe7a4587d6b72365f02fd927e755d863a27cf4859e1f5a20c4fc8de59b4` (SliderBody_MidPlateV2, MirrorSliderBody_MidPlateV2,
  BackerBar7075, StopBlock98A, A. Slider; testzip clean).
- `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-BACKER_before_2026-12-20_spacers.zip`, sha256
  `6807f4c2f456205e3cdb68c536664498661e92b15acc1d6572e49520aead0d15` (SearSpringSpacerA, SearSpringSpacerB: taken when the
  12-20 ~10:40 amendment arrived, before any spacer edit).
- `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-BACKER_before_2026-12-20_round2_A_Slider.zip`, sha256
  `bbd90b340e09275bc2ce878faf9fc54eb3590c580a4778887349a41b3afe87e2` (A. Slider as saved by the backer edit, 7aef6c6c,
  before the spacer edit).
- Inventory (every .SLDPRT/.SLDASM/.SLDDRW outside `_archive`/`_backups`, size, mtime, sha256): 209 files before, all
  identical to CAD-RESYNC-1219's 12-20 read (the read SEAR-MARGIN used; A. Slider and BackerBar7075 = SEAR-ASM's after).
  After: 210 files, 203 identical; changed: A. Slider (e5e54314 -> 7aef6c6c after the backer edit -> 32918285 after the
  spacer edit), SliderBody_MidPlateV2 (ab19a5b4 -> a0e1f392), MirrorSliderBody_MidPlateV2 (706d0e48 -> 7e1ee89a),
  StopBlock98A (470d636e -> 36ad6015), SearSpringSpacerA (4856af7b -> 540c60c0), SearSpringSpacerB (65a3bc92 -> 7a7520fd); added:
  Components/BackerFlatHSS2x4.SLDPRT (6793c861). BackerBar7075.SLDPRT unchanged and kept (unused).

## Read-back before the edit (matches SEAR-MARGIN's read)
- Sketch19's 8-sided slot = SEAR-MARGIN's bar outline + 0.05 mm (Hausdorff 0.0008 mm); Cut-Extrude11 blind 10 mm through
  the 2.0 mm wall, all contours. MirrorSliderBody_MidPlateV2 is a derived MirrorStock (no sketch of its own).
- BackerBar7075-1 and StopBlock98A-1 in A. Slider: SEAR-ASM's transforms (Lock1 bar to SliderBody_MidPlateV2-1, Lock2
  bar to block), What's Wrong empty.

## Edits
| part | edit | result |
|---|---|---|
| SliderBody_MidPlateV2 | Sketch19: the 8 slot lines deleted; 4.05 x 2.05 rectangle + four r 0.75 arcs (270 deg) centred on its corners, as one contour; fully defined: D2 r 0.75 + equal radii, D5 0.573 / D12 3.722 seat corner from the pin D centre, D19 4.05 and D20 2.05 between parallel sides, D21 14.66 deg between a long side and a vertical construction line (= 165.34 deg in B) | corners B(-206.778, 11.677), (-202.8598, 10.652), (-202.341, 12.6353), (-206.2592, 13.6603), Ø1.5; volume 12690.677 -> 12683.646 mm3 (-7.031 = 3.515 mm2 x 2.0); inventory_diff: plane faces 48 -> 44 (8 flat slot walls -> 4 + 4 relief cylinders), nothing else; flat_mill z: 4 new WARN R0.75 (his Ø1.5 end mill, above the R0.6 strict minimum), the 1 FAIL is the pre-existing Cut-Slots/Cut-StowGroove corner |
| MirrorSliderBody_MidPlateV2 | rebuilt from the parent | 12683.646 mm3, same diff line, same flat_mill result |
| BackerFlatHSS2x4 (new) | SaveAs copy of BackerBar7075 (same sketch plane, frame and 14.8 mm extrude), Sketch1 redrawn: rectangle 4.0 x 2.0, D3 144.66 deg to a horizontal construction line (long faces at 165.34 deg in B), seat corner D5 8.8912 / D6 7.3497 from the pivot origin; fully defined; material AISI Type A2 Tool Steel (the tool-steel entry of his SW library); Description "Bought HSS flat (hardened high-speed steel) 2 x 4 mm, cut to 14.8 mm ... (replaces BackerBar7075)" | 118.4 mm3, 0.931 g (A2 density 7.86; 0.966 g at HSS M2's ~8.16, assumed) |
| StopBlock98A | Sketch1: the 15-step back (Line17..31, today's bar front and raised end at 0.05 mm steps) replaced by one line (6.0, 2.8477)-(9.75, 5.5069), the new bar's front face; D5 2.8 -> 2.8477, D46 4.4 -> 5.5069 | front face (Line1..15 at y 0), sides at 6.0 / 9.75, extrude 8.1 and place unchanged; 122.108 -> 126.885 mm3; faces 19 -> 6 |
| SearSpringSpacerA / B (PETG) | Tube D1 5.675 -> **4.975** / 0.525 -> **0.425** (the -5.5 / +5.5 plate-side faces stay) | y -5.5..-0.525 / 5.075..5.5; 68.595 -> 60.134 / 6.346 -> 5.137 mm3; inventory_diff clean; sketches unchanged, fully defined |
| A. Slider (spring) | SearSpring-1 Distance56 9.925 -> **10.225** (coil 0.3 mm along pin D, towards -y) | coil y -0.525..5.075 fills the 5.6 mm room (0 mm3 into either spacer, end faces in contact); S1 leg y 3.675..5.075 on the cheek y 3.5..5.25: **0.175 / 0.175 mm** at every pose +5..-50 deg; only SearSpring-1 moved |
| A. Slider | BackerBar7075-1 -> BackerFlatHSS2x4-1 (ReplaceComponents2, mates re-attached) | same transform; Lock1 and Lock2 now on BackerFlatHSS2x4-1; 156 mates, 0 errors, What's Wrong empty; nothing else moved (snapshot_positions) |

The bar sits on the slot's back face and on its pin-D end (seat corner coincident), 0.05 mm on the front face and the
other end, ends 0.1 mm from both SliderBody_MidPlate2 faces; the block's back is coincident with the bar's front.

## Interference, latched (CAD, mm3; coincident seat faces are contact)
| pair | before (SEAR-ASM) | after |
|---|---|---|
| bar / block | 0.365 + 0.042 (drawn key press) | 0.0 (flat on flat) |
| sear / bar, sear / block | 0 (clear 0.030 / 0.900 mm) | 0 (clear 0.947 / 0.900 mm) |
| bar / MidPlateV2 (both), bar / MidPlate2 (both), block / MidPlateV2 (both) | 0 | 0 |
| bar / spring, block / spring | 0 | 0 |
| sear / spring (S1 leg preload contact of the rigid drawn leg) | 0.374 | 0.411 (the leg now lies fully over the cheek) |
| spring / spacer A, B (coil 0.8 mm too long) | 2.614 each | **0.0** (spacers shortened, coil centred) |

## Sear swing (Sear-1 rotated in memory about the pivot, exact B-rep ClosestDistance, never saved)
| deg | +5 | +4.8 | +2 | 0 | -2 | -5 | -10 | -15 | -20 | -30 | -33 | -33.4 | -34 | -45 | -50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sear to bar, after | 1.016 | 1.013 | 0.971 | 0.947 | 0.928 | 0.910 | **0.906** | 0.935 | 0.996 | 1.292 | 1.427 | 1.446 | 1.476 | 1.971 | 1.325 |
| sear to bar, before (SEAR-ASM) | 0.036 | 0.034 | **0.021** | 0.030 | | 0.116 | 0.283 | | 0.779 | 1.371 | 1.563 | | 1.629 | 1.536 | 0.969 |
| sear to block | 0.712 | 0.732 | 0.900 | 0.900 | 0.900 | 0.902 | 0.941 | 1.037 | 1.200 | 0.356 | 0.042 | 0.000 | contact | contact | contact |
Full table with 1-deg steps: the snapshot (`swing_deg`). Sear to both MidPlateV2: 0.070 mm at every pose (pivot boss
side gap, unchanged). The closest sear point to the bar is the +y cheek (y 5.25) except -3..-5 deg (lug side, y 3.5).

## Not done here
- No STEP export of the edited parts: the cad_sync read ran `--no-step` (CAD-RESYNC-1219's recipe); the mesh set waits
  on the coordinator's accept.
