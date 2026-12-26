# Option 5: your wood grip on two bones, folding on the swing links

The grip, wood and two visible bones of option 2. They now fold on the catalogue's Swing links: the bones are the links' own handle plates. Push the thumb lever, swing, it clicks.

Picture: `docs/cards/HANDLE-DESIGN-5_handle.png`. Solids: `bodies.py` writes `option5_down.step`, `option5_folded.step`. Every size has a name in `links.py` (`DIM`) and `knurl.py` (`K`), listed in `dims.json`. Results: `numbers.json`, `loads.json`, `fe.json`. **Nothing is in the CAD.**

**The one idea:** the layers of the card are swapped. The short link runs in the middle, the two long links outside. The short link's pins cross the long link when it swings, so on the card they had to be four stubs, each held on one side. Here they are two plain dowels right through, held on both sides and bonded in the short link.

| Layer, mm from the middle | Part |
|---|---|
| 0 to 4 | short link, key rod, wooden core |
| 4.2 to 9.2 | ears of the bow piece, bones |
| 9.4 to 14.4 | long links with the cam, key's ends, thumb lever (left), outer wood |

## The card's weak points
| Weak point | Card | Here | Cost or gain |
|---|---|---|---|
| Width at the links | 28.8 mm, 33 over screw heads | **28.8 mm everywhere** (grip 28.4 to 29.5) | No screw heads: pins B, B0 are bonded in the long links |
| Metal parts / set-ups | 11 / about 20 | **8 / about 18** (option 2: 6 / 12) | Key and rod are one part, lever and crank too; one long link more |
| Stubs 0.2 mm beside the long link | four stubs | **none** | Two 8x18 dowels held on both sides; bonded in the short link, see "What keeps the pins in" |
| Play at the grip end, 0.01 / 0.02 mm slack per pin | 0.2 / 0.4 up-down, 0.13 / 0.26 sideways | 0.2 to 0.23 / 0.4 to 0.5, sideways 0.16 / 0.32 | Same up-down (four pins stay four pins); sideways a little worse, the pins' supports are 18.4 mm apart instead of 22.4 (hand calc.) |
| Short-of-home band, grip down | 3 to 5.6 mm | **3.0 to 6.0** | Not better: the horn's tip is rounder (R0.8) so that its edges can be rounded, which the strength needs. Folded 1.0 to 2.25 (`band.py`, the catalogue's engine) |
| Mass | 390 g without wood | **353 g without wood, 406 g with it** | What goes away weighs 343 g, option 2 336 g with wood: this one is about 70 g heavier |

In the band the lock can hold at first and then let go. Rule: swing until it clicks, tug, then cock. Cocking itself presses the folded handle onto its seat, the key carries nothing then.

## Swing links or Thumb ledge
| | Swing links (this) | Thumb ledge (backup, not drawn here) |
|---|---|---|
| Width | 28.8 mm | 27.5 mm |
| Metal parts / set-ups | 8 / about 18 | 7 / 12 |
| Mass with wood | 406 g | about option 2's 336 g (assumed) |
| Highest stress in the knock | u 0.76 (bones, slot round the key); contact spot 0.75, 0.83 at worst | u 0.75 (bar, neck), card |
| Play up-down | 0.2 to 0.5 mm | none: a 6 degree wedge takes it up |
| Play sideways | 0.16 to 0.32 mm | 0.25 to 0.5 mm |
| Pulled before the click | band 3.0 to 6.0 mm down, 1.0 to 2.25 folded; cocking pushes it home at first | band 2.4 to 3.6 mm |
| How it feels | thumb presses a lever down, 25 to 32 N over 13 mm; the grip swings in an arc clear of the bow | thumb pushes a small ledge forward, 30 to 43 N over 6.5 mm; plain hinge |
| Beside the bow | links and pins on show, like the arm and risers | almost nothing on show |

The Swing links hold the target, so the Thumb ledge version is not drawn. Its values are the card's (hand calc. and simulated there).

## The finish: your ball-mill passes
| | Value |
|---|---|
| Passes | two crossed sets, 45 degrees to the grip, 3 mm apart, ball end mill 3 mm, 0.6 mm deep |
| What is left | small square pyramids, tops 0.6 mm wide |
| Zones, each side | finger side and back, curved borders, a smooth band of 8.8 mm or more between them |
| Time | about 93 passes, 5 min a side, in the same clamping as the wood's outside (assumed: 800 mm/min, 2 s per lift) |

Close-up of both: `finish.png`. Tried against yours, by judgement and geometry (no grip test):
1. **Same passes, fading out over the last 3 mm: chosen.** No step at the border under the fingers and no cut-off wood pyramids that chip there. Same grip in the middle. The cutter only has to rise at each end. Yours stops sharp, which is right in aluminium and splinters in maple.
2. Passes that follow the curve of the grip: this grip is so straight that the squares turn by a few degrees only. Not worth the longer program.
3. Passes across the grip only: half the time, holds against sliding along, not against twisting. Dropped.

