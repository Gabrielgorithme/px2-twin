# BOLT-G design for CAD-E: BoltGuide option R and the BoltHold arm (replaces the BoltSpring)

Frame B (x forward, y left, z up), mm, deg. **CAD** = read from the 2026-11-30_v1 export meshes or the 2026-12-04
mesh set; **assumed** = BOLT-G design value. Study and checks: `docs/handoffs/BOLT-G.md`; geometry code
`px2_twin/sims/bolt/guide_g.py`; arm check `docs/cad/BOLT-G/hold_arm_check.py`.

CAD-E draws **option R** unless Gabriel picks S (handoff, Decisions). S is section 4: it only adds one cut to
today's BoltGuide.

## 0. What changes on which part

| part | change |
|---|---|
| `BoltGuide.SLDPRT` | option R, section 1: top cut down behind x −24.0, trough R3.00, square lugs, vertical rear end. Same envelope, same place, same tilt. Material stays 6061-T6 |
| `SliderBody_MidPlateV2` and its mirror | the two lug pockets on the inner face get a dog-bone relief at their two bottom corners (section 2). Nothing else |
| `BoltSpring.SLDPRT` | no longer used. Suppress it in PX2 (Preload and Load) and in A. Handles. Never delete the file |
| new `BoltHoldArm.SLDPRT` | 7075-T6, 3.0 plate, section 3.1 |
| new `BoltHoldBracket.SLDPRT` | 5052-H32 sheet 2.5, one bend, section 3.2. Uses today's 3 M3x8 countersunk screws and Tensioner holes |
| bought | Ø2x8 and Ø2x6 ISO 8734 dowels, M2x4 set screw (cone point), DIN 6799 e-clip for Ø2, torsion spring (section 3.3) |

## 1. BoltGuide, option R

Keep the part's coordinate system and its mates. The bar is straight and lies tilted at 0.1743° in the
assembly (floor slope 0.003043, from the MidPlateV2 pocket heights): every height below is measured from the
**bar bottom** in the part. B values are at the Load pose.

- **Bar**: unchanged. Length 156.15 (B x −172.146 to −15.993), width 6.80 (|y| ≤ 3.40), bottom = today's.
- **Trough**: R **3.00** (Ø6 ball-nose along x, tool along z) instead of R3.568. Its bottom line is today's
  trough bottom: **2.61–2.64 above the bar bottom** (CAD sections). In B: z 23.5543 + 0.003043 x, unchanged.
  Design intent: the bolt axis does not move.
  **Correction (BOLT-NOCK, 2026-12-11):** that line is a fit through sections at x −165…−25. The CAD trough at the
  front of zone A (x −12.8) is **0.053 higher**: a Ø5 rod on the line overlaps it by 10.49 mm³ (BOLT-VANES D10,
  bisection 0.0525…0.0528, measured). The bolt's rest line, where the bolt axis really sits, is therefore
  **z 23.6073 + 0.003043 x + 2.5** (axis at the latch rear face x −181.635: 25.5546, the CAD Load pose). The twin draws
  the bolt on it (bolt sim `display_pose`, `design.BOLT_REST_DZ`); BAL-08's nock checks stay on the fitted line
  (docs/handoffs/BOLT-NOCK.md D4).
- **Zone A (string path)**, from the rear end to **B x −24.00** (148.15 from the rear end along the bar):
  the top face is one plane across the full width, down to **0.30 above the trough bottom at the rear end**,
  falling in a straight line to **0.15 above it at x −24.00**. In B: z 23.330 at x −172.146, 23.631 at x −24.0.
  Only a 0.15–0.30 deep strip of the trough is left (edges at |y| 0.94–1.31). Dimension it as two heights above
  the trough bottom at the two ends of the cut.
