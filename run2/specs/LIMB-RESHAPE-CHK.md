# LIMB-RESHAPE-CHK: does CAD-TOUCH's limb reshape change any limb result? (coordinator 12-15)

## Why
CAD-TOUCH (12-14, Gabriel: "limb should be clipping the TPU instead of the limb retainer") changed the limbs' drawn shape near the root: just past the rear holder the path bends slightly outward, away from the retainer crown, then rejoins the old path with the same tangent (at most about 0.96 mm; each limb 0.07-0.25 % heavier; tip, pin hole, cams, strings unmoved). The limb models (FE-LIMB, LIMB-ROOT, LIMB-CROWN2, the beam sims) describe the limb before that change. TWIN-MESH found the reshaped limb's mesh points sit 0.004-0.039 mm inside the clamp at the root.

## Job (paper and FE, no SolidWorks)
1. From the CAD exports (`data/cad_exports`, the 12-14 set), measure the change between the old and new limb shape: where, how much, in which state (rest/preload, full draw).
2. Decide, with numbers, which limb results it can move: root strain (limit 0.77 %, Gabriel's, unchanged), contact with the TPU pads (1.32 mm press now) and the clamp, draw force curve, the crown/retainer FE (CAD-TOUCH says LIMB-CROWN2 still applies: check it), the dry-fire limb case.
3. Re-run the limb models whose inputs changed (at E37, per DESIGN_LOCK), and report old vs new for every limb number the design relies on. If any change exceeds 1 %, say which downstream results (energy, cams, latch load) it touches.
4. Use Winder for any FE solve (the runner), keep scripts under 3 GB here.

## Rules
Do not change any limit, especially the 0.77 % limb strain (Gabriel's, 12-14). Label simulated / assumed / measured. If a number gets worse past a limit, stop and write it up for the coordinator.

## Handoff
docs/handoffs/LIMB-RESHAPE-CHK.md: plain summary first (does the reshape matter, yes/no, by how much), then the old-vs-new table.
