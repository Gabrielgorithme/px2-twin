# Cable-anchor envelope and limb width room (CAD-10, read-only)

2026-12-01, MSI. Answers request CAD-1796089052 (STR-02). Frame B, mm. Data: `data/cad_snapshots/2026-12-01_anchor_envelope.json`. Tools: `data/cad_exports/tools/cad10/` (README gives the run order).

**Provenance.** Geometry is read from the CAD: meshes and Load/Preload poses of the export pack `data/cad_exports/2026-11-30_v1`. Nothing is measured. Cam, limb and string poses between brace and full draw are `simulated` by the twin's `draw_force` with the STR-02 picks (STR-02 is not audited). Post size and hole-edge rule are `assumed` (below). SolidWorks was not opened. CAD-02's snapshot is not merged, so the carriage and lever at full draw are **not checked**.

![top view](anchor_envelope_top.png)

## 1. Answer

| STR-02 anchor | Inside the envelope? | In the way | Nearest feasible point | Cable from the cam crosses |
|---|---|---|---|---|
| **B(−165, −15)**, max energy | **No. Not feasible.** 5.5 mm outside | Both −Y body plates (MirrorOutPlateV2, MirrorMidPlateV2, liner) | B(−165, −20.5) fits a post, but the +Y cable to it still crosses the body. Nearest point with a clean cable: **B(−165, +22.5)** (2.5 mm grid), 37.5 mm away. That is a different anchor and needs a new STR solve | Both body plate stacks and the BoltGuide at z 19.25–21.75, in all 288 states. The bolt strip (\|y\| ≤ 3.4), in all 288 states. The other side's cable at the same z, in all 288 states. The primary string in XY, 2.03 mm below it in z |
| **B(−115, 45)**, max fill | **Yes.** 7.4 mm inside the free region | Nothing at post height. No carrier: it sits outboard of the body plates (y 12.5) and inboard of the limb sweep | The point itself. It needs a new bracket from the OutPlateV2 outer face (32.5 mm reach) | Nothing. Limbs in XY, but 1.69 mm above the lower limb and 7.32 mm below the upper one. No body, bolt, other cable or primary string |
| **B(−95, 60)**, what-if 1.2 % | **No.** 4.5 mm outside | Its own cam: the LeftCam sweeps the post from pin x −162.1 to full draw (−182.1). The limb sweep: the post must sit between the limbs | B(−99.5, 60.1), between the limbs | Nothing (also from the nearest point) |
| **B(−95, 67.5)** | **No.** 3.3 mm outside | Own cam from pin x −164.6 to full draw. Limb sweep | B(−98.3, 67.6), between the limbs. Outside the limb sweep: B(−98.3, 64.7) | Nothing |
| **B(−95, 75)**, hand force held | **No.** 2.5 mm outside | Own cam from pin x −153.6 to full draw. Limb sweep | B(−97.5, 75.2), between the limbs. Outside the limb sweep: B(−98.3, 64.7), 10.8 mm away | Nothing |

- **Only one place carries a post as drawn: the two Tensioner ears.** No anchor STR-02 found sits there.
  - The rest of the envelope is free space with no material at post height.
  - Every moved anchor needs a new part: a bracket on the body plates, or a bracket between the limbs.
- **Feasible means only this:** a post of today's CableKnob size fits, and the cable path is clear in both poses and through the whole simulated stroke.
  - Bracket strength and stiffness are not checked.
  - Bracket clearance to the carriage and lever at full draw is not checked (CAD-02).
- **The 0.100 mm CableKnob asymmetry is kept.** The knobs sit at y +27.677 and −27.777.
  - The two ear regions differ by 0.1 mm in y and by 0.3 mm² in area.
  - The CAD cable mesh is symmetric (±27.67 at the knob), so on the −Y side the cable and the knob disagree by 0.1 mm.

## 2. Free z band for the cable

| Item | z (Load) | z (Preload) | Source |
|---|---|---|---|
| Cam secondary track (groove centre) | **21.18** | 21.30 | LeftCam sections; = axle z − 2.10. The Load cam sits 0.12 mm low |
| Cam primary track | 25.38 | 25.50 | String meshes, cam groove |
| Cam body | 19.08–27.48 | 19.20–27.60 | LeftCam |
| Gap between the tip clamps | 18.68–27.88 | 18.80–28.00 | ExtLimbClamp / LimbClamp |
| Limb faces: lower limb 25mm Limb-2/-4 | −8.20 … **16.80** | same | limb meshes (centre 4.30) |
| Limb faces: upper limb 25mm Limb-1/-3 | **30.00** … 55.00 | same | limb meshes (centre 42.50) |
| CableKnob groove today | **19.99** (R 6.00; flange R 7.50, z 18.00–22.00) | same | CableKnob-1/-2 |
| Cable (Ø3.0) | 20.0 at the knob → 21.17 at the cam | | LoadSecondaryString |
| Primary string (Ø3.0) | **23.89–26.89** | 24.00–27.00 | string meshes |
| Body plates top | 23.00 | | OutPlateV2, MidPlateV2 |
| BoltGuide (\|y\| ≤ 3.40) | 20.39–25.34, groove floor 23.23 at x −120 | | BoltGuide section |
| Bolt | not in the CAD | | |

