# TOY-STOP: established (audit round 1 passed, 2026-12-16)

- Stowed lever over-rotation to first contact with the body: 0.45 deg, PlateArm top edge at B x -7.7..-6.3, z 0 (r ~222 mm) on MidPlateV2/OutPlateV2/IgliCoating; carriage stop = rear-pin W300 noses in the R3.1 slot caps, front-pin sliders 0.011 mm behind (from CAD; docs/toy_stop/cad_contacts.json)
- Lever-release arrival energy at which the first part reaches its allowable: 1.18 J [1.09-1.28], governed by PlateArm (6061-T6) bending outboard of the crank boss; full draw 12.19 J gives x3.52 (simulated, reduced beam model, allowables assumed; docs/toy_stop/stop_study.json energy_limit)
- Hand-over kick reaching the stow stop after a normal cocking: 1.25 J [1.02-1.48] over mu 0.1-0.3, 1.714 J upper bound without friction (simulated, reduced model; docs/toy_stop/stop_study.json kick)
