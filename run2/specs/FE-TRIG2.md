# Spec for FE-TRIG2: the trigger's release block, drawn finely enough for its field check

Added 2026-12-08 by the coordinator. Gabriel 12-08 chose to show FE-TRIG's release block field now with an
"approximate" tag, and to redraw its twin model later. Accuracy work comes after the animated FE. This task stays
held until the coordinator releases it, together with FE-MOVE2.

### Starting point (FE-TRIG handoff, `docs/handoffs/FE-TRIG.md`)
- The release block's twin model is coarse: only 10 of the 20 required check vertices coincide with FE nodes
  (they agree within 0.13 %).
- Peak: 160.8 MPa in the twin against 164.6 MPa in FE (-2.3 %), against a 1000 MPa limit.
- The field is registered with `"accuracy": {"level": "approximate", ...}`.

### Work
Give the release block's twin and display mesh enough vertices at the stressed region for the field check (the same
check and limit as FE-TRIG). Use the project's own mesh route (FE-DMESH display mesh or the twin export, whichever
FE-TRIG used). Re-export the field and nothing else.

### Acceptance
- The field check passes at its unchanged limit: at least 20 coinciding check vertices, and the peak within FE-TRIG's
  tolerance. On a fail, state it plainly with the numbers and stop with `needs_human`.
- The `accuracy` tag is removed on a pass.
- Other trigger fields are byte-identical. `docs/handoffs/FE-TRIG2.md` with `## Decisions`.
