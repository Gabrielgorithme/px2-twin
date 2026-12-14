# TRIG-STOPS: established (audit round 2 passed, 2026-12-14)

- Hard Ø2 stop pins fail on release (1.4-2.5 kN, 3.0-3.8 GPa at 331-408 N); soft stops: nut design F (Ø3 dowel + TPU OD 6.5 at B(-192.0, 22.4), 179-203 MPa at the real load) and sear design S (stepped lobe, Ø3 + TPU OD 6.5 at B(-202.25, 14.5), dowel 536 MPa at 408 N) (simulated energies, assumed material data; docs/handoffs/TRIG-STOPS.md)
- Stop sleeve compressive modulus must measure 90.7-143.5 MPa in bench test 0b; a reel under 54.3 MPa is rejected for both sleeves (simulated window, assumed TPU law; docs/trig_stops/sear_session4.json window_measured_E_c_MPa, floor_measured_E_c)
- Design S sear spring accepted at 0.71-0.80 kg at 7.0 mm on a 198.6 deg jig with a Ø3 rod: cocking 1.506-1.567, wire 0.521-0.542 Rm, latch closing 38.3-43.1 N mm (simulated geometry, assumed spring data; docs/trig_stops/sear_session4.json springs.final.scale_acceptance)

## Superseded: do not use any more

- TRIG-HW section 7 hard Ø2 stop pins and the bench sheet's 'start at 100 N, then 300 N, then 517 N' -> no loaded release (including test 2b and assembly steps 7-8) until designs F and S are fitted and tests 0b/0c pass, then 100/300/517 N under the 0.25 J rig rule
- Design S's S2 free angle 194.6 +- 1 deg on a 200.8 deg installed angle (re-bend 14.6 deg) -> installed 198.6 deg, free about 192.5 deg (re-bend 12.5 deg), accepted by the scale reading, not the template
- For design S, TRIG-REVIEW-CHK's S2 band 0.66-0.80 kg on the 197.2 deg jig -> 0.71-0.80 kg on a 198.6 deg jig (0.66 kg gives a balance of 1.472 in design S)
