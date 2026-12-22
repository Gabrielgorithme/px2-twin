# Audit NUT-CATCH-REAL #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T06:50:11+01:00, branch `run2/NUT-CATCH-REAL`.

The main result holds up. I found no blockers, and three points are worth a follow-up.

- **Release lock:** my own force balance, a virtual-work check on the contact path, and the sim's own hang between mu 0.33 and 0.34 all agree with the 18.5 deg dip.
- **Squeezed string:** it depends only on the start pose. It is 0 mm at both step sizes with the nut started open. A nominal greased build started at 6.3 deg squeezes the same 2.36 mm.
- **Sign:** re-running `catch.py sign` confirms that sh13's catch is low, not proud.
- **Scope:** the branch adds three files under `docs/`. It touches no test, limit, CAD file or protected file.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "BUILD-DOCS-FIX / CUT-GATE, nut catch bench line: have Gabriel measure the hex key first and set the feeler limits from it (gap = key - 3.54, drawing band +-0.05). With the fixed 0.35 mm limit and a 3.93 mm key, a nut inside its drawing (2.09) gives a 0.34 mm gap and is wrongly called too low, which would trigger an unneeded sear change. Also tell him to hold the rule down on the key: the flat is only about 2.3 mm wide and the dowel is about 5.6 mm away, so a feeler that lifts the rule makes a low catch look fine."},
    {"severity": "follow_up", "text": "BUILD-DOCS-FIX: put the nut gauge check before the sear's nose-dowel holes are drilled, because the only remedy moves those holes. Once they are drilled, a low nut has no remedy without a new sear."},
    {"severity": "follow_up", "text": "If the remedy is ever used (nose-dowel holes about 0.10 mm lower), check the wall and stress at that hole first. The handoff gives its effect on dip, hold and pull but not on strength, and SEAR-EDGE has that bore at u_f 0.745 with the fretting factor."},
    {"severity": "info", "text": "'Every other tolerance at its worst' covers the nut pivot, sear pivot and nose-dowel seat only. That is complete for the release dip. For the 0.22 mm proud latching limit, the block, tail axle and trigger pivot are left out; by my rough estimate they cost about 0.02 mm, so the gauge's worst case of 0.19 mm sits about at the limit."},
    {"severity": "info", "text": "'Latching fails from 0.35 mm proud, at any friction' is a geometric limit at the rear stop. The sim at 408 N latches at 0.30 mm for both frictions. At 0.40 mm it fails at mu 0.05 but still latches at mu 0.30, so the stated limit is on the safe side."},
    {"severity": "info", "text": "The shot estimate's 'hangs at 0.40' rows are None in the JSON (nut not past the sear within 8 ms), not a detected stop. The reading is reasonable and is labelled as an estimate."},
    {"severity": "info", "text": "The 0.21 % and 0.03 % chances are rounded to 0.002 and 0.0 in nut_catch.json. The exact values, 0.00212 and 0.00034, are only in audit_out/nut_catch_real/share.json, which git ignores."}
  ],
  "summary": "Checked the diff, the acceptance lines, the JSON against the facts, the sign, and my own balance on the exact contact path: nut/sear ratio 0.2145 against 0.2138 by virtual work, critical mu 0.334 contact only (sim hangs between 0.33 and 0.34) and 0.226 with pivot and springs, mu 0.150 at 0.482 mm low.\nThe squeeze is a start-pose artefact, the hang is the known dry slow-push lock, and the failing heights, gauge arithmetic and remedy hold: pass with notes on how the gauge is used."
}
```
