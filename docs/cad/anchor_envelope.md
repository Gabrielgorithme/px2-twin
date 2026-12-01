# Cable-anchor envelope and limb width room (CAD-10, read-only)

2026-12-01, MSI, revision 2 (after audit CAD-10.1; CAD-02's full-draw placement added). Answers request CAD-1796089052 (STR-02). Frame B, mm. Data: `data/cad_snapshots/2026-12-01_anchor_envelope.json`. Tools: `data/cad_exports/tools/cad10/` (README gives the run order). The number tables of §1 to §3 are printed from the snapshot by `doc_tables.py`.

**Provenance.**
- Geometry is read from the CAD: meshes and Load/Preload poses of the export pack `data/cad_exports/2026-11-30_v1`. Nothing is measured. SolidWorks was not opened.
- Cam, limb and string poses between brace and full draw are `simulated` by the twin's `draw_force` with the STR-02 picks (branch task/STR-02 at c76c4d3). STR-02 is not audited and is in rework: its picks may move.
- Post size, clearance, pose margin and hole-wall rule are `assumed` (§3).
- **CAD-02's snapshot is merged** (`data/cad_snapshots/2026-12-01_asbuilt.json`) and is used:
  - its cam, string and CableKnob values are cited and agree with the pack meshes read here to 0.0012 mm (json `cad02_cited`);
  - its full-draw placement of the lever, midarm and carriage, and its pin paths, are in the envelope as keep-outs (§2b). That placement is derived from CAD geometry. It is not a SolidWorks solve, and it is one pose: nothing between stow and full draw except the front pin's travel along its slot.

![top view](anchor_envelope_top.png)

## 1. Answer

**B(−165, −15), max energy: not feasible.**
- It is 8.42 mm outside the envelope. The body plates of both sides stand on it and on its mirror point (OutPlateV2, MidPlateV2, liner), and so does the carriage at full draw with its front-pin hardware.
- Its cable crosses both body plate stacks and the BoltGuide at z 19.25–21.75, the bolt strip (|y| ≤ 3.4) and the other side's cable at the same z, in 288 of 288 states. It also crosses the carriage plate and the front-pin hardware at full draw. It passes 2.02 mm under the primary string.
- The nearest point that takes a post is B(−171.4, −20.5). Its cable still crosses the body.
- The nearest pair of points with a clean cable is **B(−171.5, ±21.0)** (0.5 mm grid), 36.6 mm away, with each post on its own cam's side. That is a different anchor and needs a new STR solve.
  - It is tight against the mechanism at full draw: the flange is 2.72 mm (+Y) and 0.64 mm (−Y) from the front-pin hardware.
  - Held like today's knob (screw, washer and nut down to z 6.4), an R 7.5 column there overlaps the rear-pin dowel end by 0.82 mm on −Y. So nothing may hang below z 9 on that side.
  - The first revision gave B(−165, +22.5). At full draw the front-pin dowel is inside that post's flange.

**B(−115, 45), max fill: in free space, no carrier.**
- It is 7.41 mm inside the envelope, 4.41 mm inside with the pose margin. The flange is 7.90 mm from the nearest cam or clamp footprint and 3.67 mm from the limb footprint in XY.
- Its cable is clean in all 246 states: no static part, no bolt strip, no other cable, no primary string. It passes 2.28 mm above the lower limb, 7.32 mm below the upper one, and 6.96 mm (XY) from its own tip clamps.
- At full draw the mechanism is 45.2 mm (+Y) and 42.7 mm (−Y) from the flange.
- Nothing is there to hold it. It needs a new bracket from the OutPlateV2 outer face, 32.5 mm away.
- The bracket's seat on that face is narrow: the front-pin hardware runs along the front slot at z 14.0–20.0 and stands 3.0 mm (+Y) and 9.0 mm (−Y) proud of the face. Above the slot, 3.0 mm of rail is left (z 20.0–23.0). Between the slots, z 9.0–14.0 (§3).
- **Do not treat it as buildable yet.** 355–429 N of cable force (STR-02, `simulated`, not audited) at 32.5 mm is 11.5–13.9 N·m into a 2.0 mm plate that offers a 3.9 mm rail at cable height. No bracket is drawn or sized.

**B(−95, 60) and B(−95, 75): inside their own cam's sweep.**

| Anchor | Cam path of | Envelope (R 8.0) | With the 3.0 mm pose margin | Flange gap at the anchor | Cam reaches the post, pin x | Nearest point on the edge (no margin) | **Recommended nearest (margin kept)** | Moved | Flange gap there | Between the limbs? | Cable clean there |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B(−95, 60) | its own pick | outside by 4.47 | outside by 7.47 | −3.97 | −182.14 … −162.14 | B(−99.5, 60.1) | **B(−102.5, 60.2)** | 7.47 | 3.50 | yes (centre 0.66 from the limb footprint) | yes |
| B(−95, 67.5), **not a pick** | the B(−95, 60) pick | outside by 3.52 | outside by 6.52 | −3.02 | −182.14 … −152.14 | B(−98.5, 68.0) | B(−101.4, 68.5) | 6.52 | 3.50 | yes (centre inside it) | yes |
| B(−95, 67.5), **not a pick** | the B(−95, 75) pick | outside by 3.29 | outside by 6.30 | −2.79 | −182.14 … −164.64 | B(−98.3, 67.6) | B(−101.3, 67.8) | 6.31 | 3.51 | yes (centre inside it) | yes |
| B(−95, 75) | its own pick | outside by 2.54 | outside by 5.54 | −2.04 | −182.14 … −153.64 | B(−97.5, 75.2) | **B(−100.5, 75.4)** | 5.55 | 3.51 | yes (centre inside it) | yes |

- **The anchors must move 5.5 to 7.5 mm rearward, not 2.5 to 4.5.** The edge points of the first revision left the flange 0.5 mm from the cam sweep, less than the 2.1 mm by which the sim misses the CAD Load pose. The recommended points keep 3.0 mm for that and leave the flange 3.5 mm from the nearest cam or clamp footprint.
- **STR-02 has no solve at B(−95, 67.5).** The two rows are that point on its two neighbours' cam paths. They bracket it; neither is its own path.
- **Every recommended point sits between the limbs.** The post centre is inside the limb pair's footprint in XY, or 0.66 mm from it. The post and its bracket must live in z 16.80–30.00.
- **No nearby point has the whole flange clear of the limbs.** The nearest one is B(−110.7, 43.2) for all three: 23.0, 28.9 and 35.5 mm away. That is 4.7 mm from B(−115, 45), so it is the max-fill anchor again, not a variant of these.
- **The mechanism at full draw is far from all of them:** 61 mm or more from the flange, both sides (§2b).
- **A moved post changes the solve.** The cable was checked from each recommended point on the pick's cam path with a recomputed tangent. Only STR can re-solve the path.
- **STR-02's rework rule is stricter.** It keeps anchors 42.57 mm from the axle path (largest pitch radius 33.57 + 9.0). The B(−95, …) anchors are 29.1–29.9 mm from their path and the recommended points 35.4–36.6 mm: STR's rule excludes both. This file uses the cam outline at post height, which is why it finds room closer in. B(−115, 45) is 55.2 mm away and passes both.

**Carriers.**
- **Only the Tensioner ears carry a post as drawn, and only along the knob slot:** a 5.0 mm line per side (§3). Today's knob is at its forward end. No STR-02 anchor is near it.
- Every moved anchor needs a new part: a bracket on the body plates, a bracket between the limbs, or a new Tensioner.

**"Feasible" means only this:** a post of today's CableKnob size fits with the stated margin, on both sides, and the cable path is clear in both CAD poses, through the simulated stroke and against the mechanism at full draw. Bracket strength and stiffness are not checked. No bracket is drawn, so no bracket is checked against the lever's swing.

**Every test is made for the pair of posts,** the point and its mirror in y. The static parts and the cocking mechanism are not symmetric: the pin hardware reaches y +15.5 on one side and −21.5 on the other.

**The 0.100 mm CableKnob asymmetry is kept.**
- The knobs sit at y +27.677 and −27.777.
- The cause: the whole Tensioner sits at y −0.050 (bounding box −35.266 … +35.166). Slots and knobs follow it.
- The CAD cable mesh is symmetric (±27.67 at the knob), so on the −Y side the cable and the knob disagree by 0.1 mm.
- Through the stroke the −Y side is the +Y side mirrored. The 0.100 mm is kept in the static regions only.

## 2. Free z band for the cable

| Item | z (Load) | z (Preload) | Source |
|---|---|---|---|
| Cam secondary track (groove centre) | **21.18** | 21.30 | LeftCam sections; = axle z − 2.10. The Load cam sits 0.12 mm low |
| Cam primary track | 25.38 | 25.50 | String meshes, cam groove |
| Cam body | 19.08–27.48 | 19.20–27.60 | LeftCam |
| Gap between the tip clamps | 18.68–27.88 | 18.80–28.00 | ExtLimbClamp / LimbClamp |
| Limb faces: lower limb 25mm Limb-2/-4 | −8.20 … **16.80** | same | limb meshes (centre 4.30) |
| Limb faces: upper limb 25mm Limb-1/-3 | **30.00** … 55.00 | same | limb meshes (centre 42.50) |
| CableKnob groove today | **20.00** (floor R 6.00; flange R 7.50, z 18.00–22.00) | same | CableKnob-1/-2 vertex rings at z 19.862 and 20.138 (`knobslot.py`) |
| Cable (Ø3.0) | 20.00 at the knob → 21.18 at the cam; occupies 18.50–22.68 | | track and groove above |
| Primary string (Ø3.0) | **23.89–26.89** | 24.00–27.00 | string meshes |
| Body plates top | 23.00 | | OutPlateV2, MidPlateV2 |
| BoltGuide (\|y\| ≤ 3.40) | 20.39–25.34, groove floor 23.23 at x −120 | | BoltGuide section |
| Bolt | not in the CAD | | |

**Free band for the cable: z 16.80 (lower limb top face) to 23.89 (primary string bottom).**

Two kinds of clearance, kept apart:

| | Lower limb | Upper limb | Primary string | Tensioner ear |
|---|---|---|---|---|
| **z bound** (difference of levels: the least the gap can be wherever the cable goes) | 1.70 | 7.32 | 1.21 Load, 1.20 Preload | – |
| **Real gap, Load** (3D, where today's cable passes the part) | 2.52 at x −110.2 | 7.67 | not within 9 mm | 0.75 at the knob |
| **Real gap, Preload** | 2.77 at x −106.9 | 7.43 | **1.20** at the cam (x −90.8) | 0.76 at the knob |

- The real gaps are 3D distances from the cable axis to the pack meshes, less the cable radius (`passes.py`, json `what_todays_cable_passes`). The first revision gave grid levels here; one of them (1.7 mm to the Preload primary string) was optimistic.
- Today's cable passes between the two limbs of its pair at x −114 … −104. No limb is under it at the knob end.
- It runs 0.75 mm over the Tensioner ear on its way into the knob groove. It passes no other static part within 5 mm.
- At the cam it lies in its groove (gap 0 to the LeftCam, as it should).

**A cable cannot cross the body.**
- At the cable's z the plates are solid up to 23.00.
- Above the plates, the primary string occupies 23.89–26.89 and the bolt sits above the groove floor at 23.23.
- The secondary track is at 21.18 and the cam is frozen, so the cable cannot be raised over the body.
- This is why B(−165, −15) is not feasible.

**Groove height of a moved post.** The checks here keep today's groove at z 20.00. A new post should put its groove at 21.18, level with the track.
- Today the 1.18 mm drop is 0.6° over 109 mm of cable.
- At the B(−95, …) points the cable is 14.5–19.1 mm long at full draw, and the same drop is 3.6–4.7° (audit CAD-10.1).
- With the groove at 21.18 the z bound to the lower limb becomes 2.88 mm. The bound to the primary string stays 1.21 mm.

## 2b. The cocking mechanism at full draw

The Load configuration has the string at the nut but the lever, midarm and carriage stowed. CAD-02's snapshot places those 31 components at full draw (crank angle 133.6°), and gives the pin paths. The pack meshes were put on those transforms (`mech.py`, `fulldraw.py`, json `full_draw`).

- **What reaches cable height.** At full draw the mechanism spans x −378.5 … −156.8, y −21.5 … +17.9, z −170.7 … +32.9. Above z 18: the carriage plates (PlateSliderV3, to z 32.9, inside \|y\| ≤ 10), and the front-pin hardware (z 14.0–20.0).
- **What stands outboard of the body plates.**

| Hardware | Parts | y reach | Proud of the plate face (y ±12.5) | z | x at full draw | x at stow |
|---|---|---|---|---|---|---|
| Front pin | 3x33 Dowel-1, M3 4mm Thick Spacer-1, 2x2 Oblong Slider-1/-3 | −21.5 … +15.5 | 3.0 (+Y), **9.0 (−Y)** | 14.0–20.0 on the straight slot (pin at z 17.0) | −164.3 … −157.3 | −1.7 … +4.3 (z −7.6 … −0.6) |
| Rear pin | 3x33 Dowel-2, M3 4mm Thick Spacer-2, 2x2 Oblong Slider-2/-4 | −21.5 … +15.5 | 3.0 (+Y), 9.0 (−Y) | 3.0–9.0 | −184.3 … −177.3 | −22.7 … −15.6 |

- **The front-pin hardware is at post and cable height (z 18–20) along its whole straight travel,** x −163.5 … −15.2, and over the top of the arc after it. It is swept along that path and kept out of the envelope. The lever (y 4.5–16.9) stays below z 13.2 in both poses.
- **Today's cable** is 26.7 mm from the nearest mechanism part stowed (PlateArm), and at full draw 17.5 mm on +Y (rear-pin dowel) and 13.8 mm on −Y (front-pin dowel end). 3D.
- **Today's knob hardware at full draw,** mesh to mesh: the −Y M6 nut is **3.29 mm** from the rear-pin dowel end, the −Y washer 5.18 mm, the −Y screw 5.63 mm. On +Y the nearest is the nut at 7.64 mm. Stowed, nothing is within 12.8 mm.

| Post (R 7.5 flange) | Side | Flange gap in XY, knob z 18–22: stowed | at full draw | Flange gap in XY, knob and screw stack z 6.4–22: stowed | at full draw |
|---|---|---|---|---|---|
| Today's knob | +Y | 177.4 | 11.66 (PlateSliderV3) | 30.5 | 5.79 (rear-pin dowel) |
| Today's knob | −Y | 177.4 | 11.75 | 30.6 | **1.15** (rear-pin dowel) |
| Slot rear end | +Y | 182.1 | 12.78 | 25.5 | 7.18 |
| Slot rear end | −Y | 182.1 | 12.86 | 25.6 | 4.27 |
| B(−171.5, ±21.0), nearest clean to B(−165, −15) | +Y | 160.3 | 2.72 (2x2 Oblong Slider-1) | 45.6 | 1.48 (rear-pin dowel) |
| same | −Y | 160.3 | **0.64** (front-pin dowel) | 45.6 | **−0.82** (rear-pin dowel) |
| B(−115, 45) | +Y | 108.8 | 45.20 | 86.3 | 45.06 |
| B(−115, 45) | −Y | 108.8 | 42.73 | 86.7 | 42.58 |
| B(−102.5, 60.2), recommended for B(−95, 60) | +Y / −Y | 102.9 | 64.38 / 61.57 | 83.9 / 82.8 | 64.21 / 61.25 |
| B(−100.5, 75.4), recommended for B(−95, 75) | +Y / −Y | 109.0 | 76.11 / 72.56 | 91.8 / 88.9 | 75.95 / 72.27 |

- The z 6.4–22 column is an R 7.5 cylinder standing in for today's screw stack. The real nut is smaller, which is why today's −Y knob shows 1.15 mm here and 3.29 mm mesh to mesh.
- **Limits.** One pose. No SolidWorks solve and no interference check exist at full draw (CAD-02 report). The closer-bushing orientation at full draw is unresolved there. Between stow and full draw only the front pin's path is swept; the carriage plates in between stay inside the body (\|y\| ≤ 10).

## 3. Where a post can sit, per carrier

Rule (`assumed`):
- a post of today's CableKnob size: flange R 7.5 (CAD) + 0.5 clearance, so a keep-out of R 8.0 around the post centre;
- clear of every static part at post height (z 18.25–23.0, sectioned every 0.25 mm);
- clear of the cocking mechanism at full draw and of the front-pin hardware along its travel (§2b);
- clear of both cams and tip clamp stacks over the whole stroke: the CAD Load and Preload poses, plus the simulated sweep of the CAD strings and of the frozen build;
- **pose margin 3.0 mm**, grown onto every moving footprint before a point is recommended.

Why 3.0 mm (`posemargin.py`): `draw_force` with the CAD strings ends 2.12 mm and 0.63° from the CAD Load pose. The cam footprints differ by up to 2.30 mm and the tip clamp stacks by 2.12 mm. The limbs differ by 5.37 mm at mid-span (the CAD Load limb is a drawn shape, the sim limb a solved one), so the limb keep-out holds both footprints and the margin goes on top.

In the figure, the dotted blue outline is the free region with the 0.5 mm clearance only, the dashed one with the margin.

| Carrier | Region for the post centre | Material for the post | Holes or pockets within 5 mm |
|---|---|---|---|
| **Tensioner ear +Y, as drawn** | **The axis of the knob slot: a line from B(−188.19, 27.68) to B(−192.97, 26.23), 5.0 mm long**, ±0.05 mm of play across it. All of it is free for a post, with the margin too. Today's knob is at its forward end (0.00 mm left forward) | Ear z 12.90–18.00, 5.10 thick, with 1.0 × 45° chamfers on the top and bottom edges. Knob held by an M6x16 countersunk screw, washer and nut under the ear. Knob axis to the ear outline: 7.45 mm (full outline), 6.46 mm (top flat), so the R 7.5 flange overhangs the top flat by 1.04 mm | The knob slot itself: 11.1 × 6.1 mm, straight, 16.9° to x, centre (−190.58, 26.95) |
| **Tensioner ear −Y, as drawn** | Line from B(−188.19, −27.78) to B(−192.97, −26.33), 5.0 mm | same | Slot centre (−190.58, −27.05), −16.9° |
| **Tensioner ear, anywhere else: needs a new Tensioner** | x −201.6 … −186.9, y 24.4 … 28.9 (+Y) and −29.0 … −24.5 (−Y): 27.7 and 27.8 mm². New M6 hole R 3.2 with a 3.0 mm wall to the ear outline. In 26.8 of those mm² the hole breaks into today's slot; nowhere does it keep a 3.0 mm wall to it (0.0 mm²). So the slot has to go or move: a remade part. The whole Ø15 flange is on the ear in 0.5 mm² only | same ear | same slot |
| **Handles** (top face, z 23.0) | **None.** RiserLeft/Right (z 16.80–30.06, x ≤ −235.64), RiserClamp, M4 screw heads and TopHandle cover the top face. A post here would put the groove at z ≥ 25.0, inside the primary-string z band | Handle plates 13 mm thick (y 10.5–23.5), top 23.0 | – |
| **Body plates +Y / −Y** (new bracket on the OutPlateV2 outer face y ±12.5) | x −265.7 … +12.0, with the **whole flange clear of the limb pair in XY** (limb footprint grown by R 8.0 and subtracted). Inner edge: \|y\| 20.5 rear of x −172; along the front pin's travel (x −164 … −5) it is **y +23.5 on +Y and y −29.5 on −Y**. 14 782 mm² (+Y) and 13 925 mm² (−Y); 13 323 and 12 601 mm² with the pose margin. Most of it is out of reach of a bracket | OutPlateV2 is 2.0 mm thick. At the cable's z only the rail above the front slot is there: z 19.1–23.0, 3.9 mm high, from x −164.97 forward. Rear of that, the plate is solid z 8.1–23.0. **Bracket seat:** the pin hardware needs z 14.0–20.0 (front) and 3.0–9.0 (rear) free, out to 3.0 mm (+Y) or 9.0 mm (−Y) from the face. That leaves z 20.0–23.0 on the rail (3.0 mm) and z 9.0–14.0 between the slots | Openings in the face above z 15: Ø3.0 at the nut pivot (−185.99, z 16.0) and the sear pivot (−195.09, z 14.31) on +Y (**Ø2.5** on −Y). Front bolt Ø3.2 at (10.3, z 18.0). Front slot z 14.9–19.1 |
| **Between the limbs +Y / −Y** (gap z 16.80–30.00) | Wherever some of the flange is over a limb in XY: x −254.5 … −69.4, \|y\| 26.0 … 125.2. 7 479 / 7 474 mm² per side; 8 090 / 8 085 mm² with the pose margin. No carrier forward of the riser | Nothing is there. At the root, RiserLeft/Right fill the gap (z 16.80–30.06, 13.26 thick, x ≤ −235.64). A bracket here must stay within z 16.80–30.00: below the knob (z 16.80–18.00, only 1.2 mm with today's knob) or above it. Above it, it would cross the primary-string sweep (z 23.89+) wherever that sweep passes | Riser holes are in the json (`riser_holes`) |

- Polygons are in the json, `carriers`, simplified to 0.25 mm. The areas above are those of the unsimplified regions.
- The body-plate and between-the-limbs regions now split on the flange, not on the post centre. In the first revision a post "outside the limb sweep" could have up to 7.5 mm of flange over the limbs.

## 4. Limb width room (reported only, nothing edited)

The limb width runs along z. Each limb was grown in z in 0.1 mm steps, outward and inward, until another part entered its footprint. Holder contact bands are read the same way. Load and Preload agree.

| Holder | Bears on the 25 mm limb over | Accepts as drawn | Limits |
|---|---|---|---|
| Tip: LimbClamp-1/-2 (+ mirror) | 25.0 (full width) | **25.0**: 0.1 mm room outward | LimbClampSpacer (outer edge), then the M4x12 heads at 1.6–1.8 mm |
| Root: TopCylLimbRetainer / BottomCylLimbRetainer | 22.4 (inner edge to 52.4 / from −5.6) | Inward 0.1 mm. Outward: no part within 15 mm | Riser plate and retainer flange (inward) |
| Root: RearLimbHolder-1/-2 | 22.3 | Inward 0.1, outward ≥ 15 | Riser |
| Root: LimbCushion-1..4 | 9.9 (z 35.9–45.8 / 1.0–10.9) | not a stop | – |
| Neighbours inward (toward the gap) | – | 2.3 mm (lower limb) / 2.6 mm (upper limb) at the tip | LeftCam |
| Neighbours outward along the whole limb sweep | – | ≥ 15 mm | No static part at z −13.2 … −8.3 or 55.1 … 60.0 enters the sweep |

**A 30 mm strip is drawn only by growing outward.** The inner faces stay at 16.80 / 30.00, the limb centres move to 1.80 / 45.00, and the cable band does not change. These parts change:
1. **LimbClamp ×4** (A. Cam LimbClamp-1/-2, MirrorLimbClamp-1/-2): limb slot 25.0 → 30.0.
2. **LimbClampSpacer ×4**: moved 5 mm outward, or remade.
3. **M4x12 ×8 at the tip clamps**, with their nuts and washers: 5 mm longer, M4x16 or M4x18.
4. **Top/BottomCylLimbRetainer ×4 and RearLimbHolder ×2**: they fit as drawn, but bear on only 22.4 and 22.3 of 30 mm (75 %). To bear on the full width they grow 5 mm outward. RiserClamp and the riser do not change.
5. **LimbCushion ×4**: they fit. Their 9.9 mm band is not centred on a 30 mm limb any more.
6. **Limb parts** (25mm Limb, 25mm Limb Preload): new 30 mm parts. The twin's `z_centres_B` (42.5, 4.3) becomes (45.0, 1.8).

Growing inward or symmetrically is not possible. The riser and the retainers are at 0.1 mm, and the cam is at 2.3–2.6 mm.

The target build's 20 mm strip in the 25 mm holders would leave 5 mm of free slot at the tip clamp. Shims are not drawn.

## 5. Found while reading

- **Duplicate component.** `A. Riser-1/TopCylLimbRetainer-2` and `A. Riser-1/BottomCylLimbRetainer-1` have identical transforms and fully overlap on the +Y lower limb. Section at z 10: 67.3 of 67.3 mm² shared.
  - The other three limbs carry one retainer each.
  - TopCylLimbRetainer-2 (8.53 g, `assumed`) is very likely a stray instance, and it is counted in the pack's assembly mass.
  - Not edited (read-only task). For a CAD-edit task.
- **Pivot holes differ by side.** The OutPlateV2 face holes at the nut and sear pivots are Ø3.0 on +Y and Ø2.5 on −Y.
  - Latch zone: not touched (TRIG-10 rule). Reported only.
- **Today's knob has no forward travel.** The knob axis is on the centre of the slot's forward end radius (R 3.05, half the 6.1 mm width), so the M6 shank is against the end wall to within 0.05 mm. The slot only lets the knob move rearward, up to 5.0 mm.
- **Today's knob overhangs its ear.** The R 7.5 flange passes the ear's top flat by 1.04 mm and its full outline by 0.05 mm. As drawn; worth a look when the Tensioner is next edited.
- **The sim does not match the CAD Load pose.** The twin's `draw_force` with the CAD strings (ΔLp 0, ΔLs 0) puts the full-draw axle at (−68.77, 45.25), φ 79.29°. The CAD Load has (−69.26, 47.32), φ 79.92°: 2.12 mm and 0.63° apart. The limbs differ by 5.37 mm at mid-span.
  - The moving footprints here are the CAD meshes re-posed on the sim path, so they carry this offset. The 3.0 mm pose margin of §3 is there for it.
  - The Preload pose cannot be compared the same way: that configuration has its own strings.
- **A mesh of the export pack is wrong.** `PreloadSecondaryString_PX2__Default.stl`, placed in B by the pack's Preload transform, spans x −197.2 … +188.8. Its knob end is right; its cam end sits 231.7 mm forward of the Preload cam (x −68). This task did not use it (the tangent is recomputed). The pack README does not warn about it. Filed as a request to the CAD lane and to VIS.
