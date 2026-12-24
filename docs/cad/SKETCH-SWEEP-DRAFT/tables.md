# Patch table and checks (SKETCH-SWEEP-DRAFT, 2026-12-24)

`patch_audit` on copies of every part, on Winder (simulated: read from the CAD models). "Look" rows are guesses the tool wants a person to check; a row is not proof that the feature is wrong. Volumes in mm³.

## 1. Parts with at least one row

### Components/BoltHoldSpring: 4 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Helix_Coils | 0.00 | ? | ? | changes only 0.000 mm3 | look | 12/6/2026 |

### Components/Bolt_B250: 4 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-NockGroove | 0.49 | Revolve-Rod | RodProfileSketch | changes only 0.493 mm3 | look | 12/11/2026 |

### Components/CylLimbRetainerStock: 7 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude2 | 426.85 | Boss-Extrude1 | Sketch4 | cut through the full height of this boss, on its outline | yes | 6/1/2026 |

### Components/DetentWire: 3 features, 2 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Bend to anchor | 0.23 | ? | ? | changes only 0.226 mm3 | look | 12/4/2026 |
| Hook in anchor hole | 0.21 | Bend to anchor | ? | changes only 0.215 mm3 | look | 12/4/2026 |

### Components/FrontLimbHolder: 6 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude2 | 66.01 | Cut-Extrude1 | Sketch2 | its sketch repeats 6 of its 6 segments from this feature's sketch | look | 6/6/2026 |

### Components/FrontLock: 3 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| SliderBody_SlotMaster | 0.00 | ? | ? | changes only 0.000 mm3 | look | 11/29/2026 |

### Components/FrontSpacer: 4 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| SliderBody_SlotMaster | 0.00 | ? | ? | changes only 0.000 mm3 | look | 11/29/2026 |

### Components/HandleLeft: 9 features, 1 rows

LEFT: his own older feature.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude2 | 10.87 | Cut-Extrude1 | Sketch12-HandleStock<4> | its sketch repeats 2 of its 2 segments from this feature's sketch | look | 6/5/2026 |

### Components/IgliCoating: 11 features, 7 rows

LEFT: outline and slots come from the shared SliderBody_SlotMaster.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| SliderBody_SlotMaster | 0.00 | ? | ? | changes only 0.000 mm3 | look | 11/29/2026 |
| Boss-FrontOutline | 240.19 | Boss-LinerRear | LinerRear | boss between the same two heights as this one: one outline | yes | 11/29/2026 |
| Cut-SlotsMidOnly | 62.92 | Boss-LinerRear | LinerRear | cut through the full height of this boss, on its outline | yes | 11/29/2026 |
| Cut-Extrude1 | 106.65 | Boss-FrontOutline | LinerRear | cut through the full height of this boss, on its outline | yes | 12/4/2026 |
| Fillet1 | 1.07 | Cut-Extrude1 | LinerRear | fillet or chamfer on an edge of a patch: goes with it | yes | 12/4/2026 |
| Fillet3 | 0.42 | Cut-Extrude1 | LinerRear | fillet or chamfer on an edge of a patch: goes with it | yes | 12/4/2026 |
| Fillet2 | 0.15 | Boss-FrontOutline | LinerRear | fillet or chamfer on an edge of a patch: goes with it | yes | 12/14/2026 |

### Components/LeftCam: 57 features, 39 rows

