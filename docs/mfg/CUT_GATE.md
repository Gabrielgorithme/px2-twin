# Can I cut it?

30 December 2026. Your CAD as saved today.

36 of the 65 pieces can be cut now. 29 wait: 26 for something you measure, 2 for something you buy, and the new Tensioner for a last check of ours and a thicker plate (2 January). The sunk screw heads are in the CAD since 1 January.

## Ready
**Bow**
- Riser halves (they carry the limbs) and the clamp that joins them. Their four front edge holes are M3 now (drill 2.5), not M4
- Rear limb holders (they press the limb roots down), once you have the 12 mm plate. The 10 mm pin hole only together with the riser
- Bolt guide (rail under the bolt). Cut it after the middle body plates
- Lever arms, the lever's middle arms, its hand bar
- Bolt hold arm and its bent bracket
- Front lock, front spacers
- The trigger's tiny release block, and the bushes of its stop bolt
- Cams, but **last**, and read the line on them first

**Folding handle**
- The three body parts, key, links, thumb lever, spacers, side woods and cheeks

## Waiting for you
| Do this | Time | Then you can cut |
|---|---|---|
| Measure the four limbs near the tip: thickness, width | 5 min | the four limb tip clamps |
| Measure the plate you want to use: 6.10 or more, or take 8 mm plate | 5 min | the two carriage plates (they pull the string back). |
| Check the nut's catch (the nut holds the string): key, 3 mm pin, feelers | 5 min | the sear (hook that holds the nut) |
| Measure the nut that holds your cutter. We planned with 19 mm | 5 min | the grip halves, and the piece behind the bow |
| Mill the test coupon: hole spacings and one small pocket | an evening | the six body plates, the trigger halves |
| Measure the first M3 countersunk screws you buy: head width, head height, depth of the hex hole. A head 6.0 wide and 1.75 high sits under the surface; the tallest allowed could stand 0.16 mm out at the limb holders, 0.26 at the body. Filing it down makes the 2 mm hex hole shallower | 5 min | the front limb holders, the countersink in the left outer body plate |
| Squeeze one printed limb cushion, read the push | an evening | the front limb holders, and the limb posts (posts the limbs press on) |
| Mill one 5.03 hole in scrap | same evening | the limb posts |
| Make and stretch both cables, measure them | an evening | the two cable knobs |

## Waiting for us
- **Tensioner** (cable bar, new shape in the CAD since 2 January). We still check the edge of its knob holes at the strongest dry fire. It also needs plate over 15 mm: see its row.

## Waiting for a parcel
- **Sliding tape** (Tyma): then the carriage spacer, cut to what you measure.
- **Two small springs for the handle's key**, not chosen yet: then the middle wood.

## Cams: your word, before you cut them
The string pulls on a small post on each cam. Your rule: 1.3 times stronger than it needs to be.
- It is at **1.35** (simulated), with every swing of the string counted.
- The simulation also shows very short spikes in the string. **If they are real: 1.18 to 1.25.** Not settled. Nobody has measured a shot.
- **Leave it:** still stronger than 5,000 shots need, but under your rule if the spikes are real. Look at the foot of the post now and then: a crack means a new cam.
- **Want more, the simple way:** shoot 250 grain bolts instead of 190. That gives 1.57, about 1.37 with the spikes. No part changes.
- **Want more in the metal:** a neck 3 mm wider together with a larger seat for the string (the neck alone was never solved). Already tried on the computer: about 1.3 times stronger there, 2 g heavier, and you'd see it.

Nothing else to decide.

---

# The details

**How to read the tables.**
- u = stress over what the metal can take. Target 0.85, broken or bent at 1.0. The cams have your margin of 1.3 instead, which is u 0.77.
- Every u is `simulated` on assumed loads. "Two meshes" = checked twice; otherwise one mesh, or a hand sum where it says so. "Dry fire" = one accidental shot without a bolt. The handle's loads are an assumed 400 N knock.
- The hash is the first 8 characters of the file's SHA-256 today. If a file's hash has changed, its row no longer counts.
- Plate = the thinnest that gives the part, `assumed` from its size. Clampings marked * are my reading of the shape, `assumed`; the others come from the machining notes and the handle's plan.
- "Cutter missing" = not in your Fusion library copy of 8 December. All reamed holes also need the reamer set (T01, on the tools list, not bought).

