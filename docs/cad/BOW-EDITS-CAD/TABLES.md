# BOW-EDITS-CAD: sketch, edit and patch tables, read from his saved files 2026-12-28

## Components/LimbClamp.SLDPRT

**LimbClamp: editable yes, agent standard NO.** 3 more sketch(es) short of the agent standard: Sketch1, Sketch2, Sketch3; 4 feature(s) with a default name: Boss-Extrude1, Fillet1, Cut-Extrude1, Cut-Extrude2; 7 feature dimension(s) with a default name: D1@Boss-Extrude1, D1@Fillet1, D1@Cut-Extrude1, D2@OuterEdges

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 13 | 7 | 0 | 0 | 0 | 1 | yes | no |
| Sketch2 | yes | 1 | 3 | 0 | 0 | 0 | 1 | yes | no |
| Sketch3 | yes | 1 | 2 | 0 | 0 | 0 | 1 | yes | no |
| EndWallSketch | yes | 4 | 0 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Opening_Low_Lower | yes | 5 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Opening_Up_Lower | yes | 5 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Opening_Low | yes | 5 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Opening_Up | yes | 5 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_DriftHole_Lower | yes | 1 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_DriftHole | yes | 1 | 3 | 0 | 0 | 0 | 0 | yes | yes |

13 features, 0 sketched ones under 0.5 mm3 (None = not measured); 42 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| Axle_Y@Sketch2 | 7.85 | 7.95 | 0.0 | 0 | True | - | yes |
| Drift_D@Sketch_DriftHole | 2.0 | 2.2 | -1.59 | 0 | True | - | yes |
| Edge_W@OuterEdges | 0.5 | 0.6 | -11.05 | 0 | True | - | yes |

**LimbClamp: 13 features, 1 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| EndWall | 443.79 | Boss-Extrude1 | Sketch1 | its sketch repeats 4 of its 4 segments from this feature's sketch | look |

## Bearings/6X25.SLDPRT

**6X25: editable yes, agent standard NO.** 1 more sketch(es) short of the agent standard: Sketch1; 2 feature(s) with a default name: Boss-Extrude1, Fillet1; 1 feature dimension(s) with a default name: D1@Fillet1

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 1 | 1 | 0 | 0 | 0 | 1 | yes | no |

2 features, 0 sketched ones under 0.5 mm3 (None = not measured); 1 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| Axle_L@Boss-Extrude1 | 26.2 | 26.4 | 5.65 | 0 | True | - | yes |

**6X25: 2 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## Components/SliderBody_MidPlateV2.SLDPRT

**SliderBody_MidPlateV2: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_LugPockets | yes | 20 | 11 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_MagnetSlot | yes | 4 | 4 | 0 | 0 | 1 | 0 | yes | yes |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 15 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| Slot_H@Sketch_MagnetSlot | 2.2 | 2.3 | -1.04 | 0 | True | - | yes |
| Slot_Depth@Cut-MagnetSlot | 1.7 | 1.8 | -0.95 | 0 | True | - | yes |

**SliderBody_MidPlateV2: 29 features, 13 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Boss-Extrude3 | 1722.53 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes |
| Boss-NutStopBoss | 42.44 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes |
| Fillet-NutStopBoss | 0.64 | Boss-NutStopBoss | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Cut_PocketMouth | 1.22 | Cut-LugPockets | Sketch_LugPockets | its sketch repeats 2 of its 6 segments from this feature's sketch | look |
| SliderBody_SlotMaster | 0.00 | ? | ? | changes only 0.000 mm3 | look |
| Boss-FrontOutline | 1819.15 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes |
| Cut-SlotsMidOnly | 503.38 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes |
| Fillet9 | 2.40 | Boss-FrontOutline | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Chamfer1 | 1.43 | Cut-SlotsMidOnly | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Cut-StowStep1 | 2.51 | Cut-StowGroove | StowGroove | its sketch repeats 2 of its 6 segments from this feature's sketch | look |
| Fillet_Step1Front | 0.44 | Cut-StowStep1 | StowGroove | fillet or chamfer on an edge of a patch: goes with it | look |
| Cut-StowStep2 | 1.73 | Cut-StowStep1 | StowGroove | its sketch repeats 3 of its 6 segments from this feature's sketch | look |
| Fillet_Step2Front | 0.18 | Cut-StowStep2 | StowGroove | fillet or chamfer on an edge of a patch: goes with it | look |

## Components/SliderBody_OutPlateV2.SLDPRT

