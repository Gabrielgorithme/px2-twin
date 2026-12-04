# Audit TWIN-7 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T04:54:57+01:00, branch `run2/TWIN-7`.

**Verdict: PASS-WITH-NOTES.** I found nothing in TWIN-7 that would give a wrong part, a wrong number or an unsafe mechanism.

**What I checked:**
- **Protected files:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **Existing checks:** with whitespace ignored, `render_checks.py` and `viewer.js` lose only docstrings, notes and the old `selftest` dispatch. No existing self-test or render-check condition was removed or loosened.
- **Code:** I read `animate.js` and the new self-test block. `deltaMatrix` applies the pose at u after undoing the CAD pose. `test_animate.py` recomputes the expected positions with `place_rigid` independently of the page.
- **Missing poses in the latch samples:** I fetched the cad_baseline payload myself. Samples 108–130 and after-shot really have no cam, limb-tip, limb or string pose. The "held" marks on screen at brace and stowed are the payload's own `basis: "held"` labels, so they are consistent.
- **Limb numbers, rebuilt from the GLB with trimesh:**
  - The CAD limb centreline is 1.80 mm from sample 212 and 5.26 mm from sample 131; the handoff says 1.8 and 5.3.
  - The simulated tip angle at 131 is −21.12°, against the CAD's −25°.
  - The simulated free length is 181.998 mm.
  - The limb shape ends exactly on the limb-tip origin at every sample (gap 0 mm), so the tip piece cannot crack away from the bent limb.
  - The contract's root point never moves (drift 0 mm).
- **Jumps:** the cam jumps only 0.14 mm when the contract's poses come back at sample 131. The 15° trigger snap between samples 115 and 116 is in the payload itself (−16.60° to −1.62°), not something the viewer added.
- **Decision 1 (limb reference):** the measured offsets back it up. Using a simulated centreline would have built 2–5 mm of error into every vertex.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The jump check counts hold edges (the contract has no pose there) and in-segment contract steps as explained. That is wider than the plan's 'only reported seams'. It is acceptable because the hold-edge jumps are tiny (cam_left 0.14 mm, 0.18 deg from sample 107 to 131) and are marked under the timeline. But the in-segment rule would also pass a viewer bug inside a segment between the 27 samples checked against place_rigid; a later task could compare every sample against place_rigid.",
    "features_full_draw_mm only restates TWIN-3's part-map residuals (mesh point vs placed point carried through the same rigid motion). It is not an independent check of the motion. The place_rigid comparison and the limb mid-surface check are the independent ones.",
    "full_draw_midsurface_max_mm checks only the interior points of the contract shape. The rigid tip piece is not compared with anything at full draw, though I confirmed the shape end meets the tip origin exactly.",
    "contract_root_drift_mm is computed but no test asserts it. It is 0 today; an assert would make a future change in the contract's root point fail loudly."
  ],
  "summary": "Read animate.js and the self-test, confirmed nothing under run2/ops/CLAUDE.md/.gitattributes changed and no existing check was weakened, and rebuilt the recorded limb facts from the GLB and the cad_baseline payload myself (5.26 mm at sample 131, 1.80 mm at 212, tip -21.1 vs -25 deg, length 181.998 mm, 108-130 gap, tip continuity 0 mm). All agree with the handoff: PASS-WITH-NOTES."
}
```
