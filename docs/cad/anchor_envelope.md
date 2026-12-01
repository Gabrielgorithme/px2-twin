# Cable-anchor envelope and limb width room (CAD-10, read-only)

2026-12-01, MSI, revision 4 (after audits CAD-10.1, CAD-10.2 and CAD-10.3; CAD-02's full-draw placement added in revision 2, the rear stop in revision 3, the Tensioner ear top flat in revision 4). Answers request CAD-1796089052 (STR-02). Frame B, mm. Data: `data/cad_snapshots/2026-12-01_anchor_envelope.json`. Tools: `data/cad_exports/tools/cad10/` (README gives the run order). The number tables of §1 to §3 are printed from the snapshot by `doc_tables.py`.

**Changed in revision 4** (audit CAD-10.3): the post band now starts at **z 17.99**, 0.01 under the flange bottom (18.00). In revision 3 it started at 18.01, so the **Tensioner ear top flat (z 18.000)** was never an obstacle. It is one now, for every carrier except a post on the ear itself.
- Only the Tensioner gains footprint at 17.99 (630 mm²). Every other part gains at most 2 mm² of chamfer sliver.
- The pocket offered for B(−165, −15) collapses. B(−176.5, ±21.0), suggested in revision 3, has its flange **0.54 / 0.50 mm over the ear** (+Y / −Y). **Withdrawn.** The nearest clean pair stays B(−174.5, ±21.0), but the ear closes the pocket behind it at x −175.3 (+Y) / −175.4 (−Y), so the pocket is under 1 mm long.
- New in this revision: a roomy pair, **B(−170.5, ±31.0)**, with 3.67 mm from the flange to everything and a clean cable in every state (§1).
- Body-plate regions lose the area over the ears: 14 720 → 14 101 mm² (+Y), 13 837 → 13 194 mm² (−Y).
- B(−115, 45), B(−95, 60), B(−95, 75), the z band, the ear-carrier rows and §4 do not change. Those points are more than 60 mm from the ears. `compare_runs.py` against revision 3 shows the largest change outside the body-plate areas as 0.01 mm.

**Changed in revision 3** (audit CAD-10.2): the cocking mechanism is kept out at the **rear stop** too, 2.73 mm behind full draw, where the carriage goes on every cocking stroke. The pair of points offered in place of B(−165, −15) moves from B(−171.5, ±21.0), which collides there, to **B(−174.5, ±21.0)**. The post band now starts at the flange bottom (z 18.01, was 18.25). Nothing else in §1 moves by more than 0.13 mm.

**Provenance.**
- Geometry is read from the CAD: meshes and Load/Preload poses of the export pack `data/cad_exports/2026-11-30_v1`. Nothing is measured. SolidWorks was not opened.
- Cam, limb and string poses between brace and full draw are `simulated` by the twin's `draw_force` with the STR-02 picks (branch task/STR-02 at c76c4d3). STR-02 is not audited and is in rework: its picks may move.
- Post size, clearance, pose margin and hole-wall rule are `assumed` (§3).
- **CAD-02's snapshot is merged** (`data/cad_snapshots/2026-12-01_asbuilt.json`) and is used:
  - its cam, string and CableKnob values are cited and agree with the pack meshes read here to 0.0012 mm (json `cad02_cited`);
  - its full-draw placement of the lever, midarm and carriage, and its pin paths, are in the envelope as keep-outs (§2b). That placement is derived from CAD geometry. It is not a SolidWorks solve.
  - **the rear stop** (rear pin x −183.52, the rear end of its slot) is placed here from that full-draw placement: carriage, pin sliders and closer bushings moved 2.7253 mm rearward on their straight slots, lever turned to crank angle 139.7°, midarm on its two pins. Also derived from CAD geometry, not a solve.
  - Between stow and the rear stop only the front pin's travel along its slot is swept.

![top view](anchor_envelope_top.png)

## 1. Answer

**B(−165, −15), max energy: not feasible.**
- It is 10.71 mm outside the envelope. The body plates of both sides stand on it and on its mirror point (OutPlateV2, MidPlateV2, liner), and so does the carriage at full draw and at the rear stop, with its front-pin hardware.
- Its cable crosses both body plate stacks and the BoltGuide at z 19.25–21.75, the bolt strip (|y| ≤ 3.4) and the other side's cable at the same z, in 288 of 288 states. It also crosses the carriage plate and the front-pin hardware. It passes 2.02 mm under the primary string.
- The nearest point that takes a post is B(−174.2, −20.5). Its cable still crosses the body.
- The nearest pair of points with a clean cable is **B(−174.5, ±21.0)** (0.5 mm grid), 37.2 mm away, with each post on its own cam's side. That is a different anchor and needs a new STR solve.
  - Revision 3 suggested B(−176.5, ±21.0). **Withdrawn:** its flange is 0.54 / 0.50 mm over the Tensioner ear top flat (audit CAD-10.3).
  - Revision 2 gave B(−171.5, ±21.0). **Withdrawn:** it collides with the front-pin dowel at the rear stop (audit CAD-10.2).
  - Revision 1 gave B(−165, +22.5). The front-pin dowel is inside that post's flange.
- **B(−174.5, ±21.0) is tight on three sides.** It is boxed in by the front-pin dowel at the rear stop (forward), the Tensioner ear (rearward and below) and the rear-pin dowel (below). With the 0.5 mm rule, the pocket at \|y\| 21.0 runs from x −174.5 back to x −175.3 (+Y) / −175.4 (−Y): the 0.5 mm gap to the ear top flat, interpolated linearly between the 1 mm points of the table below. No point near it keeps more than 1.03 mm to everything. That figure comes from a 0.5 mm-grid scan of the pair region in `free.pkl`, a scratch check outside the chain; the best point was B(−174.5, ±21.5), whose cable is clean every 4th state.

| Pair, R 7.5 flange, knob z 18–22 | Mechanism at the rear stop (+Y / −Y) | Tensioner ear top flat, z 17.99 (+Y / −Y) | Tensioner ear under the flange, z 12.95–17.5 | Nut-pivot screw head (+Y) | Cable |
|---|---|---|---|---|---|
| **B(−174.5, ±21.0)**, nearest clean | 2.93 / **0.90** (front-pin dowel) | 1.26 / 1.30 | **0.28 / 0.32** | 3.61 | clean, all states |
| B(−175.5, ±21.0) | – | **0.35 / 0.39**: does not fit | −0.63 / −0.59 | 2.76 | – |
| B(−176.5, ±21.0), revision 3's suggestion | – | **−0.54 / −0.50**: over the ear | −1.53 / −1.48 | 1.94 | – |
| B(−177.5, ±21.0) | – | −1.41 / −1.35 | −2.40 / −2.34 | 1.15 | – |
| **B(−170.5, ±31.0), roomy pair** | 8.84 / **3.67** (front-pin dowel) | 3.99 (+Y, Tensioner at post height) | 3.00 / 2.98 | – | clean, all states |

  - Static columns: `pocket.py` (json `anchors.pocket_static_gaps`). Mechanism column: json `full_draw.posts_against_the_mechanism`. Roomy pair: `roomy165.py` (json `anchors["roomy_pair_for_B(-165,-15)"]`).
  - **How a post at B(−174.5, ±21.0) can be held.** Nothing of the post's R 7.5 column may go below z 18.0. The Tensioner ear is under the rear of the flange from z 12.9 to 18.0, 0.28 mm away. The rear-pin dowel (z 3.0–9.0) overlaps that column by up to 3.58 mm. Revision 3's "held from z 9 upward" was wrong. The post has to be held from the side or from above, at z 18.0–23.0 (a bracket on the OutPlateV2 face, which is solid at z 8.1–23.0 there), or by a fastener well inside the flange that keeps 0.5 mm to the ear.
- **The roomy pair, B(−170.5, ±31.0).** This is the nearest pair to B(−165, −15) whose R 7.5 flange keeps 3.5 mm to every static part and to the mechanism. That is the 0.5 mm clearance plus the 3.0 mm margin used for the B(−95, …) points. Cams and tip clamps get the margin as everywhere else.
  - It is 46.3 mm from the anchor, 9.1 mm further than B(−174.5, ±21.0).
  - Nearest parts: −Y, the front-pin dowel at the rear stop, 3.67 mm; +Y, the Tensioner (at post height), 3.99 mm. The ear under the flange is 3.0 mm away, so a screw stack like today's can hang below it. The R 7.5 column at z 6.4–22 keeps 3.47 mm to the mechanism at the rear stop (−Y).
  - Its cable is clean in all 288 states: no static part, no bolt strip, no other cable. It passes 2.43 mm above the lower limb and 7.51 mm below the upper one. The post centre is 37.7 mm from the limb footprint, so no part of the flange is over a limb.
  - It needs a bracket from the OutPlateV2 outer face, 18.5 mm out from it.
  - **If STR wants the B(−165, −15) direction, solve at B(−170.5, ±31.0).** B(−174.5, ±21.0) leaves under 1.3 mm to three parts, two of them fixed and one moving.
- Both points are beside the nut pivot (−185.99, z 16.0) and the sear pivot. A bracket there is in the latch zone and waits for TRIG-10.

**B(−115, 45), max fill: in free space, no carrier.**
- It is 7.40 mm inside the envelope, 4.40 mm inside with the pose margin. The flange is 7.90 mm from the nearest cam or clamp footprint and 3.67 mm from the limb footprint in XY.
- Its cable is clean in all 246 states: no static part, no bolt strip, no other cable, no primary string. It passes 2.28 mm above the lower limb, 7.32 mm below the upper one, and 6.83 mm (XY) from its own tip clamps.
- The mechanism is never closer to the flange than 45.2 mm (+Y) and 42.7 mm (−Y), at full draw; at the rear stop it is 47.4 and 45.1 mm.
- Nothing is there to hold it. It needs a new bracket from the OutPlateV2 outer face, 32.5 mm away.
- The bracket's seat on that face is narrow: the front-pin hardware runs along the front slot at z 14.0–20.0, from x −167.1 (rear stop) forward, and stands 3.0 mm (+Y) and 9.0 mm (−Y) proud of the face. Above the slot, 3.0 mm of rail is left (z 20.0–23.0). Between the slots, z 9.0–14.0 (§3).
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
- **The mechanism is far from all of them:** 61 mm or more from the flange at full draw, more at the rear stop, both sides (§2b).
- **A moved post changes the solve.** The cable was checked from each recommended point on the pick's cam path with a recomputed tangent. Only STR can re-solve the path.
- **STR-02's rework rule is stricter.** It keeps anchors 42.57 mm from the axle path (largest pitch radius 33.57 + 9.0). The B(−95, …) anchors are 29.1–29.9 mm from their path and the recommended points 35.4–36.6 mm: STR's rule excludes both. This file uses the cam outline at post height, which is why it finds room closer in. B(−115, 45) is 55.2 mm away and passes both.

**Carriers.**
- **Only the Tensioner ears carry a post as drawn, and only along the knob slot:** a 5.0 mm line per side (§3). Today's knob is at its forward end. No STR-02 anchor is near it.
- Every moved anchor needs a new part: a bracket on the body plates, a bracket between the limbs, or a new Tensioner.

**"Feasible" means only this:** a post of today's CableKnob size fits with the stated margin, on both sides, and the cable path is clear in both CAD poses, through the simulated stroke and against the mechanism at full draw and at the rear stop. Bracket strength and stiffness are not checked. No bracket is drawn, so no bracket is checked against the lever's swing.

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
- **A raised post crowds the primary string from above** (audit CAD-10.3). With today's knob shape, a groove at 21.18 puts the flange at z 19.18–23.18. A countersunk screw head standing like today's would reach about z 23.68, which is 0.21 mm under the primary string (23.89) wherever the string passes over the post. A raised post must have nothing above its flange top that the string sweeps over, or a lower top. Not checked per point: no post is drawn.

## 2b. The cocking mechanism at full draw and at the rear stop

The Load configuration has the string at the nut but the lever, midarm and carriage stowed. Two rear poses matter, and they are not the same:

| Pose | Rear pin x | Front pin x | Crank angle | Source |
|---|---|---|---|---|
| Full draw | −180.79 | −160.79 | 133.6° | CAD-02 snapshot `full_draw_pose`, 31 transforms |
| **Rear stop** (HANDOFF cocking cycle step 4: the nut closes behind the string here, on every stroke) | **−183.52** | −163.52 | 139.7° (HANDOFF: "about 140°") | `pin_paths.rear.x_from`, the rear end of the slot; placed in `mech.py` |

- **How the rear stop is placed.** Both pins are on their straight slots, so the carriage, its pin sliders and the closer bushings are the full-draw meshes moved 2.7253 mm in −x. The lever is turned about its pivot (−229.89, 6.0) and the midarm set on its two pins, by closure with the crank and midarm lengths of the full-draw placement (86.40 and 125.40, the CAD dimensions). Crank pin at (−295.78, z −49.89).
- **Revision 2 stopped at full draw.** Its keep-out and its tables missed the last 2.73 mm (audit CAD-10.2, finding 1). Now every carriage-borne part is swept from full draw to the rear stop, and the front-pin hardware from the rear stop forward.
- **What reaches cable height.** The mechanism spans x −378.5 … −156.8 at full draw and −396.0 … −159.5 at the rear stop, y −21.5 … +17.9. Above z 18: the carriage plates (PlateSliderV3, to z 32.9, inside \|y\| ≤ 10), and the front-pin hardware (z 14.0–20.0).
- **What stands outboard of the body plates.**

| Hardware | Parts | y reach | Proud of the plate face (y ±12.5) | z | x at the rear stop | x at full draw | x at stow |
|---|---|---|---|---|---|---|---|
| Front pin | 3x33 Dowel-1, M3 4mm Thick Spacer-1, 2x2 Oblong Slider-1/-3 | −21.5 … +15.5 | 3.0 (+Y), **9.0 (−Y)** | 14.0–20.0 on the straight slot (pin at z 17.0) | **−167.1 … −160.0** | −164.3 … −157.3 | −1.7 … +4.3 (z −7.6 … −0.6) |
| Rear pin | 3x33 Dowel-2, M3 4mm Thick Spacer-2, 2x2 Oblong Slider-2/-4 | −21.5 … +15.5 | 3.0 (+Y), 9.0 (−Y) | 3.0–9.0 | **−187.1 … −180.0** | −184.3 … −177.3 | −22.7 … −15.6 |

- **The front-pin hardware is at post and cable height (z 18–20) along its whole straight travel,** pin x −163.52 (rear stop) … −15.21, and over the top of the arc after it. It is swept along that path from the rear stop and kept out of the envelope.
- **The lever and midarm do not reach post height.** Lever plates (y ±4.5 … ±16.9): top at z 13.1 at full draw and z 15.1 at the rear stop, both at x −248; above z 6.4 they stay rear of x −225. Midarm (\|y\| ≤ 7): top at z 10.0 in both poses. They are in the keep-out in both poses; between the two poses they turn 6.1° and are not swept.
- **Today's cable,** nearest mechanism part, 3D: 26.7 mm stowed (PlateArm). On +Y 17.5 mm at full draw and 17.6 at the rear stop (rear-pin dowel). On −Y 13.8 mm at full draw and **12.9 at the rear stop** (front-pin dowel end).
- **Today's knob hardware,** mesh to mesh. Nothing touches in any pose; the −Y nut is the close one.

| Today's part | Stowed | Full draw | **Rear stop** | Nearest part there |
|---|---|---|---|---|
| CableKnob-1 (+Y) | 21.60 | 10.78 | 10.30 | carriage plate |
| M6x16 Countersunk-1 | 14.30 | 10.29 | 9.46 | rear-pin dowel |
| M6 Washer-1 | 16.16 | 8.46 | 7.58 | rear-pin dowel |
| M6 Nut-1 | 12.81 | 7.64 | 7.18 | rear-pin dowel |
| CableKnob-2 (−Y) | 21.63 | 9.76 | 9.31 | rear-pin dowel |
| M6x16 Countersunk-2 | 14.37 | 5.63 | 4.06 | rear-pin dowel |
| M6 Washer-2 | 16.21 | 5.18 | 4.27 | rear-pin dowel |
| **M6 Nut-2** | 12.88 | 3.29 | **1.40** | rear-pin dowel end |

- **Posts against the mechanism.** XY gap from an R 7.5 flange to the nearest of the 31 parts, over a z band. Both ends of the band are sectioned (revision 2 stopped 0.24 mm short of the top, where the leaning carriage plate is nearest: audit CAD-10.2, finding 2).

| Post (R 7.5 flange) | Side | Knob z 18–22: stowed | full draw | **rear stop** | Knob and screw stack z 6.4–22: stowed | full draw | **rear stop** |
|---|---|---|---|---|---|---|---|
| Today's knob | +Y | 177.4 | 11.47 (carriage plate) | 10.66 | 30.5 | 5.79 (rear-pin dowel) | 4.96 |
| Today's knob | −Y | 177.4 | 11.56 | 10.75 | 30.6 | 1.15 (rear-pin dowel) | **−0.44** |
| Slot rear end | +Y | 182.1 | 12.48 | 11.03 | 25.5 | 7.18 | 5.50 |
| Slot rear end | −Y | 182.1 | 12.56 | 11.11 | 25.6 | 4.27 | 1.85 |
| B(−174.5, ±21.0), nearest clean to B(−165, −15) | +Y | 163.2 | 3.50 (carriage plate face) | 2.93 (2x2 Oblong Slider-1) | 42.6 | **−0.60** (rear-pin dowel) | 1.26 |
| same | −Y | 163.2 | 3.50 | **0.90** (front-pin dowel) | 42.6 | **−3.58** (rear-pin dowel) | **−1.09** |
| B(−170.5, ±31.0), roomy pair | +Y | 160.2 | 9.87 (front-pin dowel) | 8.84 | 48.4 | 9.76 | 8.76 |
| same | −Y | 160.2 | 5.32 | 3.67 (front-pin dowel) | 48.4 | 5.06 | 3.47 |
| B(−115, 45) | +Y | 108.8 | 45.19 | 47.44 | 86.3 | 45.06 | 47.30 |
| B(−115, 45) | −Y | 108.8 | 42.73 | 45.08 | 86.7 | 42.58 | 44.93 |
| B(−102.5, 60.2), recommended for B(−95, 60) | +Y / −Y | 102.9 | 64.38 / 61.57 | 66.51 / 63.82 | 83.9 / 82.8 | 64.21 / 61.24 | 66.35 / 63.51 |
| B(−100.5, 75.4), recommended for B(−95, 75) | +Y / −Y | 109.0 | 76.10 / 72.55 | 78.02 / 74.59 | 91.8 / 88.9 | 75.95 / 72.26 | 77.86 / 74.29 |

- The z 6.4–22 column is an R 7.5 cylinder standing in for today's screw stack. The real nut is smaller, which is why today's −Y knob shows −0.44 mm here and +1.40 mm mesh to mesh.
- B(−175.5 … −178.5, ±21.0) are no longer in this table: none of them fits a post, because of the Tensioner ear (json `full_draw.nearest_clean_pair_moved_rearward`, §1).
- **Limits.**
  - Two poses and one swept path. No SolidWorks solve and no interference check exist at full draw or at the rear stop (CAD-02 report: the linkage could not be driven read-only).
  - The closer-bushing orientation at full draw is unresolved in CAD-02; it is carried over, translated, to the rear stop.
  - The rear stop is the slot end. The pin cannot go further, so no margin is added beyond the 0.5 mm clearance; the 3.0 mm pose margin is for the simulated cam and limb poses only.
  - Between stow and the rear stop only the front pin's path is swept; the carriage plates in between stay inside the body (\|y\| ≤ 10).

## 3. Where a post can sit, per carrier

Rule (`assumed`):
- a post of today's CableKnob size: flange R 7.5 (CAD) + 0.5 clearance, so a keep-out of R 8.0 around the post centre;
- clear of every static part at post height (z 17.99–23.0: 0.01 under the flange bottom up to the plate top, sectioned at 17.99, 18.0, 18.01 and every 0.25 mm from 18.25). A face at z 18.00 under the flange touches it, so it counts as an obstacle. The one such face is the Tensioner ear top flat, and it is excluded only for a post carried by the ear itself (revision 4, audit CAD-10.3);
- clear of the cocking mechanism from full draw to the rear stop and of the front-pin hardware along its travel (§2b);
- clear of both cams and tip clamp stacks over the whole stroke: the CAD Load and Preload poses, plus the simulated sweep of the CAD strings and of the frozen build;
- **pose margin 3.0 mm**, grown onto every moving footprint before a point is recommended.

Why 3.0 mm (`posemargin.py`): `draw_force` with the CAD strings ends 2.12 mm and 0.63° from the CAD Load pose. The cam footprints differ by up to 2.30 mm and the tip clamp stacks by 2.12 mm. The limbs differ by 5.37 mm at mid-span (the CAD Load limb is a drawn shape, the sim limb a solved one), so the limb keep-out holds both footprints and the margin goes on top.

In the figure, the dotted blue outline is the free region with the 0.5 mm clearance only, the dashed one with the margin.

| Carrier | Region for the post centre | Material for the post | Holes or pockets within 5 mm |
|---|---|---|---|
| **Tensioner ear +Y, as drawn** | **The axis of the knob slot: a line from B(−188.19, 27.68) to B(−192.97, 26.23), 5.0 mm long**, ±0.05 mm of play across it. All of it is free for a post, with the margin too. Today's knob is at its forward end (0.00 mm left forward) | Ear z 12.90–18.00, 5.10 thick, with 1.0 × 45° chamfers on the top and bottom edges. Knob held by an M6x16 countersunk screw, washer and nut under the ear. Knob axis to the ear outline: 7.45 mm (full outline), 6.46 mm (top flat), so the R 7.5 flange overhangs the top flat by 1.04 mm | The knob slot itself: 11.1 × 6.1 mm, straight, 16.9° to x, centre (−190.58, 26.95) |
| **Tensioner ear −Y, as drawn** | Line from B(−188.19, −27.78) to B(−192.97, −26.33), 5.0 mm | same | Slot centre (−190.58, −27.05), −16.9° |
| **Tensioner ear, anywhere else: needs a new Tensioner** | x −197.5 … −186.9, y 25.3 … 28.9 (+Y) and x −197.1 … −186.9, y −29.0 … −25.5 (−Y): 18.1 and 17.0 mm². New M6 hole R 3.2 with a 3.0 mm wall to the ear outline. Everywhere in it the hole breaks into today's slot (18.1 of 18.1 and 17.0 of 17.0 mm²); nowhere does it keep a 3.0 mm wall to it. So the slot has to go or move: a remade part. Nowhere is the whole Ø15 flange on the ear. (Revision 2 gave 27.7 mm²: its band started at z 18.25 and missed what is wider between z 18.0 and 18.25) | same ear | same slot |
| **Handles** (top face, z 23.0) | **None.** RiserLeft/Right (z 16.80–30.06, x ≤ −235.64), RiserClamp, M4 screw heads and TopHandle cover the top face. A post here would put the groove at z ≥ 25.0, inside the primary-string z band | Handle plates 13 mm thick (y 10.5–23.5), top 23.0 | – |
| **Body plates +Y / −Y** (new bracket on the OutPlateV2 outer face y ±12.5) | x −265.7 … +12.0, with the **whole flange clear of the limb pair in XY** (limb footprint grown by R 8.0 and subtracted). Inner edge: \|y\| 20.5 from x −175 to x −172 (+Y) or −174 (−Y). Rear of x −175 the Tensioner ear pushes it out to \|y\| 35–42: a bracket post may not stand over the ear; along the front pin's travel (x −164 … −5) it is **y +23.5 on +Y and y −29.5 on −Y**, and it runs out to those values between x −175 and −164, around the front-pin hardware at the rear stop. 14 101 mm² (+Y) and 13 194 mm² (−Y); 12 646 and 11 871 mm² with the pose margin (revision 3, before the ear was an obstacle: 14 720 and 13 837). Most of it is out of reach of a bracket | OutPlateV2 is 2.0 mm thick. At the cable's z only the rail above the front slot is there: z 19.1–23.0, 3.9 mm high, from x −164.97 forward (the pin hardware reaches back to x −167.1 at the rear stop). Rear of that, the plate is solid z 8.1–23.0. **Bracket seat:** the pin hardware needs z 14.0–20.0 (front) and 3.0–9.0 (rear) free, out to 3.0 mm (+Y) or 9.0 mm (−Y) from the face. That leaves z 20.0–23.0 on the rail (3.0 mm) and z 9.0–14.0 between the slots | Openings in the face above z 15: Ø3.0 at the nut pivot (−185.99, z 16.0) and the sear pivot (−195.09, z 14.31) on +Y (**Ø2.5** on −Y). Front bolt Ø3.2 at (10.3, z 18.0). Front slot z 14.9–19.1 |
| **Between the limbs +Y / −Y** (gap z 16.80–30.00) | Wherever some of the flange is over a limb in XY: x −254.5 … −73.4, \|y\| 27.5 … 125.2. 7 475 / 7 473 mm² per side; 8 087 / 8 085 mm² with the pose margin. No carrier forward of the riser | Nothing is there. At the root, RiserLeft/Right fill the gap (z 16.80–30.06, 13.26 thick, x ≤ −235.64). A bracket here must stay within z 16.80–30.00: below the knob (z 16.80–18.00, only 1.2 mm with today's knob) or above it. Above it, it would cross the primary-string sweep (z 23.89+) wherever that sweep passes | Riser holes are in the json (`riser_holes`) |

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
- **Today's −Y knob nut passes 1.40 mm from the rear-pin dowel at the rear stop** (3.29 mm at full draw; mesh to mesh, knob at the forward end of its slot). On +Y the nut has 7.18 mm: the dowel stands 9.0 mm proud on −Y and 3.0 mm on +Y. Nothing touches. Sliding the knob rearward in its slot opens the gap (R 7.5 column of §2b: −0.44 mm at today's position, +1.85 mm at the slot's rear end). Worth a look when the Tensioner or the carriage is next edited, and a case for the interference check that CAD-02 could not run.
- **Today's knob has no forward travel.** The knob axis is on the centre of the slot's forward end radius (R 3.05, half the 6.1 mm width), so the M6 shank is against the end wall to within 0.05 mm. The slot only lets the knob move rearward, up to 5.0 mm.
- **Today's knob overhangs its ear.** The R 7.5 flange passes the ear's top flat by 1.04 mm and its full outline by 0.05 mm. As drawn; worth a look when the Tensioner is next edited.
- **The sim does not match the CAD Load pose.** The twin's `draw_force` with the CAD strings (ΔLp 0, ΔLs 0) puts the full-draw axle at (−68.77, 45.25), φ 79.29°. The CAD Load has (−69.26, 47.32), φ 79.92°: 2.12 mm and 0.63° apart. The limbs differ by 5.37 mm at mid-span.
  - The moving footprints here are the CAD meshes re-posed on the sim path, so they carry this offset. The 3.0 mm pose margin of §3 is there for it.
  - The Preload pose cannot be compared the same way: that configuration has its own strings.
- **A mesh of the export pack is wrong.** `PreloadSecondaryString_PX2__Default.stl`, placed in B by the pack's Preload transform, spans x −197.2 … +188.8. Its knob end is right; its cam end sits 231.7 mm forward of the Preload cam (x −68). This task did not use it (the tangent is recomputed). The pack README does not warn about it. Filed as a request to the CAD lane and to VIS.
