# HANDLE-DESIGN-2: session log

## 2026-12-24, session 2, state at the pause (11:10)
- Stopped for the pause, none had a result: `lock_down`, `lock_folded` (frictionless contact, `o2_press_*`), `block_down`, `block_folded`, `bone_stop`. All on the final shape; start them again with `fe.py <case>`.
- Still running on Winder with no client: `o2_lock_down`, request 1798104269059_12628_e0f29a19, friction 0.1, 66 253 nodes, started about 10:37. It cannot be withdrawn; its time limit is one hour. Its result is not needed.
- `fe.json` still holds rows of earlier shapes until those five are solved.
- First contact solve (ribs 9.1 out, contact 1.6 mm tall, friction 0.1, one density, key `6426010e6e0d6dda`): bone 400 MPa, u 0.87; bolt 418 MPa, u 1.13 (C45, 370). It took 939 s, 28 iterations. The ribs are now 9.6 out, contact 2.5 mm tall: not solved yet.
- Base and hub, grip down, sides rounded R2 but the top edge sharp (`8e04c13ed61d1818`): 450 MPa at that top edge, rising 26 %, so a sharp corner. All three edges are now R2.5: not solved yet.
- 11:55: `o2_press_folded.inp` still ran on Winder without a client, request 1798108213682_26332_a85a70d7.

## 2026-12-24, session 3
- Steel bolt, contact cut short at r 15.7: bones 400, bolt 409 MPa (`490a49642874c2b5`). Contact to r 12.9, ribs from 11.5: 360 / 325 down (`3b0f4717f1a280ef`), 295 / 330 folded (`997007bd6e1c1984`). Ribs from 10.3, rounds in the contact: 303 / 297 (`569e45cd9a382ccd`).
- 7075 bolt, sharp corner between ribs and nose: 216 / 213 at 0.65 mm (`4c385b73052f2793`), 216 / 250 at 0.45 mm (`442e72b4a5de3b96`): the bones are converged, the bolt's corner was not, so it got R1.1.
- First contact model of the folded base (whole face, 168 000 contact elements) ran out of time at 900 s; only the lower 13 mm touches, pressure is zero above z -4.
- `fe.py --short` declares 280 s and 4 GB to Winder's queue; real times 140 to 410 s, 1.5 GB.

## 2026-12-24, session 4 (rework)
- First try of the hub's lower rounds as one variable fillet left a 0.05 mm edge at the plate's lower corner (GEOS simplifies a buffered outline by 1 % of the radius); gmsh's second-order optimiser crashed on it. `base_side` is now drawn with `round_corners`, exact arcs.
- `corners.py` reads the GLB for sharp edges and the STEP for radii. The STEP has no part names: bodies are taken in the order of `PARTS`.
- The outer wood's seam meshed with 15 mm facets that reached into the bone (a false 10 mm3 overlap); it is meshed with another algorithm now.
