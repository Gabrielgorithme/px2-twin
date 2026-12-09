# FE-HANDLE handoff: handle and remaining frame parts, CalculiX on Winder

Status: see the end of this file. Scripts: `docs/fe/handle/fe_handle.py` (solves, checkpointed in
`docs/fe/handle/ckpt.json`), `docs/fe/handle/register.py` (not_converged, quoted peaks, manifest, export-all),
`docs/fe/handle/prep_geom.py` (STEP to frame B). Results: `docs/fe/handle/fe_handle_results.json`.
Fields: `data/fe_fields/manifest.d/FE-HANDLE.json`. No CAD change.

## Plain summary (for Gabriel)

@@PLAIN@@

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

@@RESULTS@@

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

@@STATUS@@
