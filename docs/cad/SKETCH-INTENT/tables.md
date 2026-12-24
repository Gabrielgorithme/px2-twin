# SKETCH-INTENT: tool output (2026-12-23)

Read from SolidWorks on copies on Winder; volumes are CAD values.

## Demo cam: sketch_quality

**DemoCam_224413: editable yes, agent standard yes.**

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Layout | yes | 0 | 6 | 0 | 6 | 0 | 0 | yes | yes |
| Sketch_TrackPlate | yes | 10 | 8 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_CableLayer | yes | 6 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Holes | yes | 2 | 2 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Windows | yes | 27 | 15 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_StringGroove | yes | 4 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_HubGroove | yes | 5 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_CablePostGroove | yes | 5 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_StringPostGroove | yes | 5 | 5 | 0 | 0 | 0 | 0 | yes | yes |

## Demo cam: edit_test

| Dimension | Old | New | Volume change (mm3) | Errors | Came back | OK |
|---|---|---|---|---|---|---|
| Window_R | 2.5 | 3 | -58.82 | 0 | yes | yes |
| Track_R@Sketch_TrackPlate | 33 | 33.5 | +97.58 | 0 | yes | yes |
| Spoke_W | 4 | 4.5 | +168.07 | 0 | yes | yes |
| Spoke_W | 4 | 3 | -382.63 | 0 | yes | yes |
| Hub_R@Sketch_CableLayer | 11 | 11.5 | +75.62 | 0 | yes | yes |

**DemoCam_224413: 8 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## Copy of his LeftCam: patch_audit(since="2026-11-29")

