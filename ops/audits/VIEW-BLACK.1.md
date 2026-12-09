# Audit VIEW-BLACK #1 — PASS-WITH-NOTES
Run 2, 2026-12-09T04:37:36+01:00, branch `run2/VIEW-BLACK`.

I checked the round-1 fix and the delta since `681a571d`: one merge of main plus one builder commit, `8893c5b1`. I'm passing it with one note.

- **Round-1 fix holds:** `registry_accuracy` (`px2_twin/twin/fe_fields.py:100-104`) takes the name from a dict-form mirror part, and only a non-empty string becomes a key. I re-ran `test_server_passes_accuracy_through` and it passes.
- **The merge with main:** FE-TRIG now tags its own field (TriggerReleaseBlock, "approximate", in `manifest.d/FE-TRIG.json`). The builder kept all the checks; they now treat main's real tags separately from the test's own.
  - The server test now checks that each real field's `accuracy` equals what `registry_accuracy()` reads from the registry. This is stricter than the old "nothing tagged on main" line, not weaker.
  - `acc_check.js` now counts only the test's own marks when it adds and removes them. Every other mark must carry the note of a really tagged field, and their number must stay the same before, during and after the check.
  - The hover text built in `fe_accuracy.js` (level, then ": note") is the same format `acc_check.js` compares against, so the comparison is real.
- **Protected files:** nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and `fe_stress.js` is untouched.

The note: nothing asserts that real marks appear when main has tagged fields. If TriggerReleaseBlock's mark silently disappeared, the check would still pass, because it only compares counts (0 = 0 = 0). The handoff measured 2 real marks.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": ["acc_check.js / test_accuracy_tag check that real marks keep the same count and carry real notes, but never that a real mark exists when main has tagged fields (real_tagged_fields non-empty -> real_marks >= 1). A lost TriggerReleaseBlock mark would pass as 0 = 0 = 0. Worth one more assert."],
  "summary": "Round 2: re-checked the dict-form mirror fix in registry_accuracy (test re-run, passes) and the delta since round 1. The checks now keep main's real FE-TRIG tag apart from the test's marks, the hover format matches fe_accuracy.js, the server test is stricter and no protected file or fe_stress.js changed. PASS-WITH-NOTES."
}
```
