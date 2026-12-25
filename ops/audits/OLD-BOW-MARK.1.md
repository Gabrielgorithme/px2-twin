# Audit OLD-BOW-MARK #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T18:52:29+01:00, branch `run2/OLD-BOW-MARK`.

The mark does what the acceptance line asks, and I found no blockers.

- **Values:** I read the cocking packs at the current build key. `p2_pick` has `joined` false, `off_by` 0.0808 and the string seat at y = 10.0 mm. `p2_sized` has `joined` true and `off_by` 0.00173. These match the note's 8.1 % and 10.0 mm, and the handoff's 0.17 %.
- **What drives the mark:** it depends only on the pack's own check. The build name only chooses the note's wording.
- **Nothing else changed:** with no gap there is no new markup on `p2_sized`. The `ranges.js` refactor keeps the old click behaviour, including closing the note when there is no data. No simulation, pack or limit file is touched.
- **Test guard flag:** the `skipif(BROWSER is None)` is on a new test and is the same guard three other tests in that file already use. No existing check was weakened.

I did not open the page in a browser myself. The on-page behaviour rests on the targeted test, which passed, and on my reading of the code.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The flagged skipif(BROWSER is None) is on a new test and is the same guard three other tests in test_toy_shell.py use; no existing check was weakened."},
    {"severity": "info", "text": "The mark also appears on p2_pick_strbal, whose pack fails the same check (8.1 %). This is correct, since the pack's check drives it, but the handoff does not mention it."},
    {"severity": "info", "text": "The p2_pick browser test uses p2_sized's non-cocking packs. The page with all of p2_pick's own packs was checked once by hand by the builder, as the handoff says; the audit did not repeat it."}
  ],
  "summary": "Read the diff and the cocking packs at the current build key: p2_pick joined=false, off_by 0.0808, seat y 10.0 mm (marked); p2_sized joined=true, off_by 0.00173 (no mark), matching the note and handoff.\nThe mark is driven by the pack's own check, the ranges.js refactor keeps the old click behaviour, and no number, limit or existing test changed: PASS-WITH-NOTES (info only)."
}
```
