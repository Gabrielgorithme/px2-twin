# Every part, features before and after (CAD-SKETCH-SWEEP, 2026-12-24)

Read from the CAD. Patch rows and feature counts: `patch_audit` of SKETCH-SWEEP-DRAFT (`../SKETCH-SWEEP-DRAFT/tables.md`, the row by row list); sketch dates and
definition: `../sketch_method/scan_2026-12-23.json`. "his" = every sketch older than 2026-11-29 and not changed since. "Defined" counts the sketches not fully
defined; inherited sketches of SliderBody_SlotMaster always read as such in the parts that use them. A patch row is a suspect, not proof.

194 parts: 6 redone, 23 with rows left for a reason, 65 with no patch found, 1 for CAM-FLOW-CAD, 23 old test parts, 76 bought.

| Part | Sketches made by | All defined | Features before | Features after | Patch rows before | Result and reason |
|---|---|---|---|---|---|---|
| Components/25mm Limb Preload | 1 new, 2 changed since 11-29 | yes | 3 | 3 | 0 | no patch found |
| Components/25mm Limb | 1 new, 2 changed since 11-29 | yes | 3 | 3 | 0 | no patch found |
| Components/ArmSpacer | 1 new, 11 changed since 11-29 | no: 8 | 5 | 5 | 0 | no patch found |
| Components/BackerBar7075 | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/BackerFlatHSS2x4 | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/BoltFletch | 4 new, 0 changed since 11-29 | yes | 4 | 4 | 0 | no patch found |
| Components/BoltGuide | 4 new, 1 changed since 11-29 | yes | 7 | 7 | 0 | no patch found |
| Components/BoltHoldArm | 2 new, 0 changed since 11-29 | yes | 3 | 3 | 0 | no patch found |
| Components/BoltHoldBracket | 5 new, 0 changed since 11-29 | yes | 7 | 7 | 0 | no patch found |
| Components/BoltHoldSpring | 3 new, 0 changed since 11-29 | no: 2 | 4 | 4 | 1 | left: the row is the spring's own coils, not a patch |
| Components/BoltSpring | his | no: 2 | 8 | 8 | 0 | no patch found |
| Components/Bolt_B250 | 4 new, 0 changed since 11-29 | yes | 4 | 4 | 1 | left: nock groove across the rod, another direction; bought bolt |
| Components/BottomCylLimbRetainer | 0 new, 3 changed since 11-29 | no: 3 | 2 | 2 | 0 | no patch found |
| Components/CableKnob | his | yes | 3 | 3 | 0 | no patch found |
| Components/CylLimbRetainerStock | 0 new, 2 changed since 11-29 | yes | 7 | 7 | 1 | left: his own June cut; not in the PX2 assembly |
| Components/DetentWire | 3 new, 0 changed since 11-29 | yes | 3 | 3 | 2 | left: the rows are the wire's bends; not in the PX2 assembly |
| Components/EccentricBush | 3 new, 0 changed since 11-29 | yes | 3 | 3 | 0 | no patch found |
| Components/ExtLimbClamp | his | yes | 6 | 6 | 0 | no patch found |
| Components/FrontLimbHolder | 0 new, 1 changed since 11-29 | yes | 6 | 6 | 1 | left: his own June cut |
| Components/FrontLock | 10 new, 0 changed since 11-29 | no: 10 | 3 | 3 | 1 | left: the row is the inherited sketch set (0 mm³), not a patch |
| Components/FrontSpacer | 11 new, 0 changed since 11-29 | no: 10 | 4 | 4 | 1 | left: the row is the inherited sketch set (0 mm³), not a patch |
| Components/HandleLeft | 4 new, 15 changed since 11-29 | no: 16 | 9 | 9 | 1 | left: his own June cut (10.9 mm³) |
| Components/HandleMiddle | 0 new, 15 changed since 11-29 | no: 15 | 12 | 12 | 0 | no patch found |
| Components/HandleRight | 3 new, 15 changed since 11-29 | no: 15 | 13 | 13 | 0 | no patch found |
| Components/HandleStock | his | no: 2 | 23 | 23 | 0 | no patch found |
| Components/HandleSwivel | 0 new, 15 changed since 11-29 | no: 15 | 8 | 8 | 0 | no patch found |
| Components/IgliCoating | 16 new, 1 changed since 11-29 | no: 12 | 11 | 11 | 7 | left: outline, slots and block cut come from the shared SliderBody_SlotMaster; the fillets sit on those edges |
| Components/LeftCam | 28 new, 5 changed since 11-29 | yes | 57 | 57 | 39 | not this task: CAM-FLOW-CAD |
| Components/LimbClamp | 2 new, 2 changed since 11-29 | yes | 11 | 11 | 1 | left: EndWall is on in one configuration and off in the other (Lower), so one sketch cannot carry it (CAD-B) |
| Components/LimbClampSpacer | 0 new, 1 changed since 11-29 | yes | 3 | 3 | 0 | no patch found |
| Components/LimbCushion | 0 new, 1 changed since 11-29 | yes | 3 | 3 | 0 | no patch found |
| Components/MirrorExtLimbClamp | no sketch | - | 1 | 1 | 0 | no patch found |
| Components/MirrorLeftCam | no sketch | - | 1 | 1 | 0 | no patch found |
| Components/MirrorLimbClamp | no sketch | - | 1 | 1 | 0 | no patch found |
| Components/MirrorLimbClampSpacer | no sketch | - | 1 | 1 | 0 | no patch found |
| Components/MirrorSliderBody_MidPlateV2 | no sketch | - | 1 | 1 | 0 | no patch found |
| Components/MirrorSliderBody_OutPlateV2 | no sketch | - | 1 | 1 | 0 | DONE. Rebuilt and saved so it follows the outer plate |
| Components/NutStopSleeve | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/NutV2 | 0 new, 2 changed since 11-29 | yes | 3 | 3 | 0 | no patch found |
| Components/PlateArm | 1 new, 2 changed since 11-29 | no: 2 | 24 | 24 | 5 | left: his own May features |
| Components/PlateArm_ M | 0 new, 2 changed since 11-29 | yes | 6 | 6 | 0 | no patch found |
| Components/PlateMidarmV2 | 1 new, 3 changed since 11-29 | no: 2 | 14 | 14 | 2 | left: his own May boss and August cut |
| Components/PlateMidarmV2_M | his | yes | 5 | 5 | 0 | no patch found |
| Components/PlateSliderV3 | 4 new, 2 changed since 11-29 | yes | 18 | 18 | 7 | left: head and tooth are layers at different heights, their fillets are real; Cut-Extrude3 is his own (May) |
| Components/PlateSliderV3_M | 5 new, 4 changed since 11-29 | no: 6 | 7 | 7 | 0 | no patch found |
| Components/RearLimbHolder | 0 new, 1 changed since 11-29 | yes | 12 | 12 | 0 | no patch found |
| Components/RiserClamp | his | no: 2 | 11 | 11 | 0 | no patch found |
| Components/RiserLeft | 0 new, 15 changed since 11-29 | no: 15 | 2 | 2 | 1 | left: the row is a bounding box, no metal |
| Components/RiserRight | 0 new, 15 changed since 11-29 | no: 15 | 4 | 4 | 1 | left: the row is a bounding box, no metal |
| Components/RiserStock | his | no: 2 | 37 | 37 | 5 | left: his own June features; not in the PX2 assembly itself |
| Components/SafetyBolt | 1 new, 0 changed since 11-29 | yes | 2 | 2 | 0 | no patch found |
| Components/SafetyDetentWire | 2 new, 0 changed since 11-29 | yes | 2 | 2 | 0 | no patch found |
| Components/SafetyStopBolt | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/Sear | 12 new, 1 changed since 11-29 | yes | 31 | 17 | 8 | DONE. Lug, foot and corner rounds now in `Sketch1`. Left: split, pivot bosses and cheek group, because the two cheeks differ |
| Components/SearNeedle | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/SearRoller | 1 new, 0 changed since 11-29 | yes | 2 | 2 | 0 | no patch found |
| Components/SearRollerAxle | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/SearSpring | 3 new, 0 changed since 11-29 | yes | 3 | 3 | 0 | no patch found |
| Components/SearSpringSpacerA | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/SearSpringSpacerB | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/SearStopSleeve | 2 new, 0 changed since 11-29 | yes | 3 | 3 | 1 | left: marking notch, a separate operation |
| Components/SliderBody_MidPlate2 | 2 new, 5 changed since 11-29 | yes | 15 | 12 | 6 | DONE. Bump in `Sketch1`, rounds in `Sketch7`. Left: his own May cut, boss and fillets |
| Components/SliderBody_MidPlateV2 | 18 new, 6 changed since 11-29 | no: 14 | 24 | 24 | 8 | left: tried 4 times on copies, the walls are offset relations and later cuts break (+4516 mm³) |
| Components/SliderBody_OutPlateV2 | 18 new, 6 changed since 11-29 | no: 11 | 20 | 16 | 8 | DONE. Bump in `Sketch1`, rounds in `Sketch4`. Left: his own June bosses, cut and fillets; front outline and rear relief come from the shared SliderBody_SlotMaster |
| Components/SliderBody_SlotMaster | 8 new, 0 changed since 11-29 | yes | 0 | 0 | 0 | no patch found |
| Components/SliderSpacer | 4 new, 4 changed since 11-29 | no: 6 | 4 | 4 | 0 | no patch found |
| Components/StopBlock98A | 2 new, 0 changed since 11-29 | yes | 2 | 2 | 0 | no patch found |
| Components/StopDowel3x24 | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/StopPin2x24 | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/Strings/LoadCableM_ext | 4 new, 0 changed since 11-29 | yes | 4 | 4 | 0 | no patch found |
| Components/Strings/LoadCableP_ext | 4 new, 0 changed since 11-29 | yes | 4 | 4 | 0 | no patch found (some comparisons failed) |
| Components/Strings/LoadPrimaryString_ext | 7 new, 0 changed since 11-29 | yes | 7 | 7 | 0 | no patch found |
| Components/Strings/PreloadCableM_ext | 4 new, 0 changed since 11-29 | yes | 4 | 4 | 0 | no patch found |
| Components/Strings/PreloadCableP_ext | 4 new, 0 changed since 11-29 | yes | 4 | 4 | 0 | no patch found |
| Components/Strings/PreloadPrimaryString_ext | 7 new, 0 changed since 11-29 | yes | 7 | 7 | 0 | no patch found |
| Components/Tensioner | 0 new, 6 changed since 11-29 | yes | 22 | 22 | 4 | left: his own June bosses; Fillet25 is his own floor-to-wall fillet and Fillet_RearCornerEdge rounds an edge of it, a sketch cannot draw either |
| Components/TopCylLimbRetainer | 0 new, 3 changed since 11-29 | no: 3 | 3 | 3 | 0 | no patch found |
| Components/TopHandle | his | yes | 10 | 10 | 5 | left: his own June features |
| Components/TriggerBlockDowel | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/TriggerLeft | 6 new, 3 changed since 11-29 | yes | 12 | 11 | 1 | DONE. Stop-pin slot in `Sketch1`. Left: Block recess, a pocket at its own depth |
| Components/TriggerPivotPin | 1 new, 0 changed since 11-29 | yes | 2 | 2 | 0 | no patch found |
| Components/TriggerPlunger | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/TriggerReleaseBlock | 2 new, 0 changed since 11-29 | yes | 2 | 2 | 0 | no patch found |
| Components/TriggerRight | 6 new, 3 changed since 11-29 | no: 9 | 6 | 6 | 2 | DONE with TriggerLeft, which it is derived from. Left: his own two cuts at different depths |
| Components/TriggerSpring | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | no patch found |
| Components/TriggerSpringSupport | his | yes | 4 | 4 | 2 | left: his own May cuts; not in the PX2 assembly |
| Bearings/2x1 Oblong Slider Trimmed | 0 new, 2 changed since 11-29 | yes | 4 | 4 | 1 | left: his own August cut |
| Bearings/2x1 Oblong Slider | 0 new, 1 changed since 11-29 | yes | 2 | 2 | 0 | no patch found |
| Bearings/2x2 Oblong Slider | 2 new, 1 changed since 11-29 | yes | 4 | 4 | 2 | left: tried in CUSHION-ONE-OP, the flange in `Sketch1` broke four mates of A. Slider, and one end is off in RearPin_D5 |
| Bearings/4.3x0 Oblong Slider | 0 new, 1 changed since 11-29 | yes | 2 | 2 | 0 | no patch found |
| Bearings/6X25 | his | yes | 2 | 2 | 0 | no patch found |
| Bearings/HK0608 Washer | his | yes | 1 | 1 | 0 | no patch found |
| Bearings/HK0608 | his | yes | 1 | 1 | 0 | no patch found |
| Bearings/Mirror2x1 Oblong Slider Trimmed | no sketch | - | 1 | 1 | 0 | no patch found |
| Bearings/Mirror6X25 | no sketch | - | 1 | 1 | 0 | no patch found |
| SDSliderTest/15mm POM Bushing | his | yes | 1 | 1 | 0 | his old test part |
| SDSliderTest/2mmpin | his | yes | 1 | 1 | 0 | his old test part |
| SDSliderTest/CylLimbRetainer | his | yes | 4 | 4 | 1 | his old test part, its rows stay |
| SDSliderTest/FrontStop | his | yes | 1 | 1 | 0 | his old test part |
| SDSliderTest/Handle | his | yes | 23 | 23 | 2 | his old test part, its rows stay |
| SDSliderTest/Mirror25mm Limb | no sketch | - | 1 | 1 | 0 | his old test part |
| SDSliderTest/MirrorBottomCylLimbRetainer | no sketch | - | 1 | 1 | 0 | his old test part |
| SDSliderTest/MirrorFrontSpacer | no sketch | - | 1 | 1 | 0 | his old test part |
| SDSliderTest/MirrorHandle | no sketch | - | 1 | 1 | 0 | his old test part |
| SDSliderTest/MirrorLimbClamp1 | no sketch | - | 1 | 1 | 0 | his old test part |
| SDSliderTest/MirrorPlateArm | no sketch | - | 1 | 1 | 0 | his old test part |
| SDSliderTest/MirrorPlateMidarmV2 | no sketch | - | 1 | 1 | 0 | his old test part |
| SDSliderTest/MirrorPlateSlider | no sketch | - | 1 | 1 | 0 | his old test part |
| SDSliderTest/MirrorRiser | his | yes | 6 | 6 | 4 | his old test part, its rows stay |
| SDSliderTest/MirrorSliderBody_OutPlate | his | yes | 2 | 2 | 0 | his old test part |
| SDSliderTest/MirrorTopCylLimbRetainer | no sketch | - | 1 | 1 | 0 | his old test part |
| SDSliderTest/POM Bushing | his | yes | 1 | 1 | 0 | his old test part |
| SDSliderTest/PlateSlider | his | yes | 6 | 6 | 1 | his old test part, its rows stay |
| SDSliderTest/PlateSliderV2 | his | no: 2 | 7 | 7 | 1 | his old test part, its rows stay |
| SDSliderTest/Riser | his | no: 9 | 2 | 2 | 1 | his old test part, its rows stay |
| SDSliderTest/SliderBody_Swingarm | his | no: 2 | 14 | 14 | 6 | his old test part, its rows stay |
| SDSliderTest/StringSection | his | yes | 1 | 1 | 0 | his old test part |
| SDSliderTest/Trigger_M | his | no: 1 | 14 | 14 | 0 | his old test part |
| Fasteners/3mm/10.15 | his | yes | 3 | 3 | 0 | bought, only listed |
| Fasteners/3mm/14.19 | his | yes | 3 | 3 | 0 | bought, only listed |
| Fasteners/3mm/16.21 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/3mm/18.23 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/3mm/20.25 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/3mm/25.30 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/3mm/3X11.9 | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/3mm/3x10 Dowel | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/3mm/3x10 | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/3mm/3x22 Dowel | his | yes | 4 | 4 | 0 | bought, only listed |
| Fasteners/3mm/3x27 Dowel | 1 new, 0 changed since 11-29 | yes | 5 | 5 | 0 | bought, only listed |
| Fasteners/3mm/3x33 Dowel | his | yes | 4 | 4 | 0 | bought, only listed |
| Fasteners/3mm/3x7.5 Dowel | 1 new, 0 changed since 11-29 | no: 1 | 1 | 1 | 0 | bought, only listed |
| Fasteners/5mm/5x33 Dowel | 0 new, 1 changed since 11-29 | yes | 4 | 4 | 0 | bought, only listed |
| Fasteners/M2.5/M2.5 Nut | his | yes | 5 | 5 | 2 | bought, only listed |
| Fasteners/M2.5/M2.5 Washer | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M2.5/M2.5x16 | 0 new, 1 changed since 11-29 | yes | 3 | 3 | 0 | bought, only listed |
| Fasteners/M2/2x10 Dowel | 2 new, 0 changed since 11-29 | yes | 3 | 3 | 0 | bought, only listed |
| Fasteners/M2/2x8 Dowel | 1 new, 0 changed since 11-29 | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M2/4mm Thick Spacer | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M2/DIN6799_EClip_2mm | 1 new, 0 changed since 11-29 | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M2/M2 Washer | 0 new, 1 changed since 11-29 | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M2/M2x10 | 0 new, 1 changed since 11-29 | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M2/M2x4 SetScrew | 2 new, 0 changed since 11-29 | yes | 3 | 3 | 0 | bought, only listed |
| Fasteners/M2/M2x4-2.5 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M2/M2x4 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M2/M2x6 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M2/M2x8 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3 2mm Thick Spacer | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M3/M3 4.5mm Thick Spacer | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M3/M3 4mm Thick Spacer | 0 new, 1 changed since 11-29 | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M3/M3 5mm Thick Spacer | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M3/M3 7mm Thick Spacer | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M3/M3 Nut | his | yes | 5 | 5 | 2 | bought, only listed |
| Fasteners/M3/M3 Washer | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M3/M3x10 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x16 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x18 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x20 Countersunk | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x20 | his | yes | 3 | 3 | 0 | bought, only listed |
| Fasteners/M3/M3x25 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x30-12.5 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x35-23 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x35 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x4 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x50-32 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x50-36 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x50-38 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x50 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x6 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x8 Countersunk | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/M3x8 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M3/MirrorM3x8 Countersunk | no sketch | - | 1 | 1 | 0 | bought, only listed |
| Fasteners/M4/M4 Nut | his | yes | 5 | 5 | 2 | bought, only listed |
| Fasteners/M4/M4 Washer | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M4/M4x10 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M4/M4x12 Countersunk | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M4/M4x12 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M4/M4x14 | 0 new, 1 changed since 11-29 | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M4/M4x18 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M4/M4x25 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M4/M4x30 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M4/M4x40 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M4/M4x8 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M4/MirrorM4 Nut | no sketch | - | 1 | 1 | 0 | bought, only listed |
| Fasteners/M4/MirrorM4 Washer | no sketch | - | 1 | 1 | 0 | bought, only listed |
| Fasteners/M4/MirrorM4x12 | no sketch | - | 1 | 1 | 0 | bought, only listed |
| Fasteners/M5/M5 4mm Thick Spacer | 0 new, 1 changed since 11-29 | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M5/M5 Nut | his | yes | 5 | 5 | 2 | bought, only listed |
| Fasteners/M5/M5x46 | his | yes | 3 | 3 | 0 | bought, only listed |
| Fasteners/M5/M5x50 | his | yes | 3 | 3 | 0 | bought, only listed |
| Fasteners/M6/M6 Nut | his | yes | 5 | 5 | 2 | bought, only listed |
| Fasteners/M6/M6 Washer | his | yes | 1 | 1 | 0 | bought, only listed |
| Fasteners/M6/M6x16 Countersunk | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M6/M6x16 | his | yes | 2 | 2 | 0 | bought, only listed |
| Fasteners/M6/M6x20 Countersunk | 0 new, 1 changed since 11-29 | yes | 2 | 2 | 0 | bought, only listed |

## His own sketches that are not fully defined (for him, nothing changed)

- BoltSpring: Sketch1, Sketch3
- HandleLeft: Sketch12-HandleStock<4>, Sketch12-HandleStock<5>
- HandleMiddle: Sketch2
- HandleRight: Sketch19
- HandleStock: Sketch16, Sketch3
- HandleSwivel: Sketch5
- PlateArm: Sketch3, Sketch7
- PlateMidarmV2: Sketch3, Sketch11
- RiserClamp: Sketch1, Sketch4
- RiserStock: Sketch2, Sketch4
- TriggerLeft `Sketch1` is fully defined, but 48 of its dimensions are odd and have no name.
