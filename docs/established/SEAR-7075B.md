# SEAR-7075B: established (audit round 1 passed, 2026-12-14)

- 7075-T6 sear plates fail at the 5 000-shot life: S9' 486 and S12 473.5 MPa vs the guaranteed minimum Rp0.2 460 at 600 N, and F5 roller lug 409 vs 369.8 MPa at 25 000 cycles R=0. F3 nose-dowel hole passes at 311.5 (u 0.84). Simulated FE stresses, assumed S-N/Kt/fretting/min Sy; docs/sear_7075b/sear7075b_checks.json
- At TRIG-HOLD's rest -0.33 deg, the 7075 sear's compliance gives creep 4.02-4.14 deg (pivot MC max 3.956 + face terms) and floor 15.11 N, and no rest passes both. The 4140 sear's own compliance puts the set point at 3.97-4.005 deg and 15.55 N. Simulated twin, offset method assumed; docs/sear_7075b/sear7075b_twin.json
- Design S's sear stop sleeve meets the sear on the cheeks' nose arm at B(-195.48, 15.93) (sear frame), where only the -y cheek (1.75 mm) is under the sleeve: TRIG-STOPS' law with w 1.75 gives strain 0.61-0.92 at 408 N, over the 0.40/0.60 limits, in steel and 7075. Simulated contact, CAD-D2 plate layout, assumed TPU law; docs/handoffs/SEAR-7075B.md section 3

## Superseded: do not use any more

- SEAR-7075 F3 fail (311.5 vs 303.3 MPa at 1e5 cycles) -> passes at 25 000 cycles (311.5 vs 369.8, u 0.84); SEAR-7075 T3 floor fail (14.82 N at rest 0) -> 15.11 N at rest -0.33, but creep then fails 4.0 deg
- TRIG-STOPS design S sear-sleeve contact width 8.1 mm (and the sear-stop loads, strains and window built on it) -> 1.75 mm, the -y cheek alone; those numbers need redoing
- TRIG-HOLD governing creep 3.90-3.95 deg at rest -0.33 (rigid sear) -> 3.97-4.005 deg with the 4140 sear's FE compliance
