# TRIGGER-FIELD: the twin's trigger stresses come from today's trigger parts

## Why
CAD-RESYNC-NEXT's auditor, 12-22: the fields of TriggerLeft, TriggerRight and TriggerReleaseBlock are solves of the shapes before TRIG-STOP-TRIM and TRIG-SELFHOLD, laid on the new meshes, and no test catches it. The block's contact is its governing margin (u 0.84 by hand at 600 N with the R4 face).

## Inputs to use, not re-derive
- CAD-RESYNC-NEXT's handoff and mesh set; TRIG-SELFHOLD's and TRIG-CHEEK-REJUDGE's solves and load cases; `docs/fe/CALCULIX.md`.

## Lock lines
DESIGN_LOCK "Precision", rule 1, rule 2 (look locked); `lock/3_trigger.md`.

## Files
- Change: `data/fe_fields/Trigger*/`, `data/fe_fields/manifest.d/TRIGGER-FIELD.json`, one test, `docs/handoffs/TRIGGER-FIELD.md`
- Must not change: his CAD, limits, colour scale, other parts' fields

## Numeric rules
- Ledger #23, #24 (460 yield, 338 fatigue).

## Steps
1. Which of the three parts' solves exist for today's shape. Output: part / solve / shape hash.
2. Solve what is missing at the same load cases (600 N strength case; latched 331 N), block contact at two densities. Output: MPa, u, old beside new.
3. Export; superseded fields to `_archive/`. Output: manifest entry.
   Until a part's field is of today's shape, the twin's quiet marker says "older shape" on it: PlateSliderV3_M too (0.38 mm off; its newer solve 4187590c626daff2 is not registered: register it here). Output: parts marked, parts done.
4. A test that a field's source shape is the part now shown (volume or hash), for every part, listing today's exceptions with the task that ends each. Output: the list.

## Done when
The three parts show solves of today's shapes and the new test catches the next stale one.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 20 min.
- Memory class: medium
- Audit tier hint: full

## Depends on
- CAD-RESYNC-NEXT: the meshes. TENSIONER-FIELD: same export code and manifest.

## Out of scope; stop and park if
A part is over 0.85 with today's shape: report, geometry in its own task.
