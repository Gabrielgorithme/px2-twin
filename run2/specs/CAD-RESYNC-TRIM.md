# CAD-RESYNC-TRIM: the trimmed plate and his stop block fillets reach the twin

## Why
PLATE-TRIM-CAD changes `SliderBody_MidPlate2`, and Gabriel added 0.2 mm fillets to `StopBlock98A` on 1 January 2027. The twin shows both in their old shape.

## Inputs to use, not re-derive
- `docs/handoffs/PLATE-TRIM-CAD.md`; `docs/handoffs/CAD-RESYNC-KNOB.md` (how the last read was done).

## Steps
1. One read of the bow, refusals closed, new mesh set, masses. He saved most files again on 1 January at 10:21: same shape, new hash is expected; list any shape change that is not the plate or the stop block.
2. Stress pictures and Effort rows of the two parts on the saved shape: kept where the change is away from the load, solved again where it is not (the block's landing face, the plate's rear).
3. Tests that pin these parts pass, or have their pins shown old against new.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 2 agent-hours. Test budget: 20 min. Memory class: heavy. needs_sw: edit. Audit tier hint: full.

## Depends on
- PLATE-TRIM-CAD (the saved plate)

## Out of scope; stop and park if
New studies. A shape change that nobody made on purpose.