- **Smooth where:** round the lever and links (moving parts), 1.5 mm round the screws (no thin edge), and the band in the middle, where the folded grip lies in the palm.
- **Wood only, not the bones:** the bones' visible lines face forward and back, a cutter from the side can't reach them, and they carry the load. So no groove is in a stressed part.
- Where the grooves start the wood is at least 1.4 mm thick, and it lies on the bone. No groove is over a moving part.

## Strength
Knock 400 N at the grip end (assumed, once) = 55.4 N m; limit 460 MPa for 7075, target u 0.85. Cocking 23.6 N m, 25 000 times; limit 338 MPa. Each part at its worst of 72 directions.

| Part | Knock, coarser / finer mesh | Label |
|---|---|---|
| Bones, slot round the key, grip down | 341 / 344 MPa, **u 0.76** (351 on the finest cut-outs) | simulated, whole lock and cut-outs, converged |
| Key, the small spot where the cam presses, grip down | whole lock 309 / 294; cut-out 289 / 309 / 346 MPa, **u 0.75** | simulated, spot meshed 0.5, 0.36 and 0.16 mm, **not converged**: drawn on in a straight line to no mesh size it ends at about 376 MPa, u 0.82 |
| Cam at the same spot | whole lock 256 / 268; cut-out 254 / 290 / 342 MPa, **u 0.74** | same, about 384 MPa, u 0.83 |
| Bow piece, folded, pushed back (240 degrees), beside the middle screw | 254 / 244 MPa, **u 0.55** | simulated, linear, converged; the screws hold their seats in the mean. The seat's rim: 177 / 266, not converged (u 0.58) |
| Bow piece, folded, largest pull on the pins (35 degrees) | 306 / 291 MPa, u 0.67, one spot beside the pocket; 133 elsewhere | simulated, linear, converged |
| Bow piece, grip down | 112 MPa, u 0.24 | simulated, one density, linear |
| Bones and link at the pins, folded, largest pull on pin A | 165 / 117 MPa, u 0.36 / 0.25 | simulated, one density |
| Lock folded: bones / cam / key | 147 / 72 / 88 MPa, u 0.32 / 0.16 / 0.19 | simulated, one density, before the last 1 mm shift (7 % more load) |
| Pins | 220 MPa, u 0.20 of 1100 | simulated, one density, on the shape of session 1 (10 % more load) |
| Short link beside its hole | 167 MPa, u 0.36 | hand calc., factor 2.5 |
| Cocking, folded: bow piece's foot / beside the pocket | 169 / 115 MPa of 338, u 0.50 / 0.34 | hand calc.: the knock's solves scaled by the foot moment (23.9 / 44.8 N m) and pin force (1.20 / 3.21 kN) |
| Lever jammed, 120 N, once | 236 / 191 MPa, u 0.51 / 0.42 | same, 33.5 N m and 2.00 kN |

In cocking the folded grip sits on its seat: the key carries nothing. Stress in the lock stays under the yield limit even drawn on, but the pressure at that spot is about 820 MPa (simulated), around where 7075 starts to mark: a faint dent after a hard knock can't be excluded. Two solves with yielding did not finish, so its depth is not simulated.

**What brought the lock down from u 1.38** (the key bent and pressed on sharp edges): cam and key 3 mm further from the pin (3.92 kN instead of 4.65), the cam 0.5 mm wider and the key 1 mm longer (more contact), the key 10 mm high instead of 8, the bones' slot rounded R1 on its outer edge, the long links R0.8 on their inner edge. The last step (1 mm out, longer contact) took the key from 387 to 309 MPa and the bones from 376 to 341. Its cost: the cam's back is 1.5 mm further into the hand's side, and 3 g. On the bow piece the top of the ears is 1.6 mm lower: a 0.4 mm lip beside the middle screw's seat is gone (it stood at 451 MPa).

Tried and dropped: flanks of the key falling away at the tip, with a rounder cam edge (R1.5). The spot got better but the key turned in its slot and pressed on the bones' slot edge (411 MPa, u 0.89), and the short-of-home band grew by 0.5 mm.

In these lock solves pin B is not a body: the two holes are tied in the mean, as a round pin does. On the finer mesh six single points (up to 328 MPa) stand out on the flat bow side of the bow piece, along a seam of about 0.01 mm between two solids drawn flush; the first mesh has nothing over 140 MPa within 6 mm of it, so they are left out of the table.

