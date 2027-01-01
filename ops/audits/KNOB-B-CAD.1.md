# Audit KNOB-B-CAD #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T01:48:04+01:00, branch `run2/KNOB-B-CAD`.

I found nothing that blocks this merge. His saved CAD matches the solved shape and the order list, and my read-only session changed none of his files.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "At the next CAD resync, move data/string_spec.json (CableKnob groove floor D15.0, knob throat 22.0, source MOUNT-TAKEUP), docs/strings/str_size.py and string_geometry.json to knob B (floor 16.6 to 19.0, throat 23.5), together with the knob and Tensioner meshes. Until then any script that reads string_spec.json computes the cable's knob end on a knob that is no longer in his CAD. The handoff lists this under Next steps."},
    {"severity": "follow_up", "text": "Find a stock French or European page for the M6 x 10 countersunk ISO 10642, 10.9 or 12.9, threaded close to the head (P59, buy 4), before the order is placed. The shopping list has no link or price, and KNOB-B-CHECK found that a screw within the standard can jam in the knob before it clamps, so each bought screw still needs the hand check in string sheet section 6."},
    {"severity": "info", "text": "The cables still overlap the cams by up to 4.0 mm3 per spot. check_before.json shows the same cam overlaps to within 0.004 mm3, and the cam end was out of scope. The screw-to-knob overlap of 36.7 mm3 is the thread, drawn as plain cylinders."},
    {"severity": "info", "text": "proof_output.txt prints 'LoadCableP_ext: editable yes' but lists only the edited Path_EyeKnob sketch. Run on the other three cables, the tool says 'not editable' for each whole part because of the older Path_Span and Path_EyeH1 sketches, which cables.py does not edit. In all three, the new eye's five dimensions are named and read 9.78, 23.5, 190.4868, 38.5 or 38.6, and 21.0."},
    {"severity": "info", "text": "CUT_GATE.md still says 'rear corner' for the Tensioner's 0.78. On knob B's bar KNOB-B-CHECK gives 0.78 at the knob hole's upper edge and 0.70 to 0.71 at the rear corner's top. The governing value is the same, only the place named is old."}
  ],
  "summary": "Opened his real PX2 read-only in Load and Preload: 0 rebuild errors, only the old A. Slider opening warning, cables 0.0015 mm off the groove floor with no overlap on knob, bar or screw; check_after.json covers both handle positions with no other part moved. Backup zip tests good, only the 7 named files changed, 1 new, 3 archived, 235 identical; I re-ran the STEP comparison (0.0149 mm at most, limit 0.02) and my own eye-loop calculation gives 23.5 on D16.6, 25.2 on D15 and 3.4 mm of slack over the largest rim. Pass with notes."
}
```
