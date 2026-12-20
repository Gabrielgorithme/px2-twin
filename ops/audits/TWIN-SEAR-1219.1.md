# Audit TWIN-SEAR-1219 #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T12:21:28+01:00, branch `run2/TWIN-SEAR-1219`.

Nothing blocks, so the verdict is PASS-WITH-NOTES.

The new commits since the last audit are the merge fix and a handoff update. The fix adds `_sear_stop` to the list of suffixes that `build.list_builds()` skips, the same way `_latch_spec` and `_lever_profile` are already kept out. Without it, the sear inputs file was listed as a build and `/api/twin/builds` failed on its missing `ea_kN`. With the fix, `list_builds()` returns `['p2_pick', 'p2_pick_strbal', 'p2_sized']` again, and nothing else reads that suffix list. I did not re-run the targeted tests.

My sanity check on the main input, the new sear spring:
- **Rate:** the coil formula E·d⁴/(64·D·n) with 206 GPa, d 1.4, D 5.6, n 3 gives 12.85 N·mm/deg, which matches the stored 12.846.
- **Preload:** 5.3° × 12.846 = 68.1 N·mm, which matches the stored T0 of 68.06.
- **At the latch:** 41.8 N·mm sits in the bench band 40.5–43.1, and the stress is 0.425 of the material's strength.

No file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff Decisions still say the spring curve past 29.5 deg is held at 103.8 N·mm; the inputs file's last tracked value is 102.578 N·mm and the code holds that. Reword the handoff; not material (about 1 % of a small spring term).",
    "Merge fix is minimal and right: adding '_sear_stop' to DATA_SUFFIXES keeps the inputs file out of list_builds() (checked: ['p2_pick','p2_pick_strbal','p2_sized']), and nothing else reads DATA_SUFFIXES. Moving the file would have changed the cache-key path and the cited sources.",
    "This task did not cause these: the Sear still has the 4140 colour and drift label (test_va_look.py pins it), and p2_sized's peak pull is under the 15 N floor. Both need their own task, as the handoff's Ideas say."
  ],
  "summary": "Checked the merge-fix delta (DATA_SUFFIXES, handoff merge-fix lines) and confirmed list_builds() output. Hand-checked the spring inputs: rate 12.85 N·mm/deg from the coil formula, preload 68.1 N·mm, latch 41.8 N·mm in the 40.5-43.1 band. No protected file touched: PASS-WITH-NOTES."
}
```
