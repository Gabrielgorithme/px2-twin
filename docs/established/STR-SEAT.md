# STR-SEAT: established (audit round 2 passed, 2026-12-05)

- String on the carriage sliders at the rear stop: 387.4 N at E 35 (442.8 N at E 40), Tp 203.0 N/half; simulated; docs/handoffs/STR-SEAT.md section 4
- Nut-held force at the latched x on the frozen nut seat: 328.3 N at E 35, nut-held energy 14.941 J; simulated; docs/handoffs/STR-SEAT.md section 4 and summary['build']['seat']
- The seat geometry (sliders |y| 10.0 r 1.336; nut kink 2.8125 r 1.836, served cord) lives in one function; assumed from CAD + STR-SIZE; px2_twin/core/string_seat.py

## Superseded: do not use any more

- STR-SIZE static rear-stop primary input 213 N at E 40 (nut kink) -> 232.1 N at E 40 on the sliders (docs/handoffs/STR-SEAT.md section 6)
- latch_contact string force 333.9 N (full draw) -> 328.3 N (nut-held at the latched x) in the twin builds
