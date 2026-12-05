# CAR-W: established (audit round 2 passed, 2026-12-05)

- Head-spacer-head joint: M2.5x16 ISO 4762 12.9 at C (6.00, 24.00), d4.8x2.6 counterbore in PlateSliderV3_M, 0.57 N m oiled, preload 1123-1490 N (design; friction assumed) - docs/cad/CAR-W_design.md 2a, docs/carriage/CAR-W/spacer_joint_metrics.json
- No-gap preload of the head-SliderSpacer face with the real spacer outline: 1094 N at E40, 1606 N at 600 N for the screw at x_C 6.0 (hand, loads simulated) - spacer_joint_metrics.json
- No proud screw head fits on the PlateSlider outer face: stow swing passes 0.06 mm from IgliCoating, OutPlateV2 at |y| 10.5 (CAD mesh sweep) - spacer_joint_metrics.json options_fit

## Superseded: do not use any more

- CAR-W first pass D5: M3x20 12.9 at 1.3 N m, hole (5.636, 24.0), '1.20 mm ligament' -> M2.5 counterbored joint at (6.00, 24.00); countersink wall was -0.20
- CAR-W first pass C4 no-gap preload 1186 / 1741 N (7.1 mm rectangle) -> 1498 / 2200 N for the old M3 position and 1094 / 1606 N for the new one, with the real spacer outline