## Bow
| Part (what it is) | CAD file, hash | Pcs | Metal, plate mm | Clampings | Highest load level u | Cutter missing | Note | State | What unblocks it |
|---|---|---|---|---|---|---|---|---|---|
| Trigger's release block (tiny piece the sear roller rests on) | `TriggerReleaseBlock` 267a52c5 | 1 | 7075, 3 | 1* | 0.84 roller contact, 600 N latched (limit assumed); metal 0.40 | - | cut first: it is the gauge for its pocket in the coupon. Hole 1.10 | **ready** | - |
| Trigger halves | `TriggerLeft` 63227273<br>`TriggerRight` 41c5845f | 2 | 7075, 6 | 2 each* | 0.50, 600 N latched, two meshes | - | only from today's CAD: an old half touches the lever | **wait: measurement** | coupon (bench sheet 1), an evening |
| Sear (hook that holds the nut) | `Sear` df766676 | 1 | 7075, 12 | 2 or more* | 0.77, nose pin's hole, 408 N, fatigue, two meshes | - | 28 small steps: r 0.75 corner mill or a ball | **wait: measurement** | nut's catch height, before the nose pin's hole; 5 minutes with key, pin, feelers |
| Stop bolt's bushes | `EccentricBush` 1199f50b | 2 | 7075, 7 | 1* | 0.02, 200 N on the bolt | - | wall 0.8: light cuts | **ready** | - |
| Outer body plates | `SliderBody_OutPlateV2` d06e6395<br>`MirrorSliderBody_OutPlateV2` 793288fc (front screw sunk, 2027-01-01) | 2 | 7075, 2 | 1 each* | 0.78, cocking, fatigue; dry fire 0.70; edge beside the countersink 0.61, by hand | - | all six body plates drilled and reamed in one stack. **Upper front screw hole: 2.5 through the stack, not 3.2**; M3 in the right outer plate, 3.2 in the others after. Countersink in the left one, **Ø6.2 at most** | **wait: measurement** | coupon, same evening |
| Middle body plates | `SliderBody_MidPlateV2` 76ce64b9<br>`MirrorSliderBody_MidPlateV2` 69a98db2 (top edge under the cable bar redrawn, 2027-01-02) | 2 | 7075, 4 | 2 each* | 0.84, dry fire, web behind the guide's pocket, nine in ten | 1.2 mm mill for the guide's pockets; your 1 mm flat also fits (my reading: 1.1 deep, 2 of flute) | fold pocket 2.65 deep, never more; try the block magnet before unclamping. **Only from today's CAD: an old plate hits the cable bar** | **wait: measurement** | coupon, same evening |
| Rear spacer plates (between the middle plates) | `SliderBody_MidPlate2` e33c2fd1 | 2 | 7075, 3 | 1 each* | 0.39, latched 517 N, nut pin's hole, against fatigue, by hand from 131 MPa | - | same stack | **wait: measurement** | coupon, same evening |
| Bolt guide (rail under the bolt) | `BoltGuide` b03a073b | 1 | 6061, 10 | 1 | 0.68, slope's foot, dry fire | - | cut after the middle plates; take the lugs down until a 0.05 feeler goes in and a 0.10 doesn't | **ready** | - |
| Front lock (small piece at the front of the body) | `FrontLock` b2392e4e | 1 | 6061, 8 | 1* | 0.52, dry fire, its screw; body 0.51; upper bound | - | - | **ready** | - |
| Front spacers | `FrontSpacer` 5913811c | 2 | 6061, 3 | 1 each* | 0.04, screw clamp only | - | - | **ready** | - |
| Carriage plate, left (pulls the string back) | `PlateSliderV3` eb93ba3d | 1 | 7075, over 6.10 | 2* | 0.62, cocking, fatigue, two meshes | - | r 0.75 corner mill at the head's foot, 3.9 of flute; nothing sharper | **wait: measurement** | true thickness of the plate you want to use, 5 minutes: it must be 6.10 or more, else 8 mm plate |
| Carriage plate, right | `PlateSliderV3_M` 90e5ed56 | 1 | 7075, over 6.10 | 2* | 0.78, cocking, fatigue, two meshes | - | R1.0 foot with your 1 mm ball in steps; screw recess R0.30 as drawn | **wait: measurement** | same thickness |
| Carriage spacer | `SliderSpacer` 3aa59894 | 1 | 7075, 10 | 1* | 0.43, cocking, under the screw joint, by hand | - | cut last of the body, to the measured width | **wait: bought part** | sliding tape P60: its real thickness sets the width |
| Lever arms | `PlateArm` ecc1a788<br>`PlateArm_ M` 8b88cce4 | 2 | 7075, 15 | 2 each* | 0.69, pivot hole's edge, lever hard on its stop, two meshes | - | hinge hole blind, 3.3 deep; inner edge 0.3 round | **ready** | - |
| Lever's middle arms | `PlateMidarmV2` 6f53e94c<br>`PlateMidarmV2_M` 4e51e5c6 | 2 | 7075, 8 | 2 each* | 0.75 / 0.79, neck, lever slips from the hand | - | R1.0 scallop with your 1 mm ball in steps; break the neck's edge 0.2 to 0.3 (0.83 / 0.91 with the drawn sharp corner) | **ready** | - |
| Lever's hand bar | `ArmSpacer` 94cd4c0a | 1 | 6061, 10 | 1* | 0.01, hand pull | - | screw holes first, magnet pocket last | **ready** | - |
| Bolt hold arm (small arm that holds the bolt down) | `BoltHoldArm` e14e2e26 | 1 | 7075, 3 | 1 + hole* | 0.40, dry fire, by hand | - | - | **ready** | - |
| Bolt hold bracket (bent sheet that carries that arm) | `BoltHoldBracket` 0ff881e6 | 1 | 5052 sheet, 2.5 | 1, then bent* | 0.62, ear, 280 N | - | drill and countersink after bending | **ready** | - |
| Riser halves (carry the limbs) | `RiserLeft` 3e2bad7f<br>`RiserRight` 3c5bc850 (front holes M3, 2027-01-01) | 2 | 7075, 15 | 2 each*, edge holes on the drill press | 0.67, dry fire, both corners, two meshes; 0.80 ringing; 10 mm pin's hole 0.77 | - | post pins' holes in one clamping, under size, then 5H7; R6 corner as drawn. Four front edge holes: M3, drill 2.5, 6.0 deep | **ready** | - |
| Riser clamp (joins the halves) | `RiserClamp` 19e47f8a | 1 | 6061, 10 | 2* | 0.16, dry fire | - | - | **ready** | - |
| Rear limb holders | `RearLimbHolder` 3ddbba1d (1 mm thicker, 2027-01-01) | 2 | 7075, 12 (11.35 thick) | 2 each* | 0.72 ringing dry fire, two meshes; 0.67, shots, fatigue | - | 10H7 hole for the bought pin: opened through holder and riser together, screwed in place with its M4 x 10 low heads | **ready** | - |
| Front limb holders | `FrontLimbHolder` bbe33f6d (1 mm thicker, 2027-01-01) | 2 | 7075, 8 (7 thick) | 2 each* | 0.73, hardest cushion, 844 N, two meshes; 0.75 weakly tightened | - | needs M3 x 10 countersunk, 10.9 | **wait: measurement** | cushion press test: at most 765 N per cushion, pressed 1.10 mm; an evening |
| Upper limb posts | `TopCylLimbRetainer` 5346b8b0 | 2 | 6061, 25 | 2 each* | 0.77, dry fire, 1540 N | - | both pin holes and the M5 in one clamping, 5.03 | **wait: measurement** | cushion press test, then the trial 5.03 hole in scrap |
| Lower limb posts | `BottomCylLimbRetainer` a2e00513 | 2 | 6061, 25 | 2 each* | 0.74, dry fire, 1540 N | - | same; not the same part as the upper | **wait: measurement** | same two |
| Limb tip clamps, left | `LimbClamp` fee4c49b | 2 | 7075, 20 x 20 x 35 block | 2 + drill press | 0.66, shot and dry fire; small dent in a dry fire accepted | - | pocket 17 deep with 12 of flute: 0.5 steps; axle hole to a hand fit on the axle | **wait: measurement** | thickness and width of the four limbs near the tip, 5 minutes |
| Limb tip clamps, right | `MirrorLimbClamp` c36a9ba1<br>`MirrorLimbClamp1` a4b3957a (only its colour changed, 2027-01-01) | 2 | same | 2 + drill press | same | - | same. One of the two files sits in the folder `SDSliderTest` | **wait: measurement** | same |
| Tensioner (cable bar) | `Tensioner` 6bccc96a (new shape, 2027-01-02) | 1 | 7075, **16 or more** (part 14.99: 15 leaves nothing to skim) | 2, side hole on the drill press | 0.91, dry fire, upper edge of the knob holes, three meshes, accepted by you 2 January for this shape; corner at the mount 0.86 ringing; shots 0.49 | - | cutters, order and holding: `MACHINING_NOTES.md`, "The cable bar". Mill it before the knobs | **wait: our check** | knob hole's edge at the strongest dry fire and the loosest knob fit (BAR-TOP-LOAD); then a plate of 16 or more |
| Cable knobs (cables hook on them) | `CableKnob` eae1b5c2 (new knob, 2027-01-01) | 2 | 7075, 12 (part 9.9) | 2 each* | 0.80, dry fire, largest knob, 0.02 play | - | seven sizes, Ø19.6 to 22.0; same size both sides; spigot cut to its own hole, 0.02 of play at most | **wait: measurement** | length of your two cables, made and stretched; an evening |
| Cams | `LeftCam` abcaf9cf<br>`MirrorLeftCam` d41a0e8d | 2 | 7075, 10 | 2 each | shot: string post 0.74 with every swing counted (margin 1.35), 0.68 with one pull; dry fire 1.30 to 1.65: small permanent mark, accepted | - | your D6 R1.5 T-cutter, 3 mm ball, r 0.75 / 0.5 / 0.2 mills. Dot 4.0 x 0.6 on the string side | **ready** | cut last. Your word on the string post first, see the cam line |