Not this task: CAM-FLOW-CAD.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Boss-Extrude7 | 1701.61 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 6/7/2026 |
| Fillet2 | 57.85 | Boss-Extrude7 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 6/7/2026 |
| Boss-Extrude8 | 844.46 | Boss-Extrude2 | Sketch2 | boss between the same two heights as this one: one outline | yes | 6/7/2026 |
| Boss-Extrude3 | 206.09 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 6/7/2026 |
| Cut-Revolve1 | 74.93 | Boss-Extrude3 | Sketch1 | cut trimming what this small boss added (100 % of it); other direction: a real operation? | look | 6/7/2026 |
| Fillet10 | 0.35 | Fillet2 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/12/2026 |
| Fillet1 | 89.80 | Boss-Extrude8 | Sketch2 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/3/2026 |
| Fillet_PostRoots | 5.90 | Boss-Extrude7 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/3/2026 |
| Cut_FloorDrop_z04 | 0.01 | Boss_FloorCorner_z06 | Sketch_FloorCorner | cut trimming what this small boss added (100 % of it) | yes | 12/13/2026 |
| Fillet_LobeRound_R05_R15 | 2.04 | Fillet2 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/23/2026 |
| Fillet_FillUnder_R04 | 0.10 | Fillet10 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/13/2026 |
| Cut_BlendTrim | 0.00 | Revolve_HubBlend_R4R02 | Sketch_HubBlend | cut trimming what this small boss added (100 % of it) | yes | 12/13/2026 |
| Cut_FloorRamp_R05 | 0.04 | Fillet_LobeRound_R05_R15 | Sketch1 | cut trimming what this small boss added (63 % of it) | yes | 12/20/2026 |
| Fillet_FloorDrop_R02 | 0.01 | Cut_FloorDrop_z04 | Sketch_FloorCorner | fillet or chamfer on an edge of a patch: goes with it | yes | 12/13/2026 |
| Fillet_StepCorner_R02 | 0.00 | Cut_FloorRamp_R05 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/13/2026 |
| Loft_RunoutA_128_138 | 0.11 | Boss-Extrude1 | Sketch1 | changes only 0.110 mm3 | look | 12/13/2026 |
| Boss_LedgeFill_45 | 0.06 | Boss_FloorCorner_z06 | Sketch_FloorCorner | its sketch repeats 2 of its 6 segments from this feature's sketch | look | 12/14/2026 |
| Fillet_LedgeFillEnd_R04 | 0.01 | Boss_LedgeFill_45 | Sketch_FloorCorner | fillet or chamfer on an edge of a patch: goes with it | look | 12/14/2026 |
| Fillet_FlankWall_R01 | 0.00 | Boss_LedgeFill_45 | Sketch_FloorCorner | fillet or chamfer on an edge of a patch: goes with it | look | 12/14/2026 |
| Boss_NeckPad_z06 | 71.57 | Boss_FloorCorner_z06 | Sketch_FloorCorner | its sketch repeats 5 of its 15 segments from this feature's sketch | look | 12/23/2026 |
| Boss_NeckPad_Edge | 2.07 | Fillet1 | Sketch2 | boss filling what this cut removed (100 % of it) | yes | 12/23/2026 |
| Cut_PadRunoutX_R3 | 9.46 | Boss_NeckPad_z06 | Sketch_FloorCorner | cut trimming what this small boss added (100 % of it); other direction: a real operation? | look | 12/23/2026 |
| Cut_PadRunoutY_R3 | 2.02 | Boss_NeckPad_z06 | Sketch_FloorCorner | cut trimming what this small boss added (100 % of it); other direction: a real operation? | look | 12/23/2026 |
| Boss_HubFoot | 0.12 | Cut_PadRunoutX_R3 | Sketch_FloorCorner | changes only 0.118 mm3 | look | 12/23/2026 |
| Cut_HubFootTrim | 0.11 | Boss_HubFoot | Sketch_FloorCorner | cut trimming what this small boss added (100 % of it); other direction: a real operation? | look | 12/23/2026 |
| Cut_PostBlendTrim | 5.62 | Revolve_PostBlend_R8R02 | Sketch_PostBlend | cut trimming what this small boss added (100 % of it) | yes | 12/23/2026 |
| Boss_PocketEnd_z06 | 8.81 | Boss_FloorCorner_z06 | Sketch_FloorCorner | boss between the same two heights as this one: one outline | yes | 12/23/2026 |
| Cut_PocketRunout_R3 | 2.30 | Boss_PocketEnd_z06 | Sketch_FloorCorner | cut trimming what this small boss added (100 % of it); other direction: a real operation? | look | 12/23/2026 |
| Fillet_NeckPad_R1 | 1.28 | Boss_NeckPad_z06 | Sketch_FloorCorner | fillet or chamfer on an edge of a patch: goes with it | look | 12/23/2026 |
| Fillet_RunoutCrease_R02 | 0.00 | Boss_HubFoot | Sketch_FloorCorner | fillet or chamfer on an edge of a patch: goes with it | look | 12/23/2026 |
| Boss_NeckWall_z42 | 190.88 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 12/23/2026 |
| Fillet_NeckWall_R075 | 1.14 | Boss_NeckWall_z42 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/23/2026 |
| Cut_NeckWallPocket_R9R15 | 29.80 | Boss_NeckWall_z42 | Sketch1 | cut trimming what this small boss added (87 % of it); other direction: a real operation? | look | 12/23/2026 |
| Boss_ArmWide | 92.93 | Boss-Extrude2 | Sketch2 | boss between the same two heights as this one: one outline | yes | 12/23/2026 |
| Boss_HubNotch_z42 | 141.39 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 12/23/2026 |
| Boss_HubShelf_z06 | 11.51 | Boss_FloorCorner_z06 | Sketch_FloorCorner | boss between the same two heights as this one: one outline | yes | 12/23/2026 |
| Boss_Rib | 50.67 | Cut-Revolve3 | Sketch3 | boss filling what this cut removed (67 % of it) | yes | 12/23/2026 |
| Fillet_Rib_R2 | 16.23 | Boss_Rib | Sketch3 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/23/2026 |
| Cut_RibTrim | 7.13 | Fillet_Rib_R2 | Sketch3 | cut trimming what this small boss added (61 % of it) | yes | 12/23/2026 |

### Components/LimbClamp: 11 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| EndWall | 409.11 | Boss-Extrude1 | Sketch1 | its sketch repeats 5 of its 8 segments from this feature's sketch | look | 12/3/2026 |

### Components/PlateArm: 24 features, 5 rows, 2 body comparisons failed (rows are a minimum)

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Boss-Extrude4 | 997.38 | Boss-Extrude1 | Sketch1 | its sketch repeats 5 of its 8 segments from this feature's sketch | look | 5/30/2026 |
| Ø3.1 (3.05) Diameter Hole1 | 31.42 | Boss-Extrude4 | Sketch1 | cut trimming what this small boss added (56 % of it) | yes | 5/30/2026 |
| Fillet18 | 82.60 | Boss-Extrude4 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look | 5/30/2026 |
| Fillet17 | 148.77 | Boss-Extrude4 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look | 5/30/2026 |
| Chamfer7 | 118.43 | Fillet18 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look | 5/30/2026 |

### Components/PlateMidarmV2: 14 features, 2 rows, 1 body comparisons failed (rows are a minimum)

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Boss-Extrude3 | 259.10 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 5/13/2026 |
| Cut-Extrude8 | 457.99 | Boss-Extrude3 | Sketch1 | its sketch repeats 4 of its 7 segments from this feature's sketch | look | 8/14/2026 |

### Components/PlateSliderV3: 18 features, 7 rows

LEFT: head and tooth are layers at different heights, the fillets are real.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude3 | 50.74 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes | 5/30/2026 |
| Boss_CARW_Tooth | 69.19 | Boss-Extrude1 | Sketch1 | its sketch repeats 3 of its 7 segments from this feature's sketch | look | 12/5/2026 |
| Fillet_CARW_StringRound | 2.05 | Boss_CARW_Tooth | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look | 12/5/2026 |
| Fillet_CARW_ToothRoot | 2.06 | Fillet_CARW_StringRound | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look | 12/5/2026 |
| Fillet_CARW_ToothFront | 0.63 | Boss_CARW_Tooth | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look | 12/5/2026 |
| Fillet_CARW_ChannelEdgeBreak | 0.13 | Boss_CARW_Tooth | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look | 12/5/2026 |
| Chamfer1 | 4.00 | Boss_CARW_Tooth | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look | 12/5/2026 |

### Components/RiserLeft: 2 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Bounding Box | 0.00 | ? | ? | changes only 0.000 mm3 | look | 6/5/2026 |

### Components/RiserRight: 4 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Bounding Box | 0.00 | ? | ? | changes only 0.000 mm3 | look | 6/20/2026 |

