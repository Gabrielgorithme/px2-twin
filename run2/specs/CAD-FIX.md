# Spec for CAD-FIX: fix the CAD defects the toolbox scan found (cam groove fillets, limb tip end cap, and any others)

Added 2026-12-03 20:45 by the coordinator, from Gabriel's review of the CAD:
- **Cam:** after an agent's edit, the cams no longer have their concave filleted grooves.
- **Limb tip end cap:** it is slot-shaped, which leaves a round end between two walls. A flat end mill can't machine that corner.

## Input
- `docs/cad/toolbox/defects_found.md` and `docs/handoffs/CAD-TOOLS.md`: the diagnosis, the defect list for every part agents touched, and the toolbox (`docs/cad/toolbox/CAD_TOOLBOX.md`).
- **Use the toolbox:** inventory diff before and after, the manufacturability check, snapshot and compare.

## Do
1. **Cam grooves:** restore the concave fillets as they were intended, from the pre-CAD-A backup and the original design intent, on top of the current cam geometry (cam D, CAD-A). Edit the originating features and sketches (DESIGN_LOCK section 6, sketch_define); don't stack patch features. Check:
   - the string and cable paths still sit in the grooves;
   - the groove radius suits the string and cable diameter.
   If the fillet radius changes a validated number (string path or groove contact), say so.
2. **Limb tip end cap:** make it machinable lying flat, with Gabriel's rule: every internal profile corner ≥ R1.1 (R0.6 strict minimum), no feature a flat end mill can't reach, no second set-up. For example, square-ended pockets with corner reliefs (dog-bones), or an open-ended slot. **Keep every function:**
   - the limb tip location and the stop;
   - clamp strength: re-check AS-SIZE §3.4's tip clamp wall if the section changes;
   - room for TIP-PIN's cross pin, which comes next.

   Before removing anything, say why it was there.
3. **Every other defect in `defects_found.md`:** fix the ones on parts agents touched. List any on Gabriel's own experimental parts, and leave those alone (coordinator rule 14).
4. **Run the detectors again** on every changed part: zero new defects, an inventory diff showing only the intended changes, and nothing moved in Preload or Load.

## Rules
DESIGN_LOCK section 6 in full: backup zip first, originating sketches edited (sketch_define, design-intent dimensions), save after each feature, zero rebuild errors.

## Output
- `docs/handoffs/CAD-FIX.md`: per defect, before and after, with the evidence (inventory diff, manufacturability check), any validated number touched, and `## Decisions`.
- `docs/cad/CAD-FIX.md`: the change log.