**SliderBody_OutPlateV2: editable NO, agent standard NO.** 8 of 14 sketches not editable; 5 more sketch(es) short of the agent standard: Sketch3, Sketch4, Sketch6, PinPathsLocal; 9 feature(s) with a default name: Boss-Extrude1, Cut-Extrude1, Cut-Extrude3, Boss-Extrude2; 10 feature dimension(s) with a default name: D1@Boss-Extrude1, D1@Cut-Extrude1, D1@Cut-Extrude3, D1@Fillet3; patch feature(s): SliderBody_SlotMaster 0.000 mm3

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1_NutStop_also_MidPlate2_MidPlateV2 | yes | 10 | 21 | 0 | 4 | 1 | 0 | yes | yes |
| Sketch2 | yes | 1 | 3 | 2 | 0 | 0 | 3 | no | no |
| Sketch3 | yes | 3 | 5 | 0 | 0 | 0 | 5 | yes | no |
| Sketch4 | yes | 11 | 7 | 0 | 0 | 0 | 0 | yes | no |
| Sketch5 | yes | 4 | 3 | 2 | 0 | 0 | 3 | no | no |
| Sketch6 | yes | 4 | 2 | 0 | 0 | 0 | 0 | yes | no |
| Sketch7 | yes | 5 | 15 | 3 | 0 | 0 | 15 | no | no |
| Sketch9 | yes | 26 | 12 | 4 | 0 | 0 | 12 | no | no |
| PinPathsLocal | yes | 3 | 1 | 0 | 0 | 0 | 1 | yes | no |
| Sketch_RearStopRelief | yes | 4 | 1 | 0 | 0 | 0 | 1 | yes | no |
| DetentAnchorSketch | yes | 1 | 3 | 1 | 0 | 0 | 3 | no | no |
| DetentGrooveSketch | yes | 8 | 6 | 1 | 0 | 1 | 6 | no | no |
| SafetyDetentAnchorSketch | yes | 1 | 3 | 1 | 0 | 0 | 3 | no | no |
| SafetyDetentGrooveSketch | yes | 4 | 5 | 3 | 0 | 2 | 5 | no | no |

17 features, 1 sketched ones under 0.5 mm3 (None = not measured); 87 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| Mouth_R@PivotHole_Mouth | 0.3 | 0.4 | -0.15 | 0 | True | - | yes |

**SliderBody_OutPlateV2: 17 features, 9 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Cut-Extrude3 | 578.73 | Boss-Extrude1 | Sketch1_NutStop_also_MidPlate2_MidPlateV2 | cut through the full height of this boss, on its outline | yes |
| Boss-Extrude2 | 611.20 | Boss-Extrude1 | Sketch1_NutStop_also_MidPlate2_MidPlateV2 | boss between the same two heights as this one: one outline | yes |
| Fillet3 | 11.50 | Cut-Extrude3 | Sketch1_NutStop_also_MidPlate2_MidPlateV2 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Chamfer1 | 24.89 | Cut-Extrude3 | Sketch1_NutStop_also_MidPlate2_MidPlateV2 | fillet or chamfer on an edge of a patch: goes with it | yes |
| Fillet6 | 1.52 | Boss-Extrude2 | Sketch1_NutStop_also_MidPlate2_MidPlateV2 | fillet or chamfer on an edge of a patch: goes with it | yes |
| SliderBody_SlotMaster | 0.00 | ? | ? | changes only 0.000 mm3 | look |
| Boss-FrontOutline | 909.58 | Boss-Extrude1 | Sketch1_NutStop_also_MidPlate2_MidPlateV2 | boss between the same two heights as this one: one outline | yes |
| Cut-RearStopRelief | 3.72 | Boss-Extrude1 | Sketch1_NutStop_also_MidPlate2_MidPlateV2 | cut through the full height of this boss, on its outline | yes |
| Fillet7 | 1.20 | Boss-FrontOutline | Sketch1_NutStop_also_MidPlate2_MidPlateV2 | fillet or chamfer on an edge of a patch: goes with it | yes |

## Components/PlateArm.SLDPRT

**PlateArm: editable NO, agent standard NO.** 1 of 2 sketches not editable; 1 more sketch(es) short of the agent standard: Sketch6

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 22 | 19 | 6 | 0 | 1 | 18 | no | no |
| Sketch6 | yes | 5 | 2 | 0 | 0 | 0 | 0 | yes | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 21 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| Hub_D@Sketch1 | 11.4 | 11.6 | 18.14 | 0 | True | Sketch3, Sketch7 | no |
| Mouth_R@HingeBore_Mouth | 0.3 | 0.4 | -0.16 | 0 | True | Sketch3, Sketch7 | no |

**PlateArm: 28 features, 4 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Boss-Extrude4 | 1105.26 | Boss-Extrude1 | Sketch1 | its sketch repeats 5 of its 8 segments from this feature's sketch | look |
| Fillet18 | 82.60 | Boss-Extrude4 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look |
| Fillet17 | 148.77 | Boss-Extrude4 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look |
| Chamfer7 | 119.53 | Fillet18 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look |

