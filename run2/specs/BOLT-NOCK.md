# Spec for BOLT-NOCK: groove in the nock tab, plus the bolt twin fixes, in one pass (coordinator 12-11, from NOCK-CHK)

Added 2026-12-11 by the coordinator. NOCK-CHK (merged 12-11) recommends option (b): one shallow cross groove in the tab's
rear face. Gabriel asked for the check ("a flat butt seems like the string would risk slipping"). The coordinator
picked (b) under DESIGN_LOCK §0: it is one extra cut on the bolt, the frozen nut is untouched, and the string's worst
drop from the claws goes from 0.57 to 0.18 mm. Gabriel may veto.

Read first: `docs/handoffs/NOCK-CHK.md` (recommendation and §1 geometry), `docs/handoffs/BOLT-VANES.md`,
`docs/cad/BOLT-VANES.md`, `docs/cad/BOLT-G_design.md`.

## Do
1. **CAD (SolidWorks):** in `Bolt_B250.SLDPRT`, all configurations (B154 / B250 / B400):
   - Cut the groove exactly as NOCK-CHK states: R1.5, 0.35 deep, axis along y, centred 0.45 below the bolt axis, in the
     tang's rear face.
   - Sketch fully defined.
   - Read the mass per configuration.
   - Confirm the nut and claw gaps are unchanged at the latch: the groove only removes material.
   - STEP and snapshot. Classify the new snapshot for the drift detector, as BOLT-VANES did.
   - Update the print-and-machining sheet.
2. **Twin bolt model** (`px2_twin/sims/bolt/bolts_v1.json`, `design.py`, the bolt drawing):
   - Add a `rear_groove` on the tang (r 1.5, depth 0.35, z −0.45), drawn on all three bolts, mass included.
   - Model the saddle with the flat cut 1.0 mm above the axis that the CAD has, instead of the half shell. The twin's
     fletch is then about 0.75 g, as in the CAD (BOLT-VANES D9).
   - Re-net the rod lengths, so the complete bolts stay 154 / 250 / 400 gr.
   - Set the CAD rod length (D3 per configuration) to the same numbers.
3. **Twin bolt display pose:** the drawn bolt's origin is the string centre, so the bolt sits 1.5 mm back and 0.55 mm
   low. Put the origin on the tang's rear face at the CAD pose (BOLT-VANES §3; IDEAS 12-11). Check by numbers: vane
   trailing edge to BoltHoldArm 2.17 as in the CAD.
4. **BOLT-G floor line:** +0.053 mm at the front of zone A, to match the CAD trough (BOLT-VANES audit).

## Rules
- The NutV2 is frozen and stays untouched.
- Speeds must not change beyond the mass rounding. Report the before/after table.
- The static-margin WARN check stays as it is.
- Labels honest.

## Acceptance
- Groove in all three configurations, with mass and gaps read from SolidWorks.
- The twin draws the groove and the CAD saddle. Fletch mass within 0.02 g of the CAD.
- Complete masses 154 / 250 / 400 gr ± 0.5 %.
- Display pose within 0.05 mm of the CAD.
- BOLT-G line corrected.
- `docs/handoffs/BOLT-NOCK.md` with the plain verdict first and `## Decisions`.
