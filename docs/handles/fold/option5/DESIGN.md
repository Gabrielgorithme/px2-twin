> **Not finished (12-25, session 1).** The lock's contact edges are over the strength target. Not to be shown as final.

# Option 5: your wood grip on two bones, folding on the swing links

The grip, wood and two visible bones of option 2. They now fold on the catalogue's Swing links: the bones are the links' own handle plates. Push the thumb lever, swing, it clicks.

Picture: `docs/cards/HANDLE-DESIGN-5_handle.png`. Solids: `bodies.py` writes `option5_down.step`, `option5_folded.step` (and `.glb`); they are committed when the shape is final. Every size has a name in `links.py` (`DIM`) and `knurl.py` (`K`), listed in `dims.json`. Results: `numbers.json`, `loads.json`, `fe.json`. **Nothing is in the CAD.**

**The one idea:** the layers of the card are swapped. The short link runs in the middle, the two long links outside. The short link's pins cross the long link when it swings, so on the card they had to be four stubs, each held on one side. Here they are two plain dowels right through, held on both sides, and the long links keep them in.

| Layer, mm from the middle | Part |
|---|---|
| 0 to 4 | short link, key rod, wooden core |
| 4.2 to 9.2 | ears of the bow piece, bones |
| 9.4 to 14.4 | long links with the cam, key's ends, thumb lever (left), outer wood |