## Room and motion (the finished 3D bodies, 45 poses)
- No overlap above 0.5 mm3 anywhere from down to folded, with the key held out by the cam, half pulled and fully pulled. Only the pins in their own holes show (same size, facets, up to 2 mm3).
- Least gap: bone to ear 0.34 mm, short link to bow piece 0.24 mm, bone to bow 2.2 mm once it has left its stop.
- Arm's sweep: 17.1 mm to everything folded (rule: 2).
- **Pinching:** from 22 degrees on there are 11.8 mm or more between bones and bow, 25 mm halfway: a finger comes out. In the last 20 degrees down, the top of the grip closes on the bow like any folding handle. Between the links the gap is 0.2 mm all the way: skin can't go in. Edges near the hand are rounded 0.8 mm.
- Large hand folded: 0.9 mm to the links, 29 mm to the bow, 48 mm to the arm. Down, the cam's back reaches 112 mm2 into a large hand's zone behind the web of the thumb. **Try it on a wooden mock-up.**
- **It is not opened by the hand:** the pad opens towards the butt. A hand sliding to the hinge (105 N) pushes it shut. A thumb dragged the other way gives about 5 N against 17 N of spring at the pad (hand calc., 10 N on the pad, friction 0.5).
- Key wedge 4 degrees: friction holds it up to 9 degrees even greasy (0.08).

## What keeps the pins in
The long links don't: they cover pin A0 only up to 30 % of the swing, and folded they are 1.8 mm beside it. Of pin A they cover 1 of 50 mm2 when folded. So **A0 and A are bonded in the short link** and turn in the ears and bones; B and B0 are bonded in the long links and turn in the same two parts.

- **Both ways, all the way:** the short link has 0.2 mm of room on each side, so a bonded pin can't move further than that. Its end then stands level with the ear at 9.2 mm; the long link's inner face comes no closer than 9.2. It can't catch, if the dowel is 18.0 mm or shorter.
- **Why glue is enough:** nothing pulls a pin out but friction, when the ears or bones slide or turn on it under load. The most that friction can do, against the glue alone:

| Glue used, u (friction 0.12 greased / 0.2 dry) | A0 | A | B0 | B |
|---|---|---|---|---|
| Cocking, 25 000 times (2.4 MPa) | 0.30 / 0.50 | 0.29 / 0.49 | 0.23 / 0.39 | 0.23 / 0.39 |
| Lever jammed, once (3.25 MPa) | 0.37 / 0.61 | 0.37 / 0.61 | 0.28 / 0.47 | 0.28 / 0.47 |
| Knock, worst of both positions, once (3.25 MPa) | 0.59 / 0.98 | 0.56 / 0.93 | 0.47 / 0.79 | 0.82 / **1.37** |

Hand calc. (`check.py`, `pins`); friction and glue strengths are assumed: Loctite 641, 6.5 MPa or more on steel by its data sheet, 2.4 as derated for the trigger pins, half of 6.5 for once on 7075. The load also presses the pin in its link, and that grip is not counted. **Dry, pin B's glue could let go in a hard knock: grease the ears and bones.**
- **Not checked:** the load bends the hole a little and can open the glue on its far side. That is why the pin ends are looked at: folded, both ends of A0 and A are in plain view.

## Making it
| Part | 7075 | Set-ups |
|---|---|---|
| Bow piece | from the solid | 4: two sides, bow face, screw side |
| Two bones | 5 mm plate | 2 each |
| Two long links | 5 mm plate | 2 each: both sides are rounded |
| Short link | 8 mm plate | 1 |
| Key with its rod | 8 mm plate | 3 |
| Thumb lever | 7.5 mm | 2 |
| Core and two outer woods | maple | 2 each, the finish included |

- **Bought, nothing shortened** but the two short dowels if they measure over 18.0 mm (the standard allows about 0.5 more, assumed): grind one end. Dowels 8x18 (2), 8x28 (2), 6x22 with M4 thread, 4x16; M4 screw; M6x20 (3), M5x20 (3); two springs 5 mm, 17 N seated and 25 N pressed (assumed, not chosen).
- Inside corners R1.1 or more in every metal outline (checked). Ream the holes of ears, bones and links in one stack: that is what sets the play.
- **Bond all four pins with Loctite 641** (on the trigger's list; comes apart cold with a punch): A0 and A in the short link first, B and B0 in the long links last. Degrease; glue in the link's holes only, none on the ears or bones; wipe the end that comes out; centre the pin, 0.2 mm under the face on both sides. Swing the parts now and then until it has set, so that no smear locks a joint. Then grease the ears and bones.
- Test it before use: press each end of A0 and A with 40 kg (400 N, a third of the cocking pin force; over a bathroom scale). It must not move. Later, fold and look: a pin end level with or above the ear or bone means the glue has let go, bond it again.
- Bare 7075 slides on 7075 at the key and cam: **grease it**, or it tears. Wear is not simulated.

## Still open
- Springs, thumb reach and the cam behind the hand: a wooden mock-up first.
- Folded, the front top corner of the bones points down: round it 1 to 2 mm in the CAD.
- The 400 N knock is assumed. A hard swing that bounces is not tested.
