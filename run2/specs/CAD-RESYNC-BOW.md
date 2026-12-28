# CAD-RESYNC-BOW: the changed bow reaches the twin

## Why
BOW-EDITS-CAD changes limb clamps, limb posts, body and screws: masses at the limb tips and the drawn parts.

## Inputs to use, not re-derive
- `docs/handoffs/BOW-EDITS-CAD.md`, `docs/handoffs/LIMBCLAMP-ONE.md` (shot with the lighter tips), `run2/specs/CAD-RESYNC-HANDLE.md` for the way of working

## Steps
1. All SolidWorks reads first, then "SolidWorks free" to COORDINATOR; work from the record.
2. Accept what the studies solved, re-stamp, new tip masses in a new preset. One shot and one dry fire: string, cable, axle and limb loads against the ones the parts were judged at; a part whose load grew is named with its new margin.
3. The twin shows the new parts; its look stays locked otherwise.

## Done when
cad_stale lists none of the changed parts, the loads table is in the handoff, pins changed are shown old against new.

## Size and budget
- Size: 3 agent-hours. Test budget: 20 min. Memory class: heavy. needs_sw: read. Audit tier hint: full
