# BOW-FIELDS: established (audit round 1 passed, 2026-12-29)

- Lever pivot, crank bore edge at the rear stop (644 N, limb E 40): 316 MPa, u 0.69 on 460, meshes 0.15 / 0.1 mm within 4.8 %, simulated; docs/fe/bow_fields/pivot.json
- Cam with Gabriel's dot, dry fire at cable 5050 N: 598 MPa elastic, u 1.30, cable groove's foot, two densities 602 / 598, simulated; docs/fe/bow_fields/fe.json
- Outer plate (SliderBody_OutPlateV2), latched at the rear stop, on the 12-29 CAD solid: 135.9 MPa, u 0.30 on 460, rear slot flank, converged +0.2 %, simulated; docs/fe/bow_fields/results.json

## Superseded: do not use any more

- Lever pivot bore edge 402 MPa, u 0.87 at one node (CAD-RESYNC-BOW) -> 316 MPa, u 0.69
- Outer plate latched picture 117.5 MPa with its rear flank masked (24b75513765727be) -> 135.9 MPa, nothing masked (41fc07aec8bffb47)
- Middle arms at the rear stop 125.7 / 126.5 MPa with a masked corner of 160 / 167 -> 114.1 / 113.5 MPa, nothing masked
