# Audit PLATE-TRIM-CAD #1 — PASS
Run 2, 2027-01-01T11:22:13+01:00, branch `run2/PLATE-TRIM-CAD`.

The one blocker from round 1 is fixed, and I found nothing new that blocks.

- **Allowable:** `strength.py` now judges on `FATIGUE_7075_25K_MPA` = 338 MPa, which matches lock row 24. The old 369.8 stays only as part of the cache key for the existing solves, and the code says so.
- **Recomputed margins:** I recalculated all 16 u values from the stresses and they match `strength.json`. The governing one is 150.2 / 338 = 0.444. The stresses and FE keys did not change.
- **Handoff:** the Result, the Numbers table and the allowable line all carry the corrected values.
- **CAD:** the SHA-256 of the live `SliderBody_MidPlate2.SLDPRT` in OneDrive is 48588a54..., the same as in the snapshot.
- **Recorded facts:** the plate volume and mass and the `StopBlock98A` landing face and volume are all in the snapshot file they name.
- **Scope:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md` or the tests.

I did not open SolidWorks this round, because the changes since round 1 touch no CAD.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [],
  "summary": "Round 2: the allowable now comes from px2_twin/core/allowables.py (338 MPa, lock row 24). All 16 u values recomputed by hand from unchanged stresses and FE keys match strength.json (governing 150.2/338 = 0.444), and the handoff is corrected.\nThe live plate file's SHA-256 matches the snapshot, the recorded facts are in the files they name, and no protected file or test was touched; SolidWorks was not reopened since no CAD changed. PASS."
}
```