## Folding handle
| Part (what it is) | CAD file, hash | Pcs | Metal, plate mm | Clampings | Highest load level u | Cutter missing | Note | State | What unblocks it |
|---|---|---|---|---|---|---|---|---|---|
| Grip halves | `HandleBoneLeft` 05107510<br>`HandleBoneRight` 9492227b (rear end longer, pockets for the soft strip, 2027-01-01) | 2 | 7075, 20 | 2 each | 0.72 left, 0.68 right (0.70, 0.65 on the finer mesh), solved on these saved parts | T11 long 4 mm | pin holes 8.02 to 8.03, with the bought 8 mm pin as gauge. Strip's pockets and key's slot: `MACHINING_NOTES.md`, "Folding handle". Print and try the soft strip first | **wait: measurement** | width of the nut that holds the cutter (planned with 19), 5 minutes |
| Bow piece (plate behind the bow) | `HandleBowPiece` 598c85de (rounded ends, clean skin, 2027-01-01) | 1 | 7075, block 50 x 45 x 40 | 3 | 0.47, handle folded and pulled back; 0.45 turned, at the model's own hold. Solved on this saved part, one mesh | T11 long 4 mm | slot 30 deep; same pin gauge. R2 low corner with a 3 mm ball: `MACHINING_NOTES.md`, "Folding handle" | **wait: measurement** | same nut width |
| Body middle (its hook holds the handle down) | `HandleMiddle` f97bbaf6 | 1 | 7075, 20 | 2 + shared top cut | 0.75 lip, two meshes | - | lip slightly round, 0.25 steps. The key can't settle on the lip's front edge: the 6.3 of one solve was the solver's mistake (simulated) | **ready** | - |
| Body halves | `HandleLeft` c52718f8<br>`HandleRight` ae7ef663 (clean skin, 2027-01-01) | 2 | 6061, 16 | 2 each + shared top cut | 0.25, by hand from 69 MPa solved for 7075, before the clean skin (53 mm3 less each) | - | top edge of all three cut in one go, bolted. Skin and hidden round: `MACHINING_NOTES.md`, "The clean skin" | **ready** | - |
| Key (locks the handle) | `HandleKey` c4a558f9 | 1 | 7075, 20 | 3 + groove | 0.77, two meshes | - | holds in one way only: pushed the other way under the whole knock, it comes back (simulated). The 2.9 of one solve was the solver's mistake | **ready** | - |
| Long links | `HandleLinkLong` 0de4e1c7 | 2 | 7075, 6 | 2 each + 1 tilted for the pair | 0.80, two meshes | - | tap M2.5 first, ream 8H7 last; screw holes at 36 degrees, within 2 | **ready** | - |
| Short link | `HandleLinkShort` 99fc6ea8 | 1 | 7075, 10 | 2 + 1 tilted | 0.71, two meshes | - | leave 0.2 on the flat, file at assembly | **ready** | - |
| Thumb lever | `HandleLever` 1759fd66 | 1 | 7075, 6 | 1 | 0.43, two meshes, shape of 26 December | - | part 5.8 thick | **ready** | - |
| Spacers | `HandleSpacer` 30010314 | 3 | 7075, 10 | 1 | not solved: clamped rings | - | 0.4 longer than the short link | **ready** | - |
| Side woods and cheeks | `HandleWoodLeft` b35355f3<br>`HandleWoodRight` 380e98cf (tip longer, 2027-01-01)<br>`HandleCheekLeft` a561f38a<br>`HandleCheekRight` 0ebddca4 (clean skin, 2027-01-01) | 4 | walnut | 1 each | no strength row: wood | - | side woods glued in while the half is clamped. Cheeks: leave 0.5, take down with the metal | **ready** | - |
| Middle wood | `HandleWoodMiddle` 37893404 | 1 | walnut, planed 8.2 | 1 | no strength row: wood | - | holds both springs; glued to the right half only | **wait: bought part** | the two key springs P52, not chosen: their size sets the rooms |

