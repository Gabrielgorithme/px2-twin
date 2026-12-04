# SAFE-NEW: established (audit round 1 passed, 2026-12-04)

- The cocking lever sweeps only below and behind its stowed outline over alpha 7.0-139.7 deg: the frame sides at x -219..-200, z 0..12.9 are free of it at any y; the new safety bolt at B(-209.5, 4.5) is 5.03 mm from the whole sweep (design value from CAD; docs/safe_new/safe_new.json)
- Manual safety (option A): Safe stops the trigger at 1.03 deg absolute (0.16-1.91 with plate hole and trigger features +-0.05), margin >= 0.89 deg to the absolute break 2.80 deg, independent of the rest-bush setting (simulated break, design geometry; docs/handoffs/SAFE-NEW.md section 3)
- Safety bolt at a 150 N yank in Safe: 735 N, neck root 773 MPa nominal vs Rm 2000, TriggerLeft bearing 80 MPa vs 250, plate shear-out 63 MPa (assumed hand checks; docs/safe_new/safe_new.json loads_A)

## Superseded: do not use any more

- TRIG-HW's cross-bolt safety on the stop bolt at B(-222.9, 6.5) (0.80 deg free travel, removed by CAD-D5 (a)) -> separate frame-fixed safety bolt at B(-209.5, 4.5), stop at 1.03 deg absolute (docs/handoffs/SAFE-NEW.md)
- TRIG-HW's safety detent with a Ø0.5 wire and 0.3 deep V-grooves -> Ø0.8 wire, 12 mm free leg, 0.5 deep V-grooves, about 9 N push at 0.60 Rm for the new safety bolt (assumed)
