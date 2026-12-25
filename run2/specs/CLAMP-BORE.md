# CLAMP-BORE: the limb clamp's axle bore in a dry fire, solved properly at the end of the axle

## Why
DRYFIRE-GAINS' audit (12-23, follow-up): the elastic-plastic solve of the clamp has 5-9 % permanent strain in a ring on the bore wall at the axle's end (one node 42 %), over 1 % down to 0.7 mm; the handoff had said 1.8 %. The auditor judged it crushing at a sharp contact edge, not cracking. It is one mesh, session 1's shape, and an axle end drawn sharp. "One accidental dry fire with no yield" is Gabriel's real limit, and his 12-23 answer covers only the slot face, not this spot. So: how big is this mark really, and does a cheap shape take it away?

## Inputs to use, not re-derive
- `docs/handoffs/DRYFIRE-GAINS.md`, `docs/dryfire/gains/` (`clamp_ep.py`, `clamp_shift.py`, `clamp_ep.json`), field `d2489a8451a865a7`; today's clamp as saved in his CAD (limb slot 0.10 mm further out, all four configurations).
- `docs/handoffs/DRY-FIX.md`: the known pressed mark and the 3.5 % break criterion (`assumed`).
- Axle: Ø6 x 25 needle roller (P17). Real ones have rounded or chamfered ends: take the size from a sourced sheet (ISO 3096 / DIN 5402), else assume and say so.

## Lock lines
Ledger #23, #24, #26, #28; `run2/lock/2_build.md` "Dry fire" and "Limb clamps in a dry fire (Gabriel 12-23)".

## Files
- Read: above
- Change: `docs/dryfire/clamp_bore/`, `docs/cards/CLAMP-BORE.png`, `docs/handoffs/CLAMP-BORE.md`; his CAD only as step 4 allows
- Must not change: any limit; the limb slot, the axle's line, the bought axle

## Numeric rules
- Yield 460 MPa, cable 3481 N (axle 4534.5 N). Permanent strain on two densities at the bore wall; mark a sharp-corner value as such.
- Compression and tension apart: crushing under the axle's end is a mark, tension with permanent strain is a crack risk.

## Steps
1. Same case, today's shape, the axle with its real end round and the bore fit as built. Output: permanent strain against depth over the whole bore wall, and where it is in tension.
2. What it does to the bow: how far the axle moves or tilts for good (mm, mrad), whether it still slides out, what a second dry fire adds.
3. If it still yields: at most three cheap shapes, within his tools (bore mouth round or relief, bore a little deeper than the axle's end, more metal beside it). Output: old against new in the same model.
4. A shape that clearly helps, is not harder to machine and moves no other part: apply it to all four clamps (`LimbClamp` with `Lower`, `MirrorLimbClamp` with its second configuration), backup first, 0 rebuild errors (Gabriel 12-21). Otherwise the CAD stays as it is.
5. If a mark stays that is more than a surface mark: `needs_human` with one simple picture. It is not covered by his acceptance of the slot face.

## Done when
The size of the mark is known on two densities with the real axle end, and it is either gone, reduced in his CAD, or put to Gabriel in plain words.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 5 min.
- Memory class: light on this PC: every solve on Winder through `tools/fe`, each under about 10 GB
- needs_sw: edit
- Audit tier hint: full

## Depends on
- DRYFIRE-GAINS: today's clamp and its solve route.

## Out of scope; stop and park if
Other parts, the cams, a new axle or bearing. More than three shapes.
