# CAD-D5 handoff: the trigger's small parts (2026-12-04, round 3)

Status: **needs_human** for one conflict; everything else is done and saved. TRIG-HW 8.1–8.4 are in the CAD: plate holes,
detent and deletes; both trigger halves; the seven new parts; A. Slider mated with deterministic mates. PX2 is saved with
nothing outside the trigger moved in Load or Preload. Zero rebuild errors, every sketch fully defined, STEP exported.
The interference sweep over the motion (trigger −1.6…22.3°, sear −34.7…+2.03°, nut −4.6…51.6°, Safe) is clean apart from
designed contacts, **except the safety bolt's two ends, which sit inside the cocking lever's crank plates**
(PlateArm 5.660 mm³, PlateArm_ M 2.332 mm³, Load and Preload). Change log: `docs/cad/CAD-D5.md` (§6–7 for round 3).
Snapshot: `data/cad_snapshots/2026-12-04_CAD-D5_trigger_hw.json`.

## For Gabriel: the safety bolt and the cocking lever

**Plain.** The cross-bolt safety has to stick out of both sides of the frame so a finger can push it. Just outside the
frame, on both sides, sit the two plates of the cocking lever, and they cover the bolt's ends. With the bolt as designed,
the lever plates and the bolt occupy the same space.

- **(a) Keep the bolt only as the trigger's stops, no safety catch for now.** Shorten it to 25 mm so it ends flush with
  the frame plates, fixed in the "Fire" position (the lever plates, 0.1 mm away, keep it from sliding out). The trigger's
  rest and overtravel stops and the bush adjustment work exactly as now; nothing else changes. A safety catch is designed
  later, somewhere the lever does not cover. Turning the eccentric bushes then needs the lever swung open.
- **(b) Keep the safety, cut the lever.** Trim the lever's boss around its pivot from R5.0 to about R4.5 and cut an open
  notch in both lever plates for the bolt ends. The bolt then sticks out only about 0.6 mm past the lever plates (hard to
  push), and the lever's crank root, which carries the cocking load, loses material and needs a new strength check.
- **(c) Move the safety.** Put the bolt, its bushes and the trigger's ring and keyhole somewhere outside the lever's
  footprint: TRIG-HW's safety layout and this task's trigger edits are redone.

**Recommendation: (a)**, because it changes one small part and keeps every trigger function the simulations use. The
safety catch becomes its own later task.

Numbers: lever pivot B(−229.887, 6.0); crank plates at |y| 12.6–16.9 with an R5.0 boss; bolt centre B(−223.0962, 6.5142),
6.81 from the lever pivot, near edge 4.81 (0.19 inside the boss at every lever angle; at stow the plate body also covers
its rear half). Bolt ends at y +17.5 / −14.5 (Fire) and +14.5 / −17.5 (Safe); frame plates' outer faces at ±12.5.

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
    identical poses in A. Slider and in PX2 Load/Preload (≤ 1e-7), so they stay.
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
