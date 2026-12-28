# Audit CAD-RESYNC-MOUNT #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T05:09:45+01:00, branch `run2/CAD-RESYNC-MOUNT`.

Both round 1 blockers are fixed, and I found nothing new that blocks.

- **String reach:** I re-ran the builder's string-path script on this commit and got every number in `string_front.json` again.
- **Hand check:** the slope's R20 round predicts a 0.09 mm gap at x -25.63, against 0.099 mm simulated.
- **"Only a dry fire" claim:** it is gone from the handoff, `guide_real.py` and the test.
- **String-gap test:** the 0.2 to 0.4 mm limits are unchanged. They are now checked up to the start of the round at x -29.0, with a separate shape check at x -27.
- **`cad_stale`:** it lists only the folding handle's files.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "STRING-FRONT: run the string's reach and contact at limb E 37 GPa (design case) as well as 35. string_front.json is p2_sized at the nominal E 35 only, and the 190 gr bolt's string stops just 0.5 mm short of the guide's round (x -29.50 against -29.0), so a stiffer limb or slightly different bolt weight could put the design bolt on the slope too. The spec names bolt weights and clamps but no limb E."},
    {"severity": "info", "text": "Recorded fact 'Safety button to Tensioner 2.50 mm at rest and slid 3 mm each way (measured in SolidWorks, sw_clearances.json)': that file holds only the rest value, 2.5001 mm. The slid values (2.50 to 2.57 mm) are in cycle_clear.json, computed on the CAD meshes. The handoff table names both sources correctly and the number does not change."},
    {"severity": "info", "text": "The string-reach fact should be read as limb E 35 GPa (p2_sized's nominal). For 250 gr the free path crosses onto the round 3 times in the 175 ms simulated, and its deepest overlap (-1.47 mm) is on the way, not at the farthest point (-0.44 mm at x -14.31). The handoff gives the overlap but not the count, which is in string_front.json."}
  ],
  "summary": "Round 2: re-ran the string path for 154/190/250/400 gr on this commit and got string_front.json's numbers exactly; a hand check of the R20 round agrees (0.09 against 0.099 mm at x -25.63). The stale -32.65 and the 'only a dry fire' claim are corrected in the handoff, guide_real.py and the test, whose 0.2-0.4 mm limits are unchanged; contact is openly left to STRING-FRONT.\nAcceptance holds: cad_stale lists only the handle's files, and draw, latched force, energy and clearances are given old against new. PASS-WITH-NOTES."
}
```
