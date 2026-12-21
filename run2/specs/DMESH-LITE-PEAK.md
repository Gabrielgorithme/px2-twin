# DMESH-LITE-PEAK: the phone version of a stress picture shows the real peak or says it reads low

## Why
FE-EXPORT decision 11 and MAINRED-1219: the light mesh keeps corner nodes only, so on a phone MidPlateV2 reads 102.3 of 115.26 MPa (-11 %), and another field 108.83 of 135.78.

## Inputs to use, not re-derive
- `tests/test_fe_dmesh.py:140-157` (checks the light peak only when it is a corner node); `docs/handoffs/FE-EXPORT.md` decision 11; the dmesh writer in `tools/fe`.

## Lock lines
DESIGN_LOCK "Gabriel's two rules" (caveats are a quiet marker explained on click, 12-13).

## Files
- Read: above
- Change: the dmesh writer or the viewer's marker, `tests/test_fe_dmesh.py`, `docs/handoffs/DMESH-LITE-PEAK.md`
- Must not change: solved fields; the full mesh; the colour scale; the default look

## Numeric rules
- None (display accuracy: 0.1 %)

## Steps
1. List every field whose light peak is more than 0.1 % under its governing peak. Output: table.
2. Add the governing mid-side node to the light level; where that breaks the display, a quiet marker that says on click how much it reads low. Output: which fields got which.
3. Extend the test to all fields. Output: it fails on today's MidPlateV2.

## Done when
Every light field shows its governing peak within 0.1 % or carries the marker; the size added is stated.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 20 min.
- Memory class: medium
- needs_sw: none
- Audit tier hint: light

## Depends on
- none

## Out of scope; stop and park if
The fix needs every field re-exported (over 30 min) or changes what the desktop shows: park with the size.