### Components/RiserStock: 37 features, 5 rows, 1 body comparisons failed (rows are a minimum)

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Bounding Box | 0.00 | ? | ? | changes only 0.000 mm3 | look | 6/4/2026 |
| Cut-Extrude3 | 113.22 | Boss-Extrude6 | Sketch5 | cut trimming what this small boss added (100 % of it) | yes | 6/1/2026 |
| Cut-Extrude5 | 51.32 | Cut-Extrude4 | Sketch9 | its sketch repeats 2 of its 2 segments from this feature's sketch | look | 6/1/2026 |
| Cut-Extrude6 | 154.32 | Boss-Extrude10 | Sketch10 | cut trimming what this small boss added (55 % of it) | yes | 6/1/2026 |
| Cut-Extrude14 | 85.32 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes | 6/5/2026 |

### Components/Sear: 31 features, 8 rows, 3 body comparisons failed (rows are a minimum)

READY: 14 features folded into Sketch1 (`fold_sear.py`).

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Split at sear mid plane | 0.00 | Boss-Extrude1 | Sketch1 | changes only 0.000 mm3 | look | 12/18/2026 |
| Pivot boss -Y | 3.82 | Pivot boss +Y | Pivot boss +Y sketch | its sketch repeats 2 of its 2 segments from this feature's sketch | look | 12/18/2026 |
| Lug +Y | 19.67 | Lug -Y | Sketch_StopLug | its sketch repeats 4 of its 4 segments from this feature's sketch | look | 12/19/2026 |
| Fillet lug root R1 +Y | 0.07 | Lug +Y | Sketch_StopLug | fillet or chamfer on an edge of a patch: goes with it | look | 12/19/2026 |
| Fillet lug outer R1 +Y | 0.15 | Lug +Y | Sketch_StopLug | fillet or chamfer on an edge of a patch: goes with it | look | 12/19/2026 |
| Centre outline at cheek level | 9.67 | Cut-LobeStep | Sketch_LobeStep | boss filling what this cut removed (68 % of it) | yes | 12/19/2026 |
| Foot R1.5 -Y | 0.16 | Lug -Y | Sketch_StopLug | boss between the same two heights as this one: one outline | yes | 12/19/2026 |
| Foot R1.5 +Y | 0.09 | Lug +Y | Sketch_StopLug | boss between the same two heights as this one: one outline | yes | 12/19/2026 |

### Components/SearStopSleeve: 3 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Mark notch | 0.29 | Tube | TubeSketch | changes only 0.287 mm3 | look | 12/15/2026 |

### Components/SliderBody_MidPlate2: 15 features, 6 rows

LEFT, not tried: same bump as the outer plate, but Fillet3 also rounds another corner.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude2 | 9891.40 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes | 5/8/2026 |
| Fillet1 | 0.09 | Cut-Extrude2 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 5/14/2026 |
| Fillet2 | 0.48 | Cut-Extrude2 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 5/14/2026 |
| Boss-Extrude2 | 6368.52 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 5/30/2026 |
| Boss-NutStopBoss | 33.23 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 12/15/2026 |
| Fillet-NutStopBoss | 0.44 | Boss-NutStopBoss | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/15/2026 |

### Components/SliderBody_MidPlateV2: 24 features, 8 rows

LEFT: tried 4 times, fails (see handoff).

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Boss-Extrude3 | 1722.53 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 5/31/2026 |
| Boss-NutStopBoss | 42.44 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 12/15/2026 |
| Fillet-NutStopBoss | 0.64 | Boss-NutStopBoss | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/15/2026 |
| SliderBody_SlotMaster | 0.00 | ? | ? | changes only 0.000 mm3 | look | 11/29/2026 |
| Boss-FrontOutline | 1819.15 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 11/29/2026 |
| Cut-SlotsMidOnly | 503.38 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes | 11/29/2026 |
| Fillet9 | 2.40 | Boss-FrontOutline | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/4/2026 |
| Chamfer1 | 1.43 | Cut-SlotsMidOnly | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/4/2026 |

### Components/SliderBody_OutPlateV2: 20 features, 8 rows

READY: nut-stop bump and three roundings folded (`fold_outplate.py`).

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Boss-Extrude2 | 611.20 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 6/5/2026 |
| Boss-NutStopBoss | 22.15 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 12/15/2026 |
| Fillet-NutStopBoss | 0.29 | Boss-NutStopBoss | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/15/2026 |
| Fillet6 | 1.52 | Boss-Extrude2 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 7/3/2026 |
| SliderBody_SlotMaster | 0.00 | ? | ? | changes only 0.000 mm3 | look | 11/29/2026 |
| Boss-FrontOutline | 909.58 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 11/29/2026 |
| Cut-RearStopRelief | 3.72 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes | 12/3/2026 |
| Fillet7 | 1.20 | Boss-FrontOutline | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 12/4/2026 |

### Components/Tensioner: 22 features, 4 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Boss-Extrude2 | 1461.79 | Boss-Extrude1 | Sketch1 | its sketch repeats 8 of its 8 segments from this feature's sketch | look | 6/5/2026 |
| Boss-Extrude3 | 137.70 | Boss-Extrude1 | Sketch1 | its sketch repeats 3 of its 4 segments from this feature's sketch | look | 6/5/2026 |
| Fillet25 | 1.39 | Boss-Extrude2 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look | 12/21/2026 |
| Fillet_RearCornerEdge | 13.89 | Fillet25 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look | 12/22/2026 |

### Components/TopHandle: 10 features, 5 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude4 | 963.22 | Cut-Extrude2 | Sketch3 | its sketch repeats 6 of its 6 segments from this feature's sketch | look | 6/13/2026 |
| Cut-Extrude5 | 2451.28 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes | 6/13/2026 |
| Fillet3 | 666.02 | Cut-Extrude5 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 6/13/2026 |
| Fillet4 | 2675.08 | Cut-Extrude5 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 6/13/2026 |
| VarFillet4 | 297.12 | Cut-Extrude5 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 6/13/2026 |

### Components/TriggerLeft: 12 features, 1 rows

READY: stop-pin slot folded into Sketch1 (`fold_triggers.py`); Block recess stays, its own machining step at its own depth.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Block recess | 21.49 | Boss-Extrude1 | Sketch1 | its sketch repeats 7 of its 11 segments from this feature's sketch | look | 12/3/2026 |

