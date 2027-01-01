# Flush screw heads: sizes for the CAD task

Gabriel, 1 January 2027: yes to all three places. **In his CAD since 1 January** (SCREW-HEADS-CAD); what came out differently: `docs/cad/SCREW-HEADS-CAD/CHANGE_LOG.md`. Reasons and strengths: `PROPOSAL.md`.
"Now" was read from the exports of his present parts; the files' hashes are still the recorded ones (`data/cad_sync/derived.json`, checked 1 January).
Dimension names come from the edit scripts of December. Where the name was never recorded the table says "read it": the place and today's value tell which one it is.
Method: `docs/cad/sketch_method/EDITABLE.md`; correct his sketches and depths, add a feature only where marked **new**.

## 1. Front limb holder, `FrontLimbHolder`
Part axes: outer face z 0, riser side +z. Both sides of the bow use the same part.

| What | Dimension | Now | New |
|---|---|---|---|
| Plate | `Plate_T@Boss-Extrude1` | 6.0 | **7.0** |
| Seat and arm pockets (from the inner face) | `D1@Cut-Extrude1`, `ArmPocket_Depth@Cut-Extrude3` | 1.5, 3.3 | same. Middle becomes 5.5, arms 3.7 |
| Two screw holes, x 0, y ±4 | diameter, read it | 4.1 | **3.2** |
| Two stud holes, x ±18, y 0 | diameter | 3.1 | same |
| Four countersinks, outer face, one sketch, **new** | `Csk_D`, 90 degrees | - | **Ø6.4** at the face |

Volume: 2816.0 -> **3580.2 mm3** (`python -m docs.screws.sizes`, from his STEP: plate +777.6, smaller screw holes +56.8, four countersinks -70.2). Another number means something else moved.
Left: 3.9 under the screws' cones, 2.05 under the studs', 1.6 between the two middle cones, 1.3 to the plate's edge.

## 2. Limb cushion, `LimbCushion`
**The printed part doesn't change** (this corrects the proposal, which had the stud's neck shorter). The stud's flat shoulder is Ø4.4, so it meets the cone 0.65 above the
hole's edge: 2.05 + 0.65 = 2.70, and `Neck_L` 2.8 leaves the same 0.1 of play as today.
- After the stud is pulled through, its nose is cut flush: 0.85 to 0.9 of head stays.
- That head holds about 85 N in shear (hand, 10 MPa assumed for the TPU); the cushion weighs 2.6 g, so it only keeps it from falling out.
- CAD: one **new** configuration `Fitted` with `Head_L@Sketch_Stud` 3.5 -> 0.85 and `Tip_R@Sketch_Stud` 1.3 -> 2.0, used in A. Riser. The print comes from the present one.

## 3. Riser, `RiserStock` (Left and Right follow)
| What | Dimension | Now | New |
|---|---|---|---|
| Two front holes, tap drill | `D2@Sketch9` (check that it drives both circles) | 3.3 (M4) | **2.5 (M3)** |
| Their depths | `FrontHole_Deep@Cut-Extrude4`, `D1@Cut-Extrude5` | 6.0, 6.0 | same: the M3 goes 4.7 in, full thread to 5.0 at least |

The rear holder's two M4 holes and the 10 mm pin hole don't change.

## 4. Rear limb holder, `RearLimbHolder`
Part axes: joint y 0, outer face y 4.5.

| What | Dimension | Now | New |
|---|---|---|---|
| Outer face, 1.0 further out | `Height@Sketch_Profile` (`Lip_Depth@Boss-Extrude2` follows by its equation) | 6.0 (10.35) | **7.0** (11.35) |
| Recesses under the heads | `D1@Cut-Extrude2`, measured from the outer face | 1.0 | **2.8**: seat at y 2.7 |
| Their width | `Head_D@Sketch_Heads` | 7.5 | **7.7** |
| Edge breaks, outer rear round, holes Ø4.3, pin hole | - | - | same |

Trap: recess depth, `Plane1` and `Height` may hang on each other. Check the seat (y 2.7) and the face (y 5.5) on the solid, not the numbers typed in.
The joint, lip and limb side must not move. Section area at mid height 2213 mm2, so the 1.0 mm adds about 2213 mm3 before the deeper recesses.

