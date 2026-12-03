# TRIG-HW: established (audit round 1 passed, 2026-12-03)

- Trigger rest-stop sensitivity: break +1.00° and groove pull +5.7 to +8.0 N per degree of rest toward more engagement; on nominal parts every TRIG-FIX rule passes from −0.22° to +0.10°, and rest beyond −1.2° puts the sear on another trigger surface (simulated, docs/handoffs/TRIG-HW.md §6, docs/trigger_hw/hw_twin.json)
- Latch with TRIG-HW stops and springs (sear stop 2.03°, nut stop 51.6°, trigger spring 150.3/158.7 N·mm, sear spring 28.1 N·mm): break 2.80-3.38°, groove pull 15.58-29.03 N, R1 1.379, R3 0.879, R6 −4.50°, capture and release at 517/600 N (simulated, docs/trigger_hw/hw_twin.json)
- Pivot-pin tilt with Ø3 h6 pins bonded into one-pass-reamed H7 plate holes while the latch is held at ~50 N: 0.69 mrad nut-sear worst case (2.48 mrad if bonded unloaded, which fails R9a) (assumed, docs/handoffs/TRIG-HW.md §5.1)

## Superseded: do not use any more

- Trigger return spring 30 N·mm (TRIG-FIX text) → 150 N·mm, the value the preset actually ran in every TRIG-FIX/CHK1/NUT row; the real spring gives 150.3 N·mm at rest (docs/handoffs/TRIG-HW.md §4.1)
- Nut open stop 46° (twin, assumed) → 51.6° pin stop, with identical latch rows (docs/handoffs/TRIG-HW.md §3)
- TRIG-FIX tilt control (H6/h5, pins bonded into the parts, 1.28 mrad) → H7/h6 pins bonded into the plates under ~50 N latch load, 0.69 mrad; TRIG-FIX's method stays as the marker-test fallback (docs/handoffs/TRIG-HW.md §5.1)
