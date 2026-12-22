"""The one 7075-T6 allowable of the whole build (Gabriel 12-21: "pick a realistic value and stick to it for the whole
build"). Every sim, effort row, FE export and verdict script that judges a 7075-T6 part reads it here.

- Yield 460 MPa: the standard's guaranteed minimum Rp0.2 for 6-50 mm plate (EN 485 / GB/T 3880 / ASTM B209).
- Fatigue 338 MPa: largest stress of a 0 -> max cycle at 25 000 cycles, 369.8 x 460 / 503 (the old value was built on
  a typical 503 MPa yield; fatigue strength follows yield, linear scaling assumed).

Source: docs/audit_next_run/material_7075.md; run2/lock/0_rules_and_sources.md row 24. Both are `assumed` until a
measured or certified value replaces them. No import here: tools/fe reads it too, also on Winder.
"""

SY_7075_MPA = 460.0
FATIGUE_7075_25K_MPA = 338.0

SHEAR_7075_MPA = round(0.577 * SY_7075_MPA, 3)            # 265.42, the AS-SIZE convention
LINE_CONTACT_7075_MPA = 768.0                             # 1.67 Sy: first yield under a line contact (STR-08 method)
SHAKEDOWN_7075_MPA = 1062.0                               # 2.309 Sy: release block, repeated line contact (TRIG-NOBLOCK)

SY_7075_NAME = "7075-T6 Sy 460 MPa"
