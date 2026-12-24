# Audit DRYFIRE-SETTLE #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T11:28:51+01:00, branch `run2/DRYFIRE-SETTLE`.

I found no blocker. The change since the last attempt is one handoff line, and I checked that it is true. The dry-fire load, its band and the part figures match the result files.

- **The nine merge failures:** the merge log lists the nine named tests. I re-ran `tests/test_twin_consistency.py` on this branch: 7 failed and 10 passed, the same count. The branch only adds files under `docs/`, so it can't cause them. I did not re-run on a clean main. The builder's 8 of 8 failures there are its own report.
- **The load:** the peak rises 21 % from cord EA 222.5 to 340 kN (4351 to 5259 N). Force going with the square root of stiffness gives 24 % at most, less with other springs in series, so this makes physical sense.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Add the limb clamp cap's bore mouth to run2/specs/DRYFIRE-PARTS.md and its acceptance line in QUEUE.json. FOLLOW_UPS.md line 146 says 'clamp cap added to it', but the spec on main (3c9c7e19) and the working copy never mention the clamp or its cap; they cover only the Tensioner, knob lip, knob screw and cable. The cap keeps 0.289 / 0.278 % permanent strain on two meshes at axle 4750 N, over 0.1 % down to 2.4 mm deep, and is not among the marks Gabriel accepted. As queued, nobody fixes it before the parts are cut."},
    {"severity": "info", "text": "Recorded fact 3 names only parts_fe.json. The strains (0.4009 % and 0.2856 %) are there, but u 1.38 is the solved 1.315 at string 2500 N scaled to 2630 N, and the Tensioner's u 1.28 is a scaled estimate; both are in docs/dryfire/settle/parts.md and parts.json. The values are right, the source pointer is incomplete."},
    {"severity": "info", "text": "The handoff's 'Merge run of 09:35' line agrees with tests_failed_20261224_093530.txt (9 named failures). I reproduced the 7 in tests/test_twin_consistency.py on this branch. The run on a clean main is the builder's report; I did not repeat it."}
  ],
  "summary": "Diff since the last attempt is one handoff line: its 9 failures match the merge log, 7 reproduced here, and the branch adds only docs files. Loads 5050 (4620-5350), 2630, 4750 and 3920 N match runs.json with energy error under 0.1 %, strains match parts_fe.json, and the load's rise with cord stiffness (21 % against at most 24 % by hand) makes sense. PASS-WITH-NOTES."
}
```
