# TRIG-STOPS2: established (audit round 1 passed, 2026-12-15)

- Design S as drawn: only the -y cheek (1.75 mm) meets the sear-stop sleeve, at -33.96 deg, contact 6.34 mm above the pivot; centre plate 3.23 mm lower, never in contact (0.97 mm at first contact). Simulated on CAD-D2 plates; docs/trig_stops2/verify_contact.json
- Sear stop with tooth (hollow R3.30) on all three plates + eccentric OD 6.5 sleeve (dowel at B(-202.50,14.18), wall 2.15 toward the sear): strain 0.358 / 0.463 at 408 / 600 N on a 54.3 MPa reel, deepest -39.3 / -40.9 deg; 0.40 at 408 N only below E_c 43.6 MPa. Simulated (2D ring law), assumed TPU law; docs/trig_stops2/stops2.json design
- Sear-stop dowel at 408 N on a 143.5 MPa reel: 796 MPa vs 992 MPa at 25 000 cycles (assumed S-N); latch rows R1-R12 with the tooth identical to TRIG-STOPS s4. Simulated; docs/trig_stops2/stops2.json window, twin_rows2.json

## Superseded: do not use any more

- TRIG-STOPS design S sear-stop strain 0.47-0.49 at 408 N (8.1 mm flat contact) and SEAR-7075B's 0.92 (1.75 mm flat law) -> 0.358 at 408 N on the floor reel with the tooth + eccentric sleeve (design S as drawn bottoms the sleeve, strain 1.0)
- Bench test 0b: '54.3-90.7 MPa = sear sleeve a wear part' and the 143.5 top set by the 743 MPa infinite-life dowel limit -> whole 54.3-143.5 band long-life; 143.5 top judged at 25 000 cycles (992 MPa); 122.5 MPa if 743 is kept
- Design S sear-stop dowel hole at B(-202.25, 14.5) -> B(-202.50, 14.18) (eccentric sleeve, plate walls 1.92 mm)
