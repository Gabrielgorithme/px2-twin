# BAR-TOP-LOAD: established (audit round 1 passed, 2027-01-02)

- Cable bar with the longer hidden flare (R10 over 3.5 mm): docs/tens_topo/result/Tensioner_flare.step, 18 333 mm3, differs from Tensioner_final.step only in the two knob-hole flares (computed) - docs/tens_topo/flarecheck.json
- Knob hole's upper edge on Tensioner_flare.step: 388 MPa, u 0.84 at 5050 N with the fit used so far; 434 to 441 MPa, u 0.94 to 0.96 at 5350 N with the worst fit (simulated, two densities); 0.99 on Tensioner_final.step - docs/tens_topo/topload.json
- Corner at the mount with ringing on Tensioner_flare.step: u 0.852 / 0.843 (simulated, two densities), 0.90 with frequencies 3 % off - docs/tens_topo/judge.json ring

## Superseded: do not use any more

- 0.96 at worst for the knob hole of Tensioner_final.step at 5350 N (scaled from 5050 N): solved, it is 0.99 with the worst fit
