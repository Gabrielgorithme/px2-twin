# Sketch quality, edit tests, patch audit (29 December)

Read with `tables.py` on the rehearsal copy, which went through the same scripts and has the same volumes as his files.

## CylLimbRetainerStock.SLDPRT

**CylLimbRetainerStock: editable yes, agent standard NO.** 2 more sketch(es) short of the agent standard: Sketch2, Sketch4

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch2 | yes | 6 | 5 | 0 | 0 | 0 | 3 | yes | no |
| Sketch4 | yes | 13 | 9 | 0 | 1 | 0 | 6 | yes | no |
| Sketch_PinHoles | yes | 3 | 3 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_FlatEdge | yes | 4 | 4 | 0 | 0 | 1 | 0 | yes | yes |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 21 sketch dimensions.

- edit test `Pin_Apart@Sketch_PinHoles` 15.0 -> 15.5: errors 0, volume +0.0 mm3, came back yes, tool's verdict not ok
- edit test `Post_R@Sketch2` 4.85 -> 4.95: errors 0, volume +46.36 mm3, came back yes, tool's verdict ok
- edit test `Back_N@Sketch4` 3.0 -> 3.1: errors 0, volume +46.59 mm3, came back yes, tool's verdict ok
- edit test `Flat_N@Sketch_FlatEdge` 9.5 -> 9.6: errors 0, volume +6.34 mm3, came back yes, tool's verdict ok

Patch audit:

**CylLimbRetainerStock: 9 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

1 body comparisons failed in SolidWorks: read the rows as a minimum.

## BottomCylLimbRetainer.SLDPRT

**BottomCylLimbRetainer: editable yes, agent standard NO.** 1 more sketch(es) short of the agent standard: Sketch3

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch3 | yes | 1 | 1 | 0 | 0 | 0 | 1 | yes | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 1 sketch dimensions.


Patch audit:

**BottomCylLimbRetainer: 2 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## RiserStock.SLDPRT

**RiserStock: editable yes, agent standard NO.** 1 more sketch(es) short of the agent standard: Sketch5

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_PocketFlat | yes | 10 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch5 | yes | 2 | 1 | 0 | 0 | 0 | 0 | yes | no |
| Sketch_PostPins | yes | 6 | 5 | 0 | 0 | 0 | 0 | yes | yes |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 12 sketch dimensions.

- edit test `Pin_S@Sketch_PostPins` 7.5 -> 7.6: errors 0, volume +0.0 mm3, came back yes, tool's verdict not ok (under-defined: Sketch2, Sketch4)
- edit test `Flat_N@Sketch_PocketFlat` 9.65 -> 9.7: errors 0, volume -6.55 mm3, came back yes, tool's verdict not ok (under-defined: Sketch2, Sketch4)
- edit test `PostScrew_D@Sketch5` 6.0 -> 6.1: errors 0, volume -4.75 mm3, came back yes, tool's verdict not ok (under-defined: Sketch2, Sketch4)

Patch audit:

**RiserStock: 41 features, 6 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Bounding Box | 0.00 | ? | ? | changes only 0.000 mm3 | look |
| Cut-Extrude5 | 51.32 | Cut-Extrude4 | Sketch9 | its sketch repeats 2 of its 2 segments from this feature's sketch | look |
| Cut-Extrude6 | 154.32 | Boss-Extrude10 | Sketch10 | cut trimming what this small boss added (55 % of it) | yes |
| Cut-Extrude14 | 85.32 | Boss-Extrude1 | Sketch1 | cut through the full height of this boss, on its outline | yes |
| Cut-PostPins | 196.35 | Boss-Extrude6 | Sketch5 | cut trimming what this small boss added (100 % of it) | yes |
| Chamfer_PostPins | 2.94 | Cut-PostPins | Sketch5 | fillet or chamfer on an edge of a patch: goes with it | yes |

1 body comparisons failed in SolidWorks: read the rows as a minimum.

## FrontLimbHolder.SLDPRT

- edit test `Plate_T@Boss-Extrude1` 6.0 -> 6.2: errors 0, volume +155.52 mm3, came back yes, tool's verdict ok

Patch audit:

**FrontLimbHolder: 7 features, 1 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Cut-Extrude2 | 118.82 | Cut-Extrude1 | Sketch2 | its sketch repeats 6 of its 6 segments from this feature's sketch | look |

## LimbCushion.SLDPRT

**LimbCushion: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Stud | yes | 7 | 6 | 0 | 0 | 0 | 0 | yes | yes |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 6 sketch dimensions.

- edit test `Neck_L@Sketch_Stud` 2.8 -> 2.9: errors 0, volume +0.71 mm3, came back yes, tool's verdict ok

Patch audit:

**LimbCushion: 5 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## BoltHoldBracket.SLDPRT

**BoltHoldBracket: editable NO, agent standard NO.** 1 of 6 sketches not editable; 3 more sketch(es) short of the agent standard: Sketch_Base, Sketch_EarBend, Sketch_EarUpper

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Base | yes | 10 | 8 | 0 | 0 | 0 | 2 | yes | no |
| Sketch_EarBend | yes | 6 | 7 | 0 | 0 | 1 | 6 | yes | no |
| Sketch_EarUpper | yes | 4 | 4 | 0 | 0 | 0 | 2 | yes | no |
| Sketch_MountHoles | yes | 2 | 2 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_EarHoles | yes | 2 | 6 | 2 | 0 | 0 | 5 | no | no |
| Sketch_Csk | yes | 2 | 1 | 0 | 0 | 0 | 0 | yes | yes |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 28 sketch dimensions.

