# BOW-FIELDS: the last 16 stress pictures on today's shapes

## Why
After CAD-RESYNC-BOW, 16 of the twin's 91 stress pictures are of the shape before 12-28 and say so on the page: cams, outer plates (latched), arms, middle arms, spacer, sear, trigger halves. One spot is also open: the lever pivot's bore edge reads 402 MPa, u 0.87 at one node at the rear stop.

## Inputs to use, not re-derive
- `docs/handoffs/CAD-RESYNC-BOW.md` (Next steps, "Where the 91 pictures stand"), new STEPs in `docs/cad/CAD-RESYNC-BOW/steps/`; the study behind each picture (`data/fe_fields/manifest.d/`), its loads and constraints; `docs/handoffs/BOW-FINER-CHECKS.md` for the hinge

## Steps
1. Look for finished solves on today's shape first (SMALL-EDITS-CAD, BOW-EDITS-CAD, OTHER-EDGES-CAD, BODY-PINS), map those.
2. Solve the rest on Winder with the study's own set-up: arms and middle arms first, then trigger halves, sear, outer plates, spacer, cams. Two meshes only where u is 0.6 or more. If SHOT-SWING has merged, use its load for the cam post.
3. The pivot's bore edge: finer mesh there; is 0.87 real, a contact-edge spike, or the pin's edge pressing? If real and over 0.85, a small shape cure as a proposal (an edge round inside the bore's mouth, for example), not drawn.
4. Swap the pictures, archive the old, take the parts off the "older shape" list.

## Done when
No picture is marked "older shape", the pivot has its answer, `tools/fe/test_fe.py` and the field tests pass unchanged but for that list.

## Size and budget
- Size: 4 agent-hours. Test budget: 15 min. Memory class: medium. needs_sw: none. Audit tier hint: quick

## Out of scope; stop and park if
A part comes out over 0.85 on its new shape: finish the numbers, name it first in the handoff.
