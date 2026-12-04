# CAD-D5 handoff: the trigger's small parts (2026-12-04, round 4)

Status: **ready**. TRIG-HW 8.1–8.4 are in the CAD: plate holes, detent and deletes; both trigger halves; the seven new
parts; A. Slider with deterministic mates only (no Lock mates left). Round 4 applied Gabriel's decision (a) of 12-04 09:00:
the safety-stop bolt is now 25.0 long, flush with the frame plates, a fixed stop only. A. Slider and PX2 are saved, zero
rebuild errors, every sketch fully defined, nothing outside the trigger moved in Load or Preload. Interference over the
trigger, sear, nut and lever motion is clean apart from designed contacts. Change log: `docs/cad/CAD-D5.md` (§8 for round 4).
Snapshot: `data/cad_snapshots/2026-12-04_CAD-D5_trigger_hw.json`.

## Gabriel's decision (a): the bolt as a fixed stop, no safety catch for now

- **What changed.** SafetyStopBolt is 32.0 → **25.0** long. With the trigger at rest its ends are flush with
  OutPlateV2 / its mirror at y ±12.5, 0.1 from the lever crank plates (PlateArm / PlateArm_ M at |y| 12.6). The rest stop,
  the overtravel stop and the eccentric-bush adjustment are unchanged: the bolt's geometry inside the plates is at the
  same world position (rest contact 0.000°, overtravel contact at 20.51°, as round 3).
- **The safety function is removed for now.** The Safe groove, the red band and the Safe position no longer exist on
  the part: they were in the 7 mm that was cut off. The trigger halves keep their safety pocket and keyhole (decision (a):
  SAFE-NEW designs a manual safety later, outside the lever's footprint). **The twin and TRIG-HW's notes must not assume
  a Safe position.** `docs/trigger_hw/trig_hw.py` still computes Safe-position numbers (`safe_travel_TR_deg`,
  `safe_load_N_at_150N_finger`, the Safe bearing stress); they describe a part that is no longer built. They were not
  changed here, because they are another task's record.
- **What holds the bolt axially, in every lever position** (from CAD, PX2 Load and Preload):
  - **The detent wire, always.** It sits in the Fire V-groove at y 12.25 (0.10 mm³ designed preload overlap, as before).
    The groove's −y flank is complete. Its +y flank runs out through the bolt's end face, which ends at r 1.95.
    - The holding force does not drop, because the 45° flank is unchanged where the wire touches it (the contact at
      y 12.43 is inside the end at 12.5).
    - To pop out toward −y the wire has to lift **0.146 instead of 0.196** (`assumed`: wire Ø0.5 seated in a 90° V
      0.3 deep).
  - **With the lever stowed (α 7.0°)**, the crank plates' edges are a backstop. With the bolt slid along its axis, the
    first lever contact comes between 0.3 and 0.5 mm toward +y (PlateArm edge break, 0.011 mm³ at 0.5) and between 0.5
    and 1.0 mm toward −y.
  - **With the lever opened past about 10°**, only the R5 boss is left, and it catches the bolt only after about 1 mm
    (0.0001 mm³ at 1.0, 0.285 at 3.0). The detent wire is then the real retention.
  - **With the trigger pulled**, TriggerRight's band also sits in the bolt's Ø2.6 neck (0.13 each side, round 3). At
    rest the keyhole lets the Ø4 pass, so it does not hold the bolt.
- **Agent-measured finding (round 3) that led to this decision:** the lever's straight edge covered the bolt end 0.86
  deep at stow, not only the R5 boss. Round 4 adds that the cover is not constant over the lever travel, as round 3's
  "the boss covers 0.19 at every lever angle" said. At stow the plate material over the bolt starts at |y| 12.73 (the
  plate edge break), not at the 12.6 face. Once the lever is open, only the boss reaches the bolt's footprint (numbers
  above). Round 3's overlap volumes are reproduced exactly with the bolt shifted back to its old position: 2.3323 mm³ at
  −2 mm against round 3's 2.332.
- **Clearance over the full lever travel**: A. Arm-1 turned about the lever pivot through α 7.0 → 139.7° (15 poses),
  Load and Preload. Bolt, both eccentric bushes and the detent wire vs PlateArm-1 / PlateArm_ M-1: **no interference**.
  The bolt also stays clear from −135° to +135° about stow (23 poses).
- **Volumes (from CAD):** SafetyStopBolt 353.387 → **267.050 mm³**, 2.721 → **2.056 g**.

## Decisions

1. **Ring drawn with the table's listed arcs** (outer R10.828, end caps R3.70), not the exact 1.5 offset of the keyhole.
   - The table says "slot ∪ keyhole offset 1.5" and then lists these arcs. The keyhole pocket's offset bulges 0.08 above
     the R3.70 cap, so TriggerRight's pocket wall is **1.42 at its top** instead of 1.5.
   - That side is unloaded: in Safe the bolt bears on the pocket's lower wall (pull direction), ≥ 1.5.
   - Alternative: draw the union exactly. It adds a 0.08 bulge and a concave kink that needs one more R1.1 blend.