### Components/TriggerRight: 6 features, 2 rows

READY with TriggerLeft (derived from it). Its two rows are his June cuts from one sketch at different depths: left.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude3 | 64.53 | Cut-Extrude1 | Sketch7 | its sketch repeats 4 of its 4 segments from this feature's sketch | look | 8/9/2026 |
| Cut-Extrude2 | 7.91 | Cut-Extrude1 | Sketch7 | its sketch repeats 4 of its 4 segments from this feature's sketch | look | 6/6/2026 |

### Components/TriggerSpringSupport: 4 features, 2 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude1 | 21.85 | Boss-Extrude1 | Sketch1 | its sketch repeats 9 of its 9 segments from this feature's sketch | look | 5/30/2026 |
| Cut-Extrude2 | 21.85 | Boss-Extrude1 | Sketch1 | its sketch repeats 9 of its 9 segments from this feature's sketch | look | 5/30/2026 |

### Bearings/2x1 Oblong Slider Trimmed: 4 features, 1 rows

LEFT, not tried: outside the spec's nine parts.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude1 | 4.29 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes | 8/9/2026 |

### Bearings/2x2 Oblong Slider: 4 features, 2 rows

LEFT, not tried: two flange ends of the 12-23 CUSHION-ONE-OP edit; needs the boss contours reselected.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Flange-End1 | 3.23 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 12/23/2026 |
| Flange-End2 | 3.23 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 12/23/2026 |

### SDSliderTest/CylLimbRetainer: 4 features, 1 rows

LEFT: his old test part.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude2 | 3.44 | Cut-Extrude1 | Sketch3 | its sketch repeats 2 of its 2 segments from this feature's sketch | look | 6/1/2026 |

### SDSliderTest/Handle: 23 features, 2 rows

LEFT: his old test part.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude5 | 48.52 | Loft1 | Sketch10 | cut trimming what this small boss added (100 % of it) | yes | 6/5/2026 |
| Cut-Extrude6 | 31.02 | Loft1 | Sketch10 | cut trimming what this small boss added (100 % of it) | yes | 6/5/2026 |

### SDSliderTest/MirrorRiser: 6 features, 4 rows

LEFT: his old test part.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Surface-Fill1 | 0.00 | RiserStock_Mirrored1 | RiserStock_Mirrored1 | changes only 0.000 mm3 | look | 5/31/2026 |
| Surface-Fill2 | 0.00 | RiserStock_Mirrored1 | RiserStock_Mirrored1 | changes only 0.000 mm3 | look | 5/31/2026 |
| Boss-Extrude1 | 0.00 | RiserStock_Mirrored1 | RiserStock_Mirrored1 | changes only 0.000 mm3 | look | 5/31/2026 |
| Boss-Extrude3 | 0.00 | Boss-Extrude1 | RiserStock_Mirrored1 | its sketch repeats 2 of its 2 segments from this feature's sketch | look | 5/31/2026 |

### SDSliderTest/PlateSlider: 6 features, 1 rows

LEFT: his old test part.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude3 | 28.27 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes | 5/30/2026 |

### SDSliderTest/PlateSliderV2: 7 features, 1 rows

LEFT: his old test part.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude3 | 26.86 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes | 5/30/2026 |

### SDSliderTest/Riser: 2 features, 1 rows

LEFT: his old test part.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude1 | 0.00 | RiserStock | Sketch1-RiserStock | changes only 0.000 mm3 | look | 6/1/2026 |

### SDSliderTest/SliderBody_Swingarm: 14 features, 6 rows

LEFT: his old test part.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Extrude1 | 20983.59 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes | 5/8/2026 |
| Boss-Extrude3 | 1030.61 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes | 5/30/2026 |
| Fillet14 | 11.92 | Boss-Extrude3 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 5/30/2026 |
| Fillet12 | 10.53 | Cut-Extrude1 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 5/14/2026 |
| VarFillet1 | 72.29 | Boss-Extrude3 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 5/30/2026 |
| Fillet15 | 5.10 | VarFillet1 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes | 5/30/2026 |

### Fasteners/M2.5/M2.5 Nut: 5 features, 2 rows

LEFT: bought part model.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Revolve2 | 0.14 | Boss-Extrude1 | Sketch1 | changes only 0.143 mm3 | look | 5/30/2026 |
| Mirror1 | 0.14 | Boss-Extrude1 | Sketch1 | changes only 0.143 mm3 | look | 5/30/2026 |

### Fasteners/M3/M3 Nut: 5 features, 2 rows

LEFT: bought part model.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Revolve2 | 0.13 | Boss-Extrude1 | Sketch1 | changes only 0.132 mm3 | look | 5/30/2026 |
| Mirror1 | 0.13 | Boss-Extrude1 | Sketch1 | changes only 0.132 mm3 | look | 5/30/2026 |

### Fasteners/M4/M4 Nut: 5 features, 2 rows

LEFT: bought part model.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Revolve2 | 0.14 | Boss-Extrude1 | Sketch1 | changes only 0.137 mm3 | look | 5/30/2026 |
| Mirror1 | 0.14 | Boss-Extrude1 | Sketch1 | changes only 0.137 mm3 | look | 5/30/2026 |

### Fasteners/M5/M5 Nut: 5 features, 2 rows

LEFT: bought part model.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Revolve2 | 0.45 | Boss-Extrude1 | Sketch1 | changes only 0.449 mm3 | look | 5/30/2026 |
| Mirror1 | 0.45 | Boss-Extrude1 | Sketch1 | changes only 0.449 mm3 | look | 5/30/2026 |

### Fasteners/M6/M6 Nut: 5 features, 2 rows

LEFT: bought part model.

| Feature | mm³ | Corrects | Belongs in | Why | Sure | Made |
|---|---|---|---|---|---|---|
| Cut-Revolve2 | 0.47 | Boss-Extrude1 | Sketch1 | changes only 0.465 mm3 | look | 5/30/2026 |
| Mirror1 | 0.47 | Boss-Extrude1 | Sketch1 | changes only 0.466 mm3 | look | 5/30/2026 |

## 2. Every part (194)

