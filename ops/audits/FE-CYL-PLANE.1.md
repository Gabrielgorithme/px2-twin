# Audit FE-CYL-PLANE #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T11:05:49+01:00, branch `run2/FE-CYL-PLANE`.

I found nothing that blocks the merge. The clamp fix is correct, and the only current margin that came from the fault, today's sear, does not move.

- **Count of affected studies:** I read every cached deck with my own parser. It finds 835 old decks with turned axes, of which 88 are affected and 60 solved. Two of those are the builder's own lever runs on the old tool, which leaves 86 affected and 58 solved, as claimed.
- **Current results:** none of the keys in the sear stop's `rounds.json` or today's `results.json` are affected. In the picked grip's `fe.json` the only affected key is the run already marked not valid.
- **Today's sear:** the old and new cached results give 270.8 and 270.8 MPa on mesh A, and 270.5 and 270.5 MPa on mesh B, so u is 0.59 against 460 MPa. The supports balance the applied 1243 N.
- **The twin's sear colours:** the new field peaks at the same vertex at 270.5 MPa, with a largest change of 0.94 MPa. All four data files name the new key, and the manifest test passes.
- **Hand check of the lever test:** 100 N × 30 / 20 = 150 N on the stop. The new test requires that to within 0.1 N.
- **Checks and protected files:** no existing test or threshold changed, and nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "docs/handles/fold/option5/fe.json still holds three affected solves with no not_valid mark (45d898e7dee2dcf4 arm_folded, 83cd4a04c81273e4 and d5eae1cbb82b4e0f lock_down, 1 node each), unlike option 6. CYL_PLANE.md lists them as early runs; the option was not picked, so nothing current rests on them."},
    {"severity": "info", "text": "data/fe_fields/manifest.d/FE-TRIG.json still lists the 12-21 sear field from affected key 79b21b56fb5a4a75 (SEAR-EDGE). Its field file is in _archive/FIELDS-TODAY_superseded and the same model solved again on today's sear did not move, so no current number depends on it."}
  ],
  "summary": "Independent parse of all cached decks gives 88 affected (60 solved) including 2 builder lever runs, so 86 / 58 as claimed; sear stop, picked grip and today's results rest on clean keys, and the sear's old and new caches agree on both meshes (270.8 and 270.5 MPa, u 0.59).\nReviewed the conversion, second cache key and new tests, checked the lever by hand (150 N) and the re-exported twin field (same peak vertex, 0.94 MPa largest change); no check weakened, no protected file touched, no commit made: PASS-WITH-NOTES."
}
```
