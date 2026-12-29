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
- Size: 3 agent-hours. Test budget: 20 min. Memory class: heavy. needs_sw: read. Audit tier hint: full

## Finer checks left by earlier audits (12-28)
- Knob screw (dry fire u 0.71), cable knob (0.65), rear limb holder (0.65 in the shot): one finer mesh of each governing spot, to confirm they stay under 0.85 (CAD-RESYNC-MOUNT).
- Lever let go at the click, crank and pivot holes (elastic u about 2 at 2708 N, an upper bound; about 1670 N with the body free, LEVER-LAND): the finer solve `pivot_cases.py closed:kick:0.3:0.2`, then its elastic-plastic case for arm and middle plate at both forces: how large is the lasting dent, does the hinge get loose after one slip? (BODY-PINS)
  Repeated snap-backs belong to that check: the hole must not open up shot after shot. Both hinge holes, the arm's and the middle plate's.

`Tensioner` also changes (TENSIONER-CHAMFER-CAD, Gabriel's chamfers): bring it in with the rest.
From TENSIONER-CHAMFER's audit (12-28): `docs/cad/CAD-RESYNC-MOUNT/effort_rows.py` and `effort_src.py` judge the Tensioner at the pocket corner (`tensioner_pocket_corner` and its fatigue row), a spot that is gone once the chamfered part is in. Move those rows to the rear corner (359 MPa at 5050 N), or the twin shows the old governing spot.

From BOW-EDITS-CAD's audit (passed, 12-28 22:13): `px2_twin/effort/rows.json`, `geometry.json` and `rows_hand.json` still describe the removed axle caps, the old axle figure (1696 MPa instead of 1652) and the lever's pivot as a 3x33 dowel. Replace the cap rows with a row for the solid clamp, or the twin judges parts that are gone and leaves out the clamp that carries the load. The figures are in `docs/handoffs/BOW-EDITS-CAD.md` and `docs/cad/BOW-EDITS-CAD/clamp_fe.json`.

HANDLE-LOOK-CAD (soft edges on the handle's bow piece and perhaps other handle parts) is read in here, after CAD-RESYNC-HANDLE brought in the handle itself.

## Remove the temporary exemption (coordinator, 12-29)
CAD-RESYNC-HANDLE merges with the bow's own parts still behind their CAD (BOW-EDITS-CAD, OTHER-EDGES-CAD and POSTS-SCREWS-CAD changed them; this task reads them in). For that, rows in `data/cad_sync/` carry `waits_for: CAD-RESYNC-BOW`, for the bow files named there only. Read the parts in, then delete every one. Done when `git grep waits_for -- data` is empty and `merge_problems` is empty for your branch without any exemption.
