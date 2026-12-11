# Spec for LIMB-ROOT-TWIN: put LIMB-ROOT's solved root and tip on the twin

Added 2026-12-11 by the coordinator, the follow-up to LIMB-ROOT (Gabriel approved the plan: "Queue as above").
- Replace FE-LIMB's magenta mask at the limb root (inside the holder) and tip (inside the LimbClamp) with LIMB-ROOT's
  solved 2D field (`data/fe_fields/`). Show it across the width as the 2D model defines it, posed with the limb at every
  frame, and labelled with what it is (a 2D section result, its material range).
- Limbs in the mesh view (VIEW-MESH / TWIN-GAB4): draw LIMB-ROOT's real 2D element edges at the root and tip, and the
  beam's element divisions along the free length as section lines. Use the same toggle and colours as the other parts.
- Look lock (DESIGN_LOCK section 1): Gabriel asked for the root to be shown. Nothing else changes, and the colour scale
  is the one TWIN-GAB4 left (display allowable 0.78 % on the limbs).
- Numbers: the drawn root/tip peak vs LIMB-ROOT's tables at each state (exact), frame time before/after, no budget
  loosened.
- `docs/handoffs/LIMB-ROOT-TWIN.md` with `## Decisions`.