| Part | Features before | Rows | Failed comparisons | Volume | Rebuild errors |
|---|---|---|---|---|---|
| Components/25mm Limb Preload | 3 | 0 | 0 | 41446.66 | 0 |
| Components/25mm Limb | 3 | 0 | 0 | 41446.527 | 0 |
| Components/ArmSpacer | 5 | 0 | 0 | 1096.793 | 0 |
| Components/BackerBar7075 | 1 | 0 | 0 | 138.75 | 0 |
| Components/BackerFlatHSS2x4 | 1 | 0 | 0 | 118.4 | 0 |
| Components/BoltFletch | 4 | 0 | 0 | 556.1 | 0 |
| Components/BoltGuide | 7 | 0 | 0 | 3139.865 | 0 |
| Components/BoltHoldArm | 3 | 0 | 0 | 636.601 | 0 |
| Components/BoltHoldBracket | 7 | 0 | 0 | 1222.882 | 0 |
| Components/BoltHoldSpring | 4 | 1 | 0 | 32.514 | 0 |
| Components/BoltSpring | 8 | 0 | 0 | 1759.803 | 0 |
| Components/Bolt_B250 | 4 | 1 | 0 | 3487.93 | 0 |
| Components/BottomCylLimbRetainer | 2 | 0 | 0 | 4697.708 | 0 |
| Components/CableKnob | 3 | 0 | 0 | 328.77 | 0 |
| Components/CylLimbRetainerStock | 7 | 1 | 0 | 5187.415 | 0 |
| Components/DetentWire | 3 | 2 | 0 | 1.716 | 0 |
| Components/EccentricBush | 3 | 0 | 0 | 102.168 | 0 |
| Components/ExtLimbClamp | 6 | 0 | 0 | 701.455 | 0 |
| Components/FrontLimbHolder | 6 | 1 | 0 | 2340.043 | 0 |
| Components/FrontLock | 3 | 1 | 0 | 1302.514 | 0 |
| Components/FrontSpacer | 4 | 1 | 0 | 455.03 | 0 |
| Components/HandleLeft | 9 | 1 | 0 | 62599.521 | 0 |
| Components/HandleMiddle | 12 | 0 | 0 | 34877.71 | 0 |
| Components/HandleRight | 13 | 0 | 0 | 60570.769 | 0 |
| Components/HandleStock | 23 | 0 | 0 | 63440.465 | 0 |
| Components/HandleSwivel | 8 | 0 | 0 | 35463.687 | 0 |
| Components/IgliCoating | 11 | 7 | 0 | 1195.086 | 0 |
| Components/LeftCam | 57 | 39 | 0 | 6957.078 | 0 |
| Components/LimbClamp | 11 | 1 | 0 | 4577.968 | 0 |
| Components/LimbClampSpacer | 3 | 0 | 0 | 628.235 | 0 |
| Components/LimbCushion | 3 | 0 | 0 | 1486.932 | 0 |
| Components/MirrorExtLimbClamp | 1 | 0 | 0 | 701.455 | 0 |
| Components/MirrorLeftCam | 1 | 0 | 0 | 6957.065 | 0 |
| Components/MirrorLimbClamp | 1 | 0 | 0 | 4577.9 | 0 |
| Components/MirrorLimbClampSpacer | 1 | 0 | 0 | 628.235 | 0 |
| Components/MirrorSliderBody_MidPlateV2 | 1 | 0 | 0 | 12688.291 | 0 |
| Components/MirrorSliderBody_OutPlateV2 | 1 | 0 | 0 | 7867.484 | 0 |
| Components/NutStopSleeve | 1 | 0 | 0 | 276.814 | 0 |
| Components/NutV2 | 3 | 0 | 0 | 745.037 | 0 |
| Components/PlateArm | 24 | 5 | 2 | 15420.032 | 0 |
| Components/PlateArm_ M | 6 | 0 | 0 | 15199.725 | 0 |
| Components/PlateMidarmV2 | 14 | 2 | 1 | 7775.004 | 0 |
| Components/PlateMidarmV2_M | 5 | 0 | 0 | 7575.706 | 0 |
| Components/PlateSliderV3 | 18 | 7 | 0 | 959.966 | 0 |
| Components/PlateSliderV3_M | 7 | 0 | 0 | 915.382 | 0 |
| Components/RearLimbHolder | 12 | 0 | 0 | 10246.013 | 0 |
| Components/RiserClamp | 11 | 0 | 0 | 15180.609 | 0 |
| Components/RiserLeft | 2 | 1 | 0 | 34540.818 | 0 |
| Components/RiserRight | 4 | 1 | 0 | 34541.13 | 0 |
| Components/RiserStock | 37 | 5 | 1 | 34540.818 | 0 |
| Components/SafetyBolt | 2 | 0 | 0 | 310.61 | 0 |
| Components/SafetyDetentWire | 2 | 0 | 0 | 6.921 | 0 |
| Components/SafetyStopBolt | 1 | 0 | 0 | 298.713 | 0 |
| Components/Sear | 31 | 8 | 3 | 959.171 | 0 |
| Components/SearNeedle | 1 | 0 | 0 | 4.555 | 0 |
| Components/SearRoller | 2 | 0 | 0 | 154.676 | 0 |
| Components/SearRollerAxle | 1 | 0 | 0 | 32.358 | 0 |
| Components/SearSpring | 3 | 0 | 0 | 164.517 | 0 |
| Components/SearSpringSpacerA | 1 | 0 | 0 | 60.134 | 0 |
| Components/SearSpringSpacerB | 1 | 0 | 0 | 5.137 | 0 |
| Components/SearStopSleeve | 3 | 1 | 0 | 220.747 | 0 |
| Components/SliderBody_MidPlate2 | 15 | 6 | 0 | 8125.048 | 0 |
| Components/SliderBody_MidPlateV2 | 24 | 8 | 0 | 12688.291 | 0 |
| Components/SliderBody_OutPlateV2 | 20 | 8 | 0 | 7867.484 | 0 |
| Components/SliderBody_SlotMaster | 0 | 0 | 0 | 0.0 | 0 |
| Components/SliderSpacer | 4 | 0 | 0 | 177.654 | 0 |
| Components/StopBlock98A | 2 | 0 | 0 | 166.927 | 0 |
| Components/StopDowel3x24 | 1 | 0 | 0 | 168.854 | 0 |
| Components/StopPin2x24 | 1 | 0 | 0 | 78.305 | 0 |
| Components/Strings/LoadCableM_ext | 4 | 0 | 0 | 1212.513 | 0 |
| Components/Strings/LoadCableP_ext | 4 | 0 | 1 | 1212.681 | 0 |
| Components/Strings/LoadPrimaryString_ext | 7 | 0 | 0 | 2802.242 | 0 |
| Components/Strings/PreloadCableM_ext | 4 | 0 | 0 | 1212.502 | 0 |
| Components/Strings/PreloadCableP_ext | 4 | 0 | 0 | 1212.76 | 0 |
| Components/Strings/PreloadPrimaryString_ext | 7 | 0 | 0 | 2803.128 | 0 |
| Components/Tensioner | 22 | 4 | 0 | 21312.323 | 0 |
| Components/TopCylLimbRetainer | 3 | 0 | 0 | 4259.861 | 0 |
| Components/TopHandle | 10 | 5 | 0 | 30315.839 | 0 |
| Components/TriggerBlockDowel | 1 | 0 | 0 | 7.226 | 0 |
| Components/TriggerLeft | 12 | 1 | 0 | 3395.035 | 0 |
| Components/TriggerPivotPin | 2 | 0 | 0 | 168.854 | 0 |
| Components/TriggerPlunger | 1 | 0 | 0 | 45.854 | 0 |
| Components/TriggerReleaseBlock | 2 | 0 | 0 | 38.307 | 0 |
| Components/TriggerRight | 6 | 2 | 0 | 3284.298 | 0 |
| Components/TriggerSpring | 1 | 0 | 0 | 178.96 | 0 |
| Components/TriggerSpringSupport | 4 | 2 | 0 | 221.722 | 0 |
| Bearings/2x1 Oblong Slider Trimmed | 4 | 1 | 0 | 72.844 | 0 |
| Bearings/2x1 Oblong Slider | 2 | 0 | 0 | 98.175 | 0 |
| Bearings/2x2 Oblong Slider | 4 | 2 | 0 | 85.746 | 0 |
| Bearings/4.3x0 Oblong Slider | 2 | 0 | 0 | 119.926 | 0 |
| Bearings/6X25 | 2 | 0 | 0 | 730.472 | 0 |
| Bearings/HK0608 Washer | 1 | 0 | 0 | 27.723 | 0 |
| Bearings/HK0608 | 1 | 0 | 0 | 402.124 | 0 |
| Bearings/Mirror2x1 Oblong Slider Trimmed | 1 | 0 | 0 | 72.844 | 0 |
| Bearings/Mirror6X25 | 1 | 0 | 0 | 730.472 | 0 |
| SDSliderTest/15mm POM Bushing | 1 | 0 | 0 | 105.292 | 0 |
| SDSliderTest/2mmpin | 1 | 0 | 0 | 9.425 | 0 |
| SDSliderTest/CylLimbRetainer | 4 | 1 | 0 | 2726.187 | 0 |
| SDSliderTest/FrontStop | 1 | 0 | 0 | 384.46 | 0 |
| SDSliderTest/Handle | 23 | 2 | 0 | 83448.26 | 0 |
| SDSliderTest/Mirror25mm Limb | 1 | 0 | 0 | 41446.975 | 0 |
| SDSliderTest/MirrorBottomCylLimbRetainer | 1 | 0 | 0 | 4697.721 | 0 |
| SDSliderTest/MirrorFrontSpacer | 1 | 0 | 0 | 455.03 | 0 |
| SDSliderTest/MirrorHandle | 1 | 0 | 0 | 83454.298 | 0 |
| SDSliderTest/MirrorLimbClamp1 | 1 | 0 | 0 | 4577.9 | 0 |
| SDSliderTest/MirrorPlateArm | 1 | 0 | 0 | 15420.008 | 0 |
| SDSliderTest/MirrorPlateMidarmV2 | 1 | 0 | 0 | 7773.612 | 0 |
| SDSliderTest/MirrorPlateSlider | 1 | 0 | 0 | 364.247 | 0 |
| SDSliderTest/MirrorRiser | 6 | 4 | 0 | 34437.161 | 5 |
| SDSliderTest/MirrorSliderBody_OutPlate | 2 | 0 | 0 | 8011.474 | 0 |
| SDSliderTest/MirrorTopCylLimbRetainer | 1 | 0 | 0 | 4259.875 | 0 |
| SDSliderTest/POM Bushing | 1 | 0 | 0 | 14.039 | 0 |
| SDSliderTest/PlateSlider | 6 | 1 | 0 | 345.263 | 1 |
| SDSliderTest/PlateSliderV2 | 7 | 1 | 0 | 364.247 | 0 |
| SDSliderTest/Riser | 2 | 1 | 0 | 34540.818 | 1 |
| SDSliderTest/SliderBody_Swingarm | 14 | 6 | 0 | 9913.355 | 1 |
| SDSliderTest/StringSection | 1 | 0 | 0 | 70.686 | 0 |
| SDSliderTest/Trigger_M | 14 | 0 | 0 | 2559.247 | 0 |
| Fasteners/3mm/10.15 | 3 | 0 | 0 | 157.585 | 0 |
| Fasteners/3mm/14.19 | 3 | 0 | 0 | 185.86 | 0 |
| Fasteners/3mm/16.21 | 2 | 0 | 0 | 205.15 | 0 |
| Fasteners/3mm/18.23 | 2 | 0 | 0 | 219.288 | 0 |
| Fasteners/3mm/20.25 | 2 | 0 | 0 | 233.425 | 0 |
| Fasteners/3mm/25.30 | 2 | 0 | 0 | 268.768 | 0 |
| Fasteners/3mm/3X11.9 | 1 | 0 | 0 | 84.116 | 0 |
| Fasteners/3mm/3x10 Dowel | 1 | 0 | 0 | 70.686 | 0 |
| Fasteners/3mm/3x10 | 1 | 0 | 0 | 70.686 | 0 |
| Fasteners/3mm/3x22 Dowel | 4 | 0 | 0 | 237.719 | 0 |
| Fasteners/3mm/3x27 Dowel | 5 | 0 | 0 | 190.852 | 0 |
| Fasteners/3mm/3x33 Dowel | 4 | 0 | 0 | 280.13 | 0 |
| Fasteners/3mm/3x7.5 Dowel | 1 | 0 | 0 | 53.014 | 0 |
| Fasteners/5mm/5x33 Dowel | 4 | 0 | 0 | 784.105 | 0 |
| Fasteners/M2.5/M2.5 Nut | 5 | 2 | 0 | 38.539 | 0 |
| Fasteners/M2.5/M2.5 Washer | 1 | 0 | 0 | 7.363 | 0 |
| Fasteners/M2.5/M2.5x16 | 3 | 0 | 0 | 114.313 | 0 |
| Fasteners/M2/2x10 Dowel | 3 | 0 | 0 | 30.556 | 0 |
| Fasteners/M2/2x8 Dowel | 2 | 0 | 0 | 24.898 | 0 |
| Fasteners/M2/4mm Thick Spacer | 1 | 0 | 0 | 33.427 | 0 |
| Fasteners/M2/DIN6799_EClip_2mm | 1 | 0 | 0 | 5.757 | 0 |
| Fasteners/M2/M2 Washer | 1 | 0 | 0 | 4.75 | 0 |
| Fasteners/M2/M2x10 | 2 | 0 | 0 | 53.085 | 0 |
| Fasteners/M2/M2x4 SetScrew | 3 | 0 | 0 | 9.998 | 0 |
| Fasteners/M2/M2x4-2.5 | 2 | 0 | 0 | 29.523 | 0 |
| Fasteners/M2/M2x4 | 2 | 0 | 0 | 34.235 | 0 |
| Fasteners/M2/M2x6 | 2 | 0 | 0 | 40.518 | 0 |
| Fasteners/M2/M2x8 | 2 | 0 | 0 | 46.801 | 0 |
| Fasteners/M3/M3 2mm Thick Spacer | 1 | 0 | 0 | 61.874 | 0 |
| Fasteners/M3/M3 4.5mm Thick Spacer | 1 | 0 | 0 | 139.216 | 0 |
| Fasteners/M3/M3 4mm Thick Spacer | 1 | 0 | 0 | 82.907 | 0 |
| Fasteners/M3/M3 5mm Thick Spacer | 1 | 0 | 0 | 41.783 | 0 |
| Fasteners/M3/M3 7mm Thick Spacer | 1 | 0 | 0 | 58.496 | 0 |
| Fasteners/M3/M3 Nut | 5 | 2 | 0 | 50.158 | 0 |
| Fasteners/M3/M3 Washer | 1 | 0 | 0 | 14.966 | 0 |
| Fasteners/M3/M3x10 | 2 | 0 | 0 | 131.135 | 0 |
| Fasteners/M3/M3x16 | 2 | 0 | 0 | 173.547 | 0 |
| Fasteners/M3/M3x18 | 2 | 0 | 0 | 187.684 | 0 |
| Fasteners/M3/M3x20 Countersunk | 2 | 0 | 0 | 146.024 | 0 |
| Fasteners/M3/M3x20 | 3 | 0 | 0 | 174.918 | 0 |
| Fasteners/M3/M3x25 | 2 | 0 | 0 | 237.164 | 0 |
| Fasteners/M3/M3x30-12.5 | 2 | 0 | 0 | 138.44 | 0 |
| Fasteners/M3/M3x35-23 | 2 | 0 | 0 | 202.956 | 0 |
| Fasteners/M3/M3x35 | 2 | 0 | 0 | 271.663 | 0 |
| Fasteners/M3/M3x4 | 2 | 0 | 0 | 88.724 | 0 |
| Fasteners/M3/M3x50-32 | 2 | 0 | 0 | 267.681 | 0 |
| Fasteners/M3/M3x50-36 | 2 | 0 | 0 | 290.583 | 0 |
| Fasteners/M3/M3x50-38 | 2 | 0 | 0 | 302.034 | 0 |
| Fasteners/M3/M3x50 | 2 | 0 | 0 | 370.741 | 0 |
| Fasteners/M3/M3x6 | 2 | 0 | 0 | 102.861 | 0 |
| Fasteners/M3/M3x8 Countersunk | 2 | 0 | 0 | 61.201 | 0 |
| Fasteners/M3/M3x8 | 2 | 0 | 0 | 116.998 | 0 |
| Fasteners/M3/MirrorM3x8 Countersunk | 1 | 0 | 0 | 61.201 | 0 |
| Fasteners/M4/M4 Nut | 5 | 2 | 0 | 92.065 | 0 |
| Fasteners/M4/M4 Washer | 1 | 0 | 0 | 22.449 | 0 |
| Fasteners/M4/M4x10 | 2 | 0 | 0 | 264.013 | 0 |
| Fasteners/M4/M4x12 Countersunk | 2 | 0 | 0 | 183.93 | 0 |
| Fasteners/M4/M4x12 | 2 | 0 | 0 | 289.146 | 0 |
| Fasteners/M4/M4x14 | 2 | 0 | 0 | 314.279 | 0 |
| Fasteners/M4/M4x18 | 2 | 0 | 0 | 364.544 | 0 |
| Fasteners/M4/M4x25 | 2 | 0 | 0 | 452.509 | 0 |
| Fasteners/M4/M4x30 | 2 | 0 | 0 | 515.341 | 0 |
| Fasteners/M4/M4x40 | 2 | 0 | 0 | 641.004 | 0 |
| Fasteners/M4/M4x8 | 2 | 0 | 0 | 238.881 | 0 |
| Fasteners/M4/MirrorM4 Nut | 1 | 0 | 0 | 92.064 | 0 |
| Fasteners/M4/MirrorM4 Washer | 1 | 0 | 0 | 22.449 | 0 |
| Fasteners/M4/MirrorM4x12 | 1 | 0 | 0 | 289.146 | 0 |
| Fasteners/M5/M5 4mm Thick Spacer | 1 | 0 | 0 | 119.349 | 0 |
| Fasteners/M5/M5 Nut | 5 | 2 | 0 | 176.288 | 0 |
| Fasteners/M5/M5x46 | 3 | 0 | 0 | 1096.947 | 0 |
| Fasteners/M5/M5x50 | 3 | 0 | 0 | 1161.242 | 0 |
| Fasteners/M6/M6 Nut | 5 | 2 | 0 | 332.6 | 0 |
| Fasteners/M6/M6 Washer | 1 | 0 | 0 | 122.887 | 0 |
| Fasteners/M6/M6x16 Countersunk | 2 | 0 | 0 | 562.336 | 0 |
| Fasteners/M6/M6x16 | 2 | 0 | 0 | 858.676 | 0 |
| Fasteners/M6/M6x20 Countersunk | 2 | 0 | 0 | 675.433 | 0 |

