# ARMSPACER-FIELD: the hand bar's stress colours on today's bar

## Why
`ArmSpacer` still shows a field solved before the bar was shortened by 1.4 mm; the page marks it "older shape", and `tests/test_field_shape.py` carries an exception that names this task.

## Inputs to use, not re-derive
- `docs/handoffs/TRIGGER-FIELD.md`; `tests/test_field_shape.py`, `field_shapes.json`; the study behind `data/fe_fields/ArmSpacer/hand_peak_E40_cock`; TENSIONER-FIELD's handoff for how an old field is archived.

## Lock lines
DESIGN_LOCK "Precision (Gabriel 12-21)": one mesh, u is about 0.01.

## Files
- Change: that study's input and output, `data/fe_fields/ArmSpacer/`, its manifest entry, the exception, `docs/handoffs/ARMSPACER-FIELD.md`
- Must not change: any other field, loads, limits, the look

## Numeric rules
None new.

## Steps
1. Same load, today's shape. Output: peak old against new.
2. Export, old field archived, exception removed. Output: the shape test passes without it.

## Done when
No field on the page is from an older shape, and the test has no exception.

## Size and budget
- Size: 0.5 agent-hours.
- Test budget: 10 min.
- Memory class: light
- Audit tier hint: light

## Depends on
- TRIGGER-FIELD: the shape test and its exception.

## Out of scope; stop and park if
The bar's shape in his CAD changed again.