All the handle's metal and reamed parts also need its bought pins on the table. `HandleStock` is the master shape the two body halves are drawn from, not a part to cut.

## What to cut first
1. **Scrap first:** release block, then the coupon with it as gauge. The 5.03 hole in 6061.
2. **Body plates**, all six drilled and reamed in one stack. They set every hole of the trigger.
3. **Bolt guide**, its lugs fitted to the plates' pockets.
4. **Trigger halves, bushes, then the sear.** The nut check comes before the sear's nose pin hole. Test the latch in the loose plates.
5. **Carriage plates, lever, then the carriage spacer** to the measured body.
6. **Riser, its clamp, limb holders and posts.** Each post is tried by hand on its pins.
7. **Limb tip clamps**, to the measured limbs and the finished axle. **Tensioner**, then the knobs to the measured cables.
8. **Handle.** Body parts first, on the riser. Then the bow piece, links, key, grip halves. The short link's flat is filed last.
9. **Cams last.** Nothing else is fitted to them, they take the most work, and too much metal off the post or its groove can't be put back. By then your word on the post is known.

**Worth a cheap trial:** the coupon; the 5.03 hole; one limb tip clamp before the other three; one knob in 6061 for size; the pin staking (three punch dents, 5 kg) on scrap.

**Can't be repaired once cut wrong:** cams; middle body plates (guide's pockets, fold pocket); sear, after its nose pin hole; riser's reamed holes; limb posts over 5.04; the right carriage plate's screw recess; the pin holes in the limbs themselves.

