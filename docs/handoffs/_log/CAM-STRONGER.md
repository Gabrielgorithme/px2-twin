# CAM-STRONGER: trials (history, not results to quote)

Session 1, 0.2 mm screens with the uncorrected hook load, a guide to the shape only (`fe_results.json`): s1 pad only; s2 pad + post round;
s3 pad + string-side floor filled to z 0.6; s4 pad stopped at z -0.5 (leaves a 0.1 mm sharp step at the hub); s5 pad + post blend; s6 = s5 + low end;
s7 = s6 with the pad running out from x 0.4.

Session 2, corrected load (`run_fe_bal.py`), highest u at Ts 1415.75 N, simulated:

| Shape | Change | Hub step | Post foot | Run-out by the window's tip |
|---|---|---|---|---|
| s7 | - | 261 MPa / 0.78 | 274 / 0.82 | not refined there |
| s8 | post blend R8 | 261 / 0.78 | 251 / 0.75 | 204 MPa, not refined |
| s9 | lobe round R1.5 | 255 / 0.76 | 252 / 0.75 | 337 / 1.00 once refined: sharp 0.15-0.25 mm step at the hub |
| s10 | run-out from x 0.8, R4 + R0.2 foot | 255 / 0.76 | 252 / 0.75 | 222 then 262 (h 0.06, 0.04) |
| s11 | R10 run-out, R4 + R0.4 foot | 255 / 0.76 | 251 / 0.75 | 207, 242, 266 (h 0.06, 0.04, 0.025): not converged |
| s12 | R4 foot without a small round | 254 / 0.76 | 250 / 0.75 | 499 at the groove's square end (1.61, 11.27, -0.6) |
| **s13** | s11's foot, R3 run-out from x 1.15 | 254 / 0.76 | 250 / 0.75 | 238, 236 (h 0.04, 0.025): converged |
