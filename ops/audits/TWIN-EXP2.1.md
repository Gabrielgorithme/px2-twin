# Audit TWIN-EXP2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-08T19:08:17+01:00, branch `run2/TWIN-EXP2`.

**Verdict: PASS-WITH-NOTES.** Nothing on the branch would produce a wrong part, a wrong number or an unsafe mechanism. One spec item is still open, though: the workstation and the old 3D view do not open on the new mesh set by default yet.

**What I checked myself:**
- **CAD is untouched.**
  - The STEP file `PX2_2026-12-07_b.STEP` gives the recorded SHA-256 (`4756861d…`), and so does the frozen `NutV2.SLDPRT` (`9614f194…`).
  - `PX2.SLDASM` was last modified on 12-07 at 03:12, which fits an export that saved nothing.
  - The export snapshot records zero rebuild errors (`whats_wrong: []`).
- **Mesh set is consistent.** The two copies of the new set are identical (same `px2.glb` hash, same `parts.json`). It contains 230 parts.
- **Frame check, by hand.** I took the centre of the cam axle dowel (`6X25#1`) from `parts.json`: (−65.091, 84.913). The SolidWorks reference is (−65.0912, 84.9132), so they are 0.0003 mm apart against a 0.05 mm limit.
  - The mirror axle sits at y −85.013, which matches the 0.1 mm left/right difference listed in the drift report.
  - `SafetyBolt` is centred at x −209.4965, z 4.5, matching the new safety's position of (−209.5, 4.5).
- **Part map.** Rebuilding it gives the committed file (`--check` exit 0).
  - Coverage is complete: 230 of 230 parts, 0 unassigned.
  - 9 animated groups are within 0.5 mm. The trigger (1.552 mm) is listed as static with its reason, which the acceptance line allows.
  - The tip pins (`3x10 Dowel#1–4`), the sear nose dowel and the three external strings are all present.
- **Recorded fact.** 13159.87 / 13050.58 = +0.837 %, over the 0.5 % limit, and the number is in Decision 8 as stated.
- **Latest round of changes.**
  - `test_motion.py` now reads its mesh from `index.json`, which is not a weaker test.
  - `test_va_look.py` is back to main's version.
  - No files under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` differ from main.

**Notes (not blocking):**
1. **Default view not switched.** `builds.p2_pick` is held on `px2_2026-12-04` (Decision 8), so the workstation does not yet open on `px2_2026-12-07_final` by default. That item comes from the task title and spec, not the frozen acceptance lines. Holding it is the least disruptive choice: switching now would leave every FE field stale, and the coordinator gave the re-mapping to FE-EXPORT. However, `run2/specs/FE-EXPORT.md` never says to flip `p2_pick`; only this handoff does. The flip should be added to that spec so it isn't lost.
2. **Handoff contradicts itself.** Its opening paragraph still says every `p2_pick` entry point opens on `px2_2026-12-07_final`. Section 5 and Decision 8 say the opposite, so that sentence should be corrected. The self-test table was also run before the hold.
3. **Broad part-map rule.** The new `3x10 Dowel` rule under `A. Slider` sends every such dowel in that sub-assembly to the sear group. Today only `#5` (the sear nose) matches. A future `3x10` dowel added to the slider would be animated with the sear by mistake.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Spec item 'workstation and old 3D view open on px2_2026-12-07_final by default' is deferred: meshes/index.json builds.p2_pick stays on px2_2026-12-04 (Decision 8, reasonable: flipping now leaves all FE fields stale and the coordinator gave re-mapping to FE-EXPORT). run2/specs/FE-EXPORT.md does not itself say to flip p2_pick; only this handoff does, so the coordinator should add the flip to that spec.",
    "docs/handoffs/TWIN-EXP2.md opening paragraph still says all p2_pick entry points open on px2_2026-12-07_final, which contradicts section 5 and Decision 8; the self-test table was also run before the hold. Reword the opening paragraph.",
    "tools/twin_partmap.py: the rule for '3x10 Dowel' under A. Slider maps every such dowel to the sear group; today only #5 (the sear nose) matches, but a future 3x10 dowel in the slider would be animated with the sear by mistake. Consider pinning the instance."
  ],
  "summary": "Checked the STEP and NutV2 SHA-256 on OneDrive, that both mesh copies are identical, the frame check by hand (6X25 centre 0.0003 mm from the SW reference), the part map with --check (230/230, 9 animated groups within 0.5 mm, trigger listed), the presence of the safety, tip pins and strings, the recorded +0.837 % fact, and the latest round's test changes (nothing weakened, no read-only paths touched). PASS-WITH-NOTES: the switch of the default view to the new set is deferred to FE-EXPORT, and the opening paragraph of the handoff still says it is done."
}
```
