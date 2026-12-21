# TENSIONER-FILLET-REJUDGE: his R3.5 fillet removes the singular edge; worst dry-fire row now u 0.90-0.91, above the 0.85 target

## Result (session 1, 2026-12-21)
Status: needs_human (stop line: one row above u 0.85).
Decided: the STEP is **not a SolidWorks export**. Winder's read-only lane refuses every save, a STEP copy included, and
I did not go around it. It is the audited 12-20 STEP plus the fillet's material, built from the read-back and checked
against the live CAD face.
- **Read-back** (`Components/Tensioner.SLDPRT`, SHA-256 05578259ecd9…): `Fillet25`, R3.5, 2 edges, where the rear block's
  sides (y 10.5 / -10.6) meet the plate underside (z 17.9), x -220.82..-215.99. Only change since 12-20: 19 772.8 ->
  19 773.6 mm3, other face areas equal within 0.02 %. The R12 scoop leaves only a 0-1 mm sliver of side face there, so
  the fillet is small: about 1.0 mm high, 1.7 mm wide.
- **Shape check:** 208 points of the built face lie on SolidWorks' Fillet25 within 0.0000 mm; volume -0.00001 %.
- **Root: 133.3 MPa/kN, converged (+0.4 %)**; mirror side 134.5. The old edge read 149.9, singular. The peak is now on the
  lower edge of the plate's R2 rear corner, B(-219.01, 11.66, 17.85).
- **Worst row, dry fire at the true peak, EA 272: 415-419 MPa on 460, u 0.903-0.911.** Under yield, over the target.
  Every other row is at or under u 0.82; shot u 0.532-0.537 on 338.
- Wing unchanged: 109.2 MPa/kN (was 108.5), u at most 0.740.
- Smallest gap of the new metal: 0.36 mm (SliderBody_MidPlate2). On the old scoop edge it starts from: 0.14 mm (HandleLeft),
  unchanged by the fillet.
- Auditor, check first: `build_step.py` with `probe_sw.py`, and the peaks in `results.json`.

## Numbers
Stresses are simulated (CalculiX), files in `docs/tens_resolve/fillet/`. "Old" is TENSIONER-RESOLVE: the sharp root edge
(not converged), in brackets 0.6 mm off it (converged).

| Row (Ts, simulated; true peaks scaled) | Allowable MPa | Old root u | New root MPa | New root u (mirror side) | Wing u, old -> new |
|---|---|---|---|---|---|
| Shot 190 gr, 1349 N | 338 fatigue | 0.598 (0.501) | 180 | 0.532 (0.537) | 0.433 -> 0.436 |
| Dry fire EA 222.5, crossing, 1466 N | 460 | 0.478 (0.400) | 195 | 0.425 (0.429) | 0.346 -> 0.348 |
| Dry fire EA 272, crossing, 1661 N | 460 | 0.541 (0.454) | 221 | 0.481 (0.486) | 0.392 -> 0.394 |
| Dry fire EA 222.5, true peak, 2798 N | 460 | 0.912 (0.764) | 373 | 0.811 (0.818) | 0.660 -> 0.664 |
| Dry fire EA 272, true peak, 3117 N | 460 | 1.02 (0.851) | 415 | **0.903 (0.911)** | 0.736 -> 0.740 |

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Root per kN, three passes | 131.0 / 132.7 / 133.3 MPa/kN | 5 % | +0.4 % | simulated, converged | results.json |
| Wing per kN, at (-186.8, 35.9, 18.0) | 109.2 MPa/kN | 5 % | +0.1 % | simulated, converged | results.json |
| CAD volume / built solid | 19 773.596 / 19 773.595 mm3 | 0.01 % | -0.00001 % | measured (CAD read) / computed | readback_2026-12-21.json, build_step.py |
| New metal to MidPlate2 / HandleLeft / OutPlateV2 | 0.36 / 1.12 / 1.43 mm | no contact | clear | simulated (mesh distance, export pose) | clearance.json |

Rules: row 24 (460 / 338 MPa, real limit) is met in every row. Row 23 (u 0.85, design target) is missed in one. Row 28
(one dry fire, no yield, real limit; load case waits for Gabriel, G3) is met at these loads.
The wing peak sits on the edge of the 4.5 mm knob mask (inherited); TENSIONER-SLOT-CONTACT settles it.

## Decisions
- 2026-12-21 Decided: STEP built from the read-back; alternative: wait for this PC's SolidWorks lane. Why: the face is
  checked to 0.0000 mm, so an export would not change the numbers. The next local CAD-RESYNC can export the usual copy.
- 2026-12-21 Decided: same load model, support, mesh sizes and peak boxes as TENSIONER-RESOLVE, so old and new compare.
- 2026-12-21 Decided: the root is given for both sides, 133.3 (+y, refined there) and 134.5 (-y, coarser mesh, 1 %
  scatter); the higher one sets `worst_u`.
- 2026-12-21 Decided: no what-if solve for a further change (spec: finish the table, then park).

## Next steps
For the coordinator, after the answer:
- (a): nothing here. DRYFIRE-REJUDGE takes 134.5 MPa/kN for the root and scales it with DRYFIRE-EA-LOAD's loads: u 0.85 at
  Ts 2907 N, yield at 3420 N.
- (b): a new task, study first: a larger plan radius than R2 at the plate's rear corner, or its lower edge rounded. It needs
  about 7 % less stress. HandleLeft's front end is 0.07 mm behind the start of the R2 corner (x -220.89 against -220.82), so
  a larger radius there also needs the handle's front corner trimmed. Reuse `docs/tens_resolve/fillet/cases.py`.

## Open for Gabriel
Are you okay for leaving the Tensioner as you drew it for now, for the purpose of first settling how hard a dry fire really
pulls? Picture: `docs/cards/TENSIONER-FILLET-REJUDGE_rows.png`.