**Pin:** 10 x 12 -> **10 x 12.5**, still cut from 10 x 16. Inner end where it is; cut end flush with the holder's new face.
In A. Riser the mates `HolderDowel1/2_OutOfFace` go 0.5 -> 0, in Load and Preload.

## 5. Front of the bow body
Upper front hole, part x -18.0, y 246.187 (frame B 10.3, 18.0). Lower hole (pin) unchanged. Stack 25.0.

| Part | Now | New |
|---|---|---|
| Left outer plate `SliderBody_OutPlateV2` | Ø3.2 | Ø3.2, **new** countersink 90 degrees, **Ø6.2** at the outer face |
| Front lock, two spacers, two middle plates | Ø3.2 | same |
| Right outer plate `MirrorSliderBody_OutPlateV2` | Ø3.2 | **M3, drill 2.5, through** |

Trap: the right plate is a mirror of the left one, and all plates take the hole from `D1@FrontBolts` in `SliderBody_SlotMaster`. Don't change that number: it would shrink the hole in all seven parts.
The mirror needs the small hole, so the left plate's file carries it: Ø2.5 in a base configuration that the mirror takes, Ø3.2 and the countersink in the one the bow uses.
If the mirror can't take a configuration: head on the right and thread on the left does the same job (the mirrored part then only loses metal). Record it; the picture he saw has the head on the left.

**In the shop:** the six plates are drilled in one stack. Drill this hole 2.5 through all of them, tap the right outer plate M3, then open the other five (and lock and spacers) to 3.2.

## 6. Screws in the assemblies
| Where | Out | In |
|---|---|---|
| A. Riser, front holders | 4 x `M4x10` | 4 x M3 x 10 countersunk (new file), head's top 0.2 under the face |
| A. Riser, rear holders | 4 x `M4x8` | 4 x M4 x 10 low head DIN 7984 (new file): head 7.0 x 2.8, top flush |
| A. Slider | `M3x25-1`, its M3 nut | M3 x 25 countersunk (new file), top and tip flush |

Expected: limbs, cushions' bases, riser and posts don't move; front holders' outer faces 1.0 out; rear holders' outer faces 1.0 out.

## 7. Lines of the lists, to change with the CAD
`docs/procurement/screws_from_kits.csv` (order H, prices read 1 January, VAT included, stock not confirmed), then `SHOPPING_LIST.md` and the Excel list by their own path:

| Row | Now | New |
|---|---|---|
| K10 | M4 x 10 socket, 12.9, 4 | **M3 x 10 countersunk DIN 7991, 10.9**, 4, front limb holders, 1.5 N.m, threadlocker; buy 8 at 0.09 |
| K22 | M4 x 8 socket, 12.9, 4 | **M4 x 10 low head DIN 7984, 10.9**, 4, rear limb holders, 2.4 N.m twice, threadlocker wet the second time; buy 6 at 0.29. Never 8.8 |
| K07 | M3 x 25 socket, 3 | 2 (the lever's hand bar) |
| new | - | **M3 x 25 countersunk DIN 7991, 10.9**, 1, bow body, upper front, 1.0 N.m, threadlocker; buy 2 at 0.13 |
| K09 | M3 nut, 1 | out |
| F04, F05 (`shopping_list.csv`) | the counts of the rows above | M3: x25 socket 2, countersunk x10 4 and x25 1, no nut. M4: no x8, no x10 socket, low head x10 4 |
| P43 | pin cut to 12, 0.5 out of the face | cut to **12.5**, flush |
| P45 | rear holder 10.35 thick, front 6 | 11.35 and 7. Still out of the 12 mm plate: 0.65 to spare |

Also: `docs/trigger_hw/bench_sheet.md` (step 1 and 11: the countersunk screw instead of screw and nut; part 8, step 4: both holders' screws and torques; "never an M4 x 12" stays) and
`docs/mfg/MACHINING_NOTES.md` (pin hole through both parts: screws M4 x 10 low head), `docs/mfg/CUT_GATE.md` (hashes, figures, the stop put there on 1 January taken off).
**Press test: the limit stays 765 N at 1.10 mm.** The new holder would take 844 N (u 0.73), but the limb posts wait for the same test and were not looked at above it.
