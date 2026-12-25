# FIELDS-TODAY: the stress pictures of the rear holder, sear and left trigger on today's shapes

## Why
CAD-RESYNC-LAST left these pictures marked "older shape", with no task to renew them (its audit, 12-25). A temporary mark needs a queued task that removes it (12-16).

## Inputs to use, not re-derive
- `docs/handoffs/CAD-RESYNC-LAST.md`; how it re-solved the cams and the limb clamp (`docs/cad/CAD-RESYNC-LAST/clamp_fields.py`), its STEP files of today's parts.
- The original solve of each picture: `data/fe_fields/manifest.d/`. Same load cases, material, friction and mesh rules. `tests/test_field_shape.py` `OLDER` lists the pictures.

## Lock lines
DESIGN_LOCK "Precision"; `run2/lock/0_rules_and_sources.md` for the loads (latched 408 N, design 600 N, dry fire 5050 N).

## Files
- Change: `data/fe_fields/` (new solves, `manifest.d/FIELDS-TODAY.json`), `tests/test_field_shape.py` and pins of the picture names, `docs/handoffs/FIELDS-TODAY.md`
- Must not change: CAD, loads, sims, allowables. Not the Tensioner and cable knob: CAD-RESYNC-MOUNT does those.

## Numeric rules
- Ledger #28 for the dry-fire picture; target u 0.85

## Steps
1. RearLimbHolder (2), Sear (latched), TriggerLeft: solve on today's STEP on Winder, in one batch.
2. Peak and its place, old against new, in one table; say what the shape change explains.
3. Drop the four marks; empty `OLDER` except the mount's three.

## Done when
`test_field_shape.py` passes with only the Tensioner and cable knob in `OLDER`, and the table is in the handoff.

## Size and budget
- Size: 1.5 agent-hours. Test budget: 15 min. Memory class: medium (solves on Winder). needs_sw: none. Audit tier hint: light

## Depends on
- CAD-RESYNC-LAST: today's shapes and the marks

## Out of scope; stop and park if
A stress over a limit that today's Effort rows don't already show.
