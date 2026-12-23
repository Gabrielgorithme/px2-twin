# Audit TENSIONER-FIELD #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T03:07:56+01:00, branch `run2/TENSIONER-FIELD`.

I found no blocker, so this passes with notes.

- **Solves and shown peaks:** I re-read all three solves from the FE cache on their raw nodes. The peaks outside the "not judged" zones are 166.2, 376.7 and 107.5 MPa. The written fields match them within 0.01 %.
- **Geometry:** the twin's mesh volume is 21310.4 mm³, the current part. The largest vertex-to-solve distance is 0.115 to 0.118 mm, against the 0.5 mm limit.
- **Latched load:** the cable direction works out at 25.3°, and a separate review gives 578.3 N at full draw against the 577.8 N used. The in-plane lever arm about the rear corner is about 12 mm latched against 1.4 mm at brace. That explains why the corner sees more stress per newton when latched.
- **Test flags:** all four are justified. The temporary 2.65 mm exemption is removed, so 0.5 mm applies again, as the spec orders. The allowables follow the spec's 338 / 460 MPa, and the checks added on key, load and peak are stricter.
- **Scope:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "Latched field: the shown governing u 0.318 is the rear corner, the cable's own peak, not the highest stress in the part. The knob joint is marked not judged, yet reads about 131 MPa away from its rims (u 0.39 on 338) and 168-180 MPa on the rims (u 0.50-0.53), mostly steady screw clamp. This is disclosed in the handoff and the click note, and all of it is under 0.85, so no pass or fail changes. Do not quote 0.318 as the whole part's latched maximum."},
    {"severity": "info", "text": "Dry fire u 0.819 is one density on this mesh. The two-mesh support is TENSIONER-SLOT-NOSE's 385 / 373 MPa at the same load (-3 %), which brackets 377. The rear corner in these fields reads 3-4 % below its converged value (357 against 372 MPa at 3245 N), and the slot edge still governs."},
    {"severity": "info", "text": "The contact model behind the 'knob at (b)' fields puts the knob at the slot's forward end, about 0.5 mm forward of (b), as TENSIONER-SLOT-CONTACT decided. The field labels say only (b)."},
    {"severity": "info", "text": "The 577.8 N latched load and its direction are typed into field.py from the twin, with no saved source file. I cross-checked the load against docs/reviews/TWIN_NUMBERS_2026-12-22.md (578.3 N by moment balance at full draw) and the angle from the quoted end points (25.3 deg)."}
  ],
  "summary": "Re-read the three solves from the FE cache: raw-node peaks outside the not-judged zones are 166.2 / 376.7 / 107.5 MPa, the written fields match within 0.01 %, and the twin mesh is the current 21310.4 mm3 part (vertex gap at most 0.118 mm). Lever arms support the higher latched stress per newton; MARGIN-SWEEP has no stale Tensioner row left; the flagged test edits remove an exemption or follow the spec's 338 / 460 allowables. Pass with info notes, no branch change made."
}
```
