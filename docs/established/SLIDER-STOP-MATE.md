# SLIDER-STOP-MATE: established (audit round 2 passed, 2026-12-23)

- StopBlock98A-1 and BackerFlatHSS2x4-1 stay within 0.0003 mm of B(-195.432, 2.6, 9.590) and B(-195.432, 7.4, 9.590) after three rebuilds of PX2 in Load and Preload (simulated, SolidWorks mate solver): docs/cad/SLIDER-STOP-MATE/px2_after.json
- Saving and re-opening PX2 makes Load read constraint status 5 for A. Slider, A. Arm, A. Handles and A. Cam on an unedited copy too, so it is not a sign of a broken mate; on the edited copy every place stayed right (simulated, copies): docs/handoffs/SLIDER-STOP-MATE.md

## Superseded: do not use any more

- docs/handoffs/CAD-RESYNC-NEXT.md 'Stop block and backer': a rebuild of PX2 in Load moves the two parts by (+217.571, -101.456, 0) mm; no longer true since A. Slider 29f59964
