# BOLT-GUIDE-WALL-CAD: established (audit round 1 passed, 2026-12-23)

- BoltGuide.SLDPRT SHA-256 8b99ae99e0e39c9c4bffc6b49e50fd826254cb16110383da497f350e2d9b679a: wall top 1.98 mm above the trough bottom, 20 deg slopes and R5 rounds kept, 3139.865 mm3, 8.478 g (cad_read); data/cad_snapshots/2026-12-23_BOLT-GUIDE-WALL-CAD_bolt_guide.json
- Smallest wall margin beside the lifted bolt on the 1.98 mm wall, over the 1.35 mm guideline after 0.05 mm machining: 0.27 mm design case, 0.24 mm with the string at z 24.93 at the latch (simulated, assumed 183 mm 190 gr bolt); docs/cad/BOLT-GUIDE-WALL-CAD/margins.json
- Dry-fire string over the 1.98 mm wall: climbs 1.50 mm (1.30 on the 1.78 wall) on 20 deg slopes both ways, peak push 140 N on the first pass and 88 N on the first return, unchanged by the raise (simulated, one-way contact, each crossing from a still string); docs/cad/BOLT-GUIDE-WALL-CAD/string_pass.json

## Superseded: do not use any more

- BoltGuide.SLDPRT SHA-256 4c4dbd6b..., wall top 1.78 mm, 3139.1 mm3, 8.475 g: now 8b99ae99..., 1.98 mm, 3139.9 mm3, 8.478 g
- Smallest roll-out margin 0.13 mm over 1.35 mm (0.08 after machining) at x -20.14: now 0.32 mm (0.27 after machining) at x -19.60
- Dry-fire string rises 1.34 mm over the BoltGuide cradle (string centre 0.04 mm lower than the twin draws today): now 1.50 mm on the 1.98 mm wall
