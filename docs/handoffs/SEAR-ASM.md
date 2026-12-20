# SEAR-ASM: A. Slider matches the approved sear stop (2026-12-20)

## Plain summary
A. Slider now shows the sear stop Gabriel approved. The sear spring sits on its moved pin. The old round stop sleeve
and its dowel are switched off (suppressed, still in the file). The new 7075 backer bar sits in the two plate slots
with the printed 98A block on it. The assembly rebuilds with no errors and no mate errors. Only A. Slider and the
backer bar's length changed in his CAD folder: the bar is 14.8 mm, not the 18.9 mm assumed, because the assembly has
15.0 mm of room between the two outer plates. The sear's lug meets the block at −33.4°, exactly where SEAR-CAD designed it.

Putting the parts together showed two fits that the approved parts do not meet. Nothing was improvised to hide them:
1. **The new spring's coil is 0.8 mm too long for its gap.** The 1.4 mm wire × 3 turns coil is 5.6 mm long, but the
   two spacers on pin D leave 4.8 mm (the old coil was exactly 4.8). It goes 0.4 mm into each spacer.
2. **One side of the sear brushes past the bar.** The plain side of the sear (+y side, where the lug was not extended)
   passes 0.030 mm over the bar's top face when latched, and 0.021 mm at +2° of cocking over-travel. The rule for a
   moving part is 0.2 mm. The gap opens to 0.28 mm by −10° of the firing swing.

Picture: `docs/cards/SEAR-ASM_fits.png`. Full numbers: `docs/cad/SEAR-ASM.md` and
`data/cad_snapshots/2026-12-20_SEAR-ASM.json` (measured in CAD, read back from disk).

## What was done
- Backup first: `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-ASM_before_2026-12-20_A_Slider.zip`, sha256
  `afcb5d73af09e6182c8cfb3dd6037f0678e92282069eedf4e0dbd586b2f5123b`. The A. Slider inside it is sha256
  `d58ca1431e0d3fed93c554fbc0dd8af87414ffac3e9cbd5b1d94b3c6e2138b3a`, the same file SEAR-CAD measured on 12-19.
  Inventory before: 209 CAD files (size, mtime, sha256).
- SearSpring-1: Distance55/57 deleted, Distance56 (axial face distance) kept, Concentric89 coil bore → StopDowel3x24-4.
  Only the spring moved: 2.5 mm, to B(−210.50, 12.25).
- SearStopSleeve-1 and StopDowel3x24-1 suppressed.
- BackerBar7075-1 is centred in both MidPlateV2 slots (all eight faces 0.050 mm from the walls, ends 0.1 mm from the
  MidPlate2 faces), with Lock1 to SliderBody_MidPlateV2-1. StopBlock98A-1 is on the bar, y −5.5..+2.6, with Lock2 to
  the bar.
- BackerBar7075 length 18.9 (assumed) → 14.8 mm (measured room 15.0 mm). part_check clean, flat_mill_check 0 FAIL.
- Read back from disk: What's Wrong empty, 154 mates, 0 mate errors. Inventory after: 209 files, 207 identical,
  changed = A. Slider + BackerBar7075.

## Interference before / after (latched, mm³, measured in CAD)
| pair | before | after |
|---|---|---|
| spring / pin D dowel | 25.43 | 0.0 |
| sear / spring (S1 leg contact) | 5.92 | 0.374 |
| spring / old stop sleeve | 2.42 | — (suppressed) |
| spring / spacer A, B | 0.55-0.63 each | **2.614 each (coil 0.8 mm too long)** |
| spring / pin C (S2 leg contact) | 0.19 | 1.01 |
| sear / nose dowel | 0.001 | 0.001 |
| bar / block (drawn key press, ≈ 0.02 mm deep) | — | 0.365 + 0.042 |

Over the swing (+5° to −50°, 14 poses plus 1° steps near latch and first contact), see the table in `docs/cad/SEAR-ASM.md`.
- Sear to bar: min 0.021 mm at +2°.
- Sear to block: 0.90 mm latched, first contact at −33.4°.
- Coil body to sear: ≥ 8.85 mm.
- No new contact with pin D, pin C, the spacers, the nut or the plates in the working range.

