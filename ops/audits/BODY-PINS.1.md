# Audit BODY-PINS #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T04:14:55+01:00, branch `run2/BODY-PINS`.

I found nothing that would produce a wrong part, a wrong number or an unsafe mechanism, so this passes with notes. One stress stays over yield in both the old and new shapes, and the handoff says so.

- **Second mesh:** I re-read the finer solve with the builder's script and got `pivot_fine.json` back exactly. The solver finished, and its cache key matches the case in the code.
- **Loads:** the pivot force balances at 1343 N per arm, consistent with the 2708 N input.
- **Geometry:** the pin, hole-floor and arm dimensions in the edit scripts agree with each other.
- **Not run:** I did not re-solve anything. The five edit scripts have never been run, by the builder or by me.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Lever snap-back still dents the hinge after this change: arm hole edge u 2.08 at 2708 N and about 1.28 at LEVER-LAND's 1670 N (scaled by hand), and the middle plate's hole edge u 2.13 at 2708 N, which this task does not change. Whoever takes up LEVER-LAND's kick should include both hinge holes: round the plate's hole edge too, or run the elastic-plastic case already written in pivot_cases.py, to show that the hole does not open up over repeated snap-backs."},
    {"severity": "follow_up", "text": "The stop bolt is held by shape only once the arm hub is R5.7; at R5.0 the cover is 0.15 mm, less than the bolt's 0.3 broken edge. pivot_arms_edit.py has never been run and finds the hub dimension by trial. BOW-EDITS-CAD should re-run stop_cover.py and a full lever swing check on the edited arms, since 0.85 mm is the R5.0 result plus 0.7, not a read-back."},
    {"severity": "follow_up", "text": "The nut, sear, trigger and nut-stop pins are held only by glue and punch dents, whose strength is a rough hand guess (96 N per side). The 5 kg scrap test in bench sheet step 10b must pass before a real pin is staked; if it fails with deeper dents, these four pins need another keeper."},
    {"severity": "info", "text": "The coarse mesh's 934 MPa is the loaded-side value; that mesh's overall maximum is 1038 MPa at a node off the loaded side. Both are in pivot_fine.json, and the handoff explains the difference. On the finer mesh the overall maximum and the loaded-side maximum are the same node, 956 MPa, with neighbours at 950 and 925."},
    {"severity": "info", "text": "The carriage-pin yield (1105 MPa, 0.85 x the shop's 1300 MPa core strength) and the E-clip strength (1100 MPa) are assumed, and are labelled so."}
  ],
  "summary": "Checked the diff, bench sheet section 9, the five edit scripts (read, not run) and the three facts against their files; re-ran the second-mesh reader (identical output, finished solve, cache key matches the case) and checked the pivot's force balance and the pin and hole dimensions by hand.\nEvery cross pin has a keeper, the stop block comes out without touching a glued pin, the full build order is in, and no CAD, test or protected file changed: PASS-WITH-NOTES."
}
```
