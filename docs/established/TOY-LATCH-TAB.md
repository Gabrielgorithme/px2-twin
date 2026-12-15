# TOY-LATCH-TAB: established (audit round 1 passed, 2026-12-15)

- Point of no return of the latch closing: a turn-back at travel <= 0.325 mm from the rear stop still catches, 0.35 mm does not (simulated, latch_contact, p2_sized; manifest reversal.no_return of the part=latch pack, docs/handoffs/TOY-LATCH-TAB.md)
- Cocking with the trigger held: the sear still gets in at 5.3125 deg, cannot at 5.375 deg (simulated, geometric rule from latch_contact kinematics, not a force result; manifest trigger_held)
- Hand-over work on the carriage, rear stop to teeth release: 1.714 J (simulated, STR-HAND statics, slot friction not deducted; 1.670 J with the build's defective pose at -180.4964; manifest handover.work_on_carriage_J)

## Superseded: do not use any more

- Smoke-bake trigger-held limit 'catches at 5.0, not at 5.5 deg' -> 5.3125 / 5.375 deg (full 1/16 deg bisection)
