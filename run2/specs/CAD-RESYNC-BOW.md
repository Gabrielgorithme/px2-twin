# CAD-RESYNC-BOW: the changed bow reaches the twin

## Why
BOW-EDITS-CAD, OTHER-EDGES-CAD and POSTS-SCREWS-CAD change limb clamps, lever, trigger, limb posts, body and screws: masses at the limb tips and the drawn parts.

## Inputs to use, not re-derive
- `docs/handoffs/BOW-EDITS-CAD.md`, `docs/handoffs/LIMBCLAMP-ONE.md` (shot with the lighter tips), `run2/specs/CAD-RESYNC-HANDLE.md` for the way of working

## Steps
1. All SolidWorks reads first, then "SolidWorks free" to COORDINATOR; work from the record.
2. Accept what the studies solved, re-stamp, new tip masses in a new preset. One shot and one dry fire: string, cable, axle and limb loads against the ones the parts were judged at; a part whose load grew is named with its new margin.
3. The twin shows the new parts; its look stays locked otherwise.

## Done when
cad_stale lists none of the changed parts, the loads table is in the handoff, pins changed are shown old against new.

## Size and budget
- Size: 3 agent-hours. Test budget: 20 min. Memory class: heavy. needs_sw: edit (12-29: only to get the SolidWorks on this PC, because Winder's doesn't answer; his files are opened read-only and none is saved). Audit tier hint: full

The finer checks left by earlier audits (12-28) went to BOW-FINER-CHECKS (12-29): use its numbers if it has merged, don't solve them here.

`Tensioner` also changes (TENSIONER-CHAMFER-CAD, Gabriel's chamfers): bring it in with the rest.
From TENSIONER-CHAMFER's audit (12-28): `docs/cad/CAD-RESYNC-MOUNT/effort_rows.py` and `effort_src.py` judge the Tensioner at the pocket corner (`tensioner_pocket_corner` and its fatigue row), a spot that is gone once the chamfered part is in. Move those rows to the rear corner (359 MPa at 5050 N), or the twin shows the old governing spot.

From BOW-EDITS-CAD's audit (passed, 12-28 22:13): `px2_twin/effort/rows.json`, `geometry.json` and `rows_hand.json` still describe the removed axle caps, the old axle figure (1696 MPa instead of 1652) and the lever's pivot as a 3x33 dowel. Replace the cap rows with a row for the solid clamp, or the twin judges parts that are gone and leaves out the clamp that carries the load. The figures are in `docs/handoffs/BOW-EDITS-CAD.md` and `docs/cad/BOW-EDITS-CAD/clamp_fe.json`.

HANDLE-LOOK-CAD (soft edges on the handle's bow piece and perhaps other handle parts) is read in here, after CAD-RESYNC-HANDLE brought in the handle itself.

## Takes over CAD-RESYNC-HANDLE's branch (coordinator, 12-29 01:40)
The handle's read-in is finished on branch `run2/CAD-RESYNC-HANDLE` but doesn't merge alone: five files the bow lost (mirrored clamp caps, spacers and their screws, nuts, washers) are sources of the same mesh-set and reference rows, and the merge check rightly refuses rows with missing sources. No exemption was given. So:
1. First step here: `git merge run2/CAD-RESYNC-HANDLE` into this branch, read its handoff, keep its results (224 other nodes identical, draw, latched force and bolt energy identical).
2. Then this task's own read. Done when no `waits_for` is left in `data/` (the old ones name CAD-RESYNC-HANDLE) and `merge_problems` is empty without any exemption.
3. The handoff covers both tasks; the full audit judges both. The coordinator closes CAD-RESYNC-HANDLE after this merge.

## Also in this read (12-29)
CARRIAGE-TAPE-CAD (thicker carriage plates, spacer 8.00, tape 0.30 on the outer plates only: see its handoff's section for this task), CARRIAGE-TOOTH-CAD (0.10 off the tooth), HANDLE-LIP-CAD (hook lip; right cam assembly in Preload read again).

## Stress pictures that fail their own check (found 12-29)
`tools/fe/test_fe.py::test_fe_field_demo_export` fails on main since CAD-RESYNC-MOUNT (3f596cd4); no run suite collects that file, so nobody saw it. The twin's `CableKnob` pictures (both knobs, three loads) show a peak 13.7 % off the solve and 2.2 mm from its place; the `RearLimbHolder` `_slip` pictures have the right value but the peak 1.7 mm off. Draw those parts' mesh finer where the stress peaks (as was done for the inner plates) or bring in BOW-FINER-CHECKS's fields, until the test passes unchanged. Look for its other causes too: the test stops at the first one.
