# CLOSER-CLEAR-CAD: established (audit round 1 passed, 2026-12-24)

- Closer bushing flange is a plain round 5.1 mm, slot body 5.0 x 4.1 mm, bore 3.0 mm (CAD, 2026-12-24; docs/cad/CLOSER-CLEAR-CAD/CHANGE_LOG.md)
- Latch margin with that bushing: catches 0.450 mm and misses 0.475 mm short of the rear stop, 0 of 1000 builds miss (simulated on assumed bands; docs/cad/CLOSER-CLEAR-CAD/margin_new.json)
- Nut held between closer and midarm at the rear stop: 0 mm3 shared, 0.40 deg to spare at nominal (CAD solids in SolidWorks; docs/cad/CLOSER-CLEAR-CAD/sw_pinch.py, docs/handoffs/CLOSER-CLEAR-CAD.md)

## Superseded: do not use any more

- Latch margin 0.925 mm on the drawn closer (TWIN-TRUTH-FIX, docs/latch_margin/margin.json): old bushing
- Nut pinched 0.30 mm before the rear stop (TWIN-TRUTH-FIX, margin.json key pinch): old bushing