The spring legs: the rigid CAD part keeps his drawn legs, 158.36° apart (201.64° measured the other way). Installed
they are at 192°, with S1 resting on the sear and S2 on pin C, so the two leg overlaps are those contacts.

## Question for Gabriel (picture `docs/cards/SEAR-ASM_fits.png`)
Both fits are small part edits outside this task's "only these edits". They fit inside SEAR-MARGIN, the geometry-margin
study he already approved, which works on copies and brings one card. Suggested fixes, for that card:
1. **Coil vs spacers:** shorten SearSpringSpacerA by 0.8 mm (5.675 → 4.875 mm) and move the axial distance (Distance56)
   by 0.4 mm. The S1 leg then lands at y 3.57..4.97, still on the sear's +y cheek (3.5..5.43). Spacer B is only
   0.525 mm, so it cannot take the cut.
2. **Cheek vs bar:** give a 0.2 mm moving clearance where the block does not cover the bar. Options: a ≥ 0.25 mm
   relief on the bar's top face over y +2.6..+7.4 (garage file or mill on a 7075 part he machines), or trim the sear's
   +y cheek outline by 0.25 mm there. The bar relief disturbs less (the sear's FE rows stay as they are).

## Decisions
- **"The existing face distance" = Distance56.** Of SearSpring-1's three distance mates, Distance56 is the one along the
  pin (plane normal y). It is kept; Distance55/57 (in-plane) are deleted. Alternative: keep one in-plane distance. That
  would over-define the spring against the concentric.
- **Spring rotation about pin D left free.** The spring is under-defined about the pin, as it is physically (its legs
  hold it). Nothing moved on rebuild. An angle mate was not in the approved edits.
- **Coil centred on the pin (concentric, as approved).** Loaded, the real coil seats 0.6 mm off the pin along the legs'
  push (`docs/sear_cad/spring_s18.json`). SEAR-CAD's 0.235 mm coil-to-trigger-sweep row was computed at that seated
  place, so the CAD (centred) is not the loaded position for that row.
- **Bar length from the assembly: 14.8 mm.** The room is 15.0 mm between the SliderBody_MidPlate2 faces, which are
  solid over the slot. 0.1 mm end play each side covers his ±0.1 mm cut. The spec's step 4 allows a length edit. So
  BackerBar7075 changing in the inventory is the authorised length edit, not an "anything else" restore case.
- **Lock mates for the bar and block.** Two 0.05 mm face-distance mates over-defined the flexible slider (FrontPin_PathMate
  and a cascade of warnings), so I deleted them, the slider rebuilt clean, and I used Lock mates instead. The bar is
  centred first in its 0.05 mm fit (all eight walls 0.050 mm). The block is in the frame both parts were drawn in, so
  its key is where SEAR-CAD drew it. Alternative: fix the components, which hides the reference. Lock keeps them tied
  to the plate.
- **Block against the −y MidPlateV2 face (y −5.5..+2.6).** Centred (±4.05), it went 0.07 mm³ into the sear's +y cheek,
  because the lug is extended 5.25 mm on −y and only 3.5 on +y. The plate face is the only axial locator the block has,
  and the old sleeve sat there. The block then covers the lug over y −5.25..+2.6 = 7.85 mm of its 8.1 mm.
  - Estimate (linear in loaded width): the soft-end stop ratio goes 1.31 → ≈ 1.27, still ≥ 1.25, margin ≈ 1.6 %.
  - This is an estimate, not a re-solve. It goes to SEAR-MARGIN, which is studying that ratio. A block 0.25 mm longer
    (8.35) would cover the lug's whole width.
- **Not restored.** Every edit went as specified, and the inventory shows only A. Slider plus the authorised bar
  length. The two fits come from the approved parts themselves. The assembly now shows them truthfully, which is the
  task's point. Restoring would put back a spring 25 mm³ inside its pin.
- **No twin mesh pack.** The viewer's 12-17 pack predates every SEAR-CAD part edit (sear lug, plates, spring). CAD-sync
  already holds a pending refusal for them (`data/cad_sync/pending/2026-12-19_cadstale.json`). A pack of A. Slider
  alone would not make the twin consistent, and the resync belongs after SEAR-MARGIN's edits.
