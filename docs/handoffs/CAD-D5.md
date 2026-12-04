# CAD-D5 handoff: the trigger's small parts (2026-12-04, stopped)

Status: **needs_human**: SolidWorks stopped answering while reopening PX2 (one core at 100 %, more than 13 minutes). The
lock (§6) says stop at once. Done and saved, each with zero rebuild errors and fully defined sketches: the plate holes,
detent and deletes (TRIG-HW 8.1), both trigger halves (8.2), the seven new parts (8.3) and A. Slider with its new mates
(8.4). Not done: PX2 (not saved, unchanged on disk; Load needs the fix in `docs/cad/CAD-D5.md` §6), the interference
sweep over the motion, STEP exports. Change log: `docs/cad/CAD-D5.md`. Snapshot:
`data/cad_snapshots/2026-12-04_CAD-D5_trigger_hw.json`.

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
12. **Lock mates for the small carried parts and Tangent2 for the trigger rest. These were the wrong choice in PX2 Load:**
    - Lock keeps each flexible instance's own pose;
    - the tangent has two roots.
    - The next session should restore CAD-D4's Angle4 for the rest pose and give the bushes deterministic mates
      (`docs/cad/CAD-D5.md` §6).
