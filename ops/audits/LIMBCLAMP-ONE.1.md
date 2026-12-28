# Audit LIMBCLAMP-ONE #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T03:35:03+01:00, branch `run2/LIMBCLAMP-ONE`.

The three round 1 blockers are fixed. I read the cached fields of all four pocket cases behind the old-against-new comparison myself, and the handoff's numbers hold.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Limb inside the clamp, every shot: solve new:shot and old:shot in docs/limbclamp_one/pocket.py and find a sourced crushing fatigue value across the fibres. The handoff only estimates 70-120 MPa at the new end against an assumed static 100 MPa (u 0.7-1.2, open), and unlike the dry fire this load repeats on every shot. The new end presses the limb more than the plastic spacer did (dry fire 164 -> 185 MPa peak, about 66-75 -> 113 MPa over the worst 1 mm2)."},
    {"severity": "follow_up", "text": "Before he cuts the one-piece clamp, look for a geometry that spreads the limb's load at the mouth and at the line z 12.55 where the pocket's flat meets the end round. In a dry fire the limb is over its assumed 100 MPa across the fibres in both clamps (new 182-234, today 421 MPa). Only one R20 lead-in was tried, and it made the free end worse (364 MPa). A thin compliant liner or a different lead-in was not tried."},
    {"severity": "follow_up", "text": "Collect today's clamp on the finer mesh (pocket.py old:dry:0.7) when Winder finishes it; it was in neither cache at audit time. 'Presses the limb less at the worst spot' rests on one density for today's clamp, and the new clamp's mouth peak fell from 234 to 167 MPa with refinement, so the 421 MPa could fall as well."},
    {"severity": "info", "text": "The third recorded fact sets the new end (185 / 182 MPa) beside today's mouth (421 MPa), which are different places. Like for like, one density for today's clamp: free end 164 -> 185 MPa, mouth 421 -> 234 MPa (167 on the finer mesh). The handoff table has this right; do not read the fact as 421 -> 185."},
    {"severity": "info", "text": "The 421 MPa is not a single-node artefact: neighbouring nodes read 417, 411 and 386 MPa. My own area mean over the worst 1 mm2 gives mouth 239 -> 164 and free end 66 -> 113 MPa, close to the handoff's 216 -> 153 and 75 -> 114."}
  ],
  "summary": "Round 1 blockers checked on the diff, the JSON files and my own read of the cached contact fields: whole patch now read (185 / 182 MPa at two densities), today's clamp solved in the same model, 338 MPa used throughout with a second density at the bore wall (208 / 217 MPa, u 0.64).\nThe handoff says plainly that the limb is not shown to hold in a dry fire in either clamp, and the yes for the clamp itself is supported by its numbers: pass with notes."
}
```