2 body comparisons failed in SolidWorks: read the rows as a minimum.

## Fasteners/3mm/3x33 Dowel.SLDPRT

**3x33 Dowel: editable yes, agent standard NO.** 1 more sketch(es) short of the agent standard: Sketch1

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 15 | 7 | 0 | 0 | 0 | 1 | yes | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 7 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| Head_R@Sketch1 | 3.0 | 3.2 | 11.55 | 0 | True | - | yes |
| Head_To_Clip@Sketch1 | 29.2 | 30.0 | 5.65 | 0 | True | - | yes |

**3x33 Dowel: 4 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## Fasteners/5mm/5x33 Dowel.SLDPRT

**5x33 Dowel: editable yes, agent standard NO.** 1 more sketch(es) short of the agent standard: Sketch1

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 15 | 7 | 0 | 0 | 0 | 1 | yes | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 7 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| Head_R@Sketch1 | 5.0 | 5.2 | 19.09 | 0 | True | - | yes |

**5x33 Dowel: 4 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## Fasteners/3mm/3x31.4 Dowel.SLDPRT

**3x31.4 Dowel: editable yes, agent standard NO.** 3 more sketch(es) short of the agent standard: Sketch1, Sketch2, ISO8734_Trim_Sketch; 4 feature(s) with a default name: Revolve1, Cut-Extrude1, Fillet1, Fillet2; 3 feature dimension(s) with a default name: D1@Cut-Extrude1, D1@Fillet1, D1@Fillet2

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 15 | 7 | 0 | 0 | 0 | 7 | yes | no |
| Sketch2 | yes | 17 | 4 | 0 | 0 | 0 | 4 | yes | no |
| ISO8734_Trim_Sketch | yes | 8 | 8 | 0 | 0 | 0 | 6 | yes | no |

5 features, 0 sketched ones under 0.5 mm3 (None = not measured); 19 sketch dimensions.

**3x31.4 Dowel: 5 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## Fasteners/Magnet 10x3x2 N52.SLDPRT

**Magnet 10x3x2 N52: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Magnet | yes | 5 | 2 | 0 | 0 | 0 | 0 | yes | yes |

1 features, 0 sketched ones under 0.5 mm3 (None = not measured); 2 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| Magnet_L@Sketch_Magnet | 10.0 | 10.5 | 3.0 | 0 | True | - | yes |

**Magnet 10x3x2 N52: 1 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## Components/SafetyBolt.SLDPRT

**SafetyBolt: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_TurnSlots | yes | 8 | 6 | 0 | 0 | 0 | 0 | yes | yes |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 6 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| Slot_W_H@Sketch_TurnSlots | 0.8 | 0.9 | -0.3 | 0 | True | - | yes |

**SafetyBolt: 3 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## Components/PlateMidarmV2.SLDPRT

**PlateMidarmV2: editable NO, agent standard NO.** 1 of 2 sketches not editable; 1 more sketch(es) short of the agent standard: Sketch10

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch10 | yes | 4 | 4 | 0 | 0 | 0 | 2 | yes | no |
| TriggerPocketSketch | yes | 14 | 12 | 1 | 0 | 1 | 6 | no | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 16 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| NotchTip_R@TriggerPocketSketch | 5.5 | 5.6 | -3.6 | 0 | True | Sketch3, Sketch11 | no |
| ScallopFoot_R@ScallopFoot | 1.0 | 0.9 | -0.4 | 0 | True | Sketch3, Sketch11 | no |

**PlateMidarmV2: 16 features, 2 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Boss-Extrude3 | 259.10 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes |
| Cut-Extrude8 | 457.99 | Boss-Extrude3 | Sketch1 | its sketch repeats 4 of its 7 segments from this feature's sketch | look |

1 body comparisons failed in SolidWorks: read the rows as a minimum.

## Components/TriggerLeft.SLDPRT

**TriggerLeft: editable NO, agent standard NO.** 2 of 2 sketches not editable

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 59 | 80 | 46 | 5 | 16 | 71 | no | no |
| Sketch5 | yes | 5 | 9 | 5 | 0 | 0 | 8 | no | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 89 sketch dimensions.

| Dimension | Old | Tried | Volume change mm3 | Errors | Came back | Not fully defined, before this task too | OK |
|---|---|---|---|---|---|---|---|
| Tip_R@Sketch1 | 2.0 | 1.9 | -2.4 | 0 | True | - | yes |
| Tip_X@Sketch1 | 0.35 | 0.45 | -2.66 | 0 | True | - | yes |
| LowerScrew_dX@Sketch5 | 0.8 | 0.9 | 0.0 | 0 | True | - | yes |

**TriggerLeft: 11 features, 1 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Block recess | 21.49 | Boss-Extrude1 | Sketch1 | its sketch repeats 7 of its 11 segments from this feature's sketch | look |