**Can be saved:** bolt guide (new guide, not new plates), carriage spacer, knobs, short link's flat.

## Your bench list
- [ ] Limbs, near the tip: thickness, width. Pocket = thickness + 0.05 to 0.10, width + 0.10. Their edges must be round (R2.5).
- [ ] Plates in your box: thickness of each. The carriage needs 6.10 or more, the Tensioner 16 or more (it is 14.99 tall since 2 January).
- [ ] Nut's catch: `docs/trigger_hw/bench_sheet.md` part 1, step 4. K is the hex key's true size. K - 3.59 goes in, K - 3.49 doesn't.
- [ ] Cutter's nut: outside width. 19 or less: go. More: say so before the grip halves.
- [ ] Coupon: bench sheet part 1. Spacings within 0.03.
- [ ] Cushion: press one printed cushion as far as the bow does, 1.10 mm (0.87 at rest). Read the push. **765 N (78 kg) or less: go.** More: stop and say so.
- [ ] 5.03 hole, 4.6 deep: 5.02 goes in, 5.04 doesn't.
- [ ] Cables: `docs/strings/BUILD_STRINGS.md`, the knob table.
- [ ] When they arrive: long handle pins, chamfer 1.6 at most. Carriage screw's ring, 4.1 to 4.2 across. Block magnet, tried in both plates before you unclamp them.
- [ ] Is the r 0.75 corner mill in your drawer, with 3.9 of flute? You named it on 21 December, the library copy doesn't have it.