## 3. The folded parts after the fold

Output of `check_parts.py` on the rehearsed copies: `sketch_quality`, `patch_audit`, `edit_test` (each dimension changed, rebuilt, put back). TriggerRight has no sketch of its own edited; its rows are in section 1. Last lines: part, before/after, rebuild errors, STEP bytes, volume in mm³.


### After: Sear

**Sear: editable NO, agent standard NO.** 1 of 1 sketches not editable

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 29 | 37 | 0 | 18 | 3 | 0 | no | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 37 sketch dimensions.

**Sear: 17 features, 3 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Split at sear mid plane | 0.00 | Boss-Extrude1 | Sketch1 | changes only 0.000 mm3 | look |
| Pivot boss -Y | 3.82 | Pivot boss +Y | Pivot boss +Y sketch | its sketch repeats 2 of its 2 segments from this feature's sketch | look |
| Centre outline at cheek level | 9.67 | Cut-LobeStep | Sketch_LobeStep | boss filling what this cut removed (68 % of it) | yes |

2 body comparisons failed in SolidWorks: read the rows as a minimum.

Under-defined before the edit test: ['Sketch3']

| Dimension | Old | New | Volume change (mm3) | Errors | Came back | OK |
|---|---|---|---|---|---|---|
| Lug_Tip_R@Sketch1 | 9.75 | 9.9 | +1.72 | 0 | yes | yes |
| Lug_Foot_R@Sketch1 | 1.5 | 1.8 | +0.18 | 0 | yes | yes |
| Lug_TipRound_R@Sketch1 | 1 | 0.8 | -0.09 | 0 | yes | yes |
| Lug_Front_A@Sketch1 | 9.388 | 10 | +3.15 | 0 | yes | yes |

