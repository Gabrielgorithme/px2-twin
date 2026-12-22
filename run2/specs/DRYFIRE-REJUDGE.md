# DRYFIRE-REJUDGE: every part's dry-fire margin is known at the real cord's load and at the old EA 1200 load, in one table for Gabriel

## Why
Rules ledger #28 (12-21): the dry-fire rule was judged at a cord stiffness the build does not have. This table is what Gabriel needs to choose the load case (G3).

## Inputs to use, not re-derive
- Loads: DRYFIRE-EA-LOAD's JSON.
- Normal shot: TENSIONER-RESOLVE's 190 gr load (Ts 1348.7 N) was run at limb E 35, not E 37 (`docs/tens_resolve/loads.py`; audit note of DRYFIRE-EA-LOAD). Recompute it at E 37 and restate the Tensioner's fatigue u, old -> new.
- Tensioner: TENSIONER-FILLET-REJUDGE (body, root 134.5 MPa/kN with his 12-21 fillet; its rows used lower scaled loads than DRYFIRE-EA-LOAD's true peaks) and TENSIONER-SLOT-CONTACT (knob slot).
- Other parts: `docs/margin_sweep/REPORT.md`, `docs/as_size/hand_checks.json`, `docs/handoffs/{DRY-FIX,FE-RISER,FE-CAM,BOW-PAPER}.md`. RearLimbHolder and limb retainers are 6061-T6 (276 MPa).
- M4 riser screws (TENSIONER-RESOLVE): they slip at the true peak for every grade (2348 N against 1352 N friction for 12.9), then shear margin 2.37 / 2.03 / 1.38 for 12.9 / 10.9 / 8.8 (assumed).

- Cam, dry fire (ALLOWABLE-7075 audit): judge every cam row against its margin of 1.3 on the cam in his CAD. On the old rows: post root 1.21 and lobe 1.26 at EA 270, post lug 1.27 at EA 300, H1 root 1.17 at EA 270.
- Cam, normal 190 gr shot (ALLOWABLE-7075, 338 MPa fatigue): the cam in his CAD is at u 0.955 (Ts 1348.7 N) or 0.994 (1404.3 N), over the 0.85 target and close to the limit. Settle which load is right at limb E 37 and give the one number, with where it peaks (`docs/cam_floor/`). If it stays over 0.85, list in the handoff what geometry he can mill would bring it down and by how much: the coordinator queues it, it is not a question.

## Lock lines
`run2/lock/2_build.md` (search "Dry fire", "Riser"); `run2/lock/4_carriage.md` if a carriage part appears.

## Files
- Read: above; the shopping list for the M4 grade bought
- Change: `docs/dryfire/rejudge/` (new), `docs/cards/DRYFIRE-REJUDGE.png`, `docs/handoffs/DRYFIRE-REJUDGE.md`
- Must not change: the lock's load case; any allowable; earlier results

## Numeric rules
- Ledger #28, real limit: one dry fire, no yield and no fracture; its load case waits for Gabriel (G3)
- Ledger #24, real limit: 7075-T6 yield 460 MPa (one-off loads), fatigue 338 MPa (25 000 cycles)
- Ledger #23, design target: u <= 0.85 (u < 1 is the fail line)
- Ledger #26: cam margin >= 1.3 (kept for the part hardest to remake)

## Steps
1. Table per part (cam post root, cam H1 boss, Tensioner, cable knob and its screws, limb clamp, RearLimbHolder, risers): stress and u at the build's own cord (EA 222.5, and x factor), at EA 272 x factor and at EA 1200, with the geometry each number was solved on. A stale geometry is marked, not hidden.
2. Rescale linear results; mark each contact or slip case where scaling does not hold.
3. M4 mount: grade in the shopping list, bearing in the hole after slip. Output: margin at both loads.
4. One bar picture, u per part at both loads, plain part names, no codes.

## Done when
Every listed part has u at both loads with its label and geometry date, and the picture is readable without a glossary.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 5 min.
- Memory class: light
- needs_sw: none
- Audit tier hint: full

## Depends on
- TENSIONER-CORNER: the Tensioner's final corner.
- DRYFIRE-EA-LOAD: its loads.
- TENSIONER-FILLET-REJUDGE: the Tensioner rows on his current part.
- TENSIONER-SLOT-CONTACT: the knob-slot number the verdict needs.

## Out of scope; stop and park if
Ends with the G3 question: park (`needs_human`) with the table, the picture and two options (the real cord with the sourced allowance, recommended; or EA 1200 kN). The Tensioner's corner is being reshaped without asking (TENSIONER-CORNER, his standing rule): judge the new shape. Do not change the lock.
