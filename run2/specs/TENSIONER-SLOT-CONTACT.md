# TENSIONER-SLOT-CONTACT: the stress at the Tensioner's knob slot is a number from a contact model, not a masked spot

## Why
TENSIONER-RESOLVE audit note (12-21): the wing peak sits exactly on the 4.5 mm exclusion radius round the knob axis, so the mask sets it. Inside the mask the slot edge reads 166 MPa/kN, which is 517 MPa at the dry-fire true peak (yield 460). It has to be settled before a dry-fire verdict.

## Inputs to use, not re-derive
- `docs/handoffs/TENSIONER-RESOLVE.md` (load model: cosine bearing plus flange couple, arm 5.8 mm), `docs/tens_resolve/patches.json`.
- The STEP and mesh recipe of TENSIONER-FILLET-REJUDGE.
- AS-SIZE's bearing hand check: `docs/as_size/hand_checks.json`.

## Lock lines
DESIGN_LOCK "Precision"; `run2/lock/2_build.md` (search "CableKnob").

## Files
- Read: above
- Change: `docs/tens_resolve/slot_contact/` (new), `docs/handoffs/TENSIONER-SLOT-CONTACT.md`
- Must not change: CAD; the earlier results files; any allowable

## Numeric rules
- Ledger #24, real limit: 7075-T6 yield 460 MPa (one-off loads), fatigue 338 MPa (25 000 cycles)
- Ledger #28, real limit: one dry fire, no yield and no fracture; its load case waits for Gabriel (G3)
- Ledger #9, guideline: 7075 bearing pressure 250 MPa

## Steps
1. Model the knob shank and flange in contact with the slot and wing face (CalculiX on Winder, friction and preload stated as assumed). Output: model description and node count under the 3 GB guard.
2. Solve at the shot and the dry-fire true peak loads (Ts from `docs/tens_resolve/loads.json`), two densities at the slot edge. Output: peak stress, contact pressure, and yielded zone size if any.
3. Compare with the masked linear value. Output: one line saying whether 166 MPa/kN is an artefact of the load model.

## Done when
The slot edge has a contact-model stress at both loads, labelled, converged or with its reason; the masked wing value is confirmed or replaced.

## Size and budget
- Size: 1.25 agent-hours.
- Test budget: 10 min.
- Memory class: heavy
- needs_sw: none
- Audit tier hint: full

## Depends on
- TENSIONER-FILLET-REJUDGE: solves on the STEP that task exports from his changed part.

## Out of scope; stop and park if
u above 0.85 at the shot, or yield through more than a local spot in the dry fire: park with a picture. No CAD change.
