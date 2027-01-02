# Audit BAR-TOP-LOAD #1 — PASS-WITH-NOTES
Run 2, 2027-01-02T10:42:39+01:00, branch `run2/BAR-TOP-LOAD`.

The work holds up, and I pass it with notes. The governing numbers reproduce from the cached solver fields with my own reader, and the new STEP's flare matches R10 over 3.5 mm.

One slip of mine: I ran two check scripts from the shared Temp folder, and they picked up a `docs.py` already there instead of the repo's `docs`. It attached to the open SolidWorks and listed the open document (`SliderBody_MidPlateV2`). I read that script afterwards: it only reads, and it changes and saves nothing. I then reran both checks from my own scratchpad, and the branch is clean.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Knob on the flared bar: re-check the CableKnob's own stress (bore corner, first thread, largest knob D19.0, play 0.02) at 5050 and 5350 N on Tensioner_flare.step. The longer flare shortens the straight wall that holds the spigot by 1 mm (it now ends at z 15.5, was 16.5). In the builder's own tip solves the highest knob node at 5050 N, play 0.02, goes from 353/354 to 369/374 MPa (+4 to 6 %), and the handoff does not mention it. The knob's recorded u 0.80 (largest knob, play 0.02) was made on the old bar; scaled by that rise it is about 0.84 at 5050 N and 0.89 at 5350 N. This is an estimate on a mesh that is coarse at the knob; no yield is indicated."},
    {"severity": "info", "text": "The 0.94 to 0.96 at 5350 N is without ringing. The README gives x 1.01 for ringing at the hole, so the top of the range is about 0.97 with it, just over the 0.96 Gabriel was told. Still under yield and better than the 0.99 to 1.00 of the old flare on the same basis."},
    {"severity": "info", "text": "The loose-screw figure of 0.96 on the longer flare (1.5 kN) comes from the flare cut in the model, not the finished STEP. A third mesh of it in topload.json reads 446.5 MPa (u 0.97) and is not in the README table. The finished STEP read up to 3 % over the trial cut at 2.8 kN, so a loose screw could read about 0.97 to 0.99. It is outside his torque band, and BUILD_STRINGS already says never to shoot with a loose knob screw."},
    {"severity": "info", "text": "The 'clamp' and 'ringing' entries of topload.json have no code in topload.py that makes them. I recomputed the clamp from the cached cable-slack solves by a volume integral of the axial stress: about 4.29, 2.81 and 1.44 kN against the recorded 4.19, 2.85 and 1.50, so the 2.8 kN worst case stands."},
    {"severity": "info", "text": "Knob's screw: the new-bar figures were solved on the old flare (the handoff says so). With the longer flare the screw's pull in the 5050 N dry fire rises from 4.8-5.0 to 5.2 kN in the tip solves, still far under the 8.4 kN that strips the thread."},
    {"severity": "info", "text": "Auditor's process slip: two check scripts started from the shared Temp folder imported an unrelated docs.py lying there, which attached to the open SolidWorks and listed its open document. It only reads; nothing was changed or saved. The checks were rerun from the scratchpad."}
  ],
  "summary": "Recomputed von Mises from the cached fields (old flare 453/456 MPa, finished STEP 438/434 at 5350 N worst fit, 388/388 at 5050 N), the screw's slack pull, and the hole profile of both frame-B STEPs at 9 heights and 4 angles (R6/2.5 and R10/3.5 to 0.001 mm); read the ringing, shot and screw rows against judge.json and topload.json.\nAll recorded facts match their files, no limit, test, CAD or protected file changed, and the 0.99 was handed to the coordinator with a solved cure: pass, with one follow-up on the knob's own stress."
}
```