### After: SliderBody_OutPlateV2

**SliderBody_OutPlateV2: editable yes, agent standard NO.** 3 more sketch(es) short of the agent standard: Sketch1, Sketch4, Sketch6

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 10 | 21 | 0 | 4 | 1 | 0 | yes | no |
| Sketch4 | yes | 11 | 7 | 0 | 0 | 0 | 0 | yes | no |
| Sketch6 | yes | 4 | 2 | 0 | 0 | 0 | 0 | yes | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 30 sketch dimensions.

**SliderBody_OutPlateV2: 16 features, 9 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Cut-Extrude3 | 578.73 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes |
| Boss-Extrude2 | 611.20 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes |
| Fillet3 | 11.50 | Cut-Extrude3 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Chamfer1 | 24.89 | Cut-Extrude3 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Fillet6 | 1.52 | Boss-Extrude2 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes |
| SliderBody_SlotMaster | 0.00 | ? | ? | changes only 0.000 mm3 | look |
| Boss-FrontOutline | 909.58 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes |
| Cut-RearStopRelief | 3.72 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes |
| Fillet7 | 1.20 | Boss-FrontOutline | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes |

Under-defined before the edit test: ['MidPocket-SliderBody_SlotMaster', 'Slots-SliderBody_SlotMaster', 'SlotsMidOnly-SliderBody_SlotMaster', 'FrontOutline-SliderBody_SlotMaster', 'PinPaths-SliderBody_SlotMaster', 'FrontBolts-SliderBody_SlotMaster', 'FrontBlock-SliderBody_SlotMaster', 'MidRearRelief-SliderBody_SlotMaster', 'FrontOutline-SliderBody_SlotMaster<2>', 'Slots-SliderBody_SlotMaster<2>', 'FrontBolts-SliderBody_SlotMaster<2>']

