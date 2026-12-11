# CAD-GAB3: established (audit round 1 passed, 2026-12-11)

- Handle crank relief (CrankRelief140_A/B, 1.8 mm band R2.0155-R3.8155 along PlateArm at 140 deg) leaves 0.3 mm handle clearance at the rear stop and 0 clashes in six poses (simulated, meshes); docs/cad/CAD-GAB3.md 3.4
- 3x27 crank dowel in CAD is a plain ISO 8734 D3x27 pin, 190.852 mm3, flush with both PlateArm faces (y -13.5..+13.5) (CAD read); data/cad_snapshots/2026-12-11_CAD-GAB3_handles_dowel.json
- PlateMidarmV2 rear-zone stow gap to MidPlateV2 is 0.266 mm, set by Fillet10's R0.6 round at the z=0 floor, not Sketch15 (simulated, mesh point-to-triangle); docs/cad/CAD-GAB3.md 3.5

## Superseded: do not use any more

- Session 3's D11 hypothesis (Sketch15 Line122 alone causes the 0.6 mm rear-zone step and its restore gives back the 0.865 mm gap) -> gap stays 0.266 mm after the Sketch15 restore; the cause is Fillet10 (docs/handoffs/CAD-GAB3.md D11 revised)
- Session 3 handle min wall 2.98 mm -> >= 2.76 mm on HandleLeft with the D1.5 dog-bone (conservative)
