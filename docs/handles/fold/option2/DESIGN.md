# Option 2: wood grip, metal bones

Two aluminium side plates ("bones") run from the folding pin to the butt. Wood fills the space between them and covers their outside. In the grip the bones show as two fine metal lines; at the neck they come out bare. Nothing is hung on the shape: the lock is a small ribbed pad in the wood, one each side.

| Down | Folded | The lock, left side taken off |
|---|---|---|
| ![](pictures/rear34_down.png) | ![](pictures/rear34_folded.png) | ![](pictures/lock_cutaway.png) |

Motion: `pictures/motion.gif` (whole bow), `pictures/lock.gif` (the lock at work). Today's rear end, same cameras: `../pictures/today/`. Solids: `option2_down.step`, `option2_folded.step`, `option2.glb`; every size has a name in `shape.py` (`DIM`), listed in `dims.json`.

**Good and bad**
- **Good:** as slim as a hand wants (28 to 30 mm wide, 47 today), no play in either position, nothing sticks out sideways, and pushing along the grip can't open it.
- **Good:** the metal carries every load, so the wood can be reshaped or replaced freely.
- **Bad:** folded, the hand that holds the grip can't reach the pad: the other hand opens it. Two bones, a hub and a sliding bolt are more machining than one solid bone, and the bolt needs grease (bare 7075 on 7075). If it is pulled before the click, it can slip (last 2.4 to 3.6 mm, see below).

## The bow's own design language, in five lines
1. **Curves:** long calm arcs (limbs, risers) meet short straight cuts; no wave without a reason. Here: one long curve down the back of the grip, straight neck.
2. **Edges:** milled plates with small even rounds, larger ones where a hand goes. Here: R3 on the neck, full ovals in the grip.
3. **Windows:** triangles with round corners and an even web between them, as in the riser. Here: two in each bone, hidden under the wood, for weight.
4. **Lines and joints:** parts sit flat on each other and run on from one to the next, black screws in rows. Here: the crown of the grip is flush with the cut face of the bow and three black screws follow the grip's axis; the base plate narrows downwards like the riser's foot.
5. **Materials:** bright aluminium carries, black is screws and limbs, wood is what you touch. The scalloped finger loop is the one playful shape. **No scallops here:** folded, palm and fingers swap sides, so they would press ridges into the palm.

## The hand
| mm | Today | Option 2 |
|---|---|---|
| Width | 47.1 | 28.4 to 29.5 |
| Depth, front to back | 36.3 | 38.6 to 43.7 |
| Around | 148 to 168 | 111 at the waist, 119 at both ends |
| Free length for the hand | 97.7 | 98.5 (a large hand is 96) |

- The range in HANDLE-ERGO is 95 to 117 around, so both ends are 2 mm over it. Shape 1 : 1.35 instead of 1 : 1.5. Both come from the depth that the bones and the pad need.
- **The shelf:** the crown swells from 29 to about 44 mm wide where it meets the bow (47 mm). Down, it takes the block's width into the grip; folded, it stops the hand that slides towards the hinge.
- Folded: 25 mm from a large hand to the bow, 63 mm to the arm's sweep, 13 mm to the limb holders sideways.
- **The cheeks above z -24 are not slimmed.** Four M4x30 cross bolts go through them and HandleMiddle, so a thinner cheek means other bolts and a new clamp. The crown hides the step instead.
- Fold angle 150 degrees: 130 to 165 feels the same, and another angle would buy nothing here.

## The lock: Thumb bolt, not the Button
The Button's ear is what sticks out behind the bow, and its rod needs a 12 mm bone in the middle of the grip. The catalogue's Thumb bolt (`pins_thumb-bolt`) leaves only two pads to see, and its two side plates are exactly the bones of this design. Nose, notches and springs are copied from it.

**One change to the card: the bolt's front ribs run on beside the hub.** On the card they start behind the hub, so the hub pushes on an overhanging nose and the grooves take 1.5 times the force right at their edge. Here the ribs reach past the nose on both sides of the hub, 3.5 mm deep instead of 2, so the hub presses between them. They start 3.2 mm in front of the nose, which spreads the load, and are 6.6 mm wide, a little narrower than the nose, so a normal cutter reaches everything from the two sides.

1. Push either pad 6 mm forward (about 30 N): the bolt leaves its notch. 2. Swing. 3. The bolt drops into the second notch: click.

- **Snug:** the nose is a 4 degree wedge. Down, it lifts the grip against the bow's cut face; folded, it presses the tail of the bones on two stop screws. It takes up 0.1 mm of wear.
- **It stays shut under load:** the wedge pushes the bolt out with 97 N at the cocking load of 23.6 N m, greasy friction holds 223 N. Jammed lever (35.2 N m): 145 against 332 N. Knock (55.4 N m): 229 against 523 N (hand calc., friction 0.08).
- **Hand sliding to the hinge with 105 N:** 28 N of it acts on the pad, in the closing direction. Skin drag the opening way is at most 3 N against a 15 N spring (hand calc.).
- **Slip zone, pulled before the click:** from 2.45 to 3.55 mm short at the grip end it holds at first and then lets go, from 0.75 N m up. Same down and folded; friction 0.08 to 0.3, corners broken 0.2 mm (0.1 mm: 2.5 to 3.3). Closer to home it holds the full pull. In the zone the bolt is still 4.6 to 5 mm out. The springs close it with 0.30 to 0.48 N m. All simulated with the catalogue's engine.
- **The mark:** yellow paint behind each pad is covered only when the bolt is home. Yellow seen = not locked.

