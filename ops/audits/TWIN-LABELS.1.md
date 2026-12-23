# Audit TWIN-LABELS #1 — PASS
Run 2, 2026-12-22T21:28:38+01:00, branch `run2/TWIN-LABELS`.

TWIN-LABELS passes: I found no blockers, and the main numbers hold up by hand.

- **Dowel rows:** the FE reaction on the half model is 17.17 N, so 34.3 N on the dowel, 8.2 % of N_st. By hand, bearing is about 17.2 MPa, double shear is 34.34 / 1.571 = 21.9 MPa, and bending is 32 × 17.17 × 0.625 / π = 109 MPa. These match the three new rows.
- **Limits and references:** allowables are unchanged, and the old rows are kept as inactive references.
- **Flagged test edit:** the change in `test_toy_lever.py` is not a weakening. The force tolerance is still 1e-12. The gauge text must now say 120 N, must not say 150 N, and the note must name both numbers.
- **Sear entry in `KNOWN_RED`:** it stays with a sound reason. The drift test compares dated presets with the 12-01 CAD snapshot, not the live builds.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "Stale 4140 sear wording remains outside the three live builds: the comment at tools/mesh_pipeline.py:74 ('Sear = 4140 steel') and the inertia source text at data/twin/builds/p2_sized_sear_stop.json:468 ('5.56 g 4140 sear', old silhouette). Neither is the build's material label. I did not check what the inertia value feeds."},
    {"severity": "info", "text": "The seated dowel rows assume a turning roller (friction 0.05). With a seized roller (0.30, 139 N on the dowel) the hand bending formula still reads only u 0.30, so the dowel passes at either friction. The seized-roller concern for the cheek (u 1.05) is already recorded by TRIG-CHEEK-REJUDGE."}
  ],
  "summary": "Read the whole diff; recomputed the dowel load (2 x 17.17 = 34.3 N) and the bearing, shear and bending stresses by hand (17.2 / 21.9 / 109 MPa, all matching); ran test_effort.py (224 passed). The flagged gauge test is not weakened (120 N required, 150 N excluded, tolerance unchanged).\nThe three live builds say 7075-T6, the 150 N model cap is unchanged, the KNOWN_RED sear entry has a valid written reason, and no protected file is touched: PASS."
}
```
