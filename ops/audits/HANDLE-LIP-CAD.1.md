# Audit HANDLE-LIP-CAD #1 — PASS
Run 2, 2026-12-29T13:30:47+01:00, branch `run2/HANDLE-LIP-CAD`.

I found no blockers. I checked the saved CAD files, the solve and the records independently, and everything I read matches the builder's claims.

The "previous round" box should be empty on round 1, but it held the tail of a finished PASS audit. I did not use it as evidence; every result below comes from my own checks unless a note says otherwise.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The audit prompt's 'Previous round' box, meant to be empty on round 1, held the end of a finished PASS audit. I did not use it as evidence. The orchestrator's prompt filling is worth a look."},
    {"severity": "info", "text": "The solve of the saved hook has one mesh at u 0.75. The same lip form on two meshes gives 352 and 344 MPa at the lip and 349 and 349 at the key. The saved lip is within 0.0041 mm of that form, so the result is supported. The label 'simulated, one density' is right."},
    {"severity": "info", "text": "With the handle down, HandleMiddle overlaps each grip half by 0.914 mm3. The task only removed metal from HandleMiddle (new minus old is zero), so it did not create this. The handoff discloses it."},
    {"severity": "info", "text": "The cam proof scripts leave A. Slider-1 out of their error list. I read PX2 without that filter: no errors in Preload or Load."},
    {"severity": "info", "text": "Taken from the builder's records, not repeated: the old key gap of 0.039 mm, the edit test on the copy, the cam push tests, the three saves with reopening, and the before/after hash lists (I compared the two lists for the five CAD folders: only PX2 and HandleMiddle differ)."}
  ],
  "summary": "Read-only on the live files: HandleMiddle and PX2 hashes match the snapshot, NutV2 is the frozen one, the backup zip is good and holds the old files; 0 errors in HandleMiddle, A. Handles (Down, Folded) and PX2 (Preload, Load); new cam mates active in Preload only, right cam at the recorded place, key gap 0.044 mm, sketches yes/yes, no patches.\nMy own STEP export is within 0.0041 mm of the solved lip, adds no metal to the old part (so no gap of the key's travel shrinks) and has zero volume difference from the STEP used in the solve; 346/460 = 0.75 matches seat.json: PASS."
}
```
