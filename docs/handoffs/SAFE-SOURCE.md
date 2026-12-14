# SAFE-SOURCE handoff: the safety bolt from stock hardware (2026-12-14)

**In plain words.** The safety bolt keeps exactly the shape Gabriel already has in the CAD: a Ø4 pin, 32 long, with two
detent grooves and a thin neck. It is no longer turned and hardened from silver steel. It is now an **M2.5 threaded rod
with four short sleeves cut from Ø4 x 1 steel tube**. The sleeves are tapped M2.5 (the tube's Ø2.0 bore is already the
tap drill) and screwed onto the rod. Where two sleeves meet, their 0.5 x 45° chamfered ends form the V-groove the
Ø0.8 wire clicks into. The bare rod between the inner sleeves is the neck. Nothing else changes: the plates, the
trigger halves, the wire and its groove stay as CAD-SAFE drew them. The one new requirement is that **the two middle
sleeves must measure 3.98-4.00 on the outside**. A thinner sleeve lets the trigger travel further before Safe stops
it.

Labels: geometry and clearances are design values read from the CAD. The break angle is `simulated` (hw_twin, via
SAFE-NEW). Stresses, material strengths and the push force are `assumed` (hand and beam models). Nothing is measured.
Script: `docs/safe_source/safe_source.py` → `docs/safe_source/safe_source.json` (it reuses SAFE-NEW's keyhole geometry
and detent model).

## The bolt (frame B, Fire position; distances from the +y end)

| Piece | From the +y end | Stock and work |
|---|---|---|
| S0 end cap | 0-2.40 | tube Ø4 x 1, tapped M2.5; chamfer 0.3 at the end, 0.5 x 45° toward S1 |
| S1 (red band 2.9-4.8, shows in Fire only) | 2.40-5.40 | tube, tapped; 0.5 x 45° at both ends |
| S2 (blocks the trigger in Safe) | 5.40-11.95 | tube, tapped; 0.5 x 45° toward S1, 0.2 at the inner end |
| neck | 11.95-23.05 | bare M2.5 rod (Ø2.5) in the trigger halves' 3.00 slots |
| S3 (Fire stop on TriggerRight) | 23.05-32.00 | tube, tapped; 0.2 / 0.3 chamfers |
| rod | 0.5-31.5 | DIN 976-1 M2.5, A2 or 8.8; blue threadlocker under S0 and S3 |

- The grooves are at 2.40 (Safe) and 5.40 (Fire), 90° and 0.5 deep, the same as SAFE-NEW.
- Assembly: put S3 on the rod and push it through from the −y side. Then screw S2, S1 and S0 on from +y, and
  tighten S0 to lock the stack.
- The neck length (11.10) and the S3 position are set on assembly with calipers. This is adjustment instead of a
  tight band (lock §6).