2. **Three Run 1 features of TriggerLeft deleted**, with their own fillets and chamfers:
   - Boss-Extrude2, the rear tab that carried the old spring seat. The ring contains it except two corners 0.27 / 0.35
     beyond the ring, with no function.
   - Cut-Extrude2, an R2.5 / R20 scallop on the blade's rear edge at z −6. TRIG-HW's tower fills it; it would cut through
     the spring channel.
   - Cut-Extrude3, the spot face (TRIG-HW 8.2 "remove").
   - Chamfer4 lost its scallop edge and was re-created on its other two edges.
   - Alternative: keep the tab and blend the ring into it. That gives two extra internal corners for no function.
3. **Plunger 6.5 long (table 5.0) and spring seat at 31.16 from the bolt contact (table 29.9).** TRIG-HW's own numbers do
   not fit together:
   - its plunger tail sits 0.5 inside the 2.9-wide section, where the Ø3.8 spring cannot reach it;
   - its seat leaves 24.4 for a spring installed at 24.66.
   - With a 6.5 plunger the spring starts past the 2.9 → 3.9 transition and stays at 24.66, so 20.8 N and 150.3 N·mm are
     unchanged (`assumed`). The plunger is still guided over 5.5 at rest, 2.9 at full pull, as TRIG-HW intended.
   - Alternative: shorten the narrow section to 4.5. That gives a shorter guide and the same seat mismatch.
4. **Bolt V-grooves at 2.25 and 5.25 from the +y end (table 1.7 / 4.7).**
   - The wire lies in a 0.5-deep plate groove, so its centre is at y 12.25. It reaches the bolt through the bush's
     0.8-deep rim notch (y 11.7–12.5).
   - The table's grooves fall at y 12.8, outside the plate, where no wire is.
   - Red band 2.7–4.5: hidden in Safe (2.0 protrudes), visible in Fire.
   - Alternative: lift the wire onto the plate face. Then nothing holds it.
5. **Detent groove 1.2 wide (table 0.6)**, upper wall at z 8.6 as the table's. A 0.6 slot needs a Ø0.6 cutter, below the
   R0.6 strict minimum. The bolt pushes the wire against the upper wall, so the wire position (z 8.35) and the 0.41
   preload are unchanged.
