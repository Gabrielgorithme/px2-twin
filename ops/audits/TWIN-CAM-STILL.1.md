# Audit TWIN-CAM-STILL #1 — PASS-WITH-NOTES
Run 2, 2027-01-02T02:15:15+01:00, branch `run2/TWIN-CAM-STILL`.

The cams are fixed and I found no blocker.

- **Pose, by hand from the mesh holes:** the bore-to-post distance is 22.823 mm in both the mesh and the cam export. The angle comes out at 174.90 deg, as recorded.
- **Map:** a fresh run equals the committed map, and only the two cam entries differ from `main`.
- **Clearances:** I ran them on both maps and got the builder's numbers.
- **Cam outline:** made again, it is identical to the committed file.
- **Tests:** no existing test or threshold was changed. The one exception in the new test, the trigger in `px2_2026-12-14`, is older than this task and written down.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The clearance command in the handoff (string_clearance.py --build p2_sized) fails as written: it also needs --url or --payload. With a payload from the app's own timeline answer it gives the handoff's numbers."},
    {"severity": "info", "text": "KNOWN_STILL names the trigger of px2_2026-12-14 (p2_pick, 1.552 mm). It was already still in the committed map before this task, so no check is weakened. Making that map again with the tool now needs --allow-still trigger with a reason."},
    {"severity": "info", "text": "The string 1.29 mm into the BoltGuide front cradle on ring-down is the same with both cam poses. It is the known DRYFIRE-RING item (1.34 mm, contact not modelled), not caused by this task."}
  ],
  "summary": "Checked by hand from the mesh holes (bore to post 22.823 mm, angle 174.90 deg), a fresh map run equal to the committed one, the cam outline made again and identical, and the string and cable clearances run on both maps (right pose: cable 0.024 mm, no string clash with the cams; wrong pose: 3.32 and 1.29 mm, 16 groups).\nOnly the two cam entries changed in the map, the tool now refuses a part left still, the quick test covers the shown sets, and no existing test was weakened: pass."
}
```
