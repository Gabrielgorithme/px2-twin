# HANDLES: established (audit round 1 passed, 2026-12-13)

- Tensioner can be held by the riser lip alone: the 2 existing M4x12 countersunk screws (x -241.6, y +-5.2) carry the full cable pull, shear margin 2.16 in 12.9 (1.26 in 8.8) at the worst unstopped dry fire C E40 EA270 (hand calc on simulated loads; docs/handles/handles_calc.json tensioner_paths)
- Tensioner stresses are independent of the handle cheek support: riser-only C root 214.2 MPa/kN L0 / 209.0 L1 vs 214.5 / 212.8 on the cheek clamp (simulated; docs/handles/tens_mount_fe.jsonl, docs/handoffs/HANDLES.md 3.2)
- Rear handle = HandleSwivel; wood: HandleLeft/Right yes with sleeves, HandleSwivel and TopHandle yes, HandleMiddle no (sets trigger plate spacing, 0.19 mm nut side clearance vs about 0.3 mm seasonal movement, assumed coefficient) (docs/handoffs/HANDLES.md section 2)