**LeftCam: 57 features, 34 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Fillet10 | 0.35 | Fillet2 | Fillet2 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Fillet1 | 89.80 | Boss-Extrude8 | Sketch10 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Fillet_PostRoots | 5.90 | Boss-Extrude7 | Sketch9 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Cut_FloorDrop_z04 | 0.01 | Boss_FloorCorner_z06 | Sketch_FloorCorner | cut trimming what this small boss added (100 % of it) | yes |
| Fillet_LobeRound_R05_R15 | 2.04 | Fillet2 | Fillet2 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Fillet_FillUnder_R04 | 0.10 | Fillet10 | Fillet2 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Cut_BlendTrim | 0.00 | Revolve_HubBlend_R4R02 | Sketch_HubBlend | cut trimming what this small boss added (100 % of it) | yes |
| Cut_FloorRamp_R05 | 0.04 | Fillet_LobeRound_R05_R15 | Fillet2 | cut trimming what this small boss added (63 % of it) | yes |
| Fillet_FloorDrop_R02 | 0.01 | Cut_FloorDrop_z04 | Sketch_FloorCorner | fillet or chamfer on an edge of a patch: goes with it | yes |
| Fillet_StepCorner_R02 | 0.00 | Cut_FloorRamp_R05 | Fillet2 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Loft_RunoutA_128_138 | 0.11 | Boss-Extrude1 | Sketch1 | changes only 0.110 mm3 | look |
| Boss_LedgeFill_45 | 0.06 | Boss_FloorCorner_z06 | Sketch_FloorCorner | its sketch repeats 2 of its 6 segments from this feature's sketch | look |
| Fillet_LedgeFillEnd_R04 | 0.01 | Boss_LedgeFill_45 | Sketch_FloorCorner | fillet or chamfer on an edge of a patch: goes with it | look |
| Fillet_FlankWall_R01 | 0.00 | Boss_LedgeFill_45 | Sketch_FloorCorner | fillet or chamfer on an edge of a patch: goes with it | look |
| Boss_NeckPad_z06 | 71.57 | Boss_FloorCorner_z06 | Sketch_FloorCorner | its sketch repeats 5 of its 15 segments from this feature's sketch | look |
| Boss_NeckPad_Edge | 2.07 | Fillet1 | Sketch10 | boss filling what this cut removed (100 % of it) | yes |
| Cut_PadRunoutX_R3 | 9.46 | Boss_NeckPad_z06 | Sketch_FloorCorner | cut trimming what this small boss added (100 % of it); other direction: a real operation? | look |
| Cut_PadRunoutY_R3 | 2.02 | Boss_NeckPad_z06 | Sketch_FloorCorner | cut trimming what this small boss added (100 % of it); other direction: a real operation? | look |
| Boss_HubFoot | 0.12 | Cut_PadRunoutX_R3 | Sketch_FloorCorner | changes only 0.118 mm3 | look |
| Cut_HubFootTrim | 0.11 | Boss_HubFoot | Sketch_FloorCorner | cut trimming what this small boss added (100 % of it); other direction: a real operation? | look |
| Cut_PostBlendTrim | 5.62 | Revolve_PostBlend_R8R02 | Sketch_PostBlend | cut trimming what this small boss added (100 % of it) | yes |
| Boss_PocketEnd_z06 | 8.81 | Boss_FloorCorner_z06 | Sketch_FloorCorner | boss between the same two heights as this one: one outline | yes |
| Cut_PocketRunout_R3 | 2.30 | Boss_PocketEnd_z06 | Sketch_FloorCorner | cut trimming what this small boss added (100 % of it); other direction: a real operation? | look |
| Fillet_NeckPad_R1 | 1.28 | Boss_NeckPad_z06 | Sketch_FloorCorner | fillet or chamfer on an edge of a patch: goes with it | look |
| Fillet_RunoutCrease_R02 | 0.00 | Boss_HubFoot | Sketch_FloorCorner | fillet or chamfer on an edge of a patch: goes with it | look |
| Boss_NeckWall_z42 | 190.88 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes |
| Fillet_NeckWall_R075 | 1.14 | Boss_NeckWall_z42 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Cut_NeckWallPocket_R9R15 | 29.80 | Boss_NeckWall_z42 | Sketch1 | cut trimming what this small boss added (87 % of it); other direction: a real operation? | look |
| Boss_ArmWide | 92.93 | Boss-Extrude2 | Sketch2 | boss between the same two heights as this one: one outline | yes |
| Boss_HubNotch_z42 | 141.39 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes |
| Boss_HubShelf_z06 | 11.51 | Boss_FloorCorner_z06 | Sketch_FloorCorner | boss between the same two heights as this one: one outline | yes |
| Boss_Rib | 50.67 | Cut-Revolve3 | Sketch3 | boss filling what this cut removed (67 % of it) | yes |
| Fillet_Rib_R2 | 16.23 | Boss_Rib | Sketch3 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Cut_RibTrim | 7.13 | Fillet_Rib_R2 | Sketch3 | cut trimming what this small boss added (61 % of it) | yes |

## Copy of his LeftCam: sketch_quality