- **Zone B (front cradle)**, x −24.00 to the front end (8.0 long): today's wall top, **1.84 above the trough
  bottom** (B z 25.31–25.34). The step at x −24.00 is a vertical face across the full width. Break its top edge
  0.3×45°.
  - Do not raise zone B. The carriage SliderSpacer's stow swing passes 0.48 above it (lowest z 25.83, CAR-W
    kinematics).
  - Do not move it rearward. The string reaches x −27.14 at the nock in a dry fire (DRY-PAST, case C), so its
    front surface is at −25.64. The margin is 1.64.
- **Rear end**: vertical (tool along z) at today's x −172.146 at |y| 3.40. Keep today's plan-view concave arc
  **R4.68 centred at B (−175.27, 0)**: its purpose was not found, so it is kept. Today's slanted rear face goes
  away. The new bottom-rear corner is 1.09 from the NutV2 swept circle (r 13.44 about B (−185.99, 16.0)).
  Today that gap was 2.73.
- **Lugs** (replace today's tabs): **3.05 (x) × 0.50 (y, |y| 3.40–3.90)**, from the bar bottom to **B z 23.00**.
  Same place as today's tabs: centres B x **−167.097** and **−35.669** (5.05 and 136.48 from the rear end). They
  are square in x-z, cut through from the top. Their plan-view root corners (lug end against the bar side) get a
  **dog-bone relief R0.6** (Ø1.2 tool) into the bar side, 8 in all. The MidPlateV2 pocket edges are square
  there.
- **Machining** (rule 22a): one set-up, part upright, tool along z. Profile through (lugs, concave rear arc,
  reliefs), zone A plane, zone B step, trough with a Ø6 ball-nose. There is no internal plan corner under R0.6:
  the arc meets the sides at external corners. Today's part needed a second set-up for its tabs' rounded x-z
  corners.
- **Mass** 8.1 g (today 9.3 g, CAD 9.34).
- Fixing: dropped into the two MidPlateV2 pockets as today, 0.10 per side in y. Every load on it pushes it down
  (floor peak 3.8–5.8 N, foot 1.54 N; handoff). Optional: a drop of retaining compound on each lug so it stays put
  when the crossbow is upside down without a bolt (its weight is 0.08 N). Nothing structural relies on it.

## 2. MidPlateV2 pockets (both plates, both pockets)

Today each pocket is a U cut from the inner face, 3.05 wide, 0.40 deep (|y| 3.50–3.90), open at the top. Its
floor is at the bar bottom, with **R0.9 bottom corners** (CAD section at |y| 3.7).
- Replace the two R0.9 corners with **dog-bone reliefs**: Ø1.8 circles through the square corner of the lug
  (same Ø1.8 tool as today). Done in the pocket's own sketch: edit the sketch, don't add a feature.
- Floor, width and depth are unchanged, so the guide sits exactly where it sits today.
- Check the relief walls: the pockets sit in the plate's top strip, z 19.1–23.0. The relief adds 0.37 at each
  corner, so the wall under the floor stays ≥ 0.9 (CAD-E: measure, list it in the change log).

## 3. BoltHold (replaces the BoltSpring; options R and S)

Why it exists: today's BoltSpring never touches the bolt (0.68 gap). It also sits in the carriage's path: the
SliderSpacer overlaps it by 16.9 mm² (x-z) at the rear stop. Anything fixed above the bolt is in that path, so the
hold-down is an arm that the carriage lifts out of the way.

### 3.1 BoltHoldArm (7075-T6, 3.0 plate, x-z profile, tool along y; at |y| ≤ 1.5)
- Pivot hole **Ø2.0 H7** (drill 1.9, ream) at **B (−206.00, 35.50)**, boss R3.0.
- Arm body: **z 33.30 to 36.30** (underside 0.42 over the SliderSpacer top, 32.88), from **x −209.50** (tail) to
  **x −154.80**.
- Foot, under the body:
  - pad **R3.0** in x-z, lowest point at **B (−162.635, 27.709)** when the arm rests on its stop;
  - **45° ramps** front and rear, tangent to the pad, up to the body underside (x −169.47 to −155.80);
  - **R1.1** where the ramps meet the body underside.
  - Design intent: the pad's lowest point is **19.0 ahead of the tang's rear face at the latch** (B x −181.635),
    1.0 ahead of the tang-to-shaft step, and **0.15 above the tang top** (27.559) when the arm is on its stop.
- Tail stop: an **M2 tapped hole along z** through the body at x −208.50 (drill on the drill press after the
  profile). An M2x4 cone-point set screw in it bears up against the stop dowel.
- Edge breaks R0.2 on the pad and ramps.

### 3.2 BoltHoldBracket (5052-H32 sheet 2.5, one bend)
- Base on the Tensioner top (z 23.0). Same footprint and the same three countersunk M3 holes as today's BoltSpring
  base: B (−221.15, 0), (−212.49, ±5.0). M3x8 countersunk screws, unchanged.
- Ear: a tongue cut on three sides in the base, bent up 90° (inside R2.5). It stands in the x-z plane at
  **y −6.0 to −3.5**, x −209.5 to −203.0, top z 40.0. Extend the base outline if the flat tongue needs room. The
  Tensioner top is free there (x −250 to −181, |y| ≤ 35).
- In the ear:
  - the pivot dowel **Ø2x8**, pressed in at B (−206.00, 35.50), axis along y, through the spring and the arm, with an
    e-clip at y +1.7;
  - the **stop dowel Ø2x6** at B (−208.50, 38.00).
- 0.2 washer gaps between the ear, spring and arm.

### 3.3 Torsion spring (bought)
- Music wire Ø1.0, mean Ø5.0, 3 coils, on the pivot pin between the ear and the arm (y −3.4 to −1.6).
- One leg hooked in a Ø1.2 hole in the ear, the other on the arm's top edge. It turns the foot down.
- Torque **66 N·mm with the arm on its stop** (foot **1.50 N**), rate **3.7 N·mm/deg**, 92 N·mm at the largest
  lift (6.85°).
- Wire stress at 92 N·mm: about 0.94 GPa (32 M / π d³ with K 1.0). Pick a spring rated for it.

### 3.4 Setting on assembly
1. Bolt out. Put a 0.15 feeler on a bolt tang top, or on a 4.00 gauge block on the trough floor at x −162.6.
2. Turn the set screw until the pad just touches it.
3. Lock the set screw with a drop of threadlocker.

## 4. Option S, if Gabriel picks it instead

- **BoltGuide**: today's part, tabs and trough R3.568 kept. One more cut: zone A as in section 1, the same plane
  0.30 → 0.15 above the trough bottom up to x −24.00. Zone B, the tabs and the slanted rear end are unchanged.
  Two set-ups as today: rounded tab corners from the side, trough from the top.
- **MidPlateV2**: unchanged.
- **BoltHold**: as section 3.

## 5. Checks for CAD-E after drawing

- Interference 0, bolt seated (B250: Ø5 shaft on the floor, rear face at x −181.635) and string latched:
  - guide vs both strings and cables, at Preload and Load;
  - arm vs string;
  - arm vs NutV2 at 0° and at its open angles;
  - lugs in the MidPlateV2 pockets.
- The string at brace clears zone A by ≥ 0.25. Design: +0.29 with the CAD's Ø3 string; the served cord, 2.67–2.85,
  adds 0.08–0.16.
- Carriage (move A. Slider's carriage along its stroke, or check by sections):
  - arm body to the SliderSpacer ≥ 0.4 at full draw and at the rear stop;
  - heads to the guide at |y| 3.40 ≥ 0.50;
  - stow swing to zone B ≥ 0.45.
- `flat_mill_check` on BoltGuide (tool z), BoltHoldArm (tool y) and both MidPlateV2.
- Mates: guide lugs coincident with the pocket floors and walls (as today's tabs). Arm concentric to the pivot dowel,
  angle limited by the stop (or fixed at its stop angle in Load and Preload, like a pose). Bracket on the
  Tensioner top with the three screws. Frame grounded (CAD-GND).
