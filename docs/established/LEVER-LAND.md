# LEVER-LAND: established (audit round 2 passed, 2026-12-28)

- Lever let go right after the click (1.25 J at the folded place): body plates about 580-660 MPa of 460, yield u 1.3-1.4, at the front end of the straight slot and the outer plate's upper slot rear end (simulated, elastic, no damping, rear held rigid; docs/fe/lever_land/swing.json, solid.json)
- Same landing, fatigue at 25 000 cycles with the back-swing: 1.25 J u 2.0-2.7 on 338 MPa (1.3-1.35 with 2 % damping, assumed); 0.25 J u 0.78-0.87; 0.1 J u 0.52-0.56 (simulated, flat model, Smith-Watson-Topper on the tensile maximum, touch dent left out; 0.1 J and damped cases one density; docs/fe/lever_land/swing.json)
- Kick left if the lever is let go after the grip has come back 0 / 20 / 30 / 40 / 62 mm: 1.25 / 0.59 / 0.25 / 0.08 / 0 J at friction 0.2 (hand calculation on the simulated hand-over table; docs/handoffs/LEVER-LAND.md)

## Superseded: do not use any more

- 'The hand-over kick (1.0-1.5 J) is covered' (run2/lock/7_order_and_later.md, 12-16, TOY-STOP): it covers the lever's arms only, the body's plates go past yield
- Rough look of 300-570 MPa at the bottom of the middle plates' front curved slot (scratch/ahead/LEVER-MAGNET/AHEAD.md): front held rigid; the worst spots are the slot ends beside the slim bars, about 580-660 MPa
- LEVER-RING's 2708 N push along the mid arm at the kick (body that can't move): about 1670 N at 1.484 J with the body free to jump, simulated
