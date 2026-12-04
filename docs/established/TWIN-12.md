# TWIN-12: established (audit round 1 passed, 2026-12-04)

- Crank pin (3x27 dowel, CAD Alloy Steel) bending, simply supported in the lever plates: 0.9007 MPa per N of midarm force; 581 MPa vs 620.4 (u 0.937) at the rear stop E40, 508 MPa (u 0.820) at E35; assumed model on simulated loads; docs/twin/hand_rows.json row crank_pin_bending_alloy_steel
- Midarm (7075, curved link) worst shank section 14.5 mm from the rear pin, load 9.11 mm off its centroid: 0.0831 MPa/N, 53.6 MPa at 645 N (u 0.107); lever plates 0.870 MPa per N of hand force, 91.8 MPa (u 0.333) at the E40 hand peak; assumed model, geometry from CAD snapshots; docs/twin/hand_rows.json
- Lever pivot reaction |R|/C = 0.9745 at the rear stop (carriage_statics forces), lever pivot pin bending 326 MPa vs 620.4 (u 0.526) at E40; simulated loads, assumed model; docs/twin/hand_rows.json

## Superseded: do not use any more

- TWIN-4 grey list 'Midarm', 'Lever: crank and grip', 'Slotted body plates', 'Trigger plates and pivot pins' as no model -> hand rows in px2_twin/effort/rows_hand.json (only Tilt pins, ArmSpacer, FrontSpacer/FrontLock, TriggerSpringSupport stay grey with include_hand_rows=True)