## Known and left as is
- **Tensioner, dry fire:** the upper edge of the knob holes, hidden under the knobs, reaches 0.91 of yield, about 0.96 at the cable band's top (scaled, not solved). You accepted it on 2 January. The corner at the mount reads 0.86 ringing, 0.90 if it rings 3 % off. No bend (simulated; `docs/handoffs/TENS-TOPO.md`).
- **Tensioner's underside** may lightly touch the body plates in a dry fire: the old bar sank 0.31 to 0.36 there. The new one has 0.27 to 0.31 of room over the plates as the slide moves; its own sink there was not read (simulated).
- **Cams, dry fire:** a small permanent mark at both posts, accepted. No bolts under 170 grains.
- **Cam bearing:** 1.04 of its rating at the hardest shot (simulated load on a catalogue figure), closed by you.
- **Middle and outer plates:** in the hardest single dry fires of the simulated crowd they pass 0.85, and two pass 1.0: middle plates 1.02 (worst of 30), outer plates 1.06 (3 of 60 over 1.0). They would bend a little there. The rule judges nine in ten (simulated).
- **Lever let go while the bow is held in a vise** bends the middle arm: hold the bow in your hands.
- **Folding handle, folded:** the key must be seated with marking blue, or the lock reads 0.89 (bench note, `docs/cad/HANDLE-EASY-CAD/changes.md`).

## Checks behind this page
- `python -m px2_twin.cad_stale`, 30 December 13:14: **clean.** 20 live files current, 6 pinned on purpose, 58 replaced ones, no open refusal, no frozen file changed.
- `merge_problems`: empty for all 26 live and pinned files.
- Your 212 SolidWorks files against today's read-back: all the same.
- **One hole in that list:** the lower right limb tip clamp, `SDSliderTest/MirrorLimbClamp1.SLDPRT`, sits outside the folders the read-back hashes. Checked by hand: same as when it was last edited on 28 December (7e96abde).
- Every machined part of the assembly is in the tables, with the same number of pieces.

## Where the load levels come from
| Part | Source |
|---|---|
| Tensioner (new shape) | `docs/handoffs/TENS-TOPO.md` |
| Cams, riser, rear holder, clamps, carriage spacer | `px2_twin/effort/rows.json` at the design loads; `docs/handoffs/SHOT-SWING.md`, `SHOT-RING.md`, `CAD-RESYNC-RISER.md`, `BOW-EDITS-CAD.md` |
| Release block, trigger halves | `data/fe_fields/manifest.d/TRIGGER-FIELD.json`, `BOW-FIELDS.json` |
| Sear | `docs/handoffs/SMALL-PARTS.md` |
| Bushes | `data/fe_fields/manifest.d/CAD-RESYNC-BOW.json` |
| Middle plates; outer plates | `docs/handoffs/PLATE-CAD.md`, `POCKET-RIM-CAD.md`; `DECK-HITS.md`, `docs/dryfire/guide_hold/README.md` |
| Rear spacer plates | `docs/established/FE-HANDLE.md` |
| Bolt guide | `docs/handoffs/GUIDE-LUG.md` |
| Carriage plates | `docs/established/CARRIAGE-TOOTH-CAD.md`, `docs/mfg/MACHINING_NOTES.md` |
| Lever arms; middle arms | `docs/handoffs/BOW-FIELDS.md`; `docs/established/EAR-AND-NECK.md`, `docs/handoffs/BOW-EDITS-CAD.md` |
| Hold arm, front lock; bracket | `docs/dryfire/hits/README.md`; `docs/established/EAR-AND-NECK.md` |
| Riser clamp | `docs/dryfire/rejudge/table.md` |
| Front limb holders; limb posts | `docs/screws/PROPOSAL.md` (front holders since 2027-01-01); `docs/established/FEWER-SCREWS.md`; `docs/handoffs/POST-SWING.md` |
| Cable knobs | `docs/established/BOW-FINER-CHECKS.md` |
| Handle: grip halves, hook, key | `docs/handoffs/HANDLE-LOOK-CAD.md`; `docs/established/HANDLE-LIP-CAD.md`, `HANDLE-KEY-SEAT.md`; `docs/handoffs/HANDLE-KEY-STATE.md` |
| Handle: links; bow piece; lever; body halves | `docs/handoffs/HANDLE-MILL-PLAN.md`; `docs/established/HANDLE-LOOK-CAD.md`; `docs/handoffs/HANDLE-DESIGN-1.md`; `HANDLE-GRIP.md` |

