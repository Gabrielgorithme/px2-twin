# LIMB-ROOT: established (audit round 2 passed, 2026-12-11)

- Limb compression-face fibre strain under the CAD crown contact: -0.99 % full draw, -1.02 % rear stop (simulated, nominal assumed material; third mesh and orthotropic Hertz agree within 0.3 %), over 0.77 % if the rule applies (docs/fe/limb_root/results.json contact_strain, docs/handoffs/LIMB-ROOT.md 5d)
- Contact surface term on the GFRP limb: d eps = -(sqrt(E1/E2) - nu12) p / E1 = -0.0048 %/MPa at nominal material, about -0.31 points under the CAD crown at full draw (simulated plus analytic; docs/fe/limb_root/contact_strain.py)

## Superseded: do not use any more

- LIMB-ROOT round 1 'compression face 0.72 / 0.75 %, under 0.77 %, contact-edge singularity masked' -> real contact strain -0.99 / -1.02 %, unmasked, flagged against 0.77 %
