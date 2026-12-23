# CAM-STRONGER: established (audit round 1 passed, 2026-12-22)

- Cam shape s13, 190 gr shot at Ts 1415.75 N: highest fatigue u 0.76 (254 MPa on 338, hub step), margin 1.32, simulated, two densities; docs/cam_stronger/fe_balanced.json (s13_shot_mid, s13_shot_fine)
- Today's cam with the corrected hook load, same shot: highest fatigue u 1.02 (343 / 342 MPa, R4.5 window corner), simulated, two densities; docs/cam_stronger/fe_balanced.json (today_shot_mid, today_shot_fine)
- Dry fire at 3005 N of cable, linear, 460 MPa: u 1.64 today, 1.23 on s13, simulated, one density; docs/cam_stronger/fe_balanced.json (today_dry_mid, s13_dry_mid)

## Superseded: do not use any more

- Session 1's s7 result, u 0.780 at Ts 1348.7 N: about 0.82 at 1415.7 N, and its run-out left a sharp step at the hub (337 MPa on s9, same run-out, once refined)
- All u values in docs/cam_stronger/fe_results.json (false tilt moment in the hook's cable load)
