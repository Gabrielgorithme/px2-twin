# PLATE-FIX: the outer slider plates pass at the E37 design case (Gabriel 12-14: "If needed queue a fix for the plate")

FE-MOVE3 (docs/handoffs/FE-MOVE3.md, after its rework) found the outer plates SliderBody_OutPlateV2 and its mirror,
6061-T6 (Sy 276 MPa), at 263.0 MPa (u 0.953) on the E35 timeline, about 300.6 MPa (u 1.089) at E40, so about 278 MPa
(u ≈ 1.01) at the new E37 design case (u ≈ 1.03 lubricated). Use FE-MOVE3's own E37 row when it's there.

Fix it with the least change for him:
1. **First choice: make both plates 7075-T6** (Sy about 503 MPa): no geometry change, he already mills 7075. Check the
   same spot at 7075 (u at E37, fatigue over the shot life at the plate's cycle if FE-MOVE3 gives the amplitude), wear and
   friction against whatever slides on the plate (iglidur sliders, rails: check the pairing still suits), the mass change
   (same density class), and that nothing else depended on 6061.
2. Only if 7075 has a problem: the smallest geometry change at the hot spot (a larger radius he can machine, or local
   thickness), re-solved on Winder (until 12-15 17:00) or locally under 3 GB, converged.
Apply it to his CAD: backup zip of every file you'll save, checked before the first save; mem_guard before saves; zero
rebuild errors; twin re-read (materials in parts.json). Update the shopping list stock line if the material changes.
Hand in docs/handoffs/PLATE-FIX.md, plain summary first, then ## Decisions.

## Added 12-14 17:30 from the queue review (docs/reviews/QUEUE_REVIEW_2026-12-14.md, model output, checked by the coordinator)
- Judge at the design case E37, and fatigue at 25 000 cycles (design life 5 000 shots x 5, DESIGN_LOCK 12-14).