6. **Blade thinning re-routed at the rear.**
   - CAD-D3's separator (R5.589 about the lower M3 screw) ended on the deleted scallop.
   - It now runs from the front edge to 225° and leaves to the rear on a 45° tangent line. The tower's plunger part and
     the screw boss keep full thickness.
   - Fillet7 R20, Chamfer4 and VarFillet1 (−3.700 mm³, CAD-D3's value) re-created under their names.
   - Alternative: thin the whole tower. That leaves 1.8 mm under the plunger section.
7. **TriggerRight inserts a TriggerLeft configuration "RightBlank"** (slot suppressed). The keyhole needs material where
   the left slot is, and a derived part cannot give it back. Alternative: a boss in TriggerRight to refill the slot (a
   patch).
8. **Bush hole located from the trigger pivot hole** (7.010 behind, 0.500 above: plate Y 12.990, B −222.8967), not at
   B −222.9.
   - The CAD trigger pivot is 0.0033 off the drawing's (CAD-D4 round 1 decision 2).
   - This keeps the bolt-to-trigger geometry, hence the rest contact, exact. Within the table's 0.01.
9. **Detent features kept on the mirrored −y plate too.** The mirror plate is a pure mirror of OutPlateV2; one program
   machines both. Alternative: a configuration on the plates.
10. **Liner gets the Ø2 nut-stop hole.** The 24 mm pin crosses the four IgliCoating liners, as CAD-D4's nut pin did.
11. **Sear spring legs drawn just clear of their seats:**
    - S1 6.88 long at −18.59°, 0.05 off the lobe flank;
    - S2 at 182.99°, 0.02 under pin C.
    - The installed included angle reads 201.6° (TRIG-HW quotes 197.2° from the coil axis): a simple solid, not a
      re-sizing.
12. **(Round 1, superseded by 13 and 14.) Lock mates for the small carried parts and Tangent2 for the trigger rest. These were the wrong choice in PX2 Load:**
    - Lock keeps each flexible instance's own pose;
    - the tangent has two roots.
    - The next session should restore CAD-D4's Angle4 for the rest pose and give the bushes deterministic mates
      (`docs/cad/CAD-D5.md` §6).
13. **Trigger rest: Angle4 restored (1.53458°), Tangent2 deleted** (coordinator, option (a)). The slot's rest cap touches
    the bolt at 0.000° (sweep). Alternative: keep the tangent with a limit; it has two roots.
14. **Bushes: Concentric + face Coincident + angle mate** (bush Right Plane, whose normal runs along the bore offset, at
    atan(0.5/7.010) = 4.0798° to A. Slider's Front Plane). It is β 0 written as geometry: the offset lies on the radial
    from the trigger pivot. Alternatives: plane-to-pivot-axis coincident (needs an axis entity on the plates; more
    fragile by API); keep Lock (it failed in PX2 Load). The other Locks (plunger, spring, sear spring, detent wire) read
    identical poses in A. Slider and in PX2 Load/Preload (≤ 1e-7), so they stay. *(Disproved in round 4, see 19.)*
15. **Spring seat: R0.6 reliefs past the seat instead of R1.1 corners.** With R1.1 corners the spring's square ground
    end rests on the corner rounds 0.77 before the seat. That shortens the spring by 0.77: +2.3 N (+11 %), and
    TRIG-HW's cocking rule (sear closing ≥ 1.5 × the trigger's opening push, 1.52 today) would fall to about 1.37.
    - Lock §6 gives a square mating part a relief.
    - Two R1.1 reliefs do not fit in the 3.9 width (they would leave no seat); R0.6 leaves a 1.5 flat and is cut by the
      same Ø1 mill as the detent groove (decision 5).
    - The walls stay 1.2.
    - Alternatives: widen the seat end to 6.1 (takes the 1.2 rear wall); accept the setback (breaks the 1.5 rule).
16. **Bolt groove shoulders outside 17.2–23.05, at 30° from the radial face (0.404 long).**
    - TRIG-HW's "TriggerRight free over the groove to 22.89°" and its 0.3 margins need the clean Ø2.6 over the whole band.
      Round 1's 30°-to-axis shoulders (1.21 long) inside the span left only 18.41–21.84, and TriggerRight hit them from
      5° of pull.
    - The steeper shoulder keeps the Ø4 engaged in TriggerRight's pocket in Safe at 2.30 (TRIG-HW 2.7): bearing about
      62 × 2.7 / 2.30 = 73 MPa against 250 allowable (`assumed`, hand scaling).
    - Alternative: 30° to the axis outside the span. That engages only 1.49 in Safe.
17. **Sear spring legs start at r 1.5 and S1 ends at 6.42** (angle −18.59° kept). The legs ran through pin D and the bore.
    S1's 1.2-square end crossed the CAD sear flank by 0.335: TRIG-HW's leg is a line ending on the flank at 7.0.
    Shortening keeps the drawn preload angle; turning the leg instead would mean about 4.5° (≈ 42 N·mm on 9.25 N·mm/°),
    a different spring.
18. **Bolt shortened by editing Sketch1 of Revolve-Bolt, part origin kept at the +y end** (round 4, decision (a)).
    - The +y chamfer, the Safe V-groove and the Ø4 land between the two grooves are deleted. D6 32 → 25. The neck
      dimensions are re-valued to keep the Ø2.6 neck at the same world y: D20 14.8 → 12.8, D21 8.95 → 6.95.
    - The Fire V-groove is re-dimensioned **0.25 from the end** (D4), 0.3 deep (D7), 45° flanks (D8 135°). It must stay
      at y 12.25, where the wire is, so it runs out through the end face, and the +y end has no chamfer: the edge there
      is 135°, not sharp. D9 re-adds the 0.7 neck depth, which had been dimensioned to a deleted line. The sketch is
      fully defined.
    - In A. Slider, Distance12 (end 5.0 out of the plate) is replaced by **Coincident139**, the end face flush on
      OutPlateV2-1's outer face (aligned).
    - Alternatives:
      - move the wire groove in the plate to put the V-groove 0.5+ inside the end. That re-cuts the plate, the bush
        notch and the wire.
      - make the bolt longer than 25. That is ruled out by Gabriel's flush ends.
19. **Lock3–Lock6 replaced by plane and face mates** (round 4). After the A. Slider edit, PX2's rebuild moved the four
    Lock-mated parts 0.23 m. The offset equals A. Slider's frame offset, so the Locks re-solved in the wrong frame.
    Restoring the poses did not hold through a rebuild.
    - SearSpring and DetentWire sit axis-aligned to OutPlateV2-1, so each gets three plane-distance mates to the
      plate's planes: SearSpring 27.8867 / 12.5 / 12.0, DetentWire 17.8867 / 0.25 / 8.35.
    - The plunger and the trigger spring each get three mates to TriggerLeft:
      - coincident on its inner face (y 0);
      - a distance to the channel wall: 1.45 in the 2.9 section, 1.95 in the 3.9 section;
      - a distance to the spring seat: plunger tip 31.16, spring front 24.66, decision 3's numbers.
    - No Parallel mates (lock §6 crash note). Every A. Slider component is unchanged to < 1e-8 after the change.
    - The new parts' reference planes are not standard (Front Plane's normal is the part X axis), so the planes were
      picked by their real normals.
    - Alternative: Fix the four parts in A. Slider. That is not a mate, and the plunger and spring ride with the
      trigger.
20. **The ~100 documents flagged dirty in the session were not saved.** PX2's positions at the start of round 4 matched
    round 3's saved file exactly (all 234 components, Load). TriggerLeft and TriggerRight read round 3's saved volumes
    (3528.426 / 3411.871 mm³). So the flags carry no real change. Saved: SafetyStopBolt, A. Slider, PX2. PX2 is left
    open, with one window.
