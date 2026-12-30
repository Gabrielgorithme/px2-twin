# Audit PARTS-RING #1 — PASS-WITH-NOTES
Run 2, 2026-12-30T08:58:38+01:00, branch `run2/PARTS-RING`.

PARTS-RING passes with notes: the Tensioner result stands, and every active Effort row with a dry-fire load has a factor or a "follows at once" line.

- **Coverage:** I compared the table with `rows.json` on this branch and on main. No row is missing.
- **Reproduction:** re-running `table.py` gives `results.json` back unchanged.
- **Over 0.85:** each item has a queued cure (TENSIONER-EDGE-CAD, RISER-CORNER-CAD), or is an accepted mark, cord or closed guideline.
- **My own check on the arm:** I ran a 471 Hz mass on a spring over the 30 saved histories. The second pull, at 19.7 to 19.8 ms, is the worst at 2 % damping. Judging only two pulls misses nothing in the 28 full runs.
- **Start of the runs:** `march()` starts the arm at zero movement instead of under the latched 604 N cable pull. That changes the peak by about 1 %.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "TENSIONER-EDGE-CAD: judge the new low edge also with the cable 0.5 deg down from the knob, held at the riser's lip, over both pulls at 2 % damping. Its spec does not ask for the cable's angle. Today that angle takes the edge from u 1.29 to 1.50 and the ledge from 1.34 to 1.58 (swing_lip.json), about +16 to 18 %. The best cure so far (0.96 at 2 %) was solved with a level cable and the side grip only, so it could pass on paper and still go over yield."},
    {"severity": "info", "text": "The ledge (u 1.34 / 1.13) is read on one mesh of 0.25 mm although u is over 0.6; the handoff and README say so. The low edge agrees over three meshes in the earlier independent check (525 / 510 / 515 MPa, side grip, 5 %). The finding and the cure don't depend on it, and TENSIONER-EDGE-CAD already asks for two densities."},
    {"severity": "info", "text": "README, 'Why there': 'Damping therefore changes little' doesn't fit its own table on the lip hold, where the low edge goes from 1.29 at 2 % to 1.04 at 5 %. It holds only from 5 to 10 % (1.04 to 1.02), where the first pull governs; at 2 % the second pull does."},
    {"severity": "info", "text": "swing.py march() starts the arm at zero movement while the cable already carries 604 N latched. Checked with a 471 Hz mass on a spring over the 30 histories: about 1 % at 2 % damping and less at 5 %, no effect on any verdict."},
    {"severity": "info", "text": "results.json gives the three cam string post rows 1.16 / 1.07 as factors, while their note and the README say not known, 1.03 to 1.7. A later reader should take the note, not the number. The mark there is accepted either way."}
  ],
  "summary": "Checked row coverage against rows.json on the branch and main, re-ran table.py (results.json unchanged), compared the README's arm table and the key factors with their json files, and tested the arm's ringing with my own 471 Hz mass-on-spring run on the 30 histories (second pull governs at 2 %, start error about 1 %).\nEvery dry-fire row has a factor or follows at once, everything over 0.85 has a queued cure or is accepted, and no CAD, limit, row or test changed: PASS-WITH-NOTES."
}
```
