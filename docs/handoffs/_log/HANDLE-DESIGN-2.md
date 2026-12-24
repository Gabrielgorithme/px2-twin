# HANDLE-DESIGN-2: session log

## 2026-12-24, session 2, state at the pause (11:10)
- Stopped for the pause, none had a result: `lock_down`, `lock_folded` (frictionless contact, `o2_press_*`), `block_down`, `block_folded`, `bone_stop`. All on the final shape; start them again with `fe.py <case>`.
- Still running on Winder with no client: `o2_lock_down`, request 1798104269059_12628_e0f29a19, friction 0.1, 66 253 nodes, started about 10:37. It cannot be withdrawn; its time limit is one hour. Its result is not needed.
- `fe.json` still holds rows of earlier shapes until those five are solved.
- First contact solve (ribs 9.1 out, contact 1.6 mm tall, friction 0.1, one density, key `6426010e6e0d6dda`): bone 400 MPa, u 0.87; bolt 418 MPa, u 1.13 (C45, 370). It took 939 s, 28 iterations. The ribs are now 9.6 out, contact 2.5 mm tall: not solved yet.
- Base and hub, grip down, sides rounded R2 but the top edge sharp (`8e04c13ed61d1818`): 450 MPa at that top edge, rising 26 %, so a sharp corner. All three edges are now R2.5: not solved yet.
- 11:55: `o2_press_folded.inp` still ran on Winder without a client, request 1798108213682_26332_a85a70d7.