- Mass 2.42 g (CAD: 310.61 mm³ at SolidWorks' 7.8 g/cm³ for plain carbon steel).

## Designs compared

| | 1. Rod + tube sleeves (**chosen**) | 2. Review idea 9: M3 x 35 12.9 + two Ø4 sleeves | 3. Retracting pin: Ø4 shoulder screw from +y | 4. Rotary selector on a stock Ø4 rod (SAFE-NEW B) |
|---|---|---|---|---|
| Parts | M2.5 rod (P29), Ø4 x 1 tube (P28), Ø0.8 wire (P05), threadlocker (C02) | M3 x 35 12.9 (kit), Ø4 x 0.5 tube, wire | Ø4 x 12 / M3 shoulder screw (Misumi MSB4 type), M3 ball plunger | Ø4 rod, thumb lever, 2 shaft collars, ball plunger |
| Prices | P05 7.55 € (read). P28, P29 **not read**: leads in the shopping list | kit + tube, not read | not read | not read |
| What he machines | cut 4 sleeves and the rod, tap M2.5 x 4, chamfer, measure S1/S2 OD | cut 2 sleeves; **re-cut both trigger halves** (below) | tapped hole for the plunger in a 2.0 plate edge | flats on the rod, lever, keyhole in TriggerRight |
| How it blocks | S2 in TriggerLeft's pocket, as SAFE-NEW | as SAFE-NEW | pin end into TriggerLeft's pocket | round of the rod in both halves |
| CAD change | **SafetyBolt sketch only** (neck Ø2.6 → 2.5, 30° shoulders → square) | trigger slots 3.0 → 3.4 and the keyhole moved in both halves | new plate hole, new pin, wire unused | new parts, both halves, lever |
| Verdict | **passes every check** (below) | **fails geometry**: an M3 shank is 2.86-3.00 in a 3.00 slot. Widening the slot moves the Safe stop about 1.7° later, which uses up the 0.85° margin. Also nothing locates the sleeves axially and there are no V-grooves | no positive outward stop and no second detent position without new plate features (no room inside: TriggerLeft sits against MidPlateV2's window) | more parts; collars Ø8-10 inside the lever's reach |

What I found when checking the trigger hardware review (idea 9):
- The 560 MPa neck figure is right in SAFE-NEW's beam model (1333 N·mm on a Ø2.9 shank gives 557 MPa).
- The design itself does not fit the 3.00 slot, as shown in the table.
- "Soft sleeves bed in": in design 1 the sleeves are cold-drawn steel at 73.5 MPa bearing, so no bedding in.
- "Keep the wire detent": agreed, kept.

## Checks (same as SAFE-NEW passed), design 1

| Check | Result | Limit | Margin | Label |
|---|---|---|---|---|
| Safe stop, margin to the break | S1/S2 OD 4.000: stop 1.034° nominal, **0.853°** worst case (CAD R0.3 waist +0.040° included). OD 3.990: 0.749°. **OD 3.980: 0.645°**. OD 3.920 (E235+C ±0.08 band edge): 0.02° | ≥ 0.89° (SAFE-NEW, sharp waist) / 0.85° (CAD-SAFE, as drawn) / ≥ 0.64° (TRIG-HW's original rule) | ≥ 0.645° at OD ≥ 3.98; 0.853° at 4.000 | stop geometry design, break simulated |
| 150 N yank in Safe: sleeve S2 bending | 735 N bolt force. **302 MPa** (tube with the rod; 321 for the tube alone) with the supports at the plate layers' mid-planes (SAFE-NEW's model). 181 MPa with the supports at the hole edges | E235+C Re ≈ 384 (0.8 × Rm min 480, assumed) | **1.27** (conservative), 2.1 | assumed |
| 150 N yank: neck (rod core Ø1.93) | **133 MPa** (−y prop model). 0 without the prop | A2 Rp0.2 210 (assumed); 8.8 640 | 1.58 (A2) | assumed |
| 150 N yank: TriggerLeft bearing | **73.5 MPa** (2.5 engaged, was 2.3) | 250 (7075) | 3.4 | assumed |
| 150 N yank: MidPlateV2 bearing / shear-out | **134 / 107 MPa** (138 / 110 with no −y prop) | 250 / 160 (6061 shear yield) | 1.87 / **1.45** | assumed |
| 45 N pull cap in Safe | S2 91 MPa, neck 40, TL bearing 22 | as above | ≥ 4 | assumed |
| Lever sweep clearance | outer shape unchanged: Ø4 max and ends at y −14.5 / +17.5, the same as CAD-SAFE (part box read from the CAD). So **5.03** to the whole sweep (SAFE-NEW); CAD-SAFE's 17 poses: clear | ≥ 5.0 | 0.03 | design |
| Detent hold | groove 90°, 0.5 deep (two 0.5 x 45° chamfers): push **9.0 N** to switch, wire 1432 MPa = 0.60 Rm. Groove depth 0.4 / 0.6 gives 7.9 / 10.1 N. Seated preload 3.6 N. Against vibration the 2.42 g bolt needs about 3700 m/s² (≈ 380 g) to move | push 6-12 N (SAFE-NEW bench) | in band | assumed |
| Interference (CAD, A. Slider) | Fire: 0.0 mm³ against all 9 neighbours (both trigger halves, all 6 plates, the wire). Safe (bolt moved 3.0 toward −y): 0.0. Over-push 5.5: 0.0 (S2 stops at TriggerRight's face, 0.05 short). Over-pull 0.3: S3 touches TriggerRight (0.0001 mm³), the designed Fire stop | none apart from designed contacts | | design |

**Sensitivity (rule 2).**
- The sleeve OD governs the stop: about 0.10° of margin per 0.01 mm of undersize, through the hole play and a later
  contact on the waist. Hence the 3.98-4.00 acceptance.
- Tube grade governs the yank stress. E235+N (Re 235, the common hydraulic tube) would yield locally at the 150 N
  abuse load in the conservative model (0.73). It would still block the trigger, but the shopping list asks for +C.
- Groove depth: ±1.1 N of push per ±0.1 mm.
- Plate stresses are ≥ 1.45 away from their limits.

## CAD (Gabriel's SolidWorks)

- **Backup** checked before the first save: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-14_SAFE-SOURCE_run2.zip`.
  testzip clean, 220 files; `Components/SafetyBolt.SLDPRT` and `Assemblies/A. Slider.SLDASM` byte-identical to the
  live files before the edit (sha256 5fe6d4c18a32…, b7dbba2ccb0d…).
- **SafetyBolt.SLDPRT**: `Sketch1` edited in place (lock §6): D4 0.70 → 0.75 (neck Ø2.6 → Ø2.5); D10 and D11
  120° → 90° (square sleeve ends).
  - Still fully defined, 0 rebuild errors, What's Wrong empty.
  - Material Alloy Steel → Plain Carbon Steel. Description property added.
  - Volume 311.677 → 310.610 mm³. Saved once.
- **A. Slider**: opened and rebuilt. What's Wrong is empty and no mate is in error. Interference as in the table above.
  Closed **without saving**: nothing in it changed, and the dirty flag came only from the rebuild (CAD-SAFE decision
  6).
- No other file was saved, renamed or deleted.

## Twin

- CAD re-read: `python -m tools.cad_sync cosmetic --tag safesource --no-mesh` (read-only, guard).
- SafetyBolt accepted into the twin's CAD reference with `accept SafetyBolt --by SAFE-SOURCE`. Its registry recipe is
  "re-run SAFE-NEW's safety and interlock checks", which this task did.
- Result: see "CAD re-read result" below.
- The twin draws the bolt as a static steel mesh (`tools/mesh_pipeline.py` name rule). No sim reads it.

## Shopping list

- `docs/procurement/shopping_list.csv`, `SHOPPING_LIST.md` and the Excel file (`OneDrive\PX2\SHOPPING_LIST_2026-12-14.xlsx`,
  rebuilt by `make_xlsx.py`; every price checked against the CSV) are updated.
- **P25 removed.** P05 (wire) back in order B: B 111.94 → **119.49 €**, all orders **196.74 €**.
- New P28 (tube Ø4 x 1 E235+C) and P29 (M2.5 rod DIN 976-1). No price was read for either (amazon.fr refused automated
  reads), so they stay out of the totals with their leads listed.

## Decisions

1. **Design 1: rod + four tapped tube sleeves, same outer shape as SAFE-NEW's bolt.**
   - Alternatives: designs 2-4 above.
   - Why: it is the only one that changes nothing but the bolt part. The plates, both 7075 trigger halves, the wire
     and its groove stay as drawn and checked by CAD-SAFE.
   - It is all stock plus cutting, tapping and chamfering.
   - Gabriel asked for the change, so no card (spec step 3).
2. **The CAD bolt stays one solid body** with the outer shape of the stacked parts, not five bodies.
   - Alternative: a multibody part or five new part files.
   - Why: the shape, the interference checks and the twin mesh are the same either way. New files would mean new
     mates in the flexible `A. Slider` (lock §6 crash note).
   - The parts list, lengths and chamfers are in the table above, and in the part's Description property.
3. **Sleeve OD acceptance 3.98-4.00 (S1, S2), margin ≥ 0.645° instead of SAFE-NEW's 0.89°.**
   - Why it differs: SAFE-NEW's bolt was a ground h6 part (no diameter tolerance). A drawn tube has one, and the stop
     moves about 0.10° per 0.01 mm.
   - At OD 4.000 the margin is CAD-SAFE's 0.853°. At 3.98 it is 0.645°, still above TRIG-HW's original ≥ 0.64° rule
     for the safety.
   - Alternatives: a bought ground part (none exists with a bore), or re-cutting the trigger keyhole (it edits his
     machined halves).
   - This is a selection on a part he measures, not a lowered limit: below 3.98 the tube is rejected.
4. **The yank check keeps SAFE-NEW's conservative support model (plate mid-layers)** and asks for cold-drawn tube.
   - Alternative: the hole-edge model (181 MPa, which would also pass with E235+N). Rejected as the governing case
     because it is the less safe reading.
5. **Square sleeve ends instead of the turned 30° shoulders.** S2 now engages TriggerLeft by 2.5 instead of 2.3, and
   the interlock (Safe refused off-rest) meets the jaws after 0.3 of push instead of 0.5-0.75. Both are equal or
   better.

## CAD re-read result

- Record: `data/cad_sync/records/2026-12-14_safesource.json`. PX2 Load was opened from disk and rebuilt: What's Wrong
  empty, 113 parts read. The 168 CAD files had identical size and time before and after (read-only). STEP copy:
  `OneDrive\PX2\STEP\PX2_2026-12-14_b.STEP`.
- What the guard saw for this task:
  - SafetyBolt: material Alloy Steel → Plain Carbon Steel, mass 2.400 → 2.423 g;
  - the neck cylinder r 1.30 → 1.25.
  - Accepted: `python -m tools.cad_sync accept SafetyBolt --by SAFE-SOURCE --record data/cad_sync/records/2026-12-14_safesource.json`.
    The tool also refreshed SafetyDetentWire's entry, which it groups with the bolt. The wire is unchanged: only its
    source line and read time changed.
- Refusals left for their owners (not this task's changes):
  - LeftCam / MirrorLeftCam +1.13 % (FE-1212's 12-13 cam edit, already listed by CAD-TOUCH).
  - Placement noise of 0.0000-0.0002 mm on ArmSpacer, PlateArm(_M), PlateMidarmV2(_M) and the M4x14 screws.
- **The twin's mesh set is not rebuilt.** It stays blocked by the LeftCam acceptance, as after CAD-TOUCH. The mesh
  still draws the old neck, 0.05 mm larger in radius, and no sim reads the bolt. The next
  `python -m tools.cad_sync cosmetic` after the cam is accepted brings the new bolt in with everything else.
