# STR-03: established (audit round 1 passed, 2026-12-02)

- Prototype 2 build: cam D + 30x5 mm stadium limbs, delta_Lp 65.763 mm, 15.24 J stored (13.06-17.41 J at E 30-40), 9.90 J at the bolt at eta 0.65, worst nut/hook force 443.5 N (E40 rear stop), hand 105.6 N at E40; simulated; docs/handoffs/STR-03.md, data/presets/str03_pick_camD_30x5.json
- On cam D the rigid clamp governs limb strain: STR-10 two-support root gives 0.742 % (0.739 % with the tip grip) for the 0.770 % rigid sizing, force +0.5 %, energy +2.4 %; simulated; docs/strings/build_pick_metrics.json
- Cable tension on the CableKnob post: 640 N at the E40 rear stop (687 N with the cable 2 mm short), strain sensitivity 0.021 % per mm of cable against 0.0075 % per mm of primary; simulated; docs/handoffs/STR-03.md sections 5-6

## Superseded: do not use any more

- STR-13's frozen-cam build at 0.77 % (15.89 J, bracket B(-120.0, +-78.1), 607 N at E40) -> cam D 30x5 on today's CableKnob post, 15.24 J, 381.6 N at full draw at E40 (443.5 N at the rear stop on the hooks), no anchor move