- **Free band for the cable:** from 16.80 (lower limb top face) to 23.89 (primary string bottom). Today's cable occupies 18.49–22.68.
- **Clearances today:** 1.69 mm to the lower limb at the knob end; 1.21 mm to the primary string at the cam end; 7.32 mm to the upper limb.
- **Today's cable on its way** (`what_todays_cable_passes` in the json; 40 points along the straight leg, Load and Preload):
  - it passes between the two limbs of its pair: 1.99 mm above the lower limb and 7.2–7.8 mm below the upper one, at x −114 … −104;
  - it passes over nothing static: no plate, handle or riser;
  - in Preload, the primary string passes 1.7 mm above it near the cam (x −92.8);
  - the flanges of its own cam sit above and below it at the tangent point, which is expected: the cable runs in the groove.
- **A cable cannot cross the body.**
  - At the cable's z the plates are solid up to 23.00.
  - Above the plates, the primary string occupies 23.89–26.89 and the bolt sits above the groove floor at 23.23.
  - The secondary track is at 21.18 and the cam is frozen, so the cable cannot be raised over the body.
- **This is why B(−165, −15) is reported not feasible.**

## 3. Where a post can sit, per carrier

Rule (`assumed`):
- a post of today's CableKnob size, keep-out R 8.0 (flange R 7.5 + 0.5);
- clear of every static part at post height (z 18.25–23.0);
- clear of both cams and tip clamp stacks over the whole stroke: the CAD Load and Preload poses, plus the simulated sweep of the CAD strings and of the frozen build.

The blue dashed outline in the figure is the result. Polygons are in the json, `carriers`.

| Carrier | Region for the post centre | Material for the post | Holes or pockets within 5 mm |
|---|---|---|---|
| **Tensioner ear +Y** (as drawn) | x −199.9 … −187.4, y 24.6 … 28.4. Area 17.0 mm² with a new M6 hole (R 3.2 + 3.0 wall). **No point** carries the Ø15 flange fully on the ear: today's knob overhangs. Today's post is inside the region | Ear z 12.90–18.00, 5.10 thick, top 18.00. Knob held by an M6x16 countersunk screw, washer and nut under the ear | Knob slot centred (−190.58, 26.95), about 11.1 × 6.3 mm (oblique, about 15° to x, approximately an arc). Today's screw is at its forward-outboard end, 3.05 mm from the end wall |
| **Tensioner ear −Y** (as drawn) | x −199.9 … −187.5, y −28.5 … −24.8. Area 16.7 mm² | same | Slot centred (−190.58, −27.05) |
| **Handles** (top face, z 23.0) | **None.** RiserLeft/Right (z 16.80–30.06, x ≤ −235.64), RiserClamp, M4 screw heads and TopHandle cover the top face. A post here would put the groove at z ≥ 25.0, inside the primary-string z band | Handle plates 13 mm thick (y 10.5–23.5), top 23.0 | – |
| **Body plates +Y / −Y** (new bracket on the OutPlateV2 outer face y ±12.5) | Outboard of \|y\| 20.5, x −265.7 … +12.0, outside the limb sweep. About 17 700 mm² per side, most of it out of reach | OutPlateV2 is 2.0 mm thick. At the cable's z only the rail above the front slot is there: z 19.1–23.0, 3.9 mm high, from x −164.97 forward. Rear of that, the plate is solid z 8.1–23.0 | Openings in the face above z 15: Ø3.0 at the nut pivot (−185.99, z 16.0) and the sear pivot (−195.09, z 14.31) on +Y (**Ø2.5** on −Y). Front bolt Ø3.2 at (10.3, z 18.0). Front slot z 14.9–19.1 |
| **Between the limbs +Y / −Y** (gap z 16.80–30.00) | Inside the limb sweep, x −248.9 … −98.2, y ±48.9 … ±117.6. About 5 100 mm² per side. No carrier forward of the riser | Nothing is there. At the root, RiserLeft/Right fill the gap (z 16.80–30.06, 13.26 thick, x ≤ −235.64). A bracket inside the limb sweep must stay within z 16.80–30.00, below the knob (z 16.8–18.0, only 1.2 mm with today's knob) or above it. Above it, it would cross the primary-string sweep (z 23.89+) wherever that sweep passes | Riser holes are in the json (`riser_holes`) |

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
- **The Tensioner slot is at its end.** Today's knob screw sits at the forward end of its slot, 3.05 mm from the end wall. It has no travel left in the direction that slackens the cable.
- **The sim does not match the CAD Load pose.** The twin's `draw_force` with the CAD strings (ΔLp 0, ΔLs 0) puts the full-draw axle at (−68.77, 45.25), φ 79.29°. The CAD Load has (−69.26, 47.32), φ 79.92°: 2.1 mm and 0.63° apart.
  - The moving footprints here are the CAD meshes re-posed on the sim path, so they carry this offset.
  - The margins in §1 (2.5 mm and up) are larger than this offset.
