# Spec for LIMB-CROWN: a gentler retainer crown, so the limb's compression face under it holds 0.77 %

Added 2026-12-11 by the coordinator. LIMB-ROOT (`docs/handoffs/LIMB-ROOT.md`) found the following on Gabriel's
current retainer (sketch R40, but the Fillet2 5.0/1.0 blend leaves a local R13–16 where the limb lands):
- the limb's compression face under the crown reaches 0.99 % at full draw and 1.02 % at the rear stop (simulated,
  converged);
- the contact pressure is 72 MPa;
- the interlaminar shear under the contact is 21–24 MPa.

**DESIGN_LOCK section 2 (coordinator decision 12-11, by Gabriel's delegation)** sets the criteria:
- the 0.77 % limit applies to that local squeeze at full draw;
- shear under the contact is ≤ 15 MPa;
- the rear-stop peak is reported, WARN only.

The TPU cushion is pre-squeezed by design (Gabriel 12-11).

## 1. Options, in LIMB-ROOT's 2D CalculiX model (local; reuse its deck, `docs/fe/limb/` and section 2)
Find the simplest crown that passes every criterion below. Try them in this order:
- **(a) One larger radius over the whole crown face**, with only small edge breaks. Sweep the radius. STR-08 found
  that R80/R100 rolled onto the blend on the old face (`docs/strings/clamp_edge.md`), so state the contact position
  and the slope margin for each radius, and say whether the face must widen (and whether it can, in the holder).
- **(b) A rocker profile following the limb's deflected curvature** near full draw (a compound curve or a few
  tangent arcs, lines and arcs only), which spreads the contact over several mm.
- **(c) A thin interlayer pad** on the crown (e.g. 0.5–1 mm PU 90–95A, or UHMW-PE tape), only if (a) and (b) can't
  pass. Its creep and wear are `assumed`; say so.

Criteria at brace, full draw, rear stop and shot (E 35 nominal, E 40, and the material range LIMB-ROOT used):
- compression-face strain under the contact ≤ 0.77 % at full draw (rear stop reported, WARN);
- tension face ≤ 0.77 % at full draw;
- interlaminar shear ≤ 15 MPa;
- the limb stays on the smooth crown with ≥ 2° of slope to spare at every state;
- the root preload stays as intended (the 0.35 crown share); state it;
- the cushion is modelled as preloaded. Report its force and the overlap the CAD really has against DESIGN_LOCK's
  0.50 mm. If the cushion changes any limb number by more than 0.02 points, say so.

Also state the twin's draw force, stored energy and bolt speed before and after (simulated). A crown change can move
the effective free length.

## 2. CAD (`needs_sw`, DESIGN_LOCK section 6 in full)
- Edit the original sketch and fillet of `TopCylLimbRetainer` and `BottomCylLimbRetainer` (their stock part, if they
  derive from `CylLimbRetainerStock`) to the chosen crown.
- Fully defined, design-intent dimensions, 6061-T6 as now.
- Machinable: say how Gabriel cuts the profile (lathe or mill) and the tool it needs.
- Backup first, zero rebuild errors, `inventory_diff` explained, new snapshot.
- Re-read the drawn crown from the CAD and re-run the 2D model on what was drawn.

## 3. Twin
- Regenerate LIMB-ROOT's fields under `data/fe_fields/limb_root` (same format) for the new crown, so the twin's root
  display (LIMB-ROOT-TWIN) follows.
- If LIMB-ROOT-TWIN has already merged, check that the twin shows the new peak.

## Acceptance
- An options table with every criterion per option.
- The chosen crown drawn in the CAD, with its re-run on the drawn geometry passing.
- The cushion overlap stated.
- Draw force, energy and speed before and after.
- Fields regenerated.
- `docs/handoffs/LIMB-CROWN.md` with `## Decisions`, and the plain verdict first.