## Strength
Knock 55.4 N m at the pin (400 N at the grip end, assumed, once). All parts 7075: limit 460 MPa for the knock, target u 0.85. Cocking is the same load path at 23.6 N m against the fatigue limit 338 MPa. CalculiX, the lock by real contact.

| Part | Knock | Cocking | Label |
|---|---|---|---|
| Bones at the lock, grip down | 207 MPa, u 0.45 | u 0.26 | simulated, one density |
| Bolt, grip down | 184 MPa, u 0.40 | u 0.23 | simulated, one density |
| Bones / bolt, folded | 164 / 179 MPa, u 0.36 / 0.39 | u 0.21 / 0.23 | simulated, one density |
| Base and hub, grip down | 272 MPa, **u 0.59** (highest) | u 0.34 | simulated, converged |
| Base and hub, folded, pressed on the bow | 219 MPa, u 0.48 | u 0.28 | simulated, converged |
| Bones at the over-folding stop | 152 MPa, u 0.33 | - | simulated, converged |
| Folding pin / three M6x20 | u 0.13 / 0.34 | - | hand calc., catalogue card |

- **Aluminium instead of steel for the bolt helps.** Same shape in steel: bolt 297, bones 303 MPa. The softer bolt spreads the pressure. The grip end gives 0.12 mm under the knock instead of 0.10.
- Highest contact pressure 670 MPa, a small spot at the ribs' front edge under the knock (before the last round). It may leave a mark there; it is not a wear figure.
- The older figures (bones u 0.87, bolt u 1.13) came from a fault in the model: the contact stopped 4 mm short of the ribs' front.

## Clearances (geometry, the finished 3D bodies)
- Arm's sweep: 22.2 mm to the base and hub, 27.6 mm to the folded grip (rule: 2 mm; the concept's Button had 3.2).
- No overlap above 0.5 mm3 locked, opening in tenths, or swinging every 5 degrees, except the 8 mm pin and the 6 mm stud drawn in holes of their own size. The bones clear the bow by 0.58 mm from 3 degrees on.

## Making it
| Part | Material | Set-ups |
|---|---|---|
| Base plate and hub, one piece | 7075 | 3 |
| Two bones, left and right | 7075 | 2 each: groove side, then the outside with a ball end mill |
| Bolt | 7075 | 2, plus the round between ribs and nose from the front end |
| Two pads | 7075 | 1 each |
| Core and two outer woods | maple | 2 each |

**Custom steel parts: none** (Gabriel 12-24). Every steel piece is bought as sold and none has to be shortened.

12 set-ups in metal, 6 in wood. Bought: dowels 8x24 (folding pin), 6x26 (stud) and 5x20 (springs), two springs of 7 N, M6x20 (3), M5x20 (3), M5x8 set screws (2). Mass 336 g in for 343 g out.

**Inside corners** (read from the export by `corners.py`: no sharp upright corner in any milled part, metal or wood):

| Part | Radius in the corners the cutter goes round |
|---|---|
| Bones | groove R1.9 in front, R3 at the back; R0.8 along the groove's floor; windows R5; outline R4 to R15 |
| Bolt | R1.1 in the spring slot and between ribs and nose, R2 where the back ribs start, R3 in its waist |
| Base and hub | notches R1.9, corner under the thicker top R8, R4 beside the hub's foot, R1.2 where the back is cut free of the bow |
| Core | bolt room R3 (12.3 mm deep, a 5 mm cutter from both sides), windows R5, R2.6 where it fills the neck |

- **Where the hub runs into the base plate: R2.5 at the top and at the back of the plate's bottom, shrinking to R0.8 between.** The turning bones pass there 0.2 mm beside the hub and 0.5 mm off the plate, so more would touch them. Ball end mill.
- Left as the cutter's own corner (floor against wall): the seats of the M6 heads, the foot of the bolt's ribs (the bones slide right on it), the step in the bones where the outer wood starts, the 0.1 mm step on the back of the base.

**Grease is part of the design.** The bolt slides in 7075 grooves and its nose in the 7075 hub, both bare. Dry, aluminium tears on aluminium. Put paste grease (MoS2 or similar) on the ribs, grooves, nose and notches, break the edges, and look for scoring at each cleaning. The bolt slides under its springs only (15 N); the big forces come when it is home and still. Wear is not simulated.

## Still open
- Set both stop screws with the bolt at its drawn depth so that they touch together within 0.1 mm, and mill the two bones' stop faces in one clamping. Then dowel the base: 0.3 mm of slip would eat the wedge's reserve.
- Bolt nose and the loaded edge of each notch stay sharp (0.2 mm at most). Glue the folding pin.
- Springs are not chosen. A hard swing that bounces is not tested. Thumb reach and the 119 mm ends need a wooden mock-up.
- Folded, the front corner of the crown points down: break it 1 to 2 mm in the CAD.
- The 400 N knock is assumed, as in the concept.
