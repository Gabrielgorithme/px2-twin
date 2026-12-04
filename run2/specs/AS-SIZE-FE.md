# Spec for AS-SIZE-FE: check AS-SIZE's hand sizing against 3D FE, part by part

Added 2026-12-04 05:45 by the coordinator.

## Why
AS-SIZE sized the parts for the after-shot loads and dry fire with hand checks. On the Tensioner its flat "ear root" check gave 123 MPa (margin 2.25, audited). The converged 3D FE in TENS-ROOT gave **633 MPa (margin 0.44)**: the hand model missed a thin S-shaped root. AS-SIZE also sized the CableKnob and its screw, the limb tip clamp, the axle bores and the cam posts in 7075. Gabriel's goal is a twin where every simulation is correct, and DESIGN_LOCK §21 asks that one dry fire cause no yield.

## Work
For each part AS-SIZE sized (`docs/handoffs/AS-SIZE.md`), except the Tensioner (TENS-ROOT2 has it):
1. Say whether the governing section is simple enough that the hand check is reliable: a plain beam, pin or bolt in shear and bending, bearing. Give the reason. If yes, confirm it with one quick cross-check and move on.
2. If not (a curved, stepped or thin 3D shape, a notch, a load off the section's plane), run a quick 3D FE of that region. Use TENS-ROOT's method (`docs/tens_root/root_fe.py`), at the same loads as AS-SIZE: 154 gr shot at E40, rear stop, dry fire at the cam's EA limit. One local refinement shows convergence (< 5 % on the last halving).
3. A table: part, section, AS-SIZE value, FE value, ratio, margin before and after, verdict (holds, or fails by how much).
4. For any part that fails: the plain finding, the fix direction (material, section, radius), and a list for a follow-up task. Don't redesign here.

**Cam posts:** AS-SIZE already used FE (scaled). Check only that the scaling still holds at the drawn R0.2 roots (TENS-OPT's dry-fire table).

## Time and memory
- Write `docs/handoffs/AS-SIZE-FE.md` after the first part and update it as you go.
- At most 8 FE runs per session, each under about 3 GB.

## Output
`docs/handoffs/AS-SIZE-FE.md` (the table, the findings, `## Decisions`). Scripts and results go in `docs/as_size_fe/`.
