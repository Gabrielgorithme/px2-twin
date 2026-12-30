# Audit POST-SWING #1 — PASS-WITH-NOTES
Run 2, 2026-12-30T08:14:08+01:00, branch `run2/POST-SWING`.

The work passes. I found no blockers, and three of the five notes are follow-ups. I changed nothing on the branch.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Fatigue rows still use the limb end's load. In px2_twin/effort/rows.json, riser_window_end_fatigue keeps k 0.0916601 while the yield row for the same spot went to 0.1025, and the rear holder's fatigue was not re-read either. CAD-RESYNC-RISER or PARTS-RING should read the push at the limbs' root in a normal shot. If the shot has the same root to limb-end ratio as the dry fire, the riser goes from 0.47 to about 0.53 and the rear holder from 0.66 to about 0.73. Both are under 0.85, but ringing would come on top, and this load repeats at every shot."},
    {"severity": "follow_up", "text": "The riser at R3 is near or over yield in a dry fire: 0.91 at nine in ten, 1.00 in the highest run, 1.09 ringing with the body held still. The accidental dry fire with no yield is a real limit, so do not cut the riser halves from the R3 shape. CAD-RESYNC-RISER must confirm on the saved R6 shape, with its real 1 mm rims, both the window corner and the neighbour window's corner (-278.4, 23.6, z 26), which is in tension. Expected u is about 0.67 at both, and about 0.8 ringing."},
    {"severity": "follow_up", "text": "Ringing raises the rear holder's 10 mm pin hole to u 0.83 at nine in ten, 0.85 at 2 % damping and 0.86 in the highest run. This is scaled from one contact solve at 3920 N, not solved again. The Effort row's note gives only 0.66 and does not mention ringing. PARTS-RING should include this hole, and its row note should say so, as the riser's does."},
    {"severity": "info", "text": "The nine-in-ten root push is loosely known from 30 runs: load.json p90_known_to is 2114 to 2440 N per limb, so the riser's 0.91 is about 0.87 to 1.00. The handoff does not state this spread. The second crowd gives the same 2192 N, and the finding (over the target) does not change."},
    {"severity": "info", "text": "The free-body range (about 0.8 to 0.95) and the 0.99 to 1.20 range come from an earlier independent check with no script in the task's folder. A one-pulse two-weight model of my own, with 0.4 to 1 kg behind each riser half, lowers the push to 0.72 to 0.91 of the held-body value, so about 0.8 to 1.0. That supports the direction, and the handoff labels it as a direction only."}
  ],
  "summary": "Checked: the diff and load.json (30 runs, every swing); the limb damping fix against model.py; the riser STEP hash against the CAD export; the riser stresses rebuilt from the cached solves (417.5 MPa in compression, neighbour's corner 377.8 in tension); the rear holder by hand (306 MPa, 0.66); the ringing with my own two-weight model.\nPosts at 0.77 / 0.74 hold, the riser's 0.91 is reported as over the target, the pins only rise with the loads, and no limit or protected file was touched: pass with notes."
}
```
