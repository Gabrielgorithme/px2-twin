# Limb root and tip grip in draw_force (STR-10)

Status: **draft, STR-10 session 1**. Numbers are `simulated` (E `assumed` 30 / 35 / 40 GPa) on preset
`frozen_2026_11_29`, snapshot `2026-11-29_baseline`. Root geometry is nominal CAD geometry, CAD-09 values
(CAD-09 in rework, quoted as "geometry read from the CAD"). The rear-holder blend comes from export 2026-11-30_v1.
Nothing here is measured or validated.

Reproduce:
```
python -m px2_twin.sims.string_opt.root_study --out docs/strings/root_model_results.json --workers 4
python -m px2_twin.sims.string_opt.root_tables docs/strings/root_model_results.json
```

## 1. What changed in draw_force

- `SIM.run(design, cad, upstream)` is unchanged. The default is still the rigid clamp at B(−286.43, 72.74),
  182 mm free and 50 mm rigid, axle offset (40, 7.76). A JSON dump of the whole output, taken before any
  change, is byte-identical after the change (`frozen_2026_11_29` and `cad_baseline`). Test:
  `test_root.py::test_default_is_unchanged`.
- `SIM.run_with(design, cad, root=RootOption(...), tip=TipGrip(...))` returns `(out, checks, probes, extras)`.
  `extras` holds the root diagnostics for the brace, every point, every over-travel point and every probe.
  Code: `px2_twin/sims/draw_force/root.py`. The options are parameters only; no DesignSpec field or preset is
  added. Request `CORE-1796112189` asks for one.

### Two-support root
- **Beam.** The limb runs from its butt (s −58) through the holder to a junction at s 22. That segment is a
  linear Euler–Bernoulli beam-column: Hermite elements, h 0.2 mm in the contact zones and 1.0 mm elsewhere.
  It carries the free limb's axial force over its whole length (geometric stiffness). The axial reaction is
  assumed at the butt.
- **Free limb.** From s 22 to the tip it is the existing large-deflection elastica. It starts from the
  junction's displaced and rotated pose, and the junction moves back by ∫½w′² ds from the butt. The whole
  mechanism (limb, cams, strings) is solved at every draw position as before. Nothing is back-solved from a
  single pose.
- **Supports.** All are one-sided and frictionless.

  | Support | Face | Geometry | Source |
  |---|---|---|---|
  | RearLimbHolder | tension (+n) | flat at n +2.500 over s −56.30…−43.00, R 1.7 at the rear end, then the blend that lifts off (quartic fit through 23 mesh points, z 4.3 slice) | CAD-09 `rear_holder_flat`; blend from the export mesh |
  | CylLimbRetainer | compression (−n) | crown R 100.0 with apex at s 15.3429, n −2.150; end blends R 1.0 out to s 9.7733 and 20.9126 | CAD-09 `retainer.crown` |
  | LimbCushion (TPU) | tension | flat at n +2.000 over s 8.4345…15.4345 with R 5 fillets; Winkler foundation, E_TPU × width ÷ 7.5 mm. **Off in the base case** | CAD-09 `cushion` |
  | M3x6 head | tension | rigid stop at n +3.000 over s 9.18…14.68. Off in the base case; the gap to it is always reported | CAD-09 `screw` |

- **How contact is solved.** Each rigid support is a point contact at the minimum of the continuous gap
  between the limb face and the part, so the contact walks along the part as the load rises. The face is the
  mid-plane offset by (t/2)√(1+w′²) along n, Newton-linearised. That puts the force on the line of the
  section whose face touches, and gives the force its moment.
- **Moments** are taken by statics: end loads plus contact forces.
- **Squeeze as preload** (Gabriel 2026-12-01). The 0.35 mm crown overlap is geometric. The straight limb has
  to rise 0.35 mm at the crown apex while seating on the rear holder, so the no-load pose is tilted. The
  0.50 mm on the TPU acts only when the cushion has a stiffness (table 5).
- **The CAD limb as drawn is not used as the deformed shape.** It is drawn curved from s = 0 (R 260.6958)
  and passes 0.47 to 1.01 mm through the crown. Here, as in the rigid model, the limb is straight and
  unstressed when unloaded.

### Tip grip
`TipGrip()`: 212 mm free, 20 mm rigid, axle offset (10, 7.76). This is the LimbClamp grip read by CAD-09
(`limb_tip_clamp`) and by audit BAL-01.1 script A. Reproduced here: all four clamp parts span 30.00–50.00 mm of
the 50 mm tip straight, and the M4 screws span 30.5–37.5 and 42.5–49.5.

## 2. Results

(tables 1–9 pasted from `root_tables` below)
