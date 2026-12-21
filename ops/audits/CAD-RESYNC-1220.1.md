# Audit CAD-RESYNC-1220 #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T10:02:38+01:00, branch `run2/CAD-RESYNC-1220`.

I re-checked the branch, which was mainly the session 4 merge fix on top of the earlier audited work. I found nothing that would give a wrong part, a wrong number or an unsafe mechanism. Verdict: PASS-WITH-NOTES.

- **Protected paths:** the full diff against main touches nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`, and no SolidWorks files. The task only reads and exports CAD, so there was no rebuild, mates, backup zip or change log to check.
- **The 840 → 1131 test pin:** I read the two MidPlateV2 field files directly. Both carry `fe_key` f0ecc4a2, a FIX0 held set of 1131 FE nodes, and exactly 1131 held display-mesh vertices. The test's logic is unchanged, so the new value comes from the re-solve and nothing was loosened.
- **Governing peak:** 134.77 / 455 = 0.2962, which matches the stored u. The mirror plate's peak sits at the same point with y negated.
- **Cam check (`docs/fe/cam/results.json`):** only the mesh-side numbers moved (mesh set, hash, vertex counts, a 0.006 mm³ volume change, mirror p95 distance). Every number from the CAD and STEP files is unchanged, and the mirror check still passes, measured on the new mesh.
- **Tests outside the targeted list:** `tests/test_fe_cam.py` and the held-node test in `test_fe_tex.py`, the two that failed at the merge run, now pass (7 passed).
- **Stale list:** `cad_stale --json` lists only `data/cad_sync/reference.json`. That one is expected, because it refreshes only when the coordinator runs the accept commands.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "cad_stale still lists data/cad_sync/reference.json as stale. This is by design: it refreshes only when the coordinator runs the accept and pending --close commands the builder wrote, which the builder must never run. The coordinator should run cad_stale again afterwards.",
    "Gabriel's CAD inventory went from 301 to 302 files because cad_sync added its own export STEP/PX2_2026-12-21.STEP. No existing file's hash changed, so 'identical' holds only in that loose sense, as in earlier resyncs.",
    "The MidPlateV2 governing peak (134.77 MPa) is still the unconverged singular corner at the groove edge (+14 % on the last halving). An unmasked value of 196.7 MPa near the held rear hole (u 0.53) sits outside peak_in. Both are reported openly and neither is near a limit, but the twin's colour scale follows a value that depends on the mesh.",
    "The comment in test_fe_tex.py now records the FIX0 node history (948 -> 840 -> 1131), which is good for traceability. The one-line note in GPU-3's handoff that it cites is still the 948/840 version."
  ],
  "summary": "Checked the latest delta (FIX0 pin 840 -> 1131 against both MidPlateV2 field files: 1131 FE nodes = 1131 display vertices on both plates, f0ecc4a2; the cam GLB-only changes with the mirror still verified), the governing u by hand (134.77/455 = 0.2962), no protected paths or SolidWorks files changed, the two merge-failure tests passing (7 passed) and cad_stale showing only the expected reference row. Nothing gives a wrong part, number or unsafe mechanism: PASS-WITH-NOTES."
}
```
