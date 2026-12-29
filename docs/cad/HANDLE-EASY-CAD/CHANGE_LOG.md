# HANDLE-EASY-CAD change log, 2026-12-28

Authority: spec HANDLE-EASY-CAD, list `docs/handles/fold/mill/plan/CHANGES.md`. Record: `data/cad_snapshots/2026-12-28_HANDLE-EASY-CAD.json`.
Way back: `OneDrive/PX2/_backups/PX2_backup_2026-12-28_TENSIONER-CHAMFER-CAD_run2_round2.zip`, the state right before this edit (2 files of `Materials` are not in it).

| File (SHA-256, first 16) | Before | After |
|---|---|---|
| Components/HandleBoneLeft.SLDPRT | 3fa6b8cf323aa99e | 6cb7fbdddb37811d |
| Components/HandleBoneRight.SLDPRT | ac627eea0ef35f10 | 01133d2f699a57a4 |
| Components/HandleBowPiece.SLDPRT | 728dedc40926525a | f9ce3cdfe9cde3dd |
| Components/HandleCheekLeft.SLDPRT | b7e3b4d0e8e9b0bb | 7887e3aff1988e5f |
| Components/HandleCheekRight.SLDPRT | 08966663c4059818 | 73741cdb94c8587a |
| Components/HandleKey.SLDPRT | cad180926abe08b9 | c0adb34417de28d4 |
| Components/HandleLeft.SLDPRT | bbc3aae1abfa8de3 | 19e507ddb79d0dae |
| Components/HandleLever.SLDPRT | f0a08c175e4c94ed | 6cbe02e27f9888ab |
| Components/HandleLinkLong.SLDPRT | f837a7d703fb320c | 0de4e1c7d82db896 |
| Components/HandleLinkShort.SLDPRT | 9e277bf573d9dfcb | 99fc6ea85922eed6 |
| Components/HandleMiddle.SLDPRT | 6919df62a596524b | c7955ed60e439832 |
| Components/HandlePinLong.SLDPRT | ec4ef25462f9f658 | 9a6dfad067b2b9a3 |
| Components/HandleRight.SLDPRT | a08be3c6484c48e3 | b5f4e0c140e873cb |
| Components/HandleStock.SLDPRT | f5bafe70f2890924 | cc67383ea9752188 |
| Components/HandleWoodLeft.SLDPRT | ca31a919cc489b6a | a53cedf377402a77 |
| Components/HandleWoodMiddle.SLDPRT | 53f50308670abc7c | 37893404bcb04398 |
| Components/HandleWoodRight.SLDPRT | ac6dcf8d710a7964 | bf1a9727a9e28a67 |
| Assemblies/A. Handles.SLDASM | 359db3c441dbb8df | 2f9f9930febbd110 |
| Assemblies/PX2.SLDASM | cfdfa246a8953342 | a8737ac2d464b1bb |
| Fasteners/M2.5/M2.5x3 SetScrew.SLDPRT | new | 0660ef9a3a871bd2 |
| Fasteners/M2.5/M2.5x4 SetScrew.SLDPRT | new | de04bd93ec188e40 |
| Fasteners/M3/M3x4 SetScrew.SLDPRT | new | 21b4dad2b692e295 |
| Fasteners/M6/M6x20.SLDPRT | new | 36724a4e60281a12 |

The other 192 files compared are unchanged, NutV2 included.

| Part | Volume before, mm3 | after | Mass after, g |
|---|---|---|---|
| HandleKey | not kept here | 3058.0 | 8.59 |
| HandleBowPiece | not kept here | 16159.3 | 45.4 |
| HandleLinkLong | not kept here | 3349.9 | 9.41 |
| HandleLinkShort | not kept here | 2429.7 | 6.83 |
| HandlePinLong | not kept here | 1333.6 | 10.3 |
| HandleLever | not kept here | 919.7 | 2.58 |
| HandleMiddle | 18234 | 18824.2 | 52.9 |
| HandleStock | 15999 | 16146.8 |  |
| HandleLeft | 15521.1 | 15668.9 |  |
| HandleRight | 14623.5 | 14767.6 |  |
| HandleCheekRight | 1837.6 | 1832.9 |  |
| HandleCheekLeft | 1807.2 | 1802.6 |  |
| HandleBoneRight | 35525.7 | 40618.8 | 114.1 |
| HandleBoneLeft | 28667.7 | 33846.7 | 95.1 |
| HandleWoodMiddle | 32464.0 | 37397.5 | 23.6 |
| HandleWoodRight | 10400.8 | 6335.0 | 3.99 |
| HandleWoodLeft | 9599.1 | 5532.2 | 3.49 |