**LeftCam: editable NO, agent standard NO.** 22 of 39 sketches not editable; 4 odd feature value(s): D1@Cut-Revolve3=164.8640, D2@Cut-Revolve3=98.2540, D1@Fillet4=1.4900, D1@Boss_LedgeFill_45=0.5800; 6 patch features under 0.5 mm3; 17 more sketch(es) short of the agent standard: Sketch1, Sketch9, Sketch14, Sketch10; 15 feature(s) with a default name: Boss-Extrude1, Boss-Extrude2, Boss-Extrude7, Fillet2; 61 feature dimension(s) with a default name: D1@Boss-Extrude1, D1@Boss-Extrude2, D2@Boss-Extrude2, D1@Boss-Extrude7

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 8 | 4 | 0 | 0 | 0 | 4 | yes | no |
| Sketch2 | yes | 8 | 6 | 2 | 0 | 1 | 6 | no | no |
| Sketch9 | yes | 14 | 3 | 0 | 0 | 0 | 3 | yes | no |
| Sketch14 | yes | 2 | 2 | 0 | 0 | 0 | 2 | yes | no |
| Sketch10 | yes | 1 | 1 | 0 | 0 | 0 | 1 | yes | no |
| Sketch11 | yes | 4 | 2 | 0 | 0 | 0 | 2 | yes | no |
| Sketch3 | yes | 7 | 5 | 1 | 0 | 0 | 5 | no | no |
| Sketch4 | yes | 4 | 2 | 0 | 0 | 0 | 2 | yes | no |
| Sketch5 | yes | 1 | 3 | 2 | 0 | 0 | 3 | no | no |
| Sketch6 | yes | 7 | 6 | 2 | 0 | 0 | 6 | no | no |
| Sketch15 | yes | 26 | 16 | 2 | 0 | 0 | 16 | no | no |
| Sketch12 | yes | 1 | 1 | 0 | 0 | 0 | 1 | yes | no |
| Sketch_FloorCorner | yes | 11 | 22 | 16 | 0 | 6 | 22 | no | no |
| Sketch_FloorDrop | yes | 4 | 5 | 4 | 0 | 1 | 5 | no | no |
| Sketch_LobeRoundEnds | yes | 8 | 14 | 5 | 0 | 1 | 14 | no | no |
| Sketch_HubBlend | yes | 6 | 6 | 0 | 0 | 1 | 6 | yes | no |
| Sketch_BlendTrim | yes | 3 | 7 | 4 | 0 | 2 | 7 | no | no |
| Sketch_FloorRamp | yes | 6 | 7 | 2 | 0 | 0 | 7 | no | no |
| Sketch_RunoutA_128 | yes | 5 | 6 | 0 | 0 | 1 | 6 | yes | no |
| Sketch_RunoutA_138pt | yes | 0 | 1 | 0 | 0 | 0 | 1 | yes | no |
| Sketch_LedgeFill | yes | 6 | 2 | 0 | 0 | 0 | 2 | yes | no |
| Sketch_NeckPad | yes | 15 | 26 | 22 | 0 | 6 | 26 | no | no |
| Sketch_NeckPadEdge | yes | 6 | 11 | 8 | 0 | 3 | 11 | no | no |
| Sketch_PadRunoutX | yes | 10 | 12 | 0 | 0 | 2 | 12 | yes | no |
| Sketch_PadRunoutY | yes | 5 | 6 | 0 | 0 | 1 | 6 | yes | no |
| Sketch_HubFoot | yes | 5 | 5 | 0 | 0 | 0 | 5 | yes | no |
| Sketch_PostBlend | yes | 6 | 9 | 3 | 0 | 1 | 9 | no | no |
| Sketch_PostBlendTrim | yes | 5 | 8 | 7 | 0 | 0 | 8 | no | no |
| Sketch_PocketEnd | yes | 6 | 9 | 7 | 0 | 1 | 9 | no | no |
| Sketch_PocketRunout | yes | 5 | 6 | 1 | 0 | 1 | 6 | no | no |
| Sketch_NeckPlate | yes | 9 | 16 | 5 | 0 | 1 | 16 | no | no |
| Sketch_NeckWall | yes | 9 | 17 | 6 | 0 | 3 | 17 | no | no |
| Sketch_NeckWallPocket | yes | 5 | 5 | 1 | 0 | 0 | 5 | no | no |
| Sketch_ArmWide | yes | 7 | 12 | 3 | 0 | 0 | 12 | no | no |
| Sketch_HubNotch | yes | 9 | 17 | 1 | 0 | 6 | 17 | no | no |
| Sketch_HubShelf | yes | 6 | 11 | 0 | 0 | 2 | 11 | yes | no |
| Sketch_Rib | yes | 10 | 16 | 10 | 0 | 3 | 16 | no | no |
| Sketch_RibPlate | yes | 4 | 4 | 0 | 0 | 0 | 4 | yes | no |
| Sketch_RibTrim | yes | 8 | 11 | 0 | 0 | 0 | 11 | yes | no |
