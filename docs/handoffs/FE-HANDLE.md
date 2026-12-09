# FE-HANDLE handoff: handle and remaining frame parts, CalculiX on Winder

Status: see the end of this file. Scripts: `docs/fe/handle/fe_handle.py` (solves, checkpointed in
`docs/fe/handle/ckpt.json`), `docs/fe/handle/register.py` (not_converged, quoted peaks, manifest, export-all),
`docs/fe/handle/prep_geom.py` (STEP to frame B). Results: `docs/fe/handle/fe_handle_results.json`.
Fields: `data/fe_fields/manifest.d/FE-HANDLE.json`. No CAD change.

## Plain summary (for Gabriel)

Of the twelve parts, three carry a real load: the **finger bar of the cocking lever (ArmSpacer)** and the **two
inner rear body plates (SliderBody_MidPlate2)**. The handles, the top handle, the front lock, the front spacers and
the bolt guide either only locate, or see loads so small (a few MPa) that a colour map would be uniformly blue. The
grip's own load (the hand holding it) has no simulation yet, so it is not modelled.

- **ArmSpacer:** at the hardest point of cocking (105 N on the bar) the metal works at **1 % of its limit**
  (2.9 MPa against 276 MPa, simulated). It is far stronger than it needs to be.
- **MidPlate2, latched** (string held by the nut at 517 N): the highest stress is at the hole of the nut's pin,
  which sits only 2 mm from the plate's front edge: **131 MPa, 0.47 of the limit** on the true CAD shape (simulated),
  with the plate assumed to take its whole side of the load. It really shares it with two other plates, so about
  0.32 is more likely. It is the highest stress of the twelve parts and still has a margin of 2.1.
- **MidPlate2, while cocking** (lever pivot at the rear stop): **62 MPa, 0.22 of the limit**, at the lever pivot
  hole (simulated, same whole-side assumption).
- Nothing here is close to failing. No part is changed (Run 3: report only).

## Sort

Which of the twelve parts carry a load worth a stress field, from the sims and the CAD (frame B, twin mesh set
px2_2026-12-04, material 6061-T6 for all of them per the 2026-12-07 BOM).