## What changed, old against new
- **Grip halves:** room of the bow's side plates open to the inside face; its floor 6.9 from the middle with an R1.0 corner; both key slots 0.9 / 0.5 longer; fields under the wood flat at 9.2; hollows 5.0 deep, two instead of three; heel R10 on both; pin holes 8.02; M5 holes 7.8 deep; stop edge R0.5. Left also: screw heads' seats at 10.2, screw holes 5.3, crank window longer, R0.5 at the stub behind the lever.
- **Woods:** side woods' undersides flat. Middle wood 8.2 thick, glued to the right half only, no windows, spacer holes 10.05, more air round the key's eye.
- **Key and bow piece:** fresh trees in the same files, one outline each. Bow face at 23.227 degrees (was 23.00). M6x20 instead of M6x16.
- **Bow body:** middle part's inner corner R2.1, neck 0.5 towards pin B, blind holes; halves' cheek pocket corner R2.1, nut pocket 7.2 wide; cheeks follow.
- **Links and lever:** M2.5 set screws in the long links, M3 in the short one, all through to the bore; notch corner and lever neck R2.2; 0.2 of stock on the short link's flat, written in the part.
- **Long pins** 30 with an M5 pull thread. Set screws: M2.5x3 x4, M2.5x4 x2, M3x3 x2, M3x4 x1.
- **A. Handles:** key home 0.5 locked and 5.9 between; three M5 heads and the rear spring sit on the new faces.
- **PX2:** the mate of the handle's second M6 screw (`Conc_MidPlateLeft_Low`) was switched off in Load, before this task. It is on now; without it the bow turned 0.22 degrees.

## Different from the list
- Set screws at the handle end of the long links: M2.5x4 with an M2.5x3 on top, not x5. The holes are opened to 3.0 (long) and 3.6 (short) beyond 10.5.
- First key slot's outer round: the low flank and two corners. SolidWorks refuses it with the rear wall too.
- Room of the plates: rounded R1.0 all round its floor.
- Middle wood: the key's eye room is 1.5 longer towards pin B, R4.45.
- Side woods read "agent standard NO" for the knurl's two surface features, there before this task. The body's stock reads NO for default names in `Fillet_TopRound`, and its left and right halves NO for `CrankRelief140_A` and one or two old sketches: all the same in the files before this edit.

## The list, line by line (second session, read on the STEPs of the saved files)
Every line of `docs/handles/fold/mill/plan/CHANGES.md` was looked up on the exported solids, or in the size the script set where the solid does not show it (heel R10). All are in, except the points under "Different from the list". Not written above before:
- **Halves:** run-out R2.0 centred at (-29.6, -9.1); rear corner of the room R2.1, room to 11.0 from the middle.
- **Bow body, middle:** hook 5.5 thick, four riser holes 12 deep, M6 13 deep. Left and right: M6 13 deep, nut pocket corner R1.1; cheeks' step edge R2.2.
- **Middle wood:** rear spring's room 6.9 deep.
- **Links:** both set-screw holes parallel, 36 degrees off the arm (long) and 30 degrees off the link's line (short).