- edit test `MountFront_X@Sketch_MountHoles` 8.66 -> 8.8: errors 0, volume +0.0 mm3, came back yes, tool's verdict ok
- edit test `LowEar_Z@Sketch_EarBend` 9.0 -> 9.2: errors 0, volume +7.62 mm3, came back yes, tool's verdict ok
- edit test `Csk_D@Sketch_Csk` 6.4 -> 6.6: errors 0, volume -5.03 mm3, came back yes, tool's verdict ok

Patch audit:

**BoltHoldBracket: 9 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## Tensioner.SLDPRT

**Tensioner: editable yes, agent standard NO.** 1 more sketch(es) short of the agent standard: Sketch12

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch12 | yes | 2 | 3 | 0 | 1 | 0 | 0 | yes | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 3 sketch dimensions.

- edit test `BracketFront_X@Sketch12` 35.0 -> 35.2: errors 0, volume -0.0 mm3, came back yes, tool's verdict ok

Patch audit:

**Tensioner: 24 features, 5 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Boss-Extrude2 | 1461.79 | Boss-Extrude1 | Sketch1 | its sketch repeats 8 of its 8 segments from this feature's sketch | look |
| Boss-Extrude3 | 137.70 | Boss-Extrude1 | Sketch1 | its sketch repeats 3 of its 4 segments from this feature's sketch | look |
| Cut_CornerPass | 74.50 | Boss-Extrude2 | Sketch1 | cut trimming what this small boss added (63 % of it); other direction: a real operation? | look |
| Chamfer1 | 280.82 | Boss-Extrude2 | Sketch1 | fillet or chamfer on an edge of a patch: goes with it | look |
| Cut_WideEdgeUnder | 109.05 | Cut_WideEdgeTop | Sketch_WideEdge | its sketch repeats 17 of its 17 segments from this feature's sketch | look |

## BoltHoldArm.SLDPRT

**BoltHoldArm: editable NO, agent standard NO.** 1 of 1 sketches not editable

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Profile | yes | 15 | 12 | 2 | 0 | 1 | 10 | no | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 12 sketch dimensions.

- edit test `Hinge_D@Sketch_Profile` 3.0 -> 3.1: errors 0, volume -1.44 mm3, came back yes, tool's verdict ok

Patch audit:

**BoltHoldArm: 2 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## SliderBody_SlotMaster.SLDPRT

**SliderBody_SlotMaster: editable NO, agent standard NO.** 1 of 1 sketches not editable

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| FrontBolts | yes | 2 | 6 | 1 | 0 | 0 | 6 | no | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 6 sketch dimensions.


Patch audit:

**SliderBody_SlotMaster: 0 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## PlateMidarmV2.SLDPRT

**PlateMidarmV2: editable NO, agent standard NO.** 1 of 2 sketches not editable; 1 more sketch(es) short of the agent standard: Sketch10

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 32 | 21 | 6 | 0 | 0 | 19 | no | no |
| Sketch10 | yes | 3 | 3 | 0 | 0 | 0 | 1 | yes | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 24 sketch dimensions.

- edit test `NeckBack_R@Sketch1` 25.5 -> 25.4: errors 0, volume -23.28 mm3, came back yes, tool's verdict not ok (under-defined: Sketch3, Sketch11)
- edit test `NeckEdge_R@NeckEdgeBreak` 0.25 -> 0.3: errors 0, volume -0.13 mm3, came back yes, tool's verdict not ok (under-defined: Sketch3, Sketch11)

Patch audit:

**PlateMidarmV2: 17 features, 2 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Boss-Extrude3 | 259.10 | Boss-Extrude1 | Sketch1 | boss between the same two heights as this one: one outline | yes |
| Cut-Extrude8 | 456.45 | Boss-Extrude3 | Sketch1 | its sketch repeats 4 of its 7 segments from this feature's sketch | look |

1 body comparisons failed in SolidWorks: read the rows as a minimum.

## PlateMidarmV2_M.SLDPRT

**PlateMidarmV2_M: editable yes, agent standard NO.** 2 more sketch(es) short of the agent standard: Sketch1, Sketch2

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch1 | yes | 1 | 1 | 0 | 0 | 0 | 1 | yes | no |
| Sketch2 | yes | 1 | 1 | 0 | 0 | 0 | 1 | yes | no |

0 features, None sketched ones under 0.5 mm3 (None = not measured); 2 sketch dimensions.


Patch audit:

**PlateMidarmV2_M: 5 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## 5x13.5 Dowel.SLDPRT

**5x13.5 Dowel: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Pin | yes | 1 | 1 | 0 | 0 | 0 | 0 | yes | yes |

2 features, 0 sketched ones under 0.5 mm3 (None = not measured); 1 sketch dimensions.

- edit test `End_R@EndRound` 0.4 -> 0.5: errors 0, volume -0.57 mm3, came back yes, tool's verdict ok

Patch audit:

**5x13.5 Dowel: 2 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
