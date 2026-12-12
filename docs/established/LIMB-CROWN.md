# LIMB-CROWN: established (audit round 1 passed, 2026-12-11)

- Rocker retainer crown (R10/R140/R15/R0.6, junctions 2.0/3.7/5.94 deg, apex n -2.150): limb compression face under the crown -0.750 % at full draw (-0.752 % on mesh x2), -0.777 % at the rear stop (WARN); simulated, assumed material; docs/handoffs/LIMB-CROWN.md, docs/fe/limb_crown/summary.json
- Interlaminar shear under the rocker crown contact at most 11.6 MPa (brace, on the R10 nose), 10.2 MPa at full draw, against the 15 MPa limit; simulated; docs/fe/limb_crown/summary.json
- The TPU cushion overlaps the limb by 0.85 mm at rest in the CAD (0.86-1.10 mm under load), not 0.50 mm; preloaded, it carries about 141 N per limb at full draw and moves the limb's crown-side strain by +0.005 points on the rocker; CAD read (LIMB-ROOT 12-11) plus simulated, TPU E 30 MPa assumed; docs/handoffs/LIMB-CROWN.md section 4

## Superseded: do not use any more

- LIMB-ROOT: crown-side limb strain -0.99 % full draw / -1.02 % rear stop, 72 MPa, shear 21-24 MPa on the R40 + Fillet2 crown -> -0.750 % / -0.777 %, 18 MPa, 10 MPa on the drawn rocker crown
- CylLimbRetainerStock crown R 40 (D1@Sketch4) with Fillet2 5.0/1.0 -> the rocker R10/R140/R15/R0.6 (data/cad_snapshots/2026-12-11_LIMB-CROWN_retainer_crown.json)
