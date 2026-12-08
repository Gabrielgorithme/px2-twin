# Spec for FE-HANDLE: CalculiX FE of the handle and the remaining frame parts, mapped to the twin

Added 2026-12-08 by the coordinator for Run 3 (Gabriel: a full FE picture on every structural part of the twin).
Tier 3. Verification and twin FE fields only — **no CAD change**.

### Why
After FE-TEX, FE-BOW, FE-CAM, FE-TRIG, FE-COCK, FE-RISER and FE-KNOB, these aluminium parts of the twin are still
without a field: `HandleLeft`, `HandleMiddle`, `HandleRight`, `HandleSwivel`, `TopHandle`, `ArmSpacer`, `FrontLock`,
`FrontSpacer` x2, `BoltGuide`, `SliderBody_MidPlate2` x2.

### Work
1. **Sort first.** For each part, say from the sims and the CAD what loads it, if anything: the hand force while
   cocking (`hand_N` in the effort timeline, `px2_twin/sims/carriage_statics`), the grip while shooting, a guide
   load. A part with no load worth a field (a spacer that only locates) gets one line in the handoff saying why, and
   no solve.
2. **Solve the loaded ones on Winder** with `tools/fe` (`docs/fe/CALCULIX.md`): batch with `checkpoint_solve`, never
   relaunch a cached solve, each script under 3 GB. Geometry from the twin GLB (closed solids) or
   `C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-05_b.STEP`, checked against the twin node. Loads from the existing
   sims only; equilibrium within 1 %; two-density convergence; sharp corners in `not_converged`.
3. **Fields:** v1.1 for every solved node, linear `scaling` on the channel the load follows (`hand_N` ...).
   Register in `data/fe_fields/manifest.d/FE-HANDLE.json`; `export-all` idempotent from the cache.

### Checks (no solving in tests)
- `docs/handoffs/FE-HANDLE.md`: plain summary, the sort (part, load or none, why), the spot table with named
  allowables, `## Decisions`.
- `tests/test_fe_handle.py`: committed results and fields checked without CalculiX.
- UTF-8, LF. Do not edit any SolidWorks or CAD file.