| part | load | why |
|---|---|---|
| ArmSpacer | **loaded, solved** | the hand pulls on it while cocking: `hand_N`, 105.4 N at the E40 hand peak (carriage_statics p2_pick, the 120 N cap is the limit); both end faces clamped to the lever plates by its two screws |
| SliderBody_MidPlate2 x2 | **loaded, solved** (one solve, mapped on both: exact mirrors, Hausdorff 0.000 mm, equal volumes) | the nut pin (Ø3 at x -185.99 z 16.0), the sear pivot (-195.43, 9.59), the trigger pivot (-215.89, 6.0) and the 3x33 lever pivot dowel (-229.89, 6.0) all go through it; it is clamped at its rear in the handle stack by four M4 bolts (Ø4.0 holes). So it carries the latched latch-pin forces and the cocking lever-pivot reaction |
| HandleLeft, HandleRight, HandleMiddle | in the load path, **no field** | they clamp MidPlate2's rear end (four M4 through-bolts) and carry the riser bolts (six vertical M4x18). The most they can get from the sims is MidPlate2's latched share, 258.5 N per side (bound): bearing 258.5 / (4 x 4.0 x 13) = 1.2 MPa in HandleLeft/Right, 5.0 MPa if one bolt took it all (u 0.018 of Sy 276; hand calculation, simulated load). The holding-hand load on the grip has no sim: `docs/twin/effort_model.md` lists "Grip and handles: no load path worth a model now". HandleLeft, HandleRight are also not closed solids in the twin GLB or in the CAD-export STL |
| HandleSwivel | grip, **no field** | the hand holds it while shooting and cocking; no sim gives that load or how the swivel is locked (it turns on an M4, CAD group `handle_swivel`). Bound for scale only: the 120 N hand cap at its 96 mm length on a 30 x 40 section gives 6 x 120 x 96 / (30 x 40^2) = 1.4 MPa (assumed section, not a check of the lock) |
| TopHandle | **none** | rear cover / stop (the swivel's stop in TWIN-UI4-C, slider guide in SAFE-NEW), three M6 into the handle block; no sim puts a load on it |
| FrontLock | **none** | locates the front of the plate stack and stops the stowed carriage/lever; no sim loads it (the string is not on the carriage when stowed) |
| FrontSpacer x2 | **none** (clamp only) | 3 mm fillers between MidPlateV2 and OutPlateV2 at the front, squeezed by the M3 screws: uniform compression, about 12 MPa at an assumed 2.5 kN M3 preload on 210 mm^2 (u 0.04) |
| BoltGuide | **none** | carries the bolt's weight (0.25 N for a 400 gr bolt); no sim puts the string or the shot on it |

## Loads (from existing sims, named)

- **ArmSpacer, hand peak E40** (`case_group` latched, channel `hand_N`): 105.42 N, direction (-0.047, 0, -0.999) in
  the stowed pose, from `docs/fe/cocking/fe_cock_results.json` loads (carriage_statics p2_pick, E35 x 40/35) with
  FE-COCK's stowed-lever transform. Applied as a uniform force on the top face (fingers over the bar), both end
  faces y = ±4.5 held (screw-clamped to the lever plates).
- **MidPlate2, latched** (channel `nut_string_N`, ref 517 N): TRIG-FIX latch values 517 N, μ 0.30, N_ns 872.3 N,
  N_st 327.5 N (`docs/fe/trig/loads.py` CASES, frame-B contact vectors). Force balance of nut, sear and trigger:
  nut pin 930.0 N (293, -883), sear pin 974.4 N (-92, 970), trigger pivot 327.5 N (316, -87); the three sum to the
  string force (517, 0) exactly. The nut-pin magnitude is 2.4 % under FE-TRIG's solved R_pin (953.4 N). The moment
  residuals (nut 194, sear -1305, trigger 463 N mm) come from TRIG-FIX's contact points against the frame-B vectors
  and are carried by nothing here: they change only the pin forces' split, not the sum.
- **MidPlate2, cocking E40 rear stop** (channel `midarm_N`, ref 644.2 N): lever pivot reaction 627.8 N
  (fe_cock_results.json rear_stop_E40 R_piv_vec_N), force on the plate (+533.5, +330.9) x 0.5.
- **Share per plate (assumed, bound):** MidPlate2 takes its whole side (0.5 of each pin force), as FE-COCK did for
  OutPlateV2. The three plates per side (MidPlateV2 4, MidPlate2 3, OutPlateV2 2 mm) share by thickness at 1/3,
  so the nominal stresses are 0.667 x the field's.
- Supports: MidPlate2 held at its four M4 handle-stack bolt bores (rigid, the conservative cantilever: the whole
  load goes back through this plate).
- Equilibrium: every solve 0.00 % (solver total reaction against applied).

## Results and spot table

All `simulated`, CalculiX C3D10 on Winder, linear, equilibrium 0.00 % on every solve. Two-density check: the
solver refines a ball at the peak to h/4 and h/8 (`converge=True`). Allowable for every part:
**6061-T6 Sy 276 MPa** (BOM data/cad_exports/2026-12-07_p2, CAD assignment).

| study (fe_key) | geometry | peak vM MPa | where | u | two-density | status |
|---|---|---|---|---|---|---|
| armspacer_hand_peak_e40 (7b301857758bf6e8) | twin ArmSpacer#1 | 3.06 | 1 mm from the clamped end face | 0.011 | -8.3 % | support singularity → not_converged |
| armspacer_hand_peak_e40_mid (5d5f23a7d4a1ecb8) | twin | 4.67 | top face, edge of the hand-load patch | 0.017 | +38.1 % | load-patch singularity → not_converged |
| **armspacer_hand_peak_e40_body (b1ef0131fe187b3f)** | twin | **2.87** | (-4.22, -3.00, -3.12), body below the bar's top, 1.5 mm in from the clamp | **0.010** | **+1.0 %** | **quoted; field** |
| midplate2_latched_517_mu030 (73f635ec9622edba) | twin SliderBody_MidPlate2#1 (13-gon bores) | 152.6 | nut-pin bore wall (-186.34, 8.84, 14.54) | 0.553 | +10.9 % | faceted bore → not_converged; **field** |
| midplate2_rear_stop_e40 (19a233e7e8280008) | twin | 69.8 | lever-pivot bore wall (-228.65, 9.82, 5.15) | 0.253 | +6.1 % | faceted bore, not registered (decision 6) |
| **midplate2_latched_517_mu030_step (9103446f747316f5)** | CAD STEP, round bores | **130.9** | nut-pin bore wall (-186.53, 9.60, 14.60) | **0.474** | **-0.2 %** | **quoted** (the twin's 13-gon bore reads +17 %) |
| **midplate2_rear_stop_e40_step (973903588cbb2175)** | CAD STEP | **61.9** | lever-pivot bore wall (-228.86, 9.31, 4.91) | **0.224** | **+0.3 %** | **quoted** (twin +13 %) |

MidPlate2 latched, other spots (twin mesh, bound share 0.5): sear-pin bore 92.2, web x -235..-268 83.3, trigger pivot
30.1, lever pivot 28.6, rear bolt bores (held) 26.5 MPa. Cocking: rear bolt bores 59.4, web 45.7 MPa. With the
thickness share (1/3 of a side) these are 0.667 x. The twin fields' highest value outside the masked bores is
112.8 MPa latched (u 0.41, x -226.2 z 13.1, by the trigger-area cut-out); a field value, not a quoted peak.

## Spot table

| part | spot | load | FE MPa | allowable | u | label |
|---|---|---|---|---|---|---|
| ArmSpacer | bar body, 1.5 mm in from the clamp | hand 105.4 N (E40 hand peak) | 2.87 (converged +1.0 %) | 6061-T6 Sy 276 | 0.010 | simulated |
| ArmSpacer | screw holes | same | 1.6 | Sy 276 | 0.006 | simulated (spot read) |
| MidPlate2 | nut-pin bore, latched 517 N | pins 930 / 974 / 328 N x 0.5 | **130.9** (STEP, converged -0.2 %); 87.3 at the thickness share | Sy 276 | **0.474** (bound share), 0.32 nominal; 0.55 at the 600 N hard limit | simulated |
| MidPlate2 | lever-pivot bore, cocking E40 rear stop | 627.8 N x 0.5 | **61.9** (STEP, converged +0.3 %) | Sy 276 | **0.224** (bound share) | simulated |
| Handles L/R | M4 bores, MidPlate2 latched share | 258.5 N per side, 4 bolts | 1.2 (5.0 one bolt) | Sy 276 | ≤ 0.018 | hand calc, simulated load |
| FrontSpacer | clamp face | M3 preload 2.5 kN | 12 | Sy 276 | 0.04 | hand calc, assumed preload |

Hand rows: `px2_twin/effort/rows_hand.json` has no row for these parts (effort_model.md: grip and handles not
modelled; MidPlate2 and ArmSpacer have no row), so there is no row/FE gap to explain.

Not converged (listed in the manifest and in fe_handle_results.json `not_converged`, never quoted): ArmSpacer clamped
end-face edges (both ends) and the hand-load patch edge; MidPlate2 nut-pin bore wall (latched) and lever-pivot bore
wall (cocking) on the twin's 13-gon bores, each masked whole (bore centre, radius 2.3 mm). No thread is
modelled (bolts held at their bores).

## Decisions

1. **Handles, TopHandle, FrontLock, FrontSpacers, BoltGuide: no solve.** Alternatives: solve the handles from the
   assembly STEP with an assumed grip load. Chosen: the spec allows loads from existing sims only, and no sim gives
   the holding-hand load (effort_model.md says so); the one sim load that reaches the handles (MidPlate2's latched
   share through the M4 bolts) gives ≤ 5 MPa by hand (u ≤ 0.02). A field there would show a uniform blue on an
   invented load. Listed as an idea: a grip / swivel-lock load case.
2. **MidPlate2 takes its whole side (share 0.5 per plate), held at its four rear M4 bolts.** Alternatives: thickness
   share 1/3 (nominal), or an assembly model of the three-plate stack with ties. Chosen: the bound, as FE-COCK did for
   OutPlateV2; it adds margin and costs one solve. The nominal line (0.667 x) is quoted next to it.
3. **Latch pin forces by force balance from TRIG-FIX's N_ns/N_st**, not a new latch sim. The trigger pivot pin is
   given the whole trigger-block force (the trigger's stop and spring carry only the 463 N mm moment).
4. **Field on the twin part, numbers from the STEP.** MidPlate2's twin bores are 13-sided polygons, so the peak on
   the bore does not converge there. The twin-part solve gives the field (nodes on the GLB vertices), with the bore
   peak masked in `not_converged`; the quoted numbers come from the same case on the CAD STEP
   (`docs/fe/inputs/SliderBody_MidPlate2_frameB.step`, aligned on the twin node: bore centres within 0.002 mm, volume
   -0.52 %) with round bores. FE-COCK did the same for OutPlateV2.
5. **ArmSpacer peak read away from the support and the load patch.** The clamped end-face edges and the edge of the
   hand-load patch are singular (they do not converge: -8.3 %, +38 %); they are in `not_converged` and the quoted
   value is the converged peak 1.5 mm or more from the clamps and 1.1 mm or more below the loaded face.
6. **One field per solved part: its governing case.** MidPlate2 shows the latched field (u 0.47). Its cocking case
   (u 0.22) is solved and quoted from the STEP, but not registered: with its faceted bore masked, the field's next peak
   (45.7 MPa, mid-thickness by the Ø3.5 hole at x -249) lies 1.3 mm from the nearest twin vertex, so the field
   self-check (twin peak within 5 % of FE) fails at -6.9 %. A new solve to fix that did not fit the session, and
   loosening the check is not allowed. The first export's files are in `data/fe_fields/SliderBody_MidPlate2*/_archive/`.
   Alternative: register it as an `approximate` field, which is Gabriel's call per field (DESIGN_LOCK 2).

## Status

**ready.** Every loaded part (ArmSpacer, SliderBody_MidPlate2 x2) is solved on Winder, meshed from its twin node
(and MidPlate2 also from the CAD STEP aligned on it), with fields v1.1 on the default mesh set px2_2026-12-04 (ArmSpacer hand peak, MidPlate2 x2 latched),
registered in `data/fe_fields/manifest.d/FE-HANDLE.json`; `python -m tools.fe export-all` exports nothing on a second
run (idempotent). `python -m docs.fe.handle.register` rebuilds the manifest from the results without solving
(`--force` re-maps only FE-HANDLE's entries). Winder CalculiX memory on the twin MidPlate2 solves was 4.0 GB
(Winder's, not this PC's: meshing here stays under the 2.8 GB guard; the STEP solves used 1.9 GB).
