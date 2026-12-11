# NOCK-CHK: established (audit round 1 passed, 2026-12-11)

- Nut release drags the string down the flat tab: drop at claw exit <= 0.57 mm (B154; B250 <= 0.46, B400 <= 0.41), vertical speed ~0; simulated (2-DOF hand model on latch_contact frames, assumed nut I 1.94e-7 kg m2, mu 0.1-0.3), docs/handoffs/NOCK-CHK.md section 2, docs/bolt/nock_chk/
- Flat-tab worst-case string centre after release 24.01 vs flat-face end 23.70 (margin 0.31 mm linear, 0.52 RSS; tolerance stack +-0.37 assumed); stroke cannot push the string down (cam line 25.51 within 0.01 of tab centre, from CAD); docs/handoffs/NOCK-CHK.md sections 1-3
- Recommended nock: shallow cross groove R1.5 x 0.35 deep, axis 0.45 below bolt axis (B z 25.05), release drop <= 0.18 mm; assumed design, docs/handoffs/NOCK-CHK.md section 5

## Superseded: do not use any more

- Spec/research '0.5 mm above and below' as the slip margin (cover margin of a Ø3 cord) -> slip criterion is the string centre vs the flat face: 1.25 mm nominal, 0.31 mm worst case after the release drop (docs/handoffs/NOCK-CHK.md section 1)
