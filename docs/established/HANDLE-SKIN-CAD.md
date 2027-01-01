# HANDLE-SKIN-CAD: established (audit round 1 passed, 2027-01-01)

- The handle's clean skin is in the CAD since 2027-01-01: woods within 0.044 mm, metal strip within 0.035 mm of the approved solids (simulated geometry)
- Bow piece: bevel up to 0.15 mm and foot round up to 0.45 mm (0.53 from the target's side) off the target solid, same named sizes (simulated geometry)
- Half_W@Boss_Plate of HandleBowPiece works down to 9.15, fails at 9.1 (Fillet_LowFoot)

## Superseded: do not use any more

- HandleStock's loft Cut_RearFlow and the woods' loft Cut_Flow are gone, replaced by Skin_Tool and Cut_Skin
- docs/handles/skin/CAD.md: Cove_Step is Cut_StepRear in the CAD