## Leftovers: paper to tidy, no part stops for it
Most of it was fixed on 30 December and is marked **done**. No part's state, number or hash above changed.

**Shopping list**
- P44, P46, P47 (the handle's plate and wood) still say WAIT for two tasks. Both are done, so the rows can go to "buy". **Done:** they no longer wait; you decide when to buy.
- P46 takes the bow piece out of 20 mm plate. It is 41 x 41 x 36: it needs a block, and no row has one. **Done:** row P61.
- P46 puts the handle's two body halves in 7075 plate. The CAD has them in 6061, on purpose (HANDLE-CAD-BODY, 27 December), and that holds. **Done:** row P62.
- No row for the bow's own metal: 7075 in 2, 3, 4, over 6.1, 8, 12, 15 and 20 mm, 6061, 5052 sheet 2.5. Look in your box first. Only P45 (12 mm, limb holders) is listed. **Done:** rows P63 and P64, price not read.
- No row for the limbs, the bolt's rod, the string cord, the iglidur slider pads of the carriage, or the filament for the limb cushions. **Done:** rows P65 to P69, price not read.
- P52 (key springs) not chosen. Still open.
- Prices not read: P10, P23, P27 to P30, P36, P45, P60, C01. Still open, and the new rows too.

**Tools list**
- The 0.6 mm ball mill for the right carriage plate is not on it. **Not needed:** Gabriel cuts the 0.3 round with his 4 mm R0.2 corner mill (12-30).
- Nor the 1.2 mm mill the notes ask for in the middle plates: your 1 mm flat should do (`assumed`, from its size).

**Notes that are behind the CAD.** None describes the swivel, the rear handle, the clamp caps, the four liners or the 5 mm spacers as if still there; they are only named as gone. But:
- `docs/handles/fold/mill/PLAN.md` still says "nothing is drawn" and "don't cut the two halves before" a second check. Both are done. Its bow piece and screw sizes are older too. **Done.**
- `docs/trigger_hw/bench_sheet.md` part 9 says its shapes hold "until those are in the parts". They are in. Parts 2 and 5 keep old passages marked "replaced". **Done:** corrected, old passages out.
- `docs/procurement/SHOPPING_LIST.md` says the CAD shows three M6 x 20 in the bow piece. It now shows two M6 x 18 and one M6 x 20. **Done.**
- `docs/mfg/MACHINING_NOTES.md` has no part for the riser, Tensioner, cams, posts, holders and knobs. Posts and holders are in the bench sheet, part 8. **Done:** a section for the riser and rear holders' shared pin hole, and a table of where the others have their note.

**CAD, names only**
- The woods are Teak in the CAD, walnut on the list. **Done:** noted on the list, CAD left as it is.
- Out of the bow but still in the folder: HandleSwivel, TopHandle, ExtLimbClamp, LimbClampSpacer, BackerBar7075, SearStopSleeve, TriggerSpringSupport. Don't cut those.
- `px2_twin/effort/rows.json` still names the swivel, the rear handle and the clamp spacer in its list of parts without a row. Its sear row is on the shape of 24 December (0.79 there, 0.77 on today's). Left: not a document.
