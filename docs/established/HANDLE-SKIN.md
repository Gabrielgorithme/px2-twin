# HANDLE-SKIN: established (audit round 1 passed, 2027-01-01)

- The metal strip under the upper woods is shaped by HandleStock's loft Cut_RearFlow, not in HandleLeft/HandleRight (read from the CAD scripts and change log): docs/handles/skin/CAD.md
- Seven degree-6 lines along the handle with a loft across them hold the skin within 0.012 to 0.043 mm and 0.3 to 4.0 deg, depending on the loft's end condition (simulated, no SolidWorks run): docs/handles/skin/lines.json

## Superseded: do not use any more

- HANDLE-SKIN session 1: a surface through 9 sections across the handle misses by up to 0.17 mm and 1.7 deg, so '2 or 3 splines does not hold it'; seven lines along the handle do better
