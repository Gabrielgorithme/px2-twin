# Audit LIMB-PRESS #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T08:40:49+01:00, branch `run2/LIMB-PRESS`.

The work passes. The sources, load balance and pocket geometry check out, and the governing pressures reproduce. One follow-up concerns the axle and the clamp's gap to the cam.

- **Sources:** I opened four cited PDFs. The 129, 90.8 and 185 MPa strengths, the N^-0.0434 slope and the 7 to 11 % per decade all match.
- **Pressures:** I re-ran the builder's contact model on its fine grid from the cached stiffness files. With no friction, today / one-piece / opened gives 77.9 / 78.1 / 48.0 MPa in the shot and 73.1 / 82.0 / 76.5 MPa in the dry fire. Contact forces and twist balance the applied loads.
- **Twist direction:** with the twist reversed, the opened pocket stays at or below its recorded values (45.7 MPa shot, 61.4 MPa dry fire).
- **Geometry:** the pocket sizes read from the solid match the gap used in the model.
- **Axle side effect:** I added the extra lean as free play in AXLE-BEND's static joint. It raises axle stress and uses up room to the cam, but stays inside the 0.85 target.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Before the opened pocket is drawn, rerun AXLE-BEND (dyn.py, axle 26.1) with the limb's free turn in the clamp. The handoff gives the extra lean (shot 0.51 -> 0.82 deg without friction, 0.34 -> 0.60 with 0.15) but not its effect on the axle: a limb that turns more freely holds the axle's ends less. Auditor's estimate, AXLE-BEND's static joint with that turn put in as free play: shot bending about 646 MPa at 0.5 deg -> 741 at 0.8 deg (u about 0.78 on 951.6 at 25 000 cycles; recorded 0.55 with no play). In a frictionless dry fire the clamp moves about 0.37 -> 0.40 mm towards the cam, against 0.40 mm of room. With friction the dry-fire turn hardly changes (0.20 -> 0.22 deg). If room is short, a 0.05 to 0.07 opening gives nearly the same limb pressure (51 / 47 MPa) with less lean."},
    {"severity": "info", "text": "The 'within 7 %' agreement with CalculiX rests on scaling its pressures by 1727/1937. On that fine mesh the 12 % excess on the axle-side wall may be real: floor friction of 0.15 x 1633 N can add up to 245 N to the 1724 N load. Unscaled, CalculiX reads 15 to 20 % higher (116 / 109 against 97 / 95 MPa). Adding 20 % to the opened pocket still gives u about 0.75 in the shot and 0.71 in the dry fire, so the verdict holds. The coarse meshes' 47 to 85 % excess is too large for friction and is a mesh artefact."},
    {"severity": "info", "text": "The one-piece pocket's shot u of 1.01 is an upper bound: no friction, and the twist of a limb held rigidly. In the auditor's static estimate, 0.5 deg of free turn lowers the twist from 10.4 to about 6.1 N m, and the builder's half-twist case gives 23 MPa. The opening is cheap extra margin, not proof that the unopened pocket would fail."},
    {"severity": "info", "text": "Dry-fire shear along the fibres is u 0.89 if the resin is polyester (25 MPa, assumed), the same in today's clamp and every new shape. It is above the 0.85 target but below 1, and this task does not change it."}
  ],
  "summary": "Opened four cited PDFs (129, 90.8, 185 MPa, fatigue slopes all match), re-ran the fine-grid contact model from the builder's caches (78 / 78 / 48 MPa shot, 73 / 82 / 77 dry fire, forces and twist in balance, reversed twist no worse for the opened pocket) and checked the solid's pocket sizes against the modelled gap.\nAcceptance is met with honest labels; pass, with one follow-up on the extra lean's effect on the axle and the clamp-to-cam room."
}
```