## The card's weak points
| Weak point | Card | Here | Cost or gain |
|---|---|---|---|
| Width at the links | 28.8 mm, 33 over screw heads | **28.8 mm everywhere** (grip 28.4 to 29.5) | No screw heads: pins B, B0 are bonded in the long links |
| Metal parts / set-ups | 11 / about 20 | **8 / about 16** (option 2: 6 / 12) | Key and rod are one part, lever and crank too; one long link more |
| Stubs 0.2 mm beside the long link | four stubs | **none** | Two 8x18 dowels held on both sides; the long links stop them from coming out |
| Play at the grip end, 0.01 / 0.02 mm slack per pin | 0.2 / 0.4 up-down, 0.13 / 0.26 sideways | 0.2 to 0.23 / 0.4 to 0.5, sideways 0.16 / 0.32 | Same up-down (four pins stay four pins); sideways a little worse, the pins' supports are 18.4 mm apart instead of 22.4 (hand calc.) |
| Short-of-home band, grip down | 3 to 5.6 mm (2.25 to 7.75 with this check's engine) | **2.75 to 5.75** | Sharper key corner (R0.5), more of the horn used; folded 1.0 to 3.25 instead of 0.75 to 4.75 |
| Mass | 390 g without wood | **347 g without wood, 401 g with it** | What goes away weighs 343 g, option 2 336 g with wood: this one is about 60 g heavier |

In the band the lock can hold at first and then let go. Rule: swing until it clicks, tug, then cock. Cocking itself presses the folded handle onto its seat, the key carries nothing then.

## Swing links or Thumb ledge
| | Swing links (this) | Thumb ledge (backup, not drawn here) |
|---|---|---|
| Width | 28.8 mm | 27.5 mm |
| Metal parts / set-ups | 8 / about 16 | 7 / 12 |
| Mass with wood | 401 g | about option 2's 336 g (assumed) |
| Highest stress in the knock | **not at the target yet**, see Strength | u 0.75 (bar, neck), card |
| Play up-down | 0.2 to 0.5 mm | none: a 6 degree wedge takes it up |
| Play sideways | 0.16 to 0.32 mm | 0.25 to 0.5 mm |
| Pulled before the click | band 2.75 to 5.75 mm down, 1.0 to 3.25 folded; cocking pushes it home at first | band 2.4 to 3.6 mm |
| How it feels | thumb presses a lever down, 25 to 32 N over 13 mm; the grip swings in an arc clear of the bow | thumb pushes a small ledge forward, 30 to 43 N over 6.5 mm; plain hinge |
| Beside the bow | links and pins on show, like the arm and risers | almost nothing on show |

Whether the Thumb ledge version has to be drawn waits for the lock's last solves (see Strength). Its values are the card's (hand calc. and simulated there).

## The finish: your ball-mill passes
| | Value |
|---|---|
| Passes | two crossed sets, 45 degrees to the grip, 3 mm apart, ball end mill 3 mm, 0.6 mm deep |
| What is left | small square pyramids, tops 0.6 mm wide |
| Zones, each side | finger side and back, curved borders, a smooth band of 9 mm or more between them |
| Time | about 95 passes, 5 min a side, in the same clamping as the wood's outside (assumed: 800 mm/min, 2 s per lift) |

Tried against yours, by judgement and geometry (no grip test):
1. **Same passes, fading out over the last 3 mm: chosen.** No step at the border under the fingers and no cut-off wood pyramids that chip there. Same grip in the middle. The cutter only has to rise at each end. Yours stops sharp, which is right in aluminium and splinters in maple.
2. Passes that follow the curve of the grip: this grip is so straight that the squares turn by a few degrees only. Not worth the longer program.
3. Passes across the grip only: half the time, holds against sliding along, not against twisting. Dropped.

- **Smooth where:** round the lever and links (moving parts), 1.5 mm round the screws (no thin edge), and the band in the middle, where the folded grip lies in the palm.
- **Wood only, not the bones:** the bones' visible lines face forward and back, a cutter from the side can't reach them, and they carry the load. So no groove is in a stressed part.
- Where the grooves start the wood is at least 1.4 mm thick, and it lies on the bone. No groove is over a moving part.

## Strength
Knock 400 N at the grip end (assumed, once) = 55.4 N m; limit 460 MPa for 7075, target u 0.85. Cocking 23.6 N m, 25 000 times; limit 338 MPa. Worst of 72 directions for each part.

| Part | Knock | Label |
|---|---|---|
| Bow piece, grip down | 97 MPa, u 0.21 (was 349 before the foot was lowered and rounded) | simulated, one density, linear, shape before the last 2.6 mm lowering of the ears' top |
| Bow piece, folded, pushed back at the grip end (240 degrees) | 361 MPa, u 0.78, at the foot under the middle screw | simulated, one density, linear; second mesh open |
| Bow piece, folded, largest pull on the pins (35 degrees) | 304 MPa, u 0.66, one spot beside the pocket; 131 elsewhere | simulated, one density, linear; second mesh open |
| Bones beside the key slot, grip down | 358 MPa, u 0.78 (was 609 with a thinner strip and R1.5 corners) | simulated, one density, real contact |
| Bones, outer edge of the slot under the key | **551 MPa, u 1.20**, edge contact | simulated, one density, real contact |
| Cam of the long links, inner edge at the key's tip | **635 MPa, u 1.38**, edge contact | simulated, one density, real contact |
| Key, same place | **422 MPa, u 0.92** | simulated, one density, real contact |
| Pins | 220 MPa, u 0.20 of 1100 | simulated, one density |
| Short link beside its hole | 167 MPa, u 0.36 | hand calc., factor 2.5 |
| Lock folded: bones / cam / key | 130 / 166 / 116 MPa, u 0.28 / 0.36 / 0.25 | simulated, one density, real contact |
| Folded, largest pull on pin A (35 degrees) | open | |
| Cocking (the folded grip sits on its seat, the key carries nothing) | A0 1.2 kN, against 3.2 kN in the knock | hand calc.; stresses open |

**Why the edges are over:** the cam pushes the key 5 mm outside the bones, 2.3 kN a side. The key bends a little, so it presses the bones at their outer edge and the cam at its inner edge. The rest of these parts is at or under 0.78. The card's flat 2D solves could not show this.

## Room and motion (the finished 3D bodies, 45 poses)
- No overlap above 0.5 mm3 anywhere from down to folded, with the key held out by the cam, half pulled and fully pulled. Only the pins in their own holes show (same size, facets, up to 2 mm3).
- Least gap: bone to ear 0.27 mm, short link to bow piece 0.24 mm, bone to bow 2.2 mm once it has left its stop.
- Arm's sweep: 17.1 mm to everything folded (rule: 2).
- **Pinching:** from 22 degrees on there are 11.8 mm or more between bones and bow, 25 mm halfway: a finger comes out. In the last 20 degrees down, the top of the grip closes on the bow like any folding handle. Between the links the gap is 0.2 mm all the way: skin can't go in. Edges near the hand are rounded 0.8 mm.
- Large hand folded: 1.8 mm to the links, 29 mm to the bow, 48 mm to the arm. Down, the cam's back reaches 59 mm2 into a large hand's zone behind the web of the thumb. **Try it on a wooden mock-up.**
- **It is not opened by the hand:** the pad opens towards the butt. A hand sliding to the hinge (105 N) pushes it shut. A thumb dragged the other way gives about 5 N against 17 N of spring at the pad (hand calc., 10 N on the pad, friction 0.5).
- Key wedge 4 degrees: friction holds it up to 9 degrees even greasy (0.08).

## Making it
| Part | 7075 | Set-ups |
|---|---|---|
| Bow piece | from the solid | 4: two sides, bow face, screw side |
| Two bones | 5 mm plate | 2 each |
| Two long links | 5 mm plate | 1 each |
| Short link | 8 mm plate | 1 |
| Key with its rod | 8 mm plate | 3 |
| Thumb lever | 7.5 mm | 2 |
| Core and two outer woods | maple | 2 each, the finish included |

- **Bought, nothing shortened:** dowels 8x18 (2), 8x28 (2), 6x22 with M4 thread, 4x16; M4 screw; M6x20 (3), M5x20 (3); two springs 5 mm, 17 N seated and 25 N pressed (assumed, not chosen).
- Inside corners R1.1 or more in every metal outline (checked). Ream the holes of ears, bones and links in one stack: that is what sets the play.
- Bond pins B and B0 in the long links. Bare 7075 slides on 7075 at the key and cam: **grease it**, or it tears. Wear is not simulated.

## Still open
- Springs, thumb reach and the cam behind the hand: a wooden mock-up first.
- Folded, the front top corner of the bones points down: round it 1 to 2 mm in the CAD.
- The 400 N knock is assumed. A hard swing that bounces is not tested.
