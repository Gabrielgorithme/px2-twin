# Audit GUIDE-HOLD #1 — PASS-WITH-NOTES
Run 2, 2026-12-26T17:24:22+01:00, branch `run2/GUIDE-HOLD`.

Both round-1 blockers are fixed, and I found nothing new that blocks the merge.

- **Guide holes:** the FE now presses on the holes as a screw does, with separate front/rear and up/down factors, all converged. The new level underside leaves 0.85 to 0.90 mm of metal under the holes. My hand estimate of about 54 MPa for a point load, or 27 to 35 if spread, is consistent with the FE's 41.8 MPa, which includes about 10 MPa of span bending.
- **Lug pockets:** both have their own FE factor, with the 0.2 mm radius converged (1.8 % and 3.6 % between mesh densities). The guide's lugs still fit: tips at |y| 3.9, pocket floor at 4.1.
- **Replay:** I replayed 4 of the 60 held runs from their saved pushes, including the worst for the front hole. All six quantities I compared match `loads.json` to rounding.
- **At the worst load:** the front hole yields locally, but the pull is 0.72 of what the metal under it holds. By hand I get 380 N, the same as the builder.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "MidPlateV2's 1.3 mm web beside the carriage's notch: queue the task the handoff proposes, whatever Gabriel answers on the screws. The sharp edge passes 460 MPa in 2 of 30 runs today and in 20 of 60 with the guide held (u about 1.29 at 9 in 10, not converged), so rule 28 (no yield in one dry fire, a real limit) is not met there. Try a rounded floor edge in the notch, then an elastic-plastic check. Tell Gabriel with the screw question that holding the guide loads this web more often."},
    {"severity": "follow_up", "text": "OutPlateV2, slot's rear end (x -165.4, z 19.06): holding the guide raises it from u 0.44 / 0.51 to 0.70 / 1.06 (9 in 10 / worst), over yield in 3 of 60 runs, and one set of 30 alone reads 0.95 at 9 in 10. In the CAD task that drills its key holes, give that slot end a larger radius or more metal and re-read it."},
    {"severity": "follow_up", "text": "Guide's front screw holes have no reserve on the 0.85 target: u 0.85 at 9 in 10 without play, 0.88 with play in the second set alone, with only 0.85 mm of metal under the hole. In the CAD task, hold that thickness as a minimum on the drawing (hole height and underside) and look for a little more metal there."},
    {"severity": "info", "text": "README 3 uses 'floor' for the lug pocket's side face (y 4.1), where the 0.2 mm radius goes, while other places use it for the seat the lugs stand on. The CAD task should take the location from shapes.py mid(): the vertical corners between y 4.1 and the two end walls."},
    {"severity": "info", "text": "MidPlateV2's front screw-hole factor borrows the rear hole's local press (0.672 MPa per N) and gives the rest to bending. This is an assumed split, stated in fit.py; the spot reads u 0.61 at 9 in 10 and 1.00 at worst."}
  ],
  "summary": "Checked both round-1 blockers: guide holes now use converged screw-like bearing FE with separate factors on a thicker guide (u 0.74 with play, 0.85 without, at 9 in 10; pull at worst 0.72 of the hand-checked 380 N), and both lug pockets have their own converged FE factors (u 0.55 and 0.67 at most at 9 in 10).\nReplayed 4 of the 60 held runs including the worst for the front hole: six quantities each match loads.json to rounding; lug clearance and guide mass confirmed on the CAD mesh. PASS with follow-ups on the web, OutPlateV2's slot end and the front-hole margin."
}
```
