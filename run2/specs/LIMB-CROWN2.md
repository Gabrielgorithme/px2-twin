# Spec for LIMB-CROWN2: more margin under the retainer crown (Gabriel 12-11: "3% margin is a bit too low")

Added 2026-12-11 by the coordinator. LIMB-CROWN (merged 12-11) drew a symmetric rocker in CylLimbRetainerStock:
- R 10 nose, R 140 face from 2.0° to 3.7°, R 15, then an R 0.6 edge break;
- −0.75 % compression face under the crown at full draw, against the 0.77 % limit: margin 1.03;
- −0.78 % at the rear stop (WARN only).

Gabriel 12-11: "I guess 3% margin is a bit too low". Gabriel's own intent for the crown (12-11): an asymmetric
profile, so that the limb and the crown "slowly get further apart" to spread the pressure.

**Target (coordinator, DESIGN_LOCK §0):**
- compression face ≤ −0.70 % at full draw (margin ≥ 1.10);
- rear stop ≤ 0.77 % if reachable (otherwise WARN as before);
- surface shear ≤ 15 MPa;
- every other LIMB-CROWN criterion kept, including ≥ 2° of slope spare beyond the limb's tangent.

Read first: `docs/handoffs/LIMB-CROWN.md` (method, options, decisions 1–8), `docs/cad/LIMB-CROWN.md`,
`docs/handoffs/LIMB-ROOT.md`, and DESIGN_LOCK §2 limb root lines.

## Do
1. **One-sided rocker first.** The limb only rolls forward. Give the forward side the room the symmetric profile spent
   on the rear: a larger and longer gentle face where the limb sits at full draw and at the rear stop. Keep a small
   nose at the brace contact, and a smooth end that keeps the slope spare.
   - Use LIMB-ROOT's 2D CalculiX model with LIMB-CROWN's method: verdict by the decomposition, checked with a second
     mesh density, over the material range.
2. **Orientation.** Top and Bottom retainers derive unmirrored from the one stock part today. Make each instance's
   forward side face forward, proven by numbers read from the assembly: the crown's gentle side toward +x in frame B
   on both. Use the least disturbing way: a mirrored derived part, a configuration, or the existing derivation if it
   already orients both correctly.
3. **If one-sided within the 11.4 mm boss can't reach −0.70 %:** take LIMB-CROWN decision 1's alternative and widen
   the boss for an R ≥ 200 face. Check every clearance in the PX2 assembly (interference, limb, cushion, holder,
   screws).
   - If a clearance fails, stop with `needs_human` and the numbers, the best option and what it would take.
4. **Draw in SolidWorks** with fully defined sketches, as LIMB-CROWN did:
   - edit the original sketch, no patch features;
   - 0 rebuild errors;
   - Top and Bottom follow;
   - STEP and snapshot, classified for the drift detector;
   - machining note updated (ball end mill passes).
5. **Fields:** regenerate the root fields (`docs/fe/limb_root/export_fields.py`, same format) with this crown. Report
   draw, energy and speed before/after (twin_compare).

## Rules
- The 0.77 % limit and its WARN-only rear-stop rule stay as they are.
- No test edited.
- The nut and the cam baseline are untouched.
- Labels honest.

## Acceptance
- Options table (one-sided variants, plus the widened boss if needed) with full-draw and rear-stop compression, shear,
  pressure and slope spare.
- Pick drawn in CAD, oriented forward on both Top and Bottom, proven by numbers.
- Converged verdict ≤ −0.70 % at full draw, or `needs_human` with the best numbers.
- Fields regenerated.
- `docs/handoffs/LIMB-CROWN2.md` with the plain verdict first and `## Decisions`.