| Dimension | Old | New | Volume change (mm3) | Errors | Came back | OK |
|---|---|---|---|---|---|---|
| NutStop_R@Sketch1 | 3 | 3.2 | +3.70 | 0 | yes | yes |
| NutStop_Round_R@Sketch1 | 1.1 | 1.5 | +0.14 | 0 | yes | yes |
| Corner_R@Sketch4 | 5.5 | 5 | +0.53 | 0 | yes | yes |
| InnerRound_R@Sketch4 | 3.5 | 4 | -2.47 | 0 | yes | yes |
| FootRound_R@Sketch4 | 1.1 | 1.3 | +0.02 | 0 | yes | yes |
| Wall_X@Sketch4 | 17.6 | 17.8 | +8.26 | 0 | yes | yes |

### After: TriggerLeft

**TriggerLeft: editable NO, agent standard NO.** 1 of 1 sketches not editable

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 58 | 78 | 48 | 1 | 14 | 76 | no | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 78 sketch dimensions.

**TriggerLeft: 11 features, 1 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Block recess | 21.49 | Boss-Extrude1 | Sketch1 | its sketch repeats 7 of its 11 segments from this feature's sketch | look |

Under-defined before the edit test: []

| Dimension | Old | New | Volume change (mm3) | Errors | Came back | OK |
|---|---|---|---|---|---|---|
| StopSlot_End_R@Sketch1 | 2.2 | 2.3 | -9.08 | 0 | yes | yes |
| StopSlot_Up_Y@Sketch1 | 1.7936 | 1.9 | -1.97 | 0 | yes | yes |
| StopSlot_Up_Y@Sketch1 | 1.7936 | 1.5 | +5.30 | 0 | yes | yes |
Sear before 0 410015 959.171
Sear after 0 407368 959.171
SliderBody_OutPlateV2 before 0 184664 7867.484
SliderBody_OutPlateV2 after 0 184601 7867.484
TriggerLeft before 0 305446 3395.035
TriggerLeft after 0 305413 3395.035
TriggerRight before 0 293405 3284.298
TriggerRight after 0 293410 3284.298