## Where drawn and planned solid differ, explained
- **0.92 mm, right half, top front (20.7, -11, 12.5), and 0.35 on both:** the planned solid has a shallow dip there; the drawn top edge runs straight over it. More metal, nothing passes there in the fold (halves in the plan's places, lever and outer walnut as planned).
- **0.58 mm, key, wedge's foot (15.2, 5.1, -3.0):** the R1.0 at the foot of the bar ends differently in the rod's R2.2 hollow, less than 1 mm wide. It never gets near a slot's end. Harmless.
- **588 mm3 more in the bow body's middle:** riser holes blind instead of through, M6 shorter; the rest is a 0.05 sideways offset between the two frames.
- **Sharp corners `flat_mill_check` flags:** the solids' own hollow edges are in `sharp.json`. All but one are floor edges at one depth, steps of 0.3 or less, or places where the cutter's round may stay (bow piece, ears to plate: R1 with 0.9 free). The one is on the bench list.

## Proofs added on 12-28, 22:22 to 22:28 (copies in scratch, nothing saved, originals' hashes unchanged)
- `edit_test` on three different dimensions each: bow body left and right, both cheeks, both side woods, lever. All rows pass: 0 errors, every shape came back.
- The body's left and right halves are cut from `HandleStock`: rebuilt alone on a copy, without that file open, they lose it and show errors (6 right, 2 left). With it open: 0 errors and the saved volumes. So open `HandleStock` first when editing them outside the assembly.
- On the body's left half `Front_L`, `Relief_W` and `Relief_L` can be changed without moving any metal at the sizes tried: older dimensions, not touched here.
- The lever's `PadCorner_R` cannot grow from 3.2 to 3.3: the lip's sketch then crosses itself. It can stay; not touched here.
- `patch_audit` on the side woods: no feature only corrects an earlier one. SolidWorks failed 1 body comparison on the left and 2 on the right, so that is a minimum.
- `flat_mill_check` on the body's halves, along x, two FAIL lines each: the R2.0 nose round of the blank, there before this task, cut with a ball; and a "sharp internal corner" (5.01 mm right, 0.03 left) that is an outside corner on the solid, 97 and about 104 degrees of metal, so no cutter has to reach it. Cheeks: no FAIL line.

## Bench
- **Middle wood:** cut the upright corner of the front spring's room square with a chisel, 8 mm deep: a cutter's round there touches the end of the spring.
- **Short link:** the CAD shows its flat to size, leave 0.2 on it. It stops the fold against the piece behind the bow, so they touch there on purpose. File the flat at assembly until the key has 1 mm of travel left; 0.05 mm off the flat moves the key 0.4 mm.
- After the first days of use, look at the front corner of the face that stops the handle under the bow: a mark there says the edge is working too hard.
- **Folded lock:** the key has to slide in until it is tight, about 0.7 mm farther than drawn. Do this before filing the short link's flat to size: 0.05 mm off a slot's flank costs 0.7 mm of key travel.
  1. Marking blue on the low flank of both slots. Fold the handle, let the lever go, press the lever to open. Good: the key leaves a mark on both sides. Then shake it folded: no rattle.
  2. Only one side marked: slide a 0.05 feeler under the key on the bare side. It goes in: file the marked flank, a few strokes, blue again, until it no longer does. Better: go on until both sides mark; with 0.05 left, the bare side takes only about a tenth of a hard knock, with 0.10 nothing (simulated). About ten minutes. Do not skip it: at 0.05 the key and links read u 0.56 to 0.60 (simulated, his saved key, one density); more than that was not solved with his key.
  3. Rattle or a lever that comes back by hand: something stops the key (dirt, a burr, a spring). Find it before using the handle. A key that hangs loose reads u 0.89 at least (simulated, still climbing with a finer mesh): that is a fault to repair, not a value to accept.
- **Handle down:** blue on the lip of the bow body's hook, where the key grips it. The lip is slightly round both ways (R20 along, R200 across, highest 1.2 behind its front end; `docs/handoffs/HANDLE-KEY-SEAT.md`). Good: one mark, clear of the front end and of both side edges. A mark that reaches the front end or a side edge: ease that edge with a fine file until it no longer does. Flat as first drawn, the lip is over yield in a hard knock (u 1.09 with no milling error, simulated).

## Proofs (`proofs.py`, tried on copies)

| Part | Named dimension | Tried | Volume change, mm3 | Errors | Came back |
|---|---|---|---|---|---|
| HandleKey | Tip_R@Sketch_Wedge | 1.0 -> 1.1 | -0.76 | 0 | yes |
| HandleKey | Foot_R@Fillet_BarFeet | 1.0 -> 1.1 | 0.98 | 0 | yes |
| HandleKey | Groove_W@Sketch_Groove | 8.4 -> 8.5 | -0.87 | 0 | yes |
| HandleKey | Slot_R@Sketch_CrankSlot | 2.05 -> 2.15 | -12.39 | 0 | yes |
| HandleBowPiece | Pin_D@Sketch_Pins | 8.02 -> 8.12 | -25.39 | 0 | yes |
| HandleBowPiece | EarA_R@Sketch_Ears | 6.9 -> 7.1 | 67.53 | 0 | yes |
| HandleBowPiece | EarB_R@Sketch_Ears | 7.5 -> 7.7 | 79.41 | 0 | yes |
| HandleLinkLong | Corner_R@Sketch_Link | 1.5 -> 1.7 | -0.09 | 0 | yes |
| HandleLinkLong | Tip_R@Sketch_Link | 0.8 -> 0.9 | -0.56 | 0 | yes |
| HandleLinkLong | Half_T@Boss_Link | 2.5 -> 2.6 | 70.86 | 0 | yes |
| HandleLinkShort | Edge_A@Sketch_SetScrewBow | 135.0 -> 136 | -0.05 | 0 | yes |
| HandleLinkShort | Half_T@Boss_Link | 4.0 -> 4.1 | 32.37 | 0 | yes |
| HandleLinkShort | Edge_R@Fillet_Edges | 1.5 -> 1.4 | 10.01 | 0 | yes |
| HandleLever | Neck_R@Sketch_Arm | 2.2 -> 2.3 | 0.26 | 0 | yes |
| HandleLever | Tip_R@Sketch_Lip | 0.8 -> 0.9 | -0.21 | 0 | yes |
| HandleLever | CrankEnd_R@Sketch_Arm | 3.8 -> 3.9 | 5.42 | 0 | yes |
| HandlePinLong | Thread_L@Cut_PullThread_M5 | 12.0 -> 12.5 | -6.93 | 0 | yes |
| HandlePinLong | TapDrill_D@Sketch_PullThread | 4.2 -> 4.3 | -8.01 | 0 | yes |
| HandlePinLong | Pin_D@Sketch_Pin | 8.0 -> 7.9 | -36.25 | 0 | yes |
| HandleStock | Step_R@Fillet_PocketStep | 2.1 -> 2.2 | 0.14 | 0 | yes |
| HandleStock | Floor_R@Fillet_RoomFloor | 2.0 -> 2.1 | 1.33 | 0 | yes |
| HandleStock | Corner_R@Sketch_Pocket | 2.3 -> 2.4 | 0.13 | 0 | yes |
| HandleMiddle | Hook_T@Sketch_Outline | 5.5 -> 5.6 | 1.85 | 0 | yes |
| HandleMiddle | In_R@Sketch_Outline | 2.1 -> 2.2 | -2.54 | 0 | yes |
| HandleMiddle | Edge_R@Fillet_Groove | 5.1 -> 5.0 | 2.17 | 0 | yes |
| HandleWoodMiddle | SpacerHole_D@Sketch_Holes | 10.05 -> 10.15 | -39.03 | 0 | yes |
| HandleWoodMiddle | Half_T@Boss_Wood | 4.0 -> 4.1 | 460.69 | 0 | yes |
| HandleWoodMiddle | Corner_R@Fillet_SpringRoomEnd | 1.1 -> 1.2 | 0.68 | 0 | yes |
| HandleBoneRight | Pin_D@Sketch_Pins | 8.02 -> 8.12 | -12.68 | 0 | yes |
| HandleBoneRight | Slot1_L@Sketch_KeySlots | 13.5 -> 13.3 | 7.24 | 0 | yes |
| HandleBoneRight | Slot2_L@Sketch_KeySlots | 18.1 -> 17.9 | 5.76 | 0 | yes |
| HandleBoneLeft | Pin_D@Sketch_Pins | 8.02 -> 8.12 | -12.68 | 0 | yes |
| HandleBoneLeft | Slot1_L@Sketch_KeySlots | 13.5 -> 13.3 | 7.24 | 0 | yes |
| HandleBoneLeft | Slot2_L@Sketch_KeySlots | 18.1 -> 17.9 | 5.77 | 0 | yes |
| HandleWoodRight | Floor_Y@Cut_Inside | 9.2 -> 9.3 | -192.74 | 0 | yes |
| HandleWoodRight | Heel_R@Fillet_Butt | 10.0 -> 10.2 | -0.02 | 0 | yes |
| HandleWoodRight | PlateEdge_D@Sketch_PlateRoom | 2.2 -> 2.3 | 2.15 | 0 | yes |
| HandleWoodLeft | Floor_Y@Cut_Inside | 9.2 -> 9.3 | -176.36 | 0 | yes |
| HandleWoodLeft | Heel_R@Fillet_Butt | 10.0 -> 10.2 | -0.03 | 0 | yes |
| HandleWoodLeft | PlateEdge_D@Sketch_PlateRoom | 2.2 -> 2.3 | 2.15 | 0 | yes |
| HandleLeft | Head_From@Cut_FrontHead | 2.5 -> 2.7 | 2.74 | 0 | yes |
| HandleLeft | Thru Hole Dia.@Sketch3 | 3.3 -> 3.4 | -13.68 | 0 | yes |
| HandleLeft | D1@CrankRelief140_A | 7.2 -> 7.0 | 6.3 | 0 | yes |
| HandleRight | Nut_W@Sketch_NutPocket | 7.2 -> 7.4 | -4.28 | 0 | yes |
| HandleRight | Nut_R@Fillet_NutPocket | 1.1 -> 1.2 | 0.13 | 0 | yes |
| HandleRight | Front_D@Sketch_FrontHole | 3.3 -> 3.4 | -0.52 | 0 | yes |
| HandleCheekRight | RearTop_X@Sketch_Outline | 9.4 -> 9.6 | 8.83 | 0 | yes |
| HandleCheekRight | StepCorner_R@Sketch_Step | 2.2 -> 2.4 | -0.3 | 0 | yes |
| HandleCheekRight | Step_T@Cut_Step | 2.9 -> 2.7 | 54.13 | 0 | yes |
| HandleCheekLeft | RearTop_X@Sketch_Outline | 9.4 -> 9.6 | 8.64 | 0 | yes |
| HandleCheekLeft | StepCorner_R@Sketch_Step | 2.2 -> 2.4 | -0.3 | 0 | yes |
| HandleCheekLeft | Step_T@Cut_Step | 2.9 -> 2.7 | 54.13 | 0 | yes |

### flat_mill_check, best axis

| Part | Axis | FAIL lines | Features |
|---|---|---|---|
| HandleKey | y | 7 | Boss_FirstBar/Boss_Rod R0.0, Cut_Groove R0.5, Fillet_BarFeet R1.0 |
| HandleBowPiece | x | 11 | Boss_Ears R9.25, Boss_Ears/Boss_Plate R0.0, Fillet_EarFoot R3.0, Fillet_NoseFoot R1.0, Fillet_SlotFloor R1.0 |
| HandleLinkLong | y | 0 | - |
| HandleLinkShort | x | 0 | - |
| HandleLever | x | 4 | Boss_Arm R2.2, Cut_GutterDown R5.0 |
| HandlePinLong | x | 0 | - |
| HandleStock | x | 2 | Cut_Pocket/Cut_Roll R0.0, Fillet_RoomFloor R2.0 |
| HandleMiddle | x | 1 | Cut_Groove R1.75 |
| HandleWoodMiddle | y | 1 | Boss_Wood R0.0 |
| HandleBoneRight | y | 4 | Fillet_PocketFloor R1.0 |
| HandleBoneLeft | y | 5 | Fillet_PocketFloor R1.0, Fillet_StubFoot R0.5 |
| HandleWoodRight | y | 0 | - |
| HandleWoodLeft | y | 0 | - |
| HandleLeft | x | 2 | HandleStock R0.0, HandleStock R2.0 |
| HandleRight | x | 2 | Mirror_Half R0.0, Mirror_Half R2.0 |
| HandleCheekRight | x | 0 | - |
| HandleCheekLeft | x | 0 | - |

### patch_audit, features made since 12-28

**HandleKey: 9 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

1 body comparisons failed in SolidWorks: read the rows as a minimum.

**HandleBowPiece: 11 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleLinkLong: 5 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleLinkShort: 4 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleLever: 10 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandlePinLong: 4 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleStock: 14 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleMiddle: 9 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleWoodMiddle: 4 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleBoneRight: 23 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

1 body comparisons failed in SolidWorks: read the rows as a minimum.

**HandleBoneLeft: 27 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

2 body comparisons failed in SolidWorks: read the rows as a minimum.

**HandleWoodRight: 12 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

2 body comparisons failed in SolidWorks: read the rows as a minimum.

**HandleWoodLeft: 13 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

1 body comparisons failed in SolidWorks: read the rows as a minimum.

**HandleLeft: 6 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleRight: 10 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleCheekRight: 3 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleCheekLeft: 3 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

### sketch_quality

**HandleKey: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Rod | yes | 16 | 14 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_FirstBar | yes | 8 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_SecondBar | yes | 10 | 8 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Groove | yes | 6 | 4 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Wedge | yes | 10 | 7 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_CrankSlot | yes | 4 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Crown | yes | 7 | 8 | 0 | 0 | 1 | 0 | yes | yes |

9 features, 0 sketched ones under 0.5 mm3 (None = not measured); 51 sketch dimensions.

**HandleBowPiece: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Plate | yes | 4 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Pivots | yes | 0 | 4 | 0 | 3 | 0 | 0 | yes | yes |
| Sketch_Ears | yes | 10 | 11 | 0 | 2 | 2 | 0 | yes | yes |
| Sketch_Nose | yes | 10 | 8 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Slot | yes | 6 | 4 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_M6 | yes | 3 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_M6Head | yes | 3 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Pins | yes | 2 | 1 | 0 | 1 | 0 | 0 | yes | yes |

11 features, 0 sketched ones under 0.5 mm3 (None = not measured); 37 sketch dimensions.

**HandleLinkLong: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Link | yes | 24 | 20 | 0 | 2 | 0 | 0 | yes | yes |
| Sketch_SetScrewBow | yes | 7 | 5 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_SetScrewHandle | yes | 7 | 5 | 0 | 1 | 0 | 0 | yes | yes |

5 features, 0 sketched ones under 0.5 mm3 (None = not measured); 30 sketch dimensions.

**HandleLinkShort: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Link | yes | 9 | 7 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_SetScrewBow | yes | 7 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_SetScrewHandle | yes | 5 | 2 | 0 | 0 | 0 | 0 | yes | yes |

4 features, 0 sketched ones under 0.5 mm3 (None = not measured); 14 sketch dimensions.

**HandleLever: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Arm | yes | 20 | 18 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Lip | yes | 6 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_GutterSide | yes | 5 | 5 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_GutterCorner | yes | 5 | 4 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_GutterDown | yes | 4 | 4 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Groove1 | yes | 5 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Groove2 | yes | 5 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Groove3 | yes | 5 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Groove4 | yes | 5 | 4 | 0 | 0 | 1 | 0 | yes | yes |

10 features, 0 sketched ones under 0.5 mm3 (None = not measured); 50 sketch dimensions.

**HandlePinLong: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Pin | yes | 1 | 1 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Flat | yes | 4 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_PullThread | yes | 1 | 1 | 0 | 0 | 0 | 0 | yes | yes |

4 features, 0 sketched ones under 0.5 mm3 (None = not measured); 6 sketch dimensions.

**HandleStock: editable yes, agent standard NO.** 10 feature dimension(s) with a default name: D09@Fillet_TopRound, D08@Fillet_TopRound, D07@Fillet_TopRound, D06@Fillet_TopRound

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Outline | yes | 12 | 13 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Nose | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_RiserHoles | yes | 2 | 4 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_FrontHole | yes | 2 | 4 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_CrossHoles | yes | 2 | 5 | 0 | 3 | 0 | 0 | yes | yes |
| Sketch_BowBore | yes | 1 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Taper | yes | 5 | 5 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_LeverRoom | yes | 5 | 5 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_RoundMark | yes | 4 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Rear0 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear1 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear2 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear3 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear4 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear5 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear6 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear6_6 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear7_2 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear7_8 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll0 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll1 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll2 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll3 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll4 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll5 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Pocket | yes | 5 | 8 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_PocketLow | yes | 4 | 2 | 0 | 0 | 0 | 0 | yes | yes |

14 features, 0 sketched ones under 0.5 mm3 (None = not measured); 155 sketch dimensions.

**HandleMiddle: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Outline | yes | 15 | 17 | 0 | 2 | 0 | 0 | yes | yes |
| Sketch_TongueSides | yes | 8 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Groove | yes | 5 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_RiserHoles | yes | 4 | 5 | 0 | 2 | 0 | 0 | yes | yes |
| Sketch_CrossHoles | yes | 2 | 5 | 0 | 4 | 0 | 0 | yes | yes |
| Sketch_BowBore | yes | 1 | 3 | 0 | 1 | 0 | 0 | yes | yes |

9 features, 0 sketched ones under 0.5 mm3 (None = not measured); 38 sketch dimensions.

**HandleWoodMiddle: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Places | yes | 2 | 16 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Outline | yes | 25 | 26 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Holes | yes | 4 | 9 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_SpringRoom | yes | 4 | 3 | 0 | 0 | 0 | 0 | yes | yes |

4 features, 0 sketched ones under 0.5 mm3 (None = not measured); 54 sketch dimensions.

**HandleBoneRight: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Up20 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up15 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up10 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up5 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down0 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down5 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down12 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down25 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down40 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down55 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down70 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down85 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down100 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down113 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down124 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down132 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Butt | yes | 4 | 5 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Inside | yes | 4 | 4 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Places | yes | 2 | 17 | 0 | 3 | 0 | 0 | yes | yes |
| Sketch_Neck | yes | 12 | 14 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Top | yes | 10 | 11 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_BackField | yes | 7 | 7 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_FrontField | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_KeySlots | yes | 8 | 8 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Pins | yes | 3 | 2 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Screws | yes | 3 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Hollows | yes | 8 | 11 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_PlatePocket | yes | 10 | 13 | 0 | 1 | 1 | 0 | yes | yes |
| Sketch_PlateCorner | yes | 5 | 4 | 0 | 0 | 1 | 0 | yes | yes |

23 features, 0 sketched ones under 0.5 mm3 (None = not measured); 204 sketch dimensions.

**HandleBoneLeft: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Up20 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up15 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up10 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up5 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down0 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down5 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down12 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down25 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down40 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down55 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down70 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down85 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down100 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down113 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down124 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down132 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Butt | yes | 4 | 5 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Inside | yes | 4 | 4 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Places | yes | 2 | 17 | 0 | 3 | 0 | 0 | yes | yes |
| Sketch_Neck | yes | 12 | 14 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Top | yes | 10 | 11 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_BackField | yes | 7 | 7 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_FrontField | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_KeySlots | yes | 8 | 8 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Pins | yes | 3 | 2 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Screws | yes | 3 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_LeverPocket | yes | 15 | 17 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_CrankWindow | yes | 7 | 4 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Hollows | yes | 8 | 11 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_PlatePocket | yes | 10 | 13 | 0 | 1 | 1 | 0 | yes | yes |
| Sketch_PlateCorner | yes | 5 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_HeadSeats | yes | 3 | 1 | 0 | 0 | 0 | 0 | yes | yes |

27 features, 0 sketched ones under 0.5 mm3 (None = not measured); 226 sketch dimensions.

**HandleWoodRight: editable yes, agent standard NO.** patch feature(s): Surface_Skin 0.000 mm3, Move_KnurlFloor 0.000 mm3

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Up20 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up15 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up10 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up5 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down0 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down5 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down12 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down25 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down40 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down55 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down70 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down85 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down100 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down113 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down124 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down132 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Butt | yes | 4 | 5 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Inside | yes | 4 | 4 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Top | yes | 4 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_PlateRoom | yes | 4 | 5 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Places | yes | 0 | 8 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Band | yes | 15 | 14 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_PassBorder | yes | 18 | 28 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_PassesDown | yes | 46 | 2 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_PassesUp | yes | 41 | 2 | 0 | 0 | 0 | 0 | yes | yes |

12 features, 2 sketched ones under 0.5 mm3 (None = not measured); 169 sketch dimensions.

**HandleWoodLeft: editable yes, agent standard NO.** patch feature(s): Surface_Skin 0.000 mm3, Move_KnurlFloor 0.000 mm3

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Up20 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up15 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up10 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up5 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down0 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down5 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down12 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down25 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down40 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down55 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down70 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down85 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down100 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down113 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down124 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down132 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Butt | yes | 4 | 5 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Inside | yes | 4 | 4 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Top | yes | 4 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_PlateRoom | yes | 4 | 5 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Places | yes | 0 | 8 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Band | yes | 15 | 14 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_LeverRoom | yes | 8 | 12 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_PassBorder | yes | 18 | 28 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_PassesDown | yes | 46 | 2 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_PassesUp | yes | 41 | 2 | 0 | 0 | 0 | 0 | yes | yes |

13 features, 2 sketched ones under 0.5 mm3 (None = not measured); 181 sketch dimensions.

**HandleLeft: editable NO, agent standard NO.** 2 of 4 sketches not editable; 1 odd feature value(s): D19@CrankRelief140_A=12.7212; 2 feature dimension(s) with a default name: D1@CrankRelief140_A, D19@CrankRelief140_A

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_CrossTaps | yes | 0 | 0 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch3 | yes | 5 | 2 | 1 | 0 | 0 | 0 | no | no |
| CrankRelief140_A_Sketch | yes | 8 | 15 | 13 | 0 | 4 | 15 | no | no |
| Sk_TensionerCornerRelief | yes | 3 | 2 | 0 | 1 | 0 | 0 | yes | yes |

6 features, 0 sketched ones under 0.5 mm3 (None = not measured); 19 sketch dimensions.

**HandleRight: editable NO, agent standard NO.** 2 of 8 sketches not editable; 1 odd feature value(s): D19@CrankRelief140_A=20.2603; 1 more sketch(es) short of the agent standard: Sketch18; 2 feature dimension(s) with a default name: D1@CrankRelief140_A, D19@CrankRelief140_A

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_FrontHole | yes | 1 | 1 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_CrossHoles | yes | 0 | 0 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch16 | yes | 5 | 2 | 1 | 0 | 0 | 0 | no | no |
| Sketch_CrossHeads | yes | 0 | 0 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch18 | yes | 6 | 3 | 0 | 0 | 0 | 0 | yes | no |
| CrankRelief140_A_Sketch | yes | 8 | 14 | 13 | 0 | 2 | 14 | no | no |
| Sk_TensionerCornerRelief | yes | 3 | 2 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_NutPocket | yes | 7 | 3 | 0 | 0 | 0 | 0 | yes | yes |

10 features, 0 sketched ones under 0.5 mm3 (None = not measured); 25 sketch dimensions.

**HandleCheekRight: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Outline | yes | 5 | 8 | 0 | 1 | 2 | 0 | yes | yes |
| Sketch_Step | yes | 6 | 5 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Level0 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level1 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level2 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level3 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level4 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level5 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level6 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level6_6 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level7_2 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level7_8 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level9 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |

3 features, 0 sketched ones under 0.5 mm3 (None = not measured); 112 sketch dimensions.

**HandleCheekLeft: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Outline | yes | 5 | 8 | 0 | 1 | 2 | 0 | yes | yes |
| Sketch_Step | yes | 6 | 5 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Level0 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level1 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level2 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level3 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level4 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level5 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level6 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level6_6 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level7_2 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level7_8 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Level9 | yes | 6 | 9 | 0 | 0 | 2 | 0 | yes | yes |

3 features, 0 sketched ones under 0.5 mm3 (None = not measured); 112 sketch dimensions.
