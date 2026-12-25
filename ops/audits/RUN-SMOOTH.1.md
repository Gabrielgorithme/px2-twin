# Audit RUN-SMOOTH #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T02:05:45+01:00, branch `run2/RUN-SMOOTH`.

I pass RUN-SMOOTH with notes. The two steps on the branch work. The eight `run2/` steps are only a patch and are not live until the coordinator lands it.

- **Branch steps (5 and 10):** `tests/test_cad_rehearse.py` and the browser-free part of `tests/test_fe_move.py` pass. No protected file was changed and no check was weakened.
- **Patch steps (1-4, 6-9):** the patch applies to the current main. T121-T129, T45, T64 and T75 pass on a patched copy. T121-T127 and T129 fail on the old code, as the handoff says.
- **Full selftest:** there is no all-green run yet. The builder's logs confirm 145 of 147, and the other two (T64, T75) passed in my run.
- **Omission I fixed:** the logs also show T02 failing once on the final code, which the handoff did not mention. I added that line to the handoff (commit `329e1f5f`). T02 then passed 4 out of 4 for me.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Land docs/handoffs/_log/RUN-SMOOTH_run2.patch from a coordinator worktree: snags 1-4 and 6-9 are NOT fixed on main until then, because run2/ is protected from workers. It applied cleanly to main at 210043bd. Run run2/selftest.py whole on a quieter PC first, since no single all-green run exists yet (145 of 147, T64 and T75 pass separately), then restart the run at a gap."},
    {"severity": "follow_up", "text": "Watch T02 (rejected work never reaches main) in that whole selftest. It failed once at 01:20 on the final patched run2.py: the run process ended after about 20 s with A in rework and B in todo, cause not found. It passed in the whole pass, alone, and 4 of 4 times in this audit. If it recurs, find why run2.py exits early before landing."},
    {"severity": "follow_up", "text": "At the first real use of the local rehearsal in tools/cad_rehearse.py (Winder away), try it on one small part before an assembly edit. It has only been tested with a stand-in SolidWorks. The guards against loading or changing Gabriel's own files are in place, but reference resolution of copied assemblies on this PC is untested."},
    {"severity": "info", "text": "Step 2 (merge_gather_s) will rarely act: pick_train treats any task with est_h and no priority as urgent and sends it alone. The handoff discloses this."},
    {"severity": "info", "text": "The whole selftest pass used a wrapper that made the hang guards 4 times longer on a loaded PC. The wrapper changes no assertion or setting, and the handoff discloses it."},
    {"severity": "info", "text": "Audit fix committed (329e1f5f): two handoff lines naming the T02 failure, which was in the builder's logs but not in the handoff."}
  ],
  "summary": "Read the diff and the patch; ran the cad_rehearse tests and the browser-free fe_move tests (pass), T121-T129 plus T45/T64/T75 on a patched copy (12 of 12 pass) and T121-T127/T129 on the old code (all fail, as claimed), and checked the 145 of 147 against the logs.\nPASS-WITH-NOTES: steps 5 and 10 are sound on the branch; the other eight are honestly named as a patch the coordinator must land after a whole selftest. One text-only audit fix committed."
}
```
